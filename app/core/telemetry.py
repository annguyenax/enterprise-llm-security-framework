"""Optional OpenTelemetry tracing (P6). Off by default.

Enable with OTEL_ENABLED=1 after `pip install -r requirements-otel.txt`.
OTEL_EXPORTER=console (default) prints spans to stdout; OTEL_EXPORTER=otlp
uses the OTLP/HTTP exporter if `opentelemetry-exporter-otlp-proto-http` is
installed (not a project requirement).

Privacy: spans carry only route, status, latency and guard decision metadata —
never prompts, documents, rows or answers.
"""
from __future__ import annotations

import logging
import os
import time
from contextlib import contextmanager
from typing import Iterator

log = logging.getLogger(__name__)
_tracer = None
_provider = None


def enabled() -> bool:
    return _tracer is not None


def setup(service_name: str = "shield-ai-gateway", exporter=None) -> bool:
    """Configure tracing if OTEL_ENABLED=1 and the SDK is importable."""
    global _tracer, _provider
    if os.getenv("OTEL_ENABLED", "0").strip() not in {"1", "true", "yes"}:
        return False
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
    except ImportError:
        log.warning("OTEL_ENABLED=1 but opentelemetry-sdk is not installed; tracing stays off")
        return False
    exporter_name = os.getenv("OTEL_EXPORTER", "console").strip().lower()
    if exporter is not None:
        exporter_name = "custom"
    else:
        exporter = ConsoleSpanExporter()
    if exporter_name == "otlp":
        try:
            from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
            exporter = OTLPSpanExporter()
        except ImportError:
            log.warning("OTLP exporter not installed; falling back to console")
    provider = TracerProvider(resource=Resource.create({"service.name": os.getenv("OTEL_SERVICE_NAME", service_name)}))
    provider.add_span_processor(BatchSpanProcessor(exporter))
    _provider = provider
    _tracer = provider.get_tracer("shield-ai")
    return True


@contextmanager
def span(name: str, **attributes) -> Iterator[object | None]:
    """Start a span when tracing is on; a cheap no-op otherwise."""
    if _tracer is None:
        yield None
        return
    with _tracer.start_as_current_span(name) as sp:
        for key, value in attributes.items():
            if value is not None:
                sp.set_attribute(key, value if isinstance(value, (str, int, float, bool)) else str(value))
        yield sp


def install_middleware(app) -> None:
    """Add one server span per HTTP request (route template, status, latency)."""
    if _tracer is None:
        return

    @app.middleware("http")
    async def _otel_middleware(request, call_next):
        start = time.perf_counter()
        with span("http " + request.method, **{"http.method": request.method}) as sp:
            response = await call_next(request)
            route = request.scope.get("route")
            if sp is not None:
                sp.set_attribute("http.route", getattr(route, "path", "unmatched"))
                sp.set_attribute("http.status_code", response.status_code)
                sp.set_attribute("shield.latency_ms", round((time.perf_counter() - start) * 1000, 3))
            return response


def shutdown() -> None:
    """Flush pending spans and disable tracing."""
    global _tracer, _provider
    if _provider is not None:
        _provider.force_flush()
        _provider.shutdown()
    _tracer = _provider = None
