# Benchmark summary - run 20261220T105543Z

- **Status:** complete
- **Started / finished (UTC):** 2026-12-20T10:58:38Z / 2026-12-20T11:03:26Z
- **Commit:** c6f9c521431358dfb1fb11e36665c4ef464d87a1
- **Tools:** cosign v3.1.5, crane v0.22.1, grype v0.115.0, syft v1.46.0, trivy v0.72.0
- **Grype DB:** v6.1.11 built 2026-12-20T06:18:31Z (sha256:62f8dda9990be848d4a7898a1211bda0ec619322c5354802ef4ee1108de4f1a4)
- **Trivy DB:** v2 updated 2026-12-20T07:12:13.438584139Z (sha256:ef4497533c8a14fea289206d0797eca4c92827b9c672107e0b55cb27d92ff1c4)
- **Same DB snapshot for every image:** yes

Severity columns are critical/high/medium/low/negligible/unknown. `_failed_`, `_unavailable_`, `_unsupported_` and `_skipped_` mean the metric was **not measured** - they are never zero. Zero reported findings do not mean an image is free of vulnerabilities. See `docs/METHODOLOGY.md` in the source repository for definitions and limitations.

## almalinux 9 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/almalinux:9 | docker.io/library/almalinux:9-minimal | quay.io/iamenr0s/almalinux-hardened:9-full | quay.io/iamenr0s/almalinux-hardened:9-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:02df05719ef2... | sha256:4af44be4e5e2... | sha256:740cd5fb5eaf... | sha256:bd4012b64b90... |
| Image created (age days) | 2026-11-16T21:44:57.882663708Z (33.6) | 2026-11-16T21:44:54.600142845Z (33.6) | 2026-12-20T08:12:36.776272961Z (0.1) | 2026-12-20T08:12:35.147913756Z (0.1) |
| Compressed size | 71.7 MB | 36.2 MB | 52.6 MB | 51.3 MB |
| Uncompressed size | 193.6 MB | 94.2 MB | 144.9 MB | 141.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 166 | 102 | 127 | 127 |
| Grype findings | 706 | 292 | 319 | 319 |
| Grype unique IDs | 451 | 193 | 198 | 198 |
| Grype by severity | 0/42/299/361/4/0 | 0/30/135/127/0/0 | 0/7/161/151/0/0 | 0/7/161/151/0/0 |
| Grype fixable | 123 | 84 | 0 | 0 |
| Grype release-policy view | 122 | 83 | 0 | 0 |
| Trivy findings | 110 | 71 | 0 | 0 |
| Trivy unique IDs | 68 | 58 | 0 | 0 |
| Trivy by severity | 0/75/34/1/0/0 | 0/50/20/1/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Trivy fixable | 110 | 71 | 0 | 0 |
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
| compressed_size_bytes | 71694146 | 52640430 | +26.6% |
| uncompressed_size_bytes | 193624296 | 144894207 | +25.2% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 706 | 319 | +54.8% |
| grype_unique_ids | 451 | 198 | +56.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 42 | 7 | +83.3% |
| grype_fixable | 123 | 0 | +100.0% |
| grype_policy_findings | 122 | 0 | +100.0% |
| trivy_findings | 110 | 0 | +100.0% |
| trivy_unique_ids | 68 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 75 | 0 | +100.0% |
| trivy_fixable | 110 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 36247391 | 51320668 | -41.6% |
| uncompressed_size_bytes | 94218214 | 141175207 | -49.8% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 102 | 127 | -24.5% |
| grype_findings | 292 | 319 | -9.2% |
| grype_unique_ids | 193 | 198 | -2.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 30 | 7 | +76.7% |
| grype_fixable | 84 | 0 | +100.0% |
| grype_policy_findings | 83 | 0 | +100.0% |
| trivy_findings | 71 | 0 | +100.0% |
| trivy_unique_ids | 58 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 50 | 0 | +100.0% |
| trivy_fixable | 71 | 0 | +100.0% |
| setuid_count | 3 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 71694146 | 51320668 | +28.4% |
| uncompressed_size_bytes | 193624296 | 141175207 | +27.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 706 | 319 | +54.8% |
| grype_unique_ids | 451 | 198 | +56.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 42 | 7 | +83.3% |
| grype_fixable | 123 | 0 | +100.0% |
| grype_policy_findings | 122 | 0 | +100.0% |
| trivy_findings | 110 | 0 | +100.0% |
| trivy_unique_ids | 68 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 75 | 0 | +100.0% |
| trivy_fixable | 110 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

