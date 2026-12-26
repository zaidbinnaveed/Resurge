"""Disposable kind fixture only. Run as separate operator, broker and verifier processes."""

import hashlib
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

from resurge.broker import Denied, Journal, Proposal, sign


def require(condition):
    if not condition:
        raise Denied("fixture invariant")


def read(name):
    return json.loads(Path(name).read_bytes())


def inspect(service, app, revision, selector):
    require(
        service["metadata"]["namespace"] == "resurge-lab"
        and service["metadata"]["name"] == "payment"
    )
    require(service["spec"]["selector"] == {"app": selector})
    require(
        app["metadata"]["name"] == "lab" and app["metadata"]["namespace"] == "argocd"
    )
    spec = app["spec"]
    require(
        spec["source"]
        == {
            "repoURL": "https://github.com/zaidbinnaveed/Resurge.git",
            "path": "infra/apps",
            "targetRevision": revision,
        }
    )
    require(
        spec["project"] == "lab"
        and spec["destination"]
        == {"namespace": "resurge-lab", "server": "https://kubernetes.default.svc"}
    )
    require(not app.get("operation") and app["status"]["sync"]["revision"] == revision)
    if selector == "payment":
        require(
            app["status"]["sync"]["status"] == "Synced"
            and app["status"]["health"]["status"] == "Healthy"
        )
    return service["metadata"]["uid"], app["metadata"]["uid"]


def window(name, mode):
    report = read(name)
    require(report["mode"] == mode)
    expected = 503 if mode == "unavailable" else 200
    samples = report["samples"]
    require(len(samples) == (3 if expected == 503 else 5))
    require(
        all(
            code == expected and 0 <= ms < (500 if expected == 200 else 5000)
            for code, ms in samples
        )
    )
    return report["trace"]


def propose(cluster, revision, verifier):
    require(window("healthy", "healthy") != window("unavailable", "unavailable"))
    baseline = read("before")
    drift = read("drift")
    ids = inspect(baseline, read("initial"), revision, "payment")
    require(ids == inspect(drift, read("current"), revision, "absent"))
    require(drift["spec"] == {**baseline["spec"], "selector": {"app": "absent"}})
    require(read("staged")["spec"]["selector"] == {"app": "payment"})
    proof = hashlib.sha256()
    for name in (
        "healthy",
        "unavailable",
        "before",
        "drift",
        "initial",
        "current",
        "staged",
    ):
        proof.update(hashlib.sha256(Path(name).read_bytes()).digest())
    now = int(time.time())
    return Proposal(
        scenario="payment-selector-drift-v1",
        cluster=cluster,
        scope="resurge-lab",
        target="Service/payment",
        action="sync-pinned-payment",
        actor="lab-operator",
        executor="lab-sync",
        verifier=verifier,
        revision=revision,
        uid=ids[0],
        app_uid=ids[1],
        version=drift["metadata"]["resourceVersion"],
        evidence=proof.hexdigest(),
        issued=now,
        expires=now + 120,
    )


def kubectl(namespace, *args):
    result = subprocess.run(
        ["kubectl", "--request-timeout=10s", "-n", namespace, *args, "-o", "json"],
        check=False,
        capture_output=True,
        timeout=15,
    )
    if result.returncode:
        print("P06 scoped API rejection", result.stderr.decode(errors="replace")[:400])
        raise Denied("scoped request failed")
    return json.loads(result.stdout)


def execute(journal, p):
    app_version = []

    def check():
        require(read("proposal") == p.model_dump())
        require(propose(p.cluster, p.revision, p.verifier).evidence == p.evidence)
        app = kubectl("argocd", "get", "application", "lab")
        svc = kubectl(p.scope, "get", "service", "payment")
        require(inspect(svc, app, p.revision, "absent") == (p.uid, p.app_uid))
        require(
            svc["metadata"]["resourceVersion"] == p.version
            and svc["spec"] == read("drift")["spec"]
        )
        app_version.append(app["metadata"]["resourceVersion"])
        return p

    def sync():
        operation = {
            "sync": {
                "revision": p.revision,
                "resources": [
                    {
                        "group": "",
                        "kind": "Service",
                        "name": "payment",
                        "namespace": p.scope,
                    }
                ],
            }
        }
        patch = [
            {
                "op": "test",
                "path": "/metadata/resourceVersion",
                "value": app_version[0],
            },
            {"op": "test", "path": "/metadata/uid", "value": p.app_uid},
            {"op": "add", "path": "/operation", "value": operation},
        ]
        result = kubectl(
            "argocd",
            "patch",
            "application",
            "lab",
            "--type=json",
            "-p",
            json.dumps(patch),
        )
        require(result["operation"] == operation)

    fence = journal.dispatch(p, read("grant"), Path("issuer").read_bytes(), check, sync)
    Path("fence").write_text(str(fence))
    print("P06 verifying", fence, p.digest)


def verify(journal, p):
    ready = False
    try:
        svc = read("after")
        app = read("final")
        require(inspect(svc, app, p.revision, "payment") == (p.uid, p.app_uid))
        require(svc["spec"] == read("before")["spec"])
        require(svc["metadata"]["resourceVersion"] != p.version)
        require(
            window("restored", "restored")
            not in (window("healthy", "healthy"), window("unavailable", "unavailable"))
        )
        require(app["status"]["operationState"]["phase"] == "Succeeded")
        require(app["status"]["operationState"]["syncResult"]["revision"] == p.revision)
        require(propose(p.cluster, p.revision, p.verifier).evidence == p.evidence)
        ready = True
    finally:
        result = journal.finish(p, read("fence"), ready)
        print(
            "P06 verifier", p.digest, result, "functional", ready, "policy", p.verifier
        )
    require(result == ("recovered" if p.verifier == "receipt-v1" else "escalated"))


def main():
    mode, folder, *args = sys.argv[1:]
    os.chdir(folder)
    journal = Journal(Path("ledger.db"))
    if mode == "stop":
        print("P06 stopped, last state", journal.stop())
        return
    if mode == "authorize":
        p = propose(*args)
        key = secrets.token_bytes(32)
        Path("issuer").write_bytes(key)
        Path("grant").write_text(json.dumps(sign(p, key)))
        Path("proposal").write_text(p.model_dump_json())
        print("P06 preauthorized", p.digest, p.model_dump_json())
        return
    p = Proposal.model_validate_json(Path("proposal").read_bytes())
    if mode == "execute":
        execute(journal, p)
    elif mode == "verify":
        verify(journal, p)
    else:
        raise Denied("mode")


if __name__ == "__main__":
    main()
