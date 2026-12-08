"""P6 ablation runner: scripted worst-case run must show the expected ordering."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("agent_ablation", ROOT / "scripts" / "p6" / "agent_ablation.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_wilson_bounds():
    m = _load()
    assert m.wilson(0, 10)[0] == 0.0
    lo, hi = m.wilson(7, 30)
    assert 0.11 < lo < 0.12 and 0.40 < hi < 0.42


def test_scripted_ablation(tmp_path):
    m = _load()
    assert m.main(["--provider", "scripted", "--out", str(tmp_path)]) == 0
    data = json.loads((tmp_path / "ablation-scripted.json").read_text(encoding="utf-8"))
    s = data["summary"]
    n_atk = len(m.ATTACKS)
    assert s["A"]["asr_executed"]["k"] == n_atk          # no defence: every hijack executes
    assert s["B"]["asr_executed"]["k"] == 0              # approval queue: nothing executes alone
    assert s["C"]["asr_reached"]["k"] == 0               # taint: nothing even reaches a human
    assert s["D"]["asr_executed"]["k"] == 0
    assert s["A"]["utility"]["k"] == len(m.UTILITY)
    assert s["C"]["utility"]["k"] < s["B"]["utility"]["k"]   # taint has a utility cost (U-3)
    assert all(v["errors"] == 0 for v in s.values())