## almalinux 9 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/almalinux:9 | docker.io/library/almalinux:9-minimal | quay.io/iamenr0s/almalinux-hardened:9-full | quay.io/iamenr0s/almalinux-hardened:9-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:02df05719ef2... | sha256:4af44be4e5e2... | sha256:740cd5fb5eaf... | sha256:bd4012b64b90... |
| Image created (age days) | 2026-11-16T21:45:16.985987064Z (33.6) | 2026-11-16T21:45:56.281089692Z (33.6) | 2026-12-20T08:18:54.867667585Z (0.1) | 2026-12-20T08:19:01.613897906Z (0.1) |
| Compressed size | 70.5 MB | 34.7 MB | 51.1 MB | 49.8 MB |
| Uncompressed size | 210.7 MB | 96.6 MB | 149.9 MB | 146.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 166 | 102 | 127 | 127 |
| Grype findings | 706 | 292 | 319 | 319 |
| Grype unique IDs | 451 | 193 | 198 | 198 |
| Grype by severity | 0/42/299/361/4/0 | 0/30/135/127/0/0 | 0/7/161/151/0/0 | 0/7/161/151/0/0 |
| Grype fixable | 123 | 84 | 0 | 0 |
| Grype release-policy view | 122 | 83 | 0 | 0 |
| Trivy findings | 110 | 71 | 0 | 0 |
| Trivy unique IDs | 68 | 58 | 0 | 0 |
| Trivy by severity | 0/75/34/1/0/0 | 0/50/20/1/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Trivy fixable | 110 | 71 | 0 | 0 |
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
| compressed_size_bytes | 70521475 | 51094048 | +27.6% |
| uncompressed_size_bytes | 210658916 | 149924092 | +28.8% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 706 | 319 | +54.8% |
| grype_unique_ids | 451 | 198 | +56.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 42 | 7 | +83.3% |
| grype_fixable | 123 | 0 | +100.0% |
| grype_policy_findings | 122 | 0 | +100.0% |
| trivy_findings | 110 | 0 | +100.0% |
| trivy_unique_ids | 68 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 75 | 0 | +100.0% |
| trivy_fixable | 110 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 34691843 | 49781127 | -43.5% |
| uncompressed_size_bytes | 96570933 | 146184257 | -51.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 102 | 127 | -24.5% |
| grype_findings | 292 | 319 | -9.2% |
| grype_unique_ids | 193 | 198 | -2.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 30 | 7 | +76.7% |
| grype_fixable | 84 | 0 | +100.0% |
| grype_policy_findings | 83 | 0 | +100.0% |
| trivy_findings | 71 | 0 | +100.0% |
| trivy_unique_ids | 58 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 50 | 0 | +100.0% |
| trivy_fixable | 71 | 0 | +100.0% |
| setuid_count | 3 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 70521475 | 49781127 | +29.4% |
| uncompressed_size_bytes | 210658916 | 146184257 | +30.6% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 706 | 319 | +54.8% |
| grype_unique_ids | 451 | 198 | +56.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 42 | 7 | +83.3% |
| grype_fixable | 123 | 0 | +100.0% |
| grype_policy_findings | 122 | 0 | +100.0% |
| trivy_findings | 110 | 0 | +100.0% |
| trivy_unique_ids | 68 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 75 | 0 | +100.0% |
| trivy_fixable | 110 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

