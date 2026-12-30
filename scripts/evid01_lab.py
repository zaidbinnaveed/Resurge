"""No cluster credentials. Loopback-only temporary application instances."""

import base64
import contextlib
import hashlib
import http.client
import json
import os
import platform
import random
import secrets
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import zlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from statistics import median

CELLS = {
    "normal": "healthy",
    "slow": "healthy",
    "blind": "healthy",
    "quiet": "healthy",
    "false-warning": "healthy",
    "stale-warning": "healthy",
    "concurrent": "healthy",
    "ceiling": "quota",
    "file-gap": "quota",
    "weak": "quota",
    "mixed": "quota",
    "unbound": "refused",
    "network-gap": "refused",
    "cached-ok": "refused",
    "long-peer": "delay",
    "late-gap": "delay",
    "expired": "delay",
    "unrelated": "delay",
    "bad-result": "other",
    "bad-blind": "other",
    "worker-exit": "exit",
    "exit-gap": "exit",
}
ROOT = Path("research/evid-01")


def plan(job):
    rng = random.Random(8100 + job)
    order = list(CELLS)
    rng.shuffle(order)
    for c in order:
        yield {
            "case": c,
            "target": rng.randrange(2),
            "truth": CELLS[c],
            "nonce": rng.randrange(10000, 999999),
            "mask": "file"
            if c == "file-gap"
            else "tcp"
            if c in ("network-gap", "late-gap")
            else "",
            "job": job,
            "app": "http" if job % 2 == 0 else "queue",
            "pace": (0, 2, 5)[job // 2],
        }


def ms():
    return 60000 + time.monotonic_ns() // 1000000


class Api(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if not secrets.compare_digest(
            self.headers.get("X-Lab", ""), os.environ["EVID_CAP"]
        ):
            self.send_error(403)
            return
        port, action, n = json.loads(
            self.rfile.read(int(self.headers["Content-Length"]))
        )
        assert type(port) is int and 1024 <= port <= 65535
        result = [1]
        if action != "ping":
            code, elapsed = peer(port)
            reject = int(action == "deny" and not code)
            answer = None
            if not (reject or code):
                db = self.server.db
                db.execute("insert into t values(?,?)", (2 * n, bytes(8192)))
                db.commit()
                answer = db.execute(
                    "select a from t order by rowid desc limit 1"
                ).fetchone()[0]
                if action == "wrong":
                    answer += 1
            result = [answer, code, elapsed, reject, 8192 if answer is not None else 0]
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())


def peer(port):
    t = time.perf_counter()
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.4) as s:
            code = int(s.recv(1) != b"Y")
    except ConnectionRefusedError:
        code = 2
    except TimeoutError:
        code = 3
    except OSError:
        code = 1
    return code, round((time.perf_counter() - t) * 1000, 3)


@contextlib.contextmanager
def endpoint(delay, closed):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        done = threading.Event()

        def serve():
            while not done.is_set():
                try:
                    c, _ = sock.accept()
                except TimeoutError:
                    continue
                with c:
                    time.sleep(delay)
                    c.sendall(b"Y")

        if not closed:
            sock.listen()
            sock.settimeout(0.02)
            thread = threading.Thread(target=serve, daemon=True)
            thread.start()
        try:
            yield sock
        finally:
            done.set()
            if not closed:
                thread.join(1)


@contextlib.contextmanager
def application(app):
    with tempfile.TemporaryDirectory() as folder:
        command = (
            [sys.executable, str(Path(__file__).resolve()), "api"]
            if app == "http"
            else ["node", str(Path(__file__).with_name("evid01_worker.cjs").resolve())]
        )
        cap = secrets.token_hex(24)
        with subprocess.Popen(
            command,
            cwd=folder,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            env={"PATH": os.environ["PATH"], "EVID_CAP": cap},
        ) as proc:
            try:
                if app == "http":
                    addr = int(proc.stdout.readline())

                def request(port, action, n):
                    if proc.poll() is not None:
                        return [None, 1, 0, 0, 0]
                    data = json.dumps([port, action, n])
                    if app == "http":
                        conn = http.client.HTTPConnection("127.0.0.1", addr, timeout=2)
                        try:
                            conn.request("POST", "/", data, {"X-Lab": cap})
                            return json.loads(conn.getresponse().read(256))
                        finally:
                            conn.close()
                    proc.stdin.write(data + "\n")
                    proc.stdin.flush()
                    return json.loads(proc.stdout.readline(256))

                yield proc, request
            finally:
                if proc.poll() is None:
                    proc.kill()
                proc.wait(timeout=2)


def measure(request, sock, action, nonce, pace, amount):
    start = ms()
    lat = []
    net = []
    codes = []
    failures = written = denied = 0
    for j in range(amount):
        time.sleep(pace / 1000)
        tick = time.perf_counter()
        n = nonce + j
        answer, code, rtt, reject, size = request(sock.getsockname()[1], action(j), n)
        lat.append(round(1000 * (time.perf_counter() - tick), 3))
        net.append(round(rtt, 3))
        codes.append(code)
        failures += int(answer is None)
        denied += reject
        written += size
    return [
        (ms() - start) / 1000,
        median(lat),
        max(lat),
        failures,
        None,
        written,
        None,
        None,
        denied,
        median(net),
        max(net),
        codes.count(1),
        codes.count(2),
        codes.count(3),
        amount,
    ], int(answer == 2 * n)


