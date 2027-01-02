"""Download only the pinned public RE1 Train Ticket metrics."""

import hashlib
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REV = "8b6c06a7a15bcecdbf70b611a13b789c5925dc17"
BASE = "https://huggingface.co/"
REPO = "datasets/phamquiluan/RCAEval"
ROOT = Path("artifacts/learn02")


def fetch(item):
    name = item["rfilename"]
    sha = item["lfs"]["sha256"]
    assert len(sha) == 64 and int(sha, 16)
    p = ROOT / sha
    for attempt in range(4):
        try:
            if not p.exists():
                with urllib.request.urlopen(
                    f"{BASE}{REPO}/resolve/{REV}/{name}", timeout=60
                ) as response:
                    b = response.read()
                if hashlib.sha256(b).hexdigest() != sha:
                    raise ValueError("digest")
                p.write_bytes(b)
            if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
                raise ValueError("cache")
            return name, sha
        except OSError:
            if attempt == 3:
                raise
            time.sleep(3 + attempt * 5)


def main():
    ROOT.mkdir(exist_ok=True)
    with urllib.request.urlopen(
        f"{BASE}api/{REPO}/revision/{REV}?blobs=true"
    ) as response:
        files = [
            i
            for i in json.load(response)["siblings"]
            if i["rfilename"].startswith("re1tt_")
            and i["rfilename"].endswith("/metrics.parquet")
        ]
    assert len(files) == 125
    with ThreadPoolExecutor(4) as pool:
        (ROOT / "manifest.json").write_text(
            json.dumps(dict(pool.map(fetch, files)), sort_keys=True)
        )


if __name__ == "__main__":
    main()
