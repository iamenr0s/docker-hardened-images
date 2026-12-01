# Verify a published image

`verify-image.sh` checks a published hardened image end to end without running anything from it:
digests, configuration and user, filesystem listing (no shells, package managers or setuid files),
package inventory, grype and trivy counts plus the release gate, the Cosign signature with the exact
release-workflow identity (and rejection of other identities and refs), the SPDX attestation and the
in-index build provenance.

```bash
examples/verify/verify-image.sh                                          # debian-hardened:12-micro, amd64
examples/verify/verify-image.sh quay.io/iamenr0s/fedora-hardened:44-micro arm64
```

Exit code 0 means every check passed. Explanations and recorded outputs:
[docs/SECURITY-DEMOS.md](../../docs/SECURITY-DEMOS.md); transcripts in
[docs/evidence/phase4/](../../docs/evidence/phase4/).
