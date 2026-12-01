"""Tests for repro_compare.py on small synthetic OCI layouts (no registry, no container engine)."""

import gzip
import hashlib
import io
import json
import shutil
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import repro_compare as rc  # noqa: E402


def put(layout: Path, data: bytes) -> str:
    d = hashlib.sha256(data).hexdigest()
    (layout / "blobs" / "sha256").mkdir(parents=True, exist_ok=True)
    (layout / "blobs" / "sha256" / d).write_bytes(data)
    return "sha256:" + d


def layer(files) -> bytes:
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for name, content, mtime in files:
            info = tarfile.TarInfo(name)
            info.size, info.mtime, info.mode = len(content), mtime, 0o644
            tar.addfile(info, io.BytesIO(content))
    return raw.getvalue()


def make(layout: Path, layers, created="2026-01-01T00:00:00Z"):
    tars = [layer(f) for f in layers]
    blobs = [put(layout, gzip.compress(t, mtime=0)) for t in tars]
    diff_ids = ["sha256:" + hashlib.sha256(t).hexdigest() for t in tars]
    config = {"architecture": "amd64", "os": "linux", "created": created, "rootfs": {"type": "layers", "diff_ids": diff_ids}}
    cfg = put(layout, json.dumps(config, sort_keys=True).encode())
    manifest = {
        "schemaVersion": 2,
        "config": {"digest": cfg, "mediaType": "application/vnd.oci.image.config.v1+json"},
        "layers": [{"digest": b, "mediaType": "application/vnd.oci.image.layer.v1.tar+gzip"} for b in blobs],
    }
    m = put(layout, json.dumps(manifest, sort_keys=True).encode())
    (layout / "index.json").write_text(json.dumps({"schemaVersion": 2, "manifests": [{"digest": m}]}))


class Compare(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="repro-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.base = [[("etc/os-release", b"ID=x\n", 100), ("usr/bin/app", b"\x7fELF", 100), ("var/log/dpkg.log", b"a", 100)]]

    def run_compare(self, a_layers, b_layers, **kw):
        make(self.tmp / "a", a_layers)
        make(self.tmp / "b", b_layers, **kw)
        a, b = rc.image(self.tmp / "a"), rc.image(self.tmp / "b")
        return rc.compare(a, b, rc.files(a), rc.files(b), None, None)

    def test_identical_builds_are_identical_at_every_level(self):
        r = self.run_compare(self.base, self.base)
        self.assertTrue(r["contents_same"] and r["metadata_same"] and r["diff_ids_same"])
        self.assertTrue(r["config_same"] and r["layers_same"] and r["manifest_same"])

    def test_mtime_only_difference_is_metadata_not_content(self):
        other = [[(n, c, 200 if n == "usr/bin/app" else t) for n, c, t in self.base[0]]]
        r = self.run_compare(self.base, other)
        self.assertTrue(r["contents_same"])
        self.assertFalse(r["metadata_same"])
        self.assertFalse(r["diff_ids_same"] or r["manifest_same"])
        self.assertEqual(r["metadata_diff_count"], 1)

    def test_content_difference_is_reported(self):
        other = [[(n, b"b" if n.endswith("dpkg.log") else c, t) for n, c, t in self.base[0]]]
        r = self.run_compare(self.base, other)
        self.assertFalse(r["contents_same"])
        self.assertIn("/var/log/dpkg.log", r["contents_diff"][0])

    def test_config_only_difference(self):
        r = self.run_compare(self.base, self.base, created="2026-02-02T00:00:00Z")
        self.assertTrue(r["contents_same"] and r["metadata_same"] and r["diff_ids_same"] and r["layers_same"])
        self.assertFalse(r["config_same"] or r["manifest_same"])
        self.assertEqual(r["config_differing_keys"], ["created"])

    def test_whiteouts_are_applied(self):
        make(self.tmp / "w", [*self.base, [("var/log/.wh.dpkg.log", b"", 100)]])
        fs = rc.files(rc.image(self.tmp / "w"))
        self.assertNotIn("/var/log/dpkg.log", fs)
        self.assertIn("/usr/bin/app", fs)


if __name__ == "__main__":
    unittest.main()
