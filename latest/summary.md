# Benchmark summary - run 20261213T200254Z

- **Status:** complete
- **Started / finished (UTC):** 2026-12-13T20:06:43Z / 2026-12-13T20:11:45Z
- **Commit:** 8f19b05d7a2f6c4c8cdd84ba0768889f9c347c85
- **Tools:** cosign v3.1.5, crane v0.22.1, grype v0.115.0, syft v1.46.0, trivy v0.72.0
- **Grype DB:** v6.1.10 built 2026-12-13T06:22:24Z (sha256:310ac765ff213df4ecf3cdde5c5faf52cd177e960e939fd4c8612323b791e419)
- **Trivy DB:** v2 updated 2026-12-13T19:11:20.665019061Z (sha256:fb1a7a6d1478d85c70ba7d05ff578d9e9b5f090daa4b658e65b1d0257b4ff21e)
- **Same DB snapshot for every image:** yes

Severity columns are critical/high/medium/low/negligible/unknown. `_failed_`, `_unavailable_`, `_unsupported_` and `_skipped_` mean the metric was **not measured** - they are never zero. Zero reported findings do not mean an image is free of vulnerabilities. See `docs/METHODOLOGY.md` in the source repository for definitions and limitations.

## almalinux 9 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/almalinux:9 | docker.io/library/almalinux:9-minimal | quay.io/iamenr0s/almalinux-hardened:9-full | quay.io/iamenr0s/almalinux-hardened:9-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:02df05719ef2... | sha256:4af44be4e5e2... | sha256:dbfce0bb38a6... | sha256:f6fd89a50194... |
| Image created (age days) | 2026-11-16T21:44:57.882663708Z (26.9) | 2026-11-16T21:44:54.600142845Z (26.9) | 2026-12-13T15:55:26.362535339Z (0.2) | 2026-12-13T16:05:54.598078543Z (0.2) |
| Compressed size | 71.7 MB | 36.2 MB | 52.6 MB | 51.3 MB |
| Uncompressed size | 193.6 MB | 94.2 MB | 144.9 MB | 141.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 166 | 102 | 127 | 127 |
| Grype findings | 652 | 240 | 269 | 269 |
| Grype unique IDs | 417 | 161 | 168 | 168 |
| Grype by severity | 0/36/271/341/4/0 | 0/25/108/107/0/0 | 0/2/135/132/0/0 | 0/2/135/132/0/0 |
| Grype fixable | 117 | 83 | 0 | 0 |
| Grype release-policy view | 99 | 65 | 0 | 0 |
| Trivy findings | 104 | 70 | 0 | 0 |
| Trivy unique IDs | 64 | 57 | 0 | 0 |
| Trivy by severity | 0/78/26/0/0/0 | 0/58/12/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Trivy fixable | 104 | 70 | 0 | 0 |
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
| compressed_size_bytes | 71694146 | 52640503 | +26.6% |
| uncompressed_size_bytes | 193624296 | 144906055 | +25.2% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 652 | 269 | +58.7% |
| grype_unique_ids | 417 | 168 | +59.7% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 36 | 2 | +94.4% |
| grype_fixable | 117 | 0 | +100.0% |
| grype_policy_findings | 99 | 0 | +100.0% |
| trivy_findings | 104 | 0 | +100.0% |
| trivy_unique_ids | 64 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 78 | 0 | +100.0% |
| trivy_fixable | 104 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 36247391 | 51318385 | -41.6% |
| uncompressed_size_bytes | 94218214 | 141187055 | -49.9% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 102 | 127 | -24.5% |
| grype_findings | 240 | 269 | -12.1% |
| grype_unique_ids | 161 | 168 | -4.3% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 25 | 2 | +92.0% |
| grype_fixable | 83 | 0 | +100.0% |
| grype_policy_findings | 65 | 0 | +100.0% |
| trivy_findings | 70 | 0 | +100.0% |
| trivy_unique_ids | 57 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 58 | 0 | +100.0% |
| trivy_fixable | 70 | 0 | +100.0% |
| setuid_count | 3 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 71694146 | 51318385 | +28.4% |
| uncompressed_size_bytes | 193624296 | 141187055 | +27.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 652 | 269 | +58.7% |
| grype_unique_ids | 417 | 168 | +59.7% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 36 | 2 | +94.4% |
| grype_fixable | 117 | 0 | +100.0% |
| grype_policy_findings | 99 | 0 | +100.0% |
| trivy_findings | 104 | 0 | +100.0% |
| trivy_unique_ids | 64 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 78 | 0 | +100.0% |
| trivy_fixable | 104 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

