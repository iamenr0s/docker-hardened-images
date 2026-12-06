# Benchmark summary - run 20261206T143047Z

- **Status:** complete
- **Started / finished (UTC):** 2026-12-06T14:34:10Z / 2026-12-06T14:39:28Z
- **Commit:** fbb6fc45192f9729079b00613d68fa47faf41858
- **Tools:** cosign v3.1.5, crane v0.22.1, grype v0.115.0, syft v1.46.0, trivy v0.72.0
- **Grype DB:** v6.1.10 built 2026-12-06T06:20:04Z (sha256:0a1374c49ff7d19ba620501b73b6316fcac293a89651ed2dd2bd01dcf15c7e3c)
- **Trivy DB:** v2 updated 2026-12-06T13:05:18.395091984Z (sha256:076099e670fcb6de933b338693f1aab2d2ea650044e17ebb32b669a899a8acdf)
- **Same DB snapshot for every image:** yes

Severity columns are critical/high/medium/low/negligible/unknown. `_failed_`, `_unavailable_`, `_unsupported_` and `_skipped_` mean the metric was **not measured** - they are never zero. Zero reported findings do not mean an image is free of vulnerabilities. See `docs/METHODOLOGY.md` in the source repository for definitions and limitations.

## almalinux 9 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/almalinux:9 | docker.io/library/almalinux:9-minimal | quay.io/iamenr0s/almalinux-hardened:9-full | quay.io/iamenr0s/almalinux-hardened:9-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:02df05719ef2... | sha256:4af44be4e5e2... | sha256:55d8b16b54e2... | sha256:a5e1d452e9b9... |
| Image created (age days) | 2026-11-16T21:44:57.882663708Z (19.7) | 2026-11-16T21:44:54.600142845Z (19.7) | 2026-12-06T10:17:36.39015556Z (0.2) | 2026-12-06T10:17:48.066944821Z (0.2) |
| Compressed size | 71.7 MB | 36.2 MB | 52.6 MB | 51.3 MB |
| Uncompressed size | 193.6 MB | 94.2 MB | 144.9 MB | 141.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 166 | 102 | 127 | 127 |
| Grype findings | 632 | 233 | 319 | 319 |
| Grype unique IDs | 410 | 158 | 188 | 188 |
| Grype by severity | 0/32/258/338/4/0 | 0/22/107/104/0/0 | 0/11/171/137/0/0 | 0/11/171/137/0/0 |
| Grype fixable | 48 | 41 | 0 | 0 |
| Grype release-policy view | 31 | 24 | 0 | 0 |
| Trivy findings | 48 | 41 | 0 | 0 |
| Trivy unique IDs | 42 | 36 | 0 | 0 |
| Trivy by severity | 0/43/5/0/0/0 | 0/38/3/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Trivy fixable | 48 | 41 | 0 | 0 |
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
| compressed_size_bytes | 71694146 | 52634727 | +26.6% |
| uncompressed_size_bytes | 193624296 | 144872529 | +25.2% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 632 | 319 | +49.5% |
| grype_unique_ids | 410 | 188 | +54.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 32 | 11 | +65.6% |
| grype_fixable | 48 | 0 | +100.0% |
| grype_policy_findings | 31 | 0 | +100.0% |
| trivy_findings | 48 | 0 | +100.0% |
| trivy_unique_ids | 42 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 43 | 0 | +100.0% |
| trivy_fixable | 48 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 36247391 | 51303150 | -41.5% |
| uncompressed_size_bytes | 94218214 | 141153529 | -49.8% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 102 | 127 | -24.5% |
| grype_findings | 233 | 319 | -36.9% |
| grype_unique_ids | 158 | 188 | -19.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 22 | 11 | +50.0% |
| grype_fixable | 41 | 0 | +100.0% |
| grype_policy_findings | 24 | 0 | +100.0% |
| trivy_findings | 41 | 0 | +100.0% |
| trivy_unique_ids | 36 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 38 | 0 | +100.0% |
| trivy_fixable | 41 | 0 | +100.0% |
| setuid_count | 3 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 71694146 | 51303150 | +28.4% |
| uncompressed_size_bytes | 193624296 | 141153529 | +27.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 632 | 319 | +49.5% |
| grype_unique_ids | 410 | 188 | +54.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 32 | 11 | +65.6% |
| grype_fixable | 48 | 0 | +100.0% |
| grype_policy_findings | 31 | 0 | +100.0% |
| trivy_findings | 48 | 0 | +100.0% |
| trivy_unique_ids | 42 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 43 | 0 | +100.0% |
| trivy_fixable | 48 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

