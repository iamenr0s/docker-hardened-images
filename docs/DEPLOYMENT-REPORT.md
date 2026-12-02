# Deployment report - benchmark platform (2026-12-02)

Controlled deployment of the benchmark platform after the Phase 5 audit
([RELEASE-READINESS.md](RELEASE-READINESS.md), verdict GO). Every remote step was approved
beforehand and validated before the next one. Evidence:
[`docs/evidence/deployment/`](evidence/deployment/).

## Deployed state

| Item | Value |
|---|---|
| `main` after deployment | `5ba3563` (#314) |
| Benchmark code that produced the published run | `05a2517` (#310) |
| Published data | `benchmark-data` commit `0041ce6` by `github-actions[bot]`, run `20261202T003803Z` |
| Dashboard | <https://iamenr0s.github.io/docker-hardened-images/>, last deployed by pages run [46788915076](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46788915076) from `5ba3563` |
| Repository variables | `BENCHMARK_PUBLISH=true`, `BENCHMARK_PAGES=true` |
| Schedule | benchmark Sunday 05:23 UTC; dashboard rebuild Monday 05:47 UTC (#314) |
| `benchmark-data` protection | ruleset `28529949` "benchmark-data: append-only": deletion and force-push blocked, repository admins may bypass |

## Pull requests

| PR | Change |
|---|---|
| [#292](https://github.com/iamenr0s/docker-hardened-images/pull/292) | benchmark platform, dashboard, first Phase 5 audit |
| [#308](https://github.com/iamenr0s/docker-hardened-images/pull/308) | Phase 5 re-audit fixes (M1, L1-L5, I1) and report |
| [#309](https://github.com/iamenr0s/docker-hardened-images/pull/309) | `release.yml` skips Markdown and non-build workflow changes |
| [#310](https://github.com/iamenr0s/docker-hardened-images/pull/310) | CI fixes found by the first hosted run: single-shard merge (M2), `bash -e` (M3) |
| [#311](https://github.com/iamenr0s/docker-hardened-images/pull/311) | verdict GO; README links the dashboard |
| [#312](https://github.com/iamenr0s/docker-hardened-images/pull/312) | ruff `check` + `format --check` in the `pr.yml` lint job |
| [#313](https://github.com/iamenr0s/docker-hardened-images/pull/313) | browser tests wait up to 60 s for Chrome |
| [#314](https://github.com/iamenr0s/docker-hardened-images/pull/314) | dashboard rebuild Monday, 24 h after the benchmark; stale threshold 9 days (I3) |

All PRs passed the full `pr.yml` (46 checks). #312 needed one re-run of the `benchmark` job: Chrome
started too slowly on the runner, which #313 addresses.

## GitHub Actions runs

| Run | Purpose | Result |
|---|---|---|
| [46773583732](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46773583732) | first hosted benchmark, debian 12 amd64 | **failed** in `report` → M2, M3 (fixed in #310) |
| [46776434985](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46776434985) | debian 12 amd64, #310 branch | success, `complete` |
| [46778627415](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46778627415) | full enabled matrix, #310 branch | success, `complete`, 9 min 15 s |
| [46780491664](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46780491664) | full enabled matrix from `main`, publish | success; published `0041ce6` |
| [46782101949](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46782101949) | first Pages build + deploy | success, `state=ok runs=1` |
| [46787463831](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46787463831) | Pages redeploy after #313 | success, data unchanged |
| [46788915076](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46788915076) | Pages redeploy after #314 | success, data unchanged, `STALE_DAYS = 9` live |

Release workflows: no release was triggered by the deployment PRs except #309, which edits
`release.yml` itself (run [46773192291](https://github.com/iamenr0s/docker-hardened-images/actions/runs/46773192291),
success). Every release run since the deployment started has succeeded.

## Published benchmark results (run `20261202T003803Z`)

2026-12-02T00:42:03Z → 00:47:38Z, `complete`, 32 images (30 ok, 2 `unavailable`: no official Ubuntu
minimal image), `databases_consistent: true`, `tool_version_mismatch: false`; syft v1.46.0,
grype v0.115.0, trivy v0.72.0, cosign v3.1.5, crane v0.22.1; grype DB built 2026-12-01T06:28:10Z,
trivy DB 2026-12-01T19:01:25Z. `latest.json` sha256
`8cf9be6fa3c1d367584322d0b072813e94d973ff1de6e31a7585b7678478270a` (identical on `benchmark-data` and
the live site).

linux/amd64 (arm64: identical package and finding counts):

| Target | Variant | Age (d) | Size MB | Pkgs | grype (fixable) | crit/high | trivy (fixable) | setuid | cosign |
|---|---|---|---|---|---|---|---|---|---|
| almalinux 9 | upstream-standard | 15.1 | 71.7 | 166 | 597 (43) | 0/24 | 34 (34) | 8 | not_found |
| | upstream-minimal | 15.1 | 36.2 | 102 | 215 (38) | 0/18 | 29 (29) | 3 | not_found |
| | hardened-full | 0.0 | 52.6 | 127 | 303 (0) | 0/5 | 0 (0) | 0 | verified |
| | hardened-micro | 0.0 | 51.3 | 127 | 303 (0) | 0/5 | 0 (0) | 0 | verified |
| debian 12 | upstream-standard | 9.0 | 48.5 | 88 | 241 (11) | 2/52 | 254 (11) | 8 | not_found |
| | upstream-minimal | 9.0 | 28.2 | 88 | 241 (11) | 2/52 | 254 (11) | 8 | not_found |
| | hardened-full | 2.0 | 32.1 | 92 | 242 (0) | 2/53 | 255 (0) | 0 | verified |
| | hardened-micro | 2.0 | 28.8 | 92 | 242 (0) | 2/53 | 255 (0) | 0 | verified |
| fedora 44 | upstream-standard | 29.2 | 69.8 | 147 | 40 (40) | 0/31 | unsupported | 9 | not_found |
| | upstream-minimal | 0.8 | 56.8 | 106 | 0 (0) | 0/0 | unsupported | 6 | not_found |
| | hardened-full | 0.0 | 38.5 | 99 | 0 (0) | 0/0 | unsupported | 0 | verified |
| | hardened-micro | 0.0 | 36.9 | 99 | 0 (0) | 0/0 | unsupported | 0 | verified |
| ubuntu 24.04 | upstream-standard | 21.3 | 29.8 | 92 | 90 (12) | 0/0 | 50 (12) | 8 | not_found |
| | upstream-minimal | - | unavailable | | | | | | |
| | hardened-full | 0.0 | 29.8 | 94 | 98 (6) | 0/0 | 45 (6) | 0 | verified |
| | hardened-micro | 0.0 | 26.6 | 94 | 98 (6) | 0/0 | 45 (6) | 0 | verified |

The hardened images have 0 fixable High/Critical findings with both scanners. Raw-CVE and size
comparisons depend on the target and include unfavourable results. These numbers equal those of
the local pinned-tool run of the same day for every image with an unchanged digest; see
[RELEASE-READINESS.md](RELEASE-READINESS.md) section 6 for the integrity assessment.

## Artifacts (run 46780491664)

| Artifact | Content | Kept until |
|---|---|---|
| `bench-shard-<distro>-<arch>` ×8 | per-image results and raw scanner evidence (syft, grype, trivy, cosign, registry manifests) | 2027-01-01 |
| `benchmark-report` | `latest.json`, `latest.csv`, `summary.md`, `metadata.json`, per-image `result.json`, charts | 2027-03-02 |
| `bench-plan` | plan and prepared DB identity | 2027-03-02 |
| `bench-db` | scanner DB bundle (1.6 GB) | 2026-12-03 (by design) |

The dashboard links the run, so the raw evidence of the latest run is one click away while it is
kept.

## Post-deployment validation

| Check | Result |
|---|---|
| Benchmark workflow executes successfully | run 46780491664: all jobs green |
| Actual results collected | 32 images, `complete`, schema-valid |
| Scanner DB consistency | `databases_consistent: true`; every shard used the prepared snapshot (`--expect-db`) |
| Raw evidence available | 8 shard artifacts present (table above) |
| Reports and charts | `benchmark-report` artifact; live `summary.md`, `charts/report.md`, 43 charts (`state=ok`) |
| History initialised | `history/runs.jsonl` with 1 row; the second row comes from the 2026-12-06 run |
| Dashboard loads | all 11 assets/data files 200; CSP served; live `latest.json` byte-identical to `benchmark-data` |
| Dashboard filters (live, headless Chrome) | distro, arch and scanner selects narrow the view; the version select is disabled under "All distributions" and narrows per distro; 10/10 variant/severity checkboxes change and restore the view; 0 console errors or exceptions |
| Accessibility / best practices (live) | Lighthouse 12.8.2: 100 / 100 on desktop and mobile; 0 console errors |
| Documentation links | 11/11 page links resolve (two github.com file views returned a transient 503 once and 200 on three retries; recorded in `checks.txt`); README dashboard link 200 |
| Release workflows undisrupted | release, nightly, rescan, update-snapshot unchanged and succeeding; benchmark-only PRs triggered no release |
| Schedule | `benchmark.yml` `23 5 * * 0` and `pages.yml` `47 5 * * 1` on `main`; both workflows active. **Not yet observed firing** (first: 2026-12-06 / 2026-12-07) |

## Outstanding limitations

- **Scheduled path not yet observed.** The weekly benchmark (2026-12-06) and the Monday rebuild
  (2026-12-07) have not fired yet; only dispatched runs have been seen. Scheduled runs in this
  repository start hours late; the 24 h gap absorbs that.
- **`benchmark-data` is append-only, not publisher-only.** On a personal-account repository GitHub
  does not allow GitHub Actions as a ruleset bypass actor, so "only the publish job may push"
  cannot be enforced; deletion and force-push are blocked instead. The publish job's
  fast-forward push under the ruleset is first exercised on 2026-12-06.
- **No human review gate for future data.** Each complete run is published and deployed
  automatically; schema and field validation are the only gate.
- **Trends need a second run**; multi-run history and charts are covered by tests only so far.
- **`main` branch protection** does not require the `benchmark` check, nor `build-scan` for CentOS,
  Oracle Linux and Amazon Linux (pre-existing; not changed, as it is security policy).
- Methodology limitations are unchanged ([METHODOLOGY.md](METHODOLOGY.md), RELEASE-READINESS.md section 10).

## Maintenance

- **Weekly:** a red benchmark run means nothing was published; read its `report` job summary. A
  `stale` badge on the dashboard (older than 9 days) means a run was missed.
- **Monday after the first scheduled run (2026-12-07):** confirm a second commit on
  `benchmark-data` by `github-actions[bot]`, a pages run from `schedule`, and `runs=2` with trend
  charts on the dashboard.
- **Tool bumps:** syft/grype/trivy in `release.yml` and `bench-tools` together (test-enforced);
  cosign/crane in `matrix.yaml` with the action; ruff via `RUFF_VERSION` + `RUFF_SHA256` in
  `pr.yml`.
- **Rollback:** set `BENCHMARK_PUBLISH`/`BENCHMARK_PAGES` to `false` to stop publishing or
  deploying; bad data is reverted on `benchmark-data` by an admin (ruleset bypass) and
  `pages.yml` re-run; a failing dashboard build keeps the previous deployment online. Deleting
  ruleset `28529949` removes the branch protection.

## Engineering evidence index (deployment)

| Evidence | Location |
|---|---|
| Live checks: links, assets, data hash, Lighthouse, filter summary | `docs/evidence/deployment/checks.txt` |
| Live filter run (per-filter results, links, console problems) | `docs/evidence/deployment/live-dashboard-check.json` |
| Script that produced it (headless Chrome over CDP) | `docs/evidence/deployment/live_check.mjs` |
| Published data | `benchmark-data` branch, commit `0041ce6` |
| Raw scanner evidence | artifacts of run 46780491664 (table above) |
| Audit, findings, local runs | [RELEASE-READINESS.md](RELEASE-READINESS.md), `docs/evidence/phase5-reaudit/` |