## almalinux 9 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/almalinux:9 | docker.io/library/almalinux:9-minimal | quay.io/iamenr0s/almalinux-hardened:9-full | quay.io/iamenr0s/almalinux-hardened:9-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:02df05719ef2... | sha256:4af44be4e5e2... | sha256:dbfce0bb38a6... | sha256:f6fd89a50194... |
| Image created (age days) | 2026-11-16T21:45:16.985987064Z (26.9) | 2026-11-16T21:45:56.281089692Z (26.9) | 2026-12-13T15:59:41.044981655Z (0.2) | 2026-12-13T16:10:13.712048349Z (0.2) |
| Compressed size | 70.5 MB | 34.7 MB | 51.1 MB | 49.8 MB |
| Uncompressed size | 210.7 MB | 96.6 MB | 149.9 MB | 146.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 166 | 102 | 127 | 127 |
| Grype findings | 652 | 240 | 269 | 269 |
| Grype unique IDs | 417 | 161 | 168 | 168 |
| Grype by severity | 0/36/271/341/4/0 | 0/25/108/107/0/0 | 0/2/135/132/0/0 | 0/2/135/132/0/0 |
| Grype fixable | 117 | 83 | 0 | 0 |
| Grype release-policy view | 99 | 65 | 0 | 0 |
| Trivy findings | 104 | 70 | 0 | 0 |
| Trivy unique IDs | 64 | 57 | 0 | 0 |
| Trivy by severity | 0/78/26/0/0/0 | 0/58/12/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Trivy fixable | 104 | 70 | 0 | 0 |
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
| compressed_size_bytes | 70521475 | 51091868 | +27.6% |
| uncompressed_size_bytes | 210658916 | 149924041 | +28.8% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 652 | 269 | +58.7% |
| grype_unique_ids | 417 | 168 | +59.7% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 36 | 2 | +94.4% |
| grype_fixable | 117 | 0 | +100.0% |
| grype_policy_findings | 99 | 0 | +100.0% |
| trivy_findings | 104 | 0 | +100.0% |
| trivy_unique_ids | 64 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 78 | 0 | +100.0% |
| trivy_fixable | 104 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 34691843 | 49776452 | -43.5% |
| uncompressed_size_bytes | 96570933 | 146184206 | -51.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 102 | 127 | -24.5% |
| grype_findings | 240 | 269 | -12.1% |
| grype_unique_ids | 161 | 168 | -4.3% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 25 | 2 | +92.0% |
| grype_fixable | 83 | 0 | +100.0% |
| grype_policy_findings | 65 | 0 | +100.0% |
| trivy_findings | 70 | 0 | +100.0% |
| trivy_unique_ids | 57 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 58 | 0 | +100.0% |
| trivy_fixable | 70 | 0 | +100.0% |
| setuid_count | 3 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 70521475 | 49776452 | +29.4% |
| uncompressed_size_bytes | 210658916 | 146184206 | +30.6% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 652 | 269 | +58.7% |
| grype_unique_ids | 417 | 168 | +59.7% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 36 | 2 | +94.4% |
| grype_fixable | 117 | 0 | +100.0% |
| grype_policy_findings | 99 | 0 | +100.0% |
| trivy_findings | 104 | 0 | +100.0% |
| trivy_unique_ids | 64 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 78 | 0 | +100.0% |
| trivy_fixable | 104 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

