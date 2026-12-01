"""Build SYNTHETIC dashboard sites for site/tests/browser_test.mjs.

Every value here is invented for testing and every site carries a "SYNTHETIC" preview banner.
Nothing from this file may be published as benchmark results.

Usage: python3 make_fixture_sites.py <out dir>   -> <out>/{ok,empty,invalid,broken-history}
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "benchmarks" / "bench.py"
SEVERITIES = ("critical", "high", "medium", "low", "negligible", "unknown")
BANNER = "SYNTHETIC test fixture - invented values, not benchmark results"
XSS = '<img src=x onerror="window.__pwned=1">'


def image(distro, version, arch, variant, scale, digest):
    hardened = variant.startswith("hardened")
    r = {
        "distro": distro,
        "version": version,
        "arch": arch,
        "variant": variant,
        "ref": f"registry.example.test/{distro}:{version}-{variant}",
        "status": "ok",
        "index_digest": "sha256:" + digest * 64,
        "platform_digest": "sha256:" + digest * 64,
        "created": "2026-01-01T00:00:00Z",
        "age_days": 1.0,
        "compressed_size_bytes": int((20 if hardened else 30) * 1e6 * scale),
        "uncompressed_size_bytes": int((60 if hardened else 90) * 1e6 * scale),
        "layer_count": 1,
        "default_user": "65532:65532" if variant == "hardened-micro" else "",
        "packages_status": "ok",
        "packages_total": 90
        if hardened
        else 80,  # hardened worse on purpose: must be shown as worse
        "packages_os": 90 if hardened else 80,
        "packages_application": 0,
        "hardening_status": "ok",
        "runs_as_root": variant != "hardened-micro",
        "shells": [] if variant == "hardened-micro" else ["bash", XSS],
        "package_managers": [] if variant == "hardened-micro" else ["apt"],
        "network_tools": [],
        "setuid_count": 0 if hardened else 7,
        "setgid_count": 0 if hardened else 2,
        "package_metadata_present": True,
        "root_locked": True,
        "signature": "verified" if hardened else "not_found",
        "signature_identity_policy": "exact" if hardened else "any",
        "sbom_attestation": "verified" if hardened else "not_found",
        "in_index_attestations": "present_unverified",
        "provenance": "present_unverified" if hardened else "not_found",
        "grype_policy_ignored": 1,
    }
    for s, base in (("grype", 10), ("grype_policy", 0), ("trivy", 12)):
        counts = dict(zip(SEVERITIES, [1, 2 + base // 5, 3, 4, 5, 0], strict=True))
        r[f"{s}_status"] = "ok"
        for sev, c in counts.items():
            r[f"{s}_{sev}"] = c
        r[f"{s}_findings"] = sum(counts.values())
        r[f"{s}_unique_ids"] = sum(counts.values()) - 1
        r[f"{s}_fix_fixed"] = 0 if hardened else 3
        r[f"{s}_fix_not_fixed"] = sum(counts.values()) - r[f"{s}_fix_fixed"]
        r[f"{s}_fix_wont_fix"] = 0
        r[f"{s}_fix_unknown"] = 0
        r[f"{s}_affected_packages"] = 5
    return r


def not_measured(r, group, status):
    for k in [k for k in r if k.startswith(f"{group}_") and k != f"{group}_status"]:
        r[k] = None
    r[f"{group}_status"] = status
    return r


def run(run_id, started, tools, grype_built, digest_of):
    images = []
    for d, v in (("alpha", "1"), ("beta", "2.04")):
        for arch in ("amd64", "arm64"):
            for variant in (
                "upstream-standard",
                "upstream-minimal",
                "hardened-full",
                "hardened-micro",
            ):
                images.append(
                    image(
                        d,
                        v,
                        arch,
                        variant,
                        1.0 if d == "alpha" else 1.3,
                        digest_of(d, variant),
                    )
                )
    for (
        r
    ) in images:  # a scanner that does not support one distro: not measured, never 0
        if r["distro"] == "beta":
            not_measured(r, "trivy", "unsupported")
    failed = next(
        r
        for r in images
        if r["distro"] == "alpha"
        and r["arch"] == "arm64"
        and r["variant"] == "upstream-minimal"
    )
    failed["status"] = "partial"
    not_measured(failed, "grype", "failed")
    return {
        "run_id": run_id,
        "status": "complete",
        "started_at": started,
        "finished_at": started,
        "commit": "0" * 40 + XSS,
        "tools": {**tools, "syft": "v1.0.0"},
        "databases": {
            "grype_built": grype_built,
            "trivy_updated_at": "2026-01-01T00:00:00Z",
        },
        "images": images,
    }


def history():
    t1 = {"grype": "v0.1.0", "trivy": "v0.1.0", "cosign": "v1", "crane": "v1"}
    t2 = {**t1, "grype": "v0.2.0" + XSS}
    return [
        run(
            "SYN-1",
            "2026-01-04T05:23:00Z",
            t1,
            "2026-01-04T00:00:00Z",
            lambda d, v: "a",
        ),
        run(
            "SYN-2",
            "2026-01-11T05:23:00Z",
            t1,
            "2026-01-11T00:00:00Z",
            lambda d, v: "b" if v == "hardened-micro" else "a",
        ),
        run(
            "SYN-3",
            "2026-01-18T05:23:00Z",
            t2,
            "2026-01-18T00:00:00Z",
            lambda d, v: "b" if v == "hardened-micro" else "a",
        ),
    ]


def site(data: Path, out: Path):
    cmd = [
        sys.executable,
        str(BENCH),
        "site",
        "--data-dir",
        str(data),
        "--out",
        str(out),
        "--preview",
        f"{BANNER} {XSS}",
    ]
    subprocess.run(cmd, check=False)


def main(out: Path):
    if out.exists():
        shutil.rmtree(out)
    data = out / "_data"
    (data / "ok" / "history").mkdir(parents=True)
    (data / "ok" / "history" / "runs.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in history())
    )
    site(data / "ok", out / "ok")
    (data / "empty").mkdir()
    site(data / "empty", out / "empty")
    (data / "invalid" / "latest").mkdir(parents=True)
    (data / "invalid" / "latest" / "latest.json").write_text(
        json.dumps({"schema_version": "1.0.0", "run": {"note": XSS}})
    )
    site(data / "invalid", out / "invalid")
    # valid at build time, corrupted afterwards (e.g. a truncated or tampered deployment)
    site(data / "ok", out / "broken-history")
    (out / "broken-history" / "data" / "history.jsonl").write_text(
        '{"run_id": "x", "images": "' + XSS + '"}\n{truncated'
    )
    shutil.rmtree(data)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
