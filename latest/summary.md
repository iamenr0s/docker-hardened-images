# Benchmark summary - run 20261202T003803Z

- **Status:** complete
- **Started / finished (UTC):** 2026-12-02T00:42:03Z / 2026-12-02T00:47:38Z
- **Commit:** 05a2517afd7176accee69f416097b79d491a386c
- **Tools:** cosign v3.1.5, crane v0.22.1, grype v0.115.0, syft v1.46.0, trivy v0.72.0
- **Grype DB:** v6.1.10 built 2026-12-01T06:28:10Z (sha256:5d7de3a261b5fe0c6d777dcdc669e72911b6fa37873d04aacdd3350d6f3abe7e)
- **Trivy DB:** v2 updated 2026-12-01T19:01:25.410722442Z (sha256:88261e88fdd08666437c9359a69f9acd7d8e4483e8ae796037fc31de62541b7c)
- **Same DB snapshot for every image:** yes

Severity columns are critical/high/medium/low/negligible/unknown. `_failed_`, `_unavailable_`, `_unsupported_` and `_skipped_` mean the metric was **not measured** - they are never zero. Zero reported findings do not mean an image is free of vulnerabilities. See `docs/METHODOLOGY.md` in the source repository for definitions and limitations.

## almalinux 9 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/almalinux:9 | docker.io/library/almalinux:9-minimal | quay.io/iamenr0s/almalinux-hardened:9-full | quay.io/iamenr0s/almalinux-hardened:9-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:02df05719ef2... | sha256:4af44be4e5e2... | sha256:43691a065959... | sha256:55f7f75b63dd... |
| Image created (age days) | 2026-11-16T21:44:57.882663708Z (15.1) | 2026-11-16T21:44:54.600142845Z (15.1) | 2026-12-01T23:49:12.108471941Z (0.0) | 2026-12-01T23:50:00.490291416Z (0.0) |
| Compressed size | 71.7 MB | 36.2 MB | 52.6 MB | 51.3 MB |
| Uncompressed size | 193.6 MB | 94.2 MB | 144.9 MB | 141.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 166 | 102 | 127 | 127 |
| Grype findings | 597 | 215 | 303 | 303 |
| Grype unique IDs | 394 | 148 | 179 | 179 |
| Grype by severity | 0/24/244/325/4/0 | 0/18/101/96/0/0 | 0/5/169/129/0/0 | 0/5/169/129/0/0 |
| Grype fixable | 43 | 38 | 0 | 0 |
| Grype release-policy view | 26 | 21 | 0 | 0 |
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
| compressed_size_bytes | 71694146 | 52637632 | +26.6% |
| uncompressed_size_bytes | 193624296 | 144886657 | +25.2% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 597 | 303 | +49.2% |
| grype_unique_ids | 394 | 179 | +54.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 24 | 5 | +79.2% |
| grype_fixable | 43 | 0 | +100.0% |
| grype_policy_findings | 26 | 0 | +100.0% |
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
| compressed_size_bytes | 36247391 | 51304838 | -41.5% |
| uncompressed_size_bytes | 94218214 | 141167657 | -49.8% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 102 | 127 | -24.5% |
| grype_findings | 215 | 303 | -40.9% |
| grype_unique_ids | 148 | 179 | -20.9% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 18 | 5 | +72.2% |
| grype_fixable | 38 | 0 | +100.0% |
| grype_policy_findings | 21 | 0 | +100.0% |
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
| compressed_size_bytes | 71694146 | 51304838 | +28.4% |
| uncompressed_size_bytes | 193624296 | 141167657 | +27.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 597 | 303 | +49.2% |
| grype_unique_ids | 394 | 179 | +54.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 24 | 5 | +79.2% |
| grype_fixable | 43 | 0 | +100.0% |
| grype_policy_findings | 26 | 0 | +100.0% |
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
| Index digest | sha256:02df05719ef2... | sha256:4af44be4e5e2... | sha256:43691a065959... | sha256:55f7f75b63dd... |
| Image created (age days) | 2026-11-16T21:45:16.985987064Z (15.1) | 2026-11-16T21:45:56.281089692Z (15.1) | 2026-12-01T23:52:34.017668113Z (0.0) | 2026-12-01T23:54:48.712342276Z (0.0) |
| Compressed size | 70.5 MB | 34.7 MB | 51.1 MB | 49.7 MB |
| Uncompressed size | 210.7 MB | 96.6 MB | 149.9 MB | 146.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 166 | 102 | 127 | 127 |
| Grype findings | 597 | 215 | 303 | 303 |
| Grype unique IDs | 394 | 148 | 179 | 179 |
| Grype by severity | 0/24/244/325/4/0 | 0/18/101/96/0/0 | 0/5/169/129/0/0 | 0/5/169/129/0/0 |
| Grype fixable | 43 | 38 | 0 | 0 |
| Grype release-policy view | 26 | 21 | 0 | 0 |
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
| compressed_size_bytes | 70521475 | 51062433 | +27.6% |
| uncompressed_size_bytes | 210658916 | 149921900 | +28.8% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 597 | 303 | +49.2% |
| grype_unique_ids | 394 | 179 | +54.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 24 | 5 | +79.2% |
| grype_fixable | 43 | 0 | +100.0% |
| grype_policy_findings | 26 | 0 | +100.0% |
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
| compressed_size_bytes | 34691843 | 49749646 | -43.4% |
| uncompressed_size_bytes | 96570933 | 146182068 | -51.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 102 | 127 | -24.5% |
| grype_findings | 215 | 303 | -40.9% |
| grype_unique_ids | 148 | 179 | -20.9% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 18 | 5 | +72.2% |
| grype_fixable | 38 | 0 | +100.0% |
| grype_policy_findings | 21 | 0 | +100.0% |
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
| compressed_size_bytes | 70521475 | 49749646 | +29.4% |
| uncompressed_size_bytes | 210658916 | 146182068 | +30.6% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 597 | 303 | +49.2% |
| grype_unique_ids | 394 | 179 | +54.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 24 | 5 | +79.2% |
| grype_fixable | 43 | 0 | +100.0% |
| grype_policy_findings | 26 | 0 | +100.0% |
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
| Index digest | sha256:1d04200c2ece... | sha256:e67eeead736f... | sha256:ac44f72e39ba... | sha256:a0436eefa5ef... |
| Image created (age days) | 2026-11-23T00:00:00Z (9.0) | 2026-11-23T00:00:00Z (9.0) | 2026-11-30T00:00:00Z (2.0) | 2026-11-30T00:00:00Z (2.0) |
| Compressed size | 48.5 MB | 28.2 MB | 32.1 MB | 28.8 MB |
| Uncompressed size | 116.6 MB | 74.9 MB | 81.7 MB | 71.7 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 88 | 88 | 92 | 92 |
| Grype findings | 241 | 241 | 242 | 242 |
| Grype unique IDs | 110 | 110 | 111 | 111 |
| Grype by severity | 2/52/97/19/68/3 | 2/52/97/19/68/3 | 2/53/96/18/70/3 | 2/53/96/18/70/3 |
| Grype fixable | 11 | 11 | 0 | 0 |
| Grype release-policy view | 11 | 11 | 0 | 0 |
| Trivy findings | 254 | 254 | 255 | 255 |
| Trivy unique IDs | 122 | 122 | 123 | 123 |
| Trivy by severity | 1/38/113/91/0/11 | 1/38/113/91/0/11 | 1/32/114/97/0/11 | 1/32/114/97/0/11 |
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
| compressed_size_bytes | 48526379 | 32091436 | +33.9% |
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
| compressed_size_bytes | 28247960 | 28835385 | -2.1% |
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
| compressed_size_bytes | 48526379 | 28835385 | +40.6% |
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
| Index digest | sha256:1d04200c2ece... | sha256:e67eeead736f... | sha256:ac44f72e39ba... | sha256:a0436eefa5ef... |
| Image created (age days) | 2026-11-23T00:00:00Z (9.0) | 2026-11-23T00:00:00Z (9.0) | 2026-11-30T00:00:00Z (2.0) | 2026-11-30T00:00:00Z (2.0) |
| Compressed size | 48.4 MB | 28.1 MB | 32.0 MB | 28.8 MB |
| Uncompressed size | 139.0 MB | 97.2 MB | 104.0 MB | 93.0 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 88 | 88 | 92 | 92 |
| Grype findings | 241 | 241 | 242 | 242 |
| Grype unique IDs | 110 | 110 | 111 | 111 |
| Grype by severity | 2/52/97/19/68/3 | 2/52/97/19/68/3 | 2/53/96/18/70/3 | 2/53/96/18/70/3 |
| Grype fixable | 11 | 11 | 0 | 0 |
| Grype release-policy view | 11 | 11 | 0 | 0 |
| Trivy findings | 254 | 254 | 255 | 255 |
| Trivy unique IDs | 122 | 122 | 123 | 123 |
| Trivy by severity | 1/38/113/91/0/11 | 1/38/113/91/0/11 | 1/32/114/97/0/11 | 1/32/114/97/0/11 |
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
| compressed_size_bytes | 48412261 | 32008029 | +33.9% |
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
| compressed_size_bytes | 28144305 | 28785984 | -2.3% |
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
| compressed_size_bytes | 48412261 | 28785984 | +40.5% |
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
| Index digest | sha256:15da97ed9aa9... | sha256:1956220f2083... | sha256:d2b4400fc90c... | sha256:7494ddfd4947... |
| Image created (age days) | 2026-11-02T20:43:44.182986066Z (29.2) | 2026-12-01T05:48:25.009725007Z (0.8) | 2026-12-01T23:49:28.605280582Z (0.0) | 2026-12-01T23:57:46.788552745Z (0.0) |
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
| compressed_size_bytes | 69801374 | 38469803 | +44.9% |
| uncompressed_size_bytes | 185490576 | 90322875 | +51.3% |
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
| compressed_size_bytes | 56750819 | 36880135 | +35.0% |
| uncompressed_size_bytes | 137828268 | 86689529 | +37.1% |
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
| compressed_size_bytes | 69801374 | 36880135 | +47.2% |
| uncompressed_size_bytes | 185490576 | 86689529 | +53.3% |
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
| Index digest | sha256:15da97ed9aa9... | sha256:1956220f2083... | sha256:d2b4400fc90c... | sha256:7494ddfd4947... |
| Image created (age days) | 2026-11-02T20:43:38.83451182Z (29.2) | 2026-12-01T05:48:25.791192969Z (0.8) | 2026-12-01T23:55:40.897681488Z (0.0) | 2026-12-02T00:03:55.82755251Z (0.0) |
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
| compressed_size_bytes | 66179866 | 35412253 | +46.5% |
| uncompressed_size_bytes | 194995900 | 90367613 | +53.7% |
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
| compressed_size_bytes | 53116521 | 33972993 | +36.0% |
| uncompressed_size_bytes | 142820696 | 86962983 | +39.1% |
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
| compressed_size_bytes | 66179866 | 33972993 | +48.7% |
| uncompressed_size_bytes | 194995900 | 86962983 | +55.4% |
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
| Index digest | sha256:562111b88caa... | _unavailable_ | sha256:379a457ccb76... | sha256:05fd215a935a... |
| Image created (age days) | 2026-11-10T18:35:18.402877569Z (21.3) | _unavailable_ | 2026-12-01T23:53:57.714126602Z (0.0) | 2026-12-01T23:54:30.186581863Z (0.0) |
| Compressed size | 29.8 MB | _unavailable_ | 29.8 MB | 26.6 MB |
| Uncompressed size | 78.2 MB | _unavailable_ | 78.6 MB | 68.7 MB |
| Layers | 1 | _unavailable_ | 1 | 2 |
| Default user | (empty = root) | _unavailable_ | (empty = root) | 65532:65532 |
| Packages (unique) | 92 | _unavailable_ | 94 | 94 |
| Grype findings | 90 | _unavailable_ | 98 | 98 |
| Grype unique IDs | 55 | _unavailable_ | 52 | 52 |
| Grype by severity | 0/0/81/7/2/0 | _unavailable_ | 0/0/89/7/2/0 | 0/0/89/7/2/0 |
| Grype fixable | 12 | _unavailable_ | 6 | 6 |
| Grype release-policy view | 12 | _unavailable_ | 6 | 6 |
| Trivy findings | 50 | _unavailable_ | 45 | 45 |
| Trivy unique IDs | 29 | _unavailable_ | 26 | 26 |
| Trivy by severity | 0/0/45/5/0/0 | _unavailable_ | 0/0/40/5/0/0 | 0/0/40/5/0/0 |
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
| compressed_size_bytes | 29793297 | 29762287 | +0.1% |
| uncompressed_size_bytes | 78201283 | 78613317 | -0.5% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 90 | 98 | -8.9% |
| grype_unique_ids | 55 | 52 | +5.5% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 12 | 6 | +50.0% |
| grype_policy_findings | 12 | 6 | +50.0% |
| trivy_findings | 50 | 45 | +10.0% |
| trivy_unique_ids | 29 | 26 | +10.3% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 12 | 6 | +50.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - unavailable  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | n/a | 26554930 | n/a |
| uncompressed_size_bytes | n/a | 68697588 | n/a |
| layer_count | n/a | 2 | n/a |
| packages_total | n/a | 94 | n/a |
| grype_findings | n/a | 98 | n/a |
| grype_unique_ids | n/a | 52 | n/a |
| grype_critical | n/a | 0 | n/a |
| grype_high | n/a | 0 | n/a |
| grype_fixable | n/a | 6 | n/a |
| grype_policy_findings | n/a | 6 | n/a |
| trivy_findings | n/a | 45 | n/a |
| trivy_unique_ids | n/a | 26 | n/a |
| trivy_critical | n/a | 0 | n/a |
| trivy_high | n/a | 0 | n/a |
| trivy_fixable | n/a | 6 | n/a |
| setuid_count | n/a | 0 | n/a |
| setgid_count | n/a | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 29793297 | 26554930 | +10.9% |
| uncompressed_size_bytes | 78201283 | 68697588 | +12.2% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 90 | 98 | -8.9% |
| grype_unique_ids | 55 | 52 | +5.5% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 12 | 6 | +50.0% |
| grype_policy_findings | 12 | 6 | +50.0% |
| trivy_findings | 50 | 45 | +10.0% |
| trivy_unique_ids | 29 | 26 | +10.3% |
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
| Index digest | sha256:562111b88caa... | _unavailable_ | sha256:379a457ccb76... | sha256:05fd215a935a... |
| Image created (age days) | 2026-11-10T18:31:22.645040151Z (21.3) | _unavailable_ | 2026-12-01T23:56:32.76387178Z (0.0) | 2026-12-01T23:56:58.81177324Z (0.0) |
| Compressed size | 29.0 MB | _unavailable_ | 29.1 MB | 26.0 MB |
| Uncompressed size | 100.8 MB | _unavailable_ | 101.3 MB | 90.2 MB |
| Layers | 1 | _unavailable_ | 1 | 2 |
| Default user | (empty = root) | _unavailable_ | (empty = root) | 65532:65532 |
| Packages (unique) | 92 | _unavailable_ | 94 | 94 |
| Grype findings | 90 | _unavailable_ | 98 | 98 |
| Grype unique IDs | 55 | _unavailable_ | 52 | 52 |
| Grype by severity | 0/0/81/7/2/0 | _unavailable_ | 0/0/89/7/2/0 | 0/0/89/7/2/0 |
| Grype fixable | 12 | _unavailable_ | 6 | 6 |
| Grype release-policy view | 12 | _unavailable_ | 6 | 6 |
| Trivy findings | 50 | _unavailable_ | 45 | 45 |
| Trivy unique IDs | 29 | _unavailable_ | 26 | 26 |
| Trivy by severity | 0/0/45/5/0/0 | _unavailable_ | 0/0/40/5/0/0 | 0/0/40/5/0/0 |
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
| compressed_size_bytes | 28965318 | 29137808 | -0.6% |
| uncompressed_size_bytes | 100826048 | 101270983 | -0.4% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 90 | 98 | -8.9% |
| grype_unique_ids | 55 | 52 | +5.5% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 12 | 6 | +50.0% |
| grype_policy_findings | 12 | 6 | +50.0% |
| trivy_findings | 50 | 45 | +10.0% |
| trivy_unique_ids | 29 | 26 | +10.3% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 12 | 6 | +50.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - unavailable  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | n/a | 25973608 | n/a |
| uncompressed_size_bytes | n/a | 90209879 | n/a |
| layer_count | n/a | 2 | n/a |
| packages_total | n/a | 94 | n/a |
| grype_findings | n/a | 98 | n/a |
| grype_unique_ids | n/a | 52 | n/a |
| grype_critical | n/a | 0 | n/a |
| grype_high | n/a | 0 | n/a |
| grype_fixable | n/a | 6 | n/a |
| grype_policy_findings | n/a | 6 | n/a |
| trivy_findings | n/a | 45 | n/a |
| trivy_unique_ids | n/a | 26 | n/a |
| trivy_critical | n/a | 0 | n/a |
| trivy_high | n/a | 0 | n/a |
| trivy_fixable | n/a | 6 | n/a |
| setuid_count | n/a | 0 | n/a |
| setgid_count | n/a | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28965318 | 25973608 | +10.3% |
| uncompressed_size_bytes | 100826048 | 90209879 | +10.5% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 90 | 98 | -8.9% |
| grype_unique_ids | 55 | 52 | +5.5% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 12 | 6 | +50.0% |
| grype_policy_findings | 12 | 6 | +50.0% |
| trivy_findings | 50 | 45 | +10.0% |
| trivy_unique_ids | 29 | 26 | +10.3% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 12 | 6 | +50.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |
