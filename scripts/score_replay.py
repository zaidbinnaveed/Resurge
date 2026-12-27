"""Evaluator process only. Copy verified sources into a fresh import directory."""

import hashlib
import importlib
import json
import sys
import tempfile
from pathlib import Path


def main():
    data = Path("research/manifests/development.json").read_bytes()
    manifest = json.loads(data)
    raw = json.load(sys.stdin)
    case = raw["id"]
    development = sys.argv[1:] == ["--p07a"]
    category = "labels"
    if development:
        if (
            hashlib.sha256(data).hexdigest()
            != "9ed9438b36d22b8ae2509072cea7c11cf8ae2288bc0240bed8ae68947ed9ce2a"
        ):
            raise ValueError("split drift")
        pins = Path("research/manifests/p07a-evaluator.json").read_bytes()
        if (
            hashlib.sha256(pins).hexdigest()
            != "656164ddb869cf5238ac7632a6bedd1a811da48a7572d1a73ff82a207a23250c"
        ):
            raise ValueError("annotation drift")
        if case not in {row["id"] for row in manifest["development"]}:
            raise ValueError("development only")
        category = next(
            row["category"] for row in manifest["development"] if row["id"] == case
        )
        manifest["hashes"][case + "/milestone.json"] = json.loads(pins)[case]
    elif case not in manifest["smoke"]:
        raise ValueError("development only")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for key, expected in manifest["hashes"].items():
            if key.endswith(".py"):
                source = Path("artifacts/cloud/scorer") / key
                target = root / "source" / key
            elif key == case + "/milestone.json":
                source = Path("artifacts/cloud/labels") / key
                target = root / category / key
            else:
                continue
            content = source.read_bytes()
            if hashlib.sha256(content).hexdigest() != expected:
                raise ValueError("scorer integrity")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        sys.path.insert(0, str(root / "source"))
        official = importlib.import_module("evaluation")
        labels = root / category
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
        direct.update(
            official.process_scores(
                labels,
                case,
                trace,
                disable_getalerts_credit=category == "performance" and direct["CA"] < 1,
            )
        )
        if any(metrics[k] != v for k, v in direct.items()):
            raise ValueError("adapter mismatch")
        if development:
            truth = official.load_ground_truth(labels, case)
            candidates = raw["candidates"]
            for k in (1, 3, 5):
                for metric in ("CA", "JRA"):
                    metrics[f"{metric}@{k}"] = max(
                        (
                            official.prediction_scores([item], truth)[metric]
                            for item in candidates[:k]
                        ),
                        default=0,
                    )
        print(json.dumps(metrics, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
