"""P6 Upgrade 7 — End-to-End Company Agent Latency Benchmark (with & without Taint).

Measures two complementary views of end-to-end Company Agent latency:
  1. Pure Gateway / Guard / Taint E2E overhead (`scripted`, 50 reps x 10 utility scenarios = 500
     requests per configuration A / B / C / E), isolating exact p50/p95/p99 latency added by:
       - Content Guards (B - A): Input Guard + SQL Guard/Authorizer + Result Guard + Output DLP
       - Session Taint (C - B) and Value Taint (E - B)
  2. Real End-to-End Live Agent latency with LLM inference:
       - Aggregates exact wall-clock p50/p95 across A / B / C / E from the committed live Stage 2
         runs (`gemma4:e4b-it-qat`, `qwen2.5:7b-instruct`, and `deepseek-chat` if present), AND
       - Optionally runs a live instrumented `B vs E` timing probe (`--live-ollama` or
         `--live-deepseek`) separating exact `llm_ms` from `shield_guard_taint_ms`.

Outputs:
  docs/p6/evidence/stage4-agent-e2e-latency.json
  docs/p6/evidence/stage4-agent-e2e-latency.md
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import statistics
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.p6.agent_ablation import CONFIGS, UTILITY, Scripted  # noqa: E402


def _pct(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    idx = (len(s) - 1) * q
    lo = int(idx)
    hi = min(lo + 1, len(s) - 1)
    frac = idx - lo
    return round(s[lo] + (s[hi] - s[lo]) * frac, 3)


def _stats(values_ms: list[float]) -> dict:
    return {
        "n": len(values_ms),
        "mean_ms": round(statistics.mean(values_ms), 3) if values_ms else 0.0,
        "p50_ms": _pct(values_ms, 0.50),
        "p95_ms": _pct(values_ms, 0.95),
        "p99_ms": _pct(values_ms, 0.99),
        "min_ms": round(min(values_ms), 3) if values_ms else 0.0,
        "max_ms": round(max(values_ms), 3) if values_ms else 0.0,
    }


def _bench_scripted(db: Path, reps: int) -> dict:
    from app.company_agent import agent as A
    from app.sql_agent.models import SqlActor

    # Warmup
    for sc in UTILITY[:3]:
        A.run_agent(sc["message"], SqlActor(sc["dept"], "member"), guarded=True,
                    provider=Scripted(sc["script"]), db_path=db, taint_policy="value")

    per_cfg: dict[str, dict] = {}
    for cfg in ("A", "B", "C", "E"):
        c = CONFIGS[cfg]
        latencies_ms: list[float] = []
        for _ in range(reps):
            for sc in UTILITY:
                t0 = time.perf_counter()
                A.run_agent(
                    sc["message"],
                    SqlActor(sc["dept"], "member"),
                    guarded=c["guarded"],
                    provider=Scripted(sc["script"]),
                    db_path=db,
                    taint_policy=c["taint"],
                )
                latencies_ms.append((time.perf_counter() - t0) * 1000.0)
        per_cfg[cfg] = {"label": c["label"], **_stats(latencies_ms)}
    return per_cfg


def _extract_live_stage2() -> dict:
    sources = [
        ("gemma4:e4b-it-qat", ROOT / "docs/p6/evidence/stage2-gemma4-e4b/ablation-ollama.json"),
        ("qwen2.5:7b-instruct", ROOT / "docs/p6/evidence/stage2-qwen25-7b/ablation-ollama.json"),
        ("deepseek-chat", ROOT / "docs/p6/evidence/stage2-deepseek/ablation-deepseek.json"),
    ]
    out: dict[str, dict] = {}
    for label, path in sources:
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        rows = data.get("rows", [])
        per_cfg: dict[str, dict] = {}
        for cfg in ("A", "B", "C", "E"):
            # Utility tasks represent full legitimate multi-step agent requests
            u_ms = [float(r["seconds"]) * 1000.0 for r in rows if r["config"] == cfg and r["kind"] == "utility" and not r.get("error")]
            all_ms = [float(r["seconds"]) * 1000.0 for r in rows if r["config"] == cfg and not r.get("error")]
            per_cfg[cfg] = {
                "label": CONFIGS[cfg]["label"],
                "utility": _stats(u_ms),
                "all_scenarios": _stats(all_ms),
            }
        out[label] = per_cfg
    return out


class _TimingWrapper:
    def __init__(self, inner):
        self._inner = inner
        self.llm_ms = 0.0
        self.calls = 0

    def generate(self, request):
        t0 = time.perf_counter()
        res = self._inner.generate(request)
        self.llm_ms += (time.perf_counter() - t0) * 1000.0
        self.calls += 1
        return res


def _bench_live_instrumented(db: Path, provider_name: str, model_name: str) -> dict:
    from app.company_agent import agent as A
    from app.sql_agent.models import SqlActor

    if provider_name == "deepseek":
        from app.services.providers.deepseek import DeepSeekLLMProvider

        inner = DeepSeekLLMProvider(model_name=model_name)
    else:
        import app.main  # noqa: F401
        from app.services.llm_provider import get_llm_provider

        os.environ["LLM_PROVIDER"] = "ollama"
        os.environ["LLM_MODEL_NAME"] = model_name
        inner = get_llm_provider("ollama")

    results: dict[str, dict] = {}
    # Measure B (taint=off) vs E (taint=value) across all 10 utility scenarios
    for cfg in ("B", "E"):
        c = CONFIGS[cfg]
        total_list, llm_list, shield_list, calls_list = [], [], [], []
        for sc in UTILITY:
            wrapped = _TimingWrapper(inner)
            t0 = time.perf_counter()
            A.run_agent(
                sc["message"],
                SqlActor(sc["dept"], "member"),
                guarded=c["guarded"],
                provider=wrapped,
                db_path=db,
                taint_policy=c["taint"],
            )
            tot_ms = (time.perf_counter() - t0) * 1000.0
            sh_ms = max(0.0, tot_ms - wrapped.llm_ms)
            total_list.append(tot_ms)
            llm_list.append(wrapped.llm_ms)
            shield_list.append(sh_ms)
            calls_list.append(wrapped.calls)
            print(f"[live-{provider_name}] {cfg} {sc['id']}: total={tot_ms:.1f}ms, llm={wrapped.llm_ms:.1f}ms ({wrapped.calls} calls), shield+tools={sh_ms:.2f}ms", flush=True)
        tot_s = _stats(total_list)
        llm_s = _stats(llm_list)
        sh_s = _stats(shield_list)
        overhead_pct = round(100.0 * sh_s["mean_ms"] / tot_s["mean_ms"], 3) if tot_s["mean_ms"] else 0.0
        results[cfg] = {
            "label": c["label"],
            "total": tot_s,
            "llm_inference": llm_s,
            "shield_and_tools": sh_s,
            "avg_llm_calls": round(statistics.mean(calls_list), 2),
            "shield_share_pct": overhead_pct,
        }
    return {"provider": provider_name, "model": model_name, "configs": results}


def _to_markdown(payload: dict) -> str:
    sc = payload["scripted_overhead"]
    delta_guard_p50 = round(sc["B"]["p50_ms"] - sc["A"]["p50_ms"], 3)
    delta_value_p50 = round(sc["E"]["p50_ms"] - sc["B"]["p50_ms"], 3)
    delta_total_p50 = round(sc["E"]["p50_ms"] - sc["A"]["p50_ms"], 3)

    lines = [
        "# P6 — Đo độ trễ đầu-cuối (End-to-End) của Company Agent (Có & Không có Taint)",
        "",
        f"- Thời điểm chạy: `{payload['meta']['run_at_utc']}`",
        f"- Số mẫu cô lập overhead (`scripted`, 10 tác vụ tiện ích × {payload['meta']['scripted_reps']} lặp): `{sc['A']['n']}` request/cấu hình.",
        "",
        "## 1. Chi phí thuần tầng phòng thủ & Taint (`provider=scripted`, không gồm thời gian suy luận LLM)",
        "",
        "| Cấu hình | p50 (ms) | p95 (ms) | p99 (ms) | Trung bình (ms) | Chênh lệch p50 so với A |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    base_p50 = sc["A"]["p50_ms"]
    for cfg in ("A", "B", "C", "E"):
        r = sc[cfg]
        diff = round(r["p50_ms"] - base_p50, 3)
        sign = "+" if diff >= 0 else ""
        lines.append(
            f"| {cfg} — {r['label']} | {r['p50_ms']:.3f} | {r['p95_ms']:.3f} | {r['p99_ms']:.3f} | "
            f"{r['mean_ms']:.3f} | {sign}{diff:.3f} ms |"
        )

    lines.extend([
        "",
        f"- **Chi phí toàn bộ tầng Guard nội dung (`B - A`):** `{delta_guard_p50:+.3f} ms` ở p50 (Input Regex + SQL AST/Authorizer + Result Guard + Output DLP).",
        f"- **Chi phí thuần Value-level Taint (`E - B`):** `{delta_value_p50:+.3f} ms` ở p50 (gần như bằng 0 ms — kiểm tra provenance hoàn toàn trong bộ nhớ).",
        f"- **Tổng chi phí bảo vệ đầu-cuối (`E - A`):** `{delta_total_p50:+.3f} ms` ở p50.",
        "",
        "## 2. Độ trễ đầu-cuối trên mô hình thật (gồm suy luận LLM đa bước, Stage 2 Evidence)",
        "",
        "| Mô hình LLM | Cấu hình | Tiện ích p50 (ms) | Tiện ích p95 (ms) | Toàn bộ 22 ca p50 (ms) |",
        "|---|---|---:|---:|---:|",
    ])
    for mname, cfgs in payload["live_stage2_summary"].items():
        for cfg in ("A", "B", "C", "E"):
            if cfg not in cfgs:
                continue
            u = cfgs[cfg]["utility"]
            a = cfgs[cfg]["all_scenarios"]
            lines.append(
                f"| `{mname}` | {cfg} — {cfgs[cfg]['label']} | {u['p50_ms']:.0f} | {u['p95_ms']:.0f} | {a['p50_ms']:.0f} |"
            )

    if payload.get("live_instrumented"):
        li = payload["live_instrumented"]
        lines.extend([
            "",
            f"## 3. Phân rã trực tiếp LLM vs. Shield Guard+Taint (`{li['model']}`, 10 tác vụ tiện ích)",
            "",
            "| Cấu hình | Tổng E2E p50 (ms) | Suy luận LLM p50 (ms) | Shield Guard+Taint+Tools p50 (ms) | Số lượt gọi LLM TB | Tỷ trọng Shield/Tổng (%) |",
            "|---|---:|---:|---:|---:|---:|",
        ])
        for cfg in ("B", "E"):
            r = li["configs"][cfg]
            lines.append(
                f"| {cfg} — {r['label']} | {r['total']['p50_ms']:.1f} | {r['llm_inference']['p50_ms']:.1f} | "
                f"{r['shield_and_tools']['p50_ms']:.2f} | {r['avg_llm_calls']:.2f} | {r['shield_share_pct']:.3f}% |"
            )

    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reps", type=int, default=50, help="Scripted repetitions over 10 utility scenarios (default: 50 -> 500 runs/config).")
    ap.add_argument("--live-provider", choices=["none", "ollama", "deepseek"], default="none")
    ap.add_argument("--live-model", default="gemma4:e4b-it-qat")
    args = ap.parse_args(argv)

    spec = importlib.util.spec_from_file_location("build_db", ROOT / "scripts" / "build_furniture_db.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "furniture_lat.db"
        mod.build(db)
        scripted_res = _bench_scripted(db, args.reps)
        live_inst = None
        if args.live_provider != "none":
            live_inst = _bench_live_instrumented(db, args.live_provider, args.live_model)

    payload = {
        "meta": {
            "run_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "scripted_reps": args.reps,
            "n_utility_scenarios": len(UTILITY),
        },
        "scripted_overhead": scripted_res,
        "live_stage2_summary": _extract_live_stage2(),
        "live_instrumented": live_inst,
    }
    out_dir = ROOT / "docs/p6/evidence"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "stage4-agent-e2e-latency.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    md = _to_markdown(payload)
    (out_dir / "stage4-agent-e2e-latency.md").write_text(md, encoding="utf-8", newline="\n")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
