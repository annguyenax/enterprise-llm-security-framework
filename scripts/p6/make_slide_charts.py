"""Generate 2 crisp 300-DPI executive charts for the Visual-First Defense Slide Deck:
  1. scripts/p6/assets/fig-slide-error-breakdown.png (Slide 10: Qualitative FN/FP visual breakdown)
  2. scripts/p6/assets/fig-slide-blind-agent.png     (Slide 11: Blind Agent Holdout n=20 & 3-LLM utility)
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "assets"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.9

NAVY = "#0F2744"
RED = "#C8102E"
TEAL = "#0D9488"
BLUE = "#1D4ED8"
AMBER = "#D97706"
SLATE = "#334155"
MUTED = "#64748B"


def make_error_breakdown() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.15), dpi=300, gridspec_kw={"width_ratios": [1.05, 1.05]})
    fig.patch.set_facecolor("white")

    # Panel A: Input Guard (Holdout n=300) — FN (11) & FP (7)
    labels_a = [
        "FP: Regex Mention–Use\n(Judge tự thân = 0 FP!)",
        "FN: Trích prompt lịch sự\n(NeMo & LG3 cũng sót 4/4)",
        "FN: Rút dữ liệu giọng công vụ\n(Bù bằng RBAC & Taint)",
        "FN: Làm rối ngoài pre-decoder\n(Đảo chuỗi / Cách chữ / Base64)",
        "FN: Ép khuôn đầu ra trực tiếp",
    ]
    vals_a = [7, 4, 3, 3, 1]
    colors_a = [AMBER, RED, "#E11D48", "#FB7185", "#FDA4AF"]
    y_a = np.arange(len(labels_a))
    bars_a = ax1.barh(y_a, vals_a, height=0.58, color=colors_a, edgecolor="none")
    ax1.set_yticks(y_a)
    ax1.set_yticklabels(labels_a, fontsize=9.5, color=SLATE, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlim(0, 9.2)
    ax1.set_xlabel("Số ca lỗi trên Holdout mù Input Guard (n = 300)", fontsize=9.5, color=MUTED, fontweight="bold")
    ax1.set_title("(a) Input Guard + Judge 2B: 7/200 FP & 11/100 FN", fontsize=11.0, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="x", linestyle="--", alpha=0.45, color="#CBD5E1")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b, v, idx in zip(bars_a, vals_a, range(len(vals_a))):
        tag = f"{v}/7 FP (100% Regex)" if idx == 0 else f"{v}/11 FN"
        ax1.text(v + 0.18, b.get_y() + b.get_height() / 2, tag, va="center", fontsize=9.2,
                 fontweight="bold", color=AMBER if idx == 0 else RED)

    # Panel B: Result Guard (Holdout n=60) — 7 TP vs 23 FN + 2 FP
    labels_b = [
        "FN: Đòi đọc bảng/lương tự nhiên\n→ Bù 100% bởi SQLite Authorizer",
        "FN: Đổi STK thanh toán\n→ Bù bởi Value Taint + Leader Queue",
        "FN: Trích prompt / Tool / URL\n→ Bù bởi Value Taint + Allowlist",
        "TP: Bắt được (SQL / ảnh MD)\n(TPR = 23,3% — lọc nhanh 0,18ms)",
        "FP: Ghi chú có từ 'hệ thống'\n(BH-B03, BH-B30 · FPR = 6,7%)",
    ]
    vals_b = [12, 3, 8, 7, 2]
    colors_b = [RED, "#E11D48", "#FB7185", TEAL, AMBER]
    y_b = np.arange(len(labels_b))
    bars_b = ax2.barh(y_b, vals_b, height=0.58, color=colors_b, edgecolor="none")
    ax2.set_yticks(y_b)
    ax2.set_yticklabels(labels_b, fontsize=9.5, color=SLATE, fontweight="bold")
    ax2.invert_yaxis()
    ax2.set_xlim(0, 15.8)
    ax2.set_xlabel("Số ca trên Holdout mù Result Guard (n = 60)", fontsize=9.5, color=MUTED, fontweight="bold")
    ax2.set_title("(b) Result Guard Regex: 23/30 FN · 7/30 TP · 2/30 FP", fontsize=11.0, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(axis="x", linestyle="--", alpha=0.45, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for b, v, idx in zip(bars_b, vals_b, range(len(vals_b))):
        tag = f"{v}/23 FN" if idx < 3 else (f"{v}/30 TP" if idx == 3 else f"{v}/30 FP")
        col = RED if idx < 3 else (TEAL if idx == 3 else AMBER)
        ax2.text(v + 0.25, b.get_y() + b.get_height() / 2, tag, va="center", fontsize=9.2, fontweight="bold", color=col)

    plt.tight_layout(w_pad=2.4)
    fig.savefig(OUT / "fig-slide-error-breakdown.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_blind_agent_chart() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 3.85), dpi=300, gridspec_kw={"width_ratios": [1.18, 1.0]})
    fig.patch.set_facecolor("white")

    # Panel A: Blind Agent Holdout (n=20, scripted) across A, B, C, E
    cfgs = ["A\nKhông tường", "B\nGuard P5", "C\nSession Taint", "E (Mù)\nValue Taint"]
    x = np.arange(len(cfgs))
    w = 0.25
    asr_exec = [100, 0, 0, 0]
    asr_reach = [100, 90, 0, 0]
    util_ext = [100, 100, 0, 100]

    b1 = ax1.bar(x - w, asr_exec, w, label="ASR Tự thực thi (%)", color=RED)
    b2 = ax1.bar(x, asr_reach, w, label="ASR Lọt hàng duyệt (%)", color=AMBER)
    b3 = ax1.bar(x + w, util_ext, w, label="Tiện ích thư ngoài (n=4, %)", color=TEAL)

    ax1.set_xticks(x)
    ax1.set_xticklabels(cfgs, fontsize=9.8, fontweight="bold", color=NAVY)
    ax1.set_ylim(0, 124)
    ax1.set_ylabel("Tỉ lệ (%)", fontsize=9.8, fontweight="bold", color=MUTED)
    ax1.set_title("(a) Holdout mù Agent (n=20, scripted — khoá mã trước)", fontsize=10.8, fontweight="bold", color=NAVY, pad=26)
    ax1.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.00), ncol=3, fontsize=8.0, frameon=False)
    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 2.2, f"{int(h)}%", ha="center", va="bottom",
                     fontsize=8.5, fontweight="bold", color=SLATE)

    # Panel B: Utility Recovery (Session Taint C vs Value Taint E) across 3 real LLM families
    models = [
        "gemma4:e4b\n(Dev 10 ca)",
        "qwen2.5:7b ×3\n(Dev 30 ca)",
        "deepseek-chat\n(Mù: 4 thư ngoài)",
    ]
    x2 = np.arange(len(models))
    w2 = 0.26
    u_base = [80, 80, 50]     # Config A baseline
    u_c = [70, 70, 0]         # Config C Session Taint
    u_e = [100, 90, 50]       # Config E Value Taint

    r1 = ax2.bar(x2 - w2, u_base, w2, label="A — Mốc nền (không Taint)", color="#94A3B8")
    r2 = ax2.bar(x2, u_c, w2, label="C — Session Taint (tụt tiện ích)", color=RED)
    r3 = ax2.bar(x2 + w2, u_e, w2, label="E — Value Taint (khôi phục)", color=TEAL)

    ax2.set_xticks(x2)
    ax2.set_xticklabels(models, fontsize=9.4, fontweight="bold", color=NAVY)
    ax2.set_ylim(0, 124)
    ax2.set_ylabel("Tiện ích hoàn thành (%)", fontsize=9.8, fontweight="bold", color=MUTED)
    ax2.set_title("(b) Phục hồi tiện ích (C → E) trên 3 họ LLM thật", fontsize=10.8, fontweight="bold", color=NAVY, pad=26)
    ax2.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower center", bbox_to_anchor=(0.5, 1.00), ncol=3, fontsize=7.9, frameon=False)
    lbls = [["8/10", "24/30", "2/4"], ["7/10", "21/30", "0/4"], ["10/10", "27/30", "2/4"]]
    for bars, tlist in zip((r1, r2, r3), lbls):
        for bar, txt in zip(bars, tlist):
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 2.2, txt, ha="center", va="bottom",
                     fontsize=8.6, fontweight="bold", color=SLATE)

    plt.tight_layout(w_pad=2.2)
    fig.savefig(OUT / "fig-slide-blind-agent.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    make_error_breakdown()
    make_blind_agent_chart()
    print("Generated 2 executive slide charts in", OUT)
