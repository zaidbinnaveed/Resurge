"""Private journal or transaction service and pod-local TCP dependency."""

import json
import os
import random
import socket
import sqlite3
import struct
import zlib
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median


def trial(args, path):
    seed, fault, weak, load, style, decoy, background = args
    random.Random(seed)
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(6)
    listener.settimeout(0.1)
    closed = socket.socket()
    closed.bind(("127.0.0.1", 0))
    peer = listener.getsockname()
    blocked = closed.getsockname()
    stop = threading.Event()
    current = ""

    def serve():
        noise = random.Random(seed + 99)
        while not stop.is_set():
            try:
                conn, _ = listener.accept()
            except TimeoutError:
                continue
            except OSError:
                return
            with conn:
                try:
                    conn.recv(1)
                    if noise.random() < (
                        0.12
                        if current == "reset" and weak
                        else 0.36
                        if current == "reset"
                        else 0.018
                    ):
                        conn.setsockopt(
                            socket.SOL_SOCKET,
                            socket.SO_LINGER,
                            struct.pack("hh" if os.name == "nt" else "ii", 1, 0),
                        )
                        continue
                    time.sleep(
                        noise.uniform(0.00025, 0.00125)
                        + ((0.002 if weak else 0.007) if current == "delay" else 0)
                    )
                    conn.sendall(b"y")
                except OSError:
                    pass

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    sql = style in ("transaction", "wal")
    db = sqlite3.connect(path) if sql else None
    if db:
        db.execute(
            "PRAGMA journal_mode=WAL"
            if style == "wal"
            else "PRAGMA journal_mode=DELETE"
        )
        db.execute("PRAGMA synchronous=FULL")
        db.execute("CREATE TABLE journal(id integer primary key, body blob)")
    else:
        fd = os.open(path, os.O_WRONLY | os.O_APPEND)

    def call():
        t = time.perf_counter()
        status = 0
        try:
            with socket.create_connection(
                blocked if current == "refused" else peer, timeout=0.05
            ) as c:
                c.sendall(b"x")
                if c.recv(1) != b"y":
                    status = 1
        except ConnectionRefusedError:
            status = 2
        except TimeoutError:
            status = 3
        except OSError:
            status = 1
        return status, 1000 * (time.perf_counter() - t)

    def measure(stage, pool):
        latency = []
        storage = []
        network = []
        errors = failures = written = 0
        allowed = (10 if weak else 6) * 8192 if current == "quota" else 2**20
        begin = time.perf_counter()
        cpu = time.process_time()
        for i in range(12):
            t = time.perf_counter()
            time.sleep(load / 1000)
            if stage and decoy and i % 4 == 0:
                time.sleep(0.006)
            pending = pool.submit(call) if style == "overlap" else None
            tick = time.perf_counter()
            n = 1
            if current == "sync":
                n += int(i % 3 == 0) if weak else 2
            if stage and background:
                n += 1
            failed = False
            for _ in range(n):
                if written + 8192 > allowed:
                    errors += 1
                    failed = True
                    break
                if db:
                    cursor = db.execute(
                        "INSERT OR REPLACE INTO journal(id, body) VALUES(1, ?)"
                        if style == "wal"
                        else "INSERT INTO journal(body) VALUES(?)",
                        (b"x" * 8192,),
                    )
                    db.commit()
                    db.execute(
                        "SELECT length(body) FROM journal WHERE id=?",
                        (cursor.lastrowid,),
                    ).fetchone()
                else:
                    payload = (
                        zlib.compress(b"x" * 8192)
                        if style == "compressed"
                        else b"x" * 8192
                    )
                    if os.write(fd, payload) != len(payload):
                        raise OSError("partial write")
                    os.fsync(fd)
                written += 8192
            storage.append(1000 * (time.perf_counter() - tick))
            if pending:
                replies = [pending.result()]
            elif style == "parallel":
                replies = list(pool.map(lambda _: call(), range(2)))
            else:
                replies = [call()]
            network.extend(replies)
            failures += int(failed or any(r[0] for r in replies))
            latency.append(1000 * (time.perf_counter() - t))
        codes, rtt = zip(*network)
        return [
            round(x, 6)
            for x in (
                time.perf_counter() - begin,
                median(latency),
                max(latency),
                failures,
                time.process_time() - cpu,
                written,
                median(storage),
                max(storage),
                errors,
                median(rtt),
                max(rtt),
                codes.count(1),
                codes.count(2),
                codes.count(3),
                len(codes),
            )
        ]

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            result = [int(time.time()), measure(False, pool)]
            current = fault
            result.append(measure(True, pool))
            result.append(
                (closed if current == "refused" else listener).getsockopt(
                    socket.SOL_SOCKET, socket.SO_ACCEPTCONN
                )
            )
            return result
    finally:
        stop.set()
        listener.close()
        closed.close()
        thread.join(0.3)
        if db:
            db.close()
        else:
            os.close(fd)
