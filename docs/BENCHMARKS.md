# Benchmark operations

How the benchmark runs in GitHub Actions, what it costs and how its data is kept. What is
measured and why: [METHODOLOGY.md](METHODOLOGY.md). Running it locally: [benchmarks/README.md](../benchmarks/README.md).

## Workflow

`.github/workflows/benchmark.yml` is standalone. No other workflow calls it and it calls none;
it never builds, signs or pushes images, and no release depends on its outcome.

```
prepare ──► scan (one job per distro × arch, ≤ 4 in parallel) ──► report ──► publish (gated)
```

| Job | Does | Permissions | Timeout |
|---|---|---|---|
| `prepare` | validates the matrix and the dispatch inputs (`bench.py plan`); installs the pinned tools; downloads the grype, trivy and trivy-java DBs **once** (`bench.py prepare-db`) and records their identity; uploads `bench-plan` and `bench-db` | `contents: read` | 30 min |
| `scan` | restores `bench-db` after checking its sha256 (passed as a job output, not inside the artifact); `bench.py run --reuse-db --expect-db` for its shard; uploads `bench-shard-<id>` (results + raw evidence) even when it fails | `contents: read` | 120 min |
| `report` | runs unless the workflow was cancelled or `prepare` failed; `bench.py merge` combines every shard, validates against the schema, writes the job summary; uploads `benchmark-report`; **fails the workflow** if the run is not `complete` | `contents: read` | 20 min |
| `publish` | only if the run is `complete`, the ref is `main` and the repository variable `BENCHMARK_PUBLISH` is `true`; re-validates and commits to the orphan `benchmark-data` branch | `contents: write` (this job only) | 10 min |

The workflow-level permission is `{}`; each job asks for what it needs. Only `GITHUB_TOKEN` is used,
no registry credentials and no other secrets. All third-party actions are pinned to full commit
SHAs (a unit test enforces it); tools are installed by `.github/actions/bench-tools` from the same
pins as `release.yml` (unit test: no drift), crane from a release tarball checked against a pinned
sha256, Python packages from hash-pinned wheels. `bench.py` refuses to run if an installed tool
version differs from its pin.

### Triggers and inputs

- **Schedule:** Sundays 05:23 UTC (`targets=enabled`, `arch=all`), clear of the nightly rebuild
  (02:17), the badge job (04:17) and the snapshot bump (01:00).
- **Manual (`workflow_dispatch`):**

  | Input | Values | Default |
  |---|---|---|
  | `targets` | `enabled` (matrix targets with `enabled: true`), `all` (every maintained version), or one distro | `enabled` |
  | `version` | one version of the selected distro, e.g. `12` or `24.04`; empty = all of its versions | empty |
  | `arch` | `all`, `amd64`, `arm64` | `all` |

  Inputs reach shell steps only as environment variables and are validated by `bench.py plan`
  against the matrix (unknown distro, version with `enabled`/`all`, malformed version, unknown
  arch are all rejected before anything is downloaded).

- **Concurrency:** one run per ref (`benchmark-<ref>`, queued, never cancelled); publishing is
  serialised separately (`benchmark-publish`).

### Shards

One `scan` job per distro × architecture: 4 × 2 = 8 for the enabled targets, 8 × 2 = 16 for the
full matrix. `max-parallel: 4` bounds runner use and spreads Docker Hub requests over separate
runner IPs. Every architecture is scanned on `ubuntu-latest` (amd64): scans read image metadata
and layers over the registry API, so arm64 needs no emulation and no arm runner.

## Consistent vulnerability databases

1. `prepare` downloads the DBs once and records their identity: grype schema, build time,
   archive checksum and the sha256 of `vulnerability.db`; trivy DB version, update time and the
   sha256 of `trivy.db`; the trivy Java DB version.
2. The DB directories travel to the shards as one zstd tarball (`bench-db`). Its sha256 is a job
   output of `prepare`, and each shard verifies it before unpacking.
3. Each shard runs with `--reuse-db --expect-db prepared.json`: the scanners never update their DBs,
   and `bench.py` recomputes the DB identity and refuses to scan if it differs from the prepared
   one, or if a tool version differs from the one that prepared the DBs.
4. Each shard also re-reads the identity after its last scan (`databases_consistent`). `merge` marks
   the run consistent only if every shard reported the prepared identity before and after; an
   inconsistent run is `failed` and never published.

## Failure handling

| Situation | Result |
|---|---|
| Invalid input or matrix | `prepare` fails; nothing is scanned |
| A scanner fails on one image | that metric group is `failed` (never 0); image `partial`; run `partial` |
| A tag or architecture does not exist upstream | image `unavailable` / `unsupported` with the registry error |
| A shard job fails, times out or produces nothing | `merge` writes a `failed` result for every planned image of that shard (reason names the shard); `run.shards` lists it as `missing`; run `partial` |
| DB snapshot differs, tool version differs | shard refuses to scan → its images `failed`; run marked inconsistent → `failed` |
| Output for an image that was not planned, or at a wrong path | ignored and listed in `run.merge_notes` |
| Run not `complete` | report and artifacts are still produced, the `report` job fails (red workflow), nothing is published |

