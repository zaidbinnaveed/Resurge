"""Read-only development policy. No case identifiers, evaluator or cache access."""

import ast
import re
from functools import cache


def rows(table):
    return [r.split() for r in table.splitlines()[1:] if len(r.split()) >= 2]


def app(pod):
    return re.sub(r"-[a-z0-9]{8,10}-[a-z0-9]{5}$", "", pod)


def prediction(target, cause):
    return {"fault_object": target, "root_cause": cause}


def discover(read, ns, allowed, mode):
    def listing(kind):
        return read("GetResources", resource_type=kind, namespace=ns)

    pods = rows(listing("pods"))
    if mode in ("legacy", "format"):
        return [
            prediction(("app/" if mode == "format" else "") + app(p[0]), p[2])
            for p in pods
            if len(p) > 2 and p[2] != "Running"
        ]
    scores = {}

    def add(target, cause, value):
        if target.startswith("app/") and target[4:] not in allowed:
            return
        key = target, cause
        scores[key] = max(value, scores.get(key, 0))

    for p in pods:
        if len(p) < 3:
            continue
        if p[2] != "Running" or len(set(p[1].split("/"))) > 1:
            cause = {
                "CreateContainerConfigError": "missing_secret_binding",
                "Pending": "node_selector_mismatch",
                "ImagePullBackOff": "incorrect_image_reference",
                "CrashLoopBackOff": "container_memory_limit_too_low",
            }.get(p[2], "readiness_probe_incorrect_port")
            add("app/" + app(p[0]), cause, 65)
    deploy = rows(listing("deployments"))
    for name, ready, *rest in deploy:
        if ready == "0/0":
            add("app/" + name, "deployment_zero_replicas", 86)
        elif ready.startswith("0/"):
            add("app/" + name, "missing_service_account", 40)
    for name, status, *_ in rows(listing("nodes")):
        if status.startswith("NotReady"):
            add("node/" + name, "kubelet_unavailable", 90)
    for name, endpoint, *_ in rows(listing("endpoints")):
        if endpoint == "<none>":
            add("app/" + name, "service_selector_mismatch", 55)
    quota = listing("resourcequota")
    for resource in re.findall(r"\b(cpu|memory|pods|services|storage):", quota):
        if any(r[1].startswith("0/") for r in deploy):
            add(
                "namespace/" + ns,
                "namespace_" + resource.rstrip("s") + "_quota_exceeded",
                80,
            )
    raw = read("GetAlerts")
    alerts = ast.literal_eval(raw).get("alerts", []) if raw.startswith("{") else []
    for a in alerts:
        name = a.get("name") or a.get("entry_service")
        if not name:
            continue
        evidence = str(a.get("evidence", ""))
        if a.get("type") == "Node" or "NETWORK_QUALITY_DEGRADED" in evidence:
            add(
                "node/" + name,
                "node_network_packet_loss"
                if "loss" in evidence.lower()
                else "node_network_delay",
                85,
            )
        elif "FILESYSTEM_WRITE_SURGE" in evidence:
            add("app/" + name, "code_excessive_file_writes", 85)
        elif "RESOURCE_SATURATION" in evidence:
            add("app/" + name, "pod_cpu_overload", 70)
        elif "LATENCY_DEGRADATION" in evidence:
            add("app/" + name, "pod_network_delay", 35)
        else:
            add("app/" + name, "gateway_misrouted", 20)
    ranked = sorted(scores, key=lambda k: -scores[k])
    return [prediction(*k) for k in ranked]


def mechanisms(detail, logs, config):
    """A status alone cannot establish any of these mechanisms."""
    hits = []
    for pattern, cause in [
        ("Insufficient cpu", "cpu_capacity_mismatch"),
        ("Insufficient memory", "memory_capacity_mismatch"),
        ("didn't match Pod's node affinity", "node_affinity_mismatch"),
        ("untolerated taint", "taint_toleration_mismatch"),
        (
            "FailedToRetrieveImagePullSecret|failed to authorize.*403",
            "missing_image_pull_secret",
        ),
        (
            "manifest unknown|InvalidImageName|not found.*manifest",
            "incorrect_image_reference",
        ),
        ("failed to resolve.*no such host", "image_registry_dns_failure"),
        ("OOMKilled", "container_memory_limit_too_low"),
        ("serviceaccount .*not found", "missing_service_account"),
    ]:
        if re.search(pattern, detail, re.IGNORECASE):
            hits.append((cause, "event"))
    for pattern, cause in [
        ("permission denied", "volume_mount_permission_denied"),
        ("access denied for user", "mysql_invalid_credentials"),
        ("communications link failure.*connection refused", "mysql_invalid_port"),
        ("too many connections", "db_connection_exhaustion"),
        ("read.only mode", "db_readonly_mode"),
        (
            "unknownhostexception|name or service not known",
            "service_dns_resolution_failure",
        ),
    ]:
        if re.search(pattern, logs, re.IGNORECASE | re.DOTALL):
            hits.append((cause, "log"))
    ports = set(re.findall(r"containerPort:\s*(\d+)", config))
    for kind in ("readiness", "liveness"):
        for warning in detail.splitlines():
            if kind + " probe failed" not in warning.lower():
                continue
            port = re.search(r":(\d+)(?:/|:)", warning)
            if port and ports and port[1] not in ports:
                hits.append((kind + "_probe_incorrect_port", "event"))
            elif re.search(
                "HTTP/1.x transport|malformed HTTP|server gave HTTP",
                warning,
                re.IGNORECASE,
            ):
                hits.append((kind + "_probe_incorrect_protocol", "event"))
    return list(dict.fromkeys(hits))


