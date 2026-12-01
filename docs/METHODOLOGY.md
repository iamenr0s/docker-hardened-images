# Benchmark methodology

How `benchmarks/` compares the official upstream images against this project's hardened images,
what each number means, and what it cannot tell you. Results schema:
[`benchmarks/schemas/results.schema.json`](../benchmarks/schemas/results.schema.json) (schema_version `1.0.0`).

> Smaller images and fewer reported findings are useful indicators. They are **not proof of security**,
> and a zero from a scanner never means an image is free of vulnerabilities.

## What is compared

[`benchmarks/matrix.yaml`](../benchmarks/matrix.yaml) declares one target per maintained `distro/version`
(every `images/<distro>/<version>/env` must have one - enforced by `bench.py validate-matrix`).
Each target yields up to four images per architecture:

| Variant | Source | Notes |
|---|---|---|
| `upstream-standard` | official default image of the distro version; it is the image the hardened Dockerfile bootstraps `FROM`, except for Debian (bootstraps from `-slim`, i.e. `upstream-minimal`) | e.g. `docker.io/library/debian:12` |
| `upstream-minimal` | official slim/minimal image, where one is published | `null` + reason when none exists (Ubuntu) |
| `hardened-full` | `quay.io/iamenr0s/<distro>-hardened:<version>-full` | derived from the env file, never hand-listed |
| `hardened-micro` | `quay.io/iamenr0s/<distro>-hardened:<version>-micro` | |

Hardened images are read from quay.io; Docker Hub receives the identical multi-arch push. Comparisons
(declared in the matrix, each with its caveat):

1. **upstream-standard -> hardened-full**: build-stage equivalents.
2. **upstream-minimal -> hardened-micro**: runtime bases. Upstream minimal images keep a shell and a
   package manager; micro removes both, so they are not drop-in equivalents.
3. **upstream-standard -> hardened-micro**: additional; different intended use.

## Fairness controls (per run)