## almalinux 9 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/almalinux:9 | docker.io/library/almalinux:9-minimal | quay.io/iamenr0s/almalinux-hardened:9-full | quay.io/iamenr0s/almalinux-hardened:9-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:02df05719ef2... | sha256:4af44be4e5e2... | sha256:55d8b16b54e2... | sha256:a5e1d452e9b9... |
| Image created (age days) | 2026-11-16T21:45:16.985987064Z (19.7) | 2026-11-16T21:45:56.281089692Z (19.7) | 2026-12-06T10:21:39.47882594Z (0.2) | 2026-12-06T10:23:11.256988771Z (0.2) |
| Compressed size | 70.5 MB | 34.7 MB | 51.1 MB | 49.8 MB |
| Uncompressed size | 210.7 MB | 96.6 MB | 149.9 MB | 146.2 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 166 | 102 | 127 | 127 |
| Grype findings | 632 | 233 | 319 | 319 |
| Grype unique IDs | 410 | 158 | 188 | 188 |
| Grype by severity | 0/32/258/338/4/0 | 0/22/107/104/0/0 | 0/11/171/137/0/0 | 0/11/171/137/0/0 |
| Grype fixable | 48 | 41 | 0 | 0 |
| Grype release-policy view | 31 | 24 | 0 | 0 |
| Trivy findings | 48 | 41 | 0 | 0 |
| Trivy unique IDs | 42 | 36 | 0 | 0 |
| Trivy by severity | 0/43/5/0/0/0 | 0/38/3/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Trivy fixable | 48 | 41 | 0 | 0 |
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
| compressed_size_bytes | 70521475 | 51064147 | +27.6% |
| uncompressed_size_bytes | 210658916 | 149915916 | +28.8% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 632 | 319 | +49.5% |
| grype_unique_ids | 410 | 188 | +54.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 32 | 11 | +65.6% |
| grype_fixable | 48 | 0 | +100.0% |
| grype_policy_findings | 31 | 0 | +100.0% |
| trivy_findings | 48 | 0 | +100.0% |
| trivy_unique_ids | 42 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 43 | 0 | +100.0% |
| trivy_fixable | 48 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 34691843 | 49751945 | -43.4% |
| uncompressed_size_bytes | 96570933 | 146176187 | -51.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 102 | 127 | -24.5% |
| grype_findings | 233 | 319 | -36.9% |
| grype_unique_ids | 158 | 188 | -19.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 22 | 11 | +50.0% |
| grype_fixable | 41 | 0 | +100.0% |
| grype_policy_findings | 24 | 0 | +100.0% |
| trivy_findings | 41 | 0 | +100.0% |
| trivy_unique_ids | 36 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 38 | 0 | +100.0% |
| trivy_fixable | 41 | 0 | +100.0% |
| setuid_count | 3 | 0 | +100.0% |
| setgid_count | 0 | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 70521475 | 49751945 | +29.4% |
| uncompressed_size_bytes | 210658916 | 146176187 | +30.6% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 166 | 127 | +23.5% |
| grype_findings | 632 | 319 | +49.5% |
| grype_unique_ids | 410 | 188 | +54.1% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 32 | 11 | +65.6% |
| grype_fixable | 48 | 0 | +100.0% |
| grype_policy_findings | 31 | 0 | +100.0% |
| trivy_findings | 48 | 0 | +100.0% |
| trivy_unique_ids | 42 | 0 | +100.0% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 43 | 0 | +100.0% |
| trivy_fixable | 48 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 2 | 0 | +100.0% |

## debian 12 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/debian:12 | docker.io/library/debian:12-slim | quay.io/iamenr0s/debian-hardened:12-full | quay.io/iamenr0s/debian-hardened:12-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:1d04200c2ece... | sha256:e67eeead736f... | sha256:46a049644453... | sha256:66165395a8e1... |
| Image created (age days) | 2026-11-23T00:00:00Z (13.6) | 2026-11-23T00:00:00Z (13.6) | 2026-12-04T05:13:18Z (2.4) | 2026-12-04T05:13:18Z (2.4) |
| Compressed size | 48.5 MB | 28.2 MB | 32.1 MB | 28.8 MB |
| Uncompressed size | 116.6 MB | 74.9 MB | 81.7 MB | 71.7 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 88 | 88 | 92 | 92 |
| Grype findings | 231 | 231 | 234 | 234 |
| Grype unique IDs | 108 | 108 | 110 | 110 |
| Grype by severity | 2/44/98/19/68/0 | 2/44/98/19/68/0 | 2/45/97/18/70/2 | 2/45/97/18/70/2 |
| Grype fixable | 11 | 11 | 0 | 0 |
| Grype release-policy view | 11 | 11 | 0 | 0 |
| Trivy findings | 247 | 247 | 250 | 250 |
| Trivy unique IDs | 123 | 123 | 125 | 125 |
| Trivy by severity | 1/22/115/99/0/10 | 1/22/115/99/0/10 | 1/16/116/107/0/10 | 1/16/116/107/0/10 |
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
| compressed_size_bytes | 48526379 | 32091525 | +33.9% |
| uncompressed_size_bytes | 116607244 | 81661532 | +30.0% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 231 | 234 | -1.3% |
| grype_unique_ids | 108 | 110 | -1.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 44 | 45 | -2.3% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 247 | 250 | -1.2% |
| trivy_unique_ids | 123 | 125 | -1.6% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 22 | 16 | +27.3% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28247960 | 28835299 | -2.1% |
| uncompressed_size_bytes | 74867382 | 71732183 | +4.2% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 231 | 234 | -1.3% |
| grype_unique_ids | 108 | 110 | -1.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 44 | 45 | -2.3% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 247 | 250 | -1.2% |
| trivy_unique_ids | 123 | 125 | -1.6% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 22 | 16 | +27.3% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 48526379 | 28835299 | +40.6% |
| uncompressed_size_bytes | 116607244 | 71732183 | +38.5% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 231 | 234 | -1.3% |
| grype_unique_ids | 108 | 110 | -1.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 44 | 45 | -2.3% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 247 | 250 | -1.2% |
| trivy_unique_ids | 123 | 125 | -1.6% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 22 | 16 | +27.3% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

## debian 12 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/debian:12 | docker.io/library/debian:12-slim | quay.io/iamenr0s/debian-hardened:12-full | quay.io/iamenr0s/debian-hardened:12-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:1d04200c2ece... | sha256:e67eeead736f... | sha256:46a049644453... | sha256:66165395a8e1... |
| Image created (age days) | 2026-11-23T00:00:00Z (13.6) | 2026-11-23T00:00:00Z (13.6) | 2026-12-04T05:13:18Z (2.4) | 2026-12-04T05:13:18Z (2.4) |
| Compressed size | 48.4 MB | 28.1 MB | 32.0 MB | 28.8 MB |
| Uncompressed size | 139.0 MB | 97.2 MB | 104.0 MB | 93.0 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 88 | 88 | 92 | 92 |
| Grype findings | 231 | 231 | 234 | 234 |
| Grype unique IDs | 108 | 108 | 110 | 110 |
| Grype by severity | 2/44/98/19/68/0 | 2/44/98/19/68/0 | 2/45/97/18/70/2 | 2/45/97/18/70/2 |
| Grype fixable | 11 | 11 | 0 | 0 |
| Grype release-policy view | 11 | 11 | 0 | 0 |
| Trivy findings | 247 | 247 | 250 | 250 |
| Trivy unique IDs | 123 | 123 | 125 | 125 |
| Trivy by severity | 1/22/115/99/0/10 | 1/22/115/99/0/10 | 1/16/116/107/0/10 | 1/16/116/107/0/10 |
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
| compressed_size_bytes | 48412261 | 32008307 | +33.9% |
| uncompressed_size_bytes | 138981529 | 104025086 | +25.1% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 231 | 234 | -1.3% |
| grype_unique_ids | 108 | 110 | -1.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 44 | 45 | -2.3% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 247 | 250 | -1.2% |
| trivy_unique_ids | 123 | 125 | -1.6% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 22 | 16 | +27.3% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - ok  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28144305 | 28786117 | -2.3% |
| uncompressed_size_bytes | 97241705 | 92974048 | +4.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 231 | 234 | -1.3% |
| grype_unique_ids | 108 | 110 | -1.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 44 | 45 | -2.3% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 247 | 250 | -1.2% |
| trivy_unique_ids | 123 | 125 | -1.6% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 22 | 16 | +27.3% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 48412261 | 28786117 | +40.5% |
| uncompressed_size_bytes | 138981529 | 92974048 | +33.1% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 88 | 92 | -4.5% |
| grype_findings | 231 | 234 | -1.3% |
| grype_unique_ids | 108 | 110 | -1.9% |
| grype_critical | 2 | 2 | +0.0% |
| grype_high | 44 | 45 | -2.3% |
| grype_fixable | 11 | 0 | +100.0% |
| grype_policy_findings | 11 | 0 | +100.0% |
| trivy_findings | 247 | 250 | -1.2% |
| trivy_unique_ids | 123 | 125 | -1.6% |
| trivy_critical | 1 | 1 | +0.0% |
| trivy_high | 22 | 16 | +27.3% |
| trivy_fixable | 11 | 0 | +100.0% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 3 | 0 | +100.0% |

## fedora 44 - amd64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/fedora:44 | registry.fedoraproject.org/fedora-minimal:44 | quay.io/iamenr0s/fedora-hardened:44-full | quay.io/iamenr0s/fedora-hardened:44-micro |
| Status | ok | ok | ok | ok |
| Index digest | sha256:15da97ed9aa9... | sha256:57ca2de63560... | sha256:fdd9ef16adb4... | sha256:74727a352a21... |
| Image created (age days) | 2026-11-02T20:43:44.182986066Z (33.7) | 2026-12-06T05:47:42.057129648Z (0.4) | 2026-12-06T10:17:54.337111517Z (0.2) | 2026-12-06T10:18:03.614162914Z (0.2) |
| Compressed size | 69.8 MB | 56.8 MB | 38.5 MB | 36.9 MB |
| Uncompressed size | 185.5 MB | 138.0 MB | 90.3 MB | 86.7 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 147 | 106 | 99 | 99 |
| Grype findings | 64 | 0 | 0 | 0 |
| Grype unique IDs | 47 | 0 | 0 | 0 |
| Grype by severity | 0/51/13/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Grype fixable | 64 | 0 | 0 | 0 |
| Grype release-policy view | 50 | 0 | 0 | 0 |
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
| compressed_size_bytes | 69801374 | 38481011 | +44.9% |
| uncompressed_size_bytes | 185490576 | 90299873 | +51.3% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 64 | 0 | +100.0% |
| grype_unique_ids | 47 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 51 | 0 | +100.0% |
| grype_fixable | 64 | 0 | +100.0% |
| grype_policy_findings | 50 | 0 | +100.0% |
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
| compressed_size_bytes | 56826123 | 36893764 | +35.1% |
| uncompressed_size_bytes | 137985723 | 86664475 | +37.2% |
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
| compressed_size_bytes | 69801374 | 36893764 | +47.1% |
| uncompressed_size_bytes | 185490576 | 86664475 | +53.3% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 64 | 0 | +100.0% |
| grype_unique_ids | 47 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 51 | 0 | +100.0% |
| grype_fixable | 64 | 0 | +100.0% |
| grype_policy_findings | 50 | 0 | +100.0% |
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
| Index digest | sha256:15da97ed9aa9... | sha256:57ca2de63560... | sha256:fdd9ef16adb4... | sha256:74727a352a21... |
| Image created (age days) | 2026-11-02T20:43:38.83451182Z (33.7) | 2026-12-06T05:47:40.847952856Z (0.4) | 2026-12-06T10:22:39.227511288Z (0.2) | 2026-12-06T10:24:13.781754613Z (0.2) |
| Compressed size | 66.2 MB | 53.2 MB | 35.4 MB | 34.0 MB |
| Uncompressed size | 195.0 MB | 143.0 MB | 90.4 MB | 87.0 MB |
| Layers | 1 | 1 | 1 | 2 |
| Default user | (empty = root) | (empty = root) | (empty = root) | 65532:65532 |
| Packages (unique) | 147 | 106 | 99 | 99 |
| Grype findings | 64 | 0 | 0 | 0 |
| Grype unique IDs | 47 | 0 | 0 | 0 |
| Grype by severity | 0/51/13/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 | 0/0/0/0/0/0 |
| Grype fixable | 64 | 0 | 0 | 0 |
| Grype release-policy view | 50 | 0 | 0 | 0 |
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
| compressed_size_bytes | 66179866 | 35420204 | +46.5% |
| uncompressed_size_bytes | 194995900 | 90358709 | +53.7% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 64 | 0 | +100.0% |
| grype_unique_ids | 47 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 51 | 0 | +100.0% |
| grype_fixable | 64 | 0 | +100.0% |
| grype_policy_findings | 50 | 0 | +100.0% |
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
| compressed_size_bytes | 53216709 | 33979980 | +36.1% |
| uncompressed_size_bytes | 142986978 | 86954122 | +39.2% |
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
| compressed_size_bytes | 66179866 | 33979980 | +48.7% |
| uncompressed_size_bytes | 194995900 | 86954122 | +55.4% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 147 | 99 | +32.6% |
| grype_findings | 64 | 0 | +100.0% |
| grype_unique_ids | 47 | 0 | +100.0% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 51 | 0 | +100.0% |
| grype_fixable | 64 | 0 | +100.0% |
| grype_policy_findings | 50 | 0 | +100.0% |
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
| Index digest | sha256:168a88cc61bd... | _unavailable_ | sha256:8c4508840ebd... | sha256:64c7f33f57ee... |
| Image created (age days) | 2026-11-23T10:52:29.664632547Z (13.2) | _unavailable_ | 2026-12-06T10:23:01.277150762Z (0.2) | 2026-12-06T10:21:27.814555129Z (0.2) |
| Compressed size | 29.8 MB | _unavailable_ | 29.8 MB | 26.6 MB |
| Uncompressed size | 78.2 MB | _unavailable_ | 78.6 MB | 68.7 MB |
| Layers | 1 | _unavailable_ | 1 | 2 |
| Default user | (empty = root) | _unavailable_ | (empty = root) | 65532:65532 |
| Packages (unique) | 92 | _unavailable_ | 94 | 94 |
| Grype findings | 69 | _unavailable_ | 71 | 71 |
| Grype unique IDs | 44 | _unavailable_ | 42 | 42 |
| Grype by severity | 0/0/60/7/2/0 | _unavailable_ | 0/0/62/7/2/0 | 0/0/62/7/2/0 |
| Grype fixable | 11 | _unavailable_ | 6 | 6 |
| Grype release-policy view | 11 | _unavailable_ | 6 | 6 |
| Trivy findings | 64 | _unavailable_ | 61 | 61 |
| Trivy unique IDs | 37 | _unavailable_ | 35 | 35 |
| Trivy by severity | 0/0/59/5/0/0 | _unavailable_ | 0/0/56/5/0/0 | 0/0/56/5/0/0 |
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
| compressed_size_bytes | 29793821 | 29762732 | +0.1% |
| uncompressed_size_bytes | 78202872 | 78613289 | -0.5% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 69 | 71 | -2.9% |
| grype_unique_ids | 44 | 42 | +4.5% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 11 | 6 | +45.5% |
| grype_policy_findings | 11 | 6 | +45.5% |
| trivy_findings | 64 | 61 | +4.7% |
| trivy_unique_ids | 37 | 35 | +5.4% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 11 | 6 | +45.5% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - unavailable  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | n/a | 26553437 | n/a |
| uncompressed_size_bytes | n/a | 68697560 | n/a |
| layer_count | n/a | 2 | n/a |
| packages_total | n/a | 94 | n/a |
| grype_findings | n/a | 71 | n/a |
| grype_unique_ids | n/a | 42 | n/a |
| grype_critical | n/a | 0 | n/a |
| grype_high | n/a | 0 | n/a |
| grype_fixable | n/a | 6 | n/a |
| grype_policy_findings | n/a | 6 | n/a |
| trivy_findings | n/a | 61 | n/a |
| trivy_unique_ids | n/a | 35 | n/a |
| trivy_critical | n/a | 0 | n/a |
| trivy_high | n/a | 0 | n/a |
| trivy_fixable | n/a | 6 | n/a |
| setuid_count | n/a | 0 | n/a |
| setgid_count | n/a | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 29793821 | 26553437 | +10.9% |
| uncompressed_size_bytes | 78202872 | 68697560 | +12.2% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 69 | 71 | -2.9% |
| grype_unique_ids | 44 | 42 | +4.5% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 11 | 6 | +45.5% |
| grype_policy_findings | 11 | 6 | +45.5% |
| trivy_findings | 64 | 61 | +4.7% |
| trivy_unique_ids | 37 | 35 | +5.4% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 11 | 6 | +45.5% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

## ubuntu 24.04 - arm64

| Metric | upstream-standard | upstream-minimal | hardened-full | hardened-micro |
|---|---|---|---|---|
| Reference | docker.io/library/ubuntu:24.04 | _not published_ | quay.io/iamenr0s/ubuntu-hardened:24.04-full | quay.io/iamenr0s/ubuntu-hardened:24.04-micro |
| Status | ok | unavailable | ok | ok |
| Index digest | sha256:168a88cc61bd... | _unavailable_ | sha256:8c4508840ebd... | sha256:64c7f33f57ee... |
| Image created (age days) | 2026-11-23T10:53:48.523008475Z (13.2) | _unavailable_ | 2026-12-06T10:26:11.930110552Z (0.2) | 2026-12-06T10:23:50.739616666Z (0.2) |
| Compressed size | 29.0 MB | _unavailable_ | 29.1 MB | 26.0 MB |
| Uncompressed size | 100.8 MB | _unavailable_ | 101.3 MB | 90.2 MB |
| Layers | 1 | _unavailable_ | 1 | 2 |
| Default user | (empty = root) | _unavailable_ | (empty = root) | 65532:65532 |
| Packages (unique) | 92 | _unavailable_ | 94 | 94 |
| Grype findings | 69 | _unavailable_ | 71 | 71 |
| Grype unique IDs | 44 | _unavailable_ | 42 | 42 |
| Grype by severity | 0/0/60/7/2/0 | _unavailable_ | 0/0/62/7/2/0 | 0/0/62/7/2/0 |
| Grype fixable | 11 | _unavailable_ | 6 | 6 |
| Grype release-policy view | 11 | _unavailable_ | 6 | 6 |
| Trivy findings | 64 | _unavailable_ | 61 | 61 |
| Trivy unique IDs | 37 | _unavailable_ | 35 | 35 |
| Trivy by severity | 0/0/59/5/0/0 | _unavailable_ | 0/0/56/5/0/0 | 0/0/56/5/0/0 |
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
| compressed_size_bytes | 28964379 | 29138865 | -0.6% |
| uncompressed_size_bytes | 100827637 | 101270971 | -0.4% |
| layer_count | 1 | 1 | +0.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 69 | 71 | -2.9% |
| grype_unique_ids | 44 | 42 | +4.5% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 11 | 6 | +45.5% |
| grype_policy_findings | 11 | 6 | +45.5% |
| trivy_findings | 64 | 61 | +4.7% |
| trivy_unique_ids | 37 | 35 | +5.4% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 11 | 6 | +45.5% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |

**Official minimal vs hardened micro (runtime bases)** - unavailable  
_Upstream minimal images keep a shell and a package manager; hardened micro removes both, so they are not drop-in equivalents._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | n/a | 25973695 | n/a |
| uncompressed_size_bytes | n/a | 90209867 | n/a |
| layer_count | n/a | 2 | n/a |
| packages_total | n/a | 94 | n/a |
| grype_findings | n/a | 71 | n/a |
| grype_unique_ids | n/a | 42 | n/a |
| grype_critical | n/a | 0 | n/a |
| grype_high | n/a | 0 | n/a |
| grype_fixable | n/a | 6 | n/a |
| grype_policy_findings | n/a | 6 | n/a |
| trivy_findings | n/a | 61 | n/a |
| trivy_unique_ids | n/a | 35 | n/a |
| trivy_critical | n/a | 0 | n/a |
| trivy_high | n/a | 0 | n/a |
| trivy_fixable | n/a | 6 | n/a |
| setuid_count | n/a | 0 | n/a |
| setgid_count | n/a | 0 | n/a |

**Official standard vs hardened micro (additional: default upstream pull vs smallest hardened)** - ok  
_Different intended use: hardened micro is a shell-less runtime base, not a general-purpose image._

| Metric | Baseline | Candidate | Reduction |
|---|---|---|---|
| compressed_size_bytes | 28964379 | 25973695 | +10.3% |
| uncompressed_size_bytes | 100827637 | 90209867 | +10.5% |
| layer_count | 1 | 2 | -100.0% |
| packages_total | 92 | 94 | -2.2% |
| grype_findings | 69 | 71 | -2.9% |
| grype_unique_ids | 44 | 42 | +4.5% |
| grype_critical | 0 | 0 | n/a |
| grype_high | 0 | 0 | n/a |
| grype_fixable | 11 | 6 | +45.5% |
| grype_policy_findings | 11 | 6 | +45.5% |
| trivy_findings | 64 | 61 | +4.7% |
| trivy_unique_ids | 37 | 35 | +5.4% |
| trivy_critical | 0 | 0 | n/a |
| trivy_high | 0 | 0 | n/a |
| trivy_fixable | 11 | 6 | +45.5% |
| setuid_count | 8 | 0 | +100.0% |
| setgid_count | 4 | 0 | +100.0% |
