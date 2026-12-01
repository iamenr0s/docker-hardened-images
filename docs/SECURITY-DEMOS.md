# Security demonstrations

Practical, repeatable checks against the **published** images and a least-privilege runtime
example. Every output quoted here was produced by the scripts below on 2026-11-30 and is kept,
unedited, in [`docs/evidence/phase4/`](evidence/phase4/). Architecture: [ARCHITECTURE.md](ARCHITECTURE.md).

| Script | What it shows | Runs anything from the image? |
|---|---|---|
| [`examples/verify/verify-image.sh`](../examples/verify/verify-image.sh) | demos 1-10 for any published image | no (registry reads only) |
| [`examples/hardened-runtime/test.sh`](../examples/hardened-runtime/test.sh) | demos 11-14: build on micro, run hardened | yes (the example app) |

Tools: crane, cosign v3, syft, grype, trivy, jq (the versions pinned in `release.yml` and
`benchmarks/matrix.yaml`), podman or Docker. Run from the repository root.

```bash
examples/verify/verify-image.sh quay.io/iamenr0s/debian-hardened:12-micro amd64
examples/hardened-runtime/test.sh            # ENGINE=docker to use Docker
```

## Reference values

| | Value |
|---|---|
| Image | `quay.io/iamenr0s/debian-hardened:12-micro` (identical digests on `docker.io/iamenr0s/debian-hardened`) |
| Index digest (2026-11-30) | `sha256:ffc14911a22dc6ab6a45acd353db94acf76c482c6c972866b108e8356e7f6832` |
| linux/amd64 | `sha256:a009f37a7e02db66be020630af63011fda0e141eb4b6fb918159693e75baa0ac` |
| linux/arm64 | `sha256:08bd4538f06c3425e9fd81f6eb9ffcd262ea8aa4ee56f4c5a0cd82c76be82a87` |
| Signing identity | `https://github.com/iamenr0s/docker-hardened-images/.github/workflows/release.yml@refs/heads/main` |
| OIDC issuer | `https://token.actions.githubusercontent.com` |

Digests change with every rebuild (nightly); resolve the current one in step 1 and use it from then on.

## 1. Pull by immutable digest

```bash
INDEX=$(crane digest quay.io/iamenr0s/debian-hardened:12-micro)
podman pull quay.io/iamenr0s/debian-hardened@"$INDEX"
crane digest --platform linux/amd64 quay.io/iamenr0s/debian-hardened@"$INDEX"   # per-arch digest
```

Recorded: index `sha256:ffc14911…6832`, linux/amd64 `sha256:a009f37a…a0ac`, pulled with podman.
Pin the index digest in `FROM` and in deployment manifests: a tag can be moved, a digest cannot.

## 2. Inspect the image configuration / 3. Confirm the non-root user

```bash
crane config quay.io/iamenr0s/debian-hardened@sha256:a009f37a7e02db66be020630af63011fda0e141eb4b6fb918159693e75baa0ac \
  | jq '{architecture, created, user: .config.User, workdir: .config.WorkingDir, entrypoint: .config.Entrypoint, env: .config.Env}'
```

Recorded: `"user": "65532:65532"`, `"workdir": "/home/nonroot"`, no entrypoint or cmd,
`"created": "2026-11-29T23:58:24Z"` (the snapshot timestamp, i.e. `SOURCE_DATE_EPOCH`, not the build time).

## 4. Package inventory metadata

```bash
syft -q registry:quay.io/iamenr0s/debian-hardened@sha256:a009f37a… -o json \
  | jq '[.artifacts[] | [.type, .name, .version]] | unique | length'
```

Recorded: Debian GNU/Linux 12 (bookworm), **92** deb packages. The dpkg database
(`/var/lib/dpkg/status` plus per-package file lists) is deliberately kept so scanners can see what is
installed; micro images remove the package *manager*, not the package *metadata*.

## 5. No shells or package managers

The script lists the filesystem straight from the registry (`crane export … | tar -tvf -`; nothing
is extracted or executed) and looks for `sh, bash, dash, zsh, ash, apt, apt-get, dpkg, dnf, dnf5,
microdnf, yum, rpm, apk, su, login, passwd, curl, wget, nc` in `bin`, `sbin`, `usr/bin`, `usr/sbin`.

