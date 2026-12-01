# Architecture

How the hardened images are built, gated, published, signed, monitored and benchmarked, derived
from the code in this repository (the source of each diagram is listed below). Diagrams are
Mermaid (GitHub renders them in place); the editable sources are also kept as `.mmd` files in
[`docs/architecture/`](architecture/), and `render.sh` there exports them to SVG and PNG
([regenerating](#regenerating-the-diagrams)). The exports are not committed yet: rendering needs a
mermaid-cli download and a Chromium, which were not run in the environment these docs were written in.

Conventions:

- **Trust boundaries** are labelled subgraphs (GitHub-hosted runner, third-party services, consumers).
- **Security controls** are marked 🔒; **failure paths** are dashed arrows labelled `fail`.
- Only components that exist in this repository, or that its code calls, are shown.

| # | Diagram | Source of truth |
|---|---|---|
| 1 | [Overall system](#1-overall-system) | `.github/workflows/*.yml` |
| 2 | [Root filesystem bootstrapping](#2-root-filesystem-bootstrapping) | `images/common/build-rootfs-*.sh`, `images/*/Dockerfile` |
| 3 | [Full vs micro construction](#3-full-vs-micro-construction) | `images/*/Dockerfile`, `images/common/hardening.sh` |
| 4 | [Multi-distribution build](#4-multi-distribution-build) | `images/<distro>/<version>/env`, workflow matrices |
| 5 | [Multi-architecture build](#5-multi-architecture-build) | `release.yml` |
| 6 | [Security release lifecycle](#6-security-release-lifecycle) | `release.yml`, `nightly.yml`, `autoheal.yml` |
| 7 | [Automated dependency refresh](#7-automated-dependency-refresh) | `update-snapshot.yml`, `autoheal.yml`, `dependabot.yml`, `renovate.json` |
| 8 | [Vulnerability scanning and policy](#8-vulnerability-scanning-and-policy-enforcement) | `scripts/scan.sh`, `policies/` |
| 9 | [Continuous monitoring](#9-continuous-vulnerability-monitoring) | `rescan.yml` |
| 10 | [SBOM generation](#10-sbom-generation) | `scripts/sbom.sh` |
| 11 | [Cosign keyless signing](#11-cosign-keyless-signing) | `scripts/sign.sh`, `release.yml` |
| 12 | [Attestations](#12-attestation-generation-and-verification) | `scripts/sign.sh`, `examples/verify/` |
| 13 | [Build provenance](#13-build-provenance) | `release.yml` (`provenance: mode=max`) |
| 14 | [Benchmark execution](#14-benchmark-execution) | `benchmark.yml`, `benchmarks/bench.py` |
| 15 | [Historical metrics](#15-historical-metrics-collection) | `bench.py publish` |
| 16 | [Report generation](#16-report-generation) | `benchmarks/report.py`, `benchmarks/charts.py` |
| 17 | [GitHub Pages publication](#17-github-pages-publication) | `pages.yml`, `bench.py site` |

## 1. Overall system

```mermaid
flowchart LR
  subgraph GH["GitHub: repository and GitHub-hosted runners"]
    main[(main branch)]
    pr[pr.yml]
    rel[release.yml]
    nightly[nightly.yml]
    snap[update-snapshot.yml]
    heal[autoheal.yml]
    rescan[rescan.yml]
    badge[quay-pulls-badge.yml]
    bench[benchmark.yml]
    pages[pages.yml]
    badges[(badges branch)]
    bdata[(benchmark-data branch)]
  end
  subgraph EXT["Third-party services"]
    mirrors["Package sources: snapshot.debian.org,<br/>snapshot.ubuntu.com, dnf/yum repositories"]
    bases["Bootstrap images: Docker Hub, quay.io/centos"]
    hub[("Docker Hub iamenr0s/*-hardened")]
    quay[("Quay iamenr0s/*-hardened")]
    sig["Sigstore: Fulcio + Rekor"]
    dbs["Scanner DBs: grype, trivy"]
    ghpages[GitHub Pages]
  end
  subgraph USERS["Consumers"]
    user["docker / podman / Kubernetes:<br/>pull by digest, cosign verify"]
  end
  snap -->|daily snapshot PR| main
  main -->|pull requests| pr
  main -->|push| rel
  nightly -->|workflow_call| rel
  nightly -.->|fail| heal
  heal -->|PR| main
  rel --> bases
  rel --> mirrors
  rel -->|push images| hub
  rel -->|push images| quay
  rel -->|"🔒 keyless sign + attest"| sig
  rescan -->|scan published tags| hub
  rescan -->|scan published tags| quay
  rescan --> badges
  badge --> badges
  bench -->|read-only| hub
  bench -->|read-only| quay
  bench --> dbs
  bench -->|complete runs only| bdata
  pages -->|reads| bdata
  pages --> ghpages
  hub --> user
  quay --> user
  sig -.->|verify| user
```

Image publishing is concentrated in `release.yml` (registry credentials from the `release`
environment, `id-token: write` for keyless signing). The orphan `badges` and `benchmark-data`
branches are written by their own jobs and cannot trigger `release.yml`, which runs on pushes to
`main` only.

## 2. Root filesystem bootstrapping

```mermaid
flowchart TB
  subgraph DEB["deb family: build-rootfs-deb.sh (Debian, Ubuntu)"]
    d0{SNAPSHOT set?}
    d0 -->|yes| d0a["🔒 snapshot.debian.org / snapshot.ubuntu.com<br/>at the pinned timestamp, GPG verified"]
    d0 -->|no| d0b[live mirrors]
    d0a --> d1["debootstrap --variant=minbase<br/>+ ca-certificates, tzdata, netbase"]
    d0b --> d1
    d1 -.->|"fail (e.g. 503)"| d1r["retry 3x with backoff,<br/>then print debootstrap.log and fail"]
    d1 --> d2[apt sources pinned to the same snapshot]
    d2 --> d3["dpkg path-exclude: docs, man, locales"]
    d3 --> d4["strip docs, caches, logs, /tmp"]
    d4 --> d5["add user nonroot 65532:65532"]
    d5 --> d6["empty /etc/machine-id"]
    d6 --> d7[clamp mtimes to the snapshot epoch]
  end
  subgraph RPM["rpm family: build-rootfs-rpm.sh (Fedora, Alma, Rocky, CentOS, Oracle, Amazon)"]
    r0["EL: use the authoritative baseurl<br/>(mirrorlist disabled)"] --> r1["dnf --installroot with host repos:<br/>dnf, coreutils-single, glibc-minimal-langpack,<br/>filesystem, ca-certificates, tzdata, release package"]
    r1 --> r2["Fedora: /var/lib/rpm compat symlink"]
    r2 --> r3["update-ca-trust if the CA bundle is empty"]
    r3 --> r4["dnf clean, add user nonroot 65532"]
  end
  d7 --> up["Dockerfile: chroot apt-get upgrade<br/>(security + updates), remove resolv.conf"]
  r4 --> up2["Dockerfile: chroot dnf upgrade, remove resolv.conf"]
```

The deb family is pinned to a snapshot timestamp (`SNAPSHOT` in `images/<distro>/<version>/env`).
The RPM family has no public timestamp mirror and resolves current repositories at build time
(stated in `build-rootfs-rpm.sh`). Note the order: timestamps are clamped *before* the
`apt-get upgrade` step, which is why rebuilds differ in file times ([REPRODUCIBILITY.md](REPRODUCIBILITY.md)).

## 3. Full vs micro construction

```mermaid
flowchart LR
  boot["bootstrap stage<br/>(official distro image)"] --> rootfs["rootfs built and upgraded"]
  rootfs --> hf["harden-full: hardening.sh full"]
  rootfs --> hm["harden-micro: hardening.sh micro"]
  hf --> c1["🔒 strip all setuid/setgid bits<br/>🔒 remove curl, wget, nc, netcat, telnet<br/>🔒 lock root"]
  hm --> c1m["same as full, plus:"]
  c1m --> c2["🔒 remove apt/dpkg or dnf/dnf5/yum/rpm,<br/>keep the package database for scanners<br/>🔒 remove shells, login tools, perl (deb)"]
  c1 --> full["FROM scratch: full<br/>root, CMD bash (for build stages)"]
  c2 --> micro["FROM scratch: micro<br/>USER 65532:65532, WORKDIR /home/nonroot<br/>(runtime base)"]
```

Only the hardened rootfs is copied into a `FROM scratch` image; tooling from the bootstrap stage
never reaches the published image. `tests/<distro>/{full,micro}.yaml` (container-structure-test,
run in `pr.yml`) assert these properties.

## 4. Multi-distribution build

```mermaid
flowchart TB
  env["images/DISTRO/VERSION/env<br/>SUITE, VERSION, SNAPSHOT, EXTRA_TAGS"] --> df["images/DISTRO/Dockerfile"]
  common["images/common/: build-rootfs-deb.sh,<br/>build-rootfs-rpm.sh, hardening.sh"] --> df
  df --> b1["deb bootstrap FROM:<br/>debian:SUITE-slim, ubuntu:SUITE"]
  df --> b2["rpm bootstrap FROM: fedora:V, almalinux:V,<br/>rockylinux/rockylinux:V, quay.io/centos/centos:streamV,<br/>oraclelinux:V, amazonlinux:V"]
  b1 --> out["DISTRO-hardened:VERSION-full and -micro"]
  b2 --> out
  matrix["workflow matrices (pr.yml, release.yml, rescan.yml):<br/>8 distros, 19 versions, 2 flavors = 38 images"] --> out
  bm["benchmarks/matrix.yaml<br/>(checked against every env file)"] -.-> out
```

## 5. Multi-architecture build

```mermaid
flowchart LR
  subgraph RUNNER["GitHub-hosted runner: ubuntu-latest, or ubuntu-24.04-arm for Ubuntu rows"]
    q["🔒 QEMU binfmt image pinned by digest"] --> bx[docker buildx]
    bx --> g1["pre-push gate linux/amd64:<br/>scripts/scan.sh (grype + trivy)"]
    bx --> g2["pre-push gate linux/arm64:<br/>grype --fail-on high --only-fixed"]
    g1 -->|pass| push["build-push-action: linux/amd64 + linux/arm64,<br/>provenance: mode=max"]
    g2 -->|pass| push
    g1 -.->|fail| stop[nothing is pushed]
    g2 -.->|fail| stop
  end
  push --> idx["image index (one digest):<br/>2 platform images + 2 attestation manifests"]
  idx --> hub[(Docker Hub)]
  idx --> quay[(Quay)]
```

Ubuntu rows build on native arm runners because QEMU user-mode emulation intermittently segfaulted
in glibc's `ldconfig` (comment in `release.yml`).

## 6. Security release lifecycle

```mermaid
sequenceDiagram
  autonumber
  participant T as Trigger - push to main, nightly 02.17 UTC or manual
  participant R as release.yml job (environment release)
  participant S as grype + trivy
  participant H as Docker Hub + Quay
  participant F as Sigstore (Fulcio, Rekor)
  T->>R: one job per distro, version, flavor (concurrency group release-publish)
  R->>R: build amd64 and arm64 (SOURCE_DATE_EPOCH from SNAPSHOT)
  R->>S: 🔒 gate: no fixable High/Critical (policies/grype.yaml, trivy.yaml)
  alt gate fails
    S-->>R: fail: the job stops, nothing is pushed
  end
  R->>H: push the multi-arch index (+ buildx provenance)
  R->>R: syft SBOM of the pushed digest (SPDX + CycloneDX)
  R->>F: 🔒 OIDC token for a short-lived certificate (release.yml@refs/heads/main)
  R->>H: cosign sign + attest SPDX in both registries (retried)
  R->>H: 🔒 cosign verify before the job ends
  Note over T,R: a failed nightly run calls autoheal.yml, which opens a snapshot-bump PR
```

`release.yml` skips a push whose head commit is the automated snapshot bump (the nightly run
publishes it) and pushes that only touch files listed in `paths-ignore`.

## 7. Automated dependency refresh

```mermaid
flowchart LR
  c1["update-snapshot.yml, daily 01:00 UTC"] -->|"bump SNAPSHOT in deb-family env files"| prs[pull request]
  c2["autoheal.yml (nightly failure)"] -->|bump snapshot to now| prs
  c3["Dependabot weekly:<br/>GitHub Actions, Debian base image"] --> prs
  c4["Renovate: config:recommended"] --> prs
  ap["renovate-auto-approve.yml:<br/>approves renovate[bot] and github-actions[bot] PRs"] -.-> prs
  prs --> gate["🔒 pr.yml: lint, 38 builds, structure tests,<br/>SBOM, grype + trivy gate, dockle"]
  gate -->|pass| merge["auto-merge (snapshot PRs)"]
  gate -.->|fail| hold[PR stays open]
  merge --> rel["release.yml / nightly rebuild:<br/>gated, signed publish"]
```

## 8. Vulnerability scanning and policy enforcement

```mermaid
flowchart TB
  img[built image] --> g["grype --config policies/grype.yaml<br/>--only-fixed --fail-on high"]
  img --> t["trivy: HIGH,CRITICAL, --ignore-unfixed,<br/>scanners vuln + secret"]
  pol["policies/grype.yaml: reviewed ignore list"] --> g
  g -->|pass| ok[publish allowed]
  t -->|pass| ok
  g -.->|"fail: fixable High/Critical"| no[job fails]
  t -.->|fail| no
  where["runs in pr.yml (amd64), release.yml pre-push<br/>(amd64 full gate, arm64 grype), rescan.yml (published)"] -.-> g
```

The gate blocks *fixable* High/Critical findings only; unfixed findings stay in the images and are
reported by the benchmark ([METHODOLOGY.md](METHODOLOGY.md)).

## 9. Continuous vulnerability monitoring

```mermaid
flowchart LR
  cron["rescan.yml, every 6 h"] --> m["matrix: registry (Docker Hub, Quay) x published tags"]
  m --> s["grype gate on the published tag<br/>(same policy, current DB)"]
  s -->|new findings| iss["🔒 open a labelled security issue<br/>(issues: write, job-scoped)"]
  s -.->|"no report (registry or network error)"| warn[warning only, no issue]
  s -->|Quay rows| bj[CVE badge JSON]
  bj --> pub[publish-badges job]
  pub --> br[(badges branch)]
```

## 10. SBOM generation

```mermaid
flowchart LR
  d[pushed image digest] --> sy["syft (pinned version)"]
  sy --> spdx[SPDX JSON]
  sy --> cdx[CycloneDX JSON]
  spdx -->|"cosign attest --type spdxjson"| att[(OCI referrer of the image)]
  spdx --> a["workflow artifact sbom-DISTRO-VERSION-FLAVOR"]
  cdx --> a
  pr["pr.yml: scripts/sbom.sh on the local build"] --> local[SBOM for review]
```

## 11. Cosign keyless signing

```mermaid
sequenceDiagram
  participant J as release.yml job (id-token write)
  participant O as GitHub OIDC
  participant F as Fulcio
  participant R as Rekor
  participant G as Registry (Docker Hub / Quay)
  J->>O: request an ID token (audience sigstore)
  O-->>J: token naming repository, workflow ref and run
  J->>F: ephemeral public key + token
  F-->>J: short-lived certificate, SAN .../.github/workflows/release.yml@refs/heads/main
  J->>R: 🔒 record the signature in the transparency log
  J->>G: Sigstore bundle v0.3 stored as an OCI referrer of the index digest
  J->>G: 🔒 cosign verify (sign.sh: identity regexp + issuer)
  Note over J,G: no long-lived signing key exists
```

`scripts/sign.sh` verifies with an identity *regexp*. Consumers should pin the exact identity
([SECURITY-DEMOS.md](SECURITY-DEMOS.md), `examples/verify/verify-image.sh`).

## 12. Attestation generation and verification

```mermaid
flowchart LR
  spdx[SPDX SBOM] --> att["cosign attest --type spdxjson<br/>(same keyless identity)"]
  att --> ref["referrer bundle, predicate https://spdx.dev/Document"]
  sig[cosign sign] --> ref2["referrer bundle, predicate https://sigstore.dev/cosign/sign/v1"]
  ref --> idx[image index digest]
  ref2 --> idx
  v1["consumer: cosign verify-attestation --type spdxjson,<br/>exact identity + issuer"] --> ref
  v2["consumer: cosign verify, exact identity,<br/>then require a cosign/sign/v1 bundle"] --> ref2
```

cosign v3 `verify` also reports the SPDX attestation bundle as a verified signature, so a strict
check must require the `cosign/sign/v1` bundle explicitly (observed; see ENGINEERING-EVIDENCE.md).

## 13. Build provenance

```mermaid
flowchart LR
  bk["BuildKit via build-push-action,<br/>provenance: mode=max"] --> am["attestation manifest per platform<br/>(in-toto, https://slsa.dev/provenance/v1)"]
  am --> idx[image index]
  idx -->|digest covered by| sig["🔒 cosign signature"]
  am -.->|not separately signed| note["integrity bound to the signed index;<br/>no independent authenticity"]
```

The provenance names the builder (the GitHub Actions run), the frontend, the resolved base images
with digests and the build timestamps. Because of the timestamps, every rebuild produces a new
index digest. It is not signed on its own, so the benchmark reports it as `present_unverified`.

## 14. Benchmark execution

```mermaid
flowchart LR
  in["schedule Sun 05:23 or dispatch<br/>(inputs validated by bench.py plan)"] --> prep["prepare (contents: read):<br/>pinned tools, DBs downloaded once"]
  prep -->|"bench-db, sha256 as job output"| s1["scan shards: distro x arch,<br/>at most 4 in parallel"]
  s1 -->|"🔒 --expect-db: refuse any other DB snapshot"| res[results + raw evidence]
  res --> rep["report: merge, missing shard = failed results,<br/>schema validation, job summary"]
  s1 -.->|"fail / timeout"| rep
  rep -->|complete| pub[publish gate]
  rep -.->|partial or failed| red["red workflow, not published"]
```

Read-only towards registries; not called by, and not calling, the release workflows.
Details: [BENCHMARKS.md](BENCHMARKS.md).

## 15. Historical metrics collection

```mermaid
flowchart LR
  run[complete run] --> chk{"🔒 schema-valid, complete,<br/>DB-consistent, newer,<br/>scheduled scope?"}
  chk -->|yes| w["benchmark-data branch:<br/>latest/ replaced,<br/>history/runs.jsonl appended, last 52 kept"]
  chk -.->|no| keep[published data unchanged]
  w --> commit["one commit per run<br/>(publish job only: contents: write,<br/>BENCHMARK_PUBLISH=true)"]
```

## 16. Report generation

```mermaid
flowchart LR
  rj[per-image result.json] --> rb["report.build:<br/>latest.json (schema), latest.csv, summary.md"]
  rb --> ch["charts.build:<br/>SVG charts + report.md (deterministic, escaped)"]
  hist[history/runs.jsonl] --> ch
  rb --> art[benchmark-report artifact]
  ch --> art
  ch --> site["dashboard charts/"]
```

## 17. GitHub Pages publication

```mermaid
flowchart LR
  t["pages.yml: Sun 07:47, push to site/, dispatch<br/>(only when BENCHMARK_PAGES=true)"] --> b["build (contents: read):<br/>checkout main + benchmark-data"]
  b --> s["bench.py site:<br/>🔒 validated data, CSP, no HTML sinks"]
  s -.->|"invalid data: build fails"| keep[previous deployment stays]
  s --> up[upload-pages-artifact]
  up --> d["deploy (pages: write, id-token: write),<br/>environment github-pages"]
  d --> gp["https://OWNER.github.io/REPO/"]
```

## Regenerating the diagrams

The `.mmd` files in `docs/architecture/` are extracted from this document
(`python3 docs/architecture/extract.py`), and the SVG/PNG files are rendered from them with
`@mermaid-js/mermaid-cli` and a local Chromium:

```bash
python3 docs/architecture/extract.py          # docs/ARCHITECTURE.md -> NN-name.mmd
cd docs/architecture && ./render.sh            # .mmd -> .svg + .png (needs Node and Chromium)
```
