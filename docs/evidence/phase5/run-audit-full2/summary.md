# Benchmark summary - run audit-full2

- **Status:** complete
- **Started / finished (UTC):** 2026-12-01T02:51:52Z / 2026-12-01T03:09:23Z
- **Commit:** 776c2c0ed7fbc1f0c53a96b07d42aeaef6bd2f14 (dirty working tree)
- **Tools:** cosign v3.1.5, crane v0.22.1, grype v0.115.0, syft v1.46.0, trivy v0.72.0
- **Grype DB:** v6.1.10 built 2026-11-30T06:29:54Z (sha256:c9a56ab96bee5486a9eedb395cc92fe0e29d7487d1d07baac00d94d2daa9de3b)
- **Trivy DB:** v2 updated 2026-11-30T13:07:49.908137254Z (sha256:0b0ccf1e6b383f1714e95a0d707fe6629acc17ede1e5fd7900cfdf65f9823395)
- **Same DB snapshot for every image:** yes

Severity columns are critical/high/medium/low/negligible/unknown. `_failed_`, `_unavailable_`, `_unsupported_` and `_skipped_` mean the metric was **not measured** - they are never zero. Zero reported findings do not mean an image is free of vulnerabilities. See `docs/METHODOLOGY.md` in the source repository for definitions and limitations.

## almalinux 9 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/almalinux:9 | docker.io/library/almalinux:9-minimal | quay.io/iamenr0s/almalinux-hardened:9-full | quay.io/iamenr0s/almalinux-hardened:9-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:02df05719ef2... | sha256:4af44be4e5e2... | sha256:6da2722e9a73... | sha256:ee99803d4713... |
| Image created (age days) | 2026-11-16T21:44:57.882663708Z (14.2) | 2026-11-16T21:44:54.600142845Z (14.2) | 2026-11-30T17:58:33.757138455Z (0.4) | 2026-11-30T18:09:14.05289967Z (0.4) |
| Compressed size | 71.7 MB | 36.2 MB | 52.6 MB | 51.3 MB |
| Uncompressed size | 193.6 MB | 94.2 MB | 144.9 MB | 141.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 166 | 102 | 127 | 127 |
| Grype findings | 583 | 211 | 301 | 301 |
| Grype unique IDs | 386 | 145 | 181 | 181 |
| Grype by severity | 0/26/231/322/4/0 | 0/19/98/94/0/0 | 0/10/164/127/0/0 | 0/10/164/127/0/0 |
| Grype fixable | 34 | 29 | 0 | 0 |
| Grype release-policy view | 20 | 15 | 0 | 0 |
| Trivy findings | 34 | 29 | 0 | 0 |
| Trivy unique IDs | 29 | 24 | 0 | 0 |
| Trivy by severity | 0/34/0/0/0/0 | 0/29/0/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Trivy fixable | 34 | 29 | 0 | 0 |
| Runs as root | True | True | True | False |
| Shells | bash, sh | bash, sh | bash, sh | none |
| Package managers | dnf, dnf-3, rpm, yum | microdnf, rpm | dnf, dnf-3, rpm | none |
| Network tools | curl | curl | none | none |
| setuid / setgid files | 8 / 2 | 3 / 0 | 0 / 0 | 0 / 0 |
| Package metadata kept | True | True | True | True |
| Root account locked | True | True | True | True |
| Cosign signature | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Cosign SBOM attestation | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Provenance (in-index) | present_unverified | present_unverified | present_unverified | present_unverified |
| Other in-index attestations | https://slsa.dev/provenance/v0.2, https://spdx.dev/Document | https://slsa.dev/provenance/v0.2, https://spdx.dev/Document | https://slsa.dev/provenance/v1 | https://slsa.dev/provenance/v1 |

