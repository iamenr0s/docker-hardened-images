# Benchmark report - run 20261202T003803Z

- **Run status:** complete
- **Benchmark date (UTC):** 2026-12-02T00:42:03Z
- **Commit:** 05a2517afd7176accee69f416097b79d491a386c
- **Tools:** cosign v3.1.5, crane v0.22.1, grype v0.115.0, syft v1.46.0, trivy v0.72.0
- **Grype DB built:** 2026-12-01T06:28:10Z · **Trivy DB updated:** 2026-12-01T19:01:25.410722442Z
- **Images:** 32 (almalinux 9, debian 12, fedora 44, ubuntu 24.04)

_Not measured_ means the metric could not be collected (the reason is shown); it is never zero. Zero reported findings do not mean an image has no vulnerabilities. Definitions and limitations: [docs/METHODOLOGY.md](https://github.com/iamenr0s/docker-hardened-images/blob/main/docs/METHODOLOGY.md).

## linux/amd64

![Compressed image size: sum of the registry layer sizes; 1 MB = 10^6 bytes.](size-compressed-amd64.svg)

_Compressed image size: sum of the registry layer sizes; 1 MB = 10^6 bytes._

![Installed packages: unique (type, name, version) entries found by syft.](packages-amd64.svg)

_Installed packages: unique (type, name, version) entries found by syft._

![grype (raw): findings (vulnerability × package), unfixed included, by severity.](severity-grype-amd64.svg)

_grype (raw): findings (vulnerability × package), unfixed included, by severity._

![grype (raw): findings for which the distribution publishes a fixed version.](fixable-grype-amd64.svg)

_grype (raw): findings for which the distribution publishes a fixed version._

![trivy: findings (vulnerability × package), unfixed included, by severity.](severity-trivy-amd64.svg)

_trivy: findings (vulnerability × package), unfixed included, by severity._

![trivy: findings for which the distribution publishes a fixed version.](fixable-trivy-amd64.svg)

_trivy: findings for which the distribution publishes a fixed version._

### Runtime hardening

| Image | Runs as root | Shells | Package managers | Network tools | setuid / setgid files | Root locked | Package metadata kept |
|---|---|---|---|---|---|---|---|
| almalinux 9 · upstream-standard | True | bash, sh | dnf, dnf-3, rpm, yum | curl | 8 / 2 | True | True |
| almalinux 9 · upstream-minimal | True | bash, sh | microdnf, rpm | curl | 3 / 0 | True | True |
| almalinux 9 · hardened-full | True | bash, sh | dnf, dnf-3, rpm | none | 0 / 0 | True | True |
| almalinux 9 · hardened-micro | False | none | none | none | 0 / 0 | True | True |
| debian 12 · upstream-standard | True | bash, dash, sh | apt, apt-get, dpkg | none | 8 / 3 | True | True |
| debian 12 · upstream-minimal | True | bash, dash, sh | apt, apt-get, dpkg | none | 8 / 3 | True | True |
| debian 12 · hardened-full | True | bash, dash, sh | apt, apt-get, dpkg | none | 0 / 0 | True | True |
| debian 12 · hardened-micro | False | none | none | none | 0 / 0 | True | True |
| fedora 44 · upstream-standard | True | bash, sh | dnf, dnf5, microdnf, rpm, yum | curl | 9 / 0 | True | True |
| fedora 44 · upstream-minimal | True | bash, sh | dnf, dnf5, microdnf, rpm, yum | curl | 6 / 0 | True | True |
| fedora 44 · hardened-full | True | bash, sh | dnf, dnf5, microdnf, rpm, yum | none | 0 / 0 | True | True |
| fedora 44 · hardened-micro | False | none | none | none | 0 / 0 | True | True |
| ubuntu 24.04 · upstream-standard | True | bash, dash, sh | apt, apt-get, dpkg | none | 8 / 4 | True | True |
| ubuntu 24.04 · upstream-minimal | _not measured (unavailable)_ | | | | | | |
| ubuntu 24.04 · hardened-full | True | bash, dash, sh | apt, apt-get, dpkg | none | 0 / 0 | True | True |
| ubuntu 24.04 · hardened-micro | False | none | none | none | 0 / 0 | True | True |

### Signatures and attestations

Hardened images are verified against the exact release-workflow identity, upstream images against any keyless identity. In-index provenance is reported as present but unverified (it is not signed).

| Image | Cosign signature (identity policy) | SBOM attestation | Provenance | In-index attestations |
|---|---|---|---|---|
| almalinux 9 · upstream-standard | not_found (any) | not_found | present_unverified | present_unverified |
| almalinux 9 · upstream-minimal | not_found (any) | not_found | present_unverified | present_unverified |
| almalinux 9 · hardened-full | verified (exact) | verified | present_unverified | present_unverified |
| almalinux 9 · hardened-micro | verified (exact) | verified | present_unverified | present_unverified |
| debian 12 · upstream-standard | not_found (any) | not_found | not_found | present_unverified |
| debian 12 · upstream-minimal | not_found (any) | not_found | not_found | present_unverified |
| debian 12 · hardened-full | verified (exact) | verified | present_unverified | present_unverified |
| debian 12 · hardened-micro | verified (exact) | verified | present_unverified | present_unverified |
| fedora 44 · upstream-standard | not_found (any) | not_found | present_unverified | present_unverified |
| fedora 44 · upstream-minimal | not_found (any) | not_found | not_found | not_found |
| fedora 44 · hardened-full | verified (exact) | verified | present_unverified | present_unverified |
| fedora 44 · hardened-micro | verified (exact) | verified | present_unverified | present_unverified |
| ubuntu 24.04 · upstream-standard | not_found (any) | not_found | not_found | present_unverified |
| ubuntu 24.04 · upstream-minimal | _not measured_ (_not measured_) | _not measured_ | _not measured_ | _not measured_ |
| ubuntu 24.04 · hardened-full | verified (exact) | verified | present_unverified | present_unverified |
| ubuntu 24.04 · hardened-micro | verified (exact) | verified | present_unverified | present_unverified |

## linux/arm64

![Compressed image size: sum of the registry layer sizes; 1 MB = 10^6 bytes.](size-compressed-arm64.svg)

_Compressed image size: sum of the registry layer sizes; 1 MB = 10^6 bytes._

![Installed packages: unique (type, name, version) entries found by syft.](packages-arm64.svg)

_Installed packages: unique (type, name, version) entries found by syft._

![grype (raw): findings (vulnerability × package), unfixed included, by severity.](severity-grype-arm64.svg)

_grype (raw): findings (vulnerability × package), unfixed included, by severity._

![grype (raw): findings for which the distribution publishes a fixed version.](fixable-grype-arm64.svg)

_grype (raw): findings for which the distribution publishes a fixed version._

![trivy: findings (vulnerability × package), unfixed included, by severity.](severity-trivy-arm64.svg)

_trivy: findings (vulnerability × package), unfixed included, by severity._

![trivy: findings for which the distribution publishes a fixed version.](fixable-trivy-arm64.svg)

_trivy: findings for which the distribution publishes a fixed version._

### Runtime hardening

| Image | Runs as root | Shells | Package managers | Network tools | setuid / setgid files | Root locked | Package metadata kept |
|---|---|---|---|---|---|---|---|
| almalinux 9 · upstream-standard | True | bash, sh | dnf, dnf-3, rpm, yum | curl | 8 / 2 | True | True |
| almalinux 9 · upstream-minimal | True | bash, sh | microdnf, rpm | curl | 3 / 0 | True | True |
| almalinux 9 · hardened-full | True | bash, sh | dnf, dnf-3, rpm | none | 0 / 0 | True | True |
| almalinux 9 · hardened-micro | False | none | none | none | 0 / 0 | True | True |
| debian 12 · upstream-standard | True | bash, dash, sh | apt, apt-get, dpkg | none | 8 / 3 | True | True |
| debian 12 · upstream-minimal | True | bash, dash, sh | apt, apt-get, dpkg | none | 8 / 3 | True | True |
| debian 12 · hardened-full | True | bash, dash, sh | apt, apt-get, dpkg | none | 0 / 0 | True | True |
| debian 12 · hardened-micro | False | none | none | none | 0 / 0 | True | True |
| fedora 44 · upstream-standard | True | bash, sh | dnf, dnf5, microdnf, rpm, yum | curl | 9 / 0 | True | True |
| fedora 44 · upstream-minimal | True | bash, sh | dnf, dnf5, microdnf, rpm, yum | curl | 6 / 0 | True | True |
| fedora 44 · hardened-full | True | bash, sh | dnf, dnf5, microdnf, rpm, yum | none | 0 / 0 | True | True |
| fedora 44 · hardened-micro | False | none | none | none | 0 / 0 | True | True |
| ubuntu 24.04 · upstream-standard | True | bash, dash, sh | apt, apt-get, dpkg | none | 8 / 4 | True | True |
| ubuntu 24.04 · upstream-minimal | _not measured (unavailable)_ | | | | | | |
| ubuntu 24.04 · hardened-full | True | bash, dash, sh | apt, apt-get, dpkg | none | 0 / 0 | True | True |
| ubuntu 24.04 · hardened-micro | False | none | none | none | 0 / 0 | True | True |

### Signatures and attestations

Hardened images are verified against the exact release-workflow identity, upstream images against any keyless identity. In-index provenance is reported as present but unverified (it is not signed).

| Image | Cosign signature (identity policy) | SBOM attestation | Provenance | In-index attestations |
|---|---|---|---|---|
| almalinux 9 · upstream-standard | not_found (any) | not_found | present_unverified | present_unverified |
| almalinux 9 · upstream-minimal | not_found (any) | not_found | present_unverified | present_unverified |
| almalinux 9 · hardened-full | verified (exact) | verified | present_unverified | present_unverified |
| almalinux 9 · hardened-micro | verified (exact) | verified | present_unverified | present_unverified |
| debian 12 · upstream-standard | not_found (any) | not_found | not_found | present_unverified |
| debian 12 · upstream-minimal | not_found (any) | not_found | not_found | present_unverified |
| debian 12 · hardened-full | verified (exact) | verified | present_unverified | present_unverified |
| debian 12 · hardened-micro | verified (exact) | verified | present_unverified | present_unverified |
| fedora 44 · upstream-standard | not_found (any) | not_found | present_unverified | present_unverified |
| fedora 44 · upstream-minimal | not_found (any) | not_found | not_found | not_found |
| fedora 44 · hardened-full | verified (exact) | verified | present_unverified | present_unverified |
| fedora 44 · hardened-micro | verified (exact) | verified | present_unverified | present_unverified |
| ubuntu 24.04 · upstream-standard | not_found (any) | not_found | not_found | present_unverified |
| ubuntu 24.04 · upstream-minimal | _not measured_ (_not measured_) | _not measured_ | _not measured_ | _not measured_ |
| ubuntu 24.04 · hardened-full | verified (exact) | verified | present_unverified | present_unverified |
| ubuntu 24.04 · hardened-micro | verified (exact) | verified | present_unverified | present_unverified |

## History

| Run | Date (UTC) | Images | Not like-for-like with the previous run because |
|---|---|---|---|
| 20261202T003803Z | 2026-12-02T00:42:03Z | 32 | first run |

![trend-findings-grype-almalinux-9-amd64](trend-findings-grype-almalinux-9-amd64.svg)

![trend-findings-trivy-almalinux-9-amd64](trend-findings-trivy-almalinux-9-amd64.svg)

![trend-size-almalinux-9-amd64](trend-size-almalinux-9-amd64.svg)

![trend-packages-almalinux-9-amd64](trend-packages-almalinux-9-amd64.svg)

![trend-findings-grype-almalinux-9-arm64](trend-findings-grype-almalinux-9-arm64.svg)

![trend-findings-trivy-almalinux-9-arm64](trend-findings-trivy-almalinux-9-arm64.svg)

![trend-size-almalinux-9-arm64](trend-size-almalinux-9-arm64.svg)

![trend-packages-almalinux-9-arm64](trend-packages-almalinux-9-arm64.svg)

![trend-findings-grype-debian-12-amd64](trend-findings-grype-debian-12-amd64.svg)

![trend-findings-trivy-debian-12-amd64](trend-findings-trivy-debian-12-amd64.svg)

![trend-size-debian-12-amd64](trend-size-debian-12-amd64.svg)

![trend-packages-debian-12-amd64](trend-packages-debian-12-amd64.svg)

![trend-findings-grype-debian-12-arm64](trend-findings-grype-debian-12-arm64.svg)

![trend-findings-trivy-debian-12-arm64](trend-findings-trivy-debian-12-arm64.svg)

![trend-size-debian-12-arm64](trend-size-debian-12-arm64.svg)

![trend-packages-debian-12-arm64](trend-packages-debian-12-arm64.svg)

![trend-findings-grype-fedora-44-amd64](trend-findings-grype-fedora-44-amd64.svg)

![trend-size-fedora-44-amd64](trend-size-fedora-44-amd64.svg)

![trend-packages-fedora-44-amd64](trend-packages-fedora-44-amd64.svg)

![trend-findings-grype-fedora-44-arm64](trend-findings-grype-fedora-44-arm64.svg)

![trend-size-fedora-44-arm64](trend-size-fedora-44-arm64.svg)

![trend-packages-fedora-44-arm64](trend-packages-fedora-44-arm64.svg)

![trend-findings-grype-ubuntu-24.04-amd64](trend-findings-grype-ubuntu-24.04-amd64.svg)

![trend-findings-trivy-ubuntu-24.04-amd64](trend-findings-trivy-ubuntu-24.04-amd64.svg)

![trend-size-ubuntu-24.04-amd64](trend-size-ubuntu-24.04-amd64.svg)

![trend-packages-ubuntu-24.04-amd64](trend-packages-ubuntu-24.04-amd64.svg)

![trend-findings-grype-ubuntu-24.04-arm64](trend-findings-grype-ubuntu-24.04-arm64.svg)

![trend-findings-trivy-ubuntu-24.04-arm64](trend-findings-trivy-ubuntu-24.04-arm64.svg)

![trend-size-ubuntu-24.04-arm64](trend-size-ubuntu-24.04-arm64.svg)

![trend-packages-ubuntu-24.04-arm64](trend-packages-ubuntu-24.04-arm64.svg)