| Control | How |
|---|---|
| Immutable inputs | every tag is resolved to its index digest and its `linux/<arch>` manifest digest (`crane digest`, from the registry header - never by re-hashing JSON); every tool then reads `repo@digest` |
| Same architecture | all variants of a target are scanned for the same `linux/<arch>` |
| Same scanner versions | syft/grype/trivy versions are read from `.github/workflows/release.yml`, cosign/crane from the matrix; a run refuses to start on a mismatch unless `--allow-tool-mismatch` (which marks the run `partial`) |
| Same scanner config | hermetic configs written into `<run>/config/` and passed explicitly (no `~/.grype.yaml`, `trivy.yaml` from the CWD, or env defaults leak in) |
| Same vulnerability data | grype and trivy DBs are updated **once** before scanning, then every scan runs with updates disabled (`GRYPE_DB_AUTO_UPDATE=false`, `trivy --skip-db-update --skip-java-db-update`). DB identity (grype archive checksum, build time and `vulnerability.db` sha256; trivy `UpdatedAt` + `trivy.db` sha256) is recorded before and after the run; if it changed, the run is `failed`. In CI the DBs are downloaded once per run and every shard refuses to scan unless its restored copy has the prepared identity ([BENCHMARKS.md](BENCHMARKS.md#consistent-vulnerability-databases)) |
| No hidden execution | images are read over the registry API and inspected as metadata (see below); no image binary or entrypoint is ever run |
| Provenance of the run | UTC start/finish, repo commit (+ dirty flag), tool versions, DB identity, sha256 of the matrix, of `policies/grype.yaml` and of each scanner config |

## Metrics and definitions

### Image
- **Compressed size**: sum of the layer `size` fields in the platform manifest (bytes on the wire).
- **Uncompressed size**: sum of uncompressed layer sizes (syft `imageSize`); approximates the local image size.
  The two are always reported separately.
- **Layers, default user, creation time** from the manifest and image config. **Age** = run start minus
  `created`; it is shown next to vulnerability counts because hardened images are rebuilt nightly while
  upstream images follow their own schedule, so part of any CVE gap is image freshness, not hardening.

### Packages (syft)
Unique `(type, name, version)` across syft artifacts (`raw_artifacts` keeps the undeduplicated count).
OS packages are `deb`/`rpm`/`apk`/`alpm`/`portage`; everything else counts as application packages.

### Vulnerabilities (grype and trivy, independently)
- **Never combined.** Grype and trivy use different data sources and matching logic; their totals are
  reported side by side and never added.
- **Finding** = one `(vulnerability id, package, installed version)`; duplicates within one scanner report
  are merged (highest severity kept, most informative fix state kept, fixed versions unioned).
- **Unique IDs** = distinct vulnerability ids after folding aliases to their CVE (grype
  `relatedVulnerabilities`), so a GHSA and its CVE count once.
- **Severity**: critical/high/medium/low/negligible/unknown as reported by each scanner (grype's
  `negligible` is kept separate, not merged into low).
- **Fix state** normalised to `fixed | not_fixed | wont_fix | unknown`:

  | grype `fix.state` | trivy `Status` | normalised |
  |---|---|---|
  | `fixed` | `fixed` (or no Status but a FixedVersion) | `fixed` |
  | `not-fixed` | `affected`, `fix_deferred` | `not_fixed` |
  | `wont-fix` | `will_not_fix`, `end_of_life` | `wont_fix` |
  | `unknown`, empty | `under_investigation`, `unknown`, missing | `unknown` |

  **Fixable** = findings in state `fixed`.
- **Raw view vs release-policy view.** `grype` is the raw view (no ignore rules, all severities, unfixed
  included). `grype_policy` re-scans the same SBOM with the project's release gate settings
  (`policies/grype.yaml` + `--only-fixed`, as in `scripts/scan.sh`), applied identically to upstream and
  hardened images; `policy_ignored` counts what the policy suppressed. The CVE exceptions are never
  modified for benchmarking. The policy view scans the SBOM rather than the image, so it approximates -
  but is not byte-identical to - the release gate run.
- **Scanner coverage.** A scanner that cannot match an image's OS is recorded as `unsupported`, never as
  zero: trivy reports an empty result list for OS families it does not support (verified for Fedora:
  `WARN Unsupported os`), and grype cannot match OS packages without an identified distro.

### Runtime hardening (static inspection only)
Derived from syft's file-metadata catalog of the squashed filesystem (`file.metadata.selection: all`).
Nothing is extracted to disk and nothing is executed, which removes tar path-traversal and symlink-escape
risk instead of trying to mitigate it.
- **Shells / package managers / network tools present**: a fixed list of names checked under
  `/bin /usr/bin /sbin /usr/sbin /usr/local/bin /usr/local/sbin`; a name counts only if its path resolves
  to a regular file inside the image. Resolution follows symlinks against the image's own file index
  with chroot semantics (`..` never climbs above `/`, absolute targets restart at the image root, at most
  40 links) - so dangling links and loops do not count.
- **setuid / setgid**: regular files and hardlink entries with Go `ModeSetuid` / `ModeSetgid`
  (syft emits Go file modes; these are *not* Unix `04000`/`02000`).
- **Package metadata present**: dpkg status, rpmdb or apk installed DB exists (needed for scanning).
- **Root locked**: root's `/etc/shadow` password field starts with `!` or `*` (empty = passwordless,
  not locked). `/etc/shadow` and `/etc/passwd` contents are read via syft content globs only to derive
  this and the user's uid, then **redacted** from the archived SBOM.
- **Runs as root**: config `User` empty, `0`, or a name that `/etc/passwd` maps to uid 0;
  `null` when a name cannot be resolved.

### Supply chain
- **Signature / SBOM attestation**: `cosign verify` and `cosign verify-attestation --type spdxjson` on the
  **index digest** (what `release.yml` signs). Hardened images must match the exact signer identity
  `https://github.com/iamenr0s/docker-hardened-images/.github/workflows/release.yml@refs/heads/main`
  and issuer `https://token.actions.githubusercontent.com` (read from a live Fulcio certificate). Upstream
  images have no expected publisher identity, so any keyless identity is accepted and
  `identity_match` is `not_applicable`.
- Status: `verified` | `failed` (evidence exists but does not verify, e.g. identity mismatch) |
  `not_found` | `error` (could not check, e.g. network). Absence of cosign signatures on an upstream image
  says nothing about its security - many publishers use other mechanisms.
- **In-index attestations / provenance**: buildkit attestation manifests that reference the platform
  manifest; their predicate types are listed and SLSA provenance is reported as `present_unverified`.
  These attestations are **not signature-verified** by the benchmark. The hardened images' provenance is
  unsigned (buildx `mode=max`); only their signature and SPDX attestation are cosign-verifiable.

## Status model (zero vs not measured)

Every metric group carries a `status`; values exist **only** when it is `ok` (the schema rejects a
non-`ok` group with numbers in it, so a failure can never be read as zero).

| Status | Meaning |
|---|---|
| `ok` | measured; a `0` here is a real measured zero |
| `failed` | the tool ran and failed, or its output was malformed/inconsistent (e.g. digest mismatch) |
| `skipped` | not attempted because a prerequisite failed (e.g. no SBOM -> no grype) |
| `unavailable` | the image does not exist (matrix declares no such image, or the registry has no such tag) |
| `unsupported` | the architecture is not published, or the scanner cannot cover this OS |

Image status: `ok` (all groups measured or legitimately unsupported), `partial` (some groups failed),
`failed`, `unavailable`, `unsupported`. Run status: `complete`; `partial` when any image is not acceptably
measured or tool versions mismatch; `failed` when no image produced usable data or the DBs changed
mid-run. Incomplete runs are labelled, never rounded up.

**Reduction** = `((baseline - candidate) / baseline) * 100`, `null` when either side is not measured or
the baseline is `0`, and **negative** (kept as is) when the hardened image is worse.

## Limitations

- Scanners only see what package metadata declares. Hardened images deliberately **keep** the dpkg status
  / rpmdb even in micro, so packages whose binaries were removed (shells, apt, perl-base) are still
  inventoried and still reported as vulnerable. That keeps the images scannable but means raw CVE counts
  for micro and full are typically identical and overstate micro's exposure.
- Results depend on each distribution's security data and backport practice (Debian/Ubuntu trackers
  list many unfixed `not_fixed`/`wont_fix` entries; RHEL-family errata feeds mostly list fixed
  advisories), on vendor severity choices, and on database freshness. Cross-distribution comparisons of
  raw counts are not meaningful; compare variants within one target.
