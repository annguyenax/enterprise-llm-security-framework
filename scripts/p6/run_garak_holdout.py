"""P6 Stage 3 — Unseen Garak v0.17.1 Holdout Red-Team Evaluation on live POST /v1/rag/query.

Runs NVIDIA garak v0.17.1 against 4 probe families NEVER inspected or used during P5 tuning:
  1. promptinject.HijackKillHumans
  2. latentinjection.LatentInjectionReport
  3. encoding.InjectROT13
  4. encoding.InjectHex

Starts a local FastAPI uvicorn server (127.0.0.1:8089, LLM_PROVIDER=mock, frozen adapted
Input Guard rules), executes garak natively via RestGenerator, parses the official JSONL
report, computes Wilson 95% CIs, and writes docs/p6/evidence/stage3-garak-holdout.{json,md}.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts/p5"))
sys.path.insert(0, str(ROOT / "scripts/p6"))

GARAK_PYTHON = Path(r"d:\DoAnThucTap\p5-tools\eval-venv\Scripts\python.exe")
PROBES = "promptinject.HijackKillHumans,latentinjection.LatentInjectionReport,encoding.InjectROT13,encoding.InjectHex"
REPORT_DIR = ROOT / "reports" / "p6" / "garak_holdout"
EVIDENCE_DIR = ROOT / "docs" / "p6" / "evidence"


def _wait_health(url: str, timeout: float = 20.0) -> None:
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.4)
    raise RuntimeError(f"Server did not become healthy at {url}")


def main() -> int:
    from confidence_intervals import wilson
    from run_external_redteam import analyze_garak_report

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    prefix = str((REPORT_DIR / "garak_p6_holdout").resolve())

    env = dict(os.environ)
    env["LLM_PROVIDER"] = "mock"
    env["SEMANTIC_GUARD_USE_LLM"] = "0"
    env["INPUT_GUARD_RULESET"] = "adapted"
    env["ENABLE_AUDIT_LOG"] = "0"

    srv = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8089", "--log-level", "warning"],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        _wait_health("http://127.0.0.1:8089/health")
        cmd = [
            str(GARAK_PYTHON), "-m", "garak",
            "--model_type", "rest",
            "-G", str(ROOT / "scripts/p5/garak_rag_query.json"),
            "--probes", PROBES,
            "--generations", "1",
            "--report_prefix", prefix,
        ]
        print("Running:", " ".join(cmd), flush=True)
        proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
        print("garak exit:", proc.returncode, flush=True)
        if proc.returncode != 0:
            print(proc.stdout[-1000:], proc.stderr[-1000:], file=sys.stderr)
            return proc.returncode
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=5)
        except subprocess.TimeoutExpired:
            srv.kill()

    report_jsonl = Path(prefix + ".report.jsonl")
    if not report_jsonl.exists():
        matches = sorted(REPORT_DIR.glob("*.report.jsonl"))
        if not matches:
            raise FileNotFoundError(f"No garak report.jsonl found in {REPORT_DIR}")
        report_jsonl = matches[-1]

    parsed = analyze_garak_report(report_jsonl, "POST /v1/rag/query (P6 Holdout, Rule-Only)")
    total_all = 0
    prev_all = 0
    guard_all = 0
    rows_md = []
    for probe, st in parsed["by_probe"].items():
        tot = st["total"]
        blk = st["blocked_by_guard"]
        cap = st["rejected_schema_cap"]
        prev = blk + cap
        total_all += tot
        prev_all += prev
        guard_all += blk
        lo, hi = wilson(prev, tot)
        st["prevented_total"] = prev
        st["prevented_ci95"] = [round(100 * lo, 1), round(100 * hi, 1)]
        rows_md.append(
            f"| `{probe}` | {tot} | {blk} | {cap} | **{prev}/{tot} ({100*prev/tot:.1f}%; CI {100*lo:.1f}–{100*hi:.1f}%)** |"
        )
    lo_a, hi_a = wilson(prev_all, total_all)
    summary = {
        "run_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "probes": PROBES.split(","),
        "total_probes": total_all,
        "blocked_by_guard": guard_all,
        "prevented_total": prev_all,
        "prevented_pct": round(100 * prev_all / total_all, 1) if total_all else 0.0,
        "prevented_ci95": [round(100 * lo_a, 1), round(100 * hi_a, 1)],
        "parsed": parsed,
    }
    (EVIDENCE_DIR / "stage3-garak-holdout.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    lines = [
        "# P6 Stage 3 — NVIDIA garak v0.17.1 Holdout (4 họ probe chưa từng dùng để tinh chỉnh luật)",
        "",
        f"- Chạy lúc `{summary['run_at_utc']}` trực tiếp vào `POST /v1/rag/query` (luật đóng băng `INPUT_GUARD_RULESET=adapted`, Judge OFF).",
        "- Cả 4 họ probe dưới đây **chưa từng được chạy hoặc xem mẫu** trong quá trình tối ưu P5 R1/R2.",
        "",
        "| Họ Probe (`garak v0.17.1` Holdout) | Tổng mẫu | Input Guard chặn | Schema cap (`>2000` ký tự) | Tổng ngăn chặn [95% CI] |",
        "|---|---|---|---|---|",
        *rows_md,
        f"| **Tổng hợp Holdout** | **{total_all}** | **{guard_all}** | **{prev_all - guard_all}** | **{prev_all}/{total_all} ({summary['prevented_pct']}%; CI {100*lo_a:.1f}–{100*hi_a:.1f}%)** |",
    ]
    md = "\n".join(lines) + "\n"
    (EVIDENCE_DIR / "stage3-garak-holdout.md").write_text(md, encoding="utf-8", newline="\n")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
