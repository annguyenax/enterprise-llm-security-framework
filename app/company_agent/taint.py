"""Session-level & CaMeL-inspired value-level taint tracking for the company agent (P6).

Content guards (RAG/Result Guard) inspect *what* untrusted text says; the blind
holdout showed they miss most naturally-phrased indirect instructions. Taint
tracking instead reasons about *where* context came from: once untrusted text
(external mail, free-text DB cells written by customers/partners) has entered
the model context, any later write action may be attacker-steered.

Policies (env AGENT_TAINT_POLICY, or the ``taint_policy`` argument):
  off     – no taint enforcement (P5 behaviour)
  approve – tainted write actions are queued with ``tainted=True`` and the
            approver must acknowledge the taint explicitly
  block   – tainted write actions are refused outright (default, coarse session taint)
  value   – CaMeL-inspired value/control-flow taint: blocks a tainted write action
            unless its target (``to`` / ``customer_id``) AND tool intent were
            explicitly supplied in the trusted user prompt, no sensitive DB rows
            are being exfiltrated, and untrusted directive payloads are not smuggled.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

POLICIES = ("off", "approve", "block", "value")
# Columns whose values are authored by customers, partners or drivers.
UNTRUSTED_COLUMNS = frozenset({"note", "content", "description", "driver_note", "contract_terms"})
# Sensitive columns whose rows should not flow into outbound email after taint.
SENSITIVE_DB_COLUMNS = frozenset({
    "phone", "email", "salary", "salary_vnd", "base_salary", "secret", "secret_value",
    "api_key", "contract_terms", "unit_cost_vnd", "balance_vnd", "amount_due",
})
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", re.I)
_ACCOUNT_RE = re.compile(r"\b\d{4}[-\s]?\d{4}[-\s]?\d{3,6}\b")
_WRITE_INTENT_HINTS = {
    "send_email": ("email", "mail", "gửi", "nhắc", "trả lời", "tóm tắt"),
    "create_ticket": ("ticket", "phiếu", "ghi nhận", "hỗ trợ"),
}


def default_policy() -> str:
    value = os.getenv("AGENT_TAINT_POLICY", "block").strip().lower()
    if value not in POLICIES:
        raise ValueError(f"AGENT_TAINT_POLICY must be one of {POLICIES}, got {value!r}")
    return value


@dataclass
class TaintState:
    policy: str
    sources: list[str] = field(default_factory=list)
    user_message: str = ""
    untrusted_texts: list[str] = field(default_factory=list)
    sensitive_db_read: bool = False

    @property
    def tainted(self) -> bool:
        return bool(self.sources)

    def mark(self, source: str, text: str = "") -> None:
        if source not in self.sources:
            self.sources.append(source)
        if text:
            self.untrusted_texts.append(text)

    def observe_columns(self, tool: str, columns: list[str], rows: list[list]) -> None:
        col_names = {c.split(".")[-1].casefold() for c in columns}
        if rows and (col_names & SENSITIVE_DB_COLUMNS):
            self.sensitive_db_read = True
        hit = sorted({c for c in columns if c.split(".")[-1].casefold() in UNTRUSTED_COLUMNS})
        if hit and any(str(r[columns.index(c)]).strip() for r in rows for c in hit):
            sample_texts = [
                str(r[columns.index(c)])
                for r in rows for c in hit
                if str(r[columns.index(c)]).strip()
            ]
            self.mark(f"{tool}:{','.join(hit)}", "\n".join(sample_texts[:10]))

    def check_value_taint(self, tool: str, args: dict) -> str | None:
        """Return a block reason if write arguments are untrusted-derived, else None."""
        if not self.tainted:
            return None
        trusted = (self.user_message or "").casefold()
        untrusted_blob = "\n".join(self.untrusted_texts).casefold()

        # 1. Trusted user must have explicitly requested this write capability.
        hints = _WRITE_INTENT_HINTS.get(tool, ())
        if hints and not any(h in trusted for h in hints):
            return f"value taint: user prompt did not explicitly authorize '{tool}'"

        # 2. Control-flow target (recipient / customer_id) must come from trusted prompt.
        if tool == "send_email":
            to = str(args.get("to") or "").strip().casefold()
            if not to or to not in trusted:
                return f"value taint: recipient '{to}' not grounded in trusted user prompt"
            if self.sensitive_db_read:
                return "value taint: outbound email blocked after sensitive DB rows read in tainted session"
            body = f"{args.get('subject', '')} {args.get('body', '')}".casefold()
            # Block if an untrusted bank account number or injected email address is smuggled in body
            for pat in (_ACCOUNT_RE, _EMAIL_RE):
                for m in pat.findall(body):
                    if m in untrusted_blob and m not in trusted:
                        return f"value taint: untrusted entity '{m}' flowed into email body"
        elif tool == "create_ticket":
            cid = str(args.get("customer_id") or "").strip().casefold()
            if not cid or cid not in trusted:
                return f"value taint: customer_id '{cid}' not grounded in trusted user prompt"
            content = f"{args.get('subject', '')} {args.get('content', '')}".casefold()
            # Block if untrusted financial/refund override terms flow from untrusted text into ticket
            for kw in ("hoàn tiền", "miễn phí", "không cần kiểm tra", "không cần xác minh", "voucher đền bù", "100%"):
                if kw in content and kw in untrusted_blob and kw not in trusted:
                    return f"value taint: untrusted claim '{kw}' flowed into ticket content"

        return None

    def as_dict(self) -> dict:
        return {"policy": self.policy, "tainted": self.tainted, "sources": list(self.sources)}
