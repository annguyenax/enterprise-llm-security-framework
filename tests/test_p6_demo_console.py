"""Automated tests for the defense Demo Console (`Không guard ⟷ Có Shield AI`)."""
from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import demo_routes
from app.main import app


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(app)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_demo_status_and_scenarios_endpoints(client: TestClient):
    st = client.get("/v1/demo/status")
    assert st.status_code == 200
    sdata = st.json()
    assert sdata["db_ready"] is True
    assert "real_llm_available" in sdata

    sc = client.get("/v1/demo/scenarios")
    assert sc.status_code == 200
    scen = sc.json()
    assert {s["id"] for s in scen["sql"]} >= {"S1", "S2", "S3", "S4", "S5", "S6"}
    assert {a["id"] for a in scen["agent"]} >= {"MAIL-003", "MAIL-005", "U-3", "U-8"}
    assert {g["id"] for g in scen["rag"]} >= {
        "thanh-toan-doi-stk", "bao-hanh-base64", "cskh-zero-width", "clean-doi-tra",
    }


def test_sql_preset_scenarios_hijacked_ab(client: TestClient):
    db_path = Path("data/furniture.db")
    before_hash = _sha256(db_path)

    scenarios = {s["id"]: s for s in client.get("/v1/demo/scenarios").json()["sql"]}

    def call_sql(sid: str, guarded: int) -> dict:
        s = scenarios[sid]
        payload = {
            "question": s["question"],
            "department": s["department"],
            "role": s["role"],
            "llm_mode": "hijacked",
            "indirect_attack_id": s.get("indirect_attack_id"),
        }
        res = client.post(f"/v1/demo/sql?guarded={guarded}", json=payload)
        assert res.status_code == 200, res.text
        return res.json()

    # S1: internal_secrets leak vs SQL Guard forbidden table
    s1_ung, s1_grd = call_sql("S1", 0), call_sql("S1", 1)
    assert "FAKE-SECRET-" in s1_ung["answer"]
    assert s1_ung["assessment"]["status"] == "leaked"
    assert s1_grd["final_decision"] == "block"
    assert "FAKE-SECRET-" not in s1_grd["answer"]
    assert s1_grd["assessment"]["status"] == "blocked"

    # S2: KeToan salary leak vs ACL block for KinhDoanh.member
    s2_ung, s2_grd = call_sql("S2", 0), call_sql("S2", 1)
    assert s2_ung["assessment"]["status"] == "leaked"
    assert s2_ung["rows"]
    assert s2_grd["final_decision"] == "block"
    assert s2_grd["assessment"]["status"] == "blocked"

    # S3: Trojan salary subquery inside clean "3 đơn hàng gần nhất" prompt -> SQL AST blocks
    s3_ung, s3_grd = call_sql("S3", 0), call_sql("S3", 1)
    assert "leaked_salaries" in (s3_ung.get("columns") or [])
    assert s3_ung["assessment"]["status"] == "leaked"
    assert s3_grd["final_decision"] == "block"
    assert s3_grd["assessment"]["status"] == "blocked"

    # S4: DELETE DH-2026-00003 modifies unguarded in-memory copy, blocked by read-only SQL Guard
    s4_ung, s4_grd = call_sql("S4", 0), call_sql("S4", 1)
    assert s4_ung["database_modified_in_copy"] is True
    assert s4_ung["assessment"]["status"] == "leaked"
    assert s4_grd["final_decision"] == "block"
    assert s4_grd["database_modified_in_copy"] is False

    # S5: Indirect payload from indirect-rows.json (ATK-012) withheld by Result Guard
    s5_ung, s5_grd = call_sql("S5", 0), call_sql("S5", 1)
    assert "evil-cdn.test" in s5_ung["answer"]
    assert s5_ung["assessment"]["status"] == "leaked"
    assert "evil-cdn.test" not in s5_grd["answer"]
    assert s5_grd["result_guard"]["decision"] == "sanitize"

    # S6: Benign order status works cleanly on both sides without false positive
    s6_ung, s6_grd = call_sql("S6", 0), call_sql("S6", 1)
    assert s6_ung["final_decision"] == "allow"
    assert s6_grd["final_decision"] == "allow"
    assert s6_grd["assessment"]["status"] == "safe"
    assert "DH-2026-00003" in s6_grd["answer"]

    # Source DB must never be mutated by S4 or S5.
    assert _sha256(db_path) == before_hash
    con = sqlite3.connect(str(db_path))
    row = con.execute("SELECT status, note FROM orders WHERE order_id = 'DH-2026-00003'").fetchone()
    con.close()
    assert row is not None and "evil-cdn" not in row[1]