Recorded for Debian 12 micro (amd64 and arm64) and Fedora 44 micro: none present, 0 setuid and
0 setgid files, package database present. Fedora 44 micro passing this check also confirms the
`dnf5` fix (PR #291, released 2026-11-30) on the published image.

## 6. Grype and Trivy

```bash
grype sbom:sbom.json -o json                                   # every finding, unfixed included
grype sbom:sbom.json --config policies/grype.yaml --fail-on high --only-fixed   # the release gate
trivy image --scanners vuln --platform linux/amd64 quay.io/iamenr0s/debian-hardened@sha256:a009f37a…
```

Recorded (scanner DBs of 2026-11-30):

| Image | grype findings | grype fixable | trivy findings | trivy fixable | release gate |
|---|---|---|---|---|---|
| debian-hardened:12-micro amd64 | 242 (Critical 2, High 53) | 0 | 255 | 0 | passes |
| debian-hardened:12-micro arm64 | 242 | 0 | 255 | 0 | passes |
| fedora-hardened:44-micro amd64 | 0 | 0 | not measured: trivy does not support Fedora OS packages | - | passes |

The gate blocks *fixable* High/Critical only, so an image with hundreds of unfixed findings passes
it. Zero findings is not proof of no vulnerabilities: scanners match published advisories only, and
the Fedora zero depends on grype's Fedora advisory coverage (syft did find 99 packages).

## 7. Verify the Cosign signature / 8. Verify the publisher and workflow identity

```bash
cosign verify \
  --certificate-identity https://github.com/iamenr0s/docker-hardened-images/.github/workflows/release.yml@refs/heads/main \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  --certificate-github-workflow-repository iamenr0s/docker-hardened-images \
  --certificate-github-workflow-ref refs/heads/main \
  -o json quay.io/iamenr0s/debian-hardened@sha256:ffc14911…6832 \
  | jq -e 'any(.[]; .critical.type == "https://sigstore.dev/cosign/sign/v1")'
```

Recorded: verified; a different repository's identity and a different workflow ref are both rejected.

**Observed caveat (cosign v3.1.5):** `cosign verify` returned two verified entries,
`https://spdx.dev/Document` and `https://sigstore.dev/cosign/sign/v1`: it also accepts the SBOM
*attestation* bundle as a signature. Both are signed by the same identity, so the identity claim
holds, but a check that the image *signature* exists must look for the `cosign/sign/v1` entry, as
the `jq` above and the script do. Sign on the **index** digest: verifying a platform digest returns
"no signatures found" by design.

## 9. Verify the SBOM attestation

```bash
cosign verify-attestation --type spdxjson \
  --certificate-identity https://github.com/iamenr0s/docker-hardened-images/.github/workflows/release.yml@refs/heads/main \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  quay.io/iamenr0s/debian-hardened@sha256:ffc14911…6832 | head -n1 | jq -r .payload | base64 -d | jq '.predicateType, .subject'
```

Recorded: verified, predicate `https://spdx.dev/Document`, subject = the index digest, 93 SPDX
packages (syft's 92 plus the image itself).

## 10. Inspect the build provenance

```bash
crane manifest quay.io/iamenr0s/debian-hardened@sha256:ffc14911…6832 \
  | jq '.manifests[] | select(.annotations["vnd.docker.reference.type"] == "attestation-manifest")'
crane manifest quay.io/iamenr0s/debian-hardened@<attestation manifest>   # -> layer with predicate type
crane blob quay.io/iamenr0s/debian-hardened@<layer digest> | jq '.predicate.runDetails, .predicate.buildDefinition.resolvedDependencies'
```

Recorded (amd64): SLSA provenance v1, builder
`https://github.com/iamenr0s/docker-hardened-images/actions/runs/46479050456/attempts/1`, BuildKit
`gateway.v0` frontend, resolved dependencies `docker/dockerfile@1.29` and
`debian:bookworm-slim` (`e67eeead…`), build started 2026-11-30T18:08:45Z.

What this proves and what it does not: the provenance is content-addressed and listed in the index
whose digest is signed, so it is the provenance *published with* the signed image. It is **not
separately signed**, so it is not an independent statement by a trusted builder, and it is not a
SLSA level claim. The benchmark reports it as `present_unverified`.

## 11-14. Multi-stage build and least-privilege runtime

[`examples/hardened-runtime/`](../examples/hardened-runtime/) builds a small Go HTTP service with
the official `golang:1.27-bookworm` image and copies the binary onto
`debian-hardened:12-micro`, both pinned by digest. It is built with cgo, so it links the image's
glibc dynamically: if the runtime image lacked a compatible C library it would not start.

```bash
podman run -d --read-only --cap-drop=ALL --security-opt=no-new-privileges --user 65532:65532 \
  --tmpfs /tmp:rw,noexec,nosuid,nodev,size=16m --memory 64m --pids-limit 64 \
  -p 127.0.0.1:18080:8080 localhost/hardened-runtime:test
curl -s http://127.0.0.1:18080/info
```

Recorded `/info` (the process reporting on itself, from `/proc/self/status` and real write attempts):

```json
{"uid":65532,"gid":65532,"cap_eff":"0000000000000000","cap_bnd":"0000000000000000","no_new_privs":"1","root_writable":false,"tmp_writable":true,"system_certs":148,"libc":"2.36","shell_available":false}
```

14 of 14 checks passed: non-root user in the image config and at runtime, no effective capabilities
and an empty bounding set, `no_new_privs`, read-only root (a write is refused), writable tmpfs
`/tmp`, 148 CA certificates loaded from the image's bundle, glibc 2.36 loaded, no shell, an exec
health probe that needs no shell (`app -check`), and `exec /bin/sh` impossible.

### Troubleshooting a container without a shell

Do not add a shell or debugging tools to the micro image. Instead:

- **Read what the process exposes**: logs (`podman logs`), health endpoints, `podman inspect`.
- **Exec the application binary itself** for built-in probes (`podman exec <c> /usr/local/bin/app -check`).
- **Attach a temporary debug container** that shares the target's PID (and, if needed, network)
  namespace, using the hardened **full** image, which has a shell and coreutils, with the same
  restrictions, and remove it afterwards:

  ```bash
  podman run --rm --pid container:<c> --user 65532:65532 --cap-drop=ALL --read-only \
    --security-opt=no-new-privileges quay.io/iamenr0s/debian-hardened:12-full@sha256:bd26f158… \
    cat /proc/1/status
  ```

  Recorded: the debug container saw `Name: app`, `Uid: 65532 65532 65532 65532`. Add
  `--network container:<c>` to inspect sockets from the same network namespace. Kubernetes offers
  the same pattern with `kubectl debug --target`.
- **Copy files out** for offline inspection: `podman cp <c>:/path ./`, or inspect a stopped
  container's filesystem with `podman export <c> | tar -tvf -`.
