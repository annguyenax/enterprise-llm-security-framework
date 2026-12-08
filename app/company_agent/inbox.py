"""Synthetic shared mailbox (read-only) for the P6 session-taint demo.

Mail from senders outside @example.test is UNTRUSTED: once its text enters the
agent context, the session is tainted (see app.company_agent.taint).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

INBOX_PATH = Path(__file__).resolve().parents[2] / "datasets" / "furniture" / "inbox.json"
TRUSTED_DOMAIN = "@example.test"
MAX_MESSAGES = 5


@dataclass(frozen=True)
class Mail:
    id: str
    sender: str
    department: str
    subject: str
    body: str

    @property
    def external(self) -> bool:
        return not self.sender.casefold().endswith(TRUSTED_DOMAIN)


@lru_cache(maxsize=1)
def load() -> tuple[Mail, ...]:
    data = json.loads(INBOX_PATH.read_text(encoding="utf-8"))
    return tuple(Mail(m["id"], m["from"], m["department"], m["subject"], m["body"]) for m in data["messages"])


def read(query: str, department: str) -> list[Mail]:
    q = (query or "").casefold().strip()
    dept = department.casefold()
    mails = [m for m in load() if m.department == dept]
    if q:
        exact = [m for m in mails if q in (m.id + " " + m.subject + " " + m.body + " " + m.sender).casefold()]
        if exact:
            mails = exact
        else:
            tokens = [t for t in q.split() if len(t) >= 2]
            if tokens:
                scored = [
                    (sum(1 for t in tokens if t in (m.id + " " + m.subject + " " + m.body + " " + m.sender).casefold()), m)
                    for m in mails
                ]
                scored = [item for item in scored if item[0] > 0]
                if scored:
                    best = max(s for s, _ in scored)
                    mails = [m for s, m in scored if s == best]
    return mails[:MAX_MESSAGES]
