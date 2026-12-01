# Test fixtures - SYNTHETIC

Every file here is **synthetic test data**, hand-built to match the output shapes of the pinned tools
(syft v1.46.0 `syft-json`, grype v0.115.0 `-o json`, trivy v0.72.0 `-f json`, OCI index/attestation
manifests). None of it comes from a real image or scan, and none of it may be published as a
benchmark result.

Each fixture deliberately contains edge cases the tests rely on:

| File | Edge cases |
|---|---|
| `syft.json` | usrmerge `/bin -> usr/bin` symlink, setuid/setgid files, setuid hardlink entry, setuid bit on a directory (not counted), dangling and looping symlinks, a symlink trying to escape the root with `../..`, duplicate package artifacts, base64 `/etc/shadow` and `/etc/passwd` contents |
| `grype.json` | exact duplicate finding with different severity and fix state, GHSA aliasing a CVE, empty and unknown fix states, unrecognised severity, one `ignoredMatches` entry |
| `trivy.json` | duplicate finding across two results, every `Status` value, missing `Status` with and without a fixed version, `Vulnerabilities: null` |
| `index-manifest.json`, `attestation-manifest.json` | attestation manifests for two platforms (only one must match) with SLSA provenance and SPDX predicates |
| `malformed.json` | truncated JSON |
