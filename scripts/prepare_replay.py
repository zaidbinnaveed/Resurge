"""Fetch only development assets from the pinned upstream, never run them here."""

import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any

PIN = "a38ef39616e1d1dfaa497948eb140ce5d58223cc"
REPO = "LLM4Ops/Cloud-OpsBench"
BASE = f"https://raw.githubusercontent.com/{REPO}/{PIN}"
ROOT = Path("artifacts/cloud")
CATEGORIES = {
    "boutique": "admission codedefect infrastructure performance runtime scheduling service startup",
    "trainticket": "performance runtime service startup",
}


def fetch(url: str, path: Path) -> bytes:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        tmp = path.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "-q",
                "--proto",
                "=https",
                "-fsS",
                "--retry",
                "2",
                "--max-time",
                "120",
                "--max-filesize",
                "32000000",
                url,
                "-o",
                str(tmp),
            ],
            check=True,
        )
        tmp.replace(path)
    return path.read_bytes()


def select() -> list[dict[str, Any]]:
    rows = []
    for system, categories in CATEGORIES.items():
        for category in categories.split():
            key = f"{system}/{category}"
            data = fetch(
                f"https://api.github.com/repos/{REPO}/contents/benchmark/{key}?ref={PIN}",
                ROOT / "private" / key / "index.json",
            )
            names = [r["name"] for r in json.loads(data) if r["type"] == "dir"]
            if len(names) < 2 or not all(
                re.fullmatch(r"[a-zA-Z0-9_.-]+", s) and s not in (".", "..")
                for s in names
            ):
                raise ValueError("unexpected case layout")
            for name in sorted(
                names,
                key=lambda n: hashlib.sha256(
                    f"resurge-dev-v1/{key}/{n}".encode()
                ).digest(),
            )[:2]:
                rows.append(
                    {
                        "id": f"d{len(rows):02d}",
                        "system": system,
                        "category": category,
                        "name": name,
                    }
                )
    return rows


def main() -> None:
    for key, expected in json.loads(
        Path("research/manifests/react.json").read_bytes()
    ).items():
        data = fetch(f"{BASE}/agents/cloudops_agent/{key}", ROOT / "react" / key)
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("harness drift")
    rows = select()
    (ROOT / "private" / "dev.json").write_text(json.dumps(rows, indent=2))
    hashes = {}
    for filename in [
        "evaluation.py",
        *(
            f"evaluation_utils/{s}.py"
            for s in ("__init__", "schema", "evaluator", "matcher", "io", "enumerator")
        ),
    ]:
        payload = fetch(
            f"{BASE}/agents/cloudops_agent/{filename}", ROOT / "scorer" / filename
        )
        hashes[filename] = hashlib.sha256(payload).hexdigest()
    for i in (14, 22):
        row = rows[i]
        path = "/".join(row[k] for k in ("system", "category", "name"))
        for directory, filename in [
            ("benchmark", "tool_cache.json"),
            ("process-label", "milestone.json"),
        ]:
            payload = fetch(
                f"{BASE}/{directory}/{path}/{filename}",
                ROOT
                / ("observations" if directory == "benchmark" else "labels")
                / row["id"]
                / filename,
            )
            json.loads(payload)
            hashes[row["id"] + "/" + filename] = hashlib.sha256(payload).hexdigest()
    manifest = {
        "pin": PIN,
        "hashes": hashes,
        "development": rows,
        "smoke": ["d14", "d22"],
    }
    if manifest != json.loads(Path("research/manifests/development.json").read_bytes()):
        raise ValueError("upstream drift")
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    main()