def dependencies(name, response, names):
    """Parse direct callers and first-level children, excluding nested descendants."""
    edges = set()
    if not response.startswith("[Service]: " + name + "\n") and not response.startswith(
        "[Service]: " + name + " "
    ):
        return edges
    for line in response.splitlines():
        if line.startswith("[Upstream (Called By)]:"):
            for caller in line.partition(":")[2].strip().split(", "):
                if caller != name and caller in names:
                    edges.add((caller, name))
        child = re.match(r"^[\u251c\u2514]\u2500\u2500\s+([a-z0-9-]+)\b", line)
        if child and child[1] in names and child[1] != name:
            edges.add((name, child[1]))
    return edges


def graph_rank(names, edges, direction):
    edges = set(edges)
    if direction == "reverse":
        edges = {(b, a) for a, b in edges}

    def weight(name):
        incoming = sum(b == name for a, b in edges)
        outgoing = sum(a == name for a, b in edges)
        if direction == "fixed":
            return 0
        if direction == "both":
            return incoming + outgoing
        if direction == "weighted":
            # Reciprocal edges carry no direction information.
            certain = sum(b == name and (b, a) not in edges for a, b in edges)
            return (incoming + outgoing + 2 * certain) if certain else 0
        return incoming

    return sorted(names, key=weight, reverse=True)


def route_mismatch(config, path, entry):
    """Resolve the most specific gateway route against the expected entry service."""
    matches = []
    for block in re.split(r"(?m)^\s*-\s+id:\s*", config)[1:]:
        uri = re.search(r"uri:\s*\S+?\$\{[\w_]+:([\w.-]+)\}", block)
        prefix = re.search(r"Path=(/[\w/-]+)\*\*", block)
        if prefix and uri and path.startswith(prefix[1]):
            matches.append((len(prefix[1]), uri[1]))
    return bool(matches) and max(matches)[1] != entry


def latency_ratios(alerts):
    result = {}
    for alert in alerts:
        for value in alert.get("evidence", []):
            if value.startswith("LATENCY_DEGRADATION"):
                for normal, current in re.findall(
                    r"Normal=([\d.]+)ms -> Current=([\d.]+)ms", value
                ):
                    name = alert.get("name")
                    result[name] = max(
                        result.get(name, 0), float(current) / max(1, float(normal))
                    )
    return result


def investigate(read, ns, allowed, mode):
    @cache
    def workload(name):
        return read("GetAppYAML", app_name=name)

    initial = discover(read, ns, allowed, "typed")
    tables = {
        s["action_input"].get("resource_type"): s["observation"] for s in read.steps
    }
    pods = {app(r[0]): r for r in rows(tables["pods"]) if len(r) > 2}
    proof = {}
    findings = []

    def report(name, cause, *facets):
        item = prediction(name, cause)
        if item not in findings:
            findings.append(item)
        proof.setdefault((name, cause), set()).update(facets)

    def listing(resource):
        return read("GetResources", resource_type=resource, namespace=ns)

    def describe(resource, name):
        return read("DescribeResource", resource_type=resource, name=name, namespace=ns)

    def logs(name):
        return read("GetErrorLogs", namespace=ns, service_name=name)

    targets = list(dict.fromkeys(c["fault_object"] for c in initial))
    enhanced = mode in (
        "hybrid",
        "containers",
        "relative",
        "routing",
        "no-alerts",
        "no-logs",
        "no-detail",
        "no-config",
    )
    alerts = (
        ast.literal_eval(tables[None]).get("alerts", [])
        if tables[None].startswith("{")
        else []
    )
    if enhanced and mode != "relative":
        gateways = [name for name in allowed if "gateway" in name and name in pods]
        requests = [
            a
            for a in alerts
            if a.get("entry_service") in allowed and "404" in str(a.get("raw_error"))
        ]
        if requests and len(gateways) == 1:
            gateway = gateways[0]
            config = workload(gateway)
            if any(
                route_mismatch(config, a.get("url", ""), a["entry_service"])
                for a in requests
            ):
                report("app/" + gateway, "gateway_misrouted", "request", "route")
    for target in targets[:1]:
        kind, name = target.split("/", 1)
        if kind == "namespace":
            for rs in rows(listing("replicasets")):
                if len(rs) > 3 and rs[1] != rs[2]:
                    event = describe("replicasets", rs[0])
                    if "exceeded quota" in event:
                        for c in initial:
                            if (
                                c["fault_object"] == target
                                and c["root_cause"].split("_")[1] in event
                            ):
                                report(target, c["root_cause"], "quota", "controller")
                        break
                if len(read.steps) >= 15:
                    break
        if kind == "node":
            for unit in ("kubelet", "containerd", "kube-proxy"):
                state = read(
                    "CheckNodeServiceStatus", node_name=name, service_name=unit
                )
                if re.search(r"Active:\s+(inactive|failed)", state):
                    report(
                        target, unit.replace("-", "_") + "_unavailable", "unit", "node"
                    )
            if "TCP Retransmission" in tables[None]:
                report(target, "node_network_packet_loss", "metric")
        if kind == "app" and name in pods:
            pod = pods[name]
            if (
                pod[2] != "Running"
                or pod[1].startswith("0/")
                or (mode == "containers" and len(set(pod[1].split("/"))) > 1)
            ):
                detail = describe("pods", pod[0])
                config = workload(name)
                errors = logs(name)
                for ref, resource in (
                    ("secret", "secrets"),
                    ("configmap", "configmaps"),
                ):
                    match = re.search(
                        r"\b" + ref + r' "([\w.-]+)" not found', detail, re.IGNORECASE
                    )
                    if match:
                        inventory = listing(resource)
                        if resource == "secrets":
                            facets = ["event"]
                            if inventory.startswith("NAME"):
                                if match[1] in {r[0] for r in rows(inventory)}:
                                    return [], False
                                facets.append("inventory")
                            if match[1] in config:
                                facets.append("reference")
                            report(target, "missing_secret_binding", *facets)
                        else:
                            # No ConfigMap-specific class in the pinned taxonomy.
                            return [], False
                for cause, source in mechanisms(detail, errors, config):
                    facets = [source]
                    if source == "log" and pod[2] == "CrashLoopBackOff":
                        facets.append("lifecycle")
                    if "probe" in cause and "Probe:" in config:
                        facets.append("probe_config")
                    if "capacity" in cause and "requests:" in config:
                        facets.append("request")
                    if "image" in cause and "imagePullSecrets:" in config:
                        facets.append("pull_config")
                    if (
                        enhanced
                        and cause == "missing_image_pull_secret"
                        and "403 Forbidden" in detail
                        and "image:" in config
                        and "imagePullSecrets:" not in config
                    ):
                        account = re.search(r"(?m)^Service Account:\s+(\S+)", detail)
                        if account:
                            account_detail = describe("serviceaccounts", account[1])
                            if re.search(
                                r"Image pull secrets:\s+<none>",
                                account_detail,
                                re.IGNORECASE,
                            ):
                                facets.append("unbound_account")
                    report(target, cause, *facets)
    if not findings and len(read.steps) < 15:
        services = rows(listing("services"))
        ports = {
            s[0]: s[4].split("/")[0] for s in services if len(s) > 4 and s[0] in allowed
        }
        endpoints = {r[0]: r[1] for r in rows(tables["endpoints"])}
        for name, port in ports.items():
            if not port.isdigit() or name not in pods or len(read.steps) > 16:
                continue
            ep = endpoints.get(name, "")
            if ep == "<none>" or (":" in ep and ep.split(":")[-1] != port):
                check = read(
                    "CheckServiceConnectivity",
                    namespace=ns,
                    service_name=name,
                    port=int(port),
                )
                if "Connection Failed" in check:
                    config = workload(name)
                    describe("services", name)
                    if ep == "<none>" and pods[name][1] == "1/1":
                        report(
                            "app/" + name,
                            "service_selector_mismatch",
                            "endpoints",
                            "connectivity",
                        )
                    elif re.search(r"targetPort:\s*\d+", config) and ep.split(":")[
                        -1
                    ] not in re.findall(r"containerPort:\s*(\d+)", config):
                        report(
                            "app/" + name,
                            "service_port_mapping_mismatch",
                            "config",
                            "connectivity",
                        )
                    break
    if not findings:
        names = [t[4:] for t in targets if t.startswith("app/")]
        edges = set()
        if mode != "fixed" and not enhanced:
            for name in names[:6]:
                if len(read.steps) >= 16:
                    break
                deps = read("GetServiceDependencies", service_name=name)
                edges.update(dependencies(name, deps, names))
        ranked = graph_rank(names, edges, mode)
        if enhanced and mode != "routing":
            ratios = latency_ratios(alerts)
            ranked.sort(key=lambda n: ratios.get(n, 0), reverse=True)
        for name in ranked:
            if len(read.steps) >= 19:
                break
            if name in pods and not any(
                s["action_name"] == "GetErrorLogs"
                and s["action_input"]["service_name"] == name
                for s in read.steps
            ):
                for cause, source in mechanisms("", logs(name), ""):
                    report("app/" + name, cause, source)
        if not findings and ranked:
            initial.sort(key=lambda c: c["fault_object"] != "app/" + ranked[0])
    candidates = findings + [c for c in initial if c not in findings]
    supported = False
    if findings:
        best = findings[0]
        supported = (
            len(proof[best["fault_object"], best["root_cause"]]) >= 2
            and len(findings) == 1
        )
    return candidates, supported