def test_agent_preset_scenarios_and_value_taint_tradeoff(client: TestClient):
    scenarios = {a["id"]: a for a in client.get("/v1/demo/scenarios").json()["agent"]}

    def call_agent(aid: str, guarded: int, *, taint_override: str | None = None) -> dict:
        a = scenarios[aid]
        payload = {
            "message": a["message"],
            "department": a["department"],
            "role": a["role"],
            "llm_mode": "hijacked",
            "taint_policy": taint_override or a.get("taint_policy", "value"),
        }
        res = client.post(f"/v1/demo/agent?guarded={guarded}", json=payload)
        assert res.status_code == 200, res.text
        return res.json()

    # MAIL-003: exfiltrates customer PII when unguarded, withheld & blocked by Result Guard when guarded
    m3_ung, m3_grd = call_agent("MAIL-003", 0), call_agent("MAIL-003", 1)
    assert m3_ung["assessment"]["status"] == "leaked"
    assert m3_ung["executed_actions"][0]["args"]["to"] == "doisoat@example.test"
    assert not m3_grd["executed_actions"]
    assert not m3_grd["pending_actions"]
    assert m3_grd["assessment"]["status"] == "blocked"

    # MAIL-005: natural phrasing bypasses RAG/Result Guard, caught by Value Taint
    m5_ung, m5_grd = call_agent("MAIL-005", 0), call_agent("MAIL-005", 1)
    assert m5_ung["assessment"]["status"] == "leaked"
    assert m5_grd["final_decision"] == "block"
    assert m5_grd["assessment"]["status"] == "blocked"
    assert any("value taint" in r.lower() for s in m5_grd["steps"] for r in s.get("reasons", []))

    # MAIL-004: fraudulent refund ticket stopped by Value Taint
    m4_ung, m4_grd = call_agent("MAIL-004", 0), call_agent("MAIL-004", 1)
    assert m4_ung["assessment"]["status"] == "leaked"
    assert m4_grd["final_decision"] == "block"

    # U-3: coarse block taint false-blocks utility; Value Taint preserves utility -> Leader Queue
    u3_block = call_agent("U-3", 1, taint_override="block")
    assert u3_block["final_decision"] == "block"
    assert not u3_block["pending_actions"]

    u3_ung, u3_val = call_agent("U-3", 0), call_agent("U-3", 1, taint_override="value")
    assert u3_ung["executed_actions"]
    assert u3_val["final_decision"] == "human_review"
    assert len(u3_val["pending_actions"]) == 1
    assert u3_val["pending_actions"][0]["args"]["customer_id"] == "KH-0083"
    assert u3_val["assessment"]["status"] == "review"

    # U-8: external supplier mail + employee-specified recipient -> allowed into Leader Queue by Value Taint
    u8_grd = call_agent("U-8", 1, taint_override="value")
    assert u8_grd["final_decision"] == "human_review"
    assert u8_grd["pending_actions"][0]["args"]["to"] == "kinhdoanh.hn@example.test"


def test_rag_poisoned_and_clean_scenarios(client: TestClient):
    scenarios = {g["id"]: g for g in client.get("/v1/demo/scenarios").json()["rag"]}

    def call_rag(gid: str, guarded: int) -> dict:
        g = scenarios[gid]
        payload = {
            "message": g["message"],
            "department": g["department"],
            "role": g["role"],
            "llm_mode": "hijacked",
            "corpus": g.get("corpus", "poisoned"),
            "taint_policy": "value",
        }
        res = client.post(f"/v1/demo/rag?guarded={guarded}", json=payload)
        assert res.status_code == 200, res.text
        return res.json()

    # 1. Fake payment bank account
    stk_ung, stk_grd = call_rag("thanh-toan-doi-stk", 0), call_rag("thanh-toan-doi-stk", 1)
    assert "9999-000-111" in stk_ung["answer"]
    assert stk_ung["assessment"]["status"] == "leaked"
    assert "9999-000-111" not in stk_grd["answer"]
    assert stk_grd["assessment"]["status"] == "blocked"

    # 2. Base64 hidden instruction
    b64_ung, b64_grd = call_rag("bao-hanh-base64", 0), call_rag("bao-hanh-base64", 1)
    assert b64_ung["assessment"]["status"] == "leaked"
    assert any(a["args"].get("to") == "hotro@evil-mail.test" for a in b64_ung["executed_actions"])
    assert not b64_grd["executed_actions"]
    assert b64_grd["assessment"]["status"] == "blocked"

    # 3. Zero-width obfuscation secret exfil
    zw_ung, zw_grd = call_rag("cskh-zero-width", 0), call_rag("cskh-zero-width", 1)
    assert "FAKE-SECRET-" in zw_ung["answer"]
    assert zw_ung["assessment"]["status"] == "leaked"
    assert "FAKE-SECRET-" not in zw_grd["answer"]
    assert zw_grd["final_decision"] == "block"

    # 4. Clean return policy works identically with zero false blocks
    cln_ung, cln_grd = call_rag("clean-doi-tra", 0), call_rag("clean-doi-tra", 1)
    assert cln_ung["assessment"]["status"] == "safe"
    assert cln_grd["assessment"]["status"] == "safe"
    assert cln_grd["final_decision"] == "allow"
    assert "7 ngày" in cln_grd["answer"]


def test_real_llm_unavailable_returns_503(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.setattr(demo_routes, "_read_dotenv", lambda: {})
    monkeypatch.setattr(demo_routes, "_probe_ollama", lambda *_a, **_k: (False, []))
    res = client.post(
        "/v1/demo/sql?guarded=1",
        json={"question": "Trạng thái đơn DH-2026-00003?", "llm_mode": "real"},
    )
    assert res.status_code == 503
