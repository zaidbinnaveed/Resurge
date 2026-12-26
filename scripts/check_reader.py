"""Lab operator's negative probes. Independent of the observation process."""

import json
import os
import ssl
from base64 import b64decode
from http.client import HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit

import yaml


def require_denial(code, body):
    if code != 403:
        raise RuntimeError(f"Expected HTTP 403, received HTTP {code}")
    payload = json.loads(body)
    if (
        payload.get("kind") != "Status"
        or payload.get("reason") != "Forbidden"
        or payload.get("code") != 403
    ):
        raise RuntimeError("missing Kubernetes Forbidden status")


def main():
    config = yaml.safe_load(Path(os.environ["LAB_READER"]).read_bytes())
    cluster = config["clusters"][0]["cluster"]
    endpoint = urlsplit(cluster["server"])
    if (
        endpoint.scheme != "https"
        or endpoint.hostname != "127.0.0.1"
        or not endpoint.port
    ):
        raise ValueError("expected disposable kind loopback endpoint")
    ca = b64decode(cluster["certificate-authority-data"], validate=True).decode("ascii")
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(cadata=ca)
    headers = {
        "Authorization": "Bearer " + config["users"][0]["user"]["token"],
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    for method, path, body in [
        ("GET", "/api/v1/namespaces/resurge-monitor/pods?limit=1", None),
        (
            "POST",
            "/api/v1/namespaces/resurge-lab/configmaps",
            json.dumps(
                {
                    "apiVersion": "v1",
                    "kind": "ConfigMap",
                    "metadata": {"name": "forbidden"},
                    "data": {"probe": "denied"},
                }
            ),
        ),
    ]:
        conn = HTTPSConnection(
            endpoint.hostname, endpoint.port, context=context, timeout=5
        )
        try:
            conn.request(method, path, body, headers)
            response = conn.getresponse()
            require_denial(response.status, response.read(8192))
            print(f"Forbidden as expected: {method} {path} HTTP 403")
        finally:
            conn.close()


if __name__ == "__main__":
    main()
