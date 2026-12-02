# Release readiness - benchmark platform (Phase 5 re-audit, 2026-12-01)

Independent re-audit of the benchmark platform merged in #292 (`benchmarks/`, `site/`,
`benchmark.yml`, `pages.yml`, `.github/actions/bench-tools`, `examples/`, docs) at `main` =
`77a8eb0`, including the four commits after the merge (#294, #301, #303, #305). It supersedes the
first Phase 5 audit shipped with #292 (in git history at `6fca6df`); that audit's findings M1-M3 and
L1-L7 were re-checked, their regression tests pass, and none has regressed.
Evidence: [`docs/evidence/phase5-reaudit/`](evidence/phase5-reaudit/).

Labels: **verified** = executed in this audit, output retained; **not tested** = could not be
executed here; **by design** = documented behaviour.

## 1. Executive summary

The benchmark measures what it says it measures, and its numbers are traceable to raw scanner
output. A fresh full run of the enabled matrix (32 images, both architectures) on the pinned
toolchain completed with one consistent DB snapshot. Seven images, chosen from targets the first
audit did not recompute, were recalculated independently with `jq` from raw `grype.json`,
`trivy.json` and `syft.json`; every value matched. Report generation is byte-for-byte
deterministic. No critical or high findings. One medium finding (a README security claim that
the project's own benchmark contradicts) and five low findings were fixed. None of the fixes
touches the image build, signing, release gate or CVE-exception paths.

**Verdict: GO** (updated 2026-12-02). The audit's CONDITIONAL GO depended on the first
GitHub-hosted runs. The first one exposed two CI bugs (M2, M3, fixed in #310); afterwards the full
benchmark ran green from `main`, published the first run to `benchmark-data`, and the dashboard was
reviewed and deployed (section 17).

## 2. Final architecture

Unchanged by this audit (diagrams 14-17 in [ARCHITECTURE.md](ARCHITECTURE.md)); all 17 diagrams
render with mermaid-cli 12.2.0 and match the `.mmd` sources.

- `benchmark.yml` (weekly + manual, `permissions: {}` default): `prepare` (validate inputs, download
  the DBs once, sha256 the bundle) → `scan` shards per distro × arch (`--reuse-db --expect-db`, max
  4 parallel) → `report` (merge; missing shards become explicit `failed` images; schema validation)
  → `publish` (complete broad runs only; `contents: write` in that job only; orphan `benchmark-data`
  branch; off until `BENCHMARK_PUBLISH=true`).
- `pages.yml`: builds the static dashboard from `benchmark-data` (invalid data fails the build, so the
  previous deployment stays online) → `deploy-pages`; off until `BENCHMARK_PAGES=true`.
- `bench.py` (orchestration, argv-only subprocesses), `metrics.py` (pure parsing of untrusted
  evidence), `report.py` (aggregation, schema, CSV/Markdown escaping), `charts.py` (stdlib SVG),
  `site/` (no dependencies, CSP `default-src 'none'`, text-only DOM insertion).
- Release pipeline: only `paths-ignore` entries were added to `release.yml`; benchmarks never gate a
  release and are not called by, nor call, any other workflow.

## 3. Completed features

Matrix cross-checked against `images/*/*/env` in both directions; digest-pinned scans of upstream
standard/minimal and hardened full/micro; grype raw view, grype release-policy view and trivy kept
separate; fix-state normalisation and deduplication; static runtime-hardening inspection (no image
code executed); cosign signature and SPDX attestation verification with the exact release identity;
in-index provenance presence (reported as `present_unverified`); explicit status model (not measured
is never zero); sharded CI on one DB snapshot; bounded history; SVG charts and Markdown report;
static dashboard with freshness badge; verification and runtime examples; reproducibility study.

## 4. Requirements traceability

| Requirement | Implementation | Verification (this audit) |
|---|---|---|
| Fair upstream vs hardened comparison | same distro release, same arch, digest-pinned refs | verified: 32-image run; README/dashboard wording corrected (M1, L3) |
| Immutable digests | `crane digest` index + platform; syft-read digest and config arch cross-checked | verified: real run; quay.io and docker.io digests identical (2 images checked) |
| Same scanner versions | pins read from `release.yml`; refuses on mismatch | verified: newer local tools refused; pinned run `tool_version_mismatch: false` |
| Same vulnerability DB | DB identity before/after; `--expect-db` in shards | verified: `databases_consistent: true` |
| Scanner config isolation | explicit configs; `SYFT_/GRYPE_/TRIVY_*` env stripped | verified: unit test |
| Package/CVE counting, fix status | `metrics.packages/summarize/dedupe` | verified: independent `jq` recalculation, 7 images, all metrics equal; alias edge case fixed (I1) |
| Reductions, negative values kept | `metrics.reduction` | verified: recomputed to 0.01 % (e.g. AlmaLinux minimal→micro grype -42.65 %) |
| Failed/partial/missing results explicit | status model, `merge` | verified: unit + integration tests (88) |
| Unsupported scanner coverage explicit | `trivy_os_coverage` | verified: Fedora trivy `unsupported`, comparisons `incomplete` |
| Signature/attestation policy | exact identity for hardened, `any` for upstream | verified: real run + `verify-image.sh` 13/13 ×2 |
| Historical data, stale data | `publish` (complete, newer, broad, bounded 52); freshness badge | verified: unit tests; first publish on GitHub (run 46780491664); multi-run history by tests only |
| Dashboard safety + accessibility | CSP, textContent, link allow-list, a11y | verified: 37/37 ×3; Lighthouse a11y 100 / best practices 100, 3 states × desktop/mobile |
| No regressions in build/release | `paths-ignore` only; Makefile recipes unchanged | verified: diff review; pre-existing recipes identical; `make -n` of every existing target |
| No release gating by benchmarks | separate workflow | verified: workflow review |

## 5. Security and quality findings (this audit)

No critical or high findings. All fixed items were re-tested.

| ID | Sev. | Finding | Files | Evidence | Impact | Remediation | Validation |
|---|---|---|---|---|---|---|---|
| M1 | Medium | Headline claim "near-zero CVEs" is contradicted by the project's own benchmark: hardened images have 0-303 raw grype findings, and Debian/AlmaLinux hardened have *more* raw findings than an upstream counterpart | `README.md` | `audit-p5b`: AlmaLinux hardened 303 (upstream minimal 215), Debian 242 (upstream 241), Ubuntu 98 (upstream 90) | an unsupported security claim next to a public dashboard that refutes it | **fixed**: "zero fixable High/Critical CVEs", which matches the release gate and the data | `audit-full2` and `audit-p5b`: 0 fixable High/Critical matches in all 16 hardened images, grype and trivy |
| L1 | Low | `bench-tools` installs did not retry; #294/#301 added retries to `release.yml`/`pr.yml` for the same transient GitHub download failures | `.github/actions/bench-tools/action.yml` | diff `6fca6df..77a8eb0` | each weekly run installs tools in ≥10 jobs; one transient failure makes a shard `failed` and the run `partial` (not published) | **fixed**: same `retry` wrapper; pins, installer SHAs and checksum checks unchanged | actionlint, zizmor, shellcheck of the run block, pin-drift test |
| L2 | Low | With `BENCHMARK_PUBLISH=true`, a narrow manual dispatch reaches `publish`, where `bench.py` refuses it with exit 2: a deliberate debug run turns red | `.github/workflows/benchmark.yml` | code review (`cmd_publish`) | false alarms; trains operators to ignore red runs | **fixed**: job-level condition skips narrow selections; `bench.py` refusal kept as backstop | actionlint, zizmor; not tested on GitHub |
| L3 | Low | README and dashboard said each hardened image is compared with "the official image it is built from"; hardened images are `FROM scratch` and Debian bootstraps from `-slim` | `README.md`, `site/index.html` | README's own "Built `FROM scratch`"; METHODOLOGY (L7 of the first audit) | inaccurate fairness description | **fixed**: "official standard and minimal images of the same distribution release" | browser tests 37/37 |
| L4 | Low | The four scripts added in #292 are committed `100644`; the docs tell users to run them directly, which fails with "Permission denied" (unnoticed because `core.fileMode=false` locally) | `examples/verify/verify-image.sh`, `examples/hardened-runtime/test.sh`, `benchmarks/repro.sh`, `docs/architecture/render.sh` | `git ls-files -s`; exit 126 reproduced | documented commands fail on a fresh clone | **fixed**: mode `100755` staged in the index | scripts executed as documented |
| L5 | Low | ruff is not run in CI; 2 files from #292 failed `ruff format`, and the first audit reported "ruff check + format: clean" | `site/tests/make_fixture_sites.py`, `docs/architecture/extract.py`, `pr.yml` | `ruff format --check` | style drift, inaccurate evidence | **fixed** formatting (fixture output proven identical); CI enforcement added later: `pr.yml` `lint` runs pinned, checksum-verified ruff 0.14.0 `check` + `format --check` | ruff 0.14.0 clean |
| M2 | Medium | Found by the first hosted run (46773583732, after this report was written): `download-artifact` extracts a lone matching `bench-shard-*` artifact straight into `shards/`, but `merge` looked only two levels deep, so every one-shard run merged to `failed` ("no image produced usable measurements") | `benchmarks/bench.py` (`cmd_merge`) | run 46773583732; reproduced locally from its artifacts | every narrow manual run fails; the 8-shard weekly run was unaffected | **fixed**: shard run dirs found at depth 1 or 2, shard id taken from the run-dir name + regression test | real CI artifacts merge `complete` in both layouts; re-dispatched run |
| M3 | Medium | Same run: GitHub runs `run:` steps with `bash -e`, so `set -uo pipefail` did not disable exit-on-error. A non-zero `merge` (any `partial`/`failed` run) aborted the report step before its status output, schema check, summary and `benchmark-report` upload; a `partial` shard (exit 3) failed its job instead of warning | `.github/workflows/benchmark.yml` | report step log (`shell: /usr/bin/bash -e {0}`), no `benchmark-report` artifact | incomplete runs were not reported as designed | **fixed**: `set +e` in both steps | `bash -e -c 'set +e …'`; actionlint, zizmor; re-dispatched run |
| I1 | Info | `grype_findings` built CVE aliases only from related vulnerabilities, so a CVE-id match whose related list names another CVE dropped its own id from `unique_ids` | `benchmarks/metrics.py` | 0 affected matches in all 32 real images | none observed; theoretical undercount | **fixed** (CVE id is its own alias, as for trivy) + regression test | 88 tests |
| I2 | Info | In the dashboard's `invalid` state the error text includes the builder's absolute path | `bench.py` (`load_valid_latest`) | fixture `invalid/data/index.json` | discloses a CI runner path only | not changed | - |
| I3 | Info | `pages.yml` rebuilds on a cron 2 h after the benchmark rather than on publish; a delayed run leaves the site a week behind | `pages.yml` | review | mitigated by the freshness badge | **fixed later**: observed cron delays of 8-17 h made the 2 h gap unsafe; `pages.yml` now rebuilds Monday 05:47 UTC (24 h later) and the stale threshold is 9 days | deployment review |
| I4 | Info | `bench.py site` schema-validates `latest.json` and history rows, but copies `latest.csv`, `summary.md`, `metadata.json` from `benchmark-data` unvalidated (served as static files, never rendered as HTML) | `bench.py` (`cmd_site`) | review | branch tampering could change downloadable files | restrict `benchmark-data` pushes with a ruleset (prerequisite) | - |
| I5 | Info | Pre-existing, outside this platform: `pr.yml` `lint`/`build-scan` checkouts keep credentials (zizmor `artipacked`); `release.yml` SC2129; micro keeps package metadata of removed packages (counts equal full); Ubuntu hardened ships 6 fixable Medium findings (the gate is High+ by policy) | various | zizmor, actionlint, data | none new | unchanged (existing security policy) | - |

Re-checked with no issue found: every action pinned to a full SHA (test-enforced); per-job least
privilege; workflow inputs reach shells only via env and are validated against the matrix; tool
integrity (SHA-pinned installers with checksum verification, crane sha256, hash-pinned wheels,
pip-audit clean); DB bundle sha256 passed as a job output; no `actions/cache` (no cache-poisoning
surface); archives extracted only after a hash check and only named members; refs and digests
regex-validated before reaching argv; scanner output parsed defensively (malformed → `failed`, never
0); history field validation before file names; CSV formula neutralisation; Markdown/SVG escaping;
dashboard sinks; `/etc/shadow` contents redacted from evidence; cosign identity policy exact for
hardened images; provenance described as `present_unverified`; no secrets used by the benchmark
workflows. The `pr.yml` drift guard was observed blocking a cosign-only Renovate bump on GitHub
(run 46704964385).

## 6. Benchmark integrity assessment

- **Independent recalculation (verified).** From raw evidence of run `audit-full2`, with `jq` only:
  AlmaLinux 9 amd64 upstream-standard / upstream-minimal / hardened-micro, Ubuntu 24.04 amd64
  upstream-standard / hardened-full, Fedora 44 arm64 upstream-standard and amd64 hardened-full.
  Grype findings, fixable, critical, high; trivy findings and fixable; unique packages; compressed size;
  setuid count: all equal to `latest.json`. Reductions recomputed: equal to 0.01 %.
- **Evidence integrity.** `audit-full2` raw evidence (302 files) matches its committed sha256 manifest;
  its four summary files are byte-identical to the committed copies.
- **Determinism.** `bench.py report` on `audit-p5b` reproduces `latest.json`, `latest.csv` and
  `summary.md` byte-for-byte.
- **Run-to-run interpretation.** Between `audit-full2` (02:51Z) and `audit-p5b` (22:47Z): package
  counts are identical for all 30 measured images; upstream images with unchanged digests changed
  only where the vulnerability DB changed (AlmaLinux grype +14/+4, Ubuntu grype +4, trivy +15);
  every hardened image was rebuilt (new digests). History therefore mixes DB drift and image
  changes; the dashboard marks DB changes and digest changes on trend charts.
- **Fairness.** Same distro release, same `linux/<arch>`, same scanner versions and DB snapshot for
  every image of a run. Upstream images are 0.7-29 days old (only Fedora minimal under 8 days), hardened ones under 2 days, so CVE gaps
  are largely freshness (shown beside the counts). Micro counts equal full because package metadata
  is kept (conservative for the hardened side).
- **Coverage.** trivy does not scan Fedora: recorded as `unsupported`, comparisons `incomplete`.
  Ubuntu has no official minimal image: `unavailable` by matrix declaration.
- **Unfavourable results are published**: AlmaLinux micro is 41.5 % larger and has 40.9 % more raw
  grype findings than `almalinux:9-minimal`; Debian hardened has 0.4 % more grype and trivy findings
  than upstream; Ubuntu hardened has 8.9 % more grype findings (but 10 % fewer trivy findings and
  50 % fewer fixable ones).
- **Claims.** After M1 and L3, no README, doc or dashboard text claims more than the data shows.
  The release-policy view is documented as an approximation of the gate (it scans the SBOM).

## 7. Actual benchmark results (verified)

Run `audit-p5b`: 2026-12-01T22:47:02Z → 23:05:35Z, `complete`, 32 images (30 ok, 2 `unavailable`:
no official Ubuntu minimal image), commit `77a8eb0`, `databases_consistent: true`,
`tool_version_mismatch: false`; syft v1.46.0, grype v0.115.0, trivy v0.72.0, cosign v3.1.5,
crane v0.22.1; grype DB built 2026-12-01T06:28:10Z, trivy DB 2026-12-01T19:01:25Z. Summary files and
a sha256 manifest of the 270 raw files:
[`evidence/phase5-reaudit/run-audit-p5b/`](evidence/phase5-reaudit/run-audit-p5b/)
(`latest.json` sha256 `6fcb028f3a51532a08827ed34f9e8d8434d0af628eda7413658ebf5caf272aed`).

linux/amd64 (arm64: identical package and finding counts):

| Target | Variant | Age (d) | Size MB | Pkgs | grype (fixable) | crit/high | trivy (fixable) | setuid | cosign |
|---|---|---|---|---|---|---|---|---|---|
| almalinux 9 | upstream-standard | 15.0 | 71.7 | 166 | 597 (43) | 0/24 | 34 (34) | 8 | not_found |
| | upstream-minimal | 15.0 | 36.2 | 102 | 215 (38) | 0/18 | 29 (29) | 3 | not_found |
| | hardened-full | 0.1 | 52.6 | 127 | 303 (0) | 0/5 | 0 (0) | 0 | verified |
| | hardened-micro | 0.1 | 51.3 | 127 | 303 (0) | 0/5 | 0 (0) | 0 | verified |
| debian 12 | upstream-standard | 8.9 | 48.5 | 88 | 241 (11) | 2/52 | 254 (11) | 8 | not_found |
| | upstream-minimal | 8.9 | 28.2 | 88 | 241 (11) | 2/52 | 254 (11) | 8 | not_found |
| | hardened-full | 2.0 | 32.1 | 92 | 242 (0) | 2/53 | 255 (0) | 0 | verified |
| | hardened-micro | 2.0 | 28.8 | 92 | 242 (0) | 2/53 | 255 (0) | 0 | verified |
| fedora 44 | upstream-standard | 29.1 | 69.8 | 147 | 40 (40) | 0/31 | unsupported | 9 | not_found |
| | upstream-minimal | 0.7 | 56.8 | 106 | 0 (0) | 0/0 | unsupported | 6 | not_found |
| | hardened-full | 0.1 | 38.5 | 99 | 0 (0) | 0/0 | unsupported | 0 | verified |
| | hardened-micro | 0.1 | 36.9 | 99 | 0 (0) | 0/0 | unsupported | 0 | verified |
| ubuntu 24.04 | upstream-standard | 21.2 | 29.8 | 92 | 90 (12) | 0/0 | 50 (12) | 8 | not_found |
| | upstream-minimal | - | unavailable | | | | | | |
| | hardened-full | 0.1 | 29.8 | 94 | 98 (6) | 0/0 | 45 (6) | 0 | verified |
| | hardened-micro | 0.1 | 26.6 | 94 | 98 (6) | 0/0 | 45 (6) | 0 | verified |

Consistent across all targets: hardened images have 0 setuid/setgid files, a locked root account
and no network tools; micro has no shell or package manager and runs as `65532:65532`; signature and
SPDX attestation verify with the exact release identity; 0 fixable High/Critical findings. Size,
package and raw-CVE comparisons depend on the target and include negative results. Zero findings do
not mean an image has no vulnerabilities.

## 8. Test and linting results ([`evidence/phase5-reaudit/checks.txt`](evidence/phase5-reaudit/checks.txt))

| Check | Result |
|---|---|
| `bench.py validate-matrix` | matrix ok |
| unit + offline integration tests | 88 passed on Python 3.14 and on Python 3.12 with the hash-pinned `requirements.txt` (as CI) |
| ruff 0.14.0 check + format (`benchmarks site docs/architecture`) | clean (after L5) |
| ShellCheck 0.11.0 (`pr.yml` file set + the `bench-tools` run block) | clean |
| actionlint 1.7.12, checksum-verified, **all** workflows | only pre-existing `release.yml` SC2129 |
| zizmor 1.17.0 offline (benchmark.yml, pages.yml, bench-tools) | 0 findings (3 documented ignores) |
| yamllint 1.37.1 | clean (relaxed rules listed in checks.txt) |
| pip-audit on `requirements.txt` | no known vulnerabilities |
| relative Markdown links and anchors | 24 files, 54 links, 0 broken |
| Mermaid diagrams | 17/17 render; no drift from ARCHITECTURE.md |
| dashboard browser tests (a11y probes, contrast, XSS fixture, mobile) | 37/37, three runs (Chrome for Testing 159) |
| Lighthouse 12.8.2 on ok/empty/invalid states, desktop + mobile | accessibility 100, best practices 100 (all 6) |
| practical: `verify-image.sh` debian-hardened:12-micro amd64, fedora-hardened:44-micro arm64 | 13/13 PASS each (live registry, Sigstore) |
| practical: `hardened-runtime/test.sh` (podman 5.7.0) | 14/14 PASS |
| full enabled matrix, both arches | `complete`, 32 images, 18.5 min |
| reproducibility: report rebuild; independent recalculation | byte-identical; all values equal |
| existing Makefile targets | pre-existing recipes identical; `make -n` lint/build/test/sbom/scan/push as before |
| GitHub-hosted `pr.yml` `benchmark` job | green on PR runs 46757282500, 46757258920, 46704948309 |
| GitHub-hosted `benchmark.yml` debian 12 amd64 (run 46773583732) | prepare and scan green; report **failed** → M2, M3 fixed |
| GitHub-hosted `benchmark.yml` debian 12 amd64 on the #310 branch (run 46776434985) | green; report `complete`, counts equal the local run |
| GitHub-hosted full enabled matrix on the #310 branch (run 46778627415) | green in 9 min 15 s; `complete`, 32 images; counts equal the local run for all 32 |
| GitHub-hosted full enabled matrix from `main` with `publish` (run 46780491664) | green; first commit on `benchmark-data` (section 17) |
| GitHub-hosted Pages build + deploy (run 46782101949) | green; live site verified (section 17) |

## 9. Operational cost assessment

Measured: 18.5 min for 32 images sequentially (~35 s/image), 228 MB raw evidence per full run, about
1.6 GB scanner DBs. Expected in CI (estimates, consistent with [BENCHMARKS.md](BENCHMARKS.md)): about
45 runner-minutes and 15 min wall clock per weekly run with 4 parallel shards; 8 shard artifacts
(~0.23 GB total) kept 30 days, a 1-day DB artifact, a 90-day report artifact. Registry load: a few
manifest reads per upstream image per week on Docker Hub, far below anonymous limits; hardened
images are read from quay.io. `benchmark-data` grows by about 60 KB per run, bounded at 52 runs.
Free for a public repository.

## 10. Known limitations

Scanners see package metadata only (micro counts equal full). CVE gaps are dominated by image age.
trivy does not cover Fedora. Feeds differ per distro, so cross-distro comparisons are meaningless.
Provenance is presence-checked, not verified. Upstream images are not cosign-signed, which says
nothing about their security. The policy view approximates the release gate. History mixes DB and
image changes. Raw evidence for local runs is not committed (sha256 manifests are).

## 11. Outstanding risks

- The scheduled path (weekly cron, then the Pages cron 24 h later, #314) has not fired yet; only
  dispatched runs have been observed. The first scheduled run is 2026-12-06.
- Trend charts and history handling with more than one published run are verified by tests only.
- `BENCHMARK_PAGES` was enabled before the first published run existed; it was reviewed before the
  first deployment (section 17), but future data has no human review gate beyond the validation.
- `benchmark-data` is protected only by repository write access (I4).
- Pre-existing `pr.yml` credential persistence (I5) remains, by scope decision.

## 12. Deployment prerequisites

This audit's changes reviewed and merged to `main` via a PR with green `lint`, `benchmark` and
`build-scan` jobs; `QUAY_ORG`/`DOCKERHUB_ORG` already set (verified); Pages source = GitHub Actions;
`github-pages` environment allows `main`; recommended: a ruleset restricting pushes to
`benchmark-data` to GitHub Actions.

## 13. Deployment procedure

1. Merge the audit PR.
2. `gh workflow run benchmark.yml -f targets=debian -f version=12 -f arch=amd64`; expect `prepare`,
   `scan (debian-amd64)`, `report` green and `publish` skipped.
3. `gh workflow run benchmark.yml -f targets=enabled -f arch=all`; expect 8 shards and report `complete`.
4. Set `BENCHMARK_PUBLISH=true`, re-dispatch step 3, confirm one commit on `benchmark-data`.
5. Set `BENCHMARK_PAGES=true`, `gh workflow run pages.yml`; check `state=ok` in the job log and on
   the page.

## 14. Rollback procedure

- Stop: unset `BENCHMARK_PUBLISH` / `BENCHMARK_PAGES` (jobs are skipped) or `gh workflow disable`.
- Bad data: `git revert` the publish commit on `benchmark-data`, re-run `pages.yml`.
- Bad dashboard: a failing build keeps the previous deployment; otherwise revert on `main` and re-run
  `pages.yml`, or unpublish Pages.
- Code: revert the merge commit; the release pipeline only gained `paths-ignore` entries.

## 15. Maintenance guidance

- Bump syft/grype/trivy in `release.yml` and `bench-tools` together (the pin test fails on drift);
  bump cosign/crane in `matrix.yaml` with the action; Renovate holds cosign-only bumps.
- Every new `images/<distro>/<version>/env` needs a matrix target (`validate-matrix` enforces it).
- Run `make benchmark-check-refs ARCH=all` when upstream tags change; regenerate
  `requirements.txt` with the command in `requirements.in`; run
  `uvx ruff@0.14.0 format benchmarks site docs/architecture` before committing (`pr.yml` `lint`
  enforces it). Bump `RUFF_VERSION` and `RUFF_SHA256` in `pr.yml` together.
- A red weekly run is a data-quality signal and never gates releases.

## 16. Engineering evidence index

| Evidence | Location |
|---|---|
| Checks log (lint, tests, browser, Lighthouse, practical, GitHub run ids) | `docs/evidence/phase5-reaudit/checks.txt` |
| Full-matrix run summaries + raw-evidence sha256 manifest | `docs/evidence/phase5-reaudit/run-audit-p5b/` |
| Practical test logs | `docs/evidence/phase5-reaudit/verify-*.txt`, `runtime-test.txt` |
| Raw evidence (228 MB each, local only) | git-ignored `benchmarks/results/audit-p5b/`, `audit-full2/` |
| First Phase 5 audit and its evidence | `6fca6df:docs/RELEASE-READINESS.md`, `docs/evidence/phase5/` |
| Phases 1-4 | [ENGINEERING-EVIDENCE.md](ENGINEERING-EVIDENCE.md), `docs/evidence/phase4/` |
| Regression tests added | `test_grype_cve_id_counts_even_when_related_lists_another_cve`, `test_single_shard_extracted_without_artifact_dir_merges` |
| Deployment (PRs, Actions runs, published data, live checks) | [DEPLOYMENT-REPORT.md](DEPLOYMENT-REPORT.md), `docs/evidence/deployment/` |

## 17. Verdict: GO

No critical or high findings are open; M1-M3 and L1-L5 are fixed and re-tested. The audit was first
issued as CONDITIONAL GO with two conditions; both are now met:

1. **A dispatched `benchmark.yml` run is green on GitHub.** The first hosted run (46773583732)
   failed in `report` and exposed M2 and M3, which is what this condition was for. With the fix
   (#310): debian 12 amd64 (46776434985) and the full enabled matrix (46778627415) were green and
   `complete`, with counts equal to the local pinned-tool run for every image.
2. **The first published run and Pages build are reviewed.** Run 46780491664 from `main`
   (`05a2517`) published commit `0041ce6` on `benchmark-data` (author `github-actions[bot]`;
   `history/runs.jsonl`, `latest/{latest.json,latest.csv,metadata.json,summary.md}`): run
   `20261202T003803Z`, `complete`, 32 images (30 ok, 2 unavailable by declaration),
   `databases_consistent: true`, selection enabled/all. Reviewed before deployment: schema-valid,
   a local `bench.py site` build is `ok` (1 run, 43 charts, no errors), no CSV cell starts with a
   formula character, 0 fixable High/Critical in the hardened images. Pages run 46782101949 built
   (`state=ok runs=1 latest=20261202T003803Z`) and deployed
   <https://iamenr0s.github.io/docker-hardened-images/>. Live checks: every page asset and data file
   returns 200; the CSP is served; the live `latest.json` is byte-identical to the published one;
   Lighthouse 12.8.2 accessibility 100 and best practices 100 on desktop and mobile with 0 console
   errors; the rendered page shows run `20261202T003803Z`.

Remaining risks are in section 11; none is release-blocking.
