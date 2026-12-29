"""RE1 aligned metric grids. Ground truth stays outside feature extraction."""

import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np
from learn02_fetch import ROOT
from p07a_learn import SOURCES

CHANNELS = ("cpu", "mem", "latency", "error", "load")
ALIAS = {
    "container-cpu-usage-seconds-total": "cpu",
    "container-memory-working-set-bytes": "mem",
    "istio-latency-90": "latency",
    "istio-error-total": "error",
    "istio-request-total": "load",
    "latency-90": "latency",
    "workload": "load",
}
GROUPS = {
    "OB": [
        "adservice",
        "cartservice",
        "checkoutservice",
        "currencyservice",
        "productcatalogservice",
    ],
    "SS": ["carts", "catalogue", "orders", "payment", "user"],
}


def partition(system, service):
    if system == "TT":
        return "validation"
    return ("train", "train", "train", "dev", "cal")[GROUPS[system].index(service)]


def grid(headers, columns):
    times = [
        np.asarray([np.nan if value == "" else value for value in c], float)
        for h, c in zip(headers, columns, strict=True)
        if h == "time"
    ]
    t = times[0].copy()
    for other in times[1:]:
        t = np.where(np.isfinite(t), t, other)
    mid = np.nanmedian(t)
    indices = np.array([np.nanargmin(abs(t - mid - d)) for d in range(-300, 300, 10)])
    if np.max(abs(t[indices] - mid - np.arange(-300, 300, 10))) > 5:
        raise ValueError("time grid")
    services = {}
    for h, c in zip(headers, columns, strict=True):
        name, _, channel = h.rpartition("_")
        channel = ALIAS.get(channel, channel)
        if channel not in CHANNELS:
            continue
        values = np.array(
            [float(c[i]) if c[i] not in (None, "") else np.nan for i in indices]
        )
        values[~np.isfinite(values)] = np.nan
        if np.isfinite(values).sum() >= 10:
            services.setdefault(name, np.full((5, 60), np.nan))[
                CHANNELS.index(channel)
            ] = values
    names = sorted(services)
    return mid, names, np.stack([services[n] for n in names])


def read(system):
    if system == "TT":
        import pyarrow.parquet as pq

        for path, sha in json.loads((ROOT / "manifest.json").read_bytes()).items():
            raw = (ROOT / sha).read_bytes()
            if hashlib.sha256(raw).hexdigest() != sha:
                raise ValueError("source")
            table = pq.read_table(io.BytesIO(raw), use_threads=False)
            yield (
                path,
                sha,
                path.split("/")[0].split("_", 1)[1].rsplit("_", 1)[0],
                grid(table.column_names, [c.to_numpy() for c in table.columns]),
            )
    else:
        path = Path(f"artifacts/RE1-{system}.zip")
        with path.open("rb") as f:
            if hashlib.file_digest(f, "md5").hexdigest() != SOURCES[system]:
                raise ValueError("source")
        with zipfile.ZipFile(path) as z:
            for name in sorted(z.namelist()):
                if not name.endswith("/data.csv"):
                    continue
                raw = z.read(name)
                reader = csv.reader(io.StringIO(raw.decode()))
                h = next(reader)
                yield (
                    name,
                    hashlib.sha256(raw).hexdigest(),
                    name.split("/")[-3],
                    grid(h, list(zip(*reader, strict=True))),
                )


def prepare():
    records = []
    seen = set()
    for system in ("OB", "SS", "TT"):
        for name, sha, label, (t, services, x) in read(system):
            service, fault = label.rsplit("_", 1)
            split = partition(system, service)
            key = hashlib.sha256(x.tobytes()).hexdigest()
            if (
                sha in seen
                or key in seen
                or any(
                    r["system"] == system
                    and abs(r["mid"] - t) < 600
                    and r["split"] != split
                    for r in records
                )
            ):
                raise ValueError("duplicate or overlap")
            seen.update([key, sha])
            np.savez(ROOT / (sha + ".npz"), services=services, x=x)
            records.append(
                {
                    "system": system,
                    "source": name,
                    "sha": sha,
                    "mid": t,
                    "grid": key,
                    "split": split,
                    "y": [service, fault],
                }
            )
        print(system, len(records), flush=True)
    if len(records) != 375:
        raise ValueError("size")
    (ROOT / "index.json").write_text(json.dumps(records, sort_keys=True))


def convert(x, mode):
    # Do not difference already varying rate series. Remove negative reset intervals.
    x = x.copy()
    for j in (0, 3, 4):
        v = x[:, j]
        d = np.diff(v, axis=1)
        mask = (np.sum(d < 0, axis=1) <= 1) & (np.sum(d > 0, axis=1) >= 10)
        if mode == "force":
            mask[:] = True
        if mode != "raw":
            v[mask, 0] = np.nan
            v[mask, 1:] = np.where(d[mask] >= 0, d[mask] / 10, np.nan)
    return x


def features(x, mode="auto", robust=True):
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        x = convert(x, mode)
        b, a = x[:, :, :30], x[:, :, 30:]
        center = np.nanmedian(b, axis=2) if robust else np.nanmean(b, axis=2)
        scale = (
            1.4826 * np.nanmedian(abs(b - center[:, :, None]), axis=2)
            if robust
            else np.nanstd(b, axis=2)
        )
        scale = np.maximum(scale, abs(center) * 0.03 + 1e-9)
        z = np.clip((a - center[:, :, None]) / scale[:, :, None], -12, 12) / 12
        level = np.nanmedian(z, axis=2)
        shift = np.tanh(
            np.nanmedian(a, axis=2) / (abs(center) + scale)
            - center / (abs(center) + scale)
        )
        return np.nan_to_num(
            np.stack(
                [
                    level,
                    np.nanmean(z, axis=2),
                    np.nanmean(z[:, :, :6], axis=2),
                    np.nanmean(z[:, :, -6:], axis=2),
                    np.nanmax(z, axis=2),
                    np.nanmin(z, axis=2),
                    np.mean(np.isnan(x), axis=2),
                    shift,
                    level - np.nanmedian(level, axis=0),
                    shift - shift[:, 4:5],
                ],
                axis=2,
            )
        ).reshape(len(x), -1)


if __name__ == "__main__":
    prepare()
