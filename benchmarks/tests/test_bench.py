"""Tests for bench.py (matrix, refs, orchestration) and report.py (aggregation, outputs).

Integration tests run the real `bench.py run` pipeline offline: fake_tool.py stands in
for crane/syft/grype/trivy/cosign and serves SYNTHETIC fixtures, so no registry or
network is touched.
"""

import contextlib
import csv
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bench  # noqa: E402
import report  # noqa: E402

MATRIX = bench.load_matrix(bench.HERE / "matrix.yaml")


class Matrix(unittest.TestCase):
    def test_repo_matrix_is_valid_and_covers_every_env(self):
        self.assertEqual(bench.validate_matrix(MATRIX, bench.ROOT), [])

    def test_detects_problems(self):
        bad = json.loads(json.dumps(MATRIX))
        bad["targets"][0]["standard"] = "-oProxyCommand=evil:1"
        bad["targets"][1]["arches"] = ["s390x"]
        bad["targets"][2]["minimal_note"] = None
        bad["targets"].append({**bad["targets"][3], "version": "99"})
        del bad["targets"][4]
        errs = "\n".join(bench.validate_matrix(bad, bench.ROOT))
        self.assertIn("invalid standard ref", errs)
        self.assertIn("arches must be", errs)
        self.assertIn("minimal_note is missing", errs)
        self.assertIn("images/ubuntu/99/env", errs)
        self.assertIn("has no matrix target", errs)

    def test_hardened_refs_are_derived(self):
        t = bench.select_targets(MATRIX, "debian", "12")[0]
        self.assertEqual(bench.variant_ref(MATRIX, t, "hardened-micro")[0], "quay.io/iamenr0s/debian-hardened:12-micro")
        u = bench.select_targets(MATRIX, "ubuntu", "24.04")[0]
        ref, reason = bench.variant_ref(MATRIX, u, "upstream-minimal")
        self.assertIsNone(ref)
        self.assertIn("no official minimal", reason)

    def test_selection(self):
        enabled = bench.select_targets(MATRIX)
        self.assertTrue(enabled and all(t["enabled"] for t in enabled))
        self.assertEqual(len(bench.select_targets(MATRIX, "fedora")), 3)  # explicit distro includes disabled

    def test_ref_validation(self):
        for bad in ("-o=x/y:z", "docker.io/library/debian", "docker.io/../etc:1", "docker.io/library/debian:12;rm", "Docker.io/x:1"):
            with self.assertRaises(bench.BenchError):
                bench.check_ref(bad)
        self.assertEqual(bench.check_ref("docker.io/library/debian:12-slim"), "docker.io/library/debian:12-slim")

    def test_tool_pins_come_from_release_workflow(self):
        pins = bench.pinned_versions(bench.ROOT, MATRIX)
        text = (bench.ROOT / ".github/workflows/release.yml").read_text()
        for tool in ("syft", "grype", "trivy"):
            self.assertIn(f"{tool.upper()}_VERSION: {pins[tool]}", text)

    def test_scanner_settings_from_the_environment_never_apply(self):
        leak = {"GRYPE_ONLY_FIXED": "true", "TRIVY_SEVERITY": "CRITICAL", "SYFT_SCOPE": "squashed", "HOME": "/h"}
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, leak):
            env = bench.tool_env(Path(d))
        self.assertFalse({"GRYPE_ONLY_FIXED", "TRIVY_SEVERITY", "SYFT_SCOPE"} & set(env))
        self.assertEqual((env["HOME"], env["GRYPE_DB_AUTO_UPDATE"]), ("/h", "false"))

    def test_history_rows_with_unsafe_fields_are_rejected(self):
        base = {"run_id": "r", "started_at": "2026-01-01T00:00:00Z"}
        good = {"distro": "debian", "version": "12", "arch": "amd64", "variant": "hardened-micro"}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "runs.jsonl"
            for bad in ({"distro": "x/../../y"}, {"version": "1/.."}, {"arch": "s390x"}, {"variant": "other"}):
                p.write_text(json.dumps({**base, "images": [{**good, **bad}]}) + "\n")
                with self.assertRaises(bench.BenchError):
                    bench.load_history(p)
            p.write_text(json.dumps({**base, "images": [good]}) + "\n")
            self.assertEqual(len(bench.load_history(p)), 1)

    def test_registry_error_classification(self):
        self.assertEqual(bench.classify_registry_error(1, "MANIFEST_UNKNOWN: manifest unknown"), "unavailable")
        self.assertEqual(bench.classify_registry_error(1, "no child with platform linux/arm64 in index"), "unsupported")
        self.assertEqual(bench.classify_registry_error(127, "crane: not found"), "failed")
        self.assertEqual(bench.classify_registry_error(1, "TOOMANYREQUESTS"), "failed")