A run is `complete` only when every planned image is `ok`, or is `unavailable`/`unsupported` because
the matrix declares it so (e.g. Ubuntu has no official minimal image).

## Data retention

| Data | Where | Kept |
|---|---|---|
| `bench-db` (scanner DBs, ~1.6 GB) | artifact | 1 day |
| `bench-shard-<id>` (per-image results + raw scanner evidence) | artifact | 30 days |
| `bench-plan` (plan + DB identity) | artifact | 90 days |
| `benchmark-report` (`latest.json/csv`, `summary.md`, `metadata.json`, per-image `result.json`) | artifact | 90 days |
| latest complete run | `benchmark-data` branch, `latest/` | until replaced by a newer complete run |
| history (one row per complete run: run, tools, DB identity, every CSV metric per image) | `benchmark-data` branch, `history/runs.jsonl` | last **52** runs (`HISTORY_KEEP`) |

History does not depend on artifacts: it lives in git on the orphan `benchmark-data` branch
(never `main`, so it cannot trigger `release.yml`). `bench.py publish` is the only writer and
accepts a run only if it is schema-valid, `complete`, DB-consistent, newer than the published
one and covers the scheduled scope (`targets=enabled` or `all`, `arch=all`), so a one-distro manual
run cannot replace the full "latest" dataset; a partial, failed, invalid, older or narrow run leaves
the branch untouched. A corrupt history file
stops publishing instead of being silently rewritten. Every publish is one commit, so a bad
publish can be reverted with `git revert` on that branch.

Publishing is **off** until a maintainer sets the repository variable `BENCHMARK_PUBLISH=true`.

## Reports and dashboard

Everything below is generated from the same published rows (`history/runs.jsonl`, one row per
complete run with every per-image metric of `latest.csv`); nothing is entered by hand.

| Output | Produced by | Where |
|---|---|---|
| `summary.md`, `latest.json`, `latest.csv` | `bench.py merge` / `report` | every run (artifact), latest complete run (`benchmark-data`) |
| `charts/*.svg`, `charts/report.md` | `bench.py charts` (`benchmarks/charts.py`, stdlib only, deterministic) | `benchmark-report` artifact (this run) and the dashboard (with history) |
| dashboard | `bench.py site` + `site/` | GitHub Pages via `pages.yml` |

Charts, per architecture of the newest run: compressed size (MB, 10^6 bytes), installed packages
(syft), findings by severity and fixable findings for grype (raw) and trivy. Per distro, version
and architecture over all published runs: grype findings, trivy findings, compressed size and
package count. Every chart title or subtitle names the metric and unit, architecture, run id and
date, and for vulnerability charts the scanner version and DB date. A metric that was not
measured is labelled `not measured (<reason>)` - never drawn as zero. Trend charts mark scanner or
DB version changes (dashed line) and image digest changes (diamond). `report.md` adds the runtime
hardening table, the signature/attestation summary and a run-by-run table of what changed.
Charts are SVG only (the Phase 0 decision: no rendering dependency); PNG exports are not produced.

The dashboard (`site/index.html`, `app.js`, `style.css`) is static: no framework, no build step, no
third-party requests, a Content-Security-Policy of `default-src 'none'` plus same-origin script,
style, image and data, and no HTML-string rendering (all data is inserted as text). All paths are
relative, so it works under `https://<owner>.github.io/<repo>/`. It shows the latest successful run
with a freshness badge (stale after 9 days, out of date after 15), filters for run, distribution,
version, architecture, variants, scanner and severities, official-vs-hardened comparisons that
label worse results as worse, severity and size charts (each with a data table), runtime
hardening, signature status, history trends and download links. States: `empty` (nothing
published), `invalid` (published data fails validation: no numbers are shown), `error` (data
missing or corrupted at load time), plus stale and incomplete-run banners. Light and dark themes
follow the system setting and can be switched.

`bench.py site` builds it into an empty directory: the site files, `data/` (copied only after the
latest run validates against the schema and every history line parses), `charts/` and
`data/index.json` (state, links, file list). Invalid data makes the build fail, so `pages.yml`
does not replace a good deployment with a broken one.

### Enabling GitHub Pages (maintainer, after approval)

1. Settings → Pages → Source: **GitHub Actions**.
2. Settings → Secrets and variables → Actions → Variables: `BENCHMARK_PAGES=true`
   (and `BENCHMARK_PUBLISH=true` so there is data to show).
3. Actions → pages → Run workflow (or wait for Monday 05:47 UTC, a day after the Sunday benchmark). `build` has `contents: read`;
   only `deploy` has `pages: write` and `id-token: write`, inside the `github-pages` environment.

Local preview: `make benchmark-site BENCH_DATA=<directory with latest/ and history/>`, then
`python3 -m http.server -d benchmarks/results/site` and open http://localhost:8000/.

## Costs and limits

