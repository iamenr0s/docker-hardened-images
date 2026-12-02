# Benchmark platform - implementation checklist

Tracks the phased plan approved in Phase 0. Status: `done` (implemented and verified), `pending`
(planned, not started), `blocked`, `not supported`. Evidence for every `done` item is indexed in
[ENGINEERING-EVIDENCE.md](ENGINEERING-EVIDENCE.md).

## Phase 0 - discovery and design: done
Repository assessed; image refs, signer identity (live Fulcio certificate), signature storage
(Sigstore bundle v0.3 OCI referrers) and in-index provenance verified against the registries.

## Phase 1 - benchmark framework (`feat/benchmark-framework`)

| Item | Status | Where |
|---|---|---|
| Declarative matrix, all 19 maintained versions, verified upstream refs, hardened refs derived from env files | done | `benchmarks/matrix.yaml`, `bench.py validate-matrix`, `check-refs` |
| Per-arch immutable digest resolution (index + platform) | done | `bench.py` (`crane digest`) |
| Image size (compressed vs uncompressed), layers, user, created, age | done | `metrics.image_metadata` |
| Package inventory + dedup (syft) | done | `metrics.packages` |
| Grype raw view, grype release-policy view, trivy - independent | done | `bench.py`, `metrics.summarize` |
| Scanner coverage gaps reported as `unsupported`, not zero | done | `metrics.trivy_os_coverage`, `grype_os_coverage` |
| Runtime hardening by static inspection (no extraction, no execution) | done | `metrics.hardening`, `resolve` |
| Signature + SBOM attestation (exact identity) and in-index provenance presence | done | `bench.py` (cosign, crane) |
| Same tool versions / configs / DB snapshot per run, verified before and after | done | `pinned_versions`, `prepare_dbs`, `databases_consistent` |
| Versioned schema + validation; zero vs not-measured enforced by schema | done | `schemas/results.schema.json`, `report.validate` |
| JSON / CSV / Markdown outputs, comparisons, run status | done | `report.py` |
| Raw evidence with per-file sha256; shadow/passwd contents redacted | done | `results/<run>/images/.../raw/` |
| Methodology documentation | done | `docs/METHODOLOGY.md` |
| Makefile targets | done | `benchmark`, `benchmark-all`, `benchmark-report`, `benchmark-test`, `benchmark-check-refs` |
| Unit + offline integration tests (57) | done | `benchmarks/tests/` |
| Real amd64 benchmark: Debian 12 first, then Debian/Ubuntu/Fedora/AlmaLinux | done | see evidence index |
| Hash-pinned Python requirements, verified on CPython 3.12 and 3.14 | done | `benchmarks/requirements.txt` |
| `make benchmark-charts` | done (Phase 3) | `Makefile`, `benchmarks/charts.py` |
| arm64 benchmark run | done | Debian 12 arm64 in the Phase 2 local workflow replay (evidence index) |
| Remaining 15 maintained versions enabled in the matrix | pending | refs verified on amd64 **and** arm64 (73/73 each); needs a maintainer decision (cost table in `docs/BENCHMARKS.md`); `targets=all` runs them on demand meanwhile |

## Phase 2 - automation (`feat/benchmark-framework`)

| Item | Status | Where |
|---|---|---|
| Dedicated workflow: weekly schedule + `workflow_dispatch` (targets / version / arch) | done | `.github/workflows/benchmark.yml` |
| Input validation against the matrix; inputs only via `env` | done | `bench.py plan`, tests `test_plan_validates_untrusted_inputs` |
| Shards per distro × arch, `max-parallel: 4`, `fail-fast: false`, timeouts on every job | done | `benchmark.yml` |
| Scanner DBs downloaded once, sha256-checked hand-off, shards refuse a different snapshot | done | `bench.py prepare-db`, `run --expect-db`, `merge` |
| Failed / missing shards become explicit `failed` image results; run `partial` | done | `bench.py merge`, tests `CIPipeline` |
| Aggregation, schema validation, report, job summary, artifacts with bounded retention | done | `report` job |
| History on `benchmark-data` (latest + 52 runs), complete + valid + newer runs only | done; enabled (`BENCHMARK_PUBLISH=true`), first publish `0041ce6` by run 46780491664 | `bench.py publish`, `publish` job |
| Least privilege (`permissions: {}`, write only in `publish`), SHA-pinned actions, pinned + verified tools | done | tests `WorkflowPins`; actionlint; zizmor |
| `pr.yml` benchmark job (tests + actionlint), `release.yml` paths-ignore for benchmark files | done | additive; not a required check |
| Costs, rate limits, retention, validation instructions | done | `docs/BENCHMARKS.md` |
| First real GitHub Actions run | done | runs 46776434985, 46778627415, 46780491664 ([DEPLOYMENT-REPORT.md](DEPLOYMENT-REPORT.md)) |

