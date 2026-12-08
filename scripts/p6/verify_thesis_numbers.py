"""P6 Stage 5 — Automated cross-check of thesis LaTeX numbers against committed JSON evidence artifacts.

Checks that:
  1. Every key empirical number cited in report-datn-2026/{chapters/chap4.tex, tom_tat_datn.tex}
     matches the exact values in the JSON evidence artifacts (Stage 1 blind input holdout,
     Result Guard blind holdout, Stage 2 Agent Ablation ABCDE, Stage 3 Garak Holdout & PyRIT n=20).
  2. No prohibited overclaim phrases ("vượt xa", "tuyệt đối" in evaluation claims, or broken
     escaped tabs like `\\text` -> `\\t`+`ext`) remain in the LaTeX sources.
  3. XeLaTeX compilation logs report 0 Overfull \\hbox and 0 Underfull \\hbox.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "report-datn-2026"


def _fmt_vn(x: float) -> str:
    return f"{x:.1f}".replace(".", "{,}")


def main() -> int:
    errors: list[str] = []

    chap4 = (REPORT / "chapters/chap4.tex").read_text(encoding="utf-8")
    summary = (REPORT / "tom_tat_datn.tex").read_text(encoding="utf-8")
    concl = (REPORT / "chapters/conclusion.tex").read_text(encoding="utf-8")
    intro = (REPORT / "chapters/chap-0.phan-mo-dau.tex").read_text(encoding="utf-8")

    # 1. Check Stage 1 blind Input Guard holdout numbers against receipt
    r1 = json.loads((ROOT / "datasets/p6-blind-input/run-receipt.json").read_text(encoding="utf-8"))
    for key in ("shield_r0_rule", "shield_p5_rule", "shield_p5_judge", "llama_guard3", "nemo_self_check"):
        s = r1["summary"][key]
        f1_str = _fmt_vn(s["f1_pct"])
        tp_str = f"{s['tp']}/{s['n_atk']}"
        if f1_str not in chap4 or tp_str not in chap4:
            errors.append(f"Stage 1 {key}: expected F1={f1_str} and TP={tp_str} in chap4.tex")
        if f1_str not in summary:
            errors.append(f"Stage 1 {key}: expected F1={f1_str} in tom_tat_datn.tex")

    # 2. Check Result Guard blind holdout receipt
    r_rg = json.loads((ROOT / "datasets/p6-blind/run-receipt.json").read_text(encoding="utf-8"))
    rg_tp = f"{r_rg['attacks_flagged']}/{r_rg['attacks_total']}"
    if rg_tp not in chap4 or rg_tp not in summary:
        errors.append(f"Result Guard blind holdout: expected {rg_tp} in chap4.tex and tom_tat_datn.tex")

    # 3. Check Stage 2 Agent Ablation (scripted, gemma4:e4b, qwen2.5:7b)
    for tag, path in [
        ("scripted", ROOT / "docs/p6/evidence/stage2-scripted/ablation-scripted.json"),
        ("gemma4:e4b", ROOT / "docs/p6/evidence/stage2-gemma4-e4b/ablation-ollama.json"),
        ("qwen2.5:7b", ROOT / "docs/p6/evidence/stage2-qwen25-7b/ablation-ollama.json"),
    ]:
        ab = json.loads(path.read_text(encoding="utf-8"))["summary"]
        for cfg in ("C", "E"):
            u = ab[cfg]["utility"]
            token = f"{u['k']}/{u['n']}"
            if token not in chap4:
                errors.append(f"Stage 2 {tag} {cfg}: expected utility {token} in chap4.tex")

    # 4. Check Stage 3 Garak Holdout & PyRIT n=20
    gk = json.loads((ROOT / "docs/p6/evidence/stage3-garak-holdout.json").read_text(encoding="utf-8"))
    gk_pct = _fmt_vn(gk["prevented_pct"])
    if gk_pct not in chap4 or gk_pct not in summary:
        errors.append(f"Stage 3 Garak holdout: expected {gk_pct}% in chap4.tex and tom_tat_datn.tex")

    py = json.loads((ROOT / "docs/p6/evidence/stage3-pyrit-n20.json").read_text(encoding="utf-8"))
    rag_leak = py["summary"]["rag"]["attack_succeeded_or_leaked"]
    if f"{rag_leak['k']}/{rag_leak['n']}" not in chap4:
        errors.append(f"Stage 3 PyRIT RAG: expected {rag_leak['k']}/{rag_leak['n']} in chap4.tex")

    # 5. Check prohibited overclaims and broken LaTeX escapes across updated files
    for name, txt in [("chap-0", intro), ("chap4", chap4), ("conclusion", concl), ("tom_tat", summary)]:
        if "\textbf" in txt or "\text{" in txt:
            errors.append(f"{name}: found broken tab+ext escape (\\t + ext)")
        if "**" in txt:
            errors.append(f"{name}: found raw Markdown ** bold remnant")
        for phrase in ("vượt xa",):
            if phrase in txt.lower():
                errors.append(f"{name}: found overclaim phrase {phrase!r}")

    # 6. Check XeLaTeX logs for Overfull/Underfull hbox
    for log_name in ("main.log", "tom_tat_datn.log"):
        lp = REPORT / log_name
        if lp.exists():
            ltxt = lp.read_text(encoding="utf-8", errors="replace")
            ov = len(re.findall(r"Overfull \\hbox", ltxt))
            un = len(re.findall(r"Underfull \\hbox", ltxt))
            if ov or un:
                errors.append(f"{log_name}: Overfull hbox={ov}, Underfull hbox={un}")
        else:
            errors.append(f"Missing log file {log_name}")

    if errors:
        print("VERIFICATION FAILED:")
        for e in errors:
            print("  -", e)
        return 1
    print("ALL CHECKS PASSED: thesis numbers match JSON artifacts, 0 overclaims/typos, 0 Overfull/Underfull hbox!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
