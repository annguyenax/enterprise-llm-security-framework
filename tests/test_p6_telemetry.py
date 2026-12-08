"""P6 optional OpenTelemetry: off by default, metadata-only spans when on."""
from __future__ import annotations

import pytest

from app.core import telemetry


def test_disabled_by_default(monkeypatch):
    monkeypatch.delenv("OTEL_ENABLED", raising=False)
    telemetry.shutdown()
    assert telemetry.setup() is False and not telemetry.enabled()
    with telemetry.span("x", a=1) as sp:
        assert sp is None


def test_enabled_without_sdk_stays_off(monkeypatch):
    import builtins

    real_import = builtins.__import__

    def fake_import(name, *a, **k):
        if name.startswith("opentelemetry"):
            raise ImportError(name)
        return real_import(name, *a, **k)

    monkeypatch.setenv("OTEL_ENABLED", "1")
    monkeypatch.setattr(builtins, "__import__", fake_import)
    assert telemetry.setup() is False and not telemetry.enabled()


def test_spans_carry_metadata_only(monkeypatch):
    pytest.importorskip("opentelemetry.sdk")
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

    monkeypatch.setenv("OTEL_ENABLED", "1")
    exporter = InMemorySpanExporter()
    secret = "SECRET-PROMPT-123"
    try:
        assert telemetry.setup(exporter=exporter)
        app = FastAPI()
        telemetry.install_middleware(app)

        @app.post("/echo")
        def echo(body: dict) -> dict:
            return body

        assert TestClient(app).post("/echo", json={"q": secret}).status_code == 200
        with telemetry.span("guard", decision="allow"):
            pass
    finally:
        telemetry.shutdown()
    spans = exporter.get_finished_spans()
    by_name = {s.name: s for s in spans}
    assert by_name["http POST"].attributes["http.route"] == "/echo"
    assert by_name["http POST"].attributes["http.status_code"] == 200
    assert by_name["guard"].attributes["decision"] == "allow"
    assert all(secret not in str(dict(s.attributes)) for s in spans)
