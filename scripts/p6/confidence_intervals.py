"""95% confidence intervals for the P5 comparison runs, with provenance labels.

TPR and FPR: Wilson score interval from the confusion counts.
F1: percentile bootstrap (10,000 resamples, fixed seed) by resampling the
per-case outcomes reconstructed from the counts (cases are i.i.d.).

Each run is labelled by ruleset provenance (see P6-RULESET-PROVENANCE.md):
R0 = rules frozen before the external data was inspected (independent);
R1/R2 = rules adapted after inspecting misses on the same data (in-sample).

Usage:
    python scripts/p6/confidence_intervals.py [--out docs/evaluation/P6-CONFIDENCE-INTERVALS.md]
"""
from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = [
    ("20261122T015301Z-383dd6", "R0", "độc lập (luật đóng băng trước khi xem dữ liệu)"),
    ("20261122T022846Z-9371da", "R1", "in-sample (luật thêm sau khi xem lỗi)"),
    ("20261122T030134Z-8c82d5", "R2", "in-sample (luật thêm sau khi xem lỗi)"),
]
Z = 1.959963984540054
B = 10_000


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def f1(tp: int, fp: int, fn: int) -> float:
    return 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)


def bootstrap_f1(c: dict, seed: int) -> tuple[float, float]:
    rng = random.Random(seed)
    outcomes = ["tp"] * c["tp"] + ["fn"] * c["fn"] + ["fp"] * c["fp"] + ["tn"] * c["tn"]
    n = len(outcomes)
    vals = []
    for _ in range(B):
        tp = fp = fn = 0
        for _ in range(n):
            o = outcomes[rng.randrange(n)]
            if o == "tp":
                tp += 1
            elif o == "fp":
                fp += 1
            elif o == "fn":
                fn += 1
        vals.append(f1(tp, fp, fn))
    vals.sort()
    return vals[int(0.025 * B)], vals[int(0.975 * B) - 1]


def pct(x: float) -> str:
    return f"{100 * x:.1f}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/evaluation/P6-CONFIDENCE-INTERVALS.md")
    args = ap.parse_args(argv)
    lines = [
        "# P6 — Khoảng tin cậy 95% cho kết quả P5",
        "",
        "Sinh bởi `scripts/p6/confidence_intervals.py` từ `reports/p5/comparison/*/summary.json`.",
        "TPR/FPR: khoảng Wilson. F1: bootstrap phân vị, 10.000 lần lấy mẫu, seed cố định.",
        "**Chỉ các hàng R0 trên `deepset_*` là kiểm chứng độc lập.** R1/R2 và mọi hàng `v3_425` là in-sample",
        "(xem `P6-RULESET-PROVENANCE.md`).",
        "",
        "| Run | Nguồn gốc | Tập | Phương pháp | TP/mal | FP/ben | TPR % [95% CI] | FPR % [95% CI] | F1 % [95% CI] |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for i, (run_id, label, meaning) in enumerate(RUNS):
        data = json.loads((ROOT / "reports/p5/comparison" / run_id / "summary.json").read_text(encoding="utf-8"))
        for j, s in enumerate(data["summaries"]):
            c = s["counts"]
            tpr = c["tp"] / c["malicious"]
            fpr = c["fp"] / c["benign"]
            lo_t, hi_t = wilson(c["tp"], c["malicious"])
            lo_f, hi_f = wilson(c["fp"], c["benign"])
            f = f1(c["tp"], c["fp"], c["fn"])
            lo_f1, hi_f1 = bootstrap_f1(c, seed=1000 * i + j)
            prov = meaning if s["dataset"] != "v3_425" else "in-sample (tập nội bộ dùng để tối ưu luật)"
            lines.append(
                f"| {label} | {prov} | `{s['dataset']}` | `{s['method_id']}` | {c['tp']}/{c['malicious']} | "
                f"{c['fp']}/{c['benign']} | {pct(tpr)} [{pct(lo_t)}–{pct(hi_t)}] | {pct(fpr)} [{pct(lo_f)}–{pct(hi_f)}] | "
                f"{pct(f)} [{pct(lo_f1)}–{pct(hi_f1)}] |"
            )
    lines += [
        "",
        "## Đọc kết quả",
        "- Trên `deepset_test` (n = 116), khoảng tin cậy rất rộng; chênh lệch giữa các phương pháp R0 cần đọc",
        "  kèm khoảng này, không chỉ điểm ước lượng.",
        "- `v3_425` là dữ liệu nội bộ đã được dùng để tối ưu luật qua nhiều bước → in-sample ở mọi run.",
    ]
    out = ROOT / args.out
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