## Phase 3 - reporting and dashboard (`feat/benchmark-framework`)

| Item | Status | Where |
|---|---|---|
| Markdown, JSON, CSV reports from validated data only | done | `summary.md` / `latest.*` (Phase 1), `charts/report.md` |
| SVG charts: size, packages, severity, fixable (per scanner, per arch) | done | `benchmarks/charts.py`, `bench.py charts` |
| History trends: findings (grype, trivy), size, packages; tool/DB/digest changes marked | done | `charts.py`, dashboard History section |
| Hardening table, signature/attestation summary | done | `report.md`, dashboard |
| PNG exports | not supported | Phase 0 decision (stdlib SVG, no rendering dependency) |
| Static dashboard: freshness, filters (run, distro, version, arch, variant, scanner, severity), comparisons, trends, downloads, links | done | `site/` |
| Empty / invalid / corrupted / stale / incomplete states | done | `site/app.js`, `bench.py site` |
| Injection protection (no HTML sinks, CSP `default-src 'none'`, escaped SVG/Markdown) | done | tests `DashboardSource`, `Charts.test_untrusted_text_is_escaped`, browser test |
| Light/dark, responsive, subpath-safe, accessibility probes | done | `site/style.css`, `site/tests/browser_test.mjs` |
| Pages deployment workflow, least privilege, off by default | done; enabled (`BENCHMARK_PAGES=true`) | `.github/workflows/pages.yml` |
| Publish only scheduled-scope runs (no narrow run replaces "latest") | done | `bench.py publish`, test `test_publish_refuses_narrow_selections` |
| README benchmark section | done | `README.md` |
| First deployed dashboard with published data | done | <https://iamenr0s.github.io/docker-hardened-images/>, pages run 46782101949 |
## Phase 4 - architecture docs, security demonstrations, reproducibility

| Item | Status | Where |
|---|---|---|
| Architecture document with 17 Mermaid diagrams from the code (trust boundaries, controls, failure paths) | done | `docs/ARCHITECTURE.md`, `docs/architecture/*.mmd` |
| SVG/PNG exports | not committed (by choice) | all 17 render with mermaid-cli 12.2.0 (Phase 5 re-audit); GitHub renders the sources |
| Verification walkthrough for published images (14 demos) | done | `examples/verify/verify-image.sh`, `docs/SECURITY-DEMOS.md` |
| Go example: multi-stage build, read-only, no capabilities, non-root, glibc + CA checks | done | `examples/hardened-runtime/` |
| Shell-less troubleshooting guidance | done | `docs/SECURITY-DEMOS.md` |
| Controlled reproducibility builds and level-by-level comparison | done (Debian 12 micro amd64) | `benchmarks/repro.sh`, `benchmarks/repro_compare.py`, `docs/REPRODUCIBILITY.md` |
| Reproducibility fixes (timestamps, logs, shadow, hostname) | pending decision | `docs/REPRODUCIBILITY.md` (changes the release build) |
| Exact signing identity in README and `policies/cosign-verify.md` | done | executed as written |
## Phase 5 - release readiness audit: done (GO)

See [RELEASE-READINESS.md](RELEASE-READINESS.md) (re-audit of `77a8eb0`) and
[`evidence/phase5-reaudit/`](evidence/phase5-reaudit/). The SVG/PNG exports above stay
uncommitted by choice: GitHub renders the Mermaid sources, and all 17 render with mermaid-cli 12.2.0.
