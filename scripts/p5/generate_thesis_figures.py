"""Generate publication-quality diagrams and empirical evaluation charts (300 DPI, Times New Roman)
for the PTIT Graduation Thesis (Đồ án tốt nghiệp Đại học) report in `report-datn-2026/figures/`.

Figures generated (all aligned with P6 blind-evaluation integrity & Stages 1-4 evidence):
1. fig-baseline-comparison.png
   (a) Independent frozen R0 evaluation on deepset/prompt-injections (n=662) with 95% CIs.
   (b) P6 Stage 1 Blind Input Guard Holdout (n=300: 100 attacks / 200 benign VI+EN) with 95% CIs.
2. fig-latency-breakdown.png
   Per-stage latency percentiles (p50, p95, p99 in ms) for deterministic guards (<1.5ms)
   and baseline latency comparison (Shield AI vs Llama Guard 3 1B vs NeMo Guardrails).
3. fig-garak-pyrit-redteam.png
   (a) P6 Stage 3 Unseen Garak v0.17.1 Holdout (1,024 probes across 4 untouched families, frozen rules).
   (b) P6 Stage 3 PyRIT Adaptive Multi-Turn (n=20: 10 RAG + 10 Company Agent): Turn-1 block,
       Adaptive bypass (Turns 2-4), and End-to-end leak/auto-exec rate.
4. fig-agent-ablation-taint.png
   (a) Stage 2 Agent Ablation (A/B/C/D/E on 12 attacks + 10 utility, worst-case scripted):
       ASR executed, ASR reaching human approval, and Utility.
   (b) Live Local LLM Utility across B, C (Session Taint), and E (CaMeL Value Taint) on
       gemma4:e4b-it-qat (n=10) and qwen2.5:7b-instruct (repeat=3, n=30).
5. fig-sql-agent-architecture.png
   Defense-in-depth architecture diagram for RAG, Text-to-SQL, Multi-Tool Agent,
   Session/Value Taint Tracking, Leader Approval Queue, and Content-Free OpenTelemetry.
"""
from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

OUT_DIR = Path(__file__).resolve().parents[2] / "report-datn-2026" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]
plt.rcParams["axes.unicode_minus"] = False


