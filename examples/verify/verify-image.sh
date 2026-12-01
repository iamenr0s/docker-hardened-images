#!/usr/bin/env bash
# Verify a published hardened image end to end, read-only: nothing from the image is executed.
#
# Usage: examples/verify/verify-image.sh [image:tag] [amd64|arm64]
#        default: quay.io/iamenr0s/debian-hardened:12-micro amd64
# Needs: crane, cosign (v3), syft, grype, trivy, jq; podman or docker optional (pull by digest).
# Run from the repository root (uses policies/grype.yaml for the release-gate view).
set -uo pipefail

REF="${1:-quay.io/iamenr0s/debian-hardened:12-micro}"
ARCH="${2:-amd64}"
REPO="${REF%:*}"
# The only identity allowed to sign releases: release.yml on main (see policies/cosign-verify.md)
IDENTITY="https://github.com/iamenr0s/docker-hardened-images/.github/workflows/release.yml@refs/heads/main"
ISSUER="https://token.actions.githubusercontent.com"
fails=0
pass() { echo "PASS  $*"; }
fail() { echo "FAIL  $*"; fails=$((fails + 1)); }
step() { echo; echo "== $*"; }
case "${REF}" in *-full) FULL=1 ;; *) FULL=0 ;; esac

step "1. Resolve the tag to immutable digests"
INDEX=$(crane digest "${REF}") || { echo "cannot resolve ${REF}"; exit 1; }
PLAT=$(crane digest --platform "linux/${ARCH}" "${REPO}@${INDEX}")
echo "index (multi-arch) : ${REPO}@${INDEX}"
echo "linux/${ARCH}      : ${REPO}@${PLAT}"
echo "Use these digests from now on; the tag can move, the digest cannot."
ENGINE="$(command -v podman || command -v docker || true)"
if [ -n "${ENGINE}" ] && "${ENGINE}" pull -q --platform "linux/${ARCH}" "${REPO}@${INDEX}" >/dev/null; then
  pass "pulled ${REPO}@${INDEX} with $(basename "${ENGINE}")"
fi

step "2. Image configuration"
CONFIG=$(crane config "${REPO}@${PLAT}")
jq '{architecture, os, created, user: .config.User, entrypoint: .config.Entrypoint, cmd: .config.Cmd, workdir: .config.WorkingDir, env: .config.Env}' <<<"${CONFIG}"
USER_CFG=$(jq -r '.config.User // ""' <<<"${CONFIG}")
if [ "${FULL}" = 1 ]; then
  echo "note: full images run as root by design (they are build stages)"
elif [ "${USER_CFG}" = "65532:65532" ]; then
  pass "configured user is 65532:65532 (non-root)"
else
  fail "configured user is '${USER_CFG}'"
fi

step "3. Filesystem listing (streamed from the registry, not extracted)"
LISTING=$(crane export --platform "linux/${ARCH}" "${REPO}@${PLAT}" - | tar -tvf -)
echo "entries: $(wc -l <<<"${LISTING}")"
setuid=$(awk 'substr($1,1,1)~/[-h]/ && substr($1,4,1)~/[sS]/' <<<"${LISTING}" | wc -l)
setgid=$(awk 'substr($1,1,1)~/[-h]/ && substr($1,7,1)~/[sS]/' <<<"${LISTING}" | wc -l)
if [ "${setuid}" -eq 0 ] && [ "${setgid}" -eq 0 ]; then pass "no setuid/setgid files"; else fail "setuid=${setuid} setgid=${setgid}"; fi
present=()
for b in sh bash dash zsh ash apt apt-get dpkg dnf dnf5 microdnf yum rpm apk su login passwd curl wget nc; do
  for d in usr/bin bin usr/sbin sbin; do
    if grep -Eq "[[:space:]](\\./)?${d}/${b}( -> .*)?$" <<<"${LISTING}"; then present+=("${d}/${b}"); fi
  done
done
if [ "${FULL}" = 1 ]; then
  echo "tools present in this full image (expected): ${present[*]:-none}"
elif [ "${#present[@]}" -eq 0 ]; then
  pass "no shells, package managers, login or network tools"
else
  fail "present: ${present[*]}"
fi
if grep -Eq "var/lib/dpkg/status$|var/lib/rpm( -> .*)?$|usr/lib/sysimage/rpm/" <<<"${LISTING}"; then
  pass "package database kept for scanners"
else
  fail "no package database found"
fi

step "4. Package inventory (syft)"
SBOM=$(mktemp)
syft -q "registry:${REPO}@${PLAT}" -o json > "${SBOM}"
jq -r '"distro: \(.distro.prettyName // .distro.name)",
  "packages: \([.artifacts[] | [.type, .name, .version]] | unique | length)",
  "by type: \([.artifacts[].type] | group_by(.) | map("\(.[0])=\(length)") | join(", "))"' "${SBOM}"

step "5. Vulnerability scans (grype, trivy) - counts only, see docs/METHODOLOGY.md"
G=$(mktemp)
grype -q "sbom:${SBOM}" -o json > "${G}" 2>/dev/null
jq -r '"grype: \([.matches[] | [.vulnerability.id, .artifact.name, .artifact.version]] | unique | length) findings, \([.matches[] | select(.vulnerability.fix.state == "fixed") | [.vulnerability.id, .artifact.name, .artifact.version]] | unique | length) fixable; by severity: \([.matches[].vulnerability.severity] | group_by(.) | map("\(.[0])=\(length)") | join(" "))"' "${G}"
if grype -q "sbom:${SBOM}" --config policies/grype.yaml --fail-on high --only-fixed >/dev/null 2>&1; then
  pass "release gate (policies/grype.yaml, fixable High/Critical) passes today"
else
  fail "release gate would fail today"
fi
T=$(mktemp)
if trivy image -q --scanners vuln --platform "linux/${ARCH}" -f json -o "${T}" "${REPO}@${PLAT}"; then
  jq -r 'if ([.Results[]? | select(.Class == "os-pkgs")] | length) == 0
    then "trivy: OS packages of this distro are not supported (not measured - not zero)"
    else "trivy: \([.Results[]?.Vulnerabilities[]? | [.VulnerabilityID, .PkgName, .InstalledVersion]] | unique | length) findings, \([.Results[]?.Vulnerabilities[]? | select((.FixedVersion // "") != "") | [.VulnerabilityID, .PkgName, .InstalledVersion]] | unique | length) fixable" end' "${T}"
else
  fail "trivy failed"
fi
echo "Zero findings would not mean no vulnerabilities: scanners only know published advisories."

step "6. Cosign signature with the exact publisher identity"
V=$(mktemp)
if cosign verify --certificate-identity "${IDENTITY}" --certificate-oidc-issuer "${ISSUER}" \
     --certificate-github-workflow-repository iamenr0s/docker-hardened-images \
     --certificate-github-workflow-ref refs/heads/main \
     -o json "${REPO}@${INDEX}" > "${V}" 2>/dev/null; then
  pass "verified for ${IDENTITY}"
  echo "  enforced: issuer ${ISSUER}, workflow repository iamenr0s/docker-hardened-images, ref refs/heads/main"
  echo "  verified bundles: $(jq -r '[.[].critical.type] | join(", ")' "${V}")"
  # cosign v3 also counts the SPDX attestation bundle here; require the image signature itself
  if jq -e 'any(.[]; .critical.type == "https://sigstore.dev/cosign/sign/v1")' "${V}" >/dev/null; then
    pass "an image signature bundle (cosign/sign/v1) is among them"
  else
    fail "only attestation bundles verified; no image signature"
  fi
else
  fail "signature does not verify for ${IDENTITY}"
fi
if cosign verify --certificate-identity "https://github.com/someone-else/docker-hardened-images/.github/workflows/release.yml@refs/heads/main" \
     --certificate-oidc-issuer "${ISSUER}" "${REPO}@${INDEX}" >/dev/null 2>&1; then
  fail "a different publisher identity was accepted"
else
  pass "a different publisher identity is rejected"
fi
if cosign verify --certificate-identity "${IDENTITY}" --certificate-oidc-issuer "${ISSUER}" \
     --certificate-github-workflow-ref refs/heads/some-branch "${REPO}@${INDEX}" >/dev/null 2>&1; then
  fail "a signature from another branch's workflow run was accepted"
else
  pass "a different workflow ref is rejected"
fi

step "7. SBOM attestation (SPDX) with the same identity"
A=$(mktemp)
if cosign verify-attestation --type spdxjson --certificate-identity "${IDENTITY}" --certificate-oidc-issuer "${ISSUER}" \
     "${REPO}@${INDEX}" > "${A}" 2>/dev/null; then
  pass "SPDX attestation verified"
  STMT=$(head -n1 "${A}" | jq -r '.payload' | base64 -d)
  jq -r '"  predicateType: \(.predicateType)\n  subject: \(.subject[0].name)@sha256:\(.subject[0].digest.sha256)\n  SPDX packages: \(.predicate.packages | length)"' <<<"${STMT}"
  subject=$(jq -r '"sha256:" + .subject[0].digest.sha256' <<<"${STMT}")
  if [ "${subject}" = "${INDEX}" ]; then pass "attestation subject is this image's index digest"; else fail "subject ${subject} != ${INDEX}"; fi
else
  fail "SPDX attestation does not verify"
fi

step "8. Build provenance (buildx, stored inside the image index)"
ATT=$(crane manifest "${REPO}@${INDEX}" | jq -r --arg p "${PLAT}" '.manifests[]
  | select(.annotations["vnd.docker.reference.type"] == "attestation-manifest" and .annotations["vnd.docker.reference.digest"] == $p) | .digest')
if [ -z "${ATT}" ]; then
  fail "no provenance attestation for linux/${ARCH}"
else
  pass "attestation manifest ${ATT} is listed in the signed index"
  LAYER=$(crane manifest "${REPO}@${ATT}" | jq -r '.layers[] | select(.annotations["in-toto.io/predicate-type"] // "" | test("slsa.dev/provenance")) | .digest' | head -n1)
  crane blob "${REPO}@${LAYER}" | jq -r '"  predicateType: \(.predicateType)
  builder: \(.predicate.runDetails.builder.id // "n/a")
  buildType: \(.predicate.buildDefinition.buildType)
  frontend: \(.predicate.buildDefinition.externalParameters.request.frontend // "n/a")
  started / finished: \(.predicate.runDetails.metadata.startedOn) / \(.predicate.runDetails.metadata.finishedOn)
  resolved dependencies (first 6):
\(.predicate.buildDefinition.resolvedDependencies // [] | map("    \(.uri) \(.digest.sha256 // "")") | .[:6] | join("\n"))"'
  echo "  Integrity: the provenance is content-addressed and its manifest is listed in the index that the"
  echo "  signature in step 6 covers, so it is the provenance published with the signed image. It is not"
  echo "  separately signed: it is not an independent statement about how the image was built."
fi

rm -f "${SBOM}" "${G}" "${T}" "${V}" "${A}"
echo
if [ "${fails}" -eq 0 ]; then echo "all checks passed"; else echo "${fails} check(s) failed"; fi
exit "$(( fails > 0 ))"
