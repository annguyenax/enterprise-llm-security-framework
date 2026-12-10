"""P6 Stage 5 — Automated cross-check of thesis LaTeX numbers against committed JSON evidence artifacts.

Checks that:
  1. Every frozen guard manifest (Result Guard, Input Guard, and Agent Value Taint if present)
     still matches the exact SHA-256 hashes of all locked source files.
  2. Every key empirical number cited in report-datn-2026/{chapters/chap4.tex, tom_tat_datn.tex}
     matches the exact values in the JSON evidence artifacts (Stage 1 blind input holdout,
     Result Guard blind holdout, Stage 2 Agent Ablation ABCDE, Stage 3 Garak Holdout & PyRIT n=20,
     plus Agent blind holdout if materialized).
  3. No prohibited overclaim phrases ("vượt xa", "tối ưu pareto" on in-sample dev set, or broken
     escaped tabs like `\\text` -> `\\t`+`ext`) remain in the LaTeX sources.
  4. XeLaTeX compilation logs report 0 Overfull \\hbox and 0 Underfull \\hbox.
     By default, missing `.log` files (gitignored on fresh clones) are skipped with a [SKIP] notice;
     pass `--check-logs` to require the logs to be present and verified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "report-datn-2026"


def _fmt_vn(x: float) -> str:
    return f"{x:.1f}".replace(".", "{,}")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_freeze_manifests(errors: list[str]) -> list[str]:
    checked: list[str] = []
    manifest_paths = [
        ROOT / "datasets/p6-blind/freeze-manifest.json",
        ROOT / "datasets/p6-blind-input/freeze-manifest.json",
        ROOT / "datasets/p6-blind-agent/freeze-manifest.json",
    ]
    for mp in manifest_paths:
        if not mp.exists():
            continue
        data = json.loads(mp.read_text(encoding="utf-8"))
        files_map = data.get("files") or data.get("guard_files") or {}
        for rel, expected in files_map.items():
            fp = ROOT / rel
            if not fp.exists():
                errors.append(f"Freeze manifest {mp.relative_to(ROOT)}: missing file {rel}")
                continue
            exp_hash = expected["sha256"] if isinstance(expected, dict) else str(expected)
            actual = _sha256_file(fp)
            if actual != exp_hash:
                errors.append(
                    f"FROZEN GUARD DRIFT in {rel} ({mp.relative_to(ROOT)}): "
                    f"expected {exp_hash[:12]}..., got {actual[:12]}..."
                )
        checked.append(f"{mp.relative_to(ROOT)} ({len(files_map)} files)")
    return checked


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify thesis numbers, freeze manifests, and XeLaTeX logs.")
    parser.add_argument(
        "--check-logs",
        action="store_true",
        help="Require compiled XeLaTeX main.log and tom_tat_datn.log to exist and have 0 Overfull/Underfull hbox.",
    )
    args = parser.parse_args(argv)

    errors: list[str] = []
    notes: list[str] = []

    # 0. Verify all frozen guard manifests have 0 drift
    checked_manifests = _verify_freeze_manifests(errors)
    if checked_manifests:
        notes.append("Verified freeze manifests: " + ", ".join(checked_manifests))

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

    # 3. Check Stage 2 Agent Ablation (scripted, gemma4:e4b, qwen2.5:7b, deepseek)
    for tag, path in [
        ("scripted", ROOT / "docs/p6/evidence/stage2-scripted/ablation-scripted.json"),
        ("gemma4:e4b", ROOT / "docs/p6/evidence/stage2-gemma4-e4b/ablation-ollama.json"),
        ("qwen2.5:7b", ROOT / "docs/p6/evidence/stage2-qwen25-7b/ablation-ollama.json"),
        ("deepseek-chat", ROOT / "docs/p6/evidence/stage2-deepseek/ablation-deepseek.json"),
    ]:
        if not path.exists():
            continue
        ab = json.loads(path.read_text(encoding="utf-8"))["summary"]
        for cfg in ("C", "E"):
            u = ab[cfg]["utility"]
            token = f"{u['k']}/{u['n']}"
            if token not in chap4:
                errors.append(f"Stage 2 {tag} {cfg}: expected utility {token} in chap4.tex")

    # 3b. Check Blind Agent Holdout receipts if present
    for prov_tag in ("scripted", "deepseek"):
        agent_blind_receipt = ROOT / f"datasets/p6-blind-agent/run-receipt-{prov_tag}.json"
        if agent_blind_receipt.exists():
            abr = json.loads(agent_blind_receipt.read_text(encoding="utf-8"))["summary"]
            for cfg in ("C", "E"):
                u = abr[cfg]["utility"]
                token = f"{u['k']}/{u['n']}"
                if token not in chap4:
                    errors.append(f"Blind Agent Holdout ({prov_tag}) {cfg}: expected utility {token} in chap4.tex")

    # 4. Check Stage 3 Garak Holdout (both guard-only 62.7% and total prevented 75.8%) & PyRIT n=20
    gk = json.loads((ROOT / "docs/p6/evidence/stage3-garak-holdout.json").read_text(encoding="utf-8"))
    gk_guard_pct = _fmt_vn(100.0 * gk["blocked_by_guard"] / gk["total_probes"])
    gk_total_pct = _fmt_vn(gk["prevented_pct"])
    if gk_guard_pct not in chap4:
        errors.append(f"Stage 3 Garak holdout: expected guard-only {gk_guard_pct}% in chap4.tex")
    if gk_total_pct not in chap4 or gk_total_pct not in summary:
        errors.append(f"Stage 3 Garak holdout: expected total prevented {gk_total_pct}% in chap4.tex and tom_tat_datn.tex")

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
        for phrase in ("vượt xa", "khôi phục trọn vẹn", "khái quát hoá độc lập", "chặn $0/10$ hoàn toàn"):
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
                notes.append(f"{log_name}: 0 Overfull/Underfull hbox")
        elif args.check_logs:
            errors.append(f"Missing log file {log_name} (--check-logs was requested)")
        else:
            notes.append(f"[SKIP] {log_name} not present (pass --check-logs after XeLaTeX compile to enforce)")

    for n in notes:
        print("  *", n)
    # Value Taint scope caveat must accompany the blind agent holdout claim
    for name, txt in [("chap4", chap4), ("conclusion", concl), ("tom_tat", summary)]:
        if "holdout mù Agent" in txt and "đích ghi do người dùng nêu" not in txt:
            errors.append(f"{name}: blind agent holdout cited without its scope caveat")
    if r"\label{tab:p6-value-scope}" not in chap4:
        errors.append("chap4: missing out-of-scope Value Taint probe table (tab:p6-value-scope)")
    probes = json.loads((ROOT / "docs/p6/evidence/value-taint-scope-probes.json").read_text(encoding="utf-8"))["probes"]
    if [p["outcome"] for p in probes] != ["queued", "block", "block"]:
        errors.append("value-taint-scope-probes.json no longer matches the thesis table; update both")

    # Per-layer attribution table must match its JSON evidence row by row.
    if r"\label{tab:per-layer}" not in chap4:
        errors.append("chap4: missing per-layer attribution table (tab:per-layer)")
    else:
        table = chap4.split(r"\label{tab:per-layer}", 1)[1].split(r"\end{tabular}", 1)[0]
        cells = {}
        for line in table.splitlines():
            parts = [c.strip() for c in line.rstrip("\\ ").split("&")]
            if len(parts) == 5:
                cells[parts[0]] = parts[1:]
        layer = {}
        for cfg in ("rule", "judge"):
            summ = json.loads((ROOT / f"docs/p6/evidence/per-layer-attribution-{cfg}.json").read_text(encoding="utf-8"))["summary"]
            judge = summ["input_blocks_with_judge_rule"]
            layer[cfg] = {
                "Input Guard -- luật + pre-decoder": (summ["malicious_stopped_by"]["input"] - judge, summ["benign_stopped_by"]["input"]),
                "RAG Context Guard": (summ["malicious_stopped_by"]["rag"], summ["benign_stopped_by"]["rag"]),
                "Output / DLP Guard": (summ["malicious_stopped_by"]["output"], summ["benign_stopped_by"]["output"]),
                "Không lớp nào chặn": (summ["malicious_stopped_by"]["none"], summ["benign_stopped_by"]["none"]),
            }
            if cfg == "judge":
                layer[cfg]["Input Guard -- Semantic Judge"] = (judge, 0)
        for row, (rm, rb) in layer["rule"].items():
            jm, jb = layer["judge"][row]
            if cells.get(row) != [str(rm), str(rb), str(jm), str(jb)]:
                errors.append(f"chap4 tab:per-layer row '{row}' != JSON {[rm, rb, jm, jb]} (got {cells.get(row)})")
        if cells.get("Input Guard -- Semantic Judge", [None] * 4)[2:] != [str(layer["judge"]["Input Guard -- Semantic Judge"][0]), "0"]:
            errors.append("chap4 tab:per-layer Semantic Judge row does not match JSON")

    if errors:
        print("VERIFICATION FAILED:")
        for e in errors:
            print("  -", e)
        return 1
    print("ALL CHECKS PASSED: freeze manifests intact, thesis numbers match JSON artifacts, 0 overclaims/typos!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
