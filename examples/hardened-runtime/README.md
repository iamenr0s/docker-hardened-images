# Hardened runtime example

A minimal Go HTTP service built in a multi-stage Dockerfile and run on
`quay.io/iamenr0s/debian-hardened:12-micro` with a least-privilege configuration.

- **Build stage**: official `golang:1.27-bookworm` (Debian 12, same glibc as the runtime), pinned by digest.
- **Runtime**: `debian-hardened:12-micro`, pinned by digest: no shell, no package manager, user 65532.
- **cgo on purpose**: the binary links glibc dynamically, so it only starts if the runtime provides it.
- `GET /healthz`, `GET /info` (uid, capabilities, no_new_privs, writable root and /tmp, CA roots
  loaded, glibc version, shell presence), `app -check` (one-shot probe, exit 0 = healthy).

```bash
examples/hardened-runtime/test.sh     # podman; ENGINE=docker for Docker; PORT=18080 by default
```

The test builds the image and runs it with `--read-only --cap-drop=ALL
--security-opt=no-new-privileges --user 65532:65532 --tmpfs /tmp --memory 64m --pids-limit 64`, then
checks 14 properties from outside the container. Recorded result:
[`docs/evidence/phase4/runtime-test.txt`](../../docs/evidence/phase4/runtime-test.txt).

Updating the pinned digests: `crane digest docker.io/library/golang:1.27-bookworm` and
`crane digest quay.io/iamenr0s/debian-hardened:12-micro`, then edit the two `ARG` lines.
Keep the builder's Debian release equal to the runtime's (glibc compatibility).

A Go program built without cgo (`CGO_ENABLED=0`) is fully static and does not need glibc; the micro
image still provides CA certificates, time zone data and a non-root user.

Troubleshooting without a shell: [docs/SECURITY-DEMOS.md](../../docs/SECURITY-DEMOS.md#troubleshooting-a-container-without-a-shell).