**Official standard vs hardened full (build-stage equivalents)** - ok

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 71694146 | 52635917 | +26.6% |
| uncompressed_size_bytes | 193624296 | 144878105 | +25.2% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 583 | 301 | +48.4% |
| grype_unique_ids | 386 | 181 | +53.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 26 | 10 | +61.5% |
| grype_fixable | 34 | 0 | +100.0% |
| grype_policy_findings | 20 | 0 | +100.0% |
| trivy_findings | 34 | 0 | +100.0% |
| trivy_unique_ids | 29 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 34 | 0 | +100.0% |
| trivy_fixable | 34 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 36247391 | 51299204 | -41.5% |
| uncompressed_size_bytes | 94218214 | 141159105 | -49.8% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 102 | 127 | -24.5% |
| grype_findings | 211 | 301 | -42.6% |
| grype_unique_ids | 145 | 181 | -24.8% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 19 | 10 | +47.4% |
| grype_fixable | 29 | 0 | +100.0% |
| grype_policy_findings | 15 | 0 | +100.0% |
| trivy_findings | 29 | 0 | +100.0% |
| trivy_unique_ids | 24 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 29 | 0 | +100.0% |
| trivy_fixable | 29 | 0 | +100.0% |
| setuid_count | 3 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 71694146 | 51299204 | +28.4% |
| uncompressed_size_bytes | 193624296 | 141159105 | +27.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 583 | 301 | +48.4% |
| grype_unique_ids | 386 | 181 | +53.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 26 | 10 | +61.5% |
| grype_fixable | 34 | 0 | +100.0% |
| grype_policy_findings | 20 | 0 | +100.0% |
| trivy_findings | 34 | 0 | +100.0% |
| trivy_unique_ids | 29 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 34 | 0 | +100.0% |
| trivy_fixable | 34 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

## almalinux 9 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/almalinux:9 | docker.io/library/almalinux:9-minimal | quay.io/iamenr0s/almalinux-hardened:9-full | quay.io/iamenr0s/almalinux-hardened:9-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:02df05719ef2... | sha256:4af44be4e5e2... | sha256:6da2722e9a73... | sha256:ee99803d4713... |
| Image created (age days) | 2026-11-16T21:45:16.985987064Z (14.2) | 2026-11-16T21:45:56.281089692Z (14.2) | 2026-11-30T18:03:32.799886386Z (0.4) | 2026-11-30T18:14:11.715293993Z (0.4) |
| Compressed size | 70.5 MB | 34.7 MB | 51.1 MB | 49.8 MB |
| Uncompressed size | 210.7 MB | 96.6 MB | 149.9 MB | 146.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 166 | 102 | 127 | 127 |
| Grype findings | 583 | 211 | 301 | 301 |
| Grype unique IDs | 386 | 145 | 181 | 181 |
| Grype by severity | 0/26/231/322/4/0 | 0/19/98/94/0/0 | 0/10/164/127/0/0 | 0/10/164/127/0/0 |
| Grype fixable | 34 | 29 | 0 | 0 |
| Grype release-policy view | 20 | 15 | 0 | 0 |
| Trivy findings | 34 | 29 | 0 | 0 |
| Trivy unique IDs | 29 | 24 | 0 | 0 |
| Trivy by severity | 0/34/0/0/0/0 | 0/29/0/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Trivy fixable | 34 | 29 | 0 | 0 |
| Runs as root | True | True | True | False |
| Shells | bash, sh | bash, sh | bash, sh | none |
| Package managers | dnf, dnf-3, rpm, yum | microdnf, rpm | dnf, dnf-3, rpm | none |
| Network tools | curl | curl | none | none |
| setuid / setgid files | 8 / 2 | 3 / 0 | 0 / 0 | 0 / 0 |
| Package metadata kept | True | True | True | True |
| Root account locked | True | True | True | True |
| Cosign signature | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Cosign SBOM attestation | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Provenance (in-index) | present_unverified | present_unverified | present_unverified | present_unverified |
| Other in-index attestations | https://slsa.dev/provenance/v0.2, https://spdx.dev/Document | https://slsa.dev/provenance/v0.2, https://spdx.dev/Document | https://slsa.dev/provenance/v1 | https://slsa.dev/provenance/v1 |

**Official standard vs hardened full (build-stage equivalents)** - ok

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 70521475 | 51065578 | +27.6% |
| uncompressed_size_bytes | 210658916 | 149917822 | +28.8% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 583 | 301 | +48.4% |
| grype_unique_ids | 386 | 181 | +53.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 26 | 10 | +61.5% |
| grype_fixable | 34 | 0 | +100.0% |
| grype_policy_findings | 20 | 0 | +100.0% |
| trivy_findings | 34 | 0 | +100.0% |
| trivy_unique_ids | 29 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 34 | 0 | +100.0% |
| trivy_fixable | 34 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 34691843 | 49752295 | -43.4% |
| uncompressed_size_bytes | 96570933 | 146177987 | -51.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 102 | 127 | -24.5% |
| grype_findings | 211 | 301 | -42.6% |
| grype_unique_ids | 145 | 181 | -24.8% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 19 | 10 | +47.4% |
| grype_fixable | 29 | 0 | +100.0% |
| grype_policy_findings | 15 | 0 | +100.0% |
| trivy_findings | 29 | 0 | +100.0% |
| trivy_unique_ids | 24 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 29 | 0 | +100.0% |
| trivy_fixable | 29 | 0 | +100.0% |
| setuid_count | 3 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 70521475 | 49752295 | +29.4% |
| uncompressed_size_bytes | 210658916 | 146177987 | +30.6% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 583 | 301 | +48.4% |
| grype_unique_ids | 386 | 181 | +53.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 26 | 10 | +61.5% |
| grype_fixable | 34 | 0 | +100.0% |
| grype_policy_findings | 20 | 0 | +100.0% |
| trivy_findings | 34 | 0 | +100.0% |
| trivy_unique_ids | 29 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 34 | 0 | +100.0% |
| trivy_fixable | 34 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

## debian 12 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/debian:12 | docker.io/library/debian:12-slim | quay.io/iamenr0s/debian-hardened:12-full | quay.io/iamenr0s/debian-hardened:12-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:1d04200c2ece... | sha256:e67eeead736f... | sha256:bd26f158eccb... | sha256:ffc14911a22d... |
| Image created (age days) | 2026-11-23T00:00:00Z (8.1) | 2026-11-23T00:00:00Z (8.1) | 2026-11-29T23:58:24Z (1.1) | 2026-11-29T23:58:24Z (1.1) |
| Compressed size | 48.5 MB | 28.2 MB | 32.1 MB | 28.8 MB |
| Uncompressed size | 116.6 MB | 74.9 MB | 81.7 MB | 71.7 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 88 | 88 | 92 | 92 |
| Grype findings | 241 | 241 | 242 | 242 |
| Grype unique IDs | 110 | 110 | 111 | 111 |
| Grype by severity | 2/52/97/18/68/4 | 2/52/97/18/68/4 | 2/53/96/18/70/3 | 2/53/96/18/70/3 |
| Grype fixable | 11 | 11 | 0 | 0 |
| Grype release-policy view | 11 | 11 | 0 | 0 |
| Trivy findings | 254 | 254 | 255 | 255 |
| Trivy unique IDs | 122 | 122 | 123 | 123 |
| Trivy by severity | 1/38/109/91/0/15 | 1/38/109/91/0/15 | 1/32/110/97/0/15 | 1/32/110/97/0/15 |
| Trivy fixable | 11 | 11 | 0 | 0 |
| Runs as root | True | True | True | False |
| Shells | bash, dash, sh | bash, dash, sh | bash, dash, sh | none |
| Package managers | apt, apt-get, dpkg | apt, apt-get, dpkg | apt, apt-get, dpkg | none |
| Network tools | none | none | none | none |
| setuid / setgid files | 8 / 3 | 8 / 3 | 0 / 0 | 0 / 0 |
| Package metadata kept | True | True | True | True |
| Root account locked | True | True | True | True |
| Cosign signature | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Cosign SBOM attestation | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Provenance (in-index) | not_found | not_found | present_unverified | present_unverified |
| Other in-index attestations | https://spdx.dev/Document | https://spdx.dev/Document | https://slsa.dev/provenance/v1 | https://slsa.dev/provenance/v1 |

**Official standard vs hardened full (build-stage equivalents)** - ok

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 48526379 | 32091356 | +33.9% |
| uncompressed_size_bytes | 116607244 | 81661536 | +30.0% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 241 | 242 | -0.4% |
| grype_unique_ids | 110 | 111 | -0.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 52 | 53 | -1.9% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 254 | 255 | -0.4% |
| trivy_unique_ids | 122 | 123 | -0.8% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 38 | 32 | +15.8% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28247960 | 28835620 | -2.1% |
| uncompressed_size_bytes | 74867382 | 71732187 | +4.2% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 241 | 242 | -0.4% |
| grype_unique_ids | 110 | 111 | -0.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 52 | 53 | -1.9% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 254 | 255 | -0.4% |
| trivy_unique_ids | 122 | 123 | -0.8% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 38 | 32 | +15.8% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 48526379 | 28835620 | +40.6% |
| uncompressed_size_bytes | 116607244 | 71732187 | +38.5% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 241 | 242 | -0.4% |
| grype_unique_ids | 110 | 111 | -0.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 52 | 53 | -1.9% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 254 | 255 | -0.4% |
| trivy_unique_ids | 122 | 123 | -0.8% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 38 | 32 | +15.8% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