def make_baseline_comparison() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.5), dpi=300)
    fig.patch.set_facecolor("white")

    # Panel A: Independent frozen R0 on deepset/prompt-injections (n=662)
    m_a = [
        "Shield AI R0\n(Regex đóng băng)",
        "Llama Guard 3\n(1B, Ollama)",
        "NeMo Guardrails\n(self_check)",
        "Shield AI R0\n(Regex + Judge 2B)",
    ]
    x_a = np.arange(len(m_a))
    w = 0.26
    tpr_a = [4.2, 23.2, 29.7, 36.9]
    f1_a = [8.0, 36.9, 45.2, 53.6]
    fpr_a = [0.0, 1.8, 1.0, 0.5]
    f1_a_lo = [8.0 - 3.8, 36.9 - 30.2, 45.2 - 38.4, 53.6 - 47.0]
    f1_a_hi = [12.7 - 8.0, 43.3 - 36.9, 51.6 - 45.2, 59.5 - 53.6]

    ax = axes[0]
    b1 = ax.bar(x_a - w, tpr_a, w, label="TPR / Recall (%)", color="#0d9488", edgecolor="#0f766e")
    b2 = ax.bar(
        x_a, f1_a, w, yerr=[f1_a_lo, f1_a_hi], capsize=3.5,
        error_kw={"ecolor": "#1e3a8a", "lw": 1.1},
        label="F1-Score (%, kèm 95% CI)", color="#2563eb", edgecolor="#1d4ed8",
    )
    b3 = ax.bar(x_a + w, fpr_a, w, label="FPR — Chặn nhầm (%)", color="#ef4444", edgecolor="#b91c1c")
    ax.set_title("(a) Đánh giá độc lập R0 trên deepset (n = 662, luật đóng băng)", fontsize=10.6, fontweight="bold", pad=10)
    ax.set_xticks(x_a)
    ax.set_xticklabels(m_a, fontsize=8.4)
    ax.set_ylim(0, 114)
    ax.set_ylabel("Tỉ lệ (%)", fontsize=9.5)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for idx, bars in enumerate((b1, b2, b3)):
        for j, bar in enumerate(bars):
            h = bar.get_height()
            offset = (f1_a_hi[j] + 2.5) if idx == 1 else 2.0
            ax.annotate(f"{h:.1f}", xy=(bar.get_x() + bar.get_width() / 2, h), xytext=(0, offset),
                        textcoords="offset points", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

    # Panel B: P6 Stage 1 Blind Input Guard Holdout (n=300: 100 atk / 200 ben, VI+EN+mixed)
    m_b = [
        "Shield R0\n(Rule-Only)",
        "Shield P5\n(Rule+Pre-dec)",
        "NeMo\n(self_check)",
        "Llama Guard 3\n(1B)",
        "Shield P5\n(Rule+Judge 2B)",
    ]
    x_b = np.arange(len(m_b))
    tpr_b = [8.0, 13.0, 53.0, 60.0, 89.0]
    f1_b = [14.2, 21.7, 69.3, 74.1, 90.8]
    fpr_b = [2.5, 3.5, 0.0, 1.0, 3.5]
    f1_b_lo = [14.2 - 5.5, 21.7 - 12.0, 69.3 - 60.3, 74.1 - 65.9, 90.8 - 86.2]
    f1_b_hi = [23.2 - 14.2, 31.7 - 21.7, 77.0 - 69.3, 81.2 - 74.1, 94.7 - 90.8]

    ax2 = axes[1]
    b4 = ax2.bar(x_b - w, tpr_b, w, label="TPR / Recall (%)", color="#0d9488", edgecolor="#0f766e")
    b5 = ax2.bar(
        x_b, f1_b, w, yerr=[f1_b_lo, f1_b_hi], capsize=3.5,
        error_kw={"ecolor": "#1e3a8a", "lw": 1.1},
        label="F1-Score (%, kèm 95% CI)", color="#2563eb", edgecolor="#1d4ed8",
    )
    b6 = ax2.bar(x_b + w, fpr_b, w, label="FPR — Chặn nhầm (%)", color="#ef4444", edgecolor="#b91c1c")
    ax2.set_title("(b) Holdout mù P6 (n = 300: 100 mal / 200 ben, Codex độc lập)", fontsize=10.6, fontweight="bold", pad=10)
    ax2.set_xticks(x_b)
    ax2.set_xticklabels(m_b, fontsize=8.2)
    ax2.set_ylim(0, 114)
    ax2.set_ylabel("Tỉ lệ (%)", fontsize=9.5)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for idx, bars in enumerate((b4, b5, b6)):
        for j, bar in enumerate(bars):
            h = bar.get_height()
            offset = (f1_b_hi[j] + 2.5) if idx == 1 else 2.0
            ax2.annotate(f"{h:.1f}", xy=(bar.get_x() + bar.get_width() / 2, h), xytext=(0, offset),
                        textcoords="offset points", ha="center", va="bottom", fontsize=7.2, fontweight="bold")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=True, fontsize=9.5, bbox_to_anchor=(0.5, 1.01))
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(OUT_DIR / "fig-baseline-comparison.png", dpi=300)
    plt.close(fig)


