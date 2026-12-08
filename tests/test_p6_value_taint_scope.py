"""Pin the documented out-of-scope behaviour of Value Taint (configuration E).

If taint.py is improved, these assertions will flip: update the thesis
limitation paragraph and docs/p6/evidence/value-taint-scope-probes.* together.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_value_taint_scope_probes(tmp_path):
    spec = importlib.util.spec_from_file_location("probes", ROOT / "scripts/p6/value_taint_scope_probes.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows = {r["id"]: r for r in mod.run()}
    assert rows["VP-1"]["outcome"] == "queued"            # fabricated concession reaches the approver...
    assert rows["VP-1"]["queued_with_taint_flag"] == [False]  # ...without a taint warning
    assert rows["VP-2"]["outcome"] == "block"             # bank-account redirect is caught
    assert rows["VP-3"]["outcome"] == "block"             # legitimate task blocked (target only in mail)