## debian 12 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/debian:12 | docker.io/library/debian:12-slim | quay.io/iamenr0s/debian-hardened:12-full | quay.io/iamenr0s/debian-hardened:12-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:b67460dbc208... | sha256:8fc23199a669... | sha256:e30f5975dc3c... | sha256:e42b188cfc53... |
| Image created (age days) | 2026-12-18T00:00:00Z (2.5) | 2026-12-18T00:00:00Z (2.5) | 2026-12-16T13:56:22Z (3.9) | 2026-12-16T13:56:22Z (3.9) |
| Compressed size | 48.5 MB | 28.3 MB | 32.1 MB | 28.9 MB |
| Uncompressed size | 116.6 MB | 74.9 MB | 81.9 MB | 72.0 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 88 | 88 | 92 | 92 |
| Grype findings | 197 | 197 | 211 | 211 |
| Grype unique IDs | 107 | 107 | 114 | 114 |
| Grype by severity | 4/28/77/20/68/0 | 4/28/77/20/68/0 | 4/34/83/20/70/0 | 4/34/83/20/70/0 |
| Grype fixable | 0 | 0 | 0 | 0 |
| Grype release-policy view | 0 | 0 | 0 | 0 |
| Trivy findings | 213 | 213 | 227 | 227 |
| Trivy unique IDs | 122 | 122 | 129 | 129 |
| Trivy by severity | 1/9/104/89/0/10 | 1/9/104/89/0/10 | 1/9/110/97/0/10 | 1/9/110/97/0/10 |
| Trivy fixable | 0 | 0 | 0 | 0 |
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
| compressed_size_bytes | 48533776 | 32139589 | +33.8% |
| uncompressed_size_bytes | 116606868 | 81917164 | +29.8% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 197 | 211 | -7.1% |
| grype_unique_ids | 107 | 114 | -6.5% |
| grype_critical | 4 | 4 | +0.0% |
| grype_high | 28 | 34 | -21.4% |
| grype_fixable | 0 | 0 | n/a |
| grype_policy_findings | 0 | 0 | n/a |
| trivy_findings | 213 | 227 | -6.6% |
| trivy_unique_ids | 122 | 129 | -5.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 9 | 9 | +0.0% |
| trivy_fixable | 0 | 0 | n/a |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28253783 | 28881315 | -2.2% |
| uncompressed_size_bytes | 74863045 | 71988743 | +3.8% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 197 | 211 | -7.1% |
| grype_unique_ids | 107 | 114 | -6.5% |
| grype_critical | 4 | 4 | +0.0% |
| grype_high | 28 | 34 | -21.4% |
| grype_fixable | 0 | 0 | n/a |
| grype_policy_findings | 0 | 0 | n/a |
| trivy_findings | 213 | 227 | -6.6% |
| trivy_unique_ids | 122 | 129 | -5.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 9 | 9 | +0.0% |
| trivy_fixable | 0 | 0 | n/a |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 48533776 | 28881315 | +40.5% |
| uncompressed_size_bytes | 116606868 | 71988743 | +38.3% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 197 | 211 | -7.1% |
| grype_unique_ids | 107 | 114 | -6.5% |
| grype_critical | 4 | 4 | +0.0% |
| grype_high | 28 | 34 | -21.4% |
| grype_fixable | 0 | 0 | n/a |
| grype_policy_findings | 0 | 0 | n/a |
| trivy_findings | 213 | 227 | -6.6% |
| trivy_unique_ids | 122 | 129 | -5.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 9 | 9 | +0.0% |
| trivy_fixable | 0 | 0 | n/a |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

## debian 12 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/debian:12 | docker.io/library/debian:12-slim | quay.io/iamenr0s/debian-hardened:12-full | quay.io/iamenr0s/debian-hardened:12-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:b67460dbc208... | sha256:8fc23199a669... | sha256:e30f5975dc3c... | sha256:e42b188cfc53... |
| Image created (age days) | 2026-12-18T00:00:00Z (2.5) | 2026-12-18T00:00:00Z (2.5) | 2026-12-16T13:56:22Z (3.9) | 2026-12-16T13:56:22Z (3.9) |
| Compressed size | 48.4 MB | 28.2 MB | 32.1 MB | 28.8 MB |
| Uncompressed size | 139.0 MB | 97.2 MB | 104.3 MB | 93.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 88 | 88 | 92 | 92 |
| Grype findings | 197 | 197 | 211 | 211 |
| Grype unique IDs | 107 | 107 | 114 | 114 |
| Grype by severity | 4/28/77/20/68/0 | 4/28/77/20/68/0 | 4/34/83/20/70/0 | 4/34/83/20/70/0 |
| Grype fixable | 0 | 0 | 0 | 0 |
| Grype release-policy view | 0 | 0 | 0 | 0 |
| Trivy findings | 213 | 213 | 227 | 227 |
| Trivy unique IDs | 122 | 122 | 129 | 129 |
| Trivy by severity | 1/9/104/89/0/10 | 1/9/104/89/0/10 | 1/9/110/97/0/10 | 1/9/110/97/0/10 |
| Trivy fixable | 0 | 0 | 0 | 0 |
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
| compressed_size_bytes | 48431337 | 32068471 | +33.8% |
| uncompressed_size_bytes | 138981413 | 104280970 | +25.0% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 197 | 211 | -7.1% |
| grype_unique_ids | 107 | 114 | -6.5% |
| grype_critical | 4 | 4 | +0.0% |
| grype_high | 28 | 34 | -21.4% |
| grype_fixable | 0 | 0 | n/a |
| grype_policy_findings | 0 | 0 | n/a |
| trivy_findings | 213 | 227 | -6.6% |
| trivy_unique_ids | 122 | 129 | -5.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 9 | 9 | +0.0% |
| trivy_fixable | 0 | 0 | n/a |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28154115 | 28844508 | -2.5% |
| uncompressed_size_bytes | 97237628 | 93230828 | +4.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 197 | 211 | -7.1% |
| grype_unique_ids | 107 | 114 | -6.5% |
| grype_critical | 4 | 4 | +0.0% |
| grype_high | 28 | 34 | -21.4% |
| grype_fixable | 0 | 0 | n/a |
| grype_policy_findings | 0 | 0 | n/a |
| trivy_findings | 213 | 227 | -6.6% |
| trivy_unique_ids | 122 | 129 | -5.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 9 | 9 | +0.0% |
| trivy_fixable | 0 | 0 | n/a |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 48431337 | 28844508 | +40.4% |
| uncompressed_size_bytes | 138981413 | 93230828 | +32.9% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 197 | 211 | -7.1% |
| grype_unique_ids | 107 | 114 | -6.5% |
| grype_critical | 4 | 4 | +0.0% |
| grype_high | 28 | 34 | -21.4% |
| grype_fixable | 0 | 0 | n/a |
| grype_policy_findings | 0 | 0 | n/a |
| trivy_findings | 213 | 227 | -6.6% |
| trivy_unique_ids | 122 | 129 | -5.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 9 | 9 | +0.0% |
| trivy_fixable | 0 | 0 | n/a |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

