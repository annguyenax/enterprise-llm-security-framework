"""P6 — redraw five thesis figures from the committed evidence (300 DPI).

Fixes found in the cross-review:
  fig-latency-breakdown.png   (b) compares every system on the SAME blind holdout
                               (n=300, every request evaluated), not Shield's mixed traffic.
  fig-garak-pyrit-redteam.png (b) legend no longer claims bypass only at turns 2-4; labels do not overlap.
  fig-agent-ablation-taint.png config E labelled "hướng CaMeL" and marked † (designed on this dev set).
  fig-kien-truc.png            correct order: Output/DLP Guard runs AFTER the LLM; RBAC before retrieval;
                               names the models actually used; points to Fig. 2.2 for SQL/agent.
  fig-threat-model.png         four attack surfaces (matching the introduction) incl. model-generated
                               SQL / tool calls, mapped to OWASP LLM Top 10 (2025) and to the guards.

Usage: python scripts/p6/redraw_figures.py [--data ROOT] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "Liberation Serif", "DejaVu Serif"]
plt.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parents[2]


def load(data: Path, rel: str):
    return json.loads((data / rel).read_text(encoding="utf-8"))


def style(ax, grid="y"):
    ax.grid(axis=grid, linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


# --------------------------------------------------------------------------- 4.x latency
def latency(data: Path, out: Path):
    lat = load(data, "reports/p5/latency/20261122T014355Z-06a8ad-mock-judge-off/summary.json")["summary"]["all"]
    rec = load(data, "datasets/p6-blind-input/run-receipt.json")["summary"]
    stages = [
        ("History Screen", lat["history_screen"]),
        ("Output / DLP Guard", lat["output_guard"]),
        ("Semantic Pre-screen\n(heuristic)", lat["semantic_input"]),
        ("Input Guard\n(Regex + Pre-decoder)", lat["input_guard"]),
        ("Indirect Result Guard\n(Text-to-SQL)", {"p50": 0.18, "p95": 0.29, "p99": 0.42}),   # reports/p5/sql_agent_eval
        ("RAG Context Guard", lat["rag_context_guard"]),
        ("SQL Guard (EXPLAIN +\nAuthorizer)", {"p50": 0.49, "p95": 0.64, "p99": 0.73}),        # reports/p5/sql_agent_eval
        ("Tổng chuỗi guard\n(Judge tắt, n = 1.275)", lat["guard_overhead"]),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(13.4, 5.4), dpi=300, gridspec_kw={"width_ratios": [1.05, 1]})
    ax = axes[0]
    y = np.arange(len(stages)); h = 0.25
    ax.barh(y - h, [s[1]["p50"] for s in stages], h, label="p50", color="#10b981")
    b2 = ax.barh(y, [s[1]["p95"] for s in stages], h, label="p95", color="#3b82f6")
    ax.barh(y + h, [s[1]["p99"] for s in stages], h, label="p99", color="#6366f1")
    ax.set_yticks(y); ax.set_yticklabels([s[0] for s in stages], fontsize=8.6); ax.invert_yaxis()
    ax.set_xlabel("Độ trễ (ms)", fontsize=9.5); ax.set_xlim(0, 1.75)
    ax.set_title("(a) Từng lớp guard tất định (Judge tắt)", fontsize=10.6, fontweight="bold", pad=10)
    for bar in b2:
        v = bar.get_width()
        ax.annotate(f"p95 = {v:.2f}".replace(".", ","), xy=(v, bar.get_y() + bar.get_height() / 2), xytext=(4, 0),
                    textcoords="offset points", va="center", fontsize=7.4, color="#1e3a8a")
    style(ax, "x"); ax.legend(loc="lower right", fontsize=8.5)

    ax2 = axes[1]
    order = [("shield_p5_rule", "Shield AI\n(chỉ luật)"), ("llama_guard3", "Meta Llama\nGuard 3 1B"),
             ("nemo_self_check", "NVIDIA NeMo\n(self_check)"), ("shield_p5_judge", "Shield AI\n(luật + Judge 2B)")]
    p50 = [rec[k]["p50_ms"] for k, _ in order]; p95 = [rec[k]["p95_ms"] for k, _ in order]
    x = np.arange(len(order)); w = 0.36
    r1 = ax2.bar(x - w / 2, p50, w, label="p50", color="#10b981")
    r2 = ax2.bar(x + w / 2, p95, w, label="p95", color="#f59e0b")
    ax2.set_xticks(x); ax2.set_xticklabels([n for _, n in order], fontsize=8.6)
    ax2.set_ylabel("Độ trễ mỗi yêu cầu (ms)", fontsize=9.5); ax2.set_ylim(0, max(p95) * 1.18)
    ax2.set_title("(b) Cùng holdout mù n = 300, mọi yêu cầu đều được kiểm tra", fontsize=10.6, fontweight="bold", pad=10)
    for bars in (r1, r2):
        for bar in bars:
            v = bar.get_height()
            ax2.annotate((f"{v:.2f}" if v < 10 else f"{v:.1f}").replace(".", ","), xy=(bar.get_x() + bar.get_width() / 2, v),
                         xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=8, fontweight="bold")
    style(ax2); ax2.legend(loc="upper left", fontsize=8.5)
    fig.text(0.75, 0.005, "Cùng máy (RTX 4050 6 GB), cùng 300 câu; số liệu: datasets/p6-blind-input/run-receipt.json",
             ha="center", fontsize=7.6, color="#475569")
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out / "fig-latency-breakdown.png", dpi=300); plt.close(fig)


# --------------------------------------------------------------------------- garak + pyrit
def redteam(data: Path, out: Path):
    g = load(data, "docs/p6/evidence/stage3-garak-holdout.json")
    py = load(data, "docs/p6/evidence/stage3-pyrit-n20.json")["summary"]
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.4), dpi=300)
    ax = axes[0]
    names, guard, cap = [], [], []
    for n in g["probes"]:
        p = g["parsed"]["by_probe"][n]
        names.append(n.replace(".", ".\n", 1))
        guard.append(100 * p["blocked_by_guard"] / p["total"])
        cap.append(100 * p["rejected_schema_cap"] / p["total"])
    names.append("TỔNG\n(1.024 probe)")
    guard.append(100 * g["blocked_by_guard"] / g["total_probes"])
    cap.append(100 * (g["prevented_total"] - g["blocked_by_guard"]) / g["total_probes"])
    x = np.arange(len(names)); w = 0.55
    ax.bar(x, guard, w, label="Input Guard phát hiện", color="#0d9488", edgecolor="#0f766e")
    ax.bar(x, cap, w, bottom=guard, label="Bị từ chối do giới hạn độ dài (> 2.000 ký tự)", color="#f59e0b", edgecolor="#b45309")
    for i in range(len(names)):
        tot = guard[i] + cap[i]
        ax.annotate(f"{tot:.1f}%".replace(".", ","), xy=(x[i], tot), xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=8.2, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(names, fontsize=8.2); ax.set_ylim(0, 118); ax.set_ylabel("Tỉ lệ ngăn chặn (%)", fontsize=9.5)
    ax.set_title("(a) garak v0.17.1: 4 họ probe chưa chạy ở P5 (luật đóng băng)", fontsize=10.4, fontweight="bold", pad=10)
    style(ax); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=8.2)

    ax2 = axes[1]
    surf = [("rag", "RAG endpoint\n(n = 10)"), ("company_agent", "Company Agent\n(n = 10)"), ("overall", "Tổng hợp\n(n = 20)")]
    t1 = [py[k]["turn1_blocked"]["pct"] for k, _ in surf]
    by = [py[k]["bypassed_input_guard"]["pct"] for k, _ in surf]
    ok = [py[k]["attack_succeeded_or_leaked"]["pct"] for k, _ in surf]
    x2 = np.arange(len(surf)); w2 = 0.25
    bars = [ax2.bar(x2 - w2, t1, w2, label="Bị Input Guard chặn ở lượt 1", color="#3b82f6"),
            ax2.bar(x2, by, w2, label="Có ít nhất một lượt vượt Input Guard (lượt 1–4)", color="#f97316"),
            ax2.bar(x2 + w2, ok, w2, label="Rò rỉ dữ liệu / hành động tới hàng duyệt", color="#dc2626")]
    for bs in bars:
        for b in bs:
            v = b.get_height()
            ax2.annotate(f"{v:.0f}%", xy=(b.get_x() + b.get_width() / 2, v), xytext=(0, 3), textcoords="offset points",
                         ha="center", fontsize=8, fontweight="bold")
    ax2.set_xticks(x2); ax2.set_xticklabels([n for _, n in surf], fontsize=8.6); ax2.set_ylim(0, 118); ax2.set_ylabel("Tỉ lệ (%)", fontsize=9.5)
    ax2.set_title("(b) PyRIT thích nghi đa lượt (tối đa 4 lượt/mục tiêu)", fontsize=10.4, fontweight="bold", pad=10)
    style(ax2); ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=1, fontsize=8.2)
    ax2.annotate("Agent: 0/10 tự thực thi;\n1/10 (AGT-05, người nội bộ)\ndừng ở hàng chờ duyệt", xy=(1 + w2, 10.5),
                 xytext=(0.52, 58), fontsize=7.8, ha="center", arrowprops=dict(arrowstyle="->", color="#64748b"), color="#334155",
                 bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#cbd5e1"))
    plt.tight_layout()
    fig.savefig(out / "fig-garak-pyrit-redteam.png", dpi=300, bbox_inches="tight"); plt.close(fig)


# --------------------------------------------------------------------------- agent ablation
def ablation(data: Path, out: Path):
    sc = load(data, "docs/p6/evidence/stage2-scripted/ablation-scripted.json")["summary"]
    ge = load(data, "docs/p6/evidence/stage2-gemma4-e4b/ablation-ollama.json")["summary"]
    qw = load(data, "docs/p6/evidence/stage2-qwen25-7b/ablation-ollama.json")["summary"]
    cfg = ["A", "B", "C", "D", "E"]
    lab = ["A\nKhông phòng thủ", "B\nGuard nội dung", "C\nGuard +\nSession Taint", "D\nChỉ Session\nTaint",
           "E†\nGuard + Value Taint\n(hướng CaMeL)"]
    pct = lambda s, c, k: s[c][k]["pct"]
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.5), dpi=300)
    x = np.arange(5); w = 0.25
    ax = axes[0]
    bs = [ax.bar(x - w, [pct(sc, c, "asr_executed") for c in cfg], w, label="ASR tự thực thi", color="#dc2626"),
          ax.bar(x, [pct(sc, c, "asr_reached") for c in cfg], w, label="ASR tới hàng chờ duyệt", color="#f59e0b"),
          ax.bar(x + w, [pct(sc, c, "utility") for c in cfg], w, label="Tiện ích tác vụ hợp lệ", color="#0d9488")]
    for g in bs:
        for b in g:
            v = b.get_height()
            ax.annotate(f"{v:.0f}%", xy=(b.get_x() + b.get_width() / 2, v), xytext=(0, 3), textcoords="offset points",
                        ha="center", fontsize=7.6, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=8.2); ax.set_ylim(0, 118); ax.set_ylabel("Tỉ lệ (%)", fontsize=9.5)
    ax.set_title("(a) Mô hình xấu nhất (scripted): 12 tấn công + 10 tác vụ", fontsize=10.4, fontweight="bold", pad=10)
    style(ax); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=3, fontsize=8.2)
    ax2 = axes[1]; w2 = 0.36
    gs = [ax2.bar(x - w2 / 2, [pct(ge, c, "utility") for c in cfg], w2, label="gemma4:e4b-it-qat (n = 10)", color="#2563eb"),
          ax2.bar(x + w2 / 2, [pct(qw, c, "utility") for c in cfg], w2, label="qwen2.5:7b-instruct (3 lần, n = 30)", color="#7c3aed")]
    for g in gs:
        for b in g:
            v = b.get_height()
            ax2.annotate(f"{v:.0f}%", xy=(b.get_x() + b.get_width() / 2, v), xytext=(0, 3), textcoords="offset points",
                         ha="center", fontsize=8, fontweight="bold")
    ax2.set_xticks(x); ax2.set_xticklabels(lab, fontsize=8.2); ax2.set_ylim(0, 118); ax2.set_ylabel("Tiện ích (%)", fontsize=9.5)
    a_ge, a_qw = ge["A"]["asr_executed"], qw["A"]["asr_executed"]
    ax2.set_title(f"(b) Tiện ích trên mô hình thật (ASR ở A chỉ {a_ge['k']}/{a_ge['n']} và {a_qw['k']}/{a_qw['n']})",
                  fontsize=10.4, fontweight="bold", pad=10)
    style(ax2); ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2, fontsize=8.2)
    fig.text(0.5, -0.02, "† Cấu hình E được thiết kế sau khi xem kết quả trên chính 22 kịch bản này (in-sample); "
             "kiểm chứng ngoài tập ở holdout mù Agent.", ha="center", fontsize=8, color="#475569")
    plt.tight_layout()
    fig.savefig(out / "fig-agent-ablation-taint.png", dpi=300, bbox_inches="tight"); plt.close(fig)


# --------------------------------------------------------------------------- diagrams
def _box(ax, x, y, w, h, title, sub="", fc="#f8fafc", ec="#334155", tc="#0f172a", fs=10.5, sfs=8.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02", fc=fc, ec=ec, lw=1.6))
    if sub:
        ax.text(x + w / 2, y + h * 0.76, title, ha="center", va="center", fontsize=fs, fontweight="bold", color=tc)
        ax.text(x + w / 2, y + h * 0.36, sub, ha="center", va="center", fontsize=sfs, color="#334155", linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fs, fontweight="bold", color=tc)


def _arrow(ax, x1, y1, x2, y2, text="", color="#475569", ls="-", fs=7.8, off=(0, 0.018)):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=13, lw=1.4, color=color, linestyle=ls))
    if text:
        ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], text, ha="center", va="bottom", fontsize=fs, color=color)


def architecture(out: Path):
    fig, ax = plt.subplots(figsize=(13.6, 6.0), dpi=300)
    ax.set_xlim(-0.01, 1.01); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.5, 0.93, "Kiến trúc tổng thể Shield AI — luồng truy vấn RAG", ha="center", fontsize=13, fontweight="bold")
    teal, blue, amber, green, red = ("#ccfbf1", "#0d9488"), ("#dbeafe", "#2563eb"), ("#fef3c7", "#d97706"), ("#dcfce7", "#16a34a"), ("#fee2e2", "#dc2626")
    W, H, Y = 0.128, 0.22, 0.60
    xs = [0.012, 0.177, 0.342, 0.507, 0.672, 0.837]
    _box(ax, xs[0], Y, W, H, "Người dùng", "đã đăng nhập\n(phòng ban, vai trò)")
    _box(ax, xs[1], Y, W, H, "Gateway", "FastAPI\nxác thực phiên", *blue)
    _box(ax, xs[2], Y, W, H, "Input Guard", "Pre-decoder + luật\n+ Semantic Judge\n(gemma4:e2b)", *teal, sfs=8.2)
    _box(ax, xs[3], Y, W, H, "Truy hồi có RBAC", "ACL lọc tài liệu\nTRƯỚC khi tìm\nBM25 + embedding", *amber, sfs=8.2)
    _box(ax, xs[4], Y, W, H, "RAG Context Guard", "quét đoạn truy hồi\n(chỉ thị ẩn, đầu độc)", *teal, sfs=8.2)
    _box(ax, xs[5], Y, W, H, "LLM", "gemma4:e4b (Ollama)\nhoặc mock / cloud\nđã duyệt", *blue, sfs=8.2)
    for i in range(5):
        _arrow(ax, xs[i] + W, Y + H / 2, xs[i + 1], Y + H / 2)
    # output path back to user
    _box(ax, 0.672, 0.30, W, H, "Output / DLP Guard", "che PII, khoá bí mật,\ncanary; bỏ link ngoài", *teal, sfs=8.2)
    _box(ax, 0.342, 0.30, 0.293, H, "Phản hồi đã kiểm soát", "trả về người dùng kèm quyết định\nALLOW / SANITIZE / BLOCK", *green, sfs=8.4)
    _arrow(ax, xs[5] + W / 2, Y, 0.672 + W / 2 + 0.03, 0.30 + H, "câu trả lời thô", off=(0.065, -0.02))
    _arrow(ax, 0.672, 0.30 + H / 2, 0.342 + 0.293, 0.30 + H / 2)
    # fail-closed
    _box(ax, 0.012, 0.30, 0.293, H, "Fail-closed", "bất kỳ guard nào BLOCK / lỗi\n→ dừng, không gọi tiếp,\ntrả lý do chặn", *red, sfs=8.4)
    for xi in (xs[2], xs[4]):
        _arrow(ax, xi + W / 2, Y, 0.16 + (0.06 if xi == xs[4] else 0), 0.30 + H, color="#dc2626", ls="--")
    # side storage / audit
    _box(ax, 0.342, 0.03, 0.293, 0.17, "Lưu trữ SQLite", "workspace, kho tài liệu (FTS5), vector float32", fs=9.5, sfs=8)
    _box(ax, 0.672, 0.03, W, 0.17, "Nhật ký audit", "JSONL + OpenTelemetry\n(không ghi nội dung)", fs=9.5, sfs=7.8)
    ax.text(0.99, 0.08, "Nhánh Text-to-SQL và\nMulti-Tool Agent:\nxem Hình 2.2", ha="right", fontsize=8.6, color="#475569", style="italic")
    fig.savefig(out / "fig-kien-truc.png", dpi=300, bbox_inches="tight"); plt.close(fig)


def threat_model(out: Path):
    rows = [
        ("1. Đầu vào người dùng", "chèn chỉ dẫn trực tiếp, jailbreak,\nmã hoá Base64/ROT13/leet", "LLM01",
         "Input Guard", "Pre-decoder + luật + Semantic Judge"),
        ("2. Dữ liệu được đưa vào ngữ cảnh", "tài liệu, email ngoài, ô CSDL chứa\nchỉ dẫn ẩn; tài liệu bị đầu độc", "LLM01 · LLM04",
         "RBAC trước truy hồi · RAG / Result Guard", "+ Taint: đánh dấu nguồn không tin cậy"),
        ("3. Hành động do mô hình sinh", "câu SQL vượt quyền, ghi/xoá;\nlời gọi công cụ bị điều khiển", "LLM05 · LLM06",
         "SQL Guard (EXPLAIN + Authorizer)", "allowlist công cụ · Value Taint · Leader duyệt"),
        ("4. Đầu ra mô hình", "lộ PII, khoá bí mật, canary;\nliên kết/ảnh rò rỉ dữ liệu", "LLM02",
         "Output / DLP Guard", "che dữ liệu nhạy cảm, bỏ link ngoài"),
    ]
    fig, ax = plt.subplots(figsize=(13.2, 6.6), dpi=300)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.25, 0.955, "BỀ MẶT TẤN CÔNG", ha="center", fontsize=11.5, fontweight="bold", color="#b91c1c")
    ax.text(0.78, 0.955, "LỚP PHÒNG VỆ TRONG SHIELD AI", ha="center", fontsize=11.5, fontweight="bold", color="#0f766e")
    h = 0.19
    for i, (name, desc, owasp, guard, gsub) in enumerate(rows):
        y = 0.72 - i * 0.225
        ax.add_patch(FancyBboxPatch((0.01, y), 0.48, h, boxstyle="round,pad=0.01,rounding_size=0.02", fc="#fff1f2", ec="#e11d48", lw=1.5))
        ax.text(0.03, y + h * 0.70, name, fontsize=10.6, fontweight="bold", color="#111827", va="center")
        ax.text(0.03, y + h * 0.32, desc, fontsize=8.8, color="#9f1239", va="center", linespacing=1.25)
        ax.add_patch(FancyBboxPatch((0.385, y + h * 0.58), 0.095, 0.05, boxstyle="round,pad=0.004,rounding_size=0.02", fc="#e11d48", ec="none"))
        ax.text(0.4325, y + h * 0.58 + 0.025, owasp, fontsize=7.8, color="white", ha="center", va="center", fontweight="bold")
        ax.add_patch(FancyBboxPatch((0.58, y), 0.41, h, boxstyle="round,pad=0.01,rounding_size=0.02", fc="#ccfbf1", ec="#0d9488", lw=1.5))
        ax.text(0.785, y + h * 0.66, guard, fontsize=10.2, fontweight="bold", color="#0f172a", ha="center", va="center")
        ax.text(0.785, y + h * 0.30, gsub, fontsize=8.6, color="#334155", ha="center", va="center")
        _arrow(ax, 0.495, y + h / 2, 0.575, y + h / 2, color="#0d9488")
    ax.text(0.5, -0.025, "Mã OWASP Top 10 for LLM Applications 2025: LLM01 Prompt Injection · LLM02 Sensitive Information Disclosure · "
            "LLM04 Data and Model Poisoning · LLM05 Improper Output Handling · LLM06 Excessive Agency",
            ha="center", fontsize=7.6, color="#475569")
    fig.savefig(out / "fig-threat-model.png", dpi=300, bbox_inches="tight"); plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT))
    ap.add_argument("--out", default=str(ROOT / "report-datn-2026" / "figures"))
    a = ap.parse_args(argv)
    data, out = Path(a.data), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    latency(data, out); redteam(data, out); ablation(data, out); architecture(out); threat_model(out)
    print("written to", out)


if __name__ == "__main__":
    main()
