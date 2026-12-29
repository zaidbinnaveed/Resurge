"""Bounded in-pod workload. Only loopback, private scratch and own counters."""

import json
import os
import random
import socket
import sys
import threading
import time
from pathlib import Path
from statistics import median


def counters():
    p = Path("/sys/fs/cgroup/cpu.stat")
    d = dict(line.split() for line in p.read_text().splitlines()) if p.exists() else {}
    io = dict(line.split() for line in Path("/proc/self/io").read_text().splitlines())
    return [
        int(d.get(k, -1)) for k in ("usage_usec", "throttled_usec", "nr_throttled")
    ] + [int(io["write_bytes:"])]


def phase(fault, rng, load, strength, fd, client, route):
    rtts = []
    sync = []
    total = []
    lost = retry = 0
    start = time.monotonic()
    before = counters()
    for step in range(24):
        tick = time.monotonic()
        end = time.process_time() + load / 1000
        if fault == "cpu":
            end += strength / 1000
        while time.process_time() < end:
            pass
        disk = time.monotonic()
        for _ in range(1 + (strength // 3 if fault == "disk" else 0)):
            os.lseek(fd, rng.randrange(32) * 16384, 0)
            os.write(fd, b"x" * 16384)
            os.fsync(fd)
        sync.append(time.monotonic() - disk)
        sent = time.monotonic()
        for attempt in range(2):
            msg = bytes([step, attempt])
            client.sendto(msg, route)
            try:
                if client.recv(16) == msg:
                    rtts.append(time.monotonic() - sent)
                    break
            except TimeoutError:
                pass
            lost += 1
            if not attempt:
                retry += 1
        total.append(time.monotonic() - tick)
        time.sleep(rng.uniform(0.002, 0.007))
    elapsed = time.monotonic() - start
    after = counters()

    def ms(v):
        return [round(1000 * fn(v), 3) if v else -1 for fn in (median, max)]

    return [
        round(elapsed, 5),
        *ms(total),
        24 - len(rtts),
        *[b - a if a >= 0 else -1 for a, b in zip(before, after, strict=True)],
        *ms(sync),
        *ms(rtts),
        lost,
        retry,
    ]


def main():
    seed, kind, load, strength = json.loads(sys.argv[1])
    marker = Path("/scratch/started")
    if marker.exists():
        time.sleep(1800)
        return
    marker.touch()
    rng = random.Random(seed)
    noise = random.Random(seed + 4000)
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind(("127.0.0.1", 0))
    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.settimeout(0.028)
    mode = ""

    def respond():
        while True:
            msg, peer = server.recvfrom(16)
            if noise.random() < (0.02 + strength / 40 if mode == "loss" else 0.02):
                continue
            time.sleep(
                noise.uniform(0.0003, 0.002)
                + (strength / 1000 if mode == "delay" else 0)
            )
            server.sendto(msg, peer)

    threading.Thread(target=respond, daemon=True).start()
    fd = os.open("/scratch/probe", os.O_RDWR | os.O_CREAT, 0o600)
    result = [int(time.time())]
    for mode in ("", kind):
        result.append(
            phase(mode, rng, load, strength, fd, client, server.getsockname())
        )
    os.close(fd)
    Path("/dev/termination-log").write_text(json.dumps(result))


if __name__ == "__main__":
    main()