## fedora 44 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/fedora:44 | registry.fedoraproject.org/fedora-minimal:44 | quay.io/iamenr0s/fedora-hardened:44-full | quay.io/iamenr0s/fedora-hardened:44-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:15da97ed9aa9... | sha256:e520eee225f3... | sha256:69dfdf8feb99... | sha256:7afd8cc4bba6... |
| Image created (age days) | 2026-11-02T20:43:44.182986066Z (47.6) | 2026-12-20T05:48:29.926251716Z (0.2) | 2026-12-20T08:08:43.407262379Z (0.1) | 2026-12-20T08:01:47.484381604Z (0.1) |
| Compressed size | 69.8 MB | 56.9 MB | 38.5 MB | 36.9 MB |
| Uncompressed size | 185.5 MB | 138.4 MB | 90.3 MB | 86.7 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 147 | 106 | 99 | 99 |
| Grype findings | 96 | 0 | 0 | 0 |
| Grype unique IDs | 63 | 0 | 0 | 0 |
| Grype by severity | 0/56/40/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Grype fixable | 96 | 0 | 0 | 0 |
| Grype release-policy view | 96 | 0 | 0 | 0 |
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
| compressed_size_bytes | 69801374 | 38491837 | +44.9% |
| uncompressed_size_bytes | 185490576 | 90294620 | +51.3% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 96 | 0 | +100.0% |
| grype_unique_ids | 63 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 56 | 0 | +100.0% |
| grype_fixable | 96 | 0 | +100.0% |
| grype_policy_findings | 96 | 0 | +100.0% |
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
| compressed_size_bytes | 56909693 | 36894194 | +35.2% |
| uncompressed_size_bytes | 138355334 | 86660407 | +37.4% |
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
| compressed_size_bytes | 69801374 | 36894194 | +47.1% |
| uncompressed_size_bytes | 185490576 | 86660407 | +53.3% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 96 | 0 | +100.0% |
| grype_unique_ids | 63 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 56 | 0 | +100.0% |
| grype_fixable | 96 | 0 | +100.0% |
| grype_policy_findings | 96 | 0 | +100.0% |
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
| Index digest | sha256:15da97ed9aa9... | sha256:e520eee225f3... | sha256:69dfdf8feb99... | sha256:7afd8cc4bba6... |
| Image created (age days) | 2026-11-02T20:43:38.83451182Z (47.6) | 2026-12-20T05:48:43.562878933Z (0.2) | 2026-12-20T08:15:23.041757647Z (0.1) | 2026-12-20T08:07:38.948029096Z (0.1) |
| Compressed size | 66.2 MB | 53.3 MB | 35.4 MB | 34.0 MB |
| Uncompressed size | 195.0 MB | 143.3 MB | 90.3 MB | 86.9 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 147 | 106 | 99 | 99 |
| Grype findings | 96 | 0 | 0 | 0 |
| Grype unique IDs | 63 | 0 | 0 | 0 |
| Grype by severity | 0/56/40/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Grype fixable | 96 | 0 | 0 | 0 |
| Grype release-policy view | 96 | 0 | 0 | 0 |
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
| compressed_size_bytes | 66179866 | 35429223 | +46.5% |
| uncompressed_size_bytes | 194995900 | 90335554 | +53.7% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 96 | 0 | +100.0% |
| grype_unique_ids | 63 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 56 | 0 | +100.0% |
| grype_fixable | 96 | 0 | +100.0% |
| grype_policy_findings | 96 | 0 | +100.0% |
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
| compressed_size_bytes | 53295021 | 33987158 | +36.2% |
| uncompressed_size_bytes | 143336429 | 86931072 | +39.4% |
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
| compressed_size_bytes | 66179866 | 33987158 | +48.6% |
| uncompressed_size_bytes | 194995900 | 86931072 | +55.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 96 | 0 | +100.0% |
| grype_unique_ids | 63 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 56 | 0 | +100.0% |
| grype_fixable | 96 | 0 | +100.0% |
| grype_policy_findings | 96 | 0 | +100.0% |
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
| Index digest | sha256:b70dd3c4c010... | _unavailable_ | sha256:c314bd28cbbe... | sha256:53e67c5619d7... |
| Image created (age days) | 2026-12-14T21:28:37.364119692Z (5.6) | _unavailable_ | 2026-12-20T08:15:43.729511822Z (0.1) | 2026-12-20T08:06:37.231689898Z (0.1) |
| Compressed size | 29.8 MB | _unavailable_ | 29.8 MB | 26.6 MB |
| Uncompressed size | 78.2 MB | _unavailable_ | 78.6 MB | 68.7 MB |
| Layers | 1 | _unavailable_ | 1 | 2 |
| Default user | (empty = root) | _unavailable_ | (empty = root) | 65532:65532 |
| Packages (unique) | 92 | _unavailable_ | 94 | 94 |
| Grype findings | 69 | _unavailable_ | 68 | 68 |
| Grype unique IDs | 41 | _unavailable_ | 35 | 35 |
| Grype by severity | 0/2/58/7/2/0 | _unavailable_ | 0/0/59/7/2/0 | 0/0/59/7/2/0 |
| Grype fixable | 10 | _unavailable_ | 6 | 6 |
| Grype release-policy view | 10 | _unavailable_ | 6 | 6 |
| Trivy findings | 51 | _unavailable_ | 49 | 49 |
| Trivy unique IDs | 34 | _unavailable_ | 27 | 27 |
| Trivy by severity | 0/2/44/5/0/0 | _unavailable_ | 0/0/44/5/0/0 | 0/0/44/5/0/0 |
| Trivy fixable | 11 | _unavailable_ | 6 | 6 |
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
| compressed_size_bytes | 29795825 | 29764136 | +0.1% |
| uncompressed_size_bytes | 78205110 | 78611155 | -0.5% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 69 | 68 | +1.4% |
| grype_unique_ids | 41 | 35 | +14.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 2 | 0 | +100.0% |
| grype_fixable | 10 | 6 | +40.0% |
| grype_policy_findings | 10 | 6 | +40.0% |
| trivy_findings | 51 | 49 | +3.9% |
| trivy_unique_ids | 34 | 27 | +20.6% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 2 | 0 | +100.0% |
| trivy_fixable | 11 | 6 | +45.5% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - unavailable  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | n/a | 26550376 | n/a |
| uncompressed_size_bytes | n/a | 68692925 | n/a |
| layer_count | n/a | 2 | n/a |
| packages_total | n/a | 94 | n/a |
| grype_findings | n/a | 68 | n/a |
| grype_unique_ids | n/a | 35 | n/a |
| grype_critical | n/a | 0 | n/a |
| grype_high | n/a | 0 | n/a |
| grype_fixable | n/a | 6 | n/a |
| grype_policy_findings | n/a | 6 | n/a |
| trivy_findings | n/a | 49 | n/a |
| trivy_unique_ids | n/a | 27 | n/a |
| trivy_critical | n/a | 0 | n/a |
| trivy_high | n/a | 0 | n/a |
| trivy_fixable | n/a | 6 | n/a |
| setuid_count | n/a | 0 | n/a |
| setgid_count | n/a | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 29795825 | 26550376 | +10.9% |
| uncompressed_size_bytes | 78205110 | 68692925 | +12.2% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 69 | 68 | +1.4% |
| grype_unique_ids | 41 | 35 | +14.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 2 | 0 | +100.0% |
| grype_fixable | 10 | 6 | +40.0% |
| grype_policy_findings | 10 | 6 | +40.0% |
| trivy_findings | 51 | 49 | +3.9% |
| trivy_unique_ids | 34 | 27 | +20.6% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 2 | 0 | +100.0% |
| trivy_fixable | 11 | 6 | +45.5% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