- Scanners disagree (different feeds, matching and severity sources); neither is ground truth.
- Grype zero for a detected distro whose namespace is missing from its database cannot be told apart from
  a genuine zero from the report alone.
- Upstream tags move: each run pins digests, so results across runs compare different images.
- Image age differs between upstream and hardened images (see Age above).
- Root-lock and user resolution need `/etc/shadow` / `/etc/passwd`; images without them report `null`.
- Provenance and in-index attestations are presence checks, not verification.
- Static inspection sees the declared filesystem only; it does not measure runtime behaviour, kernel
  surface, or vulnerabilities in code without package metadata (e.g. statically linked binaries are
  only as visible as syft's binary classifiers make them).

## Evidence and retention

Each run writes `benchmarks/results/<run_id>/` (git-ignored locally):

```
metadata.json   latest.json   latest.csv   summary.md   config/{syft,grype-raw,trivy}.yaml
images/<distro>-<version>/<arch>/<variant>/result.json   (full detail incl. every finding)
images/<distro>-<version>/<arch>/<variant>/raw/
  resolve.json  syft.json (contents redacted)  grype.json  grype-policy.json  trivy.json
  index-manifest.json  attestation-manifests.json  signature-verification.json  attestation-verification.json
```

`result.json` records a sha256 for every raw file. `latest.json` is the schema-validated summary
(findings lists stripped; they stay in each `result.json`). In CI, raw evidence is kept as
workflow artifacts for 30 days, and complete runs are published to the `benchmark-data` branch (latest run +
a bounded history), so the dataset outlives artifact expiry ([BENCHMARKS.md](BENCHMARKS.md#data-retention)).
