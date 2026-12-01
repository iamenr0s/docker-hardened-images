# Verifying published images

All images are signed keylessly (Sigstore/Fulcio) by `release.yml` on `main`. Pin that exact
identity: an identity *regexp* would also accept signatures made by other workflows or branches.
Verify the **index** (multi-arch) digest, which is what is signed; a per-platform digest returns
"no signatures found".

    REF=quay.io/iamenr0s/debian-hardened        # or docker.io/iamenr0s/debian-hardened
    DIGEST=$(crane digest "$REF:12")
    ID='https://github.com/iamenr0s/docker-hardened-images/.github/workflows/release.yml@refs/heads/main'
    ISSUER='https://token.actions.githubusercontent.com'

    cosign verify --certificate-identity "$ID" --certificate-oidc-issuer "$ISSUER" \
      -o json "$REF@$DIGEST" \
      | jq -e 'any(.[]; .critical.type == "https://sigstore.dev/cosign/sign/v1")'

cosign v3 also lists the SBOM attestation bundle as a verified signature; the `jq` check makes
sure the image signature itself is present.

Download and inspect the attached SBOM attestation:

    cosign verify-attestation --type spdxjson \
      --certificate-identity "$ID" --certificate-oidc-issuer "$ISSUER" \
      "$REF@$DIGEST" | head -n1 | jq -r .payload | base64 -d | jq '.predicateType, .subject'

Build provenance (BuildKit, SLSA v1, stored in the image index, not separately signed) and a
complete scripted check: `examples/verify/verify-image.sh`, explained in `docs/SECURITY-DEMOS.md`.
