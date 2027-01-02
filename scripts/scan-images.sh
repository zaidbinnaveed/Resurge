#!/usr/bin/env bash
# Run after the disposable lab. Scan the same local images, without pulling replacements.
set -euo pipefail
work=$(mktemp -d)
trap 'rm -f "$work/grype.tar.gz" "$work/grype" "$work/report.json"; rmdir "$work"' EXIT
archive=https://github.com/anchore/grype/releases/download/v0.124.0/grype_0.124.0_linux_amd64.tar.gz
curl -q --proto '=https' --proto-redir '=https' -fsSL --retry 2 --max-time 120 "$archive" -o "$work/grype.tar.gz"
echo "eac3d7bfde660dcf286c32da3e470e1dd957fe5fe31bf4b32967587b35fb28fe  $work/grype.tar.gz" | sha256sum -c -
tar -xzf "$work/grype.tar.gz" -C "$work" grype
export GRYPE_CHECK_FOR_APP_UPDATE=false
"$work/grype" db update
export GRYPE_DB_AUTO_UPDATE=false
"$work/grype" db status
database=$(awk '$1 == "image:" && $2 ~ /^postgres:/ {print $2}' compose.yaml)
[[ $database =~ ^postgres:17-alpine@sha256:[0-9a-f]{64}$ ]]
critical=0
for image in resurge-lab:local "$database"; do
  echo "P08 inventory $image"
  id=$(docker image inspect --format '{{.Id}}' "$image")
  echo "$id"
  "$work/grype" "docker:$id" -o json > "$work/report.json"
  jq -e '.matches | type == "array"' "$work/report.json" >/dev/null
  if jq -e 'any(.matches[]; .vulnerability.severity == "Critical")' "$work/report.json" >/dev/null; then
    critical=1
  fi
  jq -ce '
    .matches | group_by(.vulnerability.severity) |
    map({severity: .[0].vulnerability.severity, matches: length,
         fixed_available: (map(select(.vulnerability.fix.state == "fixed")) | length)})
  ' "$work/report.json"
  jq -cr '
    .matches[] | select(.vulnerability.severity == "Critical" or
      .vulnerability.severity == "High" or .vulnerability.fix.state == "fixed") |
    [.artifact.name, .artifact.version, .vulnerability.id, .vulnerability.fix.versions]
  ' "$work/report.json" | sort -u
done
exit "$critical"
