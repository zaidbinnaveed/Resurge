"""Post-lock independent accounting checks. No policy execution or refitting."""

import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path("research/evid-01")


def load(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


def main():
    for name, digest in load("integrity").items():
        assert (
            hashlib.sha256(
                (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
            ).hexdigest()
            == digest
        )
    data = load("observations")
    rows = load("manifest")
    metrics = load("metrics")["arms"]
    traces = json.loads(gzip.decompress((ROOT / "traces.json.gz").read_bytes()))
    assert set(traces) == set(metrics)
    assert len(data) == len({d["id"] for d in data}) == 132
    assert len({d["digest"] for d in data}) == 132
    for d, r in zip(data, rows, strict=True):
        assert d["id"] == r["nonce"]
        for x in d["pair"]:
            assert max(x["times"].values()) <= x["end"]
            assert all(t >= x["end"] for t, _, _ in x["follow"])
            assert x["pair"][1][-1] == x["pair"][2][-1] == 12
    for name, arm in traces.items():
        total = correct = wrong = 0
        matrix = metrics[name]["jointMatrix"]
        expected = [[0] * len(matrix[0]) for _ in matrix[0]]
        for o, r in zip(arm, rows, strict=True):
            calls = o.get("calls", [])
            assert len(set(calls)) == len(calls) <= 6
            assert set(calls) <= {
                "initial",
                "process",
                "dependency",
                "transaction",
                "mechanism",
                "challenge",
            }
            assert not o["answer"] or o["state"] == "FAULTY"
            actual = (
                "healthy"
                if r["truth"] == "healthy"
                else str(r["target"]) + "." + r["truth"]
            )
            guess = o["state"].lower()
            if guess == "faulty":
                guess = ".".join(map(str, o["answer"])) if o["answer"] else "unresolved"
            expected[matrix[0].index(actual)][matrix[0].index(guess)] += 1
            if guess not in ("unknown", "unresolved"):
                total += 1
                correct += int(actual == guess)
                wrong += int(actual != guess)
        assert expected == matrix[1]
        counts = metrics[name]["overall"]
        assert (total, correct, wrong) == tuple(
            counts[k] for k in ("submitted", "joint", "incorrect")
        )
    for a, b in (("fixed", "bedi"), ("enhanced", "adaptive-direct")):
        for x, y in zip(traces[a], traces[b], strict=True):
            assert (x["state"], x["answer"]) == (y["state"], y["answer"])
    print(
        len(traces),
        "arms checked,",
        len(rows),
        "cases. Fixed and adaptive outcomes agree.",
    )


if __name__ == "__main__":
    main()
