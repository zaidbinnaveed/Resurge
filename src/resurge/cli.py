"""Local operator client. Credentials come only from the environment."""

import argparse
import os
from uuid import UUID

import httpx2


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create")
    create.add_argument("fingerprint")
    create.add_argument("--severity", type=int, default=1)
    for name in ("run", "show", "audit", "evidence", "cancel"):
        sub.add_parser(name).add_argument("incident", type=UUID)
    for name in ("create", "run", "cancel"):
        sub.choices[name].add_argument("--key", required=True)
    args = parser.parse_args()
    headers = {
        "Authorization": "Bearer " + os.environ["RESURGE_OPERATOR"],
        "X-Scope": os.environ["RESURGE_SCOPE"],
    }
    method = "GET"
    path = "/v1/incidents"
    body = None
    if hasattr(args, "key"):
        headers["Idempotency-Key"] = args.key
        method = "POST"
    if args.command == "create":
        body = {"fingerprint": args.fingerprint, "severity": args.severity}
    else:
        suffix = {"run": "diagnostic-runs", "show": ""}.get(args.command, args.command)
        path += f"/{args.incident}"
        if suffix:
            path += "/" + suffix
    with httpx2.Client(
        base_url="http://127.0.0.1:8000", trust_env=False, timeout=6
    ) as client:
        response = client.request(method, path, headers=headers, json=body)
        if not response.is_success:
            raise SystemExit(f"HTTP {response.status_code}")
        print(response.text)


if __name__ == "__main__":
    main()
