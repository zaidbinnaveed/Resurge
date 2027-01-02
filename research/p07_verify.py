"""Offline P07 feasibility bounds and pinned development reproduction only."""

import csv
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REV = "0ff12478399ad7474d2790de2d61c5fdc7cc0858"


def best_power(groups, delta):
    """Most powerful randomized size .05 test for the fixed simple hypotheses."""
    # Condition on number of discordant groups, distributed identically under H0/H1.
    cells = []
    for n in range(groups + 1):
        mass = math.comb(groups, n) * 0.30**n * 0.70 ** (groups - n)
        count = 1
        for wins in range(n + 1):
            null = mass * count * 0.5**n
            count = count * (n - wins) // (wins + 1)
            ratio = (1 + delta / 0.30) ** wins * (1 - delta / 0.30) ** (n - wins)
            cells.append((ratio, null))
    remaining = 0.05
    power = 0.0
    for ratio, null in sorted(cells, reverse=True):
        take = min(null, remaining)
        power += take * ratio
        remaining -= take
        if remaining <= 0:
            break
    return power


def minimum_groups(delta):
    # An extra observation can always be ignored, so optimal power is monotone.
    low, high = 0, 800
    while high - low > 1:
        mid = (high + low) // 2
        if best_power(mid, delta) >= 0.8:
            high = mid
        else:
            low = mid
    if not best_power(low, delta) < 0.8 <= best_power(high, delta):
        raise ValueError("unbracketed power")
    return high


def materialize(work):
    pins = json.loads((ROOT / "research/p07-proposed-pins.json").read_bytes())
    if pins["source"] != REV:
        raise ValueError("revision drift")
    for name, digest in pins["git_content_sha256"].items():
        target = (work / name).resolve()
        if not target.is_relative_to(work):
            raise ValueError("pin path")
        data = subprocess.check_output(["git", "show", f"{REV}:{name}"], cwd=ROOT)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    def copy_verified(name, digest):
        target = work / "artifacts/cloud" / name
        data = (ROOT / "artifacts/cloud" / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("development asset drift")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    folder = work / "research/manifests"
    manifest = json.loads((folder / "development.json").read_bytes())
    for name, digest in manifest["hashes"].items():
        if name.endswith(".py"):
            copy_verified("scorer/" + name, digest)
    for name, digest in json.loads((folder / "react.json").read_bytes()).items():
        copy_verified("react/" + name, digest)
    labels = json.loads((folder / "p07a-evaluator.json").read_bytes())
    rows = csv.DictReader((folder / "p07a-observations.csv").read_text().splitlines())
    caches = {row["case"]: row["sha256"] for row in rows}
    ids = {f"d{i:02d}" for i in range(24)}
    if (
        not ids
        == set(labels)
        == set(caches)
        == {r["id"] for r in manifest["development"]}
    ):
        raise ValueError("development only")
    for case in sorted(ids):
        copy_verified(f"observations/{case}/tool_cache.json", caches[case])
        copy_verified(f"labels/{case}/milestone.json", labels[case])


def reproduce(work):
    materialize(work)
    subprocess.run(
        [sys.executable, "-E", "scripts/check_parity.py"], cwd=work, check=True
    )
    arms = ["hybrid", "relative", "gate-hybrid"]
    subprocess.run(
        [sys.executable, "-E", "scripts/p07a.py", *arms], cwd=work, check=True
    )
    (metrics,) = (work / "artifacts").glob("*.metrics")
    rows = [json.loads(line) for line in metrics.read_text().splitlines()]
    with (ROOT / "research/p07a-development.csv").open() as stream:
        archive = {r["mode"]: r for r in csv.DictReader(stream)}
    for arm in arms:
        subset = [r for r in rows if r["mode"] == arm]
        if sorted(r["id"] for r in subset) != [f"d{i:02d}" for i in range(24)]:
            raise ValueError("incomplete arm")
        for key in ("CA", "FA", "JRA", "ECR", "answer", "steps"):
            if sum(r["metrics"][key] for r in subset) != int(archive[arm][key]):
                raise ValueError((arm, key))
    print("All 18 development totals matched")


if __name__ == "__main__":
    for effect in (0.10, 0.05):
        print(effect, best_power(57, effect), best_power(114, effect), flush=True)
        print("Minimum independent groups", minimum_groups(effect), flush=True)
    with tempfile.TemporaryDirectory() as directory:
        reproduce(Path(directory).resolve())
