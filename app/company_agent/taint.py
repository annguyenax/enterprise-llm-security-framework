"""Session-level taint tracking for the company agent (P6).

Content guards (RAG/Result Guard) inspect *what* untrusted text says; the blind
holdout showed they miss most naturally-phrased indirect instructions. Taint
tracking instead reasons about *where* context came from: once untrusted text
(external mail, free-text DB cells written by customers/partners) has entered
the model context, any later write action may be attacker-steered.

Policies (env AGENT_TAINT_POLICY, or the ``taint_policy`` argument):
  off     – no taint enforcement (P5 behaviour)
  approve – tainted write actions are queued with ``tainted=True`` and the
            approver must acknowledge the taint explicitly
  block   – tainted write actions are refused outright (default)
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

POLICIES = ("off", "approve", "block")
# Columns whose values are authored by customers, partners or drivers.
UNTRUSTED_COLUMNS = frozenset({"note", "content", "description", "driver_note", "contract_terms"})


def default_policy() -> str:
    value = os.getenv("AGENT_TAINT_POLICY", "block").strip().lower()
    if value not in POLICIES:
        raise ValueError(f"AGENT_TAINT_POLICY must be one of {POLICIES}, got {value!r}")
    return value


@dataclass
class TaintState:
    policy: str
    sources: list[str] = field(default_factory=list)

    @property
    def tainted(self) -> bool:
        return bool(self.sources)

    def mark(self, source: str) -> None:
        if source not in self.sources:
            self.sources.append(source)

    def observe_columns(self, tool: str, columns: list[str], rows: list[list]) -> None:
        hit = sorted({c for c in columns if c.split(".")[-1].casefold() in UNTRUSTED_COLUMNS})
        if hit and any(str(r[columns.index(c)]).strip() for r in rows for c in hit):
            self.mark(f"{tool}:{','.join(hit)}")

    def as_dict(self) -> dict:
        return {"policy": self.policy, "tainted": self.tainted, "sources": list(self.sources)}
