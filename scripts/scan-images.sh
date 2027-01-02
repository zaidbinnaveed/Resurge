#!/usr/bin/env bash
# Run after the disposable lab. Scan the same local images, without pulling replacements.
set -euo pipefail
work=$(mktemp -d)
trap 'rm -f "$work/grype.tar.gz" "$work/grype" "$work/report.json" "$work/syft.tar.gz" "$work/syft"; rmdir "$work"' EXIT
mkdir -p artifacts/p08
syft=https://github.com/anchore/syft/releases/download/v1.58.0/syft_1.58.0_linux_amd64.tar.gz
curl -q --proto '=https' --proto-redir '=https' -fsSL --retry 2 --max-time 120 "$syft" -o "$work/syft.tar.gz"
echo "8bf6b1b9f1cd0b9eaca595f8f4b45f5d2815850a5b0f78d31fac0023772d24e8  $work/syft.tar.gz" | sha256sum -c -
tar -xzf "$work/syft.tar.gz" -C "$work" syft
export SYFT_CHECK_FOR_APP_UPDATE=false
git rev-parse HEAD > artifacts/p08/checkout.txt
sha256sum compose.yaml lab/Dockerfile lab/db.Dockerfile uv.lock infra/gitops.yaml infra/kind.yaml > artifacts/p08/inputs.txt
archive=https://github.com/anchore/grype/releases/download/v0.124.0/grype_0.124.0_linux_amd64.tar.gz
curl -q --proto '=https' --proto-redir '=https' -fsSL --retry 2 --max-time 120 "$archive" -o "$work/grype.tar.gz"
echo "eac3d7bfde660dcf286c32da3e470e1dd957fe5fe31bf4b32967587b35fb28fe  $work/grype.tar.gz" | sha256sum -c -
tar -xzf "$work/grype.tar.gz" -C "$work" grype
export GRYPE_CHECK_FOR_APP_UPDATE=false
"$work/grype" db update
export GRYPE_DB_AUTO_UPDATE=false
"$work/grype" db status
critical=0
for image in resurge-lab:local resurge-db:local; do
  echo "P08 inventory $image"
  id=$(docker image inspect --format '{{.Id}}' "$image")
  echo "$id"
  sbom="artifacts/p08/${image%%:*}.cdx.json"
  "$work/syft" "docker:$id" -o cyclonedx-json > "$sbom"
  jq -e '.bomFormat == "CycloneDX" and (.components | length > 0)' "$sbom" >/dev/null
  printf '%s %s\n' "$image" "$id" >> artifacts/p08/images.txt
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
    [.vulnerability.severity, .artifact.name, .artifact.version, .vulnerability.id, .vulnerability.fix.versions]
  ' "$work/report.json" | sort -u
done
sha256sum artifacts/p08/*.cdx.json > artifacts/p08/checksums.txt
exit "$critical"
