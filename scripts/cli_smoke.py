"""Run with an isolated DB and a free loopback port. Exercise real processes."""

import json
import socket
import subprocess
import sys
import time
from uuid import uuid4


def invoke(*args: str) -> dict | list:
    return json.loads(
        subprocess.check_output([sys.executable, "-m", "resurge.cli", *args])
    )


def main() -> None:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 8000))
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "resurge.api:create_app",
            "--factory",
            "--host",
            "127.0.0.1",
            "--no-access-log",
        ]
    )
    try:
        for _ in range(100):
            if server.poll() is not None:
                raise RuntimeError("server exited")
            try:
                with socket.create_connection(("127.0.0.1", 8000), timeout=0.2):
                    break
            except OSError:
                time.sleep(0.1)
        else:
            raise TimeoutError
        uid = invoke("create", uuid4().hex, "--key", uuid4().hex)["id"]
        invoke("run", uid, "--key", uuid4().hex)
        for _ in range(2):
            subprocess.run(
                [sys.executable, "-m", "resurge.worker"], check=True, timeout=20
            )
        assert invoke("show", uid)["state"] == "diagnosed"
        assert len(invoke("evidence", uid)) == 1
        assert len(invoke("audit", uid)) == 4
        print("CLI replay passed")
    finally:
        server.terminate()
        server.wait(timeout=10)


if __name__ == "__main__":
    main()
