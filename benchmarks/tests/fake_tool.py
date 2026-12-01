"""Offline stand-in for crane/syft/grype/trivy/cosign used by the integration tests.

Invoked as `fake_tool.py <tool> <args...>` through tiny wrapper scripts on PATH.
Serves the SYNTHETIC fixtures in benchmarks/fixtures/ and simulates failures via env:
  FAKE_VERSIONS     JSON {tool: version} to report (the pinned versions)
  FAKE_MISSING      substring of a ref whose tag does not exist (MANIFEST_UNKNOWN)
  FAKE_UNSUPPORTED  substring of a ref that has no linux/<arch> image
  FAKE_TRIVY=fail   trivy exits 1
  FAKE_TRIVY=unsupported  trivy exits 0 with no os-pkgs result (as for Fedora)
  FAKE_GRYPE=malformed  grype writes truncated JSON
  FAKE_DB_DRIFT=<counter file>  grype DB 'built' changes after the first status call
"""

import base64
import json
import os
import shutil
import sys
from pathlib import Path

FIX = Path(__file__).resolve().parent.parent / "fixtures"
PLAT = "sha256:" + "b" * 64
PLAT_ARM64 = "sha256:" + "c" * 64
INDEX = "sha256:" + "a" * 64


def out(text, rc=0, err=""):
    sys.stdout.write(text)
    sys.stderr.write(err)
    sys.exit(rc)


def opt(args, name):
    return args[args.index(name) + 1] if name in args else None


def main():
    tool, args = sys.argv[1], sys.argv[2:]
    versions = json.loads(os.environ.get("FAKE_VERSIONS", "{}"))
    ref = args[-1] if args else ""
    missing, unsupported = os.environ.get("FAKE_MISSING"), os.environ.get("FAKE_UNSUPPORTED")

    if tool == "crane":
        if args[0] == "version":
            out(versions["crane"] + "\n")
        if args[0] == "digest":
            if missing and missing in ref:
                out(
                    "",
                    1,
                    f"Error: GET https://registry.example.test/v2/x/manifests/y: MANIFEST_UNKNOWN: manifest unknown; unknown tag={ref}\n",
                )
            if "--platform" in args:
                if unsupported and unsupported in ref:
                    out("", 1, f"Error: no child with platform {opt(args, '--platform')} in index {ref}\n")
                out((PLAT_ARM64 if opt(args, "--platform") == "linux/arm64" else PLAT) + "\n")
            out(INDEX + "\n")
        if args[0] == "manifest":
            name = "index-manifest.json" if ref.endswith(INDEX) else "attestation-manifest.json"
            out((FIX / name).read_text())
    if tool == "syft":
        if args[0] == "version":
            out(json.dumps({"version": versions["syft"].lstrip("v")}))
        dest = next(a for a in args if a.startswith("syft-json=")).split("=", 1)[1]
        doc = json.loads((FIX / "syft.json").read_text())
        src = next(a for a in args if a.startswith("registry:"))
        if src.endswith(PLAT_ARM64):  # serve the same image as its arm64 variant
            meta = doc["source"]["metadata"]
            config = json.loads(base64.b64decode(meta["config"]))
            config["architecture"] = meta["architecture"] = "arm64"
            meta["config"] = base64.b64encode(json.dumps(config).encode()).decode()
            meta["manifestDigest"] = PLAT_ARM64
        Path(dest).write_text(json.dumps(doc))
        out("")
    if tool == "grype":
        if args[0] == "version":
            out(json.dumps({"version": versions["grype"].lstrip("v")}))
        if args[:2] == ["db", "update"]:
            db = Path(os.environ["GRYPE_DB_CACHE_DIR"]) / "6"
            db.mkdir(parents=True, exist_ok=True)
            (db / "vulnerability.db").write_bytes(b"synthetic grype db")
            out("")
        if args[:2] == ["db", "status"]:
            built = "2026-11-30T06:29:54Z"
            counter = os.environ.get("FAKE_DB_DRIFT")
            if counter:
                n = int(Path(counter).read_text() or 0) if Path(counter).exists() else 0
                Path(counter).write_text(str(n + 1))
                built = built if n == 0 else "2026-12-01T06:29:54Z"
            out(
                json.dumps(
                    {
                        "schemaVersion": "v6.1.10",
                        "built": built,
                        "valid": True,
                        "from": "https://grype.example.test/db.tar.zst?checksum=sha256%3A" + "9" * 64,
                    }
                )
            )
        dest = opt(args, "--file")
        if os.environ.get("FAKE_GRYPE") == "malformed":
            shutil.copy(FIX / "malformed.json", dest)
        else:
            shutil.copy(FIX / "grype.json", dest)
        out("")
    if tool == "trivy":
        if args[0] == "version":
            out(json.dumps({"Version": versions["trivy"].lstrip("v")}))
        cache = Path(opt(args, "--cache-dir") or ".")
        if "--download-db-only" in args:
            (cache / "db").mkdir(parents=True, exist_ok=True)
            (cache / "db" / "metadata.json").write_text(
                json.dumps({"Version": 2, "UpdatedAt": "2026-11-30T13:07:49Z", "DownloadedAt": "x"})
            )
            (cache / "db" / "trivy.db").write_bytes(b"synthetic trivy db")
            out("")
        if "--download-java-db-only" in args:
            (cache / "java-db").mkdir(parents=True, exist_ok=True)
            (cache / "java-db" / "metadata.json").write_text(json.dumps({"Version": 1, "UpdatedAt": "2026-11-30T01:00:00Z"}))
            out("")
        if os.environ.get("FAKE_TRIVY") == "fail":
            out("", 1, "FATAL\tFatal error\trun error: image scan error: synthetic failure\n")
        if os.environ.get("FAKE_TRIVY") == "unsupported":
            doc = json.loads((FIX / "trivy.json").read_text())
            doc["Metadata"]["OS"] = {"Family": "fedora", "Name": "44"}
            doc["Results"] = []
            Path(opt(args, "-o")).write_text(json.dumps(doc))
            out("")
        doc = json.loads((FIX / "trivy.json").read_text())
        doc["ArtifactName"] = ref
        Path(opt(args, "-o")).write_text(json.dumps(doc))
        out("")
    if tool == "cosign":
        if args[0] == "version":
            out(json.dumps({"gitVersion": versions["cosign"]}))
        if "hardened" in ref:
            out('{"critical": {}}\n')
        if args[0] == "verify":
            out("", 10, "Error: no signatures found\nerror during command execution: no signatures found\n")
        out("", 1, "Error: no matching attestations: \nerror during command execution: no matching attestations: \n")
    out("", 2, f"fake_tool: unhandled {tool} {args}\n")


if __name__ == "__main__":
    main()
