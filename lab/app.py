"""Bounded synthetic transaction service. No external payment endpoint."""

import json
import os
import threading
import time
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    SpanExporter,
    SpanExportResult,
)
from opentelemetry.trace import SpanKind, StatusCode
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from prometheus_client import CollectorRegistry, Counter, Histogram
from prometheus_client.openmetrics.exposition import (
    CONTENT_TYPE_LATEST,
    generate_latest,
)

NEXT = {"gateway": "checkout", "checkout": "payment", "payment": None}
PROP = TraceContextTextMapPropagator()
RECEIPT = {"currency": "TEST", "cents": 1250, "approved": True}


def event(kind, service, ctx, parent, status):
    return {
        "version": 1,
        "kind": kind,
        "namespace": "resurge-lab",
        "service": service,
        "trace": f"{ctx.trace_id:032x}",
        "span": f"{ctx.span_id:016x}",
        "parent": f"{parent:016x}",
        "status": status,
        "timestamp": time.time(),
    }


def emit(record):
    print(json.dumps(record, separators=(",", ":")), flush=True)


class Exporter(SpanExporter):
    def __init__(self, write):
        self.write = write

    def export(self, spans):
        for span in spans:
            self.write(
                event(
                    "span",
                    span.resource.attributes["service.name"],
                    span.context,
                    span.parent.span_id if span.parent else 0,
                    span.attributes["http.response.status_code"],
                )
            )
        return SpanExportResult.SUCCESS


def create(service, listen, *, write=emit, downstream=None):
    target = NEXT[service]
    provider = TracerProvider(
        resource=Resource.create({"service.name": service}), shutdown_on_exit=False
    )
    provider.add_span_processor(SimpleSpanProcessor(Exporter(write)))
    tracer = provider.get_tracer("resurge.lab", "1")
    registry = CollectorRegistry()
    disconnects = Counter(
        "resurge_peer_disconnects",
        "Client disconnected during HTTP handling",
        registry=registry,
    )

    class Server(ThreadingHTTPServer):
        slots = threading.BoundedSemaphore(4)

        def process_request(self, request, client_address):
            if not self.slots.acquire(blocking=False):
                self.shutdown_request(request)
                return
            try:
                super().process_request(request, client_address)
            except Exception:
                self.slots.release()
                raise

        def process_request_thread(self, request, client_address):
            try:
                super().process_request_thread(request, client_address)
            finally:
                self.slots.release()

        def finish_request(self, request, client_address):
            try:
                super().finish_request(request, client_address)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                disconnects.inc()

    count = Counter(
        "resurge_transactions",
        "Synthetic transactions",
        ["service", "status"],
        registry=registry,
    )
    duration = Histogram(
        "resurge_seconds", "Wall duration", ["service"], registry=registry
    )

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def setup(self):
            super().setup()
            self.connection.settimeout(4)

        def reply(self, code, body, mime="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/ready":
                return self.reply(200, b'{"ready":true}')
            if self.path == "/metrics":
                return self.reply(200, generate_latest(registry), CONTENT_TYPE_LATEST)
            if self.path != "/transaction":
                return self.reply(404, b"{}")
            start = time.monotonic()
            context = (
                PROP.extract({"traceparent": self.headers.get("traceparent", "")})
                if service != "gateway"
                else None
            )
            with tracer.start_as_current_span(
                "GET /transaction", context=context, kind=SpanKind.SERVER
            ) as span:
                ctx = span.get_span_context()
                trace = f"{ctx.trace_id:032x}"
                status = 200
                if target:
                    outgoing = {}
                    PROP.inject(outgoing)
                    host, port = downstream or (target, 8080)
                    conn = HTTPConnection(
                        host, port, timeout=2.5 if service == "gateway" else 1
                    )
                    try:
                        conn.request("GET", "/transaction", headers=outgoing)
                        res = conn.getresponse()
                        if res.status != 200 or json.loads(res.read(1025)) != {
                            "receipt": RECEIPT,
                            "trace": trace,
                        }:
                            status = 503
                    except (OSError, HTTPException, ValueError):
                        status = 503
                    finally:
                        conn.close()
                if status != 200:
                    span.set_status(StatusCode.ERROR)
                span.set_attribute("http.response.status_code", status)
                count.labels(service, str(status)).inc(exemplar={"trace_id": trace})
                duration.labels(service).observe(time.monotonic() - start)
                write(
                    event(
                        "log",
                        service,
                        ctx,
                        span.parent.span_id if span.parent else 0,
                        status,
                    )
                )
            payload = {"trace": trace, "receipt": RECEIPT if status == 200 else None}
            self.reply(status, json.dumps(payload).encode())

    return Server(listen, Handler)


if __name__ == "__main__":
    with create(os.environ["SERVICE"], ("0.0.0.0", 8080)) as server:
        server.serve_forever()
