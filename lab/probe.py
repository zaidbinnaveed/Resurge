"""Deterministic load and in-cluster connectivity assertion."""

import json
import socket
import sys
import time
from http.client import HTTPConnection


def main(mode):
    if mode not in {"healthy", "unavailable", "restored"}:
        raise ValueError("invalid probe")
    healthy = mode != "unavailable"
    trace = None
    samples = []
    for _ in range(5 if healthy else 3):
        start = time.monotonic()
        conn = HTTPConnection("gateway", 8080, timeout=5)
        try:
            conn.request("GET", "/transaction")
            response = conn.getresponse()
            result = json.loads(response.read(1024))
        finally:
            conn.close()
        if response.status != (200 if healthy else 503):
            raise RuntimeError(
                f"{mode} transaction {_ + 1} returned HTTP {response.status}"
            )
        expected = (
            {"approved": True, "cents": 1250, "currency": "TEST"} if healthy else None
        )
        if result["receipt"] != expected:
            raise RuntimeError("transaction mismatch")
        samples.append([response.status, (time.monotonic() - start) * 1000])
        trace = result["trace"]
        time.sleep(0.15)
    if healthy:
        # This same payment service just succeeded through checkout.
        ip = socket.gethostbyname("payment")
        try:
            with socket.create_connection((ip, 8080), timeout=3):
                raise RuntimeError("direct payment path unexpectedly allowed")
        except TimeoutError:
            print("direct payment blocked", file=sys.stderr)
    print(json.dumps({"trace": trace, "mode": mode, "samples": samples}))


if __name__ == "__main__":
    main(sys.argv[1])
