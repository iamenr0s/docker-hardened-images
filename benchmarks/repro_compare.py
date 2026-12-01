#!/usr/bin/env python3
"""Compare OCI image layouts level by level (see docs/REPRODUCIBILITY.md).

Levels, from weakest to strongest:
  packages        same (type, name, version) set, from syft             -> same software
  contents        same paths, file types and file content hashes         -> same filesystem content
  metadata        + same mode, owner, size, mtime and link target        -> same filesystem incl. metadata
  diff_ids        same uncompressed layer tar digests                    -> bit-identical layer tars
  config          same image config JSON (created, history, env, ...)
  layers/manifest same compressed layer digests and manifest digest      -> bit-identical OCI image

Usage: repro_compare.py <oci-layout-A> <oci-layout-B> [<oci-layout-C> ...] [--json out.json]
Every layout is compared with the first. Layer tars are read as streams; nothing is extracted.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path


def blob(layout: Path, digest: str) -> Path:
    algo, hexd = digest.split(":", 1)
    return layout / "blobs" / algo / hexd


def read_json(path: Path):
    return json.loads(path.read_text())


def image(layout: Path) -> dict:
    mdesc = read_json(layout / "index.json")["manifests"][0]
    manifest = read_json(blob(layout, mdesc["digest"]))
    if "manifests" in manifest:  # an image index: use its linux/amd64 image
        mdesc = next(m for m in manifest["manifests"] if m.get("platform", {}).get("architecture") == "amd64")
        manifest = read_json(blob(layout, mdesc["digest"]))
    return {
        "layout": layout,
        "manifest_digest": mdesc["digest"],
        "manifest": manifest,
        "config_digest": manifest["config"]["digest"],
        "config": read_json(blob(layout, manifest["config"]["digest"])),
    }


def files(img: dict) -> dict:
    """Merged filesystem: path -> (kind, sha256|link target, mode, uid, gid, size, mtime); whiteouts applied."""
    fs: dict[str, tuple] = {}
    for layer in img["manifest"]["layers"]:
        with tarfile.open(blob(img["layout"], layer["digest"]), mode="r|*") as tar:
            for m in tar:
                name = "/" + m.name.lstrip("./").rstrip("/")
                parent, base = name.rsplit("/", 1)
                if base.startswith(".wh."):
                    gone = parent if base == ".wh..wh..opq" else f"{parent}/{base[4:]}"
                    keep_dir = base == ".wh..wh..opq"
                    for k in [k for k in fs if k.startswith(gone + "/") or (k == gone and not keep_dir)]:
                        del fs[k]
                    continue
                if m.isfile():
                    h, f = hashlib.sha256(), tar.extractfile(m)
                    for chunk in iter(lambda f=f: f.read(1 << 20), b""):
                        h.update(chunk)
                    kind, content = "file", h.hexdigest()
                elif m.issym() or m.islnk():
                    kind, content = ("symlink" if m.issym() else "hardlink"), m.linkname
                else:
                    kind, content = ("dir" if m.isdir() else f"type-{m.type.decode(errors='replace')}"), ""
                fs[name] = (kind, content, oct(m.mode), m.uid, m.gid, m.size if m.isfile() else 0, int(m.mtime))
    return fs


def packages(img: dict):
    if not shutil.which("syft"):
        return None
    p = subprocess.run(["syft", "-q", f"oci-dir:{img['layout']}", "-o", "json"], capture_output=True, text=True, check=False)
    if p.returncode != 0:
        return None
    return sorted({(a["type"], a["name"], a["version"]) for a in json.loads(p.stdout)["artifacts"]})


def diff(a: dict, b: dict, view) -> list[str]:
    out = []
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        if x is None or y is None:
            out.append(f"{k}: only in {'B' if x is None else 'A'}")
        elif view(x) != view(y):
            out.append(f"{k}: {view(x)} != {view(y)}")
    return out


def compare(a, b, fa, fb, pa, pb) -> dict:
    ca, cb = a["config"], b["config"]
    contents = diff(fa, fb, lambda v: v[:2])
    metadata = diff(fa, fb, lambda v: v)
    return {
        "packages": None
        if pa is None or pb is None
        else {"same": pa == pb, "count": [len(pa), len(pb)], "diff": [list(x) for x in sorted(set(pa) ^ set(pb))][:20]},
        "files": [len(fa), len(fb)],
        "contents_same": not contents,
        "contents_diff": contents[:200],
        "metadata_same": not metadata,
        "metadata_diff": metadata[:200],
        "metadata_diff_count": len(metadata),
        "diff_ids_same": ca["rootfs"]["diff_ids"] == cb["rootfs"]["diff_ids"],
        "diff_ids": [ca["rootfs"]["diff_ids"], cb["rootfs"]["diff_ids"]],
        "config_same": a["config_digest"] == b["config_digest"],
        "config_differing_keys": sorted(k for k in set(ca) | set(cb) if ca.get(k) != cb.get(k)),
        "layers_same": [x["digest"] for x in a["manifest"]["layers"]] == [x["digest"] for x in b["manifest"]["layers"]],
        "manifest_same": a["manifest_digest"] == b["manifest_digest"],
        "manifests": [a["manifest_digest"], b["manifest_digest"]],
    }


def verdict(ok: bool) -> str:
    return "same" if ok else "DIFFERENT"


def main(argv) -> int:
    out_json = None
    if "--json" in argv:
        i = argv.index("--json")
        out_json, argv = argv[i + 1], argv[:i] + argv[i + 2 :]
    layouts = [Path(p) for p in argv]
    if len(layouts) < 2:
        print(__doc__)
        return 2
    imgs = [image(p) for p in layouts]
    fss = [files(i) for i in imgs]
    pkgs = [packages(i) for i in imgs]
    report = {
        "images": [{"layout": i["layout"].name, "manifest": i["manifest_digest"], "config": i["config_digest"]} for i in imgs],
        "pairs": {},
    }
    for j in range(1, len(imgs)):
        name = f"{layouts[0].name} vs {layouts[j].name}"
        r = report["pairs"][name] = compare(imgs[0], imgs[j], fss[0], fss[j], pkgs[0], pkgs[j])
        p = r["packages"]
        print(f"== {name}")
        print(f"  packages         {'n/a (no syft)' if p is None else verdict(p['same']) + ' ' + str(p['count'])}")
        print(f"  file contents    {verdict(r['contents_same'])}  (files: {r['files']})")
        print(f"  file metadata    {verdict(r['metadata_same'])}  ({r['metadata_diff_count']} differing paths)")
        print(f"  layer diff_ids   {verdict(r['diff_ids_same'])}")
        print(f"  image config     {verdict(r['config_same'])}  {', '.join(r['config_differing_keys'])}")
        print(f"  layer digests    {verdict(r['layers_same'])}")
        print(f"  manifest digest  {verdict(r['manifest_same'])}  {r['manifests'][0]} / {r['manifests'][1]}")
        for line in (r["contents_diff"] or r["metadata_diff"])[:12]:
            print(f"    - {line}")
    if out_json:
        Path(out_json).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
