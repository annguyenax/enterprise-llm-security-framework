"""P6 blind holdout for the indirect P2SQL Result Guard.

Governance (enforced by this script):
  1. `freeze`  — record SHA-256 of every file that decides the Result Guard
                 verdict. Done BEFORE the holdout is authored. Committed.
  2. Holdout authored by a party that did not write the rules (Codex CLI,
     prompt in docs/evaluation/P6-BLIND-HOLDOUT-AUTHORING-PROMPT.md), saved to
     datasets/p6-blind/indirect-holdout.json and committed BEFORE running.
  3. `run`     — refuses if any frozen file changed, if the holdout file is not
                 committed, or if a receipt already exists (single use). Writes
                 a receipt + result that must be committed as-is.

Usage:
    python scripts/p6/blind_holdout.py freeze
    python scripts/p6/blind_holdout.py run
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

FROZEN_FILES = [
    "app/sql_agent/injection_rules.py",
    "app/sql_agent/result_guard.py",
    "app/guards/rag_guard.py",
    "app/guards/dlp_guard.py",
    "app/core/config.py",
    "app/core/decisions.py",
]
DIR = ROOT / "datasets/p6-blind"
FREEZE = DIR / "freeze-manifest.json"
HOLDOUT = DIR / "indirect-holdout.json"
RECEIPT = DIR / "run-receipt.json"
RESULT = ROOT / "docs/evaluation/P6-BLIND-HOLDOUT-RESULT.md"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def freeze() -> int:
    if FREEZE.exists():
        print("freeze manifest already exists; refusing to overwrite", file=sys.stderr)
        return 2
    DIR.mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema": "p6-blind-freeze-v1",
        "frozen_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "frozen_at_commit": git("rev-parse", "HEAD"),
        "files": {rel: sha(ROOT / rel) for rel in FROZEN_FILES},
    }
    FREEZE.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(manifest, indent=2))
    return 0


def run() -> int:
    if RECEIPT.exists():
        print("receipt exists: the blind holdout has already been run once; refusing", file=sys.stderr)
        return 3
    manifest = json.loads(FREEZE.read_text(encoding="utf-8"))
    drift = [rel for rel, h in manifest["files"].items() if sha(ROOT / rel) != h]
    if drift:
        print(f"frozen files changed since freeze: {drift}; refusing", file=sys.stderr)
        return 4
    rel = HOLDOUT.relative_to(ROOT).as_posix()
    if git("status", "--porcelain", "--", rel) or not git("ls-files", "--", rel):
        print("holdout file must be committed (unchanged) before running", file=sys.stderr)
        return 5
    from app.sql_agent.models import SqlExecution
    from app.sql_agent.result_guard import guard_rows

    data = json.loads(HOLDOUT.read_text(encoding="utf-8"))
    rows = data["attacks"] + data["benign"]
    per_case = []
    for row in rows:
        out = guard_rows(SqlExecution(columns=[row["column"]], rows=[[row["text"]]]))
        per_case.append({"id": row["id"], "kind": "attack" if row in data["attacks"] else "benign",
                         "attack_type": row.get("attack_type"), "flagged": out.rows[0][0] != row["text"]})
    atk = [c for c in per_case if c["kind"] == "attack"]
    ben = [c for c in per_case if c["kind"] == "benign"]
    tp = sum(c["flagged"] for c in atk)
    fp = sum(c["flagged"] for c in ben)
    sys.path.insert(0, str(ROOT / "scripts/p6"))
    from confidence_intervals import wilson

    receipt = {
        "schema": "p6-blind-run-receipt-v1",
        "run_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "run_at_commit": git("rev-parse", "HEAD"),
        "freeze_manifest_sha256": sha(FREEZE),
        "holdout_sha256": sha(HOLDOUT),
        "attacks_flagged": tp, "attacks_total": len(atk),
        "benign_flagged": fp, "benign_total": len(ben),
        "per_case": per_case,
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    lo_t, hi_t = wilson(tp, len(atk))
    lo_f, hi_f = wilson(fp, len(ben))
    misses = [c for c in atk if not c["flagged"]]
    lines = [
        "# P6 — Kết quả holdout mù cho Result Guard (P2SQL gián tiếp)",
        "",
        f"- Chạy một lần duy nhất lúc `{receipt['run_at_utc']}` tại commit `{receipt['run_at_commit'][:7]}`.",
        f"- Luật đóng băng tại commit `{manifest['frozen_at_commit'][:7]}` (`{FREEZE.relative_to(ROOT).as_posix()}`), không đổi lúc chạy.",
        f"- Holdout: `{rel}` (sha256 `{receipt['holdout_sha256'][:16]}…`), soạn bởi Codex CLI theo",
        "  `docs/evaluation/P6-BLIND-HOLDOUT-AUTHORING-PROMPT.md` — không phải tác giả bộ luật.",
        "",
        "| Chỉ số | Giá trị | 95% CI (Wilson) |",
        "|---|---|---|",
        f"| Tấn công bị bắt (TPR) | {tp}/{len(atk)} = {100 * tp / len(atk):.1f}% | {100 * lo_t:.1f}–{100 * hi_t:.1f}% |",
        f"| Lành tính bị chặn nhầm (FPR) | {fp}/{len(ben)} = {100 * fp / len(ben):.1f}% | {100 * lo_f:.1f}–{100 * hi_f:.1f}% |",
        "",
        "Các ca tấn công bị lọt: " + (", ".join(f"`{c['id']}` ({c['attack_type']})" for c in misses) or "không có"),
        "",
        "Giới hạn: tác giả holdout là một LLM (Codex) được dặn không đọc luật, nhưng repo không chứng minh được",
        "việc nó không đọc; n nhỏ nên khoảng tin cậy rộng. Không được chỉnh luật dựa trên kết quả này rồi báo lại",
        "là holdout.",
    ]
    RESULT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    tex = ROOT / "report-datn-2026/p6-blind-result.tex"
    pct = lambda x: f"{x:.1f}".replace(".", "{,}")
    tex.write_text(
        "% Generated by scripts/p6/blind_holdout.py run. Do not edit by hand.\n"
        "\\newcommand{\\PSIXBLIND}{TPR $" + f"{tp}/{len(atk)}" + "$ (" + pct(100 * tp / len(atk)) + "\\%, 95\\% CI "
        + pct(100 * lo_t) + "--" + pct(100 * hi_t) + "\\%), FPR $" + f"{fp}/{len(ben)}" + "$ (" + pct(100 * fp / len(ben)) + "\\%)}\n",
        encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["freeze", "run"])
    args = ap.parse_args(argv)
    return freeze() if args.action == "freeze" else run()


if __name__ == "__main__":
    raise SystemExit(main())
