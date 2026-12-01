"""Tests for charts.py (SVG + report.md) and `bench.py site`. Uses the SYNTHETIC history from
site/tests/make_fixture_sites.py; nothing here is benchmark data."""

import contextlib
import copy
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from xml.parsers import expat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "site" / "tests"))
import make_fixture_sites as fx  # noqa: E402

import bench  # noqa: E402
import charts  # noqa: E402


def svg_root(path):
    """Parse with expat (raises on malformed XML): the root's attributes and the text of its direct <title> child."""
    st = {"depth": 0, "in_title": False, "root": {}, "title": ""}

    def start(name, attrs):
        if st["depth"] == 0:
            st["root"] = attrs
        st["depth"] += 1
        st["in_title"] = st["depth"] == 2 and name == "title"

    def end(_name):
        st["depth"] -= 1
        st["in_title"] = False

    def chars(data):
        if st["in_title"]:
            st["title"] += data

    p = expat.ParserCreate()
    p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, chars
    p.Parse(Path(path).read_bytes(), True)
    return st["root"], st["title"]


class Charts(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="charts-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.history = fx.history()

    def build(self, name="out", history=None):
        return charts.build(copy.deepcopy(history or self.history), self.tmp / name)

    def test_inventory_and_valid_svg(self):
        files = self.build()
        for arch in ("amd64", "arm64"):
            for f in (f"size-compressed-{arch}.svg", f"packages-{arch}.svg", f"severity-grype-{arch}.svg", f"fixable-trivy-{arch}.svg"):
                self.assertIn(f, files)
        self.assertIn("trend-findings-grype-alpha-1-amd64.svg", files)
        self.assertIn("report.md", files)
        for f in files:
            if f.endswith(".svg"):
                attrs, title = svg_root(self.tmp / "out" / f)  # must be well-formed XML
                self.assertEqual(attrs.get("role"), "img")
                self.assertTrue(title)

    def test_deterministic(self):
        self.build("a")
        self.build("b", history=list(reversed(self.history)))  # input order must not matter
        for f in sorted((self.tmp / "a").iterdir()):
            self.assertEqual(f.read_bytes(), (self.tmp / "b" / f.name).read_bytes(), f.name)

    def test_untrusted_text_is_escaped(self):
        self.build()
        out = self.tmp / "out"
        for f in out.iterdir():
            self.assertNotIn("<img", f.read_text(), f.name)
        self.assertIn("&lt;img src=x", (out / "trend-findings-grype-alpha-1-amd64.svg").read_text())  # tool version in a marker
        self.assertIn("&lt;img src=x", (out / "report.md").read_text())

    def test_not_measured_is_never_drawn_as_zero(self):
        self.build()
        svg = (self.tmp / "out" / "severity-trivy-amd64.svg").read_text()
        self.assertIn("not measured (unsupported)", svg)  # beta: trivy has no data for it
        fixable = (self.tmp / "out" / "fixable-grype-arm64.svg").read_text()
        self.assertIn("not measured (failed)", fixable)
        self.assertIn(">0</text>", fixable)  # a real zero is drawn as 0

    def test_trend_marks_tool_db_and_digest_changes(self):
        self.build()
        svg = (self.tmp / "out" / "trend-size-alpha-1-amd64.svg").read_text()
        self.assertIn('stroke-dasharray="4 3"', svg)  # DB changed every run, grype changed in SYN-3
        self.assertIn("<path d=", svg)  # hardened-micro digest changed in SYN-2
        report = (self.tmp / "out" / "report.md").read_text()
        self.assertIn("image digest(s) changed", report)
        self.assertIn("grype v0.1.0 → v0.2.0", report)

    def test_single_run(self):
        files = self.build(history=self.history[:1])
        self.assertIn("trend-size-beta-2.04-arm64.svg", files)
        self.assertIn("first run", (self.tmp / "out" / "report.md").read_text())

    def test_empty_history_is_an_error(self):
        with self.assertRaises(ValueError):
            charts.build([], self.tmp / "x")


class Site(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="site-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def site(self, data, *extra):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = bench.main(["site", "--data-dir", str(data), "--out", str(self.tmp / "site"), *extra])
        index = self.tmp / "site" / "data" / "index.json"
        return rc, json.loads(index.read_text()) if index.is_file() else None

    def test_empty(self):
        (self.tmp / "data").mkdir()
        rc, idx = self.site(self.tmp / "data")
        self.assertEqual((rc, idx["state"], idx["runs"]), (0, "empty", 0))
        self.assertTrue((self.tmp / "site" / "index.html").is_file())
        self.assertFalse((self.tmp / "site" / "charts").exists())

    def test_ok(self):
        hist = self.tmp / "data" / "history"
        hist.mkdir(parents=True)
        rows = fx.history()
        (hist / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in reversed(rows)))
        rc, idx = self.site(self.tmp / "data", "--repo-url", "https://github.com/example/repo")
        self.assertEqual((rc, idx["state"], idx["runs"], idx["latest_run_id"]), (0, "ok", 3, "SYN-3"))
        self.assertEqual(idx["files"], ["history.jsonl"])
        self.assertTrue(idx["links"]["methodology"].startswith("https://github.com/example/repo/"))
        published = [json.loads(x)["run_id"] for x in (self.tmp / "site/data/history.jsonl").read_text().splitlines()]
        self.assertEqual(published, ["SYN-1", "SYN-2", "SYN-3"])
        self.assertIn("report.md", idx["charts"])

    def test_invalid_latest_is_not_rendered(self):
        (self.tmp / "data" / "latest").mkdir(parents=True)
        (self.tmp / "data" / "latest" / "latest.json").write_text('{"schema_version": "1.0.0"}')
        rc, idx = self.site(self.tmp / "data")
        self.assertEqual((rc, idx["state"]), (1, "invalid"))
        self.assertFalse((self.tmp / "site" / "data" / "latest.json").exists())
        self.assertFalse((self.tmp / "site" / "charts").exists())

    def test_corrupt_history_is_not_rendered(self):
        (self.tmp / "data" / "history").mkdir(parents=True)
        (self.tmp / "data" / "history" / "runs.jsonl").write_text('{"run_id": "x"}\n')
        rc, idx = self.site(self.tmp / "data")
        self.assertEqual((rc, idx["state"]), (1, "invalid"))

    def test_refuses_unsafe_repo_url_and_non_empty_out(self):
        (self.tmp / "data").mkdir()
        self.assertEqual(self.site(self.tmp / "data", "--repo-url", "javascript:alert(1)")[0], 2)
        (self.tmp / "site").mkdir(exist_ok=True)
        (self.tmp / "site" / "keep.txt").write_text("x")
        self.assertEqual(self.site(self.tmp / "data")[0], 2)
        self.assertTrue((self.tmp / "site" / "keep.txt").is_file())


class DashboardSource(unittest.TestCase):
    """Static guarantees of the dashboard source."""

    def test_no_html_sinks_or_third_party_requests(self):
        site = bench.ROOT / "site"
        js = (site / "app.js").read_text()
        for sink in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
            self.assertNotIn(sink, js)
        html = (site / "index.html").read_text()
        self.assertIn("default-src 'none'", html)
        for f in ("index.html", "app.js", "style.css"):
            text = (site / f).read_text()
            self.assertNotRegex(text, r"""(src|href)=["']?(https?:)?//""", f)  # no external assets
            self.assertNotIn('="/', text, f)  # no root-absolute paths: works under a Pages subpath


if __name__ == "__main__":
    unittest.main()
