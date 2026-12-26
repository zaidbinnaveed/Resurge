"""Offline manifest invariants. Live API and packet checks run in kind."""

from pathlib import Path

import yaml

from resurge.telemetry import SERVICES

ROOT = Path(__file__).resolve().parents[1] / "infra"


def resources(path):
    return list(yaml.safe_load_all((ROOT / path).read_bytes()))


def test_workload_privilege_and_resources():
    deployments = [d for d in resources("apps/apps.yaml") if d["kind"] == "Deployment"]
    assert {d["metadata"]["name"] for d in deployments} == set(SERVICES)
    for resource in deployments + resources("probe.yaml"):
        pod = resource["spec"]["template"]["spec"]
        assert (
            pod["serviceAccountName"]
            == resource["spec"]["template"]["metadata"]["labels"]["app"]
        )
        assert pod["automountServiceAccountToken"] is False
        assert pod["securityContext"]["runAsNonRoot"]
        assert pod["securityContext"]["seccompProfile"]["type"] == "RuntimeDefault"
        assert not any(
            pod.get(k) for k in ("hostPID", "hostIPC", "hostNetwork", "volumes")
        )
        for container in pod["containers"]:
            assert container["imagePullPolicy"] == "Never"
            assert container["securityContext"] == {
                "allowPrivilegeEscalation": False,
                "readOnlyRootFilesystem": True,
                "capabilities": {"drop": ["ALL"]},
            }
            for group in ("requests", "limits"):
                assert {"cpu", "memory"} <= container["resources"][group].keys()


def test_reader_privileges_and_default_denial():
    (role,) = [r for r in resources("bootstrap.yaml") if r["kind"] == "Role"]
    for rule in role["rules"]:
        assert set(rule["verbs"]) <= {"get", "list"}
        assert set(rule["resources"]) <= {"pods", "pods/log", "deployments"}
        if "deployments" in rule["resources"]:
            assert set(rule["resourceNames"]) == set(SERVICES)
    policies = {
        p["metadata"]["name"]: p["spec"] for p in resources("apps/policies.yaml")
    }
    assert policies["deny"] == {"podSelector": {}, "policyTypes": ["Ingress", "Egress"]}
    edges = [("probe", "gateway"), ("gateway", "checkout"), ("checkout", "payment")]
    assert set(policies) == {
        "deny",
        "dns",
        "scrape",
        *(a + "-egress" for a, _ in edges),
        *(b + "-ingress" for _, b in edges),
    }
    for a, b in edges:
        assert policies[a + "-egress"]["egress"][0]["to"] == [
            {"podSelector": {"matchLabels": {"app": b}}}
        ]
        assert policies[b + "-ingress"]["ingress"][0]["from"] == [
            {"podSelector": {"matchLabels": {"app": a}}}
        ]


def test_kind_and_gitops_scope():
    (cluster,) = resources("kind.yaml")
    assert cluster["networking"]["disableDefaultCNI"]
    assert cluster["networking"]["apiServerAddress"] == "127.0.0.1"
    project, app = resources("gitops.yaml")
    assert project["spec"]["destinations"] == [app["spec"]["destination"]]
    assert app["spec"]["destination"]["namespace"] == "resurge-lab"
    assert app["spec"]["source"]["path"] == "infra/apps"
    assert app["spec"]["source"]["targetRevision"] == "REVISION"
    assert not project["spec"].get("clusterResourceWhitelist")
    config = resources("monitor.yaml")[0]["data"]["prometheus.yml"]
    targets = yaml.safe_load(config)["scrape_configs"][0]["static_configs"][0][
        "targets"
    ]
    assert targets == [s + ".resurge-lab.svc:8080" for s in SERVICES]