def sample(r, i):
    c = (
        r["case"]
        if i == r["target"]
        else ("slow" if r["case"] == "concurrent" else "normal")
    )
    fault = CELLS[c]
    lag = 0.085 if fault == "delay" else 0.021 if c == "slow" else 0

    def action(j):
        if fault == "quota" and (c != "weak" or j % 6 == 0):
            return "deny"
        return "wrong" if fault == "other" else "ok"

    with application(r["app"]) as (proc, request), endpoint(0, False) as healthy:
        n = r["nonce"] + 100 * i
        base, _ = measure(request, healthy, lambda j: "ok", n, r["pace"], 12)
        start = ms()
        if fault == "exit":
            proc.terminate()
            proc.wait(timeout=2)
        with endpoint(lag, fault == "refused") as sock:
            port = sock.getsockname()[1]
            at = ms()
            live = int(proc.poll() is None)
            ready = int(request(port, "ping", 0)[0] == 1)
            listen = sock.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN)
            incident, _ = measure(request, sock, action, n + 20, r["pace"], 12)
            observed = ms()
            # The harness supplies this exact bound endpoint to every transaction.
            code, wait = peer(port)
            peer_at = ms()
            check, ok = measure(request, sock, action, n + 40, 0, 1)
            checked_at = ms()
            _, repeat = measure(request, sock, action, n + 50, 0, 1)
            evidence = {
                "live": live,
                "ready": ready,
                "listen": listen,
                "peer": int(code == 0),
                "wait": wait,
                "client": incident[3],
                "latency": incident[2],
                "reject": incident[8],
                "wire": incident[12],
                "rtt": incident[9],
                "correct": ok,
                "speed": check[2],
                "repeat": repeat,
                "route": int(sock.getsockname() == ("127.0.0.1", port)),
                "cache": ready,
                "baseline": base[9],
            }
            if c in ("false-warning", "stale-warning", "cached-ok", "mixed"):
                evidence["cache"] = int(c in ("cached-ok", "mixed"))
            if c == "mixed":
                # Inject a false application refusal counter alongside real rejections.
                evidence["wire"] = 3
                incident[12] = 3
            if c in ("blind", "bad-blind"):
                evidence.update(correct=None, speed=None, repeat=None)
            if c == "exit-gap":
                evidence["live"] = None
            if c == "quiet":
                evidence["client"] = evidence["latency"] = None
            if r["mask"] == "tcp":
                evidence["wire"] = evidence["rtt"] = None
            if r["mask"] == "file":
                evidence["reject"] = None
            times = {
                k: at
                if k in ("listen", "live", "ready")
                else observed
                if k in ("client", "latency", "wire", "rtt", "reject")
                else ms()
                for k in evidence
            }
            times.update(
                baseline=start,
                peer=peer_at,
                wait=peer_at,
                correct=checked_at,
                speed=checked_at,
            )
            if c == "stale-warning":
                times["cache"] = max(0, at - 60000)
            end = ms()
            follow = []
            if c in ("expired", "unrelated", "long-peer"):
                if c == "unrelated":
                    # Negative control changes an unrelated disposable file.
                    with tempfile.TemporaryFile() as f:
                        f.write(b"control")
                for j in range(3):
                    dest = healthy if c == "expired" else sock
                    val, correct = measure(request, dest, action, n + 60 + j, 0, 1)
                    follow.append([ms(), val[2], correct])
            return {
                "pair": [start, base, incident, listen],
                "values": evidence,
                "times": times,
                "end": end,
                "follow": follow,
            }


def collect(job):
    assert (
        0 <= job < 6
        and platform.system() == "Linux"
        and os.getenv("GITHUB_ACTIONS") == "true"
    )
    t = ms()
    print(
        "ENV01",
        json.dumps(
            [
                job,
                platform.release(),
                platform.machine(),
                platform.python_version(),
                sqlite3.sqlite_version,
                subprocess.check_output(["node", "--version"], text=True).strip(),
            ]
        ),
        flush=True,
    )
    for row in plan(job):
        assert ms() - t < 180000
        raw = json.dumps(
            [row["nonce"], sample(row, 0), sample(row, 1)], allow_nan=False
        ).encode()
        print(
            "OBS01",
            hashlib.sha256(raw).hexdigest(),
            base64.b64encode(zlib.compress(raw)).decode(),
            flush=True,
        )
    import resource

    print(
        "END01",
        json.dumps(
            [
                ms() - t,
                time.process_time(),
                resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            ]
        ),
        flush=True,
    )


if __name__ == "__main__":
    if sys.argv[1] == "api":
        with HTTPServer(("127.0.0.1", 0), Api) as server:
            server.db = sqlite3.connect("store.db")
            server.db.execute("create table t(a int,b blob)")
            print(server.server_port, flush=True)
            server.serve_forever()
    else:
        collect(int(sys.argv[1]))