## debian 12 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/debian:12 | docker.io/library/debian:12-slim | quay.io/iamenr0s/debian-hardened:12-full | quay.io/iamenr0s/debian-hardened:12-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:1d04200c2ece... | sha256:e67eeead736f... | sha256:8ee4207d466e... | sha256:06a7bbe5fccf... |
| Image created (age days) | 2026-11-23T00:00:00Z (20.8) | 2026-11-23T00:00:00Z (20.8) | 2026-12-09T00:00:00Z (4.8) | 2026-12-09T00:00:00Z (4.8) |
| Compressed size | 48.5 MB | 28.2 MB | 32.1 MB | 28.9 MB |
| Uncompressed size | 116.6 MB | 74.9 MB | 81.9 MB | 72.0 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 88 | 88 | 92 | 92 |
| Grype findings | 242 | 242 | 205 | 205 |
| Grype unique IDs | 114 | 114 | 108 | 108 |
| Grype by severity | 2/51/98/23/68/0 | 2/51/98/23/68/0 | 2/34/79/20/70/0 | 2/34/79/20/70/0 |
| Grype fixable | 51 | 51 | 0 | 0 |
| Grype release-policy view | 35 | 35 | 0 | 0 |
| Trivy findings | 258 | 258 | 221 | 221 |
| Trivy unique IDs | 129 | 129 | 123 | 123 |
| Trivy by severity | 1/24/118/99/0/16 | 1/24/118/99/0/16 | 1/8/99/97/0/16 | 1/8/99/97/0/16 |
| Trivy fixable | 51 | 51 | 0 | 0 |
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
| compressed_size_bytes | 48526379 | 32134361 | +33.8% |
| uncompressed_size_bytes | 116607244 | 81915090 | +29.8% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 242 | 205 | +15.3% |
| grype_unique_ids | 114 | 108 | +5.3% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 51 | 34 | +33.3% |
| grype_fixable | 51 | 0 | +100.0% |
| grype_policy_findings | 35 | 0 | +100.0% |
| trivy_findings | 258 | 221 | +14.3% |
| trivy_unique_ids | 129 | 123 | +4.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 24 | 8 | +66.7% |
| trivy_fixable | 51 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28247960 | 28875090 | -2.2% |
| uncompressed_size_bytes | 74867382 | 71985741 | +3.9% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 242 | 205 | +15.3% |
| grype_unique_ids | 114 | 108 | +5.3% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 51 | 34 | +33.3% |
| grype_fixable | 51 | 0 | +100.0% |
| grype_policy_findings | 35 | 0 | +100.0% |
| trivy_findings | 258 | 221 | +14.3% |
| trivy_unique_ids | 129 | 123 | +4.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 24 | 8 | +66.7% |
| trivy_fixable | 51 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 48526379 | 28875090 | +40.5% |
| uncompressed_size_bytes | 116607244 | 71985741 | +38.3% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 242 | 205 | +15.3% |
| grype_unique_ids | 114 | 108 | +5.3% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 51 | 34 | +33.3% |
| grype_fixable | 51 | 0 | +100.0% |
| grype_policy_findings | 35 | 0 | +100.0% |
| trivy_findings | 258 | 221 | +14.3% |
| trivy_unique_ids | 129 | 123 | +4.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 24 | 8 | +66.7% |
| trivy_fixable | 51 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

## debian 12 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/debian:12 | docker.io/library/debian:12-slim | quay.io/iamenr0s/debian-hardened:12-full | quay.io/iamenr0s/debian-hardened:12-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:1d04200c2ece... | sha256:e67eeead736f... | sha256:8ee4207d466e... | sha256:06a7bbe5fccf... |
| Image created (age days) | 2026-11-23T00:00:00Z (20.8) | 2026-11-23T00:00:00Z (20.8) | 2026-12-09T00:00:00Z (4.8) | 2026-12-09T00:00:00Z (4.8) |
| Compressed size | 48.4 MB | 28.1 MB | 32.1 MB | 28.8 MB |
| Uncompressed size | 139.0 MB | 97.2 MB | 104.3 MB | 93.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 88 | 88 | 92 | 92 |
| Grype findings | 242 | 242 | 205 | 205 |
| Grype unique IDs | 114 | 114 | 108 | 108 |
| Grype by severity | 2/51/98/23/68/0 | 2/51/98/23/68/0 | 2/34/79/20/70/0 | 2/34/79/20/70/0 |
| Grype fixable | 51 | 51 | 0 | 0 |
| Grype release-policy view | 35 | 35 | 0 | 0 |
| Trivy findings | 258 | 258 | 221 | 221 |
| Trivy unique IDs | 129 | 129 | 123 | 123 |
| Trivy by severity | 1/24/118/99/0/16 | 1/24/118/99/0/16 | 1/8/99/97/0/16 | 1/8/99/97/0/16 |
| Trivy fixable | 51 | 51 | 0 | 0 |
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
| compressed_size_bytes | 48412261 | 32065225 | +33.8% |
| uncompressed_size_bytes | 138981529 | 104270448 | +25.0% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 242 | 205 | +15.3% |
| grype_unique_ids | 114 | 108 | +5.3% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 51 | 34 | +33.3% |
| grype_fixable | 51 | 0 | +100.0% |
| grype_policy_findings | 35 | 0 | +100.0% |
| trivy_findings | 258 | 221 | +14.3% |
| trivy_unique_ids | 129 | 123 | +4.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 24 | 8 | +66.7% |
| trivy_fixable | 51 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28144305 | 28839838 | -2.5% |
| uncompressed_size_bytes | 97241705 | 93219410 | +4.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 242 | 205 | +15.3% |
| grype_unique_ids | 114 | 108 | +5.3% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 51 | 34 | +33.3% |
| grype_fixable | 51 | 0 | +100.0% |
| grype_policy_findings | 35 | 0 | +100.0% |
| trivy_findings | 258 | 221 | +14.3% |
| trivy_unique_ids | 129 | 123 | +4.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 24 | 8 | +66.7% |
| trivy_fixable | 51 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 48412261 | 28839838 | +40.4% |
| uncompressed_size_bytes | 138981529 | 93219410 | +32.9% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 242 | 205 | +15.3% |
| grype_unique_ids | 114 | 108 | +5.3% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 51 | 34 | +33.3% |
| grype_fixable | 51 | 0 | +100.0% |
| grype_policy_findings | 35 | 0 | +100.0% |
| trivy_findings | 258 | 221 | +14.3% |
| trivy_unique_ids | 129 | 123 | +4.7% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 24 | 8 | +66.7% |
| trivy_fixable | 51 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

