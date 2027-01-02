"""Collect only disposable kind rollout observations. Never import a policy here."""

import json
import os
import re
import subprocess
import sys
import time
from copy import deepcopy
from pathlib import Path

NS = "resurge-rollouts"


def k(*args, payload=None):
    return subprocess.run(
        [
            "kubectl",
            "--context",
            sys.argv[1],
            "-n",
            NS,
            "--as=system:serviceaccount:" + NS + ":fixture",
            "--request-timeout=15s",
            *args,
        ],
        input=json.dumps(payload) if payload else "",
        text=True,
        stdout=subprocess.PIPE,
        check=True,
        timeout=20,
    ).stdout


def deploy(name, count, fault, paired=False):
    container = {
        "name": "app",
        "image": "resurge-lab:local",
        "imagePullPolicy": "Never",
        "command": [
            "/opt/app/.venv/bin/python",
            "-I",
            "-c",
            "import time; time.sleep(1800)",
        ],
        "resources": {
            "requests": {"cpu": "5m", "memory": "8Mi"},
            "limits": {"cpu": "100m", "memory": "48Mi"},
        },
        "securityContext": {
            "allowPrivilegeEscalation": False,
            "readOnlyRootFilesystem": True,
            "capabilities": {"drop": ["ALL"]},
        },
    }
    pod = {
        "automountServiceAccountToken": False,
        "containers": [container],
        "securityContext": {
            "runAsNonRoot": True,
            "runAsUser": 65532,
            "seccompProfile": {"type": "RuntimeDefault"},
        },
    }
    if paired:
        helper = deepcopy(container)
        helper["name"] = "helper"
        pod["containers"].append(helper)
        container["command"][
            -1
        ] = """from http.server import HTTPServer, BaseHTTPRequestHandler
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(204 if self.path == '/ready' else 404)
        self.end_headers()
HTTPServer(('',9090), Handler).serve_forever()
"""
        container["ports"] = [{"containerPort": 9090}]
        container["startupProbe"] = {
            "tcpSocket": {"port": 9090},
            "failureThreshold": 30,
            "periodSeconds": 1,
        }
        container["readinessProbe"] = {
            "httpGet": {
                "port": 9091 if fault == "port" else 9090,
                "scheme": "HTTPS" if fault == "protocol" else "HTTP",
                "path": "/missing" if fault == "path" else "/ready",
            },
            "periodSeconds": 2,
            "initialDelaySeconds": 2,
        }
    elif fault in ("binding", "config"):
        field = "secretKeyRef" if fault == "binding" else "configMapKeyRef"
        container["env"] = [
            {"name": "SETTING", "valueFrom": {field: {"name": "absent", "key": "item"}}}
        ]
    elif fault == "placement":
        pod["nodeSelector"] = {"example.org/zone": "absent"}
    elif fault == "image":
        container["image"] = "resurge-lab:absent"
    elif fault in ("cpu", "memory"):
        for values in container["resources"].values():
            values[fault] = {"cpu": "512", "memory": "8Ti"}[fault]
    elif fault:
        raise ValueError("fixture")
    labels = {"app": name}
    obj = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": name},
        "spec": {
            "replicas": count,
            "selector": {"matchLabels": labels},
            "strategy": {
                "rollingUpdate": {"maxSurge": 1, "maxUnavailable": 0},
                "type": "RollingUpdate",
            },
            "template": {"metadata": {"labels": labels}, "spec": pod},
        },
    }
    k("apply", "-f", "-", payload=obj)


def snapshot(name, count, blocked):
    deadline = time.monotonic() + 100
    while time.monotonic() < deadline:
        table = k("get", "pods", "-l", "app=" + name)
        pods = [line.split() for line in table.splitlines()[1:]]
        healthy = [r for r in pods if r[1] in ("1/1", "2/2") and r[2] == "Running"]
        if len(pods) == count + int(blocked) and len(healthy) == count:
            abnormal = [p for p in pods if p not in healthy]
            if blocked and abnormal[0][2] == "Running" and abnormal[0][1] != "1/2":
                time.sleep(2)
                continue
            if not blocked or abnormal[0][2] in {
                "Pending",
                "CreateContainerConfigError",
                "ErrImageNeverPull",
                "Running",
            }:
                detail = {}
                for row in abnormal:
                    details = k("describe", "pod", row[0])
                    detail[row[0]] = "\n".join(
                        l.strip()
                        for l in details.splitlines()
                        if l.strip().startswith("Warning")
                    )
                if all(
                    "Readiness probe failed" in warning for warning in detail.values()
                ):
                    return {
                        "pods": table,
                        "detail": detail,
                        "deployments": k("get", "deploy", name),
                        "config": k("get", "deployment", name, "-o", "yaml"),
                    }
        time.sleep(2)
    raise TimeoutError("no stable fixture observations")


def main():
    if os.getenv("GITHUB_ACTIONS") != "true" or not re.fullmatch(
        r"kind-resurge-[a-f0-9]{12}", sys.argv[1]
    ):
        raise RuntimeError("disposable CI lab only")
    if os.getenv("RUN_REP04") != "1":
        raise RuntimeError("explicit fixture selection required")
    plan = json.loads(Path("research/replica-04/plan.json").read_bytes())
    results = {}
    for name, count, fault in plan["validation"]:
        deploy(name, count, None, True)
        steady = snapshot(name, count, False)
        deploy(name, count, fault, True)
        results[name] = [steady, snapshot(name, count, True)]
        time.sleep(8)
        results[name].append(snapshot(name, count, True))
    Path(sys.argv[2]).write_text(json.dumps(results))


if __name__ == "__main__":
    main()
