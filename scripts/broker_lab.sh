# Sourced only by lab.sh inside its disposable kind project.
broker() {
  local config=/dev/null
  if [[ $1 == execute ]]; then config="$work/sync"; fi
  env -i PATH="$PATH" HOME="$work" PYTHONPATH="$PWD/src" KUBECONFIG="$config" \
    .venv/bin/python scripts/lab_broker.py "$1" "$work" "${@:2}"
}
identity() {
  local credential
  credential=$(k -n resurge-stage create token "$1" --duration=10m)
  cat > "$work/$2" <<EOF
apiVersion: v1
kind: Config
clusters:
- name: lab
  cluster: {server: "$server", certificate-authority-data: "$ca"}
contexts:
- name: limited
  context: {cluster: lab, user: limited}
current-context: limited
users:
- name: limited
  user: {token: "$credential"}
EOF
}
prepare_broker() {
  sed "s/REVISION/$revision/g" infra/broker.yaml | k apply -f -
  identity preflight stage
  identity lab-sync sync
  .venv/bin/python -c 'import yaml,json
docs=yaml.safe_load_all(open("infra/apps/apps.yaml"))
svc,=[d for d in docs if d["kind"]=="Service" and d["metadata"]["name"]=="payment"]
assert svc["spec"]=={"selector":{"app":"payment"},"ports":[{"port":8080,"targetPort":"http"}]}
print(json.dumps(svc))' > "$work/service"
  kubectl --kubeconfig "$work/stage" -n resurge-stage create --dry-run=server -f "$work/service" -o json > "$work/staged"
  [[ $(kubectl --kubeconfig "$work/stage" auth can-i create services -n resurge-lab || true) == no ]]
  [[ $(kubectl --kubeconfig "$work/sync" auth can-i patch service/payment -n resurge-lab || true) == no ]]
  [[ $(kubectl --kubeconfig "$work/sync" auth can-i get secrets -n argocd || true) == no ]]
  echo "P06 stage dry-run passed, cross-scope creates, direct writes and secrets denied"
}
revoke_sync() {
  k -n argocd delete rolebinding lab-sync --ignore-not-found
  [[ $(kubectl --kubeconfig "$work/sync" auth can-i patch applications.argoproj.io/lab -n argocd || true) == no ]]
}
dispatch_sync() {
  broker authorize "$name" "$revision" "$1"
  k -n argocd create rolebinding lab-sync --role=lab-sync --serviceaccount=resurge-stage:lab-sync
  # Confirm independent admission rejects substitution before permitting dispatch.
  local denied=no
  for i in {1..12}; do
    if ! kubectl --kubeconfig "$work/sync" -n argocd patch application lab --type=merge --dry-run=server \
      -p '{"operation":{"sync":{"revision":"wrong"}}}' > "$work/denial" 2>&1 && grep -q 'resurge-pinned-payment-only' "$work/denial"; then
      denied=yes
      break
    fi
    sleep 1
  done
  [[ $denied == yes ]] || { cat "$work/denial"; return 1; }
  echo "P06 admission rejected substituted revision"
  broker execute
  revoke_sync
}