## debian 12 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/debian:12 | docker.io/library/debian:12-slim | quay.io/iamenr0s/debian-hardened:12-full | quay.io/iamenr0s/debian-hardened:12-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:1d04200c2ece... | sha256:e67eeead736f... | sha256:bd26f158eccb... | sha256:ffc14911a22d... |
| Image created (age days) | 2026-11-23T00:00:00Z (8.1) | 2026-11-23T00:00:00Z (8.1) | 2026-11-29T23:58:24Z (1.1) | 2026-11-29T23:58:24Z (1.1) |
| Compressed size | 48.4 MB | 28.1 MB | 32.0 MB | 28.8 MB |
| Uncompressed size | 139.0 MB | 97.2 MB | 104.0 MB | 93.0 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 88 | 88 | 92 | 92 |
| Grype findings | 241 | 241 | 242 | 242 |
| Grype unique IDs | 110 | 110 | 111 | 111 |
| Grype by severity | 2/52/97/18/68/4 | 2/52/97/18/68/4 | 2/53/96/18/70/3 | 2/53/96/18/70/3 |
| Grype fixable | 11 | 11 | 0 | 0 |
| Grype release-policy view | 11 | 11 | 0 | 0 |
| Trivy findings | 254 | 254 | 255 | 255 |
| Trivy unique IDs | 122 | 122 | 123 | 123 |
| Trivy by severity | 1/38/109/91/0/15 | 1/38/109/91/0/15 | 1/32/110/97/0/15 | 1/32/110/97/0/15 |
| Trivy fixable | 11 | 11 | 0 | 0 |
| Runs as root | True | True | True | False |
| Shells | bash, dash, sh | bash, dash, sh | bash, dash, sh | none |
| Package managers | apt, apt-get, dpkg | apt, apt-get, dpkg | apt, apt-get, dpkg | none |
| Network tools | none | none | none | none |
| setuid / setgid files | 8 / 3 | 8 / 3 | 0 / 0 | 0 / 0 |
| Package metadata kept | True | True | True | True |
| Root account locked | True | True | True | True |
| Cosign signature | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Cosign SBOM attestation | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Provenance (in-index) | not_found | not_found | present_unverified | present_unverified |
| Other in-index attestations | https://spdx.dev/Document | https://spdx.dev/Document | https://slsa.dev/provenance/v1 | https://slsa.dev/provenance/v1 |

**Official standard vs hardened full (build-stage equivalents)** - ok

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 48412261 | 32008074 | +33.9% |
| uncompressed_size_bytes | 138981529 | 104025082 | +25.1% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 241 | 242 | -0.4% |
| grype_unique_ids | 110 | 111 | -0.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 52 | 53 | -1.9% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 254 | 255 | -0.4% |
| trivy_unique_ids | 122 | 123 | -0.8% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 38 | 32 | +15.8% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28144305 | 28786033 | -2.3% |
| uncompressed_size_bytes | 97241705 | 92974044 | +4.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 241 | 242 | -0.4% |
| grype_unique_ids | 110 | 111 | -0.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 52 | 53 | -1.9% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 254 | 255 | -0.4% |
| trivy_unique_ids | 122 | 123 | -0.8% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 38 | 32 | +15.8% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 48412261 | 28786033 | +40.5% |
| uncompressed_size_bytes | 138981529 | 92974044 | +33.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 241 | 242 | -0.4% |
| grype_unique_ids | 110 | 111 | -0.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 52 | 53 | -1.9% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 254 | 255 | -0.4% |
| trivy_unique_ids | 122 | 123 | -0.8% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 38 | 32 | +15.8% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

