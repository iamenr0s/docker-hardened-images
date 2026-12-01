# Engineering evidence index

Points at the evidence behind each benchmark-platform claim; it does not duplicate large files.
Labels: **verified** (checked by an executed command, output retained), **unverified** (assumption),
**pending**, **not supported**, **limitation**. Progress: [IMPLEMENTATION-CHECKLIST.md](IMPLEMENTATION-CHECKLIST.md).
Method: [METHODOLOGY.md](METHODOLOGY.md). Phase 5 audit, findings and verdict:
[RELEASE-READINESS.md](RELEASE-READINESS.md).

## Phase 1 - benchmark framework (2026-11-30)

**Storage.** Phase 1 runs were executed locally. Their evidence lives in the git-ignored
`benchmarks/results/<run_id>/` of the maintainer's working copy and is **not** published. CI artifacts and
durable history arrive in Phase 2. The sha256 values below identify the files exactly.

### Runs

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

### Image digests benchmarked (amd64)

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

### Verified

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

### Findings about the published images (from this benchmark)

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

### Pending or not verified
- **pending**: the remaining 15 matrix targets (refs verified, see Phase 2), CI execution, charts and dashboard.

## Phase 2 - benchmark automation (2026-11-30)

Workflow `.github/workflows/benchmark.yml`, tool installer `.github/actions/bench-tools/action.yml`,
CI subcommands `plan` / `prepare-db` / `merge` / `publish` in `bench.py`. Operations: [BENCHMARKS.md](BENCHMARKS.md).
**Not yet executed on GitHub**: that needs a push and merge to `main`, which has not been approved.

### Local workflow replay `20261130T223119Z`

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

### Verified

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

### Limitations and not verified
- **pending**: first GitHub Actions run (instructions in BENCHMARKS.md); runner-side timings are estimates.
- **unverified**: whether GitHub-hosted runners share IPs closely enough to hit the Docker Hub limit.
- **pre-existing, not changed**: actionlint (shellcheck SC2129, style) on `release.yml` "Compute tags",
  present on `main`; the new `pr.yml` actionlint step therefore lints `benchmark.yml` only.

## Phase 3 - reporting and dashboard (2026-11-30)

**Nothing has been published or deployed.** The `benchmark-data` branch does not exist yet and
GitHub Pages is not enabled. All results below are local.

### Data used

| Source | Use | Label |
|---|---|---|
| `site/tests/make_fixture_sites.py` | automated tests only | SYNTHETIC: every site carries a "SYNTHETIC test fixture" banner |
| local runs `20261130T151707Z`, `20261130T164949Z`, `20261130T223119Z` (published with `--allow-narrow-selection` into a scratch data directory) | local preview and screenshots | real measurements, banner "Local preview ... unpublished local benchmark runs" |
| `20261130T153712Z` | **excluded** | superseded (Fedora trivy false zeros, see Phase 1) |

Real coverage in that preview: Debian 12 (amd64 ×3 runs, arm64 ×1), Ubuntu 24.04, Fedora 44 and
AlmaLinux 9 (amd64, 1 run each). The other 15 maintained versions have no measurements yet.

### Verified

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

### Not verified / limitations
- **pending**: a GitHub Pages deployment and the `pr.yml` browser-test step on a GitHub runner
  (uses the runner's `google-chrome` with Node 22).
- **limitation**: accessibility is checked by targeted probes and contrast computation, not by a full
  audit tool (no axe/Lighthouse available offline here).
- **limitation**: PNG exports are not produced (SVG only, Phase 0 decision).

## Phase 4 - architecture, security demonstrations, reproducibility (2026-11-30 / 2026-12-01)

Nothing was pushed or deployed. Transcripts referenced below are committed unedited in
[`evidence/phase4/`](evidence/phase4/) (they contain no secrets or local paths).

### Architecture diagrams

17 Mermaid diagrams in [ARCHITECTURE.md](ARCHITECTURE.md), derived from the workflow, Dockerfile and
script sources named in its table, with trust boundaries, 🔒 controls and dashed failure paths. The
editable sources are extracted to `docs/architecture/NN-*.mmd` (`extract.py`).
**Not rendered**: SVG/PNG export (`docs/architecture/render.sh`, mermaid-cli 12.2.0) was blocked in
this environment (it downloads mermaid-cli and runs Chromium without its sandbox), so the diagrams have
not been visually checked; they rely on GitHub's Mermaid rendering.

### Benchmark results (real, from the local runs indexed in Phases 1-2)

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

### Verification outputs (published images, read-only)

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

### Runtime demonstration

`examples/hardened-runtime/test.sh` (podman 5.7.0, rootless): Go 1.27 binary built with cgo on
`golang:1.27-bookworm@sha256:ce59b414…bd34`, running on `debian-hardened:12-micro@sha256:ffc14911…6832`
with `--read-only --cap-drop=ALL --security-opt=no-new-privileges --user 65532:65532`, tmpfs `/tmp`,
memory and PID limits. 14/14 checks passed (`runtime-test.txt`): uid/gid 65532, CapEff and CapBnd 0,
NoNewPrivs 1, root not writable, /tmp writable, **148 CA certificates** loaded, **glibc 2.36** linked,
no shell, `exec /bin/sh` impossible, exec probe works, and an ephemeral debug container (hardened
`12-full`, same restrictions) sharing the PID namespace can read the app's `/proc/1/status`.

### Reproducibility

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

### Engineering decisions

- Demonstrations read the registry with crane/syft and never execute image content; only the example
  app is run, under the most restrictive configuration that still works.
- Verification pins the exact signing identity plus workflow repository and ref, and requires the
  `cosign/sign/v1` bundle explicitly.
- The example uses cgo deliberately, so a missing or incompatible libc fails loudly.
- Shell-less troubleshooting uses an ephemeral sidecar built from the hardened full image; nothing is
  added to the micro image.
- Reproducibility builds pin the bootstrap image by digest and use `--no-cache`; the comparison is
  level-by-level so "same packages" is never mistaken for "same image".

### Technical challenges

- Rootless podman cannot run debootstrap (`mknod` in a user namespace); rootful podman also lacks
  `CAP_MKNOD` by default and its bridge network had no DNS here. Builds therefore used
  `ENGINE="sudo podman"`, `--cap-add MKNOD`, `--network host` (failed attempts kept in
  `~/.cache/dhi-benchmark/repro-debian12-micro-*-failed`).
- Quay had already garbage-collected the older untagged manifest; Docker Hub still served it.
- cosign v3 `verify -o json` returns no certificate fields and also counts the attestation bundle.

### Compatibility trade-offs

- Builder and runtime must share the glibc line (bookworm 2.36 here) for cgo binaries; static Go
  binaries avoid that dependency.
- `--read-only` needs a writable tmpfs for anything that writes temporary files.
- The micro image's own default user is 65532; images built FROM it must keep `USER 65532:65532`
  (repeated in the example Dockerfile) and own any writable paths accordingly.

### Known limitations

- Diagrams not rendered to SVG/PNG here (see above).
- Reproducibility measured for Debian 12 micro amd64 only; Ubuntu not measured; RPM family not
  reproducible by design.
- grype/trivy numbers depend on the DB snapshot of the day; the demonstration counts are from the
  2026-11-30 DBs.
- Runtime example tested with podman only (Docker untested here).

