# Reproducibility

What the build reproduces today, measured with controlled builds on 2026-11-30 and 2026-12-01.
Evidence: [`docs/evidence/phase4/repro-*.txt`](evidence/phase4/). Tooling: `benchmarks/repro.sh`
(two cache-free builds with identical inputs) and `benchmarks/repro_compare.py` (level-by-level
comparison of OCI layouts).

## Summary

**Debian 12 micro is reproducible at the package level, and its filesystem content is
reproducible except for four build-time files (five when builds run on different days). It is not
bit-for-bit reproducible as an OCI image.** No other distribution was tested.

| Level | Two CI builds, same snapshot | Two local builds | Two local builds, `--rewrite-timestamp` |
|---|---|---|---|
| Package inventory (syft: type, name, version) | same (92) | same (92) | same (92) |
| Filesystem paths | same (3,553) | same (3,553) | same (3,553) |
| File contents | 4 files differ | 4 files differ | 4 files differ |
| File metadata (mode, owner, size, mtime, link) | 208 paths differ (mtime) | 208 paths differ (mtime) | 4 paths differ (the same 4 files) |
| Layer diff_ids (uncompressed tar) | different | different | different |
| Image config | differs in `rootfs` only | `history`, `rootfs` | `history`, `rootfs` |
| Layer digests, manifest digest | different | different | different |

"Filesystem reproducibility" (same paths, contents and metadata) and "bit-for-bit OCI
reproducibility" (same layer and manifest digests) are different properties: the second needs the
first plus identical tar encoding, image config and compression. Neither holds fully today.

## What was compared

| Pair | Inputs held identical | Evidence |
|---|---|---|
| CI vs CI | published `debian-hardened:12-micro` linux/amd64 from two `release.yml` runs on 2026-11-30: run 46424299908 (13:01 UTC, commit `577625a`) and run 46479050456 (17:57 UTC, commit `776c2c0`). Both used `SNAPSHOT=20261129T235824Z` (from their provenance); the only `images/` change between the commits is in the RPM branch of `hardening.sh`. | `repro-ci-vs-ci-debian12-micro.txt`: `sha256:414bacee…cc58` vs `sha256:a009f37a…a0ac` (pulled from Docker Hub; Quay had already garbage-collected the older, untagged manifest) |
| local A vs B | git commit `776c2c0` with a clean `images/` tree, snapshot `20261129T235824Z`, bootstrap image `debian:bookworm-slim@sha256:311f7a19…464f`, linux/amd64, same build args, `--source-date-epoch 1795996704` (the value `release.yml` exports), podman 5.7.0 / buildah 1.42.1, `--no-cache` | `repro-debian12-micro.txt` |
| local A vs B, rewrite | as above plus `--rewrite-timestamp` (clamp layer mtimes to the epoch) | `repro-debian12-micro-rewrite.txt` |
| local vs published | the local builds compared with the published image of the same snapshot (different builder: buildah vs BuildKit) | both files above |

The local builds ran with a rootful engine (`ENGINE="sudo podman"`) plus `--cap-add MKNOD` and
host networking: debootstrap creates device nodes, which a rootless user namespace cannot (the
rootless attempt failed at debootstrap's `mknod` check). These settings match Docker/BuildKit's
defaults for `RUN` steps and do not change image content.

## Why the images differ

Every cause was observed directly:

| Difference | Cause | Seen in |
|---|---|---|
| mtimes of about 200 paths (`/etc/ssl/certs`, `/var/lib/dpkg/info`, zoneinfo, ...) | `build-rootfs-deb.sh` clamps mtimes to the snapshot epoch, but the Dockerfile's later `chroot … apt-get upgrade` step rewrites files after the clamp, and the release build does not rewrite layer timestamps | every pair without `--rewrite-timestamp`; gone with it |
| `/var/log/apt/history.log`, `/var/log/apt/term.log`, `/var/log/dpkg.log` | the upgrade step logs wall-clock times | every pair |
| `/var/cache/ldconfig/aux-cache` | ldconfig's cache records file timestamps | every pair |
| `/etc/shadow` | the last-password-change field is the build's UTC day (`20787` = 2026-11-30, `20788` = 2026-12-01) | builds on different days (local rewrite pair vs published) |
| `/etc/hostname` | taken from the build environment: `debuerreotype` (the official bootstrap image's) under BuildKit, podman's own value locally | local vs published only |
| image config `history` | builder-specific (buildah vs BuildKit); identical between the two CI builds | local pairs |
| image index digest | buildx provenance records build timestamps, so every release has a new index digest even if its platform images were identical | every release |

## Making it reproducible (recommendations, not implemented)

None of these were applied: each changes the published images and triggers a release, so they
need a maintainer decision.

1. Clamp timestamps after the last step that writes into the rootfs (for example at the end of
   `hardening.sh`), or build with BuildKit's `rewrite-timestamp=true` image output option.
2. Remove `/var/log/apt/*`, `/var/log/dpkg.log` and `/var/cache/ldconfig/aux-cache` after the upgrade step.
3. Derive the `/etc/shadow` last-change field from `SOURCE_DATE_EPOCH`.
4. Write a fixed `/etc/hostname`, so the content no longer depends on the builder.
5. Rerun `benchmarks/repro.sh` and check that the `diff_ids` match. Identical layer *digests* also
   need the same tar writer and compression, which in practice means the same builder.

## Scope and limitations

- **Tested**: Debian 12 micro, linux/amd64 only. Ubuntu uses the same build steps but ships
  `SNAPSHOT=` empty (live mirrors, no `ubuntu-ports` snapshot), so its package set is not pinned;
  it was **not** measured; arm64 was not built.
- **RPM family** (Fedora, AlmaLinux, Rocky, CentOS, Oracle, Amazon): not reproducible across days by
  design. There is no public timestamp mirror, and builds resolve the current repositories
  (`build-rootfs-rpm.sh`), so two builds hours apart can install different package versions. Not tested.
- The snapshot pin makes the *package set* reproducible only while snapshot.debian.org and
  snapshot.ubuntu.com keep serving that timestamp.
- The Dockerfile references the bootstrap image by tag; the provenance records the digest used.
  Only its tooling runs, and its files reach the image only through `/etc/hostname`.
- The README's statement that the nightly rebuild "verifies reproducibility" is not supported by
  this evidence: `nightly.yml` rebuilds and re-signs, it does not compare builds.