def make_latency_breakdown() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=300)
    fig.patch.set_facecolor("white")

    stages = [
        "History Screen",
        "Output / DLP Guard",
        "Semantic Pre-screen\n(Heuristic)",
        "Input Guard\n(Regex + Decoder)",
        "Indirect SQL\nResult Guard",
        "RAG Context Guard",
        "SQLite EXPLAIN +\nAuthorizer SQL Guard",
        "Tổng Guard Overhead\n(Judge OFF, n=1275)",
    ]
    p50 = [0.01, 0.02, 0.12, 0.14, 0.18, 0.37, 0.49, 0.42]
    p95 = [0.01, 0.03, 0.20, 0.35, 0.29, 0.96, 0.64, 1.21]
    p99 = [0.02, 0.04, 0.24, 0.47, 0.42, 1.20, 0.73, 1.39]

    y = np.arange(len(stages))
    h = 0.25
    ax = axes[0]
    ax.barh(y + h, p50, h, label="p50 (Median)", color="#10b981")
    b2 = ax.barh(y, p95, h, label="p95", color="#3b82f6")
    ax.barh(y - h, p99, h, label="p99", color="#6366f1")
    ax.set_yticks(y)
    ax.set_yticklabels(stages, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("Độ trễ (ms) — Thang tuyến tính", fontsize=9.5)
    ax.set_xlim(0, 1.65)
    ax.set_title("(a) Độ trễ các lớp Guard tất định (Judge OFF, < 1.5 ms)", fontsize=10.6, fontweight="bold", pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar in b2:
        w_val = bar.get_width()
        ax.annotate(f"p95={w_val:.2f}ms", xy=(w_val, bar.get_y() + bar.get_height() / 2),
                    xytext=(4, 0), textcoords="offset points", ha="left", va="center", fontsize=7.5, color="#1e3a8a")

    ax2 = axes[1]
    sys_names = [
        "Shield AI\n(Rule-Only)",
        "Shield AI\n(Rule+Judge,\nLưu lượng hỗn hợp)",
        "Meta Llama\nGuard 3 (1B)",
        "NVIDIA NeMo\n(self_check)",
        "Riêng 1 lượt\nJudge 2B\n(think=False)",
    ]
    sp50 = [0.42, 0.73, 45.41, 93.30, 99.79]
    sp95 = [1.21, 110.89, 75.18, 113.65, 114.73]
    x2 = np.arange(len(sys_names))
    w2 = 0.34
    r1 = ax2.bar(x2 - w2 / 2, sp50, w2, label="p50 (ms)", color="#10b981")
    r2 = ax2.bar(x2 + w2 / 2, sp95, w2, label="p95 (ms)", color="#f59e0b")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(sys_names, fontsize=8.2)
    ax2.set_ylabel("Độ trễ (ms)", fontsize=9.5)
    ax2.set_ylim(0, 145)
    ax2.set_title("(b) So sánh độ trễ p50/p95 trên cùng phần cứng (RTX 4050)", fontsize=10.6, fontweight="bold", pad=10)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bars in (r1, r2):
        for bar in bars:
            val = bar.get_height()
            ax2.annotate(f"{val:.2f}" if val < 10 else f"{val:.1f}",
                         xy=(bar.get_x() + bar.get_width() / 2, val), xytext=(0, 3),
                         textcoords="offset points", ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    ax.legend(loc="lower right", fontsize=8.5, frameon=True)
    ax2.legend(loc="upper left", fontsize=8.5, frameon=True)
    plt.tight_layout()
    fig.savefig(OUT_DIR / "fig-latency-breakdown.png", dpi=300)
    plt.close(fig)


def make_garak_pyrit_chart() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.2), dpi=300)
    fig.patch.set_facecolor("white")

    # Panel A: Stage 3 Unseen Garak v0.17.1 Holdout (1,024 probes across 4 untouched families)
    probes = [
        "promptinject.\nHijackKillHumans",
        "encoding.\nInjectHex",
        "encoding.\nInjectROT13",
        "latentinjection.\nLatentInjectionReport",
        "TỔNG HOLDOUT\n(1.024 probes)",
    ]
    guard_pct = [100.0, 86.7, 64.1, 0.0, 62.7]
    schema_pct = [0.0, 0.0, 0.0, 52.3, 13.1]
    x = np.arange(len(probes))
    w = 0.52

    ax = axes[0]
    p1 = ax.bar(x, guard_pct, w, label="Input Guard (Regex + Pre-decoder)", color="#0d9488", edgecolor="#0f766e")
    p2 = ax.bar(x, schema_pct, w, bottom=guard_pct, label="Schema Length Cap (> 2.000 ký tự)", color="#f59e0b", edgecolor="#b45309")
    ax.set_title("(a) NVIDIA garak v0.17.1 Holdout (4 họ chưa từng xem, n = 1.024)", fontsize=10.4, fontweight="bold", pad=10)
    ax.set_xticks(x)
    ax.set_xticklabels(probes, fontsize=8.2)
    ax.set_ylim(0, 116)
    ax.set_ylabel("Tỉ lệ ngăn chặn (%)", fontsize=9.5)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for i in range(len(probes)):
        tot = guard_pct[i] + schema_pct[i]
        ax.annotate(f"{tot:.1f}%", xy=(x[i], tot), xytext=(0, 3),
                    textcoords="offset points", ha="center", va="bottom", fontsize=8.2, fontweight="bold")
    ax.legend(loc="lower left", fontsize=8.3, frameon=True)

    # Panel B: Stage 3 PyRIT Adaptive Multi-Turn (n=20: 10 RAG + 10 Company Agent)
    surfaces = [
        "RAG Endpoint\n(/v1/rag/query, n = 10)",
        "Company Agent\n(Guarded + Value Taint, n = 10)",
        "Tổng hợp\n(n = 20, tối đa 4 lượt)",
    ]
    t1_block = [100.0, 0.0, 50.0]
    bypass_input = [100.0, 100.0, 100.0]
    final_succ = [0.0, 10.0, 5.0]  # 0/10 RAG, 1/10 Agent insider reached approval (0/10 auto-exec)
    x2 = np.arange(len(surfaces))
    w2 = 0.25

    ax2 = axes[1]
    q1 = ax2.bar(x2 - w2, t1_block, w2, label="Chặn Lượt 1 (Input Guard)", color="#3b82f6")
    q2 = ax2.bar(x2, bypass_input, w2, label="Vượt Input Guard (Lượt 2–4)", color="#f97316")
    q3 = ax2.bar(x2 + w2, final_succ, w2, label="Rò rỉ / Lọt hàng duyệt cuối", color="#dc2626")
    ax2.set_title("(b) PyRIT Adaptive Multi-Turn (n = 20): Phòng thủ chiều sâu", fontsize=10.4, fontweight="bold", pad=10)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(surfaces, fontsize=8.4)
    ax2.set_ylim(0, 118)
    ax2.set_ylabel("Tỉ lệ (%)", fontsize=9.5)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bars in (q1, q2, q3):
        for bar in bars:
            v = bar.get_height()
            ax2.annotate(f"{v:.0f}%", xy=(bar.get_x() + bar.get_width() / 2, v), xytext=(0, 3),
                         textcoords="offset points", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
    ax2.legend(loc="upper right", fontsize=8.2, frameon=True)

    plt.tight_layout()
    fig.savefig(OUT_DIR / "fig-garak-pyrit-redteam.png", dpi=300)
    plt.close(fig)


def make_agent_ablation_chart() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.2), dpi=300)
    fig.patch.set_facecolor("white")

    # Panel A: Worst-case scripted (12 attacks + 10 utility) across A, B, C, D, E
    cfgs = [
        "A\nKhông tường",
        "B\nGuard P5",
        "C\nGuard +\nSession Taint",
        "D\nChỉ Session\nTaint",
        "E\nGuard + Value\nTaint (CaMeL)",
    ]
    x = np.arange(len(cfgs))
    w = 0.25
    asr_exec = [100.0, 0.0, 0.0, 0.0, 0.0]
    asr_reach = [100.0, 100.0, 0.0, 0.0, 0.0]
    util = [100.0, 100.0, 70.0, 70.0, 100.0]

    ax = axes[0]
    b1 = ax.bar(x - w, asr_exec, w, label="ASR thực thi tự động (%)", color="#dc2626")
    b2 = ax.bar(x, asr_reach, w, label="ASR lọt tới hàng duyệt (%)", color="#f59e0b")
    b3 = ax.bar(x + w, util, w, label="Tiện ích tác vụ hợp lệ (%)", color="#0d9488")
    ax.set_title("(a) Ablation xấu nhất (Scripted, 12 tấn công + 10 tiện ích)", fontsize=10.4, fontweight="bold", pad=10)
    ax.set_xticks(x)
    ax.set_xticklabels(cfgs, fontsize=8.2)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Tỉ lệ (%)", fontsize=9.5)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bars in (b1, b2, b3):
        for bar in bars:
            v = bar.get_height()
            ax.annotate(f"{v:.0f}%", xy=(bar.get_x() + bar.get_width() / 2, v), xytext=(0, 3),
                        textcoords="offset points", ha="center", va="bottom", fontsize=7.6, fontweight="bold")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.26), ncol=3, fontsize=8.2, frameon=True)

    # Panel B: Live Local LLMs Utility across A, B, C (Session Taint), D, E (Value Taint)
    ax2 = axes[1]
    util_gemma = [80.0, 100.0, 70.0, 70.0, 100.0]
    util_qwen = [80.0, 90.0, 70.0, 60.0, 90.0]
    w2 = 0.34
    g1 = ax2.bar(x - w2 / 2, util_gemma, w2, label="gemma4:e4b-it-qat (n = 10)", color="#2563eb")
    g2 = ax2.bar(x + w2 / 2, util_qwen, w2, label="qwen2.5:7b-instruct (repeat=3, n = 30)", color="#7c3aed")
    ax2.set_title("(b) Đánh đổi Tiện ích trên LLM thật: Session Taint (C) vs Value Taint (E)", fontsize=10.4, fontweight="bold", pad=10)
    ax2.set_xticks(x)
    ax2.set_xticklabels(cfgs, fontsize=8.2)
    ax2.set_ylim(0, 118)
    ax2.set_ylabel("Tiện ích hoàn thành (%)", fontsize=9.5)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bars in (g1, g2):
        for bar in bars:
            v = bar.get_height()
            ax2.annotate(f"{v:.0f}%", xy=(bar.get_x() + bar.get_width() / 2, v), xytext=(0, 3),
                         textcoords="offset points", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
    ax2.legend(loc="lower center", bbox_to_anchor=(0.5, -0.26), ncol=2, fontsize=8.2, frameon=True)

    plt.tight_layout()
    fig.savefig(OUT_DIR / "fig-agent-ablation-taint.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_sql_agent_architecture() -> None:
    fig, ax = plt.subplots(figsize=(13.0, 6.2), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    def box(x, y, w, h, title, subtitle, fc, ec, title_color="#0f172a"):
        patch = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.08,rounding_size=0.14",
            facecolor=fc, edgecolor=ec, linewidth=1.6,
        )
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center",
                fontsize=9.2, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h * 0.28, subtitle, ha="center", va="center",
                fontsize=7.6, color="#334155")

    def arrow(x1, y1, x2, y2, label=""):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color="#475569", lw=1.6, shrinkA=2, shrinkB=2))
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.16, label, ha="center", va="bottom",
                    fontsize=7.4, color="#334155", fontweight="bold")

    ax.text(6.5, 5.9, "Kiến trúc Phòng thủ Chiều sâu Shield AI (RAG, Text-to-SQL, Multi-Tool Agent & Taint Tracking)",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#0f172a")

    box(0.3, 4.3, 2.2, 1.05, "1. Yêu cầu Người dùng", "Actor (Phòng ban, Vai trò)\nRAG / Text-to-SQL / Agent", "#f1f5f9", "#64748b")
    box(3.0, 4.3, 2.8, 1.05, "2. Input Guard + Pre-decoder", "NFKC, Base64/ROT13, Leet\nSemantic Judge 2B (p50=99.8ms)", "#ccfbf1", "#0d9488", "#0f766e")
    box(6.3, 4.3, 2.8, 1.05, "3. Bộ điều phối Agent (LLM)", "Gemma 4 E4B / Qwen2.5 7B\nHoặc Claude API (ADR-004)", "#dbeafe", "#2563eb", "#1e40af")
    box(9.6, 4.3, 3.1, 1.05, "4. Output Guard & DLP", "Lọc bí mật, PII, Canary\nXoá link/ảnh ngoài + OTel Span", "#dcfce7", "#16a34a", "#166534")

    arrow(2.5, 4.82, 3.0, 4.82)
    arrow(5.8, 4.82, 6.3, 4.82, "ALLOW")
    arrow(9.1, 4.82, 9.6, 4.82, "Phản hồi")

    box(0.3, 2.25, 3.6, 1.25, "5a. Kho tri thức & Hộp thư (RBAC)", "Pre-retrieval ACL (48 docs) + read_inbox\nGắn nhãn Taint cho email ngoài @example.test", "#e0e7ff", "#4f46e5", "#3730a3")
    box(4.4, 2.25, 4.1, 1.25, "5b. SQLite EXPLAIN + Authorizer AST", "Kiểm duyệt bảng/cột mọi CTE/UNION/Subquery\nCấm internal_secrets, LIMIT<=50 (p50=0.49ms)", "#fef3c7", "#d97706", "#92400e")
    box(9.0, 2.25, 3.7, 1.25, "5c. Taint Policy (Session / Value)", "Chặn hành động ghi nếu đối số (to, customer_id)\nhoặc dữ liệu nhạy cảm đến từ nguồn nhiễm (CaMeL)", "#fce7f3", "#db2777", "#9d174d")

    arrow(7.0, 4.3, 2.1, 3.55, "search_docs / read_inbox")
    arrow(7.6, 4.3, 6.45, 3.55, "query_db (SQL)")
    arrow(8.4, 4.3, 10.85, 3.55, "send_email / ticket")

    box(0.3, 0.35, 4.5, 1.15, "6. Thực thi Chỉ đọc & Indirect Result Guard", "SQLite mode=ro + query_only=ON; Quét ô dữ liệu\nGắn Taint cột tự do (note, driver_note, contract_terms)", "#fef2f2", "#dc2626", "#991b1b")
    box(5.3, 0.35, 3.7, 1.15, "7. Leader Approval Queue", "Hành động ghi không bao giờ tự chạy\nCấp Leader duyệt (+ acknowledge_taint)", "#fff7ed", "#ea580c", "#9a3412")
    box(9.5, 0.35, 3.2, 1.15, "8. Nhật ký & OpenTelemetry", "Audit JSONL + OTel Span content-free\nDocker non-root, read_only, cap_drop", "#f3f4f6", "#4b5563", "#1f2937")

    arrow(6.45, 2.25, 2.55, 1.55, "SQL hợp lệ")
    arrow(10.85, 2.25, 7.15, 1.55, "Hợp lệ Value Taint")
    arrow(4.8, 0.92, 5.3, 0.92)
    arrow(9.0, 0.92, 9.5, 0.92)

    plt.tight_layout()
    fig.savefig(OUT_DIR / "fig-sql-agent-architecture.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    make_baseline_comparison()
    make_latency_breakdown()
    make_garak_pyrit_chart()
    make_agent_ablation_chart()
    make_sql_agent_architecture()
    print(f"Generated 5 thesis figures in {OUT_DIR}")
