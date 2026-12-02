# Engineering evidence index

Consolidated technical evidence for independent review of this repository: the hardened image
build and release system and the benchmark platform built on top of it. This index points at
evidence; it does not repeat large files. Compiled 2026-12-02 at `main` = `d050afd`.

**Labels.** Every claim carries one of:

| Label | Meaning |
|---|---|
| **VERIFIED** | checked by an executed command or a reviewed GitHub run; the output is retained at the location given |
| **ASSUMPTION** | believed true, not checked by a command |
| **PENDING** | planned or scheduled, not yet observed |
| **PROPOSAL** | a future improvement; not implemented |
| **LIMITATION** | a known, documented restriction |
| **OPEN QUESTION** | needs the maintainer's input ([section 36](#36-open-questions-for-the-maintainer)) |

## Handover summary

| You need | Go to |
|---|---|
| The benchmark numbers that are published, with digests, dates and run references | [section 13](#13-actual-benchmark-results), dataset [`evidence/handover/run-20261202T003803Z/`](evidence/handover/run-20261202T003803Z/) |
| Proof those numbers match raw scanner output | [section 19](#19-data-integrity-and-independent-recalculation): 424 checks, 0 mismatches |
| Signature, SBOM attestation and provenance checks of the benchmarked images | [sections 15-17](#15-signature-verification-results), transcripts [`evidence/handover/verify/`](evidence/handover/verify/) |
| How it is built, released, gated and monitored | [ARCHITECTURE.md](ARCHITECTURE.md) (17 diagrams), sections 2, 6-11 |
| How the benchmark measures | [METHODOLOGY.md](METHODOLOGY.md), [BENCHMARKS.md](BENCHMARKS.md) |
| Audit findings and the release verdict | [RELEASE-READINESS.md](RELEASE-READINESS.md) (verdict GO) |
| What was deployed and where | [DEPLOYMENT-REPORT.md](DEPLOYMENT-REPORT.md), dashboard <https://iamenr0s.github.io/docker-hardened-images/> |
| Reproducibility study | [REPRODUCIBILITY.md](REPRODUCIBILITY.md), [`evidence/phase4/repro-*.txt`](evidence/phase4/) |
| Runtime and verification walkthroughs | [SECURITY-DEMOS.md](SECURITY-DEMOS.md), [`examples/`](../examples/) |
| What is not verified, and what needs a decision | sections [29](#29-known-limitations), [35](#35-evidence-inconsistencies-found-and-corrected), [36](#36-open-questions-for-the-maintainer) |
| A portable copy of all of the above | [section 37](#37-evidence-bundle) |

## Contents

1. [Durable sources and expiring artifacts](#1-durable-sources-and-expiring-artifacts) · 2. [Project architecture](#2-project-architecture) · 3. [Original problem](#3-original-problem-addressed) · 4. [Verified capabilities](#4-verified-technical-capabilities) · 5. [Distributions and architectures](#5-supported-distributions-and-architectures) · 6. [Root filesystem construction](#6-root-filesystem-construction-methodology) · 7. [Full vs micro](#7-full-and-micro-image-differences) · 8. [Hardening controls](#8-security-hardening-controls) · 9. [Build and release](#9-build-and-release-architecture) · 10. [Vulnerability management](#10-automated-vulnerability-management) · 11. [Supply chain](#11-software-supply-chain-security-architecture) · 12. [Benchmark methodology](#12-benchmark-methodology) · 13. [Benchmark results](#13-actual-benchmark-results) · 14. [Runtime hardening validation](#14-runtime-hardening-validation) · 15. [Signatures](#15-signature-verification-results) · 16. [SBOM](#16-sbom-verification-results) · 17. [Provenance](#17-provenance-verification-results) · 18. [Reproducibility](#18-reproducibility-validation-results) · 19. [Data integrity](#19-data-integrity-and-independent-recalculation) · 20. [Diagrams](#20-architecture-diagrams) · 21. [Charts](#21-generated-benchmark-charts) · 22. [Examples](#22-practical-application-examples) · 23. [Terminal outputs](#23-actual-terminal-command-outputs) · 24. [Decisions](#24-important-engineering-decisions-and-rationale) · 25. [Challenges](#25-technical-challenges-encountered) · 26. [Alternatives](#26-alternative-approaches-considered) · 27. [Compatibility](#27-compatibility-trade-offs) · 28. [Operational cost](#operational-cost-considerations) · 29. [Limitations](#29-known-limitations) · 30. [Future improvements](#30-future-engineering-improvements) · 31. [Commits](#31-relevant-commit-shas) · 32. [Pull requests](#32-relevant-pull-requests) · 33. [Actions runs](#33-github-actions-execution-references) · 34. [Dashboard](#34-public-dashboard) · 35. [Inconsistencies corrected](#35-evidence-inconsistencies-found-and-corrected) · 36. [Open questions](#36-open-questions-for-the-maintainer) · 37. [Bundle](#37-evidence-bundle) · [Appendix A: phase log](#appendix-a-phase-log-as-recorded)

## 1. Durable sources and expiring artifacts

| Evidence | Location | Durability |
|---|---|---|
| Source, workflows, policies, tests | this repository, `main` | durable (git) |
| Evidence files committed with the docs | [`docs/evidence/`](evidence/) (phase4, phase5, phase5-reaudit, deployment, handover) | durable (git) |
| Published benchmark data | branch `benchmark-data`, commit `0041ce6` (`latest/`, `history/runs.jsonl`) | durable, but `latest/` is **overwritten by every weekly run**; history keeps 52 rows. A byte-identical copy of run `20261202T003803Z` is committed under [`evidence/handover/run-20261202T003803Z/`](evidence/handover/run-20261202T003803Z/) |
| Dashboard | <https://iamenr0s.github.io/docker-hardened-images/> | live; content changes weekly |
| Raw scanner evidence of the published run | artifacts `bench-shard-*` of run [46780491664](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46780491664) (8 zips of 1.2-3.8 MB, 228 MB unpacked) | **expires 2027-01-01**. sha256 of all 358 files committed: [`raw-evidence.sha256`](evidence/handover/run-20261202T003803Z/raw-evidence.sha256) |
| Report artifact (per-image `result.json` with every finding, charts) | artifact `benchmark-report` of run 46780491664 | **expires 2027-03-02**; summaries and charts committed in the handover copy |
| Plan / DB identity | artifact `bench-plan` (expires 2027-03-02); copy: [`plan.json`](evidence/handover/run-20261202T003803Z/plan.json) | committed copy durable |
| Scanner DB bundle (1.6 GB) | artifact `bench-db` | **expires 2026-12-03** by design; its identity (sha256, build time) is in `latest.json` → `run.databases` |
| Local audit runs `audit-full2`, `audit-p5b`, Phase 1-2 runs | git-ignored `benchmarks/results/` on the maintainer's machine | **not published**; summaries and sha256 manifests committed in `docs/evidence/phase5*/` |
| GitHub Actions run pages and logs | github.com | subject to GitHub's log retention (ASSUMPTION: the default 90 days). Run 46773583732 already returns HTTP 404 ([section 35](#35-evidence-inconsistencies-found-and-corrected)) |
| Registry images by digest | quay.io, docker.io | ASSUMPTION: kept while tagged; Quay had already garbage-collected an older untagged hardened manifest during Phase 4, so old digests can disappear |

## 2. Project architecture

**VERIFIED** (diagrams derived from the code they name; all 17 render with mermaid-cli 12.2.0,
[RELEASE-READINESS.md §2, §8](RELEASE-READINESS.md#2-final-architecture)).

- **Images**: per distribution a shared multi-stage `images/<distro>/Dockerfile` with targets
  `full` and `micro`; per version an `env` file. A bootstrap stage builds a root filesystem with
  `images/common/build-rootfs-{deb,rpm}.sh`, `images/common/hardening.sh` hardens it, and only that
  rootfs is copied into `FROM scratch` (e.g. `images/debian/Dockerfile:44-65`).
- **Pipelines** (`.github/workflows/`): `pr.yml` (lint, build, structure tests, SBOM, CVE gate, dockle,
  benchmark tests), `release.yml` (gate → multi-arch build → push to Docker Hub + Quay → SBOM → cosign
  sign/attest/verify), `nightly.yml` (daily rebuild/re-sign), `update-snapshot.yml` (daily Debian
  snapshot bump PR), `rescan.yml` (6-hourly rescan, opens issues), `autoheal.yml` (PR on nightly
  failure), `benchmark.yml` + `pages.yml` (weekly benchmark and dashboard), `quay-pulls-badge.yml`,
  `renovate-auto-approve.yml`.
- **Benchmark platform**: `benchmarks/bench.py` (orchestration), `metrics.py` (parsing of untrusted
  scanner output), `report.py` (aggregation, schema), `charts.py` (stdlib SVG); `site/` static
  dashboard. Read-only towards registries; never gates a release.
- Diagram 1 (overall system) and the rest: [ARCHITECTURE.md](ARCHITECTURE.md).

## 3. Original problem addressed

From the project's own README (the maintainer's stated goal, not an independent finding): provide
"minimal, hardened container base images built from scratch, targeting zero fixable High/Critical
CVEs through aggressive minimisation, reproducible pinned builds, and a fully automated patch
pipeline", multi-arch, signed, with attested SBOMs, on Docker Hub and Quay. The benchmark platform
(PR #292) was added to measure those images against the official images of the same distribution
release instead of asserting the benefit.

- The README's earlier headline "near-zero CVEs" was contradicted by the project's own benchmark and
  corrected to "zero fixable High/Critical CVEs" (finding M1, PR #308).
- **OPEN QUESTION Q1**: the original motivation, intended users and support commitment are not
  recorded in the repository and are not inferred here.

## 4. Verified technical capabilities

| Capability | Implementation | Evidence | Label |
|---|---|---|---|
| Hardened full + micro images for 19 versions of 8 distributions, amd64 + arm64 | `images/`, `release.yml` matrix | catalog in README; benchmarked subset verified in section 13 | VERIFIED for 4 benchmarked targets; ASSUMPTION for the other 15 versions (built by CI, not benchmarked) |
| Fixable High/Critical gate before push | `scripts/scan.sh:14-22`, `policies/grype.yaml:3-4`, `policies/trivy.yaml` | 0 fixable High/Critical in all 16 hardened image slots of run `20261202T003803Z` (grype and trivy) | VERIFIED |
| Zero setuid/setgid, locked root, no network tools; micro: no shell, no package manager, uid 65532 | `images/common/hardening.sh:13-89`, `tests/<distro>/{full,micro}.yaml` | benchmark static inspection (section 14); runtime test 14/14 | VERIFIED |
| Keyless cosign signatures with exact release identity | `scripts/sign.sh:20`, `release.yml:43-45` | section 15 | VERIFIED |
| SPDX SBOM attestation on the index digest | `scripts/sign.sh:21` | section 16 | VERIFIED |
| SLSA v1 provenance in the image index | `release.yml:250` (`provenance: mode=max`) | section 17 | VERIFIED presence; not separately signed |
| Package-level reproducibility (Debian 12 micro) | snapshot pin, `build-rootfs-deb.sh` | section 18 | VERIFIED (Debian 12 micro amd64 only) |
| Weekly benchmark on one DB snapshot, history, dashboard | `benchmark.yml`, `bench.py`, `pages.yml`, `site/` | runs 46780491664 + 46782101949; live site | VERIFIED |
| Benchmark numbers traceable to raw output | `result.json` sha256 per raw file | section 19 | VERIFIED |

## 5. Supported distributions and architectures

| Distro | Versions | Family | Snapshot pin | Benchmarked (enabled matrix) |
|---|---|---|---|---|
| Debian | 12, 13 | deb (debootstrap) | yes, `SNAPSHOT=20261130T000000Z` (`images/debian/*/env`) | 12 |
| Ubuntu | 22.04, 24.04, 26.04 | deb (debootstrap) | **no**: `SNAPSHOT=` empty, live mirrors (`images/ubuntu/*/env`, #13) | 24.04 |
| Fedora | 42, 43, 44 | rpm (`dnf --installroot`) | no (no public timestamp mirror) | 44 |
| AlmaLinux | 8, 9, 10 | rpm | no | 9 |
| RockyLinux | 8, 9, 10 | rpm | no | - |
| CentOS Stream | 9, 10 | rpm | no | - |
| Oracle Linux | 8, 9 | rpm | no | - |
| Amazon Linux | 2023 | rpm | no | - |

- 19 versions × {full, micro} × {linux/amd64, linux/arm64}. Ubuntu builds its arm64 leg on native
  arm runners (QEMU `ldconfig` segfaults, #26); other arm64 legs use QEMU binfmt pinned to 10.1.3 (#117).
- Benchmark refs for all 19 versions resolve on both architectures (73/73 each, Phase 1-2,
  Appendix A); only 4 targets are enabled weekly. **OPEN QUESTION Q2**: enable the remaining 15
  (cost estimate in [BENCHMARKS.md](BENCHMARKS.md#costs-and-limits)).

## 6. Root filesystem construction methodology

**VERIFIED** by code reading and by the published images' contents (section 14). Diagram 2.

- **deb family** (`images/common/build-rootfs-deb.sh`): `debootstrap --variant=minbase` run inside
  the official `<distro>:<suite>-slim` bootstrap image (`images/debian/Dockerfile:14`), retried 3× on
  snapshot.debian.org errors (#224); dpkg `path-exclude` filters drop docs, man pages, info, locales
  and lintian data (lines 89-95); sources resolve through snapshot.debian.org when `SNAPSHOT` is set;
  mtimes and `SOURCE_DATE_EPOCH` clamped to the snapshot; then `apt-get upgrade` inside the rootfs.
- **rpm family** (`images/common/build-rootfs-rpm.sh`): `dnf --installroot` with
  `install_weak_deps=False` and `tsflags=nodocs` (lines 59-63), repository config pinned for the
  installroot, `dnf upgrade` before sealing, `dnf clean all`.
- Hardening (`hardening.sh`) runs on the rootfs; the result is copied into `FROM scratch`, so no
  bootstrap tooling reaches the published image (diagram 3).

## 7. Full and micro image differences

| | micro (default tag) | full |
|---|---|---|
| Shell | removed | bash/sh present |
| Package manager | binaries removed; package DB **kept** for scanners | present |
| Default user | `65532:65532` | root (build-stage use) |
| setuid/setgid | 0 | 0 |
| Network tools (`curl wget nc netcat telnet`) | removed | removed |

Implementation: `images/common/hardening.sh:23-89`. VERIFIED on the 16 benchmarked hardened image
slots (section 14). Consequence (LIMITATION): micro and full have the **same raw CVE counts** because
the package metadata of removed packages is kept ([METHODOLOGY.md](METHODOLOGY.md#limitations)); on
AlmaLinux 9, micro (51.3 MB) is larger than `almalinux:9-minimal` (36.2 MB).

## 8. Security hardening controls

| Control | Implementation | Verification | Label |
|---|---|---|---|
| `FROM scratch`, only hardened rootfs copied | `images/*/Dockerfile` (`FROM scratch AS full/micro`) | diagram 3; one layer per hardened image (`layer_count`, `latest.json`) | VERIFIED |
| setuid/setgid bits stripped | `hardening.sh:13` | `setuid_count`/`setgid_count` = 0 for 16/16 hardened slots (run `20261202T003803Z`); structure tests | VERIFIED |
| Network tools removed | `hardening.sh:16-18` | `network_tools` empty for 16/16 hardened slots | VERIFIED |
| Root account locked | `hardening.sh:21` | `root_locked: true` for 16/16 hardened slots | VERIFIED |
| micro: no shells, package managers, login tools, perl (deb) | `hardening.sh:23-89` | `shells`/`package_managers` empty on 8/8 micro slots; `verify-*-micro-amd64.txt` step 3 | VERIFIED |
| micro: Fedora `dnf5` removed | `hardening.sh:69` (#291) | Phase 4 transcript and [`verify-fedora-hardened-44-micro-amd64.txt`](evidence/handover/verify/verify-fedora-hardened-44-micro-amd64.txt) | VERIFIED |
| micro: non-root user `65532:65532` | `images/*/Dockerfile` `USER 65532:65532` | `default_user` in `latest.csv`; runtime test uid/gid 65532 | VERIFIED |
| Fixable High/Critical gate | `scripts/scan.sh`, `policies/` | section 10 | VERIFIED |
| CVE exceptions documented with reason + review date | `policies/grype.yaml` (223 entries, 201 package-scoped) | counted 2026-12-02: **186 have a review date already passed**, 37 upcoming | VERIFIED count; **OPEN QUESTION Q5** |
| Least-privilege workflows, SHA-pinned actions | all workflows; test `WorkflowPins` | actionlint/zizmor ([RELEASE-READINESS.md §8](RELEASE-READINESS.md)) | VERIFIED |
| Registry/signing credentials only in the `release` environment, `main` only | `release.yml:91`; README "CI setup" | the environment's branch policy is a repository setting, not inspected in this handover | ASSUMPTION, OPEN QUESTION Q10 |
| `rpmdb`, `rpmkeys`, `rpmsort` remain in RPM micro | only `rpm` itself is removed from the rpm package's binaries | Phase 1 listing (Appendix A) | LIMITATION, **OPEN QUESTION Q4** |

## 9. Build and release architecture

**VERIFIED** by code reading and run history; diagrams 4-6.

- `release.yml` on push to `main` (skips snapshot-bump commits and `paths-ignore` files, #27/#309)
  and `workflow_dispatch`: pre-push CVE gate on amd64 → `buildx` multi-arch build (`platforms:
  linux/amd64,linux/arm64`, `provenance: mode=max`, lines 244-250) → push to Docker Hub and Quay with
  tag fan-out (`scripts/build.sh`) → syft SBOM → `scripts/sign.sh` (sign, attest, verify, with retries,
  #136/#281/#290/#301).
- `nightly.yml` (02:17 UTC) rebuilds and re-signs; it does not compare builds.
- The hardened images measured in the published benchmark were built by release run
  [46773192291](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46773192291)
  (push of #309, 2026-12-01T23:48Z), read from their provenance (`builder`, handover transcripts).
- Release history in this period: [46644356404](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46644356404)
  at the #292 merge **failed** (tool install in 6 jobs, sign/attest in 2 Oracle Linux jobs), addressed
  by #294 and #301; the following release runs succeeded (section 33).

## 10. Automated vulnerability management

| Mechanism | Implementation | Evidence | Label |
|---|---|---|---|
| Gate: fail on fixable High/Critical (grype), cross-check trivy | `scripts/scan.sh:14-22`, `policies/grype.yaml:3-4`, `policies/trivy.yaml` | 0 fixable High/Critical in all hardened slots (section 13); handover transcripts "release gate … passes today" | VERIFIED |
| Daily snapshot bump PR (Debian) | `update-snapshot.yml` (01:00 UTC), `scripts/update-snapshot.sh` (empty pins skipped; never moves backwards, #155) | merged bump PRs, e.g. #304 (`20261130T000000Z`) | VERIFIED |
| Daily rebuild | `nightly.yml` | runs 46409825884, 46723058941 success; 46134558328, 46251583423 failed at the pre-push gate (debian 12) before the zstd snapshot bump #285 | VERIFIED |
| Autoheal PR on nightly failure | `autoheal.yml` (#179) | PRs "fix: autoheal snapshot bump" (#231, #237, #251, #289); the last 4 `autoheal.yml` runs (2026-11-23 to 11-25) **failed** | VERIFIED; cause not investigated here, OPEN QUESTION Q6 |
| 6-hourly rescan of published tags, issues on findings | `rescan.yml` | runs 46803576210, 46566602343 success | VERIFIED |
| Time-boxed CVE exceptions | `policies/grype.yaml` | 186/223 review dates passed | VERIFIED count, OPEN QUESTION Q5 |
| Ubuntu: 6 fixable **Medium** findings ship (gate is High+) | policy choice | run `20261202T003803Z`: ubuntu 24.04 hardened grype and trivy fixable = 6 | VERIFIED, by policy; OPEN QUESTION Q7 |

## 11. Software supply chain security architecture

Diagrams 10-13. Signing identity, issuer and storage format were read from a live Fulcio certificate
and the registry referrers API in Phase 0/1 (Appendix A).

| Element | Implementation | Verification | Label |
|---|---|---|---|
| SBOM SPDX + CycloneDX | `scripts/sbom.sh` (syft) | SPDX attestation verified (section 16) | VERIFIED (SPDX); CycloneDX: ASSUMPTION (generated, not attested or checked here) |
| Keyless signature, identity `https://github.com/iamenr0s/docker-hardened-images/.github/workflows/release.yml@refs/heads/main`, issuer `https://token.actions.githubusercontent.com` | `scripts/sign.sh`, `release.yml` (`id-token: write`) | section 15 | VERIFIED |
| Signature storage: Sigstore bundle v0.3 OCI referrers on the **index** digest | cosign v3 | verifying a platform digest returns "no signatures found" (Phase 1) | VERIFIED |
| `sign.sh` self-check uses an identity **regexp** (`sign.sh:28`) | - | consumers should pin the exact identity (`policies/cosign-verify.md`, `examples/verify/`) | LIMITATION |
| Tool integrity in CI | SHA-pinned installers, checksum-verified binaries, hash-pinned Python wheels, pip-audit | [RELEASE-READINESS.md §5](RELEASE-READINESS.md#5-security-and-quality-findings-this-audit) | VERIFIED |
| Dependency updates | Renovate (`renovate.json`), Dependabot (`.github/dependabot.yml`); cosign-only bumps held by a drift guard | `pr.yml` blocked a cosign-only bump (run 46704964385) | VERIFIED |

## 12. Benchmark methodology

Full text: [METHODOLOGY.md](METHODOLOGY.md); operations: [BENCHMARKS.md](BENCHMARKS.md); diagram 14.

- Compares, per distribution release and architecture: official standard image, official minimal
  image, hardened full, hardened micro. All refs are resolved to index and platform digests first.
- Same scanner versions (pins read from `release.yml`; a mismatch refuses), one DB snapshot per run
  (identity checked before and after; shards refuse a different snapshot), scanner configs isolated.
- grype raw view, grype release-policy view and trivy reported separately, never added.
  Finding = (vulnerability id, package, installed version); fixable = fix state `fixed`.
- Hardening by static inspection of syft's file catalog; nothing is extracted or executed.
- Explicit status model: `unsupported`/`unavailable`/`failed` are never drawn as zero.

## 13. Actual benchmark results

**Dataset** (VERIFIED, published): run `20261202T003803Z`, measured **2026-12-02T00:42:03Z →
00:47:38Z**, GitHub Actions run [46780491664](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46780491664)
(`workflow_dispatch`, `main` @ `05a2517`, clean tree), status `complete`, 32 slots (30 ok, 2
`unavailable`: no official Ubuntu minimal), `databases_consistent: true`, `tool_version_mismatch: false`.
Tools: syft v1.46.0, grype v0.115.0, trivy v0.72.0, cosign v3.1.5, crane v0.22.1. Grype DB v6.1.10
built 2026-12-01T06:28:10Z (`vulnerability.db` `sha256:f8eda80a…6b9f`); trivy DB v2 updated
2026-12-01T19:01:25Z (`trivy.db` `sha256:88261e88…1b7c`). Matrix `sha256:04b84069…a535`, grype policy
`sha256:dfae1ebd…502f`.

Source files (byte-identical to `benchmark-data` commit `0041ce6` and to the live site):
[`latest.json`](evidence/handover/run-20261202T003803Z/latest.json) (sha256
`8cf9be6fa3c1d367584322d0b072813e94d973ff1de6e31a7585b7678478270a`),
[`latest.csv`](evidence/handover/run-20261202T003803Z/latest.csv),
[`summary.md`](evidence/handover/run-20261202T003803Z/summary.md),
[`metadata.json`](evidence/handover/run-20261202T003803Z/metadata.json).
Every number in this section comes from those files. arm64 package and finding counts are identical
to amd64 for every image (all `grype_*`, `trivy_*`, `packages_*` columns compared).

### 13.1 Image digests (measured 2026-12-02)

| Target | Variant | Ref (tag at measurement) | Index digest | linux/amd64 digest | linux/arm64 digest | Created (UTC) |
|---|---|---|---|---|---|---|
| almalinux 9 | upstream-standard | `docker.io/library/almalinux:9` | `sha256:02df05719ef287ebd0df0a1eedb9172a00bd70703aed7b25660e426b8e0d6047` | `sha256:1a53e1f464e0c45e33fa151792506425d07daed052ede38b106a3926f1a73019` | `sha256:bdf7eb2a14ecc124e9266dce40c2dcbb6aab8da0e4ef5eaa0f99b580d63b2f38` | 2026-11-16 21:44 |
| almalinux 9 | upstream-minimal | `docker.io/library/almalinux:9-minimal` | `sha256:4af44be4e5e2a369bec919a213a7c372207f5532f33fff29634ea272ec85b46e` | `sha256:9e471b79649f4892cf7614652aefca33904523da2f2f4d34f8fdbe1c10ae43e4` | `sha256:a94dc7202b723804f3de20344c73790fabed6f9d5b9cd7fb6f83cbfe9e81dd91` | 2026-11-16 21:44 |
| almalinux 9 | hardened-full | `quay.io/iamenr0s/almalinux-hardened:9-full` | `sha256:43691a0659590e636ac824bae7185309aad2050e69d608eb3dee6ca543c45933` | `sha256:1f28166df60f5d300944cdcd0095f7ea520c29397dddbf3caa1e1c9354722830` | `sha256:b81d6fce9f1734ca353c4b0dee1acfc9ee439926469907ef7d8ee699fcf5019b` | 2026-12-01 23:49 |
| almalinux 9 | hardened-micro | `quay.io/iamenr0s/almalinux-hardened:9-micro` | `sha256:55f7f75b63dd6899ebdfd499890bddb2b66e29e0a5881ad2bf4e873f42a7327f` | `sha256:b3ea8235476230529b28917996e3b241efbac1395d0c45bb14c02d8363b6fb62` | `sha256:cb2c13b26d9378fa6f7b832f7ebe9e9ec3288924e16da618268172e5591690cb` | 2026-12-01 23:50 |
| debian 12 | upstream-standard | `docker.io/library/debian:12` | `sha256:1d04200c2ece1d4d75a2a6f8e11ebce7d86a2ae28b34bb2c9cbb3ee9f4953e75` | `sha256:bcaa875e17c4f1b71b5713e1ae5ae9ae71d1c4613ddd356fce7a6f5c27b6a82e` | `sha256:4184f9eb21de4caff3f5437c44cabdd00732da98610ea65135159cba2d9d31dc` | 2026-11-23 00:00 |
| debian 12 | upstream-minimal | `docker.io/library/debian:12-slim` | `sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e` | `sha256:311f7a192fd9a92b165a86b32fa3aae9005b11849bfb1db2d4fd784559ee464f` | `sha256:2c7d65beae867ab7d97e2dac88cd42dc17224fe1bc8e763c350bc2ce34962a1f` | 2026-11-23 00:00 |
| debian 12 | hardened-full | `quay.io/iamenr0s/debian-hardened:12-full` | `sha256:ac44f72e39ba78ddf0cca00455c0f6503dbf6aaf17d8e8f11794c3e788853e3e` | `sha256:88576483fe5248192b0af07ccd7970f7fad132e911be358489bf30e1c11cb58e` | `sha256:1953fed4f800cb5e45f54b43584bc2086eef575a3641525dd0f4b41680b1062c` | 2026-11-30 00:00 |
| debian 12 | hardened-micro | `quay.io/iamenr0s/debian-hardened:12-micro` | `sha256:a0436eefa5ef06ded437424cda9eeff91600feb360e5edcaafa63b030910ad08` | `sha256:379ab956702c501b562fba815466eacaca202a815b37eac6a682e872f577974f` | `sha256:5a07be36504fbfe5389414af9f27c4e1202224f7377b479e5e4ef9fd8108daaa` | 2026-11-30 00:00 |
| fedora 44 | upstream-standard | `docker.io/library/fedora:44` | `sha256:15da97ed9aa94dd3d92c3925eb89520f6c80e07ea7ee24cba848d1f8b6912b3e` | `sha256:b189269dfee735c54ebcd3b4e43ff2dc0d4a4b07855468970217c9df57968eb0` | `sha256:4388ba9b8c96a9c1af4026220ac17ea7a577c1352cc8855409e4615b9f1843f9` | 2026-11-02 20:43 |
| fedora 44 | upstream-minimal | `registry.fedoraproject.org/fedora-minimal:44` | `sha256:1956220f20833c1624c788204553588b0836c67b86ea0385f9e14201dbfa6852` | `sha256:1b26ff37e2dc50716f19a48be0e8b8f54abcde2d8a45bfcd96835aa79f6453ca` | `sha256:245272f879e94c1c9cca475b67082cb9adb735cff294af2214c78c4e4e980ea5` | 2026-12-01 05:48 |
| fedora 44 | hardened-full | `quay.io/iamenr0s/fedora-hardened:44-full` | `sha256:d2b4400fc90cd3d3c1e8cedcfafd711e4a8b8a27f472a27ffcf69dc4efcee18a` | `sha256:525d2a61ca761a59b3655ace1d80778aa80ddae37288db654db385d788d43af8` | `sha256:7a78e299f5948e6ef7788d0b4972a1d323c1e4ea826b1f378a1fc3e2a6503f17` | 2026-12-01 23:49 |
| fedora 44 | hardened-micro | `quay.io/iamenr0s/fedora-hardened:44-micro` | `sha256:7494ddfd49474312a83a079b461381f784ce7f54a173d95082cf24f6d6c99b24` | `sha256:15be85f62c249c7deac325b534deed2a14ea52ce157dbc61e9bddde851faf8aa` | `sha256:26c511c297551f3484de091d4ea155de35c495fdc607d99a198ccfce232ad57a` | 2026-12-01 23:57 |
| ubuntu 24.04 | upstream-standard | `docker.io/library/ubuntu:24.04` | `sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b` | `sha256:9a04f13b3f80ef056361e30868593b1cfd2279fe19e4081cb93a90bf56819d6a` | `sha256:cd04f18ea6639206fcecf4c148bde909cd08098e1d0569117c2af59242059558` | 2026-11-10 18:35 |
| ubuntu 24.04 | upstream-minimal | not published upstream | - | - | - | - |
| ubuntu 24.04 | hardened-full | `quay.io/iamenr0s/ubuntu-hardened:24.04-full` | `sha256:379a457ccb7689e2f0123fc1fd7d159b119e2bb5d1ebee1f405c79c28949dfd4` | `sha256:d67825f88dbafc7c405e86396b1de8101aaa104b5cdebc2f03f0b668771887e2` | `sha256:f4ec2f643d3418b38482b6d7c0a41bbbc6c931640f46be359043fecc145c2fec` | 2026-12-01 23:53 |
| ubuntu 24.04 | hardened-micro | `quay.io/iamenr0s/ubuntu-hardened:24.04-micro` | `sha256:05fd215a935a3bf9b61e27716d56124cc72443c544e0063e5f493da70a7d6830` | `sha256:337abb14954028774a89ee789fe7ba9896b9c6375db3fcc61297962d8143b129` | `sha256:105f193cd83f5b9494e23565e09cce5fd3d099bfe94263de19284fbb47db9809` | 2026-12-01 23:54 |

The hardened index digests were still the current tags at 2026-12-02T09:2xZ (`crane digest`).

### 13.2 Size, package, CVE and fixable comparisons (linux/amd64)

"a → b (x %)" = baseline → candidate, change relative to the baseline (negative = smaller/fewer),
from `latest.json` → `comparisons`. Ubuntu has no official minimal image, so its micro is compared
with the standard image only. `n/m` = not measured (trivy does not scan Fedora OS packages; the
comparison is `incomplete`).

| Target | Baseline → candidate | Size MB | Packages | grype findings | grype crit | grype high | grype fixable | trivy findings | trivy fixable | status |
|---|---|---|---|---|---|---|---|---|---|---|
| almalinux 9 | upstream-standard → hardened-full | 71.7 → 52.6 (-26.6 %) | 166 → 127 (-23.5 %) | 597 → 303 (-49.2 %) | 0 → 0 | 24 → 5 (-79.2 %) | 43 → 0 (-100.0 %) | 34 → 0 (-100.0 %) | 34 → 0 (-100.0 %) | ok |
| almalinux 9 | upstream-minimal → hardened-micro | 36.2 → 51.3 (+41.5 %) | 102 → 127 (+24.5 %) | 215 → 303 (+40.9 %) | 0 → 0 | 18 → 5 (-72.2 %) | 38 → 0 (-100.0 %) | 29 → 0 (-100.0 %) | 29 → 0 (-100.0 %) | ok |
| almalinux 9 | upstream-standard → hardened-micro | 71.7 → 51.3 (-28.4 %) | 166 → 127 (-23.5 %) | 597 → 303 (-49.2 %) | 0 → 0 | 24 → 5 (-79.2 %) | 43 → 0 (-100.0 %) | 34 → 0 (-100.0 %) | 34 → 0 (-100.0 %) | ok |
| debian 12 | upstream-standard → hardened-full | 48.5 → 32.1 (-33.9 %) | 88 → 92 (+4.5 %) | 241 → 242 (+0.4 %) | 2 → 2 (-0.0 %) | 52 → 53 (+1.9 %) | 11 → 0 (-100.0 %) | 254 → 255 (+0.4 %) | 11 → 0 (-100.0 %) | ok |
| debian 12 | upstream-minimal → hardened-micro | 28.2 → 28.8 (+2.1 %) | 88 → 92 (+4.5 %) | 241 → 242 (+0.4 %) | 2 → 2 (-0.0 %) | 52 → 53 (+1.9 %) | 11 → 0 (-100.0 %) | 254 → 255 (+0.4 %) | 11 → 0 (-100.0 %) | ok |
| debian 12 | upstream-standard → hardened-micro | 48.5 → 28.8 (-40.6 %) | 88 → 92 (+4.5 %) | 241 → 242 (+0.4 %) | 2 → 2 (-0.0 %) | 52 → 53 (+1.9 %) | 11 → 0 (-100.0 %) | 254 → 255 (+0.4 %) | 11 → 0 (-100.0 %) | ok |
| fedora 44 | upstream-standard → hardened-full | 69.8 → 38.5 (-44.9 %) | 147 → 99 (-32.6 %) | 40 → 0 (-100.0 %) | 0 → 0 | 31 → 0 (-100.0 %) | 40 → 0 (-100.0 %) | n/m → n/m | n/m → n/m | incomplete |
| fedora 44 | upstream-minimal → hardened-micro | 56.8 → 36.9 (-35.0 %) | 106 → 99 (-6.6 %) | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | n/m → n/m | n/m → n/m | incomplete |
| fedora 44 | upstream-standard → hardened-micro | 69.8 → 36.9 (-47.2 %) | 147 → 99 (-32.6 %) | 40 → 0 (-100.0 %) | 0 → 0 | 31 → 0 (-100.0 %) | 40 → 0 (-100.0 %) | n/m → n/m | n/m → n/m | incomplete |
| ubuntu 24.04 | upstream-standard → hardened-full | 29.8 → 29.8 (-0.1 %) | 92 → 94 (+2.2 %) | 90 → 98 (+8.9 %) | 0 → 0 | 0 → 0 | 12 → 6 (-50.0 %) | 50 → 45 (-10.0 %) | 12 → 6 (-50.0 %) | ok |
| ubuntu 24.04 | upstream-standard → hardened-micro | 29.8 → 26.6 (-10.9 %) | 92 → 94 (+2.2 %) | 90 → 98 (+8.9 %) | 0 → 0 | 0 → 0 | 12 → 6 (-50.0 %) | 50 → 45 (-10.0 %) | 12 → 6 (-50.0 %) | ok |

Unfavourable results are part of the data: AlmaLinux 9 micro is 41.5 % larger, has 24.5 % more
packages and 40.9 % more raw grype findings than `almalinux:9-minimal`; Debian 12 hardened has 4.5 %
more packages and 0.4 % more raw findings than upstream; Ubuntu 24.04 hardened has 8.9 % more raw
grype findings (10 % fewer trivy findings, 50 % fewer fixable). Upstream images were 0.8-29.2 days
old (all but Fedora minimal 8.9 days or more), hardened 0-2 days, so part of every CVE difference is image age (`age_days` column).

### 13.3 CVE severity and fixable breakdown (linux/amd64)

Severity columns: critical/high/medium/low/negligible/unknown (grype), critical/high/medium/low/unknown
(trivy). "Policy" = grype release-policy view (`policies/grype.yaml`, `--only-fixed`).

| Target | Variant | Compressed MB | Uncompressed MB | Pkgs | grype C/H/M/L/Neg/Unk | grype fixable | grype policy (release-gate view) | trivy C/H/M/L/Unk | trivy fixable | status |
|---|---|---|---|---|---|---|---|---|---|---|
| almalinux 9 | upstream-standard | 71.7 | 193.6 | 166 | 0/24/244/325/4/0 | 43 | 26 | 0/34/0/0/0 | 34 | ok |
| almalinux 9 | upstream-minimal | 36.2 | 94.2 | 102 | 0/18/101/96/0/0 | 38 | 21 | 0/29/0/0/0 | 29 | ok |
| almalinux 9 | hardened-full | 52.6 | 144.9 | 127 | 0/5/169/129/0/0 | 0 | 0 | 0/0/0/0/0 | 0 | ok |
| almalinux 9 | hardened-micro | 51.3 | 141.2 | 127 | 0/5/169/129/0/0 | 0 | 0 | 0/0/0/0/0 | 0 | ok |
| debian 12 | upstream-standard | 48.5 | 116.6 | 88 | 2/52/97/19/68/3 | 11 | 11 | 1/38/113/91/11 | 11 | ok |
| debian 12 | upstream-minimal | 28.2 | 74.9 | 88 | 2/52/97/19/68/3 | 11 | 11 | 1/38/113/91/11 | 11 | ok |
| debian 12 | hardened-full | 32.1 | 81.7 | 92 | 2/53/96/18/70/3 | 0 | 0 | 1/32/114/97/11 | 0 | ok |
| debian 12 | hardened-micro | 28.8 | 71.7 | 92 | 2/53/96/18/70/3 | 0 | 0 | 1/32/114/97/11 | 0 | ok |
| fedora 44 | upstream-standard | 69.8 | 185.5 | 147 | 0/31/9/0/0/0 | 40 | 40 | unsupported | - | ok |
| fedora 44 | upstream-minimal | 56.8 | 137.8 | 106 | 0/0/0/0/0/0 | 0 | 0 | unsupported | - | ok |
| fedora 44 | hardened-full | 38.5 | 90.3 | 99 | 0/0/0/0/0/0 | 0 | 0 | unsupported | - | ok |
| fedora 44 | hardened-micro | 36.9 | 86.7 | 99 | 0/0/0/0/0/0 | 0 | 0 | unsupported | - | ok |
| ubuntu 24.04 | upstream-standard | 29.8 | 78.2 | 92 | 0/0/81/7/2/0 | 12 | 12 | 0/0/45/5/0 | 12 | ok |
| ubuntu 24.04 | upstream-minimal | - | - | - | unavailable | - | - | unavailable | - | unavailable |
| ubuntu 24.04 | hardened-full | 29.8 | 78.6 | 94 | 0/0/89/7/2/0 | 6 | 6 | 0/0/40/5/0 | 6 | ok |
| ubuntu 24.04 | hardened-micro | 26.6 | 68.7 | 94 | 0/0/89/7/2/0 | 6 | 6 | 0/0/40/5/0 | 6 | ok |

**Earlier measurements** (local, same method): Phase 1 run `20261130T164949Z` (Appendix A), audit
runs `audit-full2` and `audit-p5b` ([RELEASE-READINESS.md §7](RELEASE-READINESS.md#7-actual-benchmark-results-verified),
[`evidence/phase5/`](evidence/phase5/), [`evidence/phase5-reaudit/`](evidence/phase5-reaudit/)).
Package counts were identical across runs; finding counts move with the DB snapshot and with
nightly rebuilds.

## 14. Runtime hardening validation

| Evidence | Scope | Result | Label |
|---|---|---|---|
| Benchmark static inspection, run `20261202T003803Z` (`latest.csv` columns `default_user` … `root_locked`) | 32 slots | hardened: setuid 0, setgid 0, no network tools, root locked (16/16); micro: no shells, no package managers, `65532:65532`, `runs_as_root: false` (8/8). Upstream: 3-9 setuid files, shells and package managers present | VERIFIED |
| `examples/hardened-runtime/test.sh`, podman 5.7.0 rootless, Go cgo binary on `debian-hardened:12-micro@sha256:ffc14911…6832`, `--read-only --cap-drop=ALL --security-opt=no-new-privileges --user 65532:65532` | 1 image | 14/14 (uid/gid 65532, CapEff/CapBnd 0, NoNewPrivs 1, root fs read-only, 148 CA certs, glibc 2.36, `exec /bin/sh` impossible, debug sidecar works) | VERIFIED 2026-11-30 and 2026-12-01 ([`phase4/runtime-test.txt`](evidence/phase4/runtime-test.txt), [`phase5-reaudit/runtime-test.txt`](evidence/phase5-reaudit/runtime-test.txt)) |
| Docker engine | - | not tested (podman only) | LIMITATION |
| Runtime test against the digests in 13.1 | - | not re-run in this handover | PENDING |

## 15. Signature verification results

VERIFIED on 2026-12-02 (09:18:53Z-09:27:29Z) with `examples/verify/verify-image.sh` against the 8
benchmarked hardened images (linux/amd64; tags resolved to the index digests of 13.1). Tools on the
verifying machine: cosign v3.1.6, crane 0.22.1, syft 1.57.2, grype 0.122.1, trivy 0.76.2 - newer
than the benchmark pins, so the grype/trivy counts in these transcripts are a same-day cross-check,
**not** the benchmark dataset. Signature policy: identity
`https://github.com/iamenr0s/docker-hardened-images/.github/workflows/release.yml@refs/heads/main`,
issuer `https://token.actions.githubusercontent.com`, workflow repository and ref enforced, and the
`cosign/sign/v1` bundle required explicitly.

| Transcript | Index digest | PASS / FAIL | Signature | SPDX packages | Builder run | grype today (local tools) | Release gate today |
|---|---|---|---|---|---|---|---|
| [almalinux-hardened-9-full](evidence/handover/verify/verify-almalinux-hardened-9-full-amd64.txt) | `sha256:43691a065959` | 11 / 0 | verified; other identity and other ref rejected | 128 | 46773192291 | 298 findings, 3 fixable | passes |
| [almalinux-hardened-9-micro](evidence/handover/verify/verify-almalinux-hardened-9-micro-amd64.txt) | `sha256:55f7f75b63dd` | 13 / 0 | verified; other identity and other ref rejected | 128 | 46773192291 | 298 findings, 3 fixable | passes |
| [debian-hardened-12-full](evidence/handover/verify/verify-debian-hardened-12-full-amd64.txt) | `sha256:ac44f72e39ba` | 11 / 0 | verified; other identity and other ref rejected | 93 | 46773192291 | 244 findings, 0 fixable | passes |
| [debian-hardened-12-micro](evidence/handover/verify/verify-debian-hardened-12-micro-amd64.txt) | `sha256:a0436eefa5ef` | 13 / 0 | verified; other identity and other ref rejected | 93 | 46773192291 | 244 findings, 0 fixable | passes |
| [fedora-hardened-44-full](evidence/handover/verify/verify-fedora-hardened-44-full-amd64.txt) | `sha256:d2b4400fc90c` | 11 / 0 | verified; other identity and other ref rejected | 100 | 46773192291 | 0 findings, 0 fixable | passes |
| [fedora-hardened-44-micro](evidence/handover/verify/verify-fedora-hardened-44-micro-amd64.txt) | `sha256:7494ddfd4947` | 13 / 0 | verified; other identity and other ref rejected | 100 | 46773192291 | 0 findings, 0 fixable | passes |
| [ubuntu-hardened-24.04-full](evidence/handover/verify/verify-ubuntu-hardened-24.04-full-amd64.txt) | `sha256:379a457ccb76` | 11 / 0 | verified; other identity and other ref rejected | 95 | 46773192291 | 98 findings, 6 fixable | passes |
| [ubuntu-hardened-24.04-micro](evidence/handover/verify/verify-ubuntu-hardened-24.04-micro-amd64.txt) | `sha256:05fd215a935a` | 13 / 0 | verified; other identity and other ref rejected | 95 | 46773192291 | 98 findings, 6 fixable | passes |

Total: 88 PASS, 0 FAIL ([`verify-summary.log`](evidence/handover/verify-summary.log)). With the newer
local grype and its 2026-12-02 DB, AlmaLinux 9 hardened shows 3 fixable findings that are not
High/Critical (the benchmark, grype v0.115.0 with the 2026-12-01 DB, shows 0); the release gate
passes for all 8.

- The benchmark itself verified the signature with the exact identity for all 16 hardened slots
  (`signature: verified`) and found no cosign signature on the 14 measured upstream slots
  (`not_found`), which says nothing about their security (METHODOLOGY.md).
- Earlier transcripts: [`phase4/verify-*.txt`](evidence/phase4/) (2026-11-30/12-01),
  [`phase5-reaudit/verify-*.txt`](evidence/phase5-reaudit/) (2026-12-01).

## 16. SBOM verification results

- `cosign verify-attestation --type spdxjson` with the exact identity: **VERIFIED** for the 8
  benchmarked hardened amd64 images on 2026-12-02 (step 7 of each handover transcript: predicate
  `https://spdx.dev/Document`, subject = the index digest in 13.1) and for all 16 hardened slots in
  run `20261202T003803Z` (`sbom_attestation: verified`).
- The SPDX package count exceeds syft's by one (the document also describes the image itself), e.g.
  AlmaLinux 9 full: 128 vs 127.
- CycloneDX SBOMs are generated by `scripts/sbom.sh` but are not attested and were not checked
  (ASSUMPTION that they are produced as described).

## 17. Provenance verification results

- **Presence VERIFIED**: SLSA v1 provenance (`https://slsa.dev/provenance/v1`) is an attestation
  manifest listed in the signed image index for every benchmarked hardened image (step 8 of the
  handover transcripts; `provenance: present_unverified` in the dataset).
- Builder recorded for all 8 benchmarked hardened images: release run 46773192291, attempt 1;
  resolved base images are listed with digests (e.g. `pkg:docker/almalinux@9 … 02df0571…`).
- **LIMITATION**: the provenance is not separately signed; its integrity follows only from being
  listed in the signed index. Upstream images: provenance present (unverified) on both AlmaLinux
  images and the Fedora standard image; absent on Fedora minimal, Debian and Ubuntu (`provenance`
  column in `latest.csv`).

## 18. Reproducibility validation results

[REPRODUCIBILITY.md](REPRODUCIBILITY.md), transcripts [`phase4/repro-*.txt`](evidence/phase4/),
measured 2026-11-30 and 2026-12-01, Debian 12 micro linux/amd64 only.

| Level | Result | Label |
|---|---|---|
| Package inventory (92 packages) | identical across two CI builds (runs 46424299908 vs 46479050456) and local pairs | VERIFIED |
| File contents (3,553 paths) | identical except 4 build-time files (apt/dpkg logs, ldconfig aux-cache); 5-6 against the published image (`/etc/hostname`, `/etc/shadow` day) | VERIFIED |
| File metadata | 208 mtime differences; 4 with `--rewrite-timestamp` | VERIFIED |
| Layer diff_ids, manifest and index digests | different in every pair | VERIFIED: **not bit-for-bit reproducible** |
| Ubuntu, arm64, RPM family | not measured; Ubuntu packages not pinned (empty snapshot); RPM not pinned by design | LIMITATION |
| Fixes (clamp timestamps after upgrade, drop logs, fixed hostname/shadow) | listed, not applied | PROPOSAL, **OPEN QUESTION Q3** |

## 19. Data integrity and independent recalculation

| Check | Result | Evidence | Label |
|---|---|---|---|
| Published run: recount from raw `syft.json`, `grype.json`, `trivy.json` of all 8 shard artifacts, with code independent of `benchmarks/metrics.py` | **424 checks, 0 mismatches** over 30 images (packages; grype findings, fixable, 6 severities; trivy findings, fixable, 5 severities) | [`recompute.py`](evidence/handover/run-20261202T003803Z/recompute.py), [`recompute.txt`](evidence/handover/run-20261202T003803Z/recompute.txt) (2026-12-02T09:20Z) | VERIFIED |
| Raw evidence of the published run identified | sha256 of all 358 files | [`raw-evidence.sha256`](evidence/handover/run-20261202T003803Z/raw-evidence.sha256) | VERIFIED |
| Published data = live site = handover copy | sha256 `8cf9be6f…270a` in all three | `cmp` against `origin/benchmark-data`; [`deployment/checks.txt`](evidence/deployment/checks.txt) | VERIFIED |
| Local audit runs recalculated with `jq` (7 images); report rebuild byte-identical | all equal | [RELEASE-READINESS.md §6](RELEASE-READINESS.md#6-benchmark-integrity-assessment) | VERIFIED |
| Phase 1 cross-check | 371 checks, 0 failures | Appendix A (local `crosscheck.txt`, not published) | VERIFIED, output not public |
| Hosted counts = local pinned-tool counts | equal for all 32 slots (run 46778627415) | [RELEASE-READINESS.md §8](RELEASE-READINESS.md) | VERIFIED |

## 20. Architecture diagrams

17 Mermaid diagrams in [ARCHITECTURE.md](ARCHITECTURE.md); sources in
[`architecture/NN-*.mmd`](architecture/) (extracted by `extract.py`, rendered by `render.sh`).
Trust boundaries are labelled subgraphs, 🔒 marks controls, dashed arrows are failure paths.
VERIFIED: all 17 render with mermaid-cli 12.2.0 and match the `.mmd` files (Phase 5 re-audit).
SVG/PNG exports are not committed (GitHub renders the sources).

## 21. Generated benchmark charts

43 SVG charts (generator `benchmarks/charts.py`, stdlib only, byte-identical rebuilds) for run
`20261202T003803Z`, committed in
[`evidence/handover/run-20261202T003803Z/charts/`](evidence/handover/run-20261202T003803Z/charts/)
with their Markdown report [`report.md`](evidence/handover/run-20261202T003803Z/charts/report.md):
size, packages, grype/trivy severity and fixable per architecture, and per-target trend charts (one
point so far; trends need the 2026-12-06 run, PENDING). The dashboard serves the same charts.
"Not measured" is drawn as text, never as a zero bar (test-enforced).

## 22. Practical application examples

| Example | What it shows | Evidence |
|---|---|---|
| README "Typical usage": build in `…-hardened:12-full`, copy into `…-hardened:12` (micro) | multi-stage pattern | documentation; the same pattern is exercised by the Go example |
| [`examples/hardened-runtime/`](../examples/hardened-runtime/) | Go (cgo) app on micro, read-only, no capabilities, non-root, shell-less debugging via an ephemeral sidecar | 14/14, section 14 |
| [`examples/verify/verify-image.sh`](../examples/verify/verify-image.sh) | end-to-end, read-only consumer verification (digests, config, filesystem, SBOM, scans, signature, attestation, provenance) | 8 handover transcripts and earlier ones |
| [`policies/cosign-verify.md`](../policies/cosign-verify.md) | consumer verification commands | executed as written (Phase 4) |
| `make benchmark DISTRO=debian VERSION=12` | local benchmark | Phase 1-2 runs (Appendix A) |

## 23. Actual terminal command outputs

All committed unedited; none contains secrets or credentials.

| Output | Command | Date |
|---|---|---|
| [`handover/verify/verify-*-amd64.txt`](evidence/handover/verify/) (8) | `examples/verify/verify-image.sh quay.io/iamenr0s/<image>:<tag> amd64` | 2026-12-02 |
| [`handover/verify-summary.log`](evidence/handover/verify-summary.log) | pass/fail count per image | 2026-12-02 |
| [`handover/run-20261202T003803Z/recompute.txt`](evidence/handover/run-20261202T003803Z/recompute.txt) | independent recount | 2026-12-02 |
| [`handover/hosted-runs.txt`](evidence/handover/hosted-runs.txt) | `gh` jobs and artifacts of the benchmark/pages runs | 2026-12-02 |
| [`phase5-reaudit/checks.txt`](evidence/phase5-reaudit/checks.txt) | lint, tests, browser, Lighthouse, practical checks, GitHub run ids | 2026-12-01/02 |
| [`phase5-reaudit/verify-*.txt`](evidence/phase5-reaudit/), [`runtime-test.txt`](evidence/phase5-reaudit/runtime-test.txt) | verification and runtime test | 2026-12-01 |
| [`phase5/checks.txt`](evidence/phase5/checks.txt) | first Phase 5 audit checks | 2026-12-01 |
| [`phase4/*.txt`](evidence/phase4/) | verification, runtime, reproducibility comparisons | 2026-11-30/12-01 |
| [`deployment/checks.txt`](evidence/deployment/checks.txt), [`live-dashboard-check.json`](evidence/deployment/live-dashboard-check.json) | live site checks (script `live_check.mjs`) | 2026-12-02 |

## 24. Important engineering decisions and rationale

Rationale as recorded in the source named; nothing inferred.

| Decision | Rationale (source) |
|---|---|
| Build `FROM scratch` from a bootstrapped rootfs | no inherited layers; bootstrap tooling never reaches the image (README, ARCHITECTURE §3) |
| Keep dpkg status / rpmdb (and dpkg `*.list`/`*.md5sums`/`*.conffiles`) in micro | images stay scannable; without file ownership data grype's binary classifier reports false fixable CVEs (`hardening.sh:43-50`, commits `18d8fae`, `8bf227e`) |
| Gate only on **fixable** High/Critical | unfixable findings cannot be patched; tracked, not hidden (README) |
| Debian snapshot pin, bumped daily by PR | package changes only through an auditable commit (README) |
| Ubuntu not pinned | snapshot.ubuntu.com has no ubuntu-ports; a pin breaks arm64 (#13, `images/ubuntu/*/env`) |
| Native arm runners for Ubuntu arm64 | QEMU `ldconfig` segfaults (#26, `release.yml` comment) |
| Benchmark separate from release, read-only, never gating | a data-quality signal must not block patches (BENCHMARKS.md, RELEASE-READINESS §15) |
| Static inspection only, no extraction or execution of images | removes tar path-traversal and symlink-escape risk instead of mitigating it (METHODOLOGY.md) |
| One DB snapshot per run, shards refuse others | numbers within a run are comparable (METHODOLOGY.md) |
| "Not measured" never zero | avoids false favourable results, e.g. trivy on Fedora (METHODOLOGY.md) |
| Publish only complete, broad, newer runs; history bounded at 52 | partial runs never replace data (BENCHMARKS.md) |
| stdlib SVG charts, no PNG | no rendering dependency (Phase 0 decision, IMPLEMENTATION-CHECKLIST) |
| Dashboard without dependencies, CSP `default-src 'none'`, text-only DOM | untrusted data cannot inject markup (RELEASE-READINESS §2) |
| Pages rebuild 24 h after the benchmark, stale after 9 days | observed cron delays of 8-17 h (#314, finding I3) |
| Provenance reported `present_unverified` | it is not separately signed (METHODOLOGY.md) |

## 25. Technical challenges encountered

Each from the commit history or audit records named.

- Ubuntu arm64: ubuntu-ports mirror tree (#10), no ports in snapshot.ubuntu.com (#13), QEMU segfaults
  (#22, #26), Ubuntu 26.04 arm64 needed QEMU 10.1.3 (#116, #117).
- Fedora 41+ ships `dnf5` as the real binary; removing only `dnf` left a working package manager in
  Fedora micro, undetected by the structure test (found by the benchmark, fixed in #291).
- Grype reported false fixable findings when dpkg file metadata was removed (`18d8fae`, `8bf227e`);
  RHEL point-release version schemes vs CentOS Stream/Rocky/Alma/Oracle mirrors produce many
  exceptions (#53, #93, #126, #203, #247, #276, #283).
- Transient Sigstore, Docker Hub and tool-download failures in signing and release (#136, #281,
  #290, #294, #301); snapshot.debian.org 503s (#224).
- trivy v0.72.0 silently returns no results for Fedora (recorded as `unsupported`).
- GitHub's `bash -e` defeated the `set -uo pipefail` assumption in the benchmark report step (M3), and
  a single-shard artifact layout broke merging (M2); both found by the first hosted run (#310).
- Rootless podman cannot run debootstrap; reproducibility builds needed rootful podman with
  `CAP_MKNOD` and host networking (Phase 4).
- Personal-account repositories cannot make GitHub Actions a ruleset bypass actor, so
  `benchmark-data` is append-only rather than publisher-only (DEPLOYMENT-REPORT.md).

## 26. Alternative approaches considered

Only alternatives recorded in the repository:

| Considered | Chosen | Source |
|---|---|---|
| QEMU emulation for Ubuntu arm64 | native arm runners | #26 |
| Pinning Ubuntu to snapshot.ubuntu.com | live mirrors | #13 |
| `workflow_run` trigger for the Pages build | schedule (after a zizmor finding) | Appendix A, Phase 3 |
| Rebuild Pages 2 h after the benchmark | 24 h | #314 |
| PNG chart exports | SVG only | IMPLEMENTATION-CHECKLIST |
| Extracting images to inspect them | syft file catalog, no extraction | METHODOLOGY.md |
| `public.ecr.aws/docker/library` for Docker Hub images | documented fallback, not wired in | BENCHMARKS.md |
| Third-party Dockle action | run Dockle directly | #294 |
| BuildKit `rewrite-timestamp=true` / post-upgrade clamping for reproducibility | not applied (changes the release build) | REPRODUCIBILITY.md |

## 27. Compatibility trade-offs

- micro has no shell or package manager: `RUN` steps on top of micro do not work; build in `full`,
  copy into micro (README). Debugging needs an ephemeral sidecar (SECURITY-DEMOS.md).
- micro runs as `65532:65532`; derived images must keep that user and own writable paths.
- cgo binaries need the builder's glibc line to match (bookworm 2.36 in the example); static
  binaries avoid that.
- `--read-only` needs a tmpfs for temporary files.
- full images run as root by design (build stages).
- `curl`/`wget` are removed from full images too, so build stages that need them must install them
  (ASSUMPTION about the impact: not tested).

<a id="operational-cost-considerations"></a>
## 28. Operational cost considerations

| Item | Value | Label |
|---|---|---|
| Weekly benchmark (32 slots, 8 shards, `max-parallel: 4`) | **23.1 min of job time, 10.1 min wall clock** (run 46780491664); 21.9 / 9.2 min for run 46778627415 | VERIFIED ([`hosted-runs.txt`](evidence/handover/hosted-runs.txt)) |
| Pages build + deploy | 25 s of job time (run 46782101949) | VERIFIED |
| Artifacts per weekly run | 8 shards of 1.2-3.8 MB (≈19 MB zipped), report 0.23 MB, DB 1.62 GB (kept 1 day) | VERIFIED (artifact sizes) |
| `benchmark-data` growth | ≈60 KB per run, bounded at 52 runs | ASSUMPTION (estimate, BENCHMARKS.md) until several runs exist |
| Full 19-version benchmark matrix | ≈2 h runner time, ≈45 min wall clock | ASSUMPTION (estimate, BENCHMARKS.md) |
| Billing | public repository: standard runners and artifact storage free | ASSUMPTION (GitHub's current terms) |
| Registry load | Docker Hub anonymous limit 100/h per IP; by-digest scans left the counter unchanged | VERIFIED (Phase 2) |
| Image pipeline (nightly 19 × 2 builds, 6-hourly rescans) | not measured in this handover | PENDING |

## 29. Known limitations

- Scanners see package metadata only; micro raw CVE counts equal full (by design).
- CVE differences are dominated by image age and by each distro's feed; cross-distro comparisons are
  meaningless; zero findings do not mean no vulnerabilities.
- trivy does not cover Fedora; Ubuntu has no official minimal baseline.
- Only 4 of 19 versions are benchmarked weekly.
- Provenance is presence-checked, not verified; CycloneDX SBOMs are not checked.
- Not bit-for-bit reproducible; only Debian 12 micro amd64 was measured.
- Scheduled benchmark/pages path not yet observed (first: 2026-12-06/07); trends verified by tests only (PENDING).
- No human review gate for published data; `benchmark-data` is append-only, not publisher-only.
- Raw evidence expires (section 1); local audit runs are not published.
- `main` branch protection does not require `benchmark`, nor `build-scan` for CentOS, Oracle Linux and
  Amazon Linux (DEPLOYMENT-REPORT.md).
- Pre-existing: `pr.yml` checkouts persist credentials (zizmor `artipacked`); `release.yml` SC2129;
  the dashboard's `invalid` state shows a runner path (I2).

## 30. Future engineering improvements

All **PROPOSAL** (not implemented), taken from the documents named:

- Reproducibility fixes 1-5 (REPRODUCIBILITY.md).
- Enable the remaining 15 benchmark targets (BENCHMARKS.md cost table).
- Verify provenance cryptographically instead of checking presence (METHODOLOGY.md limitation).
- Remove `rpmdb`/`rpmkeys`/`rpmsort` from RPM micro (Appendix A, needs a decision).
- Restrict `benchmark-data` pushes to the publish job if the repository moves to an organisation
  (DEPLOYMENT-REPORT.md).
- Wire the ECR mirror as the Docker Hub fallback (BENCHMARKS.md).
- Review and prune expired CVE exceptions (section 8 of this index).
- Require the `benchmark` and remaining `build-scan` checks on `main` (DEPLOYMENT-REPORT.md).

## 31. Relevant commit SHAs

| SHA | Date | What |
|---|---|---|
| `8ee41b6` | 2026-07-12 | initial commit |
| `18d8fae`, `8bf227e` | 2026-07-13 | keep dpkg file metadata for scanners |
| `dacd428` | 2026-07-16 | Ubuntu, Fedora, AlmaLinux, RockyLinux (#8) |
| `2467b4c` | 2026-07-28 | CentOS Stream, Oracle Linux, Amazon Linux (#52) |
| `a4e043c` | 2026-10-09 | autoheal (#179) |
| `577625a` | 2026-11-30 | cosign retry (#290); base of the Phase 1 runs |
| `776c2c0` | 2026-11-30 | dnf5 removed from Fedora micro (#291) |
| `6fca6df` | 2026-12-01 | benchmark platform, dashboard, first Phase 5 audit (#292) |
| `77a8eb0` | 2026-12-01 | state re-audited in Phase 5 |
| `7a1c98c` | 2026-12-01 | re-audit fixes (#308) |
| `05a2517` | 2026-12-02 | M2/M3 fix (#310); code of the published run |
| `5ba3563` | 2026-12-02 | Pages schedule (#314); deployed dashboard code |
| `d050afd` | 2026-12-02 | deployment report (#315); `main` when this index was compiled |
| `0041ce6` | 2026-12-02 | `benchmark-data`: run `20261202T003803Z` |

## 32. Relevant pull requests

`https://github.com/iamenr0s/docker-hardened-images/pull/<n>`.

- Image system: #8 (more distros), #10, #13, #22, #26 (Ubuntu arm64), #27 (no double publish), #52
  (CentOS/Oracle/Amazon), #53 (exceptions), #114 (Ubuntu 26.04), #117 (QEMU), #136, #281, #290 (signing
  retries), #155 (snapshot never backwards), #179 (autoheal), #224 (debootstrap retry), #284 (secrets
  scoping), #285 (zstd CVE bump), #291 (dnf5).
- Benchmark platform and deployment: #292, #294, #301, #305, #308, #309, #310, #311, #312, #313, #314,
  #315 (descriptions in [DEPLOYMENT-REPORT.md](DEPLOYMENT-REPORT.md#pull-requests)).
- Automated: daily snapshot bumps (e.g. #304), autoheal bumps (#231, #237, #251, #289), Renovate updates.

## 33. GitHub Actions execution references

`https://github.com/iamenr0s/docker-hardened-images/actions/runs/<id>`:

| Run | Workflow | Date | Result | Used for |
|---|---|---|---|---|
| 46424299908, 46479050456 | release | 2026-11-30 | success | reproducibility CI pair (section 18) |
| 46644356404 | release | 2026-12-01 | failure (tool install, sign) | challenge, fixed by #294/#301 |
| 46773192291 | release | 2026-12-01 | success | built the benchmarked hardened images |
| 46773583732 | benchmark | 2026-12-01 | failure → M2/M3 | **no longer retrievable (HTTP 404)** |
| 46776434985 | benchmark | 2026-12-02 | success | debian 12 amd64 on the #310 branch |
| 46778627415 | benchmark | 2026-12-02 | success | full matrix on the #310 branch |
| 46780491664 | benchmark | 2026-12-02 | success | **published run** `20261202T003803Z` |
| 46782101949, 46787463831, 46788915076 | pages | 2026-12-02 | success | dashboard deployments |
| 46704964385 | pr | 2026-12-01 | blocked a cosign-only bump | drift guard |
| 46757282500, 46757258920, 46704948309 | pr | 2026-12-01 | success | `benchmark` job on GitHub |
| 46803576210 | rescan | 2026-12-02 | success | monitoring |
| 46723058941 | nightly | 2026-12-01 | success | rebuild |

## 34. Public dashboard

<https://iamenr0s.github.io/docker-hardened-images/>, deployed by pages run 46788915076 from
`5ba3563`, showing run `20261202T003803Z`. Live checks on 2026-12-02: all assets 200, CSP served,
`latest.json` byte-identical to `benchmark-data`, Lighthouse 12.8.2 accessibility 100 and best
practices 100 on desktop and mobile, filters exercised headless with 0 console errors
([`deployment/`](evidence/deployment/)). Rebuilt Mondays 05:47 UTC; marked "stale" after 9 days.

## 35. Evidence inconsistencies found and corrected

Found while compiling this index. Documentation was corrected in the same change; no code, workflow
or build change.

| Inconsistency | Correction |
|---|---|
| README said Debian **and Ubuntu** pin a snapshot; Ubuntu ships `SNAPSHOT=` empty since #13 | README "Reproducible builds", workflow table and "Adding a distro" corrected; REPRODUCIBILITY.md scope line corrected |
| README listed `pages.yml` as "off until enabled"; it is enabled | README workflow table updated |
| ARCHITECTURE.md said the diagrams had not been rendered; the Phase 5 re-audit rendered all 17 | ARCHITECTURE.md intro updated |
| RELEASE-READINESS.md §11 said Pages runs 2 h after the benchmark; #314 made it 24 h | corrected |
| IMPLEMENTATION-CHECKLIST.md still listed the first GitHub run, publishing, Pages and the first dashboard as pending or not enabled, and the diagram exports as blocked | updated with run references |
| BENCHMARKS.md runner cost "not yet measured on GitHub" | measured value added (section 28) |
| Appendix A statements written before deployment ("not yet merged", "not yet executed on GitHub", "nothing has been published", "not rendered") | kept as the historical record; superseded by: #291 merged 2026-11-30; hosted runs (section 33); publication (sections 13, 34); rendering (section 20) |
| RELEASE-READINESS.md §6 said upstream images were 8-29 days old; `fedora-minimal:44` was 0.7 days old in that run | corrected |
| Benchmark run 46773583732 is cited by RELEASE-READINESS.md and DEPLOYMENT-REPORT.md but returns HTTP 404 | recorded here; its failure and fix are documented in RELEASE-READINESS.md M2/M3 and #310 |

## 36. Open questions for the maintainer

| # | Question |
|---|---|
| Q1 | The original motivation, intended users and support commitment of the project (not recorded; not inferred). |
| Q2 | Enable the remaining 15 versions in the weekly benchmark? |
| Q3 | Apply the reproducibility fixes (they change the release build)? |
| Q4 | Remove `rpmdb`, `rpmkeys`, `rpmsort` from RPM micro images? |
| Q5 | 186 of 223 CVE exceptions in `policies/grype.yaml` carry a review date that has passed: review, extend or prune? |
| Q6 | Why did the last four `autoheal.yml` runs (2026-11-23 to 11-25) fail, and is autoheal still relied on? |
| Q7 | Is shipping fixable Medium findings (Ubuntu 24.04 hardened: 6) intended policy, and should the README say so? |
| Q8 | Should `main` require the `benchmark` check and `build-scan` for CentOS, Oracle Linux and Amazon Linux? |
| Q9 | ~~Should the evidence bundle be attached to a GitHub release?~~ Resolved: release `evidence-20261202` (section 37). |
| Q10 | The `release` environment's branch policy and required reviewers (repository settings, not inspected here). |

## 37. Evidence bundle

The committed evidence can be packaged reproducibly from any commit that contains it. The bundle
holds no secrets, credentials, build outputs or raw scanner evidence (the raw evidence is identified
by `raw-evidence.sha256` instead):

```bash
git archive --format=tar.gz --prefix=dhi-evidence/ -o dhi-evidence.tar.gz HEAD \
  README.md SECURITY.md docs policies examples benchmarks/schemas
```

Contents: all docs (this index, ARCHITECTURE, METHODOLOGY, BENCHMARKS, REPRODUCIBILITY,
SECURITY-DEMOS, RELEASE-READINESS, DEPLOYMENT-REPORT, IMPLEMENTATION-CHECKLIST), diagram sources,
`docs/evidence/**` (transcripts, the published dataset copy, charts, manifests), policies, examples
and the results schema.

**Download:** GitHub release
[`evidence-20261202`](https://github.com/iamenr0s/docker-hardened-images/releases/tag/evidence-20261202)
(not an image release) carries `dhi-evidence-main-84f2ad7.tar.gz`, built with the command above
from `84f2ad7` (PR #317): 129 files, 263,308 bytes, sha256 in the `.sha256` asset beside it (a
document cannot hold the checksum of an archive that contains it). The archive checksum can differ
between git versions; the contents do not.
The raw evidence of the published run can be downloaded until 2027-01-01 with
`gh run download 46780491664 -p 'bench-shard-*'`, then checked from inside the download directory
with `sha256sum -c <path>/raw-evidence.sha256` (paths in the manifest start at the artifact name).

## Appendix A: phase log (as recorded)

The phase-by-phase evidence below was written during each phase and is kept unchanged as the
historical record. Statements in it that were later superseded are listed in
[section 35](#35-evidence-inconsistencies-found-and-corrected).

### Phase 1 - benchmark framework (2026-11-30)

**Storage.** Phase 1 runs were executed locally. Their evidence lives in the git-ignored
`benchmarks/results/<run_id>/` of the maintainer's working copy and is **not** published. CI artifacts and
durable history arrive in Phase 2. The sha256 values below identify the files exactly.

#### Runs

| Run | Scope | Status | Use |
|---|---|---|---|
| `20261130T151707Z` | debian 12, amd64, 4 variants | complete | first validation run (manual cross-check below) |
| `20261130T153712Z` | 4 targets, amd64, 16 images | complete | **superseded**: produced before the trivy unsupported-OS fix, so Fedora trivy counts there wrongly read 0 |
| `20261130T164949Z` | 4 targets, amd64, 16 images | **complete** (15 ok, 1 unavailable by design) | reference run for Phase 1 |

Reference run `20261130T164949Z`:
- Window 2026-11-30T16:49:49Z to 16:55:30Z (UTC). Base commit `577625a4d097ad3f679bc6da15b8b16d894be513`,
  dirty working tree (the uncommitted Phase 1 code).
- Tools: syft v1.46.0, grype v0.115.0, trivy v0.72.0, cosign v3.1.5, crane v0.22.1 (pins match, no mismatch).
- Grype DB v6.1.10 built 2026-11-30T06:29:54Z, archive `sha256:c9a56ab96bee5486a9eedb395cc92fe0e29d7487d1d07baac00d94d2daa9de3b`.
- Trivy DB v2 updated 2026-11-30T13:07:49Z, `trivy.db` `sha256:0b0ccf1e6b383f1714e95a0d707fe6629acc17ede1e5fd7900cfdf65f9823395`.
- `databases_consistent: true`: DB identity was identical before and after the run.
- Config: matrix `sha256:7644986c…`, `policies/grype.yaml` `sha256:fccb9fa2…`.
- Outputs:

  | File | sha256 |
  |---|---|
  | `latest.json` (schema-valid) | `3b423d24abdbce0f760dabfe35b9f75001525976f23695e87516e46d3ecaaa79` |
  | `latest.csv` | `caf43f0762f7da8ee87bf651c0676d2d65e0cf600350e5639325f46d641ebfaa` |
  | `summary.md` | `21847f6db8b9e730bda4f683b4ef0217ae2e2b398456b3df089c5f866a643e28` |
  | `metadata.json` | `4d4ac015c34ca996e91baedf1e673c16e3a695214e4c555f7d3763c98b019329` |

- Raw evidence: about 114 MB for 16 images; `crosscheck.txt` is in the run directory.

#### Image digests benchmarked (amd64)

| Target | Variant | Ref | Index digest | linux/amd64 digest |
|---|---|---|---|---|
| almalinux 9 | upstream-standard | `docker.io/library/almalinux:9` | `sha256:02df05719ef287ebd0df0a1eedb9172a00bd70703aed7b25660e426b8e0d6047` | `sha256:1a53e1f464e0c45e33fa151792506425d07daed052ede38b106a3926f1a73019` |
| almalinux 9 | upstream-minimal | `docker.io/library/almalinux:9-minimal` | `sha256:4af44be4e5e2a369bec919a213a7c372207f5532f33fff29634ea272ec85b46e` | `sha256:9e471b79649f4892cf7614652aefca33904523da2f2f4d34f8fdbe1c10ae43e4` |
| almalinux 9 | hardened-full | `quay.io/iamenr0s/almalinux-hardened:9-full` | `sha256:1922f284cb41a8b831eeac491e6a9b6ecb55a8d77f32a83534eb589e0e3b06e2` | `sha256:2afe43da9b1b1d6f64ab58e84502477a73cfebdab922ccd2a07978cbb06b3519` |
| almalinux 9 | hardened-micro | `quay.io/iamenr0s/almalinux-hardened:9-micro` | `sha256:0df7f0d67543efa02ed9bf857352a3eff5d07285b8f81375496243a8a94799a0` | `sha256:98b75b7d07b66ad1fa9ed170fb10d11be124bccb58c9cc9d02bffeae81ff4a78` |
| debian 12 | upstream-standard | `docker.io/library/debian:12` | `sha256:1d04200c2ece1d4d75a2a6f8e11ebce7d86a2ae28b34bb2c9cbb3ee9f4953e75` | `sha256:bcaa875e17c4f1b71b5713e1ae5ae9ae71d1c4613ddd356fce7a6f5c27b6a82e` |
| debian 12 | upstream-minimal | `docker.io/library/debian:12-slim` | `sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e` | `sha256:311f7a192fd9a92b165a86b32fa3aae9005b11849bfb1db2d4fd784559ee464f` |
| debian 12 | hardened-full | `quay.io/iamenr0s/debian-hardened:12-full` | `sha256:c4ea5347af8007a61df0f59767bb6f1e9a3f1bc49add1fbb1fb72889f1770fa7` | `sha256:d162e6a54792640a2667c68a2ccfaf490a5edb90f0c4c2611c5dbd8aec9cb34e` |
| debian 12 | hardened-micro | `quay.io/iamenr0s/debian-hardened:12-micro` | `sha256:534a6ad387e58132b81e6f54c0dbfd549d8857e6f591bac13be20540e944440f` | `sha256:414bacee85ffc4b2c8f137f5d4b55d20e775abb7d7cd7e75e92c646d9122cc58` |
| fedora 44 | upstream-standard | `docker.io/library/fedora:44` | `sha256:15da97ed9aa94dd3d92c3925eb89520f6c80e07ea7ee24cba848d1f8b6912b3e` | `sha256:b189269dfee735c54ebcd3b4e43ff2dc0d4a4b07855468970217c9df57968eb0` |
| fedora 44 | upstream-minimal | `registry.fedoraproject.org/fedora-minimal:44` | `sha256:697850cdd5753505a333fe9df8ce366d16e6a5197d62bc2551164470c7504d3f` | `sha256:5c4780012dc229738f95d6afbc228abcf85b6bfea4c6d93ba54df62fcefd958d` |
| fedora 44 | hardened-full | `quay.io/iamenr0s/fedora-hardened:44-full` | `sha256:14dfbbbbd4adff22758615ba4417806e12b4cb188a518a2497c3099d40e2257e` | `sha256:1585dd5fb53a5fac6bed64724ba436447f113ac2f5fff495734c74d7a1f24d81` |
| fedora 44 | hardened-micro | `quay.io/iamenr0s/fedora-hardened:44-micro` | `sha256:4245d35237a7293e4552679a1044a4fe171223556fa01f07c3778cbdbdd50580` | `sha256:11278bd65d9ecc0ff03ff15d6b54d0400f304f4faae088565f8a6d8fda6370c6` |
| ubuntu 24.04 | upstream-standard | `docker.io/library/ubuntu:24.04` | `sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b` | `sha256:9a04f13b3f80ef056361e30868593b1cfd2279fe19e4081cb93a90bf56819d6a` |
| ubuntu 24.04 | upstream-minimal | not published upstream | - | - |
| ubuntu 24.04 | hardened-full | `quay.io/iamenr0s/ubuntu-hardened:24.04-full` | `sha256:b45ecab4d96fced14b2a52706b98c40c72546ac9f068c37ce582e871da8f6e8d` | `sha256:7236d306a6efca1254eb137ec6e379ab9a469b73e3ac89f7c56be6c854a1975a` |
| ubuntu 24.04 | hardened-micro | `quay.io/iamenr0s/ubuntu-hardened:24.04-micro` | `sha256:38ceb5cf5ac41a33677deaca700a9d11cb41578c321f9c49d57356d713fc3355` | `sha256:bc5bc7662f251e45fcb540731db946201f6022e1a6565d385c38ba369f5d0f26` |

#### Verified

| Claim | How it was verified |
|---|---|
| Every result number matches raw scanner output and the registry | **verified**: an independent jq/crane/`tar -t` cross-check over all 15 measured images; 371 checks, 0 failures (`crosscheck.txt`) |
| Results validate against `results.schema.json` 1.0.0 | **verified**: `bench.py validate` |
| All 73 declared amd64 refs (19 versions) resolve; Ubuntu has no official minimal | **verified**: `bench.py check-refs --arch amd64` |
| Hardened signer identity is `…/.github/workflows/release.yml@refs/heads/main`, issuer `token.actions.githubusercontent.com` | **verified**: SAN read from a live Fulcio certificate; exact-identity `cosign verify` passes and a wrong identity fails with "expected SAN" |
| Signatures are Sigstore bundle v0.3 OCI referrers on the index digest | **verified**: registry referrers API; verifying the platform digest returns "no signatures found" |
| Hardened provenance is in-index SLSA v1 and unsigned | **verified**: attestation manifest predicate `https://slsa.dev/provenance/v1`; reported `present_unverified` |
| trivy v0.72.0 does not scan Fedora OS packages | **verified**: `WARN Unsupported os family="fedora"`, empty Results; recorded as `unsupported`, never 0 |
| The same DB snapshot is used for every image in a run | **verified**: DB identity recorded before and after; tests inject a mid-run change and the run is marked `failed` |
| Unit + offline integration tests pass | **verified**: 57 tests on CPython 3.14.4; also 3.12.16 with `--require-hashes` and binary wheels only |
| Lint clean | **verified**: ruff 0.17.6 check + format; shellcheck 0.11.0 on existing scripts (no new shell scripts) |

#### Findings about the published images (from this benchmark)

- **Defect: Fedora micro ships a package manager.** `/usr/bin/dnf5` is an executable regular file in
  `fedora-hardened:{42,43,44}-micro` (verified by a `crane export | tar -tv` listing).
  `images/common/hardening.sh` removes `dnf dnf-3 microdnf yum rpm` but not `dnf5` (since Fedora 41 the
  real binary; `dnf` is just a symlink to it). `tests/fedora/micro.yaml` checks only `/usr/bin/dnf`, so CI
  passed. **Fixed on branch `fix/fedora-micro-dnf5` (commit `ddadfc8`, not yet merged or released):** `dnf5` (and the dangling EL9/10 `dnf4` link) added to the
  micro removal loop. A `no dnf5` test was added to `tests/fedora/micro.yaml`.
  - Verified on a local amd64 build of Fedora 44 micro: the only filesystem difference from the
    published image is `usr/bin/dnf5`.
  - container-structure-test v1.22.1 (tar driver, file tests): 9/9 pass on the patched build, while
    `no dnf5` fails on the published image.
  - The benchmark hardening check reports `package_managers: []`.
  - Still to verify: a benchmark run against the published image after the next release.
- **Related, not changed (needs decision):** the `rpm` package's `rpmdb`, `rpmkeys` and `rpmsort` remain as
  regular files in every RPM-family micro image. They can rebuild the rpm database or import keys but cannot
  install packages.
- **Limitation: CVE counts on micro images.** Raw CVE counts are about the same for full and micro and close to
  upstream on Debian and Ubuntu, because micro keeps the package database by design (METHODOLOGY.md).

#### Pending or not verified
- **pending**: the remaining 15 matrix targets (refs verified, see Phase 2), CI execution, charts and dashboard.

### Phase 2 - benchmark automation (2026-11-30)

Workflow `.github/workflows/benchmark.yml`, tool installer `.github/actions/bench-tools/action.yml`,
CI subcommands `plan` / `prepare-db` / `merge` / `publish` in `bench.py`. Operations: [BENCHMARKS.md](BENCHMARKS.md).
**Not yet executed on GitHub**: that needs a push and merge to `main`, which has not been approved.

#### Local workflow replay `20261130T223119Z`

A script replaying the workflow's job steps in order, with the real pinned tools (kept outside the
repository, in the maintainer's session scratch space): `plan --targets=debian --version=12
--arch=all` → `prepare-db` → zstd bundle → per shard: sha256 check, unpack into a fresh cache,
`run --reuse-db --expect-db` → `merge` → `validate` → `publish` into a throwaway git worktree.
Output in `~/.cache/dhi-benchmark/e2e-debian12/` (not published).

| Step | Result |
|---|---|
| prepare | 22:31:18-22:35:05 UTC; DB bundle 1,616,357,637 bytes |
| shard `debian-amd64` | exit 0, 4/4 `ok`, 2 min 41 s |
| shard `debian-arm64` | exit 0, 4/4 `ok`, 2 min 35 s (**first real arm64 benchmark**) |
| merge | `complete`, 8/8 `ok`, both shards `reported`, `databases_consistent: true`, schema-valid |
| independent cross-check (`crosscheck.txt`, same script as Phase 1) | 200 checks, 0 failures |
| publish | one commit: `latest/` (4 files) + `history/runs.jsonl` (1 row); re-publishing the same run: no change |
| missing-shard re-merge (arm64 shard output removed) | exit 3, `partial`, 4 arm64 images `failed` with "shard produced no output ... debian-arm64", `shards` lists it `missing` |
| publish of that partial run | refused (`refusing to publish a partial run`, exit 2); data unchanged |

- Tools: syft v1.46.0, grype v0.115.0, trivy v0.72.0, cosign v3.1.5, crane v0.22.1.
- Grype DB v6.1.10 built 2026-11-30T06:29:54Z, archive `sha256:c9a56ab9…a9de3b`,
  `vulnerability.db` `sha256:548112d91d1ecf2bc20b658e5fe7901d91ef2ff65844cb44e6ce67ee59c158fe`.
- Trivy DB v2 updated 2026-11-30T18:59:40Z, `trivy.db` `sha256:aea44ceafb618f0e48fe5ec7801fe16d562cebb0062988123d03429932ecacf8`.
- Outputs (sha256): `latest.json` `e27b7a2ba1b84a0acafbe9f524d20f22bc6f1dae0ae173d3e5da891e7d90dab6`,
  `latest.csv` `1f0ad165cb22fa2f28f95e19dee2e73b39ea992c06840a503266224e6b693f11`,
  `summary.md` `cc7dbdf9ad3cbf75f4ef8e867d55512708d9ab118136b74679b3c397bfc4b0d3`,
  `prepared.json` `2f563607d2b04435bbed81fe04e69d3fb86ca5154a75c15b91b837cf914ae6ae`.
- arm64 digests: debian:12 `sha256:4184f9eb…31dc`, debian:12-slim `sha256:2c7d65be…a1f`,
  debian-hardened:12-full `sha256:336ed00b…7d0`, 12-micro `sha256:08bd4538…a87`. Same pattern as amd64:
  setuid 8 upstream vs 0 hardened; signatures `verified` (exact identity) on hardened, `not_found` upstream.
- The hardened amd64 digests differ from the Phase 1 run (nightly rebuild since then).

#### Verified

| Claim | How it was verified |
|---|---|
| All 73 declared refs resolve on arm64 too | **verified**: `bench.py check-refs --arch arm64` (Ubuntu minimal n/a by design) |
| Shards scan with the prepared DB snapshot only | **verified**: replay above; test `test_shard_refuses_a_different_db_snapshot` |
| A failed/missing shard never disappears | **verified**: missing-shard re-merge above; test `test_missing_shard_is_explicit_and_never_published` |
| Incomplete, invalid or older runs never overwrite published data | **verified**: tests `test_publish_*`; partial publish refused in the replay |
| History is bounded | **verified**: test `test_publish_keeps_newest_and_bounds_history` (`--keep`) |
| Workflow inputs are validated, never interpolated into shell | **verified**: test `test_plan_validates_untrusted_inputs`; inputs only via `env:` (review) |
| Actions SHA-pinned, tool pins equal release.yml / matrix | **verified**: tests `WorkflowPins` |
| Lint | **verified**: actionlint 1.7.12 clean on `benchmark.yml` + `pr.yml`; zizmor 1.17.0 offline: 0 findings, 3 documented ignores (constant `GITHUB_PATH`/`GITHUB_ENV` writes; checkout credentials in `publish`, which uploads nothing); ruff clean; all workflow YAML parses |
| Tests | **verified**: 66 tests pass (57 Phase 1 + 9 Phase 2) on CPython 3.12.16 |
| Docker Hub anonymous limit | **verified**: registry headers `ratelimit-limit: 100;w=3600` (per IP, per hour); remaining count unchanged by 4 by-digest image scans |

#### Limitations and not verified
- **pending**: first GitHub Actions run (instructions in BENCHMARKS.md); runner-side timings are estimates.
- **unverified**: whether GitHub-hosted runners share IPs closely enough to hit the Docker Hub limit.
- **pre-existing, not changed**: actionlint (shellcheck SC2129, style) on `release.yml` "Compute tags",
  present on `main`; the new `pr.yml` actionlint step therefore lints `benchmark.yml` only.

### Phase 3 - reporting and dashboard (2026-11-30)

**Nothing has been published or deployed.** The `benchmark-data` branch does not exist yet and
GitHub Pages is not enabled. All results below are local.

#### Data used

| Source | Use | Label |
|---|---|---|
| `site/tests/make_fixture_sites.py` | automated tests only | SYNTHETIC: every site carries a "SYNTHETIC test fixture" banner |
| local runs `20261130T151707Z`, `20261130T164949Z`, `20261130T223119Z` (published with `--allow-narrow-selection` into a scratch data directory) | local preview and screenshots | real measurements, banner "Local preview ... unpublished local benchmark runs" |
| `20261130T153712Z` | **excluded** | superseded (Fedora trivy false zeros, see Phase 1) |

Real coverage in that preview: Debian 12 (amd64 ×3 runs, arm64 ×1), Ubuntu 24.04, Fedora 44 and
AlmaLinux 9 (amd64, 1 run each). The other 15 maintained versions have no measurements yet.

#### Verified

| Claim | How it was verified |
|---|---|
| Charts and report are deterministic | **verified**: test `test_deterministic` (input order reversed, byte-identical output); two `bench.py site` builds of the real preview data: `diff -r` empty (42 files) |
| Not measured is never drawn as zero | **verified**: tests `test_not_measured_is_never_drawn_as_zero`; real run `20261130T164949Z` trivy chart shows 4× `not measured (unsupported)` (Fedora) and 1× `not measured (unavailable)` (no official Ubuntu minimal) |
| Untrusted text cannot inject markup | **verified**: no HTML sinks in `app.js` (test), CSP `default-src 'none'`; SVG/Markdown escaping test; browser test renders `<img onerror>` payloads in banner, tool version, commit and shells as text with `window.__pwned` unset and no `img` element |
| Invalid or corrupted data shows no numbers | **verified**: `bench.py site` exits 1 with state `invalid` (tests); browser: invalid and corrupted-history sites show error states with all result sections hidden |
| Dashboard behaviour | **verified**: `site/tests/browser_test.mjs`, 40 checks, 0 failed (headless Chromium 1255 via DevTools protocol, `CHROME_NO_SANDBOX=1` because the local kernel blocks Chromium's sandbox): rendering, every filter, history selection, trends with change markers, stale/empty/invalid/error states, prefers-color-scheme dark + theme toggle, 375 px with no horizontal scroll, every request under the `/docker-hardened-images/<site>/` subpath, labelled controls, named SVGs, heading order, `th` scopes, text contrast >= 4.5:1 in both themes |
| Real data renders | **verified**: same harness on the real preview: ready state, no console errors, accessibility probes, no horizontal scroll at 375 px; screenshots reviewed by eye (comparison table, severity charts, trends, dark, mobile) |
| Workflows | **verified**: actionlint 1.7.12 clean (`benchmark.yml`, `pages.yml`, `pr.yml`); zizmor 1.17.0 offline: no findings (a `workflow_run` trigger was replaced by a schedule after zizmor flagged it) |
| Python tests | **verified**: 80 tests pass on CPython 3.12.16; ruff clean (`benchmarks/`, `site/tests/`) |

#### Not verified / limitations
- **pending**: a GitHub Pages deployment and the `pr.yml` browser-test step on a GitHub runner
  (uses the runner's `google-chrome` with Node 22).
- **limitation**: accessibility is checked by targeted probes and contrast computation, not by a full
  audit tool (no axe/Lighthouse available offline here).
- **limitation**: PNG exports are not produced (SVG only, Phase 0 decision).

### Phase 4 - architecture, security demonstrations, reproducibility (2026-11-30 / 2026-12-01)

Nothing was pushed or deployed. Transcripts referenced below are committed unedited in
[`evidence/phase4/`](evidence/phase4/) (they contain no secrets or local paths).

#### Architecture diagrams

17 Mermaid diagrams in [ARCHITECTURE.md](ARCHITECTURE.md), derived from the workflow, Dockerfile and
script sources named in its table, with trust boundaries, 🔒 controls and dashed failure paths. The
editable sources are extracted to `docs/architecture/NN-*.mmd` (`extract.py`).
**Not rendered**: SVG/PNG export (`docs/architecture/render.sh`, mermaid-cli 12.2.0) was blocked in
this environment (it downloads mermaid-cli and runs Chromium without its sandbox), so the diagrams have
not been visually checked; they rely on GitHub's Mermaid rendering.

#### Benchmark results (real, from the local runs indexed in Phases 1-2)

| Run | Target | Variant | Compressed MB | Packages | grype findings | grype fixable | trivy findings | setuid files | shells |
|---|---|---|---|---|---|---|---|---|---|
| 20261130T164949Z | almalinux 9 amd64 | upstream-standard | 71.7 | 166 | 583 | 34 | 34 | 8 | 2 |
| 20261130T164949Z | almalinux 9 amd64 | upstream-minimal | 36.2 | 102 | 211 | 29 | 29 | 3 | 2 |
| 20261130T164949Z | almalinux 9 amd64 | hardened-micro | 51.3 | 127 | 301 | 0 | 0 | 0 | 0 |
| 20261130T164949Z | debian 12 amd64 | upstream-minimal | 28.2 | 88 | 241 | 11 | 254 | 8 | 3 |
| 20261130T164949Z | debian 12 amd64 | hardened-micro | 28.8 | 92 | 242 | 0 | 255 | 0 | 0 |
| 20261130T164949Z | fedora 44 amd64 | upstream-minimal | 56.8 | 106 | 0 | 0 | not measured (unsupported) | 6 | 2 |
| 20261130T164949Z | fedora 44 amd64 | hardened-micro | 37.6 | 99 | 0 | 0 | not measured (unsupported) | 0 | 0 |
| 20261130T164949Z | ubuntu 24.04 amd64 | upstream-standard | 29.8 | 92 | 86 | 12 | 35 | 8 | 3 |
| 20261130T164949Z | ubuntu 24.04 amd64 | hardened-micro | 26.6 | 94 | 94 | 6 | 29 | 0 | 0 |
| 20261130T223119Z | debian 12 arm64 | upstream-minimal | 28.1 | 88 | 241 | 11 | 254 | 8 | 3 |
| 20261130T223119Z | debian 12 arm64 | hardened-micro | 28.8 | 92 | 242 | 0 | 255 | 0 | 0 |

Read without favouring either side: hardened micro removes setuid files, shells and package managers
and (except Ubuntu: 6) fixable findings, but **raw finding counts are not lower** and are higher for
AlmaLinux 9 (301 vs 211) and Ubuntu 24.04 (94 vs 86); AlmaLinux 9 micro is also larger and has more
packages than `almalinux:9-minimal`. Ubuntu has no official minimal image, so its baseline is the
standard image. Fedora's zero grype findings reflect grype's Fedora advisory coverage (syft found 99
packages); trivy does not scan Fedora OS packages at all.

#### Verification outputs (published images, read-only)

`examples/verify/verify-image.sh`, 13 checks each, all passed:

| Image | Index digest | Platform digest | Transcript |
|---|---|---|---|
| debian-hardened:12-micro linux/amd64 | `sha256:ffc14911a22dc6ab6a45acd353db94acf76c482c6c972866b108e8356e7f6832` | `sha256:a009f37a7e02db66be020630af63011fda0e141eb4b6fb918159693e75baa0ac` | `verify-debian12-micro-amd64.txt` |
| debian-hardened:12-micro linux/arm64 | same index | `sha256:08bd4538f06c3425e9fd81f6eb9ffcd262ea8aa4ee56f4c5a0cd82c76be82a87` | `verify-debian12-micro-arm64.txt` |
| fedora-hardened:44-micro linux/amd64 | see transcript | see transcript | `verify-fedora44-micro-amd64.txt` |

- Signature verified with the exact identity
  `https://github.com/iamenr0s/docker-hardened-images/.github/workflows/release.yml@refs/heads/main`,
  workflow repository and ref enforced; a different repository identity and a different workflow ref
  are rejected.
- SPDX attestation verified, subject = index digest (93 SPDX packages vs 92 syft packages: the
  document also describes the image itself).
- Provenance: SLSA v1 from BuildKit, builder `.../actions/runs/46479050456/attempts/1`, base image
  `debian:bookworm-slim@e67eeead…`; integrity bound to the signed index, not separately signed.
- **dnf5 fix confirmed on the published image**: PR #291 merged 2026-11-30T17:57:39Z; the
  `fedora-hardened:44-micro` check "no shells, package managers, login or network tools" passes.
- The commands in `policies/cosign-verify.md` and the README were executed as written: both succeed.

#### Runtime demonstration

`examples/hardened-runtime/test.sh` (podman 5.7.0, rootless): Go 1.27 binary built with cgo on
`golang:1.27-bookworm@sha256:ce59b414…bd34`, running on `debian-hardened:12-micro@sha256:ffc14911…6832`
with `--read-only --cap-drop=ALL --security-opt=no-new-privileges --user 65532:65532`, tmpfs `/tmp`,
memory and PID limits. 14/14 checks passed (`runtime-test.txt`): uid/gid 65532, CapEff and CapBnd 0,
NoNewPrivs 1, root not writable, /tmp writable, **148 CA certificates** loaded, **glibc 2.36** linked,
no shell, `exec /bin/sh` impossible, exec probe works, and an ephemeral debug container (hardened
`12-full`, same restrictions) sharing the PID namespace can read the app's `/proc/1/status`.

#### Reproducibility

Full write-up: [REPRODUCIBILITY.md](REPRODUCIBILITY.md). Debian 12 micro, linux/amd64:

| Pair | Packages | Contents | Metadata | diff_ids | Manifest | Transcript |
|---|---|---|---|---|---|---|
| CI run 46424299908 vs CI run 46479050456 (same snapshot) | same (92) | 4 files differ | 208 differ (mtime) | different | different | `repro-ci-vs-ci-debian12-micro.txt` |
| local A vs B (`--source-date-epoch`) | same | 4 files differ | 208 differ | different | different | `repro-debian12-micro.txt` |
| local A vs B (+ `--rewrite-timestamp`) | same | 4 files differ | 4 differ | different | different | `repro-debian12-micro-rewrite.txt` |
| local vs published | same | 5 files (+ `/etc/hostname`); 6 when built on another day (+ `/etc/shadow`) | 209 | different | different | both |

Conclusion supported by the evidence: package-level and (apart from four build-time files)
content-level reproducibility; **not** bit-for-bit reproducible. Causes and fixes are listed in
REPRODUCIBILITY.md; the fixes were not applied (they change the release build).

#### Engineering decisions

- Demonstrations read the registry with crane/syft and never execute image content; only the example
  app is run, under the most restrictive configuration that still works.
- Verification pins the exact signing identity plus workflow repository and ref, and requires the
  `cosign/sign/v1` bundle explicitly.
- The example uses cgo deliberately, so a missing or incompatible libc fails loudly.
- Shell-less troubleshooting uses an ephemeral sidecar built from the hardened full image; nothing is
  added to the micro image.
- Reproducibility builds pin the bootstrap image by digest and use `--no-cache`; the comparison is
  level-by-level so "same packages" is never mistaken for "same image".

#### Technical challenges

- Rootless podman cannot run debootstrap (`mknod` in a user namespace); rootful podman also lacks
  `CAP_MKNOD` by default and its bridge network had no DNS here. Builds therefore used
  `ENGINE="sudo podman"`, `--cap-add MKNOD`, `--network host` (failed attempts kept in
  `~/.cache/dhi-benchmark/repro-debian12-micro-*-failed`).
- Quay had already garbage-collected the older untagged manifest; Docker Hub still served it.
- cosign v3 `verify -o json` returns no certificate fields and also counts the attestation bundle.

#### Compatibility trade-offs

- Builder and runtime must share the glibc line (bookworm 2.36 here) for cgo binaries; static Go
  binaries avoid that dependency.
- `--read-only` needs a writable tmpfs for anything that writes temporary files.
- The micro image's own default user is 65532; images built FROM it must keep `USER 65532:65532`
  (repeated in the example Dockerfile) and own any writable paths accordingly.

#### Known limitations

- Diagrams not rendered to SVG/PNG here (see above).
- Reproducibility measured for Debian 12 micro amd64 only; Ubuntu not measured; RPM family not
  reproducible by design.
- grype/trivy numbers depend on the DB snapshot of the day; the demonstration counts are from the
  2026-11-30 DBs.
- Runtime example tested with podman only (Docker untested here).