## fedora 44 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/fedora:44 | registry.fedoraproject.org/fedora-minimal:44 | quay.io/iamenr0s/fedora-hardened:44-full | quay.io/iamenr0s/fedora-hardened:44-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:15da97ed9aa9... | sha256:697850cdd575... | sha256:007bab9b89fb... | sha256:0a2170706727... |
| Image created (age days) | 2026-11-02T20:43:44.182986066Z (28.3) | 2026-11-30T05:47:26.613632644Z (0.9) | 2026-11-30T17:58:34.734065533Z (0.4) | 2026-11-30T17:58:42.638924295Z (0.4) |
| Compressed size | 69.8 MB | 56.8 MB | 38.5 MB | 36.9 MB |
| Uncompressed size | 185.5 MB | 137.8 MB | 90.3 MB | 86.7 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 147 | 106 | 99 | 99 |
| Grype findings | 40 | 0 | 0 | 0 |
| Grype unique IDs | 25 | 0 | 0 | 0 |
| Grype by severity | 0/31/9/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Grype fixable | 40 | 0 | 0 | 0 |
| Grype release-policy view | 40 | 0 | 0 | 0 |
| Trivy findings | _unsupported_ | _unsupported_ | _unsupported_ | _unsupported_ |
| Trivy unique IDs | _unsupported_ | _unsupported_ | _unsupported_ | _unsupported_ |
| Trivy by severity | _unsupported_ | _unsupported_ | _unsupported_ | _unsupported_ |
| Trivy fixable | _unsupported_ | _unsupported_ | _unsupported_ | _unsupported_ |
| Runs as root | True | True | True | False |
| Shells | bash, sh | bash, sh | bash, sh | none |
| Package managers | dnf, dnf5, microdnf, rpm, yum | dnf, dnf5, microdnf, rpm, yum | dnf, dnf5, microdnf, rpm, yum | none |
| Network tools | curl | curl | none | none |
| setuid / setgid files | 9 / 0 | 6 / 0 | 0 / 0 | 0 / 0 |
| Package metadata kept | True | True | True | True |
| Root account locked | True | True | True | True |
| Cosign signature | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Cosign SBOM attestation | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Provenance (in-index) | present_unverified | not_found | present_unverified | present_unverified |
| Other in-index attestations | https://slsa.dev/provenance/v0.2, https://spdx.dev/Document | none | https://slsa.dev/provenance/v1 | https://slsa.dev/provenance/v1 |

**Official standard vs hardened full (build-stage equivalents)** - incomplete

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 69801374 | 38470427 | +44.9% |
| uncompressed_size_bytes | 185490576 | 90321120 | +51.3% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 40 | 0 | +100.0% |
| grype_unique_ids | 25 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 31 | 0 | +100.0% |
| grype_fixable | 40 | 0 | +100.0% |
| grype_policy_findings | 40 | 0 | +100.0% |
| trivy_findings | n/a | n/a | n/a |
| trivy_unique_ids | n/a | n/a | n/a |
| trivy_critical | n/a | n/a | n/a |
| trivy_high | n/a | n/a | n/a |
| trivy_fixable | n/a | n/a | n/a |
| setuid_count | 9 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official minimal vs hardened micro (runtime bases)** - incomplete  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 56750656 | 36879858 | +35.0% |
| uncompressed_size_bytes | 137828220 | 86686600 | +37.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 106 | 99 | +6.6% |
| grype_findings | 0 | 0 | n/a |
| grype_unique_ids | 0 | 0 | n/a |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 0 | 0 | n/a |
| grype_policy_findings | 0 | 0 | n/a |
| trivy_findings | n/a | n/a | n/a |
| trivy_unique_ids | n/a | n/a | n/a |
| trivy_critical | n/a | n/a | n/a |
| trivy_high | n/a | n/a | n/a |
| trivy_fixable | n/a | n/a | n/a |
| setuid_count | 6 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - incomplete  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 69801374 | 36879858 | +47.2% |
| uncompressed_size_bytes | 185490576 | 86686600 | +53.3% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 40 | 0 | +100.0% |
| grype_unique_ids | 25 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 31 | 0 | +100.0% |
| grype_fixable | 40 | 0 | +100.0% |
| grype_policy_findings | 40 | 0 | +100.0% |
| trivy_findings | n/a | n/a | n/a |
| trivy_unique_ids | n/a | n/a | n/a |
| trivy_critical | n/a | n/a | n/a |
| trivy_high | n/a | n/a | n/a |
| trivy_fixable | n/a | n/a | n/a |
| setuid_count | 9 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