## fedora 44 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/fedora:44 | registry.fedoraproject.org/fedora-minimal:44 | quay.io/iamenr0s/fedora-hardened:44-full | quay.io/iamenr0s/fedora-hardened:44-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:15da97ed9aa9... | sha256:1dc71a24540b... | sha256:ce9f5220b0be... | sha256:ee0f9105e8b1... |
| Image created (age days) | 2026-11-02T20:43:44.182986066Z (41.0) | 2026-12-13T05:48:26.456413178Z (0.6) | 2026-12-13T16:07:10.737201199Z (0.2) | 2026-12-13T16:08:07.425394071Z (0.2) |
| Compressed size | 69.8 MB | 56.9 MB | 38.5 MB | 36.9 MB |
| Uncompressed size | 185.5 MB | 138.3 MB | 90.3 MB | 86.7 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 147 | 106 | 99 | 99 |
| Grype findings | 90 | 0 | 0 | 0 |
| Grype unique IDs | 60 | 0 | 0 | 0 |
| Grype by severity | 0/51/39/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Grype fixable | 90 | 0 | 0 | 0 |
| Grype release-policy view | 76 | 0 | 0 | 0 |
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
| compressed_size_bytes | 69801374 | 38481295 | +44.9% |
| uncompressed_size_bytes | 185490576 | 90316243 | +51.3% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 90 | 0 | +100.0% |
| grype_unique_ids | 60 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 51 | 0 | +100.0% |
| grype_fixable | 90 | 0 | +100.0% |
| grype_policy_findings | 76 | 0 | +100.0% |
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
| compressed_size_bytes | 56869918 | 36888987 | +35.1% |
| uncompressed_size_bytes | 138298402 | 86688792 | +37.3% |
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
| compressed_size_bytes | 69801374 | 36888987 | +47.1% |
| uncompressed_size_bytes | 185490576 | 86688792 | +53.3% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 90 | 0 | +100.0% |
| grype_unique_ids | 60 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 51 | 0 | +100.0% |
| grype_fixable | 90 | 0 | +100.0% |
| grype_policy_findings | 76 | 0 | +100.0% |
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
| Index digest | sha256:15da97ed9aa9... | sha256:1dc71a24540b... | sha256:ce9f5220b0be... | sha256:ee0f9105e8b1... |
| Image created (age days) | 2026-11-02T20:43:38.83451182Z (41.0) | 2026-12-13T05:47:50.524482395Z (0.6) | 2026-12-13T16:12:35.287710882Z (0.2) | 2026-12-13T16:15:40.179576853Z (0.2) |
| Compressed size | 66.2 MB | 53.3 MB | 35.4 MB | 34.0 MB |
| Uncompressed size | 195.0 MB | 143.3 MB | 90.3 MB | 86.9 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 147 | 106 | 99 | 99 |
| Grype findings | 90 | 0 | 0 | 0 |
| Grype unique IDs | 60 | 0 | 0 | 0 |
| Grype by severity | 0/51/39/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Grype fixable | 90 | 0 | 0 | 0 |
| Grype release-policy view | 76 | 0 | 0 | 0 |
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
| compressed_size_bytes | 66179866 | 35417039 | +46.5% |
| uncompressed_size_bytes | 194995900 | 90339693 | +53.7% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 90 | 0 | +100.0% |
| grype_unique_ids | 60 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 51 | 0 | +100.0% |
| grype_fixable | 90 | 0 | +100.0% |
| grype_policy_findings | 76 | 0 | +100.0% |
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
| compressed_size_bytes | 53322041 | 33976952 | +36.3% |
| uncompressed_size_bytes | 143295513 | 86935411 | +39.3% |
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
| compressed_size_bytes | 66179866 | 33976952 | +48.7% |
| uncompressed_size_bytes | 194995900 | 86935411 | +55.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 90 | 0 | +100.0% |
| grype_unique_ids | 60 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 51 | 0 | +100.0% |
| grype_fixable | 90 | 0 | +100.0% |
| grype_policy_findings | 76 | 0 | +100.0% |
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
| Index digest | sha256:168a88cc61bd... | _unavailable_ | sha256:7681d0a130a3... | sha256:4b5ba71d6f8d... |
| Image created (age days) | 2026-11-23T10:52:29.664632547Z (20.4) | _unavailable_ | 2026-12-13T16:04:59.332107642Z (0.2) | 2026-12-13T16:03:08.003860383Z (0.2) |
| Compressed size | 29.8 MB | _unavailable_ | 29.8 MB | 26.6 MB |
| Uncompressed size | 78.2 MB | _unavailable_ | 78.6 MB | 68.7 MB |
| Layers | 1 | _unavailable_ | 1 | 2 |
| Default user | (empty = root) | _unavailable_ | (empty = root) | 65532:65532 |
| Packages (unique) | 92 | _unavailable_ | 94 | 94 |
| Grype findings | 92 | _unavailable_ | 75 | 75 |
| Grype unique IDs | 51 | _unavailable_ | 40 | 40 |
| Grype by severity | 0/2/81/7/2/0 | _unavailable_ | 0/0/66/7/2/0 | 0/0/66/7/2/0 |
| Grype fixable | 26 | _unavailable_ | 6 | 6 |
| Grype release-policy view | 26 | _unavailable_ | 6 | 6 |
| Trivy findings | 70 | _unavailable_ | 50 | 50 |
| Trivy unique IDs | 41 | _unavailable_ | 29 | 29 |
| Trivy by severity | 0/2/63/5/0/0 | _unavailable_ | 0/0/45/5/0/0 | 0/0/45/5/0/0 |
| Trivy fixable | 29 | _unavailable_ | 6 | 6 |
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
| compressed_size_bytes | 29793821 | 29763616 | +0.1% |
| uncompressed_size_bytes | 78202872 | 78613302 | -0.5% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 92 | 75 | +18.5% |
| grype_unique_ids | 51 | 40 | +21.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 2 | 0 | +100.0% |
| grype_fixable | 26 | 6 | +76.9% |
| grype_policy_findings | 26 | 6 | +76.9% |
| trivy_findings | 70 | 50 | +28.6% |
| trivy_unique_ids | 41 | 29 | +29.3% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 2 | 0 | +100.0% |
| trivy_fixable | 29 | 6 | +79.3% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - unavailable  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | n/a | 26550104 | n/a |
| uncompressed_size_bytes | n/a | 68697573 | n/a |
| layer_count | n/a | 2 | n/a |
| packages_total | n/a | 94 | n/a |
| grype_findings | n/a | 75 | n/a |
| grype_unique_ids | n/a | 40 | n/a |
| grype_critical | n/a | 0 | n/a |
| grype_high | n/a | 0 | n/a |
| grype_fixable | n/a | 6 | n/a |
| grype_policy_findings | n/a | 6 | n/a |
| trivy_findings | n/a | 50 | n/a |
| trivy_unique_ids | n/a | 29 | n/a |
| trivy_critical | n/a | 0 | n/a |
| trivy_high | n/a | 0 | n/a |
| trivy_fixable | n/a | 6 | n/a |
| setuid_count | n/a | 0 | n/a |
| setgid_count | n/a | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 29793821 | 26550104 | +10.9% |
| uncompressed_size_bytes | 78202872 | 68697573 | +12.2% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 92 | 75 | +18.5% |
| grype_unique_ids | 51 | 40 | +21.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 2 | 0 | +100.0% |
| grype_fixable | 26 | 6 | +76.9% |
| grype_policy_findings | 26 | 6 | +76.9% |
| trivy_findings | 70 | 50 | +28.6% |
| trivy_unique_ids | 41 | 29 | +29.3% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 2 | 0 | +100.0% |
| trivy_fixable | 29 | 6 | +79.3% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

## ubuntu 24.04 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/ubuntu:24.04 | _not published_ | quay.io/iamenr0s/ubuntu-hardened:24.04-full | quay.io/iamenr0s/ubuntu-hardened:24.04-micro |
| Status | ok | unavailable | ok | ok |
| Index digest | sha256:168a88cc61bd... | _unavailable_ | sha256:7681d0a130a3... | sha256:4b5ba71d6f8d... |
| Image created (age days) | 2026-11-23T10:53:48.523008475Z (20.4) | _unavailable_ | 2026-12-13T16:08:11.600428219Z (0.2) | 2026-12-13T16:06:09.81402577Z (0.2) |
| Compressed size | 29.0 MB | _unavailable_ | 29.1 MB | 26.0 MB |
| Uncompressed size | 100.8 MB | _unavailable_ | 101.3 MB | 90.2 MB |
| Layers | 1 | _unavailable_ | 1 | 2 |
| Default user | (empty = root) | _unavailable_ | (empty = root) | 65532:65532 |
| Packages (unique) | 92 | _unavailable_ | 94 | 94 |
| Grype findings | 92 | _unavailable_ | 75 | 75 |
| Grype unique IDs | 51 | _unavailable_ | 40 | 40 |
| Grype by severity | 0/2/81/7/2/0 | _unavailable_ | 0/0/66/7/2/0 | 0/0/66/7/2/0 |
| Grype fixable | 26 | _unavailable_ | 6 | 6 |
| Grype release-policy view | 26 | _unavailable_ | 6 | 6 |
| Trivy findings | 70 | _unavailable_ | 50 | 50 |
| Trivy unique IDs | 41 | _unavailable_ | 29 | 29 |
| Trivy by severity | 0/2/63/5/0/0 | _unavailable_ | 0/0/45/5/0/0 | 0/0/45/5/0/0 |
| Trivy fixable | 29 | _unavailable_ | 6 | 6 |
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
| compressed_size_bytes | 28964379 | 29143526 | -0.6% |
| uncompressed_size_bytes | 100827637 | 101270980 | -0.4% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 92 | 75 | +18.5% |
| grype_unique_ids | 51 | 40 | +21.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 2 | 0 | +100.0% |
| grype_fixable | 26 | 6 | +76.9% |
| grype_policy_findings | 26 | 6 | +76.9% |
| trivy_findings | 70 | 50 | +28.6% |
| trivy_unique_ids | 41 | 29 | +29.3% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 2 | 0 | +100.0% |
| trivy_fixable | 29 | 6 | +79.3% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - unavailable  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | n/a | 25976197 | n/a |
| uncompressed_size_bytes | n/a | 90209876 | n/a |
| layer_count | n/a | 2 | n/a |
| packages_total | n/a | 94 | n/a |
| grype_findings | n/a | 75 | n/a |
| grype_unique_ids | n/a | 40 | n/a |
| grype_critical | n/a | 0 | n/a |
| grype_high | n/a | 0 | n/a |
| grype_fixable | n/a | 6 | n/a |
| grype_policy_findings | n/a | 6 | n/a |
| trivy_findings | n/a | 50 | n/a |
| trivy_unique_ids | n/a | 29 | n/a |
| trivy_critical | n/a | 0 | n/a |
| trivy_high | n/a | 0 | n/a |
| trivy_fixable | n/a | 6 | n/a |
| setuid_count | n/a | 0 | n/a |
| setgid_count | n/a | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28964379 | 25976197 | +10.3% |
| uncompressed_size_bytes | 100827637 | 90209876 | +10.5% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 92 | 75 | +18.5% |
| grype_unique_ids | 51 | 40 | +21.6% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 2 | 0 | +100.0% |
| grype_fixable | 26 | 6 | +76.9% |
| grype_policy_findings | 26 | 6 | +76.9% |
| trivy_findings | 70 | 50 | +28.6% |
| trivy_unique_ids | 41 | 29 | +29.3% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 2 | 0 | +100.0% |
| trivy_fixable | 29 | 6 | +79.3% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |
