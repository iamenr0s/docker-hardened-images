# Release readiness - benchmark platform (Phase 5 audit, 2026-12-01)

Independent audit of the Phase 1-4 benchmark platform (benchmarks/, site/, benchmark.yml, pages.yml,
.github/actions/bench-tools, examples/, docs/) against the approved requirements and the existing
release security architecture. Audited tree: `776c2c0` plus the uncommitted Phase 1-5 changes.
Evidence: [`docs/evidence/phase5/`](evidence/phase5/).

Labels: **verified** = executed in this audit, output retained; **not tested** = could not be
executed here; **by design** = documented behaviour.

## 1. Executive summary

The platform does what it claims, and its numbers are reproducible from raw evidence. The full
enabled matrix (4 distros × 2 architectures × 4 variants = 32 images) ran to `complete` with the
pinned tools and a single vulnerability-DB snapshot. Representative metrics recomputed with `jq`
directly from the raw scanner output matched the reported values exactly. No critical or high
findings. Three medium findings were fixed: one CI-breaking dashboard issue, a fairness gap that
contradicted the methodology, and a flaky browser test. Seven low findings were also fixed. None
of the fixes touches the image build, release, signing or CVE-exception paths.

**Verdict: CONDITIONAL GO**: the conditions are GitHub-hosted runs that this environment cannot
perform (section 17).

## 2. Final architecture

Unchanged by the audit (diagrams 14-17 in [ARCHITECTURE.md](ARCHITECTURE.md)):

- `benchmark.yml` (weekly, read-only): `prepare` (validate inputs, download the DBs once, sha256 the bundle)
  → `scan` shards per distro × arch (`--reuse-db --expect-db`, at most 4 in parallel) → `report`
  (merge; missing shards become explicit `failed` images; schema validation; job summary) →
  `publish` (complete runs only, `contents: write` in that job only, orphan `benchmark-data` branch,
  off until `BENCHMARK_PUBLISH=true`).
- `pages.yml`: builds the static dashboard from `benchmark-data` (`bench.py site` validates the
  data; invalid data fails the build, so the previous deployment stays online) → `deploy-pages`;
  off until `BENCHMARK_PAGES=true`.
- `bench.py` (orchestration, argv-only subprocesses), `metrics.py` (pure parsing of untrusted
  evidence), `report.py` (aggregation, schema, CSV/Markdown escaping), `charts.py` (stdlib SVG),
  `site/` (no dependencies, CSP `default-src 'none'`, text-only DOM insertion).
- The release pipeline is untouched apart from `paths-ignore` entries in `release.yml`, so
  benchmark-only commits do not trigger a release.

## 3. Completed features

Matrix derived from and cross-checked against `images/*/*/env`; digest-pinned scanning of upstream
standard/minimal and hardened full/micro images; grype (raw + release-policy view) and trivy kept
separate; fix-state normalisation; static runtime-hardening inspection (no extraction, no execution);
cosign signature + SPDX attestation verification with the exact release identity; in-index provenance
presence; explicit status model (a metric that was not measured is never reported as zero);
sharded CI with one DB snapshot; bounded history on `benchmark-data`; SVG charts and Markdown report;
static dashboard; verification and runtime examples; reproducibility study; architecture diagrams.

## 4. Requirements traceability

| Requirement | Implementation | Verification (this audit) |
|---|---|---|
| Fair upstream vs hardened comparison | matrix + `variant_ref`, same arch, same digest-pinned inputs | verified: 32-image run, refs resolved by digest |
| Immutable digests | `crane digest` index + platform; syft digest cross-check | verified: unit tests + real run |
| Same scanner versions | pins read from `release.yml`; refuse on mismatch | verified: run refused newer local tools; pinned run `tool_version_mismatch: false` |
| Same vulnerability DB | DB identity before/after; `--expect-db` in shards | verified: `databases_consistent: true`; test `test_shard_refuses_a_different_db_snapshot` |
| Same scanner config | hermetic configs; **environment now stripped** (M2) | verified: new test `test_scanner_settings_from_the_environment_never_apply` |
| Package/CVE counting, fix status | `metrics.packages/summarize/dedupe` | verified: recomputed independently from raw JSON (section 6) |
| Reductions, negative values kept | `metrics.reduction` | verified: recomputed, e.g. debian grype -0.41 % |
| Failed/partial/missing results explicit | status model, `merge` missing shards | verified: unit + integration tests |
| Unsupported scanner coverage explicit | `trivy_os_coverage` | verified: Fedora trivy `unsupported` in the real run |
| Signature/attestation policy | exact identity for hardened, any for upstream | verified: real run + `verify-image.sh` negative tests |
| Historical data | `publish` (complete, newer, scheduled scope, bounded) | verified: unit tests; not tested on GitHub |
| Dashboard safety + accessibility | CSP, textContent, contrast, a11y probes | verified: 37/37 browser checks ×3 |
| No regressions in build/release | only `paths-ignore` added to `release.yml`; Makefile recipes unchanged | verified: diff review, Makefile recipe hash identical to `HEAD` |
| No release gating by benchmarks | separate workflow, no `workflow_call` | verified: workflow review |

## 5. Security audit findings

No critical or high findings. All medium and low findings were fixed and re-tested.

| ID | Sev. | Finding | Files | Evidence | Impact | Remediation (done) | Validation |
|---|---|---|---|---|---|---|---|
| M1 | Medium | Dashboard declared no icon, so browsers request `/favicon.ico` at the origin root, outside the Pages subpath | `site/index.html` | browser test: 2 of 37 checks failed (console 404, request outside subpath) with Chromium 159 | the PR `benchmark` job fails with current Chrome; a console error on the live site | `site/favicon.svg` + `<link rel="icon">` (same-origin, CSP unchanged); added to `SITE_FILES` | 37/37, three runs |
| M2 | Medium | `tool_env` passed the caller's whole environment to the scanners: `GRYPE_*`/`TRIVY_*`/`SYFT_*` could silently change counts, contradicting METHODOLOGY ("no env defaults leak in") | `benchmarks/bench.py` | code review | non-comparable local results (CI environment is clean) | strip those prefixes before setting the explicit ones | new unit test |
| M3 | Medium | Browser test removed Chrome's profile before Chrome exited (`ENOTEMPTY`), exiting 1 even with 37/37 passing | `site/tests/browser_test.mjs` | crash trace on run 1 | flaky CI | wait for Chrome to exit; retrying `rmSync` | 3 consecutive green runs |
| L1 | Low | `history/runs.jsonl` image fields (distro/version/arch/variant) were not validated, yet chart file names are built from them; the data branch is outside `main`'s review | `benchmarks/bench.py` (`load_history`) | PoC: `distro: "x/../../../pwned"` crashed `bench.py site` with a traceback (the write was blocked only because a prefix directory did not exist) | site build crash instead of the designed `invalid` state; a fragile path boundary | validate against the matrix patterns/enums | new unit test; PoC now yields `state: invalid`, exit 1 |
| L2 | Low | In-index attestation digests from registry data were passed to `crane` unvalidated | `benchmarks/metrics.py` | review (argv starts with `repo@`, so no option injection) | defence in depth | require `sha256:<64 hex>` | unit test |
| L3 | Low | `bench.py validate <missing>` crashed with a traceback | `bench.py` | reproduced | UX/CI log noise | `load_json` + `EvidenceError` handled in `main` | rc 2 with a clear message |
| L4 | Low | `publish --keep 0` kept the whole history (`rows[-0:]`) | `bench.py` | code review | unbounded history if misused | reject `--keep < 1` | review |
| L5 | Low | `summary.md` linked `../../../docs/METHODOLOGY.md`, which breaks once copied to the data branch, the site or a job summary | `report.py` | link check | broken link | plain repository path | tests |
| L6 | Low | `verify-image.sh` "fixable" counts were not deduplicated while "findings" were | `examples/verify/verify-image.sh` | review | inconsistent with dashboard numbers | dedupe by (id, package, version) | live run 13/13 PASS, counts equal the benchmark (242/255) |
| L7 | Low | Claim "upstream-standard is the image the Dockerfile bootstraps FROM" is false for Debian (`debian:<suite>-slim`) | `docs/METHODOLOGY.md`, `benchmarks/matrix.yaml` | `grep FROM images/*/Dockerfile` | inaccurate documentation | corrected wording | review |
| I1 | Info | Micro keeps dpkg/rpm metadata of removed packages, so its package/CVE counts equal full and overstate exposure | image build (pre-existing) | `bash`/`apt` in micro SBOM only via `/var/lib/dpkg` | conservative (unfavourable) numbers | documented in METHODOLOGY Limitations | - |
| I2 | Info | CVE gaps are dominated by image freshness (upstream 8-28 days old vs hardened <1.2 days) | data | section 7 ages | readers may credit hardening for freshness | age shown beside counts; METHODOLOGY explains | - |
| I3 | Info | Pre-existing: `pr.yml` checkouts in `lint`/`build-scan` keep credentials (zizmor `artipacked` ×2); `release.yml` SC2129 | `pr.yml`, `release.yml` | zizmor 1.17.0, actionlint | not introduced by Phase 4 | not changed (outside scope; would alter existing workflows) | - |
| I4 | Info | `publish` keeps the write-token checkout while installing hash-pinned wheels | `benchmark.yml` | review | small supply-chain exposure in one job | accepted: `--require-hashes --only-binary`, job uploads nothing | - |
| I5 | Info | `merge` does not re-hash raw evidence from shard artifacts | `bench.py` | review | artifacts come from the same run | accepted; hashes kept in each `result.json` | - |

Also reviewed with no issue found: action pinning (all full SHAs, test-enforced), workflow
permissions (`{}` default, per-job least privilege), input handling (env-only, validated by
`plan`), tool integrity (SHA-pinned installers that verify checksums; crane sha256; hash-pinned
wheels), DB bundle integrity (sha256 passed as job output), CSV formula neutralisation, Markdown/SVG
escaping, dashboard sinks (no HTML strings, `safeLink` allow-list), shadow/passwd redaction, cosign
identity policy (exact identity; regexp only for upstream, labelled `any`), provenance described
as `present_unverified` (not overclaimed).

## 6. Benchmark integrity assessment

- **Independent recalculation (verified).** For debian 12 amd64 (all 4 variants), findings, fixable,
  critical, trivy findings, unique packages and compressed size were recomputed with `jq` from
  `grype.json`, `trivy.json` and `syft.json`. Every value equals `latest.json`. Reductions were
  recomputed by hand: grype (241→242) = -0.41 %, size standard→full = 33.87 %,
  minimal→micro = -2.08 %.
- **Reference-run hashes** in ENGINEERING-EVIDENCE.md (`latest.json`, `latest.csv`, `summary.md`,
  `metadata.json`) match the files on disk.
- **Architecture/version consistency**: every variant of a target is scanned for the same
  `linux/<arch>`; syft-read digest and config architecture are cross-checked.
- **Coverage**: trivy cannot scan Fedora, so it is recorded as `unsupported` and Fedora comparisons
  are `incomplete`, never 100 %. Grype does cover Fedora 44 (`fedora:distro:fedora:44` namespace).
  Its zeros are real measurements against a feed that lists only fixed advisories.
- **Unfavourable results are shown**: AlmaLinux micro is 41.5 % larger and has 42.7 % more grype
  findings than `almalinux:9-minimal`. Debian hardened has 0.4 % more findings than upstream.
  Ubuntu hardened has 9.3 % more grype findings, but 17.1 % fewer trivy findings and 50 % fewer
  fixable findings.
- **No unsupported comparative claims** remain in README, docs or the dashboard.

## 7. Actual benchmark results (verified)

Run `audit-full2`: 2026-12-01T02:51:52Z → 03:09:23Z, `complete`, 32 images (30 ok, 2 unavailable:
Ubuntu publishes no minimal image), `databases_consistent: true`, tools syft v1.46.0, grype v0.115.0,
trivy v0.72.0, cosign v3.1.5, crane v0.22.1 (match pins), grype DB built 2026-11-30T06:29:54Z, trivy DB
2026-11-30T13:07:49Z. Summary outputs and a sha256 manifest of all 302 raw files:
[`evidence/phase5/run-audit-full2/`](evidence/phase5/run-audit-full2/) (`latest.json` sha256
`06a3a73fd34fdd54cbabaa2fbf88358792db67fd02ac6f696d48bdd061c36bce`).

linux/amd64 (arm64: identical package and finding counts; sizes within 6 %):