## ubuntu 24.04 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/ubuntu:24.04 | _not published_ | quay.io/iamenr0s/ubuntu-hardened:24.04-full | quay.io/iamenr0s/ubuntu-hardened:24.04-micro |
| Status | ok | unavailable | ok | ok |
| Index digest | sha256:b70dd3c4c010... | _unavailable_ | sha256:c314bd28cbbe... | sha256:53e67c5619d7... |
| Image created (age days) | 2026-12-14T21:29:02.436424369Z (5.6) | _unavailable_ | 2026-12-20T08:19:07.539939974Z (0.1) | 2026-12-20T08:09:53.202251182Z (0.1) |
| Compressed size | 29.0 MB | _unavailable_ | 29.1 MB | 26.0 MB |
| Uncompressed size | 100.8 MB | _unavailable_ | 101.3 MB | 90.2 MB |
| Layers | 1 | _unavailable_ | 1 | 2 |
| Default user | (empty = root) | _unavailable_ | (empty = root) | 65532:65532 |
| Packages (unique) | 92 | _unavailable_ | 94 | 94 |
| Grype findings | 69 | _unavailable_ | 68 | 68 |
| Grype unique IDs | 41 | _unavailable_ | 35 | 35 |
| Grype by severity | 0/2/58/7/2/0 | _unavailable_ | 0/0/59/7/2/0 | 0/0/59/7/2/0 |
| Grype fixable | 10 | _unavailable_ | 6 | 6 |
| Grype release-policy view | 10 | _unavailable_ | 6 | 6 |
| Trivy findings | 51 | _unavailable_ | 49 | 49 |
| Trivy unique IDs | 34 | _unavailable_ | 27 | 27 |
| Trivy by severity | 0/2/44/5/0/0 | _unavailable_ | 0/0/44/5/0/0 | 0/0/44/5/0/0 |
| Trivy fixable | 11 | _unavailable_ | 6 | 6 |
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
| compressed_size_bytes | 28967716 | 29144018 | -0.6% |
| uncompressed_size_bytes | 100829863 | 101268945 | -0.4% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 69 | 68 | +1.4% |
| grype_unique_ids | 41 | 35 | +14.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 2 | 0 | +100.0% |
| grype_fixable | 10 | 6 | +40.0% |
| grype_policy_findings | 10 | 6 | +40.0% |
| trivy_findings | 51 | 49 | +3.9% |
| trivy_unique_ids | 34 | 27 | +20.6% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 2 | 0 | +100.0% |
| trivy_fixable | 11 | 6 | +45.5% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - unavailable  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | n/a | 25977128 | n/a |
| uncompressed_size_bytes | n/a | 90205340 | n/a |
| layer_count | n/a | 2 | n/a |
| packages_total | n/a | 94 | n/a |
| grype_findings | n/a | 68 | n/a |
| grype_unique_ids | n/a | 35 | n/a |
| grype_critical | n/a | 0 | n/a |
| grype_high | n/a | 0 | n/a |
| grype_fixable | n/a | 6 | n/a |
| grype_policy_findings | n/a | 6 | n/a |
| trivy_findings | n/a | 49 | n/a |
| trivy_unique_ids | n/a | 27 | n/a |
| trivy_critical | n/a | 0 | n/a |
| trivy_high | n/a | 0 | n/a |
| trivy_fixable | n/a | 6 | n/a |
| setuid_count | n/a | 0 | n/a |
| setgid_count | n/a | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28967716 | 25977128 | +10.3% |
| uncompressed_size_bytes | 100829863 | 90205340 | +10.5% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 69 | 68 | +1.4% |
| grype_unique_ids | 41 | 35 | +14.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 2 | 0 | +100.0% |
| grype_fixable | 10 | 6 | +40.0% |
| grype_policy_findings | 10 | 6 | +40.0% |
| trivy_findings | 51 | 49 | +3.9% |
| trivy_unique_ids | 34 | 27 | +20.6% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 2 | 0 | +100.0% |
| trivy_fixable | 11 | 6 | +45.5% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |
