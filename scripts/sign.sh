#!/usr/bin/env bash
# Keyless-sign an image and attach SBOM + provenance attestations.
# Must run in CI with OIDC (GitHub Actions: permissions id-token: write).
# Usage: sign.sh <image-ref@digest> <spdx-sbom-file>
set -euo pipefail
IMAGE="${1:?image ref with digest required}"
SBOM="${2:?spdx sbom file required}"

export COSIGN_YES=true

# Sigstore TUF/Fulcio/Rekor fetches occasionally drop the connection; retry transient failures.
retry() {
  for attempt in 1 2 3 4; do
    "$@" && return 0
    [ "${attempt}" -eq 4 ] && return 1
    sleep $((attempt * 10))
  done
}

retry cosign sign "${IMAGE}"
retry cosign attest --predicate "${SBOM}" --type spdxjson "${IMAGE}"

echo "==> verifying signature"
# Registries (notably Docker Hub) can lag before a just-pushed signature is listable
# ("no signatures found"), so retry before failing.
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  cosign verify \
    --certificate-identity-regexp "https://github.com/.+/.+/\.github/workflows/.+" \
    --certificate-oidc-issuer "https://token.actions.githubusercontent.com" \
    "${IMAGE}" > /dev/null && break
  [ "${attempt}" -eq 10 ] && exit 1
  sleep $((attempt * 15))  # 15..135s, ~675s total: Docker Hub lagged past 225s on 2026-12-01
done
echo "signature verified for ${IMAGE}"
