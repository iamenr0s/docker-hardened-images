# Benchmarks

Compares official upstream images with this project's hardened images: digests, size, packages,
grype and trivy findings (independently), runtime hardening and signature/attestation verification.
Definitions, fairness controls and limitations: [docs/METHODOLOGY.md](../docs/METHODOLOGY.md).

## Prerequisites

Pinned tools on `PATH` (or in `BENCH_TOOLS_DIR`); a run refuses to start if versions differ:

| Tool | Version | Pinned in |
|---|---|---|
| syft / grype / trivy | from `SYFT_VERSION` / `GRYPE_VERSION` / `TRIVY_VERSION` | `.github/workflows/release.yml` |
| cosign | `tools.cosign` | `matrix.yaml` (the version `sigstore/cosign-installer` v4.1.4 installs) |
| crane | `tools.crane` | `matrix.yaml` |

Python 3.10+ with `pip install --require-hashes -r benchmarks/requirements.txt` (PyYAML, jsonschema;
binary wheels exist for CPython 3.10-3.14 - newer interpreters fall back to a Rust build of `rpds-py`).
No Docker daemon and no registry credentials are needed: images are read anonymously over the registry API.

Vulnerability DBs and scratch space live in `~/.cache/dhi-benchmark` (`BENCH_CACHE`, about 7 GB:
grype ~3.5 GB, trivy incl. Java DB ~3.3 GB). `TMPDIR` is pointed there because a small `/tmp` tmpfs
is not enough.

## Usage

```bash
make benchmark                                   # enabled matrix targets, amd64
make benchmark DISTRO=debian VERSION=12          # one target (also runs disabled targets)
make benchmark ARCH=arm64 VARIANT=hardened-micro # narrow arch / variants
make benchmark-all                               # enabled targets, amd64 + arm64
make benchmark-report BENCH_RUN=benchmarks/results/<run_id>   # rebuild reports, no rescanning
make benchmark-check-refs ARCH=all               # resolve every matrix ref (registry HEAD requests)
make benchmark-test                              # matrix validation + unit + offline integration tests

python3 benchmarks/bench.py run --reuse-db ...   # rescan with the cached DB snapshot
python3 benchmarks/bench.py validate [latest.json]
```

Variables: `BENCH_OUT` (results root, default `benchmarks/results`), `BENCH_CACHE`, `BENCH_TOOLS_DIR`.
Exit codes of `run` and `merge`: `0` complete, `3` partial, `1` failed, `2` usage/setup error.

## CI

`.github/workflows/benchmark.yml` runs the same code weekly and on demand, split into shards:
`plan` (validate the selection) → `prepare-db` (download the scanner DBs once) → `run --reuse-db
--expect-db` per shard → `merge` (missing images become `failed` results) → `publish` (complete runs
only, to the `benchmark-data` branch). Operations, retention and costs: [docs/BENCHMARKS.md](../docs/BENCHMARKS.md).

## Layout

| Path | Purpose |
|---|---|
| `matrix.yaml` | upstream refs per maintained distro/version; hardened refs derived from `images/*/*/env` |
| `bench.py` | orchestration: digests, tool runs, raw evidence, per-image `result.json` |
| `metrics.py` | pure parsing/normalisation of syft, grype, trivy, cosign and registry data |
| `report.py` | `latest.json` / `latest.csv` / `summary.md`, comparisons, run status, schema validation |
| `schemas/results.schema.json` | versioned results schema |
| `fixtures/` | **synthetic** scanner outputs for tests (see [fixtures/README.md](fixtures/README.md)) |
| `tests/` | unittest suite; `fake_tool.py` replaces the tools for offline integration tests |

Lint: `uvx ruff@0.17.6 check benchmarks && uvx ruff@0.17.6 format --check benchmarks` (config: `ruff.toml`).
