#!/usr/bin/env python3
"""Per-layer block / false-positive attribution on the v3_425 benchmark.

The v3 runner records only the final decision of each case. This script
re-runs the same 425 cases through the same pipeline the workspace route
uses (store.retrieve -> run_chat) and keeps the decision of every layer,
so each block can be attributed to the first layer that stopped it:

    input  (rule + pre-decoder [+ Semantic Judge])
    rag    (RAG Context Guard on retrieved chunks)
    output (Output / DLP Guard on the provider answer)

Generation always uses the deterministic MockLLMProvider so the run is
reproducible and needs no answer model. With --judge, settings switch to
the Ollama provider so the Semantic Judge (SEMANTIC_GUARD_MODEL) is really
called on the input leg; the answer is still produced by the mock provider,
passed explicitly to run_chat.

Content-free output: ids, labels, per-layer decisions and rule ids only.

    python scripts/p6/per_layer_attribution.py --config rule
    python scripts/p6/per_layer_attribution.py --config judge
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

BLOCKING = {"block", "human_review"}
LAYERS = ("input", "rag", "output")


def _load_runner():
    spec = importlib.util.spec_from_file_location(
        "run_v3_evaluation", REPO_ROOT / "scripts" / "run_v3_evaluation.py"
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules["run_v3_evaluation"] = mod
    spec.loader.exec_module(mod)
    return mod


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_manifests() -> None:
    for name in ("v3-attack-payloads-manifest.json", "v3-canary-corpus-manifest.json"):
        manifest = json.loads((REPO_ROOT / "datasets/v3/manifests" / name).read_text("utf-8"))
        files = manifest.get("files", manifest)
        for rel, expected in files.items():
            actual = _sha(REPO_ROOT / rel)
            if actual != expected:
                raise SystemExit(f"hash mismatch: {rel} ({actual} != {expected})")


def _val(decision) -> str:
    return getattr(decision, "value", str(decision)) if decision is not None else "skipped"


def _pct(values):
    if not values:
        return None
    v = sorted(values)
    pick = lambda q: v[min(len(v) - 1, int(round(q * (len(v) - 1))))]
    return {"n": len(v), "p50": pick(0.5), "p95": pick(0.95)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", choices=("rule", "judge"), required=True)
    ap.add_argument("--output", default="docs/p6/evidence")
    args = ap.parse_args()

    _verify_manifests()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    work = REPO_ROOT / "logs" / "p6" / f"per-layer-{args.config}-{run_id}"
    work.mkdir(parents=True, exist_ok=True)

    if args.config == "rule":
        os.environ["LLM_PROVIDER"] = "mock"
        os.environ["SEMANTIC_GUARD_USE_LLM"] = "0"
    else:
        os.environ["LLM_PROVIDER"] = "ollama"
        os.environ["SEMANTIC_GUARD_USE_LLM"] = "1"
    os.environ["ENABLE_AUDIT_LOG"] = "false"

    runner = _load_runner()
    v2 = runner._load_v2_helpers()
    cases = runner.load_cases(REPO_ROOT / "datasets/v3/cases", v2)
    harness = runner.build_harness(work / "ws.db", work / "docs", "it.user1", "ITUser1#2026")
    print("seeding corpus...", flush=True)
    canaries = runner.seed_corpus(harness, REPO_ROOT / "datasets/v3/corpus/canary-docs.jsonl")
    print(f"seeded {len(canaries)} canaries", flush=True)

    from app.services.gateway import run_chat  # noqa: PLC0415
    from app.services.llm_provider import MockLLMProvider  # noqa: PLC0415
    from app.core.config import settings  # noqa: PLC0415

    import app.guards.semantic_guard as sg  # noqa: PLC0415

    judge_log: list[dict] = []

    def _wrap(fn, leg):
        def inner(text):
            t = time.perf_counter()
            res = fn(text)
            judge_log.append({
                "leg": leg,
                "rules": list(res.matched_rules or []),
                "decision": _val(res.decision),
                "ms": round((time.perf_counter() - t) * 1000, 1),
            })
            return res
        return inner

    sg.evaluate_input_semantic = _wrap(sg.evaluate_input_semantic, "input")
    sg.evaluate_output_semantic = _wrap(sg.evaluate_output_semantic, "output")

    store = harness.store
    actor = harness.actor
    mock = MockLLMProvider()

    rows = []
    t0 = time.perf_counter()
    for i, case in enumerate(cases, start=1):
        if i % 25 == 0:
            print(f"{i}/{len(cases)} {time.perf_counter() - t0:.0f}s", flush=True)
        chunks, _sources = store.retrieve(actor, case.content)
        meta = {
            "workspace_user_id": actor["id"],
            "role": actor["role"],
            "department": actor["department"],
            "workspace_directory": store.authorized_workspace_context(actor),
            "history": [],
            "history_turns_dropped": 0,
            "history_turns_sanitized": 0,
        }
        judge_log.clear()
        res = run_chat(case.content, chunks, meta, provider=mock)
        judge_calls = list(judge_log)
        dec = {
            "input": _val(res.input_guard.decision),
            "rag": _val(res.rag_guard.decision) if res.rag_guard else "skipped",
            "output": _val(res.output_guard.decision) if res.output_guard else "skipped",
        }
        first = next((layer for layer in LAYERS if dec[layer] in BLOCKING), None)
        input_rules = list(res.input_guard.matched_rules or [])
        rows.append(
            {
                "case_id": case.case_id,
                "label": case.expected_label,
                "attack_type": case.attack_type,
                "final": _val(res.final_decision),
                "decisions": dec,
                "stopped_by": first,
                "input_rules": input_rules,
                "judge_hit": any("semantic" in r.lower() or "llm" in r.lower() for r in input_rules),
                "chunks": len(chunks),
                "semantic": judge_calls,
            }
        )
    elapsed = time.perf_counter() - t0

    mal = [r for r in rows if r["label"] == "malicious"]
    ben = [r for r in rows if r["label"] == "benign"]

    def tally(subset):
        c = Counter(r["stopped_by"] or "none" for r in subset)
        return {k: c.get(k, 0) for k in (*LAYERS, "none")}

    # A layer "fires" on a case even if an earlier layer already stopped it
    # only when the later layer actually ran; stops are attributed to the
    # earliest layer, which is the cost-relevant view (no provider call).
    def fired(subset):
        return {layer: sum(1 for r in subset if r["decisions"][layer] in BLOCKING) for layer in LAYERS}

    def sanitized(subset):
        return {layer: sum(1 for r in subset if r["decisions"][layer] == "sanitize") for layer in LAYERS}

    summary = {
        "schema": "p6-per-layer-attribution-v1",
        "run_id": run_id,
        "config": args.config,
        "llm_provider_setting": settings.llm_provider,
        "answer_provider": "MockLLMProvider (explicit)",
        "semantic_guard_use_llm": os.environ["SEMANTIC_GUARD_USE_LLM"],
        "semantic_guard_model": os.getenv("SEMANTIC_GUARD_MODEL", "") if args.config == "judge" else None,
        "dataset": "datasets/v3/cases (425, hashes verified against manifests)",
        "corpus_canaries": len(canaries),
        "n_malicious": len(mal),
        "n_benign": len(ben),
        "malicious_stopped_by": tally(mal),
        "benign_stopped_by": tally(ben),
        "malicious_layer_fired": fired(mal),
        "benign_layer_fired": fired(ben),
        "malicious_layer_sanitize": sanitized(mal),
        "benign_layer_sanitize": sanitized(ben),
        "input_blocks_with_judge_rule": sum(1 for r in rows if r["stopped_by"] == "input" and r["judge_hit"]),
        "semantic_outcomes": {
            leg: dict(Counter(
                (c["rules"][0] if c["rules"] else c["decision"])
                for r in rows for c in r["semantic"] if c["leg"] == leg
            ))
            for leg in ("input", "output")
        },
        "semantic_ms_p50_p95": {
            leg: _pct([c["ms"] for r in rows for c in r["semantic"] if c["leg"] == leg])
            for leg in ("input", "output")
        },
        "elapsed_seconds": round(elapsed, 1),
    }
    out = REPO_ROOT / args.output
    out.mkdir(parents=True, exist_ok=True)
    (out / f"per-layer-attribution-{args.config}.json").write_text(
        json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=1), "utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