## fedora 44 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/fedora:44 | registry.fedoraproject.org/fedora-minimal:44 | quay.io/iamenr0s/fedora-hardened:44-full | quay.io/iamenr0s/fedora-hardened:44-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:15da97ed9aa9... | sha256:697850cdd575... | sha256:007bab9b89fb... | sha256:0a2170706727... |
| Image created (age days) | 2026-11-02T20:43:38.83451182Z (28.3) | 2026-11-30T05:47:48.051062082Z (0.9) | 2026-11-30T18:06:00.900581984Z (0.4) | 2026-11-30T18:05:40.595832296Z (0.4) |
| Compressed size | 66.2 MB | 53.1 MB | 35.4 MB | 34.0 MB |
| Uncompressed size | 195.0 MB | 142.8 MB | 90.4 MB | 87.0 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 147 | 106 | 99 | 99 |
| Grype findings | 40 | 0 | 0 | 0 |
| Grype unique IDs | 25 | 0 | 0 | 0 |
| Grype by severity | 0/31/9/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Grype fixable | 40 | 0 | 0 | 0 |
| Grype release-policy view | 40 | 0 | 0 | 0 |
| Trivy findings | _unsupported_ | _unsupported_ | _unsupported_ | _unsupported_ |
| Trivy unique IDs | _unsupported_ | _unsupported_ | _unsupported_ | _unsupported_ |
| Trivy by severity | _unsupported_ | _unsupported_ | _unsupported_ | _unsupported_ |
| Trivy fixable | _unsupported_ | _unsupported_ | _unsupported_ | _unsupported_ |
| Runs as root | True | True | True | False |
| Shells | bash, sh | bash, sh | bash, sh | none |
| Package managers | dnf, dnf5, microdnf, rpm, yum | dnf, dnf5, microdnf, rpm, yum | dnf, dnf5, microdnf, rpm, yum | none |
| Network tools | curl | curl | none | none |
| setuid / setgid files | 9 / 0 | 6 / 0 | 0 / 0 | 0 / 0 |
| Package metadata kept | True | True | True | True |
| Root account locked | True | True | True | True |
| Cosign signature | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Cosign SBOM attestation | not_found (any identity) | not_found (any identity) | verified (exact identity) | verified (exact identity) |
| Provenance (in-index) | present_unverified | not_found | present_unverified | present_unverified |
| Other in-index attestations | https://slsa.dev/provenance/v0.2, https://spdx.dev/Document | none | https://slsa.dev/provenance/v1 | https://slsa.dev/provenance/v1 |

**Official standard vs hardened full (build-stage equivalents)** - incomplete

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 66179866 | 35412008 | +46.5% |
| uncompressed_size_bytes | 194995900 | 90365716 | +53.7% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 40 | 0 | +100.0% |
| grype_unique_ids | 25 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 31 | 0 | +100.0% |
| grype_fixable | 40 | 0 | +100.0% |
| grype_policy_findings | 40 | 0 | +100.0% |
| trivy_findings | n/a | n/a | n/a |
| trivy_unique_ids | n/a | n/a | n/a |
| trivy_critical | n/a | n/a | n/a |
| trivy_high | n/a | n/a | n/a |
| trivy_fixable | n/a | n/a | n/a |
| setuid_count | 9 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official minimal vs hardened micro (runtime bases)** - incomplete  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 53117312 | 33973387 | +36.0% |
| uncompressed_size_bytes | 142820744 | 86961253 | +39.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 106 | 99 | +6.6% |
| grype_findings | 0 | 0 | n/a |
| grype_unique_ids | 0 | 0 | n/a |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 0 | 0 | n/a |
| grype_policy_findings | 0 | 0 | n/a |
| trivy_findings | n/a | n/a | n/a |
| trivy_unique_ids | n/a | n/a | n/a |
| trivy_critical | n/a | n/a | n/a |
| trivy_high | n/a | n/a | n/a |
| trivy_fixable | n/a | n/a | n/a |
| setuid_count | 6 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - incomplete  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 66179866 | 33973387 | +48.7% |
| uncompressed_size_bytes | 194995900 | 86961253 | +55.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 40 | 0 | +100.0% |
| grype_unique_ids | 25 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 31 | 0 | +100.0% |
| grype_fixable | 40 | 0 | +100.0% |
| grype_policy_findings | 40 | 0 | +100.0% |
| trivy_findings | n/a | n/a | n/a |
| trivy_unique_ids | n/a | n/a | n/a |
| trivy_critical | n/a | n/a | n/a |
| trivy_high | n/a | n/a | n/a |
| trivy_fixable | n/a | n/a | n/a |
| setuid_count | 9 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

