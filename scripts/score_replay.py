"""Evaluator process only. Copy verified sources into a fresh import directory."""

import hashlib
import importlib
import json
import sys
import tempfile
from pathlib import Path


def main():
    manifest = json.loads(Path("research/manifests/development.json").read_bytes())
    raw = json.load(sys.stdin)
    case = raw["id"]
    if case not in manifest["smoke"]:
        raise ValueError("development only")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for key, expected in manifest["hashes"].items():
            if key.endswith(".py"):
                source = Path("artifacts/cloud/scorer") / key
                target = root / "source" / key
            elif key == case + "/milestone.json":
                source = Path("artifacts/cloud/labels") / key
                target = root / "labels" / key
            else:
                continue
            content = source.read_bytes()
            if hashlib.sha256(content).hexdigest() != expected:
                raise ValueError("scorer integrity")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        sys.path.insert(0, str(root / "source"))
        official = importlib.import_module("evaluation")
        labels = root / "labels"
        runs = root / "runs"
        (runs / case).mkdir(parents=True)
        trace = raw["trace"]
        (runs / case / f"{case}.json").write_text(json.dumps(trace), encoding="utf8")
        result = official.evaluate_case(case, labels, runs)
        if result.get("error") not in (None, "unparsed_final_answer"):
            raise ValueError("unscorable")
        metrics = result["metrics"]
        # Compare official disk ingestion to its in-memory scoring primitives.
        parsed, _ = official.extract_final_answer_payload(trace)
        predicted = parsed["top_3_predictions"] if parsed else []
        direct = official.prediction_scores(
            predicted, official.load_ground_truth(labels, case)
        )
        direct.update(official.process_scores(labels, case, trace))
        if any(metrics[k] != v for k, v in direct.items()):
            raise ValueError("adapter mismatch")
        print(json.dumps(metrics, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
