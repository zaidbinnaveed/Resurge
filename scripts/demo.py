"""Read-only P09 presenter. No database, network, model, or cluster client."""

import argparse
import json
import re
from pathlib import Path

ARCHIVE = (
    Path(__file__).resolve().parents[1] / "docs/implementation/diagnostics/P09-demo.txt"
)


def render(lines, revision):
    """Require one complete, ordered lab sequence. Emit only bounded measurements."""
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("invalid revision")
    events = iter(lines)
    prefixes = (
        "CLI replay passed",
        "P08 serial_reads=",
        "P06 trial",
        "P04 probe ",
        "P05 grounded abstention ",
        "observation ",
        "P06 preauthorized ",
        "P06 admission ",
        "P06 verifying ",
        "P06 verifier ",
        "P06 stop blocked ",
        "Forbidden as expected:",
        "P06 stage dry-run",
    )

    def take(pattern):
        for raw in events:
            line = raw.rstrip()
            if not line.startswith(prefixes) and not line.endswith(" Synced Healthy"):
                continue
            match = re.fullmatch(pattern, line)
            if match is None:
                raise ValueError("unexpected sequence, expected " + pattern)
            return match.groups()
        raise ValueError("incomplete run, expected " + pattern)

    def probe(mode, status, count):
        alerts = r"\[1, 2\]" if status == 503 else r"\[\]"
        (samples,) = take(rf"P04 probe {mode} (\[.{{1,600}}\]) alerts {alerts}")
        rows = json.loads(samples)
        if len(rows) != count or any(code != status for code, _ in rows):
            raise ValueError("unexpected probe results")

    (elapsed,) = take(r"CLI replay passed elapsed_ms=(\d{1,8}\.\d)")
    (p95,) = take(
        r"P08 serial_reads=100 median_ms=[\d.]+ p95_ms=(\d{1,6}\.\d{3}) max_ms=.*"
    )
    take(revision + " Synced Healthy")
    take(
        r"Forbidden as expected: GET /api/v1/namespaces/resurge-monitor/pods\?limit=1 HTTP 403"
    )
    take(
        "Forbidden as expected: POST /api/v1/namespaces/resurge-lab/configmaps HTTP 403"
    )
    take(
        "P06 stage dry-run passed, cross-scope creates, direct writes and secrets denied"
    )
    seen = set()
    table = []
    for trial in range(1, 5):
        policy = "receipt-v1" if trial < 4 else "reject-control-v1"
        outcome = "recovered" if trial < 4 else "escalated"
        take(f"P06 trial {trial} {policy}")
        probe("healthy", 200, 5)
        take("observation healthy diagnosed evidence 1")
        probe("unavailable", 503, 3)
        (raw,) = take(r"P05 grounded abstention (.{1,1024})")
        decision = json.loads(raw)
        if (
            decision["abstain"] != "missing_mechanism"
            or len(set(decision["refs"])) != 2
        ):
            raise ValueError("unexpected diagnostic evidence")
        take("observation unavailable escalated evidence 0")
        (digest,) = take(r"P06 preauthorized ([0-9a-f]{64}) .*")
        if digest in seen:
            raise ValueError("duplicate proposal")
        seen.add(digest)
        take("P06 admission rejected substituted revision")
        take(f"P06 verifying {trial} {digest}")
        take(revision + " Synced Healthy")
        probe("restored", 200, 5)
        take("observation restored diagnosed evidence 1")
        take(f"P06 verifier {digest} {outcome} functional True policy {policy}")
        detect, total = map(
            int,
            take(
                rf"P06 trial={trial} detection_pipeline_ms=(\d{{1,8}}) end_to_end_ms=(\d{{1,8}})"
            ),
        )
        if not 0 < detect <= total:
            raise ValueError("invalid timing")
        table.append(
            f"  {trial}    {detect / 1000:7.3f} s    {total / 1000:7.3f} s    {policy:18}  {outcome}"
        )
    take("P06 stop blocked redispatch after role revocation")
    if any(line.startswith(prefixes) for line in events):
        raise ValueError("additional trial data")
    return "\n".join(
        [
            "RESURGE    /    PAYMENT SELECTOR    /    ISOLATED LAB",
            "Revision " + revision,
            "",
            "01   CLI AND API    |    separate replay fixture",
            "     Create -> queue -> worker -> diagnosed -> evidence and audit",
            f"     CLI {elapsed} ms    100 serial reads    p95 {p95} ms",
            "     Anonymous read 401    Auditor cancellation 403",
            "",
            "02   OBSERVATION    |    gateway -> checkout -> payment",
            "     Each trial    5 healthy requests -> 3 HTTP 503s -> 5 restored",
            "     2 alerts -> 1 incident    BEDI abstained in all four outages.",
            "     Two references showed symptoms. The mechanism remained unknown.",
            "",
            "03   RECOVERY    |    separately authorized selector correction",
            "     Reader denied cross-namespace access and ConfigMap creation.",
            "     Admission rejected a substituted revision on every trial.",
            "",
            " Run     Observe        Total    Verifier            Decision",
            *table,
            "",
            "04   WHY TRIAL 4 STAYED OPEN",
            "     Functional checks passed. The rejection control withheld closure.",
            "     Emergency stop blocked redispatch after role revocation.",
            "",
            "     Timings include probe scheduling. These trials establish no",
            "     independent diagnostic accuracy or production authorization.",
        ]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, help="raw stdout from check-p01.sh --lab")
    parser.add_argument("--revision", help="expected lab Git commit")
    args = parser.parse_args()
    if args.log:
        if not args.revision:
            parser.error("--log requires --revision")
        with args.log.open(encoding="utf8") as stream:
            print(render(stream, args.revision))
    elif args.revision:
        parser.error("--revision requires --log")
    else:
        print("ARCHIVED WALKTHROUGH    /    No live actions\n")
        print(ARCHIVE.read_text(encoding="utf8").rstrip())


if __name__ == "__main__":
    main()
