DISTRO   ?= debian
VERSION  ?= 12
FLAVOR   ?= micro
IMAGE    ?= $(DISTRO)-hardened:$(VERSION)-$(FLAVOR)
REGISTRIES ?= docker.io/CHANGEME/$(DISTRO)-hardened quay.io/CHANGEME/$(DISTRO)-hardened

export REGISTRIES

# Benchmarks (see docs/METHODOLOGY.md). DISTRO/VERSION only narrow a benchmark when
# given on the command line, so their build defaults above never silently filter it.
PYTHON   ?= python3
ARCH     ?= amd64
BENCH     = $(if $(BENCH_TOOLS_DIR),BENCH_TOOLS_DIR=$(BENCH_TOOLS_DIR)) $(PYTHON) benchmarks/bench.py \
            $(if $(BENCH_OUT),--out $(BENCH_OUT)) $(if $(BENCH_CACHE),--cache $(BENCH_CACHE))
BENCH_SEL = $(if $(filter command line,$(origin DISTRO)),--distro $(DISTRO)) \
            $(if $(filter command line,$(origin VERSION)),--version $(VERSION)) \
            $(foreach v,$(VARIANT),--variant $(v))

.PHONY: help lint build test sbom scan sign push all \
        benchmark benchmark-all benchmark-report benchmark-test benchmark-check-refs \
        benchmark-charts benchmark-site

help:            ## Show this help
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-20s %s\n", $$1, $$2}'

lint:            ## Lint Dockerfiles with hadolint
	hadolint --config .hadolint.yaml images/$(DISTRO)/Dockerfile

build:           ## Build image locally (host arch)
	scripts/build.sh $(DISTRO) $(VERSION) $(FLAVOR)

test: build      ## Run container-structure-tests
	container-structure-test test \
	  --image $(firstword $(REGISTRIES)):$(VERSION)-$(FLAVOR) \
	  --config tests/$(DISTRO)/$(FLAVOR).yaml

sbom:            ## Generate SBOMs with syft
	scripts/sbom.sh $(firstword $(REGISTRIES)):$(VERSION)-$(FLAVOR) sbom

scan:            ## Scan with grype + trivy (fails on fixable High/Critical)
	scripts/scan.sh $(firstword $(REGISTRIES)):$(VERSION)-$(FLAVOR)

push:            ## Build multi-arch and push to all registries
	scripts/build.sh $(DISTRO) $(VERSION) $(FLAVOR) --push

all: lint build test sbom scan   ## Full local pipeline

benchmark:       ## Benchmark enabled targets vs upstream (narrow: DISTRO= VERSION= ARCH= VARIANT=)
	$(BENCH) run --arch $(ARCH) $(BENCH_SEL)

benchmark-all:   ## Benchmark enabled targets on every architecture they are built for
	$(BENCH) run --arch all $(BENCH_SEL)

benchmark-report: ## Rebuild reports from existing results without rescanning (BENCH_RUN=<run dir>)
	$(BENCH) report $(BENCH_RUN)

benchmark-test:  ## Validate the benchmark matrix and run its unit + offline integration tests
	$(BENCH) validate-matrix
	$(PYTHON) -m unittest discover -s benchmarks/tests

benchmark-check-refs: ## Resolve every matrix image reference (ARCH=amd64|arm64|all)
	$(BENCH) check-refs --arch $(ARCH)

benchmark-charts: ## SVG charts + report.md for one run (BENCH_RUN=<run dir>)
	$(if $(BENCH_RUN),,$(error set BENCH_RUN=benchmarks/results/<run_id>))
	$(BENCH) charts --latest $(BENCH_RUN)/latest.json --out $(BENCH_RUN)/charts

benchmark-site:  ## Build the dashboard locally (BENCH_DATA=<benchmark-data checkout>, output benchmarks/results/site)
	$(if $(BENCH_DATA),,$(error set BENCH_DATA=<directory with latest/ and history/>))
	$(BENCH) site --data-dir $(BENCH_DATA) --out benchmarks/results/site --preview "Local build - not the published dashboard"