class FakeToolsTestCase(unittest.TestCase):
    """Runs bench.py with fake tools on PATH; each test sets FAKE_* scenarios."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bench-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        bindir = self.tmp / "bin"
        bindir.mkdir()
        for tool in bench.TOOLS:
            w = bindir / tool
            w.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{HERE / "fake_tool.py"}" {tool} "$@"\n')
            w.chmod(0o755)
        pins = bench.pinned_versions(bench.ROOT, MATRIX)
        self.env = {"BENCH_TOOLS_DIR": str(bindir), "FAKE_VERSIONS": json.dumps(pins)}

    def run_bench(self, *args, **fake):
        env = {**self.env, **fake}
        argv = [
            "--out",
            str(self.tmp / "out"),
            "--cache",
            str(self.tmp / "cache"),
            "run",
            "--distro",
            "debian",
            "--version",
            "12",
            "--run-id",
            "t1",
            *args,
        ]
        with mock.patch.dict(os.environ, env), contextlib.redirect_stdout(io.StringIO()):
            rc = bench.main(argv)
        run = self.tmp / "out" / "t1"
        return rc, json.loads((run / "latest.json").read_text()), run

    @staticmethod
    def by_variant(doc):
        return {r["variant"]: r for r in doc["images"]}


class Integration(FakeToolsTestCase):
    def test_complete_run(self):
        rc, doc, run = self.run_bench()
        self.assertEqual(rc, 0)
        self.assertEqual(doc["run"]["status"], "complete")
        self.assertEqual(report.validate(doc), [])
        self.assertTrue(doc["run"]["databases_consistent"])
        r = self.by_variant(doc)["hardened-micro"]
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["vulnerabilities"]["grype"]["findings"], 6)
        self.assertEqual(r["vulnerabilities"]["grype_policy"]["policy_ignored"], 1)
        self.assertEqual(
            r["supply_chain"]["signature"],
            {
                "status": "verified",
                "identity_policy": "exact",
                "identity": MATRIX["hardened"]["signer"]["identity"],
                "issuer": MATRIX["hardened"]["signer"]["issuer"],
            },
        )
        up = self.by_variant(doc)["upstream-standard"]["supply_chain"]
        self.assertEqual((up["signature"]["status"], up["sbom_attestation"]["status"]), ("not_found", "not_found"))
        self.assertEqual(up["provenance"]["status"], "present_unverified")
        self.assertNotIn("items", r["vulnerabilities"]["grype"])  # latest.json is the summary view
        full = json.loads((run / r["evidence"]["dir"] / "result.json").read_text())
        self.assertEqual(len(full["vulnerabilities"]["grype"]["items"]), 6)  # per-image result keeps detail
        raw = run / r["evidence"]["dir"] / "raw"
        self.assertNotIn("cm9vdDoh", (raw / "syft.json").read_text())  # base64 'root:!' redacted
        for name, digest in r["evidence"]["files"].items():
            self.assertEqual(bench.sha256_file(raw / name), digest)
        self.assertTrue((run / "summary.md").read_text().startswith("# Benchmark summary"))
        self.assertEqual({c["status"] for c in doc["comparisons"]}, {"ok"})

    def test_missing_tag_is_unavailable_and_run_partial(self):
        rc, doc, _ = self.run_bench(FAKE_MISSING="debian:12-slim")
        self.assertEqual(rc, 3)
        self.assertEqual(doc["run"]["status"], "partial")
        r = self.by_variant(doc)["upstream-minimal"]
        self.assertEqual(r["status"], "unavailable")
        self.assertEqual(r["vulnerabilities"]["trivy"]["status"], "unavailable")
        self.assertNotIn("findings", r["vulnerabilities"]["trivy"])  # never a fake zero
        comp = next(c for c in doc["comparisons"] if c["baseline"] == "upstream-minimal")
        self.assertEqual(comp["status"], "unavailable")
        self.assertIsNone(comp["metrics"]["grype_findings"]["reduction_pct"])
        self.assertEqual(report.validate(doc), [])

    def test_unsupported_arch_from_registry(self):
        rc, doc, _ = self.run_bench(FAKE_UNSUPPORTED="hardened")
        self.assertEqual(rc, 3)
        statuses = {v: r["status"] for v, r in self.by_variant(doc).items()}
        self.assertEqual(statuses["hardened-full"], "unsupported")
        self.assertEqual(statuses["upstream-standard"], "ok")

    def test_scanner_failure_is_failed_not_zero(self):
        rc, doc, run = self.run_bench(FAKE_TRIVY="fail")
        self.assertEqual((rc, doc["run"]["status"]), (3, "partial"))
        r = self.by_variant(doc)["upstream-standard"]
        self.assertEqual(r["status"], "partial")
        self.assertEqual(r["vulnerabilities"]["trivy"]["status"], "failed")
        self.assertEqual(r["vulnerabilities"]["grype"]["status"], "ok")  # independent scanners
        self.assertTrue(any(e["step"] == "trivy" for e in r["errors"]))
        rows = list(csv.DictReader(io.StringIO((run / "latest.csv").read_text())))
        self.assertEqual({row["trivy_findings"] for row in rows}, {""})
        self.assertEqual({row["trivy_status"] for row in rows}, {"failed"})
        self.assertIn("_failed_", (run / "summary.md").read_text())
        comp = doc["comparisons"][0]
        self.assertEqual(comp["status"], "incomplete")
        self.assertIsNone(comp["metrics"]["trivy_findings"]["reduction_pct"])

    def test_scanner_unsupported_os_is_explicit_not_zero(self):
        rc, doc, run = self.run_bench(FAKE_TRIVY="unsupported")
        self.assertEqual((rc, doc["run"]["status"]), (0, "complete"))  # capability gap, not a failure
        r = self.by_variant(doc)["upstream-standard"]
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["vulnerabilities"]["trivy"]["status"], "unsupported")
        self.assertIn("fedora", r["vulnerabilities"]["trivy"]["reason"])
        self.assertNotIn("findings", r["vulnerabilities"]["trivy"])
        self.assertIsNone(doc["comparisons"][0]["metrics"]["trivy_findings"]["reduction_pct"])
        self.assertIn("_unsupported_", (run / "summary.md").read_text())
        self.assertEqual(report.validate(doc), [])

    def test_malformed_scanner_output(self):
        _, doc, _ = self.run_bench(FAKE_GRYPE="malformed")
        r = self.by_variant(doc)["hardened-full"]
        self.assertEqual(r["vulnerabilities"]["grype"]["status"], "failed")
        self.assertIn("invalid JSON", r["vulnerabilities"]["grype"]["reason"])
        self.assertEqual(r["vulnerabilities"]["trivy"]["status"], "ok")

    def test_db_change_during_run_fails_the_run(self):
        rc, doc, _ = self.run_bench(FAKE_DB_DRIFT=str(self.tmp / "counter"))
        self.assertEqual((rc, doc["run"]["status"]), (1, "failed"))
        self.assertFalse(doc["run"]["databases_consistent"])

    def test_tool_version_mismatch_refuses_to_run(self):
        env = {**self.env, "FAKE_VERSIONS": json.dumps({**json.loads(self.env["FAKE_VERSIONS"]), "grype": "v0.0.1"})}
        argv = ["--out", str(self.tmp / "out"), "--cache", str(self.tmp / "cache"), "run", "--distro", "debian", "--version", "12"]
        with mock.patch.dict(os.environ, env), contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(bench.main(argv), 2)
        self.assertIn("tool versions differ", err.getvalue())

    def test_matrix_unsupported_arch_and_unpublished_minimal_make_no_calls(self):
        ctx = {
            "matrix": MATRIX,
            "run_id": "u",
            "run_dir": self.tmp,
            "env": {"PATH": "/nonexistent"},
            "cache": self.tmp,
            "cfg": self.tmp,
            "started": bench.utcnow(),
        }
        t = {**bench.select_targets(MATRIX, "ubuntu", "24.04")[0], "arches": ["amd64"]}
        r = bench.benchmark_image(ctx, t, "upstream-minimal", "amd64")
        self.assertEqual((r["status"], r["errors"]), ("unavailable", []))
        r = bench.benchmark_image(ctx, t, "hardened-micro", "arm64")
        self.assertEqual((r["status"], r["errors"]), ("unsupported", []))
        # both are expected gaps, so they do not make a run partial
        self.assertTrue(all(report._acceptable(x) for x in report.load_results(self.tmp)))

    def test_report_is_deterministic(self):
        _, _, run = self.run_bench()
        first = {p: (run / p).read_text() for p in ("latest.json", "latest.csv", "summary.md")}
        report.build(run, MATRIX)
        self.assertEqual(first, {p: (run / p).read_text() for p in first})

    def test_run_dir_is_never_reused(self):
        self.run_bench()
        with self.assertRaises(bench.BenchError):
            with mock.patch.dict(os.environ, self.env):
                bench.cmd_run(
                    bench.argparse.Namespace(
                        matrix=str(bench.HERE / "matrix.yaml"),
                        distro="debian",
                        version="12",
                        arch="amd64",
                        variant=None,
                        run_id="t1",
                        out=str(self.tmp / "out"),
                        cache=str(self.tmp / "cache"),
                        reuse_db=True,
                        allow_tool_mismatch=False,
                    )
                )

    def test_run_id_cannot_traverse(self):
        with mock.patch.dict(os.environ, self.env), contextlib.redirect_stderr(io.StringIO()):
            rc = bench.main(["--out", str(self.tmp / "out"), "run", "--distro", "debian", "--run-id", "../escape"])
        self.assertEqual(rc, 2)
        self.assertFalse((self.tmp / "escape").exists())


class CIPipeline(FakeToolsTestCase):
    """plan -> prepare-db -> sharded runs -> merge -> publish, as benchmark.yml runs them."""

    def bench(self, *argv, **fake):
        with mock.patch.dict(os.environ, {**self.env, **fake}), contextlib.redirect_stdout(io.StringIO()) as out:
            rc = bench.main(["--out", str(self.tmp / "out"), "--cache", str(self.tmp / "cache"), *argv])
        return rc, out.getvalue()

    def prepared(self):
        self.assertEqual(self.bench("prepare-db", "--out-file", str(self.tmp / "prepared.json"))[0], 0)
        return self.tmp / "prepared.json"

    def plan(self, *argv):
        rc, out = self.bench("plan", "--plan-out", str(self.tmp / "plan.json"), *argv)
        self.assertEqual(rc, 0)
        return json.loads(out), json.loads((self.tmp / "plan.json").read_text())

    def shard(self, plan, shard, prepared, **fake):
        argv = ["run", "--reuse-db", "--expect-db", str(prepared), "--distro", shard["distro"], "--arch", shard["arch"]]
        for v in shard["versions"].split():
            argv += ["--version", v]
        out = self.tmp / "shards" / f"bench-shard-{shard['id']}"
        with mock.patch.dict(os.environ, {**self.env, **fake}), contextlib.redirect_stdout(io.StringIO()):
            return bench.main(["--out", str(out), "--cache", str(self.tmp / "cache"), *argv, "--run-id", f"{plan['run_id']}-{shard['id']}"])

    def merge(self, prepared):
        return self.bench(
            "merge", "--plan", str(self.tmp / "plan.json"), "--prepared", str(prepared), "--shards-dir", str(self.tmp / "shards")
        )[0]

    def test_plan_validates_untrusted_inputs(self):
        for argv in (
            ["--targets", "debian;id"],
            ["--targets", "all", "--version", "12"],
            ["--targets", "debian", "--version", "12$(id)"],
            ["--targets", "debian", "--version", "99"],
            ["--targets", "debian", "--arch", "s390x"],
        ):
            self.assertEqual(self.bench("plan", "--plan-out", str(self.tmp / "p.json"), *argv)[0], 2, argv)
        out, plan = self.plan("--targets", "debian", "--version", "12", "--arch", "all")
        self.assertEqual([s["id"] for s in out["shards"]], ["debian-amd64", "debian-arm64"])
        self.assertEqual(len(plan["images"]), 8)
        out, _ = self.plan("--targets", "enabled", "--arch", "amd64")
        enabled = {t["distro"] for t in bench.select_targets(MATRIX)}
        self.assertEqual({s["distro"] for s in out["shards"]}, enabled)

    def test_complete_sharded_run_merges_and_publishes(self):
        prepared = self.prepared()
        _, plan = self.plan("--targets", "debian", "--version", "12", "--arch", "all")
        for s in plan["shards"]:
            self.assertEqual(self.shard(plan, s, prepared), 0)
        self.assertEqual(self.merge(prepared), 0)
        run = self.tmp / "out" / plan["run_id"]
        doc = json.loads((run / "latest.json").read_text())
        self.assertEqual(doc["run"]["status"], "complete")
        self.assertEqual(report.validate(doc), [])
        self.assertEqual({s["status"] for s in doc["run"]["shards"]}, {"reported"})
        self.assertEqual(len(doc["images"]), 8)
        self.assertTrue((run / "images/debian-12/arm64/hardened-micro/raw/syft.json").is_file())

        data = self.tmp / "data"
        self.assertEqual(self.bench("publish", "--allow-narrow-selection", "--run-dir", str(run), "--data-dir", str(data))[0], 0)
        self.assertEqual(json.loads((data / "latest/latest.json").read_text())["run"]["run_id"], plan["run_id"])
        rows = (data / "history/runs.jsonl").read_text().splitlines()
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(json.loads(rows[0])["images"]), 8)
        # re-publishing the same run is a no-op, not a duplicate history row
        self.assertEqual(self.bench("publish", "--allow-narrow-selection", "--run-dir", str(run), "--data-dir", str(data))[0], 0)
        self.assertEqual(len((data / "history/runs.jsonl").read_text().splitlines()), 1)

    def test_single_shard_extracted_without_artifact_dir_merges(self):
        # download-artifact puts a lone matching artifact straight into the target directory
        prepared = self.prepared()
        _, plan = self.plan("--targets", "debian", "--version", "12", "--arch", "amd64")
        self.assertEqual(self.shard(plan, plan["shards"][0], prepared), 0)
        art = self.tmp / "shards" / "bench-shard-debian-amd64"
        for p in art.iterdir():
            p.rename(self.tmp / "shards" / p.name)
        art.rmdir()
        self.assertEqual(self.merge(prepared), 0)
        doc = json.loads((self.tmp / "out" / plan["run_id"] / "latest.json").read_text())
        self.assertEqual(doc["run"]["status"], "complete")
        self.assertEqual(doc["run"]["shards"], [{"id": "debian-amd64", "status": "reported"}])

    def test_missing_shard_is_explicit_and_never_published(self):
        prepared = self.prepared()
        _, plan = self.plan("--targets", "debian", "--version", "12", "--arch", "all")
        self.shard(plan, plan["shards"][0], prepared)  # the arm64 shard "crashed": no output at all
        self.assertEqual(self.merge(prepared), 3)
        run = self.tmp / "out" / plan["run_id"]
        doc = json.loads((run / "latest.json").read_text())
        self.assertEqual(doc["run"]["status"], "partial")
        self.assertEqual(report.validate(doc), [])
        arm = [r for r in doc["images"] if r["arch"] == "arm64"]
        self.assertEqual(len(arm), 4)
        self.assertEqual({r["status"] for r in arm}, {"failed"})
        self.assertIn("debian-arm64", arm[0]["errors"][0]["message"])
        self.assertNotIn("findings", arm[0]["vulnerabilities"]["grype"])  # failed, never a zero
        self.assertIn({"id": "debian-arm64", "status": "missing"}, doc["run"]["shards"])
        self.assertEqual(
            self.bench("publish", "--allow-narrow-selection", "--run-dir", str(run), "--data-dir", str(self.tmp / "data"))[0], 2
        )
        self.assertFalse((self.tmp / "data").exists())

    def test_shard_refuses_a_different_db_snapshot(self):
        prepared = self.prepared()
        _, plan = self.plan("--targets", "debian", "--version", "12", "--arch", "amd64")
        doc = json.loads(prepared.read_text())
        doc["databases"]["trivy"]["db_sha256"] = "sha256:" + "0" * 64
        prepared.write_text(json.dumps(doc))
        self.assertEqual(self.shard(plan, plan["shards"][0], prepared), 2)
        self.assertEqual(self.merge(prepared), 1)  # nothing usable: failed, not silently empty
        doc = json.loads((self.tmp / "out" / plan["run_id"] / "latest.json").read_text())
        self.assertEqual(doc["run"]["status"], "failed")

    def test_merge_ignores_unplanned_and_tampered_paths(self):
        prepared = self.prepared()
        _, plan = self.plan("--targets", "debian", "--version", "12", "--arch", "amd64")
        self.shard(plan, plan["shards"][0], prepared)
        src = next((self.tmp / "shards").glob("*/*/images/debian-12/amd64/hardened-micro"))
        shutil.copytree(src, src.parents[2] / "debian-13" / "amd64" / "hardened-micro")  # unplanned image
        self.assertEqual(self.merge(prepared), 0)
        doc = json.loads((self.tmp / "out" / plan["run_id"] / "latest.json").read_text())
        self.assertEqual(len(doc["images"]), 4)
        self.assertTrue(any("unexpected" in n for n in doc["run"]["merge_notes"]))

    def test_publish_keeps_newest_and_bounds_history(self):
        prepared = self.prepared()
        _, plan = self.plan("--targets", "debian", "--version", "12", "--arch", "amd64")
        self.shard(plan, plan["shards"][0], prepared)
        self.merge(prepared)
        run = self.tmp / "out" / plan["run_id"]
        data = self.tmp / "data"
        (data / "history").mkdir(parents=True)
        old = [{"run_id": f"2025{i:02d}", "started_at": f"2025-01-{i:02d}T00:00:00Z", "images": []} for i in range(1, 6)]
        (data / "history/runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in old))
        self.assertEqual(
            self.bench("publish", "--allow-narrow-selection", "--run-dir", str(run), "--data-dir", str(data), "--keep", "3")[0], 0
        )
        rows = [json.loads(x) for x in (data / "history/runs.jsonl").read_text().splitlines()]
        self.assertEqual([r["run_id"] for r in rows], ["202504", "202505", plan["run_id"]])
        # an older run never replaces newer published data
        newer = json.loads((data / "latest/latest.json").read_text())
        newer["run"]["started_at"] = "2099-01-01T00:00:00Z"
        (data / "latest/latest.json").write_text(json.dumps(newer))
        before = (data / "history/runs.jsonl").read_text()
        self.assertEqual(self.bench("publish", "--allow-narrow-selection", "--run-dir", str(run), "--data-dir", str(data))[0], 0)
        self.assertEqual((data / "history/runs.jsonl").read_text(), before)
        # corrupt history is an error, never silently dropped
        (data / "latest/latest.json").unlink()
        (data / "history/runs.jsonl").write_text("{not json\n")
        self.assertEqual(self.bench("publish", "--allow-narrow-selection", "--run-dir", str(run), "--data-dir", str(data))[0], 2)

    def test_publish_refuses_narrow_selections(self):
        prepared = self.prepared()
        _, plan = self.plan("--targets", "debian", "--version", "12", "--arch", "amd64")
        self.shard(plan, plan["shards"][0], prepared)
        self.merge(prepared)
        run = self.tmp / "out" / plan["run_id"]
        self.assertEqual(self.bench("publish", "--run-dir", str(run), "--data-dir", str(self.tmp / "data"))[0], 2)
        self.assertFalse((self.tmp / "data").exists())

    def test_publish_refuses_schema_invalid_runs(self):
        prepared = self.prepared()
        _, plan = self.plan("--targets", "debian", "--version", "12", "--arch", "amd64")
        self.shard(plan, plan["shards"][0], prepared)
        self.merge(prepared)
        run = self.tmp / "out" / plan["run_id"]
        doc = json.loads((run / "latest.json").read_text())
        doc["images"][0]["vulnerabilities"]["trivy"] = {"status": "failed", "findings": 0}
        (run / "latest.json").write_text(json.dumps(doc))
        self.assertEqual(
            self.bench("publish", "--allow-narrow-selection", "--run-dir", str(run), "--data-dir", str(self.tmp / "data"))[0], 2
        )


class WorkflowPins(unittest.TestCase):
    """benchmark.yml must install exactly what release.yml and matrix.yaml pin."""

    def test_benchmark_tools_match_release_pins(self):
        root = bench.ROOT
        action = (root / ".github/actions/bench-tools/action.yml").read_text()
        release = (root / ".github/workflows/release.yml").read_text()
        import re

        for key in ("SYFT_VERSION", "SYFT_INSTALL_SHA", "GRYPE_VERSION", "GRYPE_INSTALL_SHA", "TRIVY_VERSION", "TRIVY_INSTALL_SHA"):
            want = re.search(rf"^\s*{key}:\s*(\S+)\s*$", release, re.M).group(1)
            got = re.search(rf"^\s*{key}:\s*(\S+)\s*$", action, re.M)
            self.assertIsNotNone(got, key)
            self.assertEqual(got.group(1), want, key)
        self.assertIn(f"cosign-release: {MATRIX['tools']['cosign']}", action)
        self.assertIn(f"CRANE_VERSION: {MATRIX['tools']['crane']}", action)

    def test_actions_are_pinned_to_full_shas(self):
        import re

        for f in (
            bench.ROOT / ".github/workflows/benchmark.yml",
            bench.ROOT / ".github/workflows/pages.yml",
            bench.ROOT / ".github/actions/bench-tools/action.yml",
        ):
            for line in f.read_text().splitlines():
                mm = re.search(r"uses:\s*(\S+)", line)
                if mm and not mm.group(1).startswith("./"):
                    self.assertRegex(mm.group(1), r"@[0-9a-f]{40}$", f"{f.name}: {line.strip()}")


class ReportOutputs(unittest.TestCase):
    def test_schema_rejects_values_on_a_failed_group(self):
        tmp = FakeToolsTestCase("run")
        tmp.setUp()
        try:
            _, doc, _ = tmp.run_bench(FAKE_TRIVY="fail")
        finally:
            tmp.doCleanups()
        doc["images"][0]["vulnerabilities"]["trivy"]["findings"] = 0  # a failed scan must not carry a zero
        self.assertTrue(report.validate(doc))

    def test_markdown_escapes_untrusted_text(self):
        self.assertEqual(report.md("<script>alert(1)</script>|x\ny`"), "&lt;script&gt;alert(1)&lt;/script&gt;\\|x y'")

    def test_csv_neutralises_formulas_and_marks_unavailable(self):
        self.assertEqual(report._csv_value("=HYPERLINK(1)"), "'=HYPERLINK(1)")
        self.assertEqual(report._csv_value(None), "")
        self.assertEqual(report._csv_value(0), "0")
        self.assertEqual(report._csv_value(False), "false")
        self.assertEqual(report._csv_value(-4.5), "-4.5")  # numbers are never quoted
        self.assertEqual(report._csv_value(["-x", "y"]), "'-x;y")

    def test_run_status_rules(self):
        ok = {"status": "ok", "ref": "r", "errors": []}
        meta = {"databases_consistent": True}
        self.assertEqual(report.run_status(meta, [ok])[0], "complete")
        self.assertEqual(
            report.run_status(
                meta,
                [
                    ok,
                    {
                        "status": "failed",
                        "ref": "r",
                        "errors": [{}],
                        "distro": "d",
                        "version": "1",
                        "arch": "amd64",
                        "variant": "hardened-full",
                    },
                ],
            )[0],
            "partial",
        )
        self.assertEqual(
            report.run_status(meta, [{**ok, "status": "failed", "distro": "d", "version": "1", "arch": "amd64", "variant": "x"}])[0],
            "failed",
        )
        self.assertEqual(report.run_status({**meta, "tool_version_mismatch": True}, [ok])[0], "partial")


if __name__ == "__main__":
    unittest.main()