## ubuntu 24.04 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/ubuntu:24.04 | _not published_ | quay.io/iamenr0s/ubuntu-hardened:24.04-full | quay.io/iamenr0s/ubuntu-hardened:24.04-micro |
| Status | ok | unavailable | ok | ok |
| Index digest | sha256:562111b88caa... | _unavailable_ | sha256:8bc42998fdc5... | sha256:b873b17e333e... |
| Image created (age days) | 2026-11-10T18:35:18.402877569Z (20.3) | _unavailable_ | 2026-11-30T18:11:28.365003047Z (0.4) | 2026-11-30T18:09:23.897069503Z (0.4) |
| Compressed size | 29.8 MB | _unavailable_ | 29.8 MB | 26.6 MB |
| Uncompressed size | 78.2 MB | _unavailable_ | 78.6 MB | 68.7 MB |
| Layers | 1 | _unavailable_ | 1 | 2 |
| Default user | (empty = root) | _unavailable_ | (empty = root) | 65532:65532 |
| Packages (unique) | 92 | _unavailable_ | 94 | 94 |
| Grype findings | 86 | _unavailable_ | 94 | 94 |
| Grype unique IDs | 54 | _unavailable_ | 51 | 51 |
| Grype by severity | 0/0/77/7/2/0 | _unavailable_ | 0/0/85/7/2/0 | 0/0/85/7/2/0 |
| Grype fixable | 12 | _unavailable_ | 6 | 6 |
| Grype release-policy view | 12 | _unavailable_ | 6 | 6 |
| Trivy findings | 35 | _unavailable_ | 29 | 29 |
| Trivy unique IDs | 20 | _unavailable_ | 17 | 17 |
| Trivy by severity | 0/0/30/5/0/0 | _unavailable_ | 0/0/24/5/0/0 | 0/0/24/5/0/0 |
| Trivy fixable | 12 | _unavailable_ | 6 | 6 |
| Runs as root | True | _unavailable_ | True | False |
| Shells | bash, dash, sh | _unavailable_ | bash, dash, sh | none |
| Package managers | apt, apt-get, dpkg | _unavailable_ | apt, apt-get, dpkg | none |
| Network tools | none | _unavailable_ | none | none |
| setuid / setgid files | 8 / 4 | _unavailable_ | 0 / 0 | 0 / 0 |
| Package metadata kept | True | _unavailable_ | True | True |
| Root account locked | True | _unavailable_ | True | True |
| Cosign signature | not_found (any identity) | _unavailable_ | verified (exact identity) | verified (exact identity) |
| Cosign SBOM attestation | not_found (any identity) | _unavailable_ | verified (exact identity) | verified (exact identity) |
| Provenance (in-index) | not_found | _unavailable_ | present_unverified | present_unverified |
| Other in-index attestations | https://spdx.dev/Document | _unavailable_ | https://slsa.dev/provenance/v1 | https://slsa.dev/provenance/v1 |

**Official standard vs hardened full (build-stage equivalents)** - ok

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 29793297 | 29774000 | +0.1% |
| uncompressed_size_bytes | 78201283 | 78641972 | -0.6% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 86 | 94 | -9.3% |
| grype_unique_ids | 54 | 51 | +5.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 12 | 6 | +50.0% |
| grype_policy_findings | 12 | 6 | +50.0% |
| trivy_findings | 35 | 29 | +17.1% |
| trivy_unique_ids | 20 | 17 | +15.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 12 | 6 | +50.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - unavailable  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | n/a | 26573830 | n/a |
| uncompressed_size_bytes | n/a | 68725966 | n/a |
| layer_count | n/a | 2 | n/a |
| packages_total | n/a | 94 | n/a |
| grype_findings | n/a | 94 | n/a |
| grype_unique_ids | n/a | 51 | n/a |
| grype_critical | n/a | 0 | n/a |
| grype_high | n/a | 0 | n/a |
| grype_fixable | n/a | 6 | n/a |
| grype_policy_findings | n/a | 6 | n/a |
| trivy_findings | n/a | 29 | n/a |
| trivy_unique_ids | n/a | 17 | n/a |
| trivy_critical | n/a | 0 | n/a |
| trivy_high | n/a | 0 | n/a |
| trivy_fixable | n/a | 6 | n/a |
| setuid_count | n/a | 0 | n/a |
| setgid_count | n/a | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 29793297 | 26573830 | +10.8% |
| uncompressed_size_bytes | 78201283 | 68725966 | +12.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 86 | 94 | -9.3% |
| grype_unique_ids | 54 | 51 | +5.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 12 | 6 | +50.0% |
| grype_policy_findings | 12 | 6 | +50.0% |
| trivy_findings | 35 | 29 | +17.1% |
| trivy_unique_ids | 20 | 17 | +15.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 12 | 6 | +50.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

