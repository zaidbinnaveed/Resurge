"""Gateway v1. No injector, label, credential or storage dependencies."""

import hashlib
import json
import math
import time
from dataclasses import dataclass
from statistics import median

Point = tuple[float, float, float]  # failure fraction, p95 ms, fraction over 250 ms


def valid(x: Point) -> bool:
    return (
        len(x) == 3
        and all(type(v) in (float, int) and math.isfinite(v) for v in x)
        and 0 <= x[0] <= 1
        and 0 <= x[1] <= 60000
        and 0 <= x[2] <= 1
    )


@dataclass(frozen=True)
class Detector:
    normal: tuple[Point, ...]
    scale: Point
    cutoff: float

    def distance(self, x: Point) -> float:
        a, b, c = x
        u, v, w = self.scale
        return sorted(
            math.hypot((a - d) / u, (b - e) / v, (c - f) / w) for d, e, f in self.normal
        )[4]

    def scores(self, x: Point) -> Point:
        if not valid(x):
            raise ValueError("invalid telemetry")
        error, ms, used = x
        return (
            max(error / 0.2, ms / 500, used / 0.95),
            max(error / 0.05, ms / 250),
            self.distance(x) / self.cutoff,
        )

    def dump(self) -> bytes:
        return json.dumps(
            ["gateway-knn-v1", self.normal, self.scale, self.cutoff],
            allow_nan=False,
            separators=(",", ":"),
        ).encode()


def fit(train: list[Point], calibration: list[Point]) -> Detector:
    if (
        not 5 <= len(train) <= 512
        or len(calibration) < 100
        or not all(map(valid, train + calibration))
    ):
        raise ValueError("invalid reference data")

    def mad(i: int, floor: float) -> float:
        center = median(p[i] for p in train)
        return max(floor, median(abs(p[i] - center) for p in train))

    base = Detector(tuple(train), (mad(0, 0.01), mad(1, 15), mad(2, 0.05)), 1.0)
    distances = sorted(map(base.distance, calibration))
    return Detector(
        base.normal,
        base.scale,
        max(0.01, distances[math.ceil(0.99 * len(distances)) - 1]),
    )


def load(raw: bytes, digest: str) -> Detector:
    if len(raw) > 65536 or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("untrusted model")
    version, rows, scale, cutoff = json.loads(raw)
    if (
        version != "gateway-knn-v1"
        or not 5 <= len(rows) <= 512
        or not all(map(valid, rows))
        or len(scale) != 3
        or not all(
            type(v) in (int, float) and 0.000001 <= v <= 60000 for v in [*scale, cutoff]
        )
    ):
        raise ValueError("invalid model")
    return Detector(tuple(tuple(p) for p in rows), tuple(scale), cutoff)


@dataclass
class Stream:
    model: Detector
    last: int = -1
    streak: int = 0

    def alert(self, seq: int, x: Point | None, age: float, deadline: float) -> bool:
        if seq <= self.last:
            return False
        if seq != self.last + 1:
            self.streak = 0
        self.last = seq
        if (
            x is None
            or not valid(x)
            or not 0 <= age <= 30
            or not time.monotonic() < deadline
        ):
            self.streak = 0
            return False
        score = self.model.scores(x)[2]
        self.streak = (
            self.streak + 1 if score >= 1 and time.monotonic() < deadline else 0
        )
        return self.streak >= 2