Measured on 2026-11-30 by replaying the workflow locally with the real tools (Debian 12, both
arches, 8 images; ENGINEERING-EVIDENCE.md): DB download + packing 3 min 47 s, bundle 1.62 GB;
each 4-image shard 2 min 41 s including DB restore (about 35 s per image); raw evidence about 7.8 MB
per image; `latest.json` about 7.5 KB and one history row about 2 KB per image. Runner figures
below add an estimated 2 min per job for tool installation and the 1.6 GB artifact download
(measured later on GitHub: the weekly-scope run 46780491664 took 23.1 runner-minutes of job time
and 10.1 min wall clock; [ENGINEERING-EVIDENCE.md](ENGINEERING-EVIDENCE.md#operational-cost-considerations)).

| | Weekly (`enabled`, both arches) | Full matrix (`all`, both arches) |
|---|---|---|
| Images scanned | 30 (32 slots; Ubuntu has no official minimal) | 146 (152 slots) |
| Jobs | 1 + 8 shards + 1 (+ publish) | 1 + 16 shards + 1 (+ publish) |
| Runner time | about 45 min | about 2 h |
| Wall clock (`max-parallel: 4`) | about 15 min | about 45 min |
| Artifacts per run | 1.6 GB DB (1 day) + about 0.25 GB evidence (30 days) | 1.6 GB DB (1 day) + about 1.1 GB evidence (30 days) |
| Artifact storage held at steady state | about 1 GB (4-5 weekly runs of evidence) | + about 1.1 GB per extra full run in the window |
| `benchmark-data` per run | latest about 0.2 MB, history row about 60 KB | latest about 1.1 MB, history row about 0.3 MB |
| `history/runs.jsonl` at 52 runs | about 3 MB | about 15 MB |

The repository is public: GitHub-hosted standard runners and artifact storage cost nothing, so
the limits that matter are the per-job ones (6 h per job, disk on `ubuntu-latest` ample for
the 6.8 GB of unpacked DBs) and the registries:

- **Docker Hub** (upstream images under `docker.io`): the anonymous limit read from the registry's
  own headers was **100 pulls per hour per IP** (`ratelimit-limit: 100;w=3600`). Scanning four
  Docker Hub images by digest left the remaining count unchanged (98 → 98), and every tag lookup is a
  `HEAD` request, which is not counted. Even at the conservative assumption of 6 counted requests
  per image, the largest shard (AlmaLinux, 6 Docker Hub images) stays under 40. Shards run on
  separate runners, but GitHub does not guarantee distinct IPs. A 429 is retried with backoff and,
  if it persists, recorded as `failed` (never 0). `public.ecr.aws/docker/library` serves identical
  digests and is the documented fallback; it is not wired in.
- **quay.io** (hardened images, Rocky/CentOS baselines), **registry.fedoraproject.org**,
  **public.ecr.aws** (Amazon Linux minimal): anonymous reads, no limit hit in any run so far.
- **Scanner DBs**: downloaded once per run (grype from `grype.anchore.io`, trivy from its
  default mirrors) instead of once per shard, which also avoids the known ghcr.io throttling of
  `trivy-db`.

## Validating the workflow

Local checks (no GitHub access needed):

```bash
make benchmark-test                                       # matrix + unit + offline integration tests
python3 site/tests/make_fixture_sites.py /tmp/sites        # SYNTHETIC dashboard fixtures
CHROME=$(command -v google-chrome) node site/tests/browser_test.mjs /tmp/sites /tmp/shots   # Node >= 22
actionlint .github/workflows/benchmark.yml .github/workflows/pages.yml   # v1.7.12
uvx zizmor@1.17.0 --offline .github/workflows/benchmark.yml .github/workflows/pages.yml .github/actions/bench-tools/action.yml
```

On GitHub, after the workflow is on `main` (manual runs need the file on the default branch):

1. Smallest real run: **Actions → benchmark → Run workflow** with `targets=debian`, `version=12`,
   `arch=amd64`, or `gh workflow run benchmark.yml -f targets=debian -f version=12 -f arch=amd64`.
   Expect: `prepare` → one `scan (debian-amd64)` → `report` green; job summary shows the Debian
   table; artifacts `bench-plan`, `bench-db`, `bench-shard-debian-amd64`, `benchmark-report`.
2. Full selection: `gh workflow run benchmark.yml -f targets=enabled -f arch=all` (8 shards).
3. Failure path: GitHub cannot cancel a single matrix job (cancelling stops the whole run, and
   `report` then deliberately does not run), so a missing shard is verified offline
   (`CIPipeline.test_missing_shard_is_explicit_and_never_published`) and by re-merging real shard
   output with one shard removed (see ENGINEERING-EVIDENCE.md). On GitHub it shows as: a red
   `scan (<id>)`, `report` still runs, that shard's images are `failed` with the shard named in the
   reason, `run.shards` lists it as `missing`, the run is `partial`, the workflow is red and nothing
   is published.
4. Publishing: set `BENCHMARK_PUBLISH=true` (Settings → Secrets and variables → Actions →
   Variables), dispatch from `main`, and check that `benchmark-data` gains one commit with
   `latest/` and `history/runs.jsonl`. Re-run the same workflow run's `publish` job: no new commit.