## ubuntu 24.04 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/ubuntu:24.04 | _not published_ | quay.io/iamenr0s/ubuntu-hardened:24.04-full | quay.io/iamenr0s/ubuntu-hardened:24.04-micro |
| Status | ok | unavailable | ok | ok |
| Index digest | sha256:562111b88caa... | _unavailable_ | sha256:8bc42998fdc5... | sha256:b873b17e333e... |
| Image created (age days) | 2026-11-10T18:31:22.645040151Z (20.3) | _unavailable_ | 2026-11-30T18:13:53.07841467Z (0.4) | 2026-11-30T18:12:13.980081169Z (0.4) |
| Compressed size | 29.0 MB | _unavailable_ | 29.2 MB | 26.0 MB |
| Uncompressed size | 100.8 MB | _unavailable_ | 101.3 MB | 90.2 MB |
| Layers | 1 | _unavailable_ | 1 | 2 |
| Default user | (empty = root) | _unavailable_ | (empty = root) | 65532:65532 |
| Packages (unique) | 92 | _unavailable_ | 94 | 94 |
| Grype findings | 86 | _unavailable_ | 94 | 94 |
| Grype unique IDs | 54 | _unavailable_ | 51 | 51 |
| Grype by severity | 0/0/77/7/2/0 | _unavailable_ | 0/0/85/7/2/0 | 0/0/85/7/2/0 |
| Grype fixable | 12 | _unavailable_ | 6 | 6 |
| Grype release-policy view | 12 | _unavailable_ | 6 | 6 |
| Trivy findings | 35 | _unavailable_ | 29 | 29 |
| Trivy unique IDs | 20 | _unavailable_ | 17 | 17 |
| Trivy by severity | 0/0/30/5/0/0 | _unavailable_ | 0/0/24/5/0/0 | 0/0/24/5/0/0 |
| Trivy fixable | 12 | _unavailable_ | 6 | 6 |
| Runs as root | True | _unavailable_ | True | False |
| Shells | bash, dash, sh | _unavailable_ | bash, dash, sh | none |
| Package managers | apt, apt-get, dpkg | _unavailable_ | apt, apt-get, dpkg | none |
| Network tools | none | _unavailable_ | none | none |
| setuid / setgid files | 8 / 4 | _unavailable_ | 0 / 0 | 0 / 0 |
| Package metadata kept | True | _unavailable_ | True | True |
| Root account locked | True | _unavailable_ | True | True |
| Cosign signature | not_found (any identity) | _unavailable_ | verified (exact identity) | verified (exact identity) |
| Cosign SBOM attestation | not_found (any identity) | _unavailable_ | verified (exact identity) | verified (exact identity) |
| Provenance (in-index) | not_found | _unavailable_ | present_unverified | present_unverified |
| Other in-index attestations | https://spdx.dev/Document | _unavailable_ | https://slsa.dev/provenance/v1 | https://slsa.dev/provenance/v1 |

**Official standard vs hardened full (build-stage equivalents)** - ok

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28965318 | 29155284 | -0.7% |
| uncompressed_size_bytes | 100826048 | 101299650 | -0.5% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 86 | 94 | -9.3% |
| grype_unique_ids | 54 | 51 | +5.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 12 | 6 | +50.0% |
| grype_policy_findings | 12 | 6 | +50.0% |
| trivy_findings | 35 | 29 | +17.1% |
| trivy_unique_ids | 20 | 17 | +15.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 12 | 6 | +50.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - unavailable  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | n/a | 25989219 | n/a |
| uncompressed_size_bytes | n/a | 90238269 | n/a |
| layer_count | n/a | 2 | n/a |
| packages_total | n/a | 94 | n/a |
| grype_findings | n/a | 94 | n/a |
| grype_unique_ids | n/a | 51 | n/a |
| grype_critical | n/a | 0 | n/a |
| grype_high | n/a | 0 | n/a |
| grype_fixable | n/a | 6 | n/a |
| grype_policy_findings | n/a | 6 | n/a |
| trivy_findings | n/a | 29 | n/a |
| trivy_unique_ids | n/a | 17 | n/a |
| trivy_critical | n/a | 0 | n/a |
| trivy_high | n/a | 0 | n/a |
| trivy_fixable | n/a | 6 | n/a |
| setuid_count | n/a | 0 | n/a |
| setgid_count | n/a | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28965318 | 25989219 | +10.3% |
| uncompressed_size_bytes | 100826048 | 90238269 | +10.5% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 86 | 94 | -9.3% |
| grype_unique_ids | 54 | 51 | +5.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 12 | 6 | +50.0% |
| grype_policy_findings | 12 | 6 | +50.0% |
| trivy_findings | 35 | 29 | +17.1% |
| trivy_unique_ids | 20 | 17 | +15.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 12 | 6 | +50.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |
