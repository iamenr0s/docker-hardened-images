"""Unit tests for benchmarks/metrics.py against SYNTHETIC fixtures (benchmarks/fixtures)."""

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import metrics as m  # noqa: E402

FIX = HERE.parent / "fixtures"


def fixture(name):
    return json.loads((FIX / name).read_text())


class Reduction(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(m.reduction(200, 50), 75.0)

    def test_negative_is_preserved(self):
        self.assertEqual(m.reduction(88, 92), -4.55)
        self.assertEqual(m.reduction(1, 2), -100.0)

    def test_zero_baseline_is_none(self):
        self.assertIsNone(m.reduction(0, 0))
        self.assertIsNone(m.reduction(0, 5))

    def test_zero_candidate(self):
        self.assertEqual(m.reduction(11, 0), 100.0)

    def test_missing_side_is_none(self):
        self.assertIsNone(m.reduction(None, 3))
        self.assertIsNone(m.reduction(3, None))

    def test_rejects_non_numbers(self):
        with self.assertRaises(TypeError):
            m.reduction(True, 1)
        with self.assertRaises(TypeError):
            m.reduction("10", 1)


class FileModes(unittest.TestCase):
    def test_go_mode_bits(self):
        self.assertTrue(m.go_mode(40000755) & m.GO_MODE_SETUID)
        self.assertTrue(m.go_mode(20000755) & m.GO_MODE_SETGID)
        self.assertFalse(m.go_mode(755) & (m.GO_MODE_SETUID | m.GO_MODE_SETGID))
        # Unix 04755 written as digits must NOT be read as setuid
        self.assertFalse(m.go_mode(4755) & m.GO_MODE_SETUID)

    def test_rejects_non_octal(self):
        for bad in (789, -1, "755", 7.5, True):
            with self.assertRaises(m.EvidenceError):
                m.go_mode(bad)


class Resolve(unittest.TestCase):
    def setUp(self):
        self.idx = m.file_index(fixture("syft.json"))

    def test_usrmerge_symlink_dir(self):
        self.assertEqual(m.resolve("/bin/sh", self.idx), "/usr/bin/dash")

    def test_dotdot_cannot_escape_root(self):
        # /usr/bin/wget -> ../../../../../usr/bin/apt-get stays inside the image root
        self.assertEqual(m.resolve("/usr/bin/wget", self.idx), "/usr/bin/apt-get")
        self.assertEqual(m.resolve("/../../../etc/shadow", self.idx), "/etc/shadow")

    def test_dangling_absolute_symlink(self):
        self.assertIsNone(m.resolve("/usr/bin/curl", self.idx))

    def test_symlink_loop_terminates(self):
        self.assertIsNone(m.resolve("/usr/bin/nc", self.idx))

    def test_missing(self):
        self.assertIsNone(m.resolve("/usr/bin/zsh", self.idx))


class Hardening(unittest.TestCase):
    def setUp(self):
        self.h = m.hardening(fixture("syft.json"), "nonroot")

    def test_setuid_setgid_counts_files_and_hardlinks_only(self):
        self.assertEqual(self.h["setuid_paths"], ["/usr/bin/passwd", "/usr/bin/su"])
        self.assertEqual(self.h["setgid_paths"], ["/usr/bin/chage"])
        self.assertEqual((self.h["setuid_count"], self.h["setgid_count"]), (2, 1))

    def test_presence_follows_symlinks_safely(self):
        self.assertEqual(self.h["shells"], ["bash", "dash", "sh"])
        # wget resolves (escape clamped) to a real apt-get; curl dangles; nc loops
        self.assertEqual(self.h["network_tools"], ["wget"])
        self.assertEqual(self.h["package_managers"], ["apt-get"])

    def test_identity_and_metadata(self):
        self.assertFalse(self.h["runs_as_root"])  # nonroot -> uid 65532 via /etc/passwd
        self.assertTrue(self.h["root_locked"])
        self.assertTrue(self.h["package_metadata_present"])

    def test_root_lock_variants(self):
        self.assertTrue(m.root_locked("root:*:1::::::"))
        self.assertTrue(m.root_locked("root:!$6$x:1::::::"))
        self.assertFalse(m.root_locked("root::1::::::"))  # empty = passwordless, not locked
        self.assertFalse(m.root_locked("root:$6$hash:1::::::"))
        self.assertIsNone(m.root_locked(None))
        self.assertIsNone(m.root_locked("daemon:*:1::::::"))

    def test_runs_as_root(self):
        self.assertTrue(m.runs_as_root("", None))
        self.assertTrue(m.runs_as_root("0:0", None))
        self.assertFalse(m.runs_as_root("65532:65532", None))
        self.assertTrue(m.runs_as_root("root", None))
        self.assertIsNone(m.runs_as_root("app", "root:x:0:0::/:/bin/sh\n"))

    def test_no_file_metadata_is_an_error_not_zero(self):
        doc = fixture("syft.json")
        doc["files"] = []
        with self.assertRaises(m.EvidenceError):
            m.hardening(doc, "")

    def test_redaction(self):
        raw = fixture("syft.json")
        shadow_b64 = next(f["contents"] for f in raw["files"] if f["location"]["path"] == "/etc/shadow")
        doc = m.redact_contents(raw)
        self.assertNotIn(shadow_b64, json.dumps(doc))
        self.assertEqual({f["contents"] for f in doc["files"] if "contents" in f}, {"REDACTED-BY-BENCHMARK"})


class ImageAndPackages(unittest.TestCase):
    def test_image_metadata(self):
        img = m.image_metadata(fixture("syft.json"))
        self.assertEqual(img["compressed_size_bytes"], 3500)  # manifest layer sizes, not uncompressed
        self.assertEqual(img["uncompressed_size_bytes"], 9000)
        self.assertEqual((img["layer_count"], img["default_user"], img["architecture"]), (2, "nonroot", "amd64"))

    def test_bad_manifest(self):
        doc = fixture("syft.json")
        doc["source"]["metadata"]["manifest"] = "not-base64!!"
        with self.assertRaises(m.EvidenceError):
            m.image_metadata(doc)

    def test_packages_dedupe(self):
        p = m.packages(fixture("syft.json"))
        self.assertEqual((p["total"], p["os"], p["application"], p["raw_artifacts"]), (4, 3, 1, 5))
        self.assertEqual(p["by_type"], {"deb": 3, "python": 1})


class Vulnerabilities(unittest.TestCase):
    def test_grype(self):
        s = m.summarize(m.grype_findings(fixture("grype.json")))
        self.assertEqual(s["findings"], 6)  # 7 matches, one exact duplicate merged
        self.assertEqual(s["unique_ids"], 5)  # GHSA folds into its CVE alias
        dup = next(i for i in s["items"] if i["id"] == "CVE-2026-0001")
        self.assertEqual((dup["severity"], dup["fix_state"], dup["fixed_versions"]), ("high", "fixed", ["5.2.15-3"]))
        self.assertEqual(s["severity"], {"critical": 1, "high": 3, "medium": 0, "low": 0, "negligible": 1, "unknown": 1})
        self.assertEqual(s["fix_state"], {"fixed": 2, "not_fixed": 0, "wont_fix": 2, "unknown": 2})
        self.assertEqual(s["fixable"], 2)
        self.assertEqual(s["affected_packages"], 4)

    def test_grype_cve_id_counts_even_when_related_lists_another_cve(self):
        match = {"vulnerability": {"id": "CVE-2026-1"}, "artifact": {}, "relatedVulnerabilities": [{"id": "CVE-2026-2"}]}
        self.assertEqual(m.summarize(m.grype_findings({"matches": [match]}))["unique_ids"], 2)

    def test_grype_ignored_matches(self):
        self.assertEqual(len(m.grype_findings(fixture("grype.json"), "ignoredMatches")), 1)

    def test_trivy(self):
        s = m.summarize(m.trivy_findings(fixture("trivy.json")))
        self.assertEqual(s["findings"], 8)  # duplicate across Results merged; null Vulnerabilities ok
        self.assertEqual(s["fix_state"], {"fixed": 2, "not_fixed": 2, "wont_fix": 2, "unknown": 2})
        self.assertEqual(s["severity"]["unknown"], 1)
        fixed = next(i for i in s["items"] if i["id"] == "CVE-2026-0010")
        self.assertEqual(fixed["fixed_versions"], ["0.5.12-3", "0.5.13-1"])

    def test_empty_reports_are_zero_not_error(self):
        self.assertEqual(m.summarize(m.grype_findings({"matches": []}))["findings"], 0)
        self.assertEqual(m.summarize(m.trivy_findings({"SchemaVersion": 2, "Results": None}))["findings"], 0)

    def test_malformed_reports_raise(self):
        for bad in ({}, {"matches": None}, {"matches": [{"vulnerability": {}}]}, {"matches": ["x"]}):
            with self.assertRaises(m.EvidenceError):
                m.grype_findings(bad)
        for bad in (
            {},
            {"SchemaVersion": 1},
            {"SchemaVersion": 2, "Results": "x"},
            {"SchemaVersion": 2, "Results": [{"Vulnerabilities": [{"Severity": "HIGH"}]}]},
        ):
            with self.assertRaises(m.EvidenceError):
                m.trivy_findings(bad)

    def test_trivy_unsupported_os_is_not_zero(self):
        # real trivy v0.72.0 behaviour for fedora:44: exit 0, "WARN Unsupported os", Results empty
        doc = {"SchemaVersion": 2, "Metadata": {"OS": {"Family": "fedora", "Name": "44"}}, "Results": []}
        self.assertEqual(m.trivy_os_coverage(doc), (False, "trivy does not scan OS family 'fedora' (no os-pkgs result)"))
        self.assertFalse(m.trivy_os_coverage({"SchemaVersion": 2, "Metadata": {}})[0])

    def test_trivy_genuine_zero_is_covered(self):
        doc = {
            "SchemaVersion": 2,
            "Metadata": {"OS": {"Family": "alma", "Name": "9.9"}},
            "Results": [{"Class": "os-pkgs", "Type": "alma", "Vulnerabilities": None}],
        }
        self.assertEqual(m.trivy_os_coverage(doc), (True, None))
        self.assertEqual(m.summarize(m.trivy_findings(doc))["findings"], 0)

    def test_grype_needs_a_distro(self):
        self.assertEqual(m.grype_os_coverage(fixture("grype.json")), (True, None))
        self.assertFalse(m.grype_os_coverage({"matches": [], "distro": {"name": ""}})[0])
        self.assertFalse(m.grype_os_coverage({"matches": []})[0])

    def test_dedupe_does_not_mutate_input(self):
        f = m.grype_findings(fixture("grype.json"))
        before = copy.deepcopy(f)
        m.dedupe(f)
        self.assertEqual(f, before)


class SupplyChain(unittest.TestCase):
    def test_classify_cosign(self):
        self.assertEqual(m.classify_cosign(0, ""), "verified")
        self.assertEqual(m.classify_cosign(10, "Error: no signatures found"), "not_found")
        self.assertEqual(m.classify_cosign(1, "Error: no matching attestations: "), "not_found")
        wrong = 'no matching CertificateIdentity found, last error: expected SAN value "a", got "b"'
        self.assertEqual(m.classify_cosign(1, wrong), "failed")
        self.assertEqual(m.classify_cosign(1, "dial tcp: lookup rekor: no such host"), "error")

    def test_in_index_attestations(self):
        idx = fixture("index-manifest.json")
        plat = "sha256:" + "b" * 64
        digests = m.attestation_digests(idx, plat)
        self.assertEqual(digests, ["sha256:" + "1" * 64])  # only the one referring to this platform
        types = m.predicate_types([fixture("attestation-manifest.json")])
        self.assertEqual(m.provenance_status(types), "present_unverified")
        self.assertEqual(m.provenance_status(["https://spdx.dev/Document"]), "not_found")
        self.assertEqual(m.attestation_digests({"layers": []}, plat), [])  # single manifest, no index
        ann = {"vnd.docker.reference.type": "attestation-manifest", "vnd.docker.reference.digest": plat}
        bad = {"manifests": [{"digest": d, "annotations": ann} for d in ("--help", "sha256:../x", "sha256:" + "A" * 64)]}
        self.assertEqual(m.attestation_digests(bad, plat), [])  # registry data never reaches crane unvalidated


if __name__ == "__main__":
    unittest.main()
