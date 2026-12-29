#!/usr/bin/env bash
# Parent check-p01.sh owns the disposable Compose DB.
set -euo pipefail
umask 077
[[ $RESURGE_SCOPE == resurge-lab ]]
revision=${LAB_REVISION:-$(git rev-parse HEAD)}
[[ $revision =~ ^[a-f0-9]{40}$ ]]
work=$(mktemp -d)
name="resurge-$(openssl rand -hex 6)"
export KUBECONFIG="$work/config"
export LAB_READER="$work/reader"
export PATH="$work:$PATH"
forward=""
created=no

fetch() {
  curl -q --proto '=https' --proto-redir '=https' -fsSL --retry 2 --max-time 150 "$1" -o "$work/$2"
  printf '%s  %s\n' "$3" "$work/$2" | sha256sum -c -
}

k() {
  kubectl --kubeconfig "$work/config" --context "kind-$name" --request-timeout=120s "$@"
}

cleanup() {
  result=$?
  set +e
  if [[ -n $forward ]]; then kill "$forward"; wait "$forward"; fi
  if [[ $created == yes && $name =~ ^resurge-[a-f0-9]{12}$ ]]; then
    if [[ -f $work/ledger.db ]]; then
      broker stop || result=1
      revoke_sync || result=1
    fi
    if ((result!=0)); then
      k get pods -A
      k -n argocd get events --sort-by=.metadata.creationTimestamp | tail -20
      k -n resurge-monitor get events --sort-by=.metadata.creationTimestamp | tail -12
      k -n argocd get application lab -o jsonpath='{.status.conditions}'
      k -n resurge-lab get events --sort-by=.metadata.creationTimestamp | tail -25
      for mode in healthy-${trial:-1} unavailable-${trial:-1} restored-${trial:-1}; do
        if k -n resurge-lab get "job/$mode" >/dev/null 2>&1; then
          k -n resurge-lab logs "job/$mode" --tail=10
        fi
      done
    fi
    kind delete cluster --name "$name" || result=1
    remaining=$(kind get clusters) || result=1
    if grep -Fxq "$name" <<< "$remaining"; then result=1; fi
    docker ps -a --filter "label=io.x-k8s.kind.cluster=$name" --format '{{.Names}}' > "$work/remaining" || result=1
    [[ ! -s $work/remaining ]] || result=1
  fi
  # Only secret files created under this run's private directory.
  for file in config reader sync stage issuer grant; do
    if [[ -f $work/$file ]]; then : > "$work/$file" || result=1; fi
  done
  exit "$result"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
fetch https://github.com/kubernetes-sigs/kind/releases/download/v0.33.0/kind-linux-amd64 kind aee6151561422756b764a4ae28e7f44cda5af5a9eead3cc9985112b1de8d8e0d
chmod 700 "$work/kind"
fetch https://raw.githubusercontent.com/projectcalico/calico/v3.33.1/manifests/calico.yaml calico.yaml 3368e62807b949438842e31f46c9b6df741731b4c755d0a622dd062b2cb20495
fetch https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.7/manifests/core-install.yaml argo.yaml 4ef58c3726ada9932de025ac6891cf473e2aefacfbf4d70b63a44f287947094f

kind version
kubectl version --client
free -m
df -h .
docker build --file lab/Dockerfile --tag resurge-lab:local .
docker image inspect --format '{{.Id}}' resurge-lab:local
created=yes
kind create cluster --name "$name" --config infra/kind.yaml --kubeconfig "$KUBECONFIG" \
  --image kindest/node:v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed
[[ $(kubectl config current-context) == "kind-$name" ]]
k apply --server-side -f "$work/calico.yaml"
k wait --for=condition=Ready node --all --timeout=240s --request-timeout=260s
k -n kube-system rollout status daemonset/calico-node --timeout=180s --request-timeout=200s
k -n kube-system rollout status deploy/coredns --timeout=120s --request-timeout=150s
kind load docker-image resurge-lab:local --name "$name"
if [[ ${RUN_LEARN05:-0} == 1 && ${GITHUB_ACTIONS:-} == true ]]; then
  k create namespace resurge-rollouts
  k label namespace resurge-rollouts pod-security.kubernetes.io/enforce=restricted
  k -n resurge-rollouts apply -f research/replica-01/fixture.yaml
  .venv/bin/python scripts/learn05_lab.py "kind-$name"
  k delete namespace resurge-rollouts --wait --timeout=100s
fi
if [[ ${RUN_LEARN04:-0} == 1 && ${GITHUB_ACTIONS:-} == true ]]; then
  k create namespace resurge-rollouts
  k label namespace resurge-rollouts pod-security.kubernetes.io/enforce=restricted
  k -n resurge-rollouts apply -f research/replica-01/fixture.yaml
  .venv/bin/python scripts/learn04_lab.py "kind-$name"
  k delete namespace resurge-rollouts --wait --timeout=100s
fi
if [[ ${RUN_LEARN03:-0} == 1 && ${GITHUB_ACTIONS:-} == true ]]; then
  k create namespace resurge-rollouts
  k label namespace resurge-rollouts pod-security.kubernetes.io/enforce=restricted
  k -n resurge-rollouts apply -f research/replica-01/fixture.yaml
  .venv/bin/python scripts/learn03_lab.py "kind-$name"
  k delete namespace resurge-rollouts --wait --timeout=100s
fi
if [[ ${RUN_LEARN02:-0} == 1 && ${GITHUB_ACTIONS:-} == true ]]; then
  k create namespace resurge-rollouts
  k label namespace resurge-rollouts pod-security.kubernetes.io/enforce=restricted
  k -n resurge-rollouts apply -f research/replica-01/fixture.yaml
  .venv/bin/python scripts/learn02_lab.py "kind-$name"
  k delete namespace resurge-rollouts --wait --timeout=100s
fi
if [[ ${RUN_REP04:-0} == 1 && ${GITHUB_ACTIONS:-} == true ]]; then
  k create namespace resurge-rollouts
  k label namespace resurge-rollouts pod-security.kubernetes.io/enforce=restricted
  k -n resurge-rollouts apply -f research/replica-01/fixture.yaml
  .venv/bin/python scripts/p07a_capture.py "kind-$name" "$work/rollouts.json"
  k delete namespace resurge-rollouts --wait --timeout=100s
  env -i PATH=/usr/bin:/bin .venv/bin/python scripts/p07a_sidecar.py < "$work/rollouts.json"
fi
k apply -f infra/bootstrap.yaml
k apply -f infra/monitor.yaml
k create namespace argocd
# Pin the official Redis 8.10.1-alpine index directly, avoiding the ECR mirror.
redis=public.ecr.aws/docker/library/redis:8.10.1-alpine
[[ $(grep -Fc "image: $redis" "$work/argo.yaml") == 1 ]]
sed 's|image: public\.ecr\.aws/docker/library/redis:8\.10\.1-alpine$|image: docker.io/library/redis@sha256:ef216d85ec44f4fdf7c0e6df2d1757a4734ed32fbb278cabd3181b5a27353b79|' "$work/argo.yaml" > "$work/core.yaml"
grep -q 'image: docker.io/library/redis@sha256:' "$work/core.yaml"
k -n argocd apply --server-side -f "$work/core.yaml"
for resource in deployment/argocd-redis deployment/argocd-repo-server statefulset/argocd-application-controller; do
  k -n argocd rollout status "$resource" --timeout=240s --request-timeout=260s
done
k apply -k infra/apps --dry-run=server >/dev/null
sed "s/REVISION/$revision/" infra/gitops.yaml | k apply -f -
wait_app() {
  for i in {1..90}; do
    status=$(k -n argocd get application lab -o jsonpath='{.status.sync.revision} {.status.sync.status} {.status.health.status}')
    if [[ $status == "$revision Synced Healthy" ]]; then
      echo "$status"
      return 0
    fi
    sleep 3
  done
  echo "Argo CD did not converge: $status" >&2
  return 1
}
wait_app
k -n resurge-monitor rollout status deployment/prometheus --timeout=120s --request-timeout=150s
k -n resurge-lab get pods -o custom-columns='POD:.metadata.name,IMAGE:.status.containerStatuses[0].imageID,CPU:.spec.containers[0].resources.limits.cpu,RAM:.spec.containers[0].resources.limits.memory'

# Materialize only a short-lived observer identity. No admin key leaves the kubeconfig.
server=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
ca=$(kubectl config view --minify --raw -o jsonpath='{.clusters[0].cluster.certificate-authority-data}')
[[ $server == https://127.0.0.1:* && -n $ca ]]
credential=$(k -n resurge-monitor create token observer --duration=10m)
cat > "$LAB_READER" <<EOF
apiVersion: v1
kind: Config
clusters:
- name: lab
  cluster: {server: "$server", certificate-authority-data: "$ca"}
contexts:
- name: reader
  context: {cluster: lab, user: observer, namespace: resurge-lab}
current-context: reader
users:
- name: observer
  user: {token: "$credential"}
EOF
unset credential
read_as_observer() {
  kubectl --kubeconfig "$LAB_READER" --context reader --request-timeout=10s "$@"
}
read_as_observer auth can-i get pods --subresource=log -n resurge-lab
read_as_observer -n resurge-lab get pods -o name
.venv/bin/python scripts/check_reader.py
[[ $(k -n resurge-lab get configmap forbidden --ignore-not-found -o name) == "" ]]

k -n resurge-monitor port-forward --address=127.0.0.1 deployment/prometheus 19090:9090 > "$work/port" 2>&1 &
forward=$!
for i in {1..30}; do
  kill -0 "$forward"
  if curl -q -fs http://127.0.0.1:19090/-/ready >/dev/null; then break; fi
  sleep 1
done
kill -0 "$forward"
probe() {
  local job="$1-$trial"
  sed -e "s/name: MODE/name: $job/" -e "s/MODE/$1/g" infra/probe.yaml | k create -f -
  k -n resurge-lab wait --for=condition=complete "job/$job" --timeout=60s
  k -n resurge-lab logs "job/$job" > "$work/output"
  if [[ $1 != unavailable ]]; then grep -q '^direct payment blocked$' "$work/output"; fi
  grep '^{' "$work/output" > "$work/$1"
  KUBECONFIG="$LAB_READER" .venv/bin/python scripts/observe_lab.py "$1" < "$work/$1"
}
source scripts/broker_lab.sh
prepare_broker
for trial in 1 2 3 4; do
policy=receipt-v1
if [[ $trial == 4 ]]; then policy=reject-control-v1; fi
echo "P06 trial $trial $policy"
probe healthy
k -n resurge-lab get service payment -o json > "$work/before"
k -n argocd get application lab -o json > "$work/initial"
# Controlled isolation by the lab operator only. Argo restores the tracked selector.
started=$(date +%s%3N)
k -n resurge-lab patch service payment --type=merge -p '{"spec":{"selector":{"app":"absent"}}}'
k -n resurge-lab wait --for=jsonpath='{.spec.selector.app}'=absent service/payment --timeout=15s
for i in {1..20}; do
  if [[ -z $(k -n resurge-lab get endpointslices -l kubernetes.io/service-name=payment -o jsonpath='{.items[*].endpoints[*].addresses}') ]]; then break; fi
  sleep 1
done
[[ -z $(k -n resurge-lab get endpointslices -l kubernetes.io/service-name=payment -o jsonpath='{.items[*].endpoints[*].addresses}') ]]
probe unavailable
detected=$(date +%s%3N)
k -n resurge-lab get service payment -o json > "$work/drift"
k -n argocd get application lab -o json > "$work/current"
dispatch_sync "$policy"
k -n resurge-lab wait --for=jsonpath='{.spec.selector.app}'=payment service/payment --timeout=120s --request-timeout=150s
wait_app
k -n resurge-lab wait --for=jsonpath='{.endpoints[0].conditions.ready}'=true endpointslices -l kubernetes.io/service-name=payment --timeout=30s
probe restored
k -n resurge-lab get service payment -o json > "$work/after"
k -n argocd get application lab -o json > "$work/final"
broker verify
echo "P06 trial=$trial detection_pipeline_ms=$((detected-started)) end_to_end_ms=$(($(date +%s%3N)-started))"
done
broker stop
if broker execute > "$work/stopped-check" 2>&1; then
  echo "unexpected dispatch after stop" >&2
  exit 1
fi
grep -q 'Denied: stopped' "$work/stopped-check"
echo "P06 stop blocked redispatch after role revocation"
k -n resurge-lab get jobs
docker stats --no-stream "$name-control-plane"
free -m
df -h .