| Target | Variant | Age (d) | Size MB | Pkgs | grype (fixable) | crit/high | trivy (fixable) | setuid | cosign |
|---|---|---|---|---|---|---|---|---|---|
| almalinux 9 | upstream-standard | 14.2 | 71.7 | 166 | 583 (34) | 0/26 | 34 (34) | 8 | not_found |
| | upstream-minimal | 14.2 | 36.2 | 102 | 211 (29) | 0/19 | 29 (29) | 3 | not_found |
| | hardened-full | 0.4 | 52.6 | 127 | 301 (0) | 0/10 | 0 (0) | 0 | verified |
| | hardened-micro | 0.4 | 51.3 | 127 | 301 (0) | 0/10 | 0 (0) | 0 | verified |
| debian 12 | upstream-standard | 8.1 | 48.5 | 88 | 241 (11) | 2/52 | 254 (11) | 8 | not_found |
| | upstream-minimal | 8.1 | 28.2 | 88 | 241 (11) | 2/52 | 254 (11) | 8 | not_found |
| | hardened-full | 1.1 | 32.1 | 92 | 242 (0) | 2/53 | 255 (0) | 0 | verified |
| | hardened-micro | 1.1 | 28.8 | 92 | 242 (0) | 2/53 | 255 (0) | 0 | verified |
| fedora 44 | upstream-standard | 28.3 | 69.8 | 147 | 40 (40) | 0/31 | unsupported | 9 | not_found |
| | upstream-minimal | 0.9 | 56.8 | 106 | 0 (0) | 0/0 | unsupported | 6 | not_found |
| | hardened-full | 0.4 | 38.5 | 99 | 0 (0) | 0/0 | unsupported | 0 | verified |
| | hardened-micro | 0.4 | 36.9 | 99 | 0 (0) | 0/0 | unsupported | 0 | verified |
| ubuntu 24.04 | upstream-standard | 20.3 | 29.8 | 92 | 86 (12) | 0/0 | 35 (12) | 8 | not_found |
| | upstream-minimal | - | unavailable | | | | | | |
| | hardened-full | 0.4 | 29.8 | 94 | 94 (6) | 0/0 | 29 (6) | 0 | verified |
| | hardened-micro | 0.4 | 26.6 | 94 | 94 (6) | 0/0 | 29 (6) | 0 | verified |

What is consistent across all targets: hardened images have 0 setuid/setgid files, micro has no
shell, package manager or network tool, and the release signature and SPDX attestation verify
with the exact identity. Size, package and raw-CVE comparisons depend on the target and include
negative results. Zero findings do not mean an image has no vulnerabilities.

## 8. Test and linting results (verified; [`evidence/phase5/checks.txt`](evidence/phase5/checks.txt))

| Check | Result |
|---|---|
| `bench.py validate-matrix` | matrix ok |
| unit + offline integration tests (`unittest`) | 87 passed (85 before + 2 new regression tests, plus new assertions) |
| ruff 0.14.0 check + format | clean |
| ShellCheck 0.11.0 (repo scripts, benchmarks, examples, docs) | clean |
| actionlint 1.7.12 (all workflows, checksum-verified binary) | only pre-existing `release.yml` SC2129 style note |
| zizmor 1.17.0 offline (benchmark.yml, pages.yml, bench-tools) | 0 findings (3 documented ignores) |
| yamllint 1.37.1 | clean |
| pip-audit 2.9.0 on `requirements.txt` | no known vulnerabilities |
| relative Markdown links (42 files) | all resolve (after L5) |
| external links (101 URLs) | 97 return 200; 4 are identifiers rather than pages (certificate identity, OIDC issuer, SPDX predicate URI, `OWNER/REPO` placeholder) |
| dashboard browser tests incl. a11y probes, contrast light/dark, XSS fixture, mobile layout | 37/37 ×3 runs (Chromium 159, no sandbox: host AppArmor, synthetic local data only) |
| practical: `examples/verify/verify-image.sh` on `debian-hardened:12-micro` | 13/13 PASS (live registry, Sigstore) |
| practical: `examples/hardened-runtime/test.sh` (podman) | 14/14 PASS |
| full benchmark matrix, both arches | `complete`, 32 images, 17.5 min |
| Makefile existing targets | recipes byte-identical to `HEAD` |

## 9. Operational cost assessment

Measured locally: about 33 s per image, sequential (17.5 min for 32 images), 227 MB raw evidence
for 32 images, about 1.6 GB scanner DBs. This is consistent with [BENCHMARKS.md](BENCHMARKS.md)
estimates for the weekly enabled selection: about 45 runner-minutes, about 15 min wall clock with
4 parallel shards, about 0.25 GB evidence kept 30 days, and a 1.6 GB DB artifact kept 1 day.
Registry load (estimate) is a few anonymous Docker Hub manifest reads per upstream image per week,
well under rate limits. `benchmark-data` grows by about 60 KB per run, bounded at 52 runs.

## 10. Known limitations

