"""Bounded private file and loopback TCP workload for the disposable CI pod."""

import errno
import json
import os
import random
import resource
import signal
import socket
import struct
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median


def service(listener, noise, mode):
    while True:
        conn, _ = listener.accept()
        with conn:
            try:
                conn.recv(1)
                fault, strength = mode[0]
                if noise.random() < (
                    0.03 + strength / 30 if fault == "reset" else 0.03
                ):
                    conn.setsockopt(
                        socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0)
                    )
                    continue
                time.sleep(
                    noise.uniform(0.0004, 0.0018)
                    + (strength / 1000 if fault == "delay" else 0)
                )
                conn.sendall(b"y")
            except OSError:
                pass


def phase(rng, mode, route, closed, fault, strength, load, style, decoy, fd):
    mode[0] = (fault, strength)
    old = resource.getrlimit(resource.RLIMIT_FSIZE)
    if fault == "quota":
        resource.setrlimit(resource.RLIMIT_FSIZE, (65536, old[1]))

    def call():
        start = time.monotonic()
        reason = 0
        try:
            with socket.create_connection(
                closed if fault == "refused" else route, timeout=0.04
            ) as client:
                client.sendall(b"x")
                if client.recv(1) != b"y":
                    reason = 1
        except ConnectionRefusedError:
            reason = 2
        except TimeoutError:
            reason = 3
        except OSError:
            reason = 1
        return reason, (time.monotonic() - start) * 1000

    def written():
        return int(
            dict(l.split() for l in Path("/proc/self/io").read_text().splitlines())[
                "write_bytes:"
            ]
        )

    total = []
    writes = []
    net = []
    file_errors = failed = 0
    start = time.monotonic()
    cpu = time.process_time()
    before = written()
    with ThreadPoolExecutor(2) as executor:
        for i in range(18):
            t = time.monotonic()
            end = time.process_time() + load / 1000
            while time.process_time() < end:
                pass
            if decoy and i % 3 == 0:
                time.sleep(0.012)
            pending = executor.submit(call) if style == "overlap" else None
            tick = time.monotonic()
            issue = False
            try:
                for _ in range(1 + (strength // 3 if fault == "sync" else 0)):
                    os.lseek(fd, rng.randrange(16) * 8192, 0)
                    os.write(fd, b"z" * 8192)
                    os.fdatasync(fd)
            except OSError as e:
                if e.errno != errno.EFBIG:
                    raise
                file_errors += 1
                issue = True
            writes.append((time.monotonic() - tick) * 1000)
            calls = (
                [pending.result()]
                if pending
                else list(executor.map(lambda _: call(), range(2)))
                if style == "fanout"
                else [call()]
            )
            net.extend(calls)
            failed += int(issue or any(v[0] for v in calls))
            total.append((time.monotonic() - t) * 1000)
            time.sleep(0.002)
    if fault == "quota":
        resource.setrlimit(resource.RLIMIT_FSIZE, old)
    statuses, rtts = zip(*net)
    return [
        round(x, 5)
        for x in (
            time.monotonic() - start,
            median(total),
            max(total),
            failed,
            time.process_time() - cpu,
            written() - before,
            median(writes),
            max(writes),
            file_errors,
            median(rtts),
            max(rtts),
            statuses.count(1),
            statuses.count(2),
            statuses.count(3),
            len(net),
        )
    ]


def main():
    seed, fault, strength, load, style, decoy = json.loads(sys.argv[1])
    marker = Path("/scratch/started")
    if marker.exists():
        time.sleep(1800)
        return
    marker.touch()
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(8)
    # Bound but never listening. A refusal cannot contact a different service.
    closed = socket.socket()
    closed.bind(("127.0.0.1", 0))
    mode = [("", 0)]
    threading.Thread(
        target=service, args=(listener, random.Random(seed + 1), mode), daemon=True
    ).start()
    fd = os.open("/scratch/test", os.O_RDWR | os.O_CREAT, 0o600)
    result = [int(time.time())]
    rng = random.Random(seed)
    for stage in (False, True):
        result.append(
            phase(
                rng,
                mode,
                listener.getsockname(),
                closed.getsockname(),
                fault if stage else "",
                strength,
                load,
                style,
                stage and decoy,
                fd,
            )
        )
    os.close(fd)
    Path("/dev/termination-log").write_text(json.dumps(result))


if __name__ == "__main__":
    main()
