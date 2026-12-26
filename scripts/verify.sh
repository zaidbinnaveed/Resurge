#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
mkdir -p artifacts
start=$(date -u +%FT%TZ)
tree=$(git write-tree)
count=0
check() {
  if "$@"; then
    count=$((count+1))
    echo "ok $1"
  else
    echo "failed $1" >&2
    exit 1
  fi
}
report() {
  rc=$?
  status=FAILED
  if [[ $rc == 0 ]]; then status=PASS; fi
  printf '{"suite":"P00","command":"bash scripts/verify.sh","tree":"%s","start":"%s","end":"%s","exit":%d,"status":"%s","passed":%d,"failed":%d,"skipped":0,"evidence":"artifacts/P00.log"}\n' \
    "$tree" "$start" "$(date -u +%FT%TZ)" "$rc" "$status" "$count" "$((rc != 0))" | tee artifacts/P00.json
}
trap report EXIT
exec > >(tee artifacts/P00.log) 2>&1

canonical=https://github.com/zaidbinnaveed/Resurge
valid_origin() { [[ $1 == "$canonical" || $1 == "$canonical.git" ]]; }
reject() { ! "$@"; }
check valid_origin "$(git remote get-url origin)"
check valid_origin "$(git remote get-url --push --all origin)"
check reject valid_origin "$canonical-other"
check reject valid_origin ""
check bash -n scripts/verify.sh
check bash -n scripts/bootstrap-preflight.sh
source scripts/bootstrap-preflight.sh
check empty_bootstrap "$canonical.git" 0 "" "" ""
check reject empty_bootstrap "$canonical.git" 128 "" "" ""
check reject empty_bootstrap "$canonical.git" 0 refs/heads/main "" ""
check reject empty_bootstrap "$canonical.git" 0 "" refs/heads/main ""
check reject empty_bootstrap "$canonical.git" 0 "" "" personal.txt
check reject empty_bootstrap "$canonical-other.git" 0 "" "" ""
check git diff --exit-code --quiet
check git diff --cached --check
unknown=$(git ls-files --others --exclude-standard)
check test -z "$unknown"
for path in .env .env.local lab/key.pem secrets/token weights/a model.gguf a.safetensors artifacts/test.json raw/data results.jsonl; do
  check git check-ignore -q --no-index "$path"
done
ignored=$(git ls-files -ci --exclude-standard)
check test -z "$ignored"
for path in README.md SECURITY.md LICENSE docs/implementation/COURSE_REQUIREMENTS.md configs/LOW_MEMORY.env docs/benchmark-protocol.md docs/implementation/PHASE_STATUS.md .github/workflows/bootstrap.yml; do
  check test -s "$path"
done
check test "$(git hash-object RESURGE_Master_Engineering_Blueprint_2026-2027.md)" = 011684c797618d91c6683faa1ffc01d731e2c15d
pattern='(gh[pousr]_[[:alnum:]]{30,}|github_pat_[[:alnum:]_]{50,}|AKIA[A-Z0-9]{16}|-----BEGIN ([A-Z]+ )?PRIVATE KEY-----|(password|api_key|secret|token)[[:space:]]*=[[:space:]]*[^[:space:]]{8,})'
check grep -Eiq "$pattern" <<< "ghp_$(printf '%036d' 0)"
clean_index() {
  local rc=0
  git grep --cached -ilE "$pattern" -- . || rc=$?
  [[ $rc == 1 ]]
}
check clean_index