The scanners only see package metadata (micro counts overstate exposure, I1). CVE gaps are mostly
freshness (I2). trivy does not cover Fedora. Feeds differ by distro, so cross-distro comparisons
are meaningless. Provenance is presence-checked, not verified. Upstream images are not
cosign-signed, which says nothing about their security. Phase 1 evidence is local only.

## 11. Outstanding risks

- The modified workflows have not run on GitHub-hosted runners in this audit (condition 1).
- `benchmark-data` is protected only by repository write access; validation (L1, schema checks)
  limits the damage but does not authenticate the data. A branch ruleset is recommended.
- Pre-existing `pr.yml` credential persistence (I3) remains, by scope decision.
- The first `publish` and Pages deployment have not been executed (forbidden in this phase).

## 12. Deployment prerequisites

Phase 1-5 changes committed on a branch and merged to `main` via a PR with a green `pr.yml`
(including the `benchmark` job); repository variables `QUAY_ORG`/`DOCKERHUB_ORG` already set;
Pages source = GitHub Actions; `github-pages` environment allows `main`; optionally a ruleset
restricting pushes to `benchmark-data` to the Actions bot.

## 13. Deployment procedure

1. Open the PR; require `lint`, `build-scan` and `benchmark` jobs green. Merge.
2. `gh workflow run benchmark.yml -f targets=debian -f version=12 -f arch=amd64`. Expect
   `prepare` → `scan (debian-amd64)` → `report` green. Nothing is published (narrow selection).
3. `gh workflow run benchmark.yml -f targets=enabled -f arch=all`. Expect 8 shards, report `complete`.
4. Set `BENCHMARK_PUBLISH=true`, re-dispatch step 3, confirm one commit on `benchmark-data`.
5. Set `BENCHMARK_PAGES=true`, `gh workflow run pages.yml`, open the site and check that
   `state=ok` is shown in the job log and on the page.

## 14. Rollback procedure

- Stop immediately: unset `BENCHMARK_PUBLISH` / `BENCHMARK_PAGES` (the jobs are skipped), or
  `gh workflow disable benchmark.yml` / `pages.yml`.
- Bad data: `git revert` the publish commit on `benchmark-data`, then re-run `pages.yml`.
- Bad dashboard build: a failing `site` build leaves the previous deployment online. To return to
  an older version, revert on `main` and re-run `pages.yml`, or unpublish Pages in the repository
  settings.
- Code: revert the merge commit. The release pipeline is unaffected apart from the `paths-ignore`
  entries in `release.yml`.

## 15. Maintenance guidance

- When bumping syft/grype/trivy in `release.yml`, update `bench-tools` in the same PR; the
  `WorkflowPins` test fails on drift. Bump cosign/crane in `matrix.yaml` together with the action.
- A new `images/<distro>/<version>/env` needs a matrix target (`validate-matrix` fails otherwise).
- Run `make benchmark-check-refs ARCH=all` when upstream tags change.
- Regenerate `requirements.txt` with the `uv pip compile` command in `requirements.in`.
- Treat a red weekly run as a data-quality signal. It never gates releases.

## 16. Engineering evidence index

| Evidence | Location |
|---|---|
| Phase 5 checks log | `docs/evidence/phase5/checks.txt` |
| Full-matrix run summaries + raw-evidence sha256 manifest | `docs/evidence/phase5/run-audit-full2/` |
| Raw evidence (227 MB, local only) | git-ignored `benchmarks/results/audit-full2/` of the maintainer's working copy; `sha256sum -c` against `raw-evidence.sha256` passes |
| Phases 1-4 | [ENGINEERING-EVIDENCE.md](ENGINEERING-EVIDENCE.md), `docs/evidence/phase4/` |
| Regression tests added | `test_scanner_settings_from_the_environment_never_apply`, `test_history_rows_with_unsafe_fields_are_rejected`, extra assertions in `SupplyChain.test_in_index_attestations` |

## 17. Verdict: CONDITIONAL GO

No critical or high findings remain open. Validated in this environment: everything in section 8.
**Not tested here:** execution of `benchmark.yml`, `pages.yml` and the modified `pr.yml` job on
GitHub-hosted runners, publishing to `benchmark-data`, and the Pages deployment. Conditions:

1. `pr.yml`'s `benchmark` job (now including M1/M3) and a dispatched `benchmark.yml` run are green
   on GitHub before `BENCHMARK_PUBLISH` is enabled.
2. The first published run and Pages build are reviewed before `BENCHMARK_PAGES` stays on.
