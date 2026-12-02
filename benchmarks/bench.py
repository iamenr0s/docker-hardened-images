#!/usr/bin/env python3
"""Benchmark official upstream images against this project's hardened images.

Subcommands:
  validate-matrix   check benchmarks/matrix.yaml against images/*/*/env
  check-refs        resolve every matrix ref (all targets) for the requested arch
  run               scan selected images, write raw evidence + results, then report
  report            (re)build latest.json / latest.csv / summary.md from a run dir
  validate          validate a latest.json against schemas/results.schema.json

CI (see .github/workflows/benchmark.yml and docs/BENCHMARKS.md):
  plan              validate a selection and write the shard plan + expected image list
  prepare-db        check tool pins, download the scanner DBs once, record their identity
  merge             combine shard outputs into one run; missing images become failed results
  publish           copy a complete, schema-valid run into the benchmark-data checkout

Reporting (see docs/BENCHMARKS.md#reports-and-dashboard):
  charts            SVG charts + report.md from a run and/or the published history
  site              build the static dashboard (site/ + validated data + charts)

See docs/METHODOLOGY.md. Nothing here executes code from a benchmarked image: images
are read over the registry API by crane/syft/trivy/cosign and inspected as metadata.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # sibling modules, also under `python -I`

import yaml  # noqa: E402

import charts  # noqa: E402
import metrics as m  # noqa: E402
import report  # noqa: E402

ROOT = HERE.parent
SCHEMA_VERSION = "1.0.0"
VARIANTS = ("upstream-standard", "upstream-minimal", "hardened-full", "hardened-micro")
ARCHES = ("amd64", "arm64")
TOOLS = ("syft", "grype", "trivy", "cosign", "crane")

# Refs come from a reviewed file but are still validated: they are passed as argv to
# tools, so a leading '-' (option injection) or path tricks must be impossible.
REF_RE = re.compile(r"^[a-z0-9][a-z0-9.-]*(?::[0-9]+)?/[a-z0-9][a-z0-9._/-]*:[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
NAME_RE = re.compile(r"^[a-z0-9]+$")
VERSION_RE = re.compile(r"^[0-9][0-9.]*$")
ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
TRANSIENT_RE = re.compile(r"429|toomanyrequests|too many requests|50[234]|timeout|connection reset|unexpected eof|tls handshake", re.I)

SYFT_CONFIG = """\
check-for-app-update: false
file:
  metadata:
    selection: all
    digests: []
  content:
    globs: ["/etc/shadow", "/etc/passwd"]
    skip-files-above-size: 262144
"""
GRYPE_RAW_CONFIG = "check-for-app-update: false\n"
TRIVY_CONFIG = "# intentionally empty: all scanner settings are explicit CLI flags\n{}\n"


class BenchError(RuntimeError):
    pass


# ------------------------------------------------------------------ helpers
def utcnow() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(t: dt.datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def tail(text: str, n: int = 600) -> str:
    return ANSI_RE.sub("", text or "").strip()[-n:]


def split_ref(ref: str) -> tuple[str, str]:
    repo, _, tag = ref.rpartition(":")
    return repo, tag


def check_ref(ref: str) -> str:
    if not REF_RE.match(ref) or ".." in ref:
        raise BenchError(f"invalid image reference: {ref!r}")
    return ref


def run_tool(argv, env, cwd, timeout=1200, retries=2):
    """Run a tool (argv list, never a shell). Retries only on transient registry errors."""
    for attempt in range(retries + 1):
        try:
            p = subprocess.run(argv, env=env, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
        except FileNotFoundError:
            return 127, "", f"{argv[0]}: not found"
        except subprocess.TimeoutExpired:
            return 124, "", f"{argv[0]}: timed out after {timeout}s"
        if p.returncode == 0 or attempt == retries or not TRANSIENT_RE.search(p.stderr or ""):
            return p.returncode, p.stdout, p.stderr
        time.sleep(10 * (attempt + 1))
    raise AssertionError("unreachable")


def load_json(path: Path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError) as e:
        raise m.EvidenceError(f"{path.name}: unreadable or invalid JSON ({e.__class__.__name__})") from e


# ------------------------------------------------------------------ matrix
def load_matrix(path: Path) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def validate_target(t, d: str, v: str, root: Path) -> list[str]:
    where = f"target {d}/{v}"
    errs = []
    if not (root / "images" / d / v / "env").is_file():
        errs.append(f"{where}: no images/{d}/{v}/env (not a maintained version)")
    if not isinstance(t.get("enabled"), bool):
        errs.append(f"{where}: enabled must be true/false")
    arches = t.get("arches")
    if not arches or any(a not in ARCHES for a in arches):
        errs.append(f"{where}: arches must be a non-empty subset of {ARCHES}")
    for key in ("standard", "minimal"):
        ref = t.get(key)
        if ref is None and key == "minimal":
            if not t.get("minimal_note"):
                errs.append(f"{where}: minimal is null but minimal_note is missing")
            continue
        if not isinstance(ref, str) or not REF_RE.match(ref) or ".." in ref:
            errs.append(f"{where}: invalid {key} ref {ref!r}")
    return errs


def validate_matrix(matrix, root: Path) -> list[str]:
    errs = []
    if not isinstance(matrix, dict) or matrix.get("schema_version") != 1:
        return ["matrix: schema_version must be 1"]
    hard = matrix.get("hardened") or {}
    if not re.match(r"^[a-z0-9.-]+/[a-z0-9._-]+$", str(hard.get("registry", ""))):
        errs.append("hardened.registry must be '<host>/<namespace>'")
    signer = hard.get("signer") or {}
    errs += [
        f"hardened.signer.{k} must be an https URL" for k in ("identity", "issuer") if not str(signer.get(k, "")).startswith("https://")
    ]
    errs += [
        f"comparison has unknown variant: {c}"
        for c in matrix.get("comparisons") or []
        if c.get("baseline") not in VARIANTS or c.get("candidate") not in VARIANTS
    ]
    seen = set()
    for t in matrix.get("targets") or []:
        d, v = str(t.get("distro", "")), str(t.get("version", ""))
        if not NAME_RE.match(d) or not VERSION_RE.match(v):
            errs.append(f"target {d}/{v}: invalid distro/version")
            continue
        if (d, v) in seen:
            errs.append(f"target {d}/{v}: duplicate")
        seen.add((d, v))
        errs += validate_target(t, d, v, root)
    for env in sorted(root.glob("images/*/*/env")):
        d, v = env.parent.parent.name, env.parent.name
        if (d, v) not in seen:
            errs.append(f"images/{d}/{v}/env has no matrix target (add one, enabled or not)")
    return errs


def variant_ref(matrix, t, variant):
    """Return (ref, unavailable_reason)."""
    if variant == "upstream-standard":
        return t["standard"], None
    if variant == "upstream-minimal":
        return t.get("minimal"), (None if t.get("minimal") else t.get("minimal_note") or "no official minimal image")
    reg = matrix["hardened"]["registry"]
    flavor = variant.split("-", 1)[1]
    return f"{reg}/{t['distro']}-hardened:{t['version']}-{flavor}", None


def select_targets(matrix, distro=None, versions=None):
    if isinstance(versions, str):
        versions = [versions]
    out = []
    for t in matrix["targets"]:
        if distro and t["distro"] != distro:
            continue
        if versions and str(t["version"]) not in {str(v) for v in versions}:
            continue
        if not distro and not t["enabled"]:
            continue  # explicit --distro selects disabled targets too
        out.append(t)
    return out


def expected_images(targets, arches, variants):
    """Every (distro, version, arch, variant) a run over this selection must report on."""
    return [(t["distro"], str(t["version"]), a, v) for t in targets for a in arches for v in variants]


def find_target(matrix, distro, version):
    return next((t for t in matrix["targets"] if t["distro"] == distro and str(t["version"]) == version), None)


# ------------------------------------------------------------------ tools + databases
def pinned_versions(root: Path, matrix) -> dict:
    text = (root / ".github/workflows/release.yml").read_text()
    pins = {}
    for tool in ("syft", "grype", "trivy"):
        mm = re.search(rf"^\s*{tool.upper()}_VERSION:\s*(v[0-9][\w.]*)\s*$", text, re.M)
        if not mm:
            raise BenchError(f"{tool} version pin not found in release.yml")
        pins[tool] = mm.group(1)
    for tool in ("cosign", "crane"):
        pins[tool] = matrix["tools"][tool]
    return pins


def tool_versions(env, cwd) -> dict:
    cmds = {
        "syft": (["syft", "version", "-o", "json"], lambda o: json.loads(o)["version"]),
        "grype": (["grype", "version", "-o", "json"], lambda o: json.loads(o)["version"]),
        "trivy": (["trivy", "version", "--format", "json"], lambda o: json.loads(o)["Version"]),
        "cosign": (["cosign", "version", "--json"], lambda o: json.loads(o)["gitVersion"]),
        "crane": (["crane", "version"], lambda o: o.strip()),
    }
    out = {}
    for tool, (argv, parse) in cmds.items():
        rc, so, se = run_tool(argv, env, cwd, timeout=60, retries=0)
        if rc != 0:
            raise BenchError(f"{tool} is not runnable ({tail(se, 200)}); install it or set BENCH_TOOLS_DIR")
        try:
            out[tool] = "v" + parse(so).lstrip("v")
        except (ValueError, KeyError, TypeError) as e:
            raise BenchError(f"cannot parse {tool} version output") from e
    return out


def tool_env(cache: Path) -> dict:
    # scanner settings from the caller's environment (e.g. GRYPE_ONLY_FIXED, TRIVY_SEVERITY) would
    # silently change what is counted: only the explicit configs and flags below may apply
    env = {k: v for k, v in os.environ.items() if not k.startswith(("SYFT_", "GRYPE_", "TRIVY_"))}
    tools_dir = os.environ.get("BENCH_TOOLS_DIR")
    if tools_dir:
        env["PATH"] = tools_dir + os.pathsep + env.get("PATH", "")
    (cache / "tmp").mkdir(parents=True, exist_ok=True)
    env.update(
        GRYPE_DB_CACHE_DIR=str(cache / "grype"),
        GRYPE_DB_AUTO_UPDATE="false",
        GRYPE_CHECK_FOR_APP_UPDATE="false",
        SYFT_CHECK_FOR_APP_UPDATE="false",
        TMPDIR=str(cache / "tmp"),  # trivy/syft stage layers here; /tmp is often a small tmpfs
    )
    return env


def db_snapshot(env, cache: Path, cwd) -> dict:
    rc, so, se = run_tool(["grype", "db", "status", "-o", "json"], env, cwd, timeout=120, retries=0)
    if rc != 0:
        raise BenchError(f"grype db status failed: {tail(se, 300)}")
    g = json.loads(so)
    checksum = re.search(r"checksum=([^&]+)", g.get("from", ""))
    gdb = sorted((cache / "grype").glob("*/vulnerability.db"))
    if len(gdb) != 1:
        raise BenchError(f"expected exactly one grype vulnerability.db under {cache / 'grype'}, found {len(gdb)}")
    tdb = cache / "trivy" / "db"
    jdb = cache / "trivy" / "java-db"
    try:
        tmeta = json.loads((tdb / "metadata.json").read_text())
        jmeta = json.loads((jdb / "metadata.json").read_text())
    except (OSError, ValueError) as e:
        raise BenchError("trivy DB metadata missing; run without --reuse-db first") from e
    return {
        "grype": {
            "schema_version": g.get("schemaVersion"),
            "built": g.get("built"),
            "source": g.get("from", "").split("?")[0],
            "archive_checksum": checksum.group(1).replace("%3A", ":") if checksum else None,
            "valid": g.get("valid"),
            "db_sha256": sha256_file(gdb[0]),
        },
        "trivy": {
            "version": tmeta.get("Version"),
            "updated_at": tmeta.get("UpdatedAt"),
            "downloaded_at": tmeta.get("DownloadedAt"),
            "db_sha256": sha256_file(tdb / "trivy.db"),
        },
        "trivy_java": {"version": jmeta.get("Version"), "updated_at": jmeta.get("UpdatedAt")},
    }


def prepare_dbs(env, cache: Path, cwd, reuse: bool) -> dict:
    if not reuse:
        for argv in (
            ["grype", "db", "update"],
            ["trivy", "image", "--cache-dir", str(cache / "trivy"), "--download-db-only", "--quiet"],
            ["trivy", "image", "--cache-dir", str(cache / "trivy"), "--download-java-db-only", "--quiet"],
        ):
            rc, _, se = run_tool(argv, env, cwd, timeout=1800)
            if rc != 0:
                raise BenchError(f"{' '.join(argv[:3])} failed: {tail(se, 300)}")
    return db_snapshot(env, cache, cwd)


# ------------------------------------------------------------------ per image
def blank(status, reason=None):
    g = {"status": status}
    if reason:
        g["reason"] = reason
    return g


def image_result(run_id, t, variant, arch, ref):
    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "distro": t["distro"],
        "version": str(t["version"]),
        "arch": arch,
        "variant": variant,
        "role": variant.split("-", 1)[0],
        "ref": ref,
        "status": "failed",
        "errors": [],
        "image": blank("skipped"),
        "packages": blank("skipped"),
        "vulnerabilities": {"grype": blank("skipped"), "grype_policy": blank("skipped"), "trivy": blank("skipped")},
        "hardening": blank("skipped"),
        "supply_chain": blank("skipped"),
        "evidence": {},
    }


def set_all(res, status, reason):
    for k in ("image", "packages", "hardening", "supply_chain"):
        res[k] = blank(status, reason)
    res["vulnerabilities"] = {k: blank(status, reason) for k in ("grype", "grype_policy", "trivy")}
    res["status"] = status


def classify_registry_error(rc: int, stderr: str) -> str:
    if rc in (124, 127):  # timeout / tool missing: never mistake for "image not published"
        return "failed"
    s = stderr.lower()
    if "no child with platform" in s:
        return "unsupported"
    if "manifest_unknown" in s or "manifest unknown" in s or "name_unknown" in s or "not found" in s:
        return "unavailable"
    return "failed"


def overall_status(res) -> str:
    groups = [res["image"], res["packages"], res["hardening"], res["supply_chain"], *res["vulnerabilities"].values()]
    states = {g["status"] for g in groups}
    # "unsupported" here is a scanner capability gap (e.g. trivy has no Fedora data): recorded
    # on the group, never as zero, but not an execution failure of the image's benchmark.
    if states <= {"ok", "not_applicable", "unsupported"}:
        return "ok"
    if res["image"]["status"] != "ok":
        return "failed"
    return "partial"


def age_days(created, now: dt.datetime):
    try:
        t = dt.datetime.fromisoformat(created.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None
    if t.year < 1980:  # zeroed/epoch timestamps carry no age information
        return None
    return round((now - t).total_seconds() / 86400, 1)


def resolve_digests(ctx, ref, arch, raw, res, err):
    """The index digest and this arch's manifest digest, or None with res marked (registry errors keep their class)."""
    repo, _ = split_ref(ref)

    def digest(argv, what):
        rc, so, se = run_tool(argv, ctx["env"], ctx["run_dir"])
        if rc == 0 and DIGEST_RE.match(so.strip()):
            return so.strip()
        err("resolve", se or f"unexpected digest output: {so[:100]!r}")
        set_all(res, classify_registry_error(rc, se) if rc != 0 else "failed", what)
        return None

    index_digest = digest(["crane", "digest", ref], f"cannot resolve {ref}")
    if index_digest is None:
        return None
    plat = digest(["crane", "digest", "--platform", f"linux/{arch}", f"{repo}@{index_digest}"], f"no linux/{arch} image for {ref}")
    if plat is None:
        return None
    write_json(raw / "resolve.json", {"ref": ref, "index_digest": index_digest, "platform_digest": plat, "platform": f"linux/{arch}"})
    return index_digest, plat


def scan_syft(ctx, plat_ref, index_digest, plat, arch, raw, res, err):
    """SBOM + file metadata + image config in one registry read; returns the SBOM document or None."""
    tmp_sbom = raw / "syft.json"
    rc, _, se = run_tool(
        ["syft", "-q", "-c", str(ctx["cfg"] / "syft.yaml"), f"registry:{plat_ref}", "-o", f"syft-json={tmp_sbom}"],
        ctx["env"],
        ctx["run_dir"],
    )
    if rc != 0:
        err("syft", se)
        for k in ("image", "packages", "hardening"):
            res[k] = blank("failed", "syft failed")
        return None
    syft_doc = None
    try:
        syft_doc = load_json(tmp_sbom)
        img = m.image_metadata(syft_doc)
        if img["platform_digest"] != plat:
            raise m.EvidenceError(f"syft read {img['platform_digest']} but {plat} was resolved")
        if img["architecture"] != arch:
            raise m.EvidenceError(f"image config architecture {img['architecture']!r} != {arch}")
        img.update(status="ok", index_digest=index_digest, age_days=age_days(img["created"], ctx["started"]))
        res["image"] = img
    except m.EvidenceError as e:
        err("image", str(e))
        res["image"] = blank("failed", str(e))
    for key, fn in (
        ("packages", lambda: m.packages(syft_doc)),
        ("hardening", lambda: m.hardening(syft_doc, res["image"].get("default_user"))),
    ):
        if res["image"]["status"] != "ok":
            res[key] = blank("skipped", "image metadata unavailable")
            continue
        try:
            res[key] = fn()
        except m.EvidenceError as e:
            err(key, str(e))
            res[key] = blank("failed", str(e))
    # evidence is archived without the captured /etc/shadow and /etc/passwd contents
    write_json(tmp_sbom, m.redact_contents(syft_doc))
    return syft_doc


def scan_grype(ctx, sbom_ok, raw, res, err):
    """Raw view and release-policy view: same SBOM, same DB."""
    for key, extra, fname in (
        ("grype", ["-c", str(ctx["cfg"] / "grype-raw.yaml")], "grype.json"),
        ("grype_policy", ["--config", str(ROOT / "policies/grype.yaml"), "--only-fixed"], "grype-policy.json"),
    ):
        if not sbom_ok:
            res["vulnerabilities"][key] = blank("skipped", "no valid SBOM")
            continue
        argv = ["grype", f"sbom:{raw / 'syft.json'}", *extra, "--fail-on", "", "-o", "json", "--file", str(raw / fname)]
        rc, _, se = run_tool(argv, ctx["env"], ctx["run_dir"])
        try:
            if rc != 0:
                raise m.EvidenceError(f"grype exited {rc}: {tail(se, 400)}")
            doc = load_json(raw / fname)
            s = m.summarize(m.grype_findings(doc))
            covered, why = m.grype_os_coverage(doc)
            if not covered:
                s = blank("unsupported", why)
            elif key == "grype_policy":
                s["policy_ignored"] = len(m.dedupe(m.grype_findings(doc, "ignoredMatches")))
            res["vulnerabilities"][key] = s
        except m.EvidenceError as e:
            err(key, str(e))
            res["vulnerabilities"][key] = blank("failed", str(e)[:300])


def scan_trivy(ctx, plat_ref, plat, arch, raw, res, err):
    """Independent scanner that reads the image itself."""
    rc, _, se = run_tool(
        [
            "trivy",
            "image",
            "--config",
            str(ctx["cfg"] / "trivy.yaml"),
            "--cache-dir",
            str(ctx["cache"] / "trivy"),
            "--skip-db-update",
            "--skip-java-db-update",
            "--skip-version-check",
            "--quiet",
            "--scanners",
            "vuln",
            "--severity",
            "UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL",
            "--image-src",
            "remote",
            "--platform",
            f"linux/{arch}",
            "-f",
            "json",
            "-o",
            str(raw / "trivy.json"),
            plat_ref,
        ],
        ctx["env"],
        ctx["run_dir"],
    )
    try:
        if rc != 0:
            raise m.EvidenceError(f"trivy exited {rc}: {tail(se, 400)}")
        doc = load_json(raw / "trivy.json")
        if plat not in str(doc.get("ArtifactName", "")):
            raise m.EvidenceError("trivy report is for a different artifact")
        summary = m.summarize(m.trivy_findings(doc))  # parse first: malformed output is a failure
        covered, why = m.trivy_os_coverage(doc)
        res["vulnerabilities"]["trivy"] = summary if covered else blank("unsupported", why)
    except m.EvidenceError as e:
        err("trivy", str(e))
        res["vulnerabilities"]["trivy"] = blank("failed", str(e)[:300])


def verify_signatures(ctx, role, index_ref, raw, err) -> dict:
    """cosign on the index digest (what release.yml signs)."""
    sc = {"status": "ok"}
    signer = ctx["matrix"]["hardened"]["signer"]
    if role == "hardened":
        ident = ["--certificate-identity", signer["identity"], "--certificate-oidc-issuer", signer["issuer"]]
        policy = {"identity_policy": "exact", "identity": signer["identity"], "issuer": signer["issuer"]}
    else:  # no expected publisher: report whether ANY keyless signature verifies
        ident = ["--certificate-identity-regexp", ".*", "--certificate-oidc-issuer-regexp", ".*"]
        policy = {"identity_policy": "any"}
    for key, argv, fname in (
        ("signature", ["cosign", "verify", *ident, "-o", "json", index_ref], "signature-verification.json"),
        ("sbom_attestation", ["cosign", "verify-attestation", "--type", "spdxjson", *ident, index_ref], "attestation-verification.json"),
    ):
        rc, so, se = run_tool(argv, ctx["env"], ctx["run_dir"], timeout=300)
        status = m.classify_cosign(rc, se)
        entry = {"status": status, **policy}
        if role == "upstream" and status == "verified":
            entry["identity_match"] = "not_applicable"
        write_json(
            raw / fname,
            {
                "argv": argv,
                "exit_code": rc,
                "status": status,
                "stderr_tail": tail(se, 1500),
                "verified_payloads": len(so.splitlines()) if rc == 0 else 0,
            },
        )
        if status == "error":
            err(key, se)
            sc["status"] = "failed"
        sc[key] = entry
    return sc


def read_attestations(ctx, repo, index_ref, plat, raw, sc, err):
    """In-index (buildx) attestations for this platform: listed, not verified."""
    env, cwd = ctx["env"], ctx["run_dir"]
    rc, so, se = run_tool(["crane", "manifest", index_ref], env, cwd)
    try:
        if rc != 0:
            raise m.EvidenceError(f"crane manifest failed: {tail(se, 300)}")
        index_doc = json.loads(so)
        write_json(raw / "index-manifest.json", index_doc)
        atts = []
        for d in m.attestation_digests(index_doc, plat):
            rc, so2, se2 = run_tool(["crane", "manifest", f"{repo}@{d}"], env, cwd)
            if rc != 0:
                raise m.EvidenceError(f"attestation manifest {d}: {tail(se2, 200)}")
            atts.append(json.loads(so2))
        write_json(raw / "attestation-manifests.json", atts)
        types = m.predicate_types(atts)
        sc["in_index_attestations"] = {"status": "present_unverified" if types else "not_found", "predicate_types": types}
        sc["provenance"] = {"status": m.provenance_status(types), "predicate_types": [p for p in types if "slsa.dev/provenance" in p]}
    except (m.EvidenceError, ValueError) as e:
        err("attestations", str(e))
        sc["status"] = "failed"
        sc["in_index_attestations"] = blank("failed")
        sc["provenance"] = blank("failed")


def benchmark_image(ctx, t, variant, arch) -> dict:
    ref, reason = variant_ref(ctx["matrix"], t, variant)
    res = image_result(ctx["run_id"], t, variant, arch, ref)
    out = ctx["run_dir"] / "images" / f"{t['distro']}-{t['version']}" / arch / variant
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)

    def err(step, msg):
        res["errors"].append({"step": step, "message": tail(msg, 600)})

    def finish():
        res["status"] = res["status"] if res["status"] in ("unavailable", "unsupported") else overall_status(res)
        res["evidence"] = {
            "dir": str(out.relative_to(ctx["run_dir"])),
            "files": {p.name: sha256_file(p) for p in sorted(raw.iterdir()) if p.is_file()},
        }
        write_json(out / "result.json", res)
        return res

    if ref is None:
        set_all(res, "unavailable", reason)
        return finish()
    if arch not in t["arches"]:
        set_all(res, "unsupported", f"{arch} is not built for {t['distro']} {t['version']}")
        return finish()
    check_ref(ref)
    digests = resolve_digests(ctx, ref, arch, raw, res, err)
    if digests is None:
        return finish()
    index_digest, plat = digests
    repo, _ = split_ref(ref)
    plat_ref, index_ref = f"{repo}@{plat}", f"{repo}@{index_digest}"
    syft_doc = scan_syft(ctx, plat_ref, index_digest, plat, arch, raw, res, err)
    scan_grype(ctx, syft_doc is not None and res["image"]["status"] == "ok", raw, res, err)
    scan_trivy(ctx, plat_ref, plat, arch, raw, res, err)
    sc = verify_signatures(ctx, res["role"], index_ref, raw, err)
    read_attestations(ctx, repo, index_ref, plat, raw, sc, err)
    res["supply_chain"] = sc
    return finish()


# ------------------------------------------------------------------ commands
def git_info(root: Path) -> dict:
    def g(*args):
        p = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=False)
        return p.stdout.strip() if p.returncode == 0 else None

    return {
        "commit": g("rev-parse", "HEAD"),
        "branch": g("rev-parse", "--abbrev-ref", "HEAD"),
        "dirty": bool(g("status", "--porcelain", "--untracked-files=no")),
    }


def check_tools(matrix, env, cwd, allow_mismatch=False):
    pins = pinned_versions(ROOT, matrix)
    versions = tool_versions(env, cwd)
    mismatch = {t: (versions[t], pins[t]) for t in TOOLS if versions[t] != pins[t]}
    if mismatch and not allow_mismatch:
        raise BenchError(f"tool versions differ from the pinned ones: {mismatch} (use --allow-tool-mismatch to record anyway)")
    return {t: {"version": versions[t], "pinned": pins[t]} for t in TOOLS}, bool(mismatch)


def config_meta(matrix_path: Path, selection) -> dict:
    return {
        "matrix_sha256": sha256_file(matrix_path),
        "grype_policy_sha256": sha256_file(ROOT / "policies/grype.yaml"),
        "syft_config_sha256": "sha256:" + hashlib.sha256(SYFT_CONFIG.encode()).hexdigest(),
        "grype_raw_config_sha256": "sha256:" + hashlib.sha256(GRYPE_RAW_CONFIG.encode()).hexdigest(),
        "selection": selection,
    }


def ci_meta() -> dict | None:
    """GitHub Actions context, if any (read from the runner environment, not from inputs)."""
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return None
    e = os.environ
    return {
        "run_url": f"{e.get('GITHUB_SERVER_URL')}/{e.get('GITHUB_REPOSITORY')}/actions/runs/{e.get('GITHUB_RUN_ID')}",
        "run_attempt": e.get("GITHUB_RUN_ATTEMPT"),
        "workflow": e.get("GITHUB_WORKFLOW"),
        "event": e.get("GITHUB_EVENT_NAME"),
        "ref": e.get("GITHUB_REF"),
        "sha": e.get("GITHUB_SHA"),
    }


def cmd_run(args) -> int:
    matrix_path = Path(args.matrix)
    matrix = load_matrix(matrix_path)
    errs = validate_matrix(matrix, ROOT)
    if errs:
        raise BenchError("invalid matrix:\n  " + "\n  ".join(errs))
    targets = select_targets(matrix, args.distro, args.version)
    if args.version and len(targets) != len(set(args.version)):
        raise BenchError(f"unknown version(s) for {args.distro}: {args.version}")
    if not targets:
        raise BenchError(f"no matrix target matches distro={args.distro} version={args.version}")
    arches = list(ARCHES) if args.arch == "all" else [args.arch]
    variants = args.variant or list(VARIANTS)

    started = utcnow()
    run_id = args.run_id or started.strftime("%Y%m%dT%H%M%SZ")
    if not re.match(r"^[A-Za-z0-9._-]+$", run_id):
        raise BenchError("run id may only contain [A-Za-z0-9._-]")
    run_dir = Path(args.out) / run_id
    if run_dir.exists():
        raise BenchError(f"{run_dir} already exists")
    cfg = run_dir / "config"
    cfg.mkdir(parents=True)
    (cfg / "syft.yaml").write_text(SYFT_CONFIG)
    (cfg / "grype-raw.yaml").write_text(GRYPE_RAW_CONFIG)
    (cfg / "trivy.yaml").write_text(TRIVY_CONFIG)
    cache = Path(args.cache).expanduser()
    env = tool_env(cache)

    tools, mismatch = check_tools(matrix, env, run_dir, args.allow_tool_mismatch)

    print(f"==> preparing vulnerability databases ({'reuse' if args.reuse_db else 'update'})", flush=True)
    db_before = prepare_dbs(env, cache, run_dir, args.reuse_db)
    if args.expect_db:
        # CI shards scan with the DBs prepare-db downloaded once: any difference means this
        # shard would not be comparable with the others, so refuse to scan at all.
        expected = load_json(Path(args.expect_db))
        if db_before != expected.get("databases"):
            raise BenchError("scanner databases differ from the prepared snapshot; refusing to scan")
        if {t: v["version"] for t, v in tools.items()} != {t: v["version"] for t, v in expected.get("tools", {}).items()}:
            raise BenchError("tool versions differ from the ones that prepared the databases")
    meta = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "started_at": iso(started),
        "git": git_info(ROOT),
        "tools": tools,
        "tool_version_mismatch": mismatch,
        "databases": db_before,
        "config": config_meta(matrix_path, {"distro": args.distro, "version": args.version, "arch": args.arch, "variants": variants}),
    }
    if ci_meta():
        meta["ci"] = ci_meta()
    write_json(run_dir / "metadata.json", meta)

    ctx = {"matrix": matrix, "run_id": run_id, "run_dir": run_dir, "env": env, "cache": cache, "cfg": cfg, "started": started}
    by_key = {(t["distro"], str(t["version"])): t for t in targets}
    for d, v, arch, variant in expected_images(targets, arches, variants):
        print(f"==> {d} {v} {arch} {variant}", flush=True)
        r = benchmark_image(ctx, by_key[(d, v)], variant, arch)
        print(f"    {r['status']}" + "".join(f"\n    ! {e['step']}: {e['message'][:160]}" for e in r["errors"]), flush=True)

    db_after = db_snapshot(env, cache, run_dir)
    meta["databases_consistent"] = db_after == db_before
    meta["finished_at"] = iso(utcnow())
    write_json(run_dir / "metadata.json", meta)
    summary = report.build(run_dir, matrix)
    print(f"==> run {run_id}: {summary['run']['status']} -> {run_dir}")
    return {"complete": 0, "partial": 3}.get(summary["run"]["status"], 1)


# ------------------------------------------------------------------ CI: plan / prepare-db / merge / publish
HISTORY_KEEP = 52  # runs kept in history/runs.jsonl on the benchmark-data branch (one year of weekly runs)


def valid_matrix(path: Path) -> dict:
    matrix = load_matrix(path)
    errs = validate_matrix(matrix, ROOT)
    if errs:
        raise BenchError("invalid matrix:\n  " + "\n  ".join(errs))
    return matrix


def plan_selection(matrix, targets: str, version: str, arch: str):
    """Validate workflow inputs (untrusted strings) against the matrix; return (targets, arches)."""
    distros = sorted({t["distro"] for t in matrix["targets"]})
    if targets == "enabled":
        chosen = select_targets(matrix)
    elif targets == "all":
        chosen = list(matrix["targets"])
    elif targets in distros:
        chosen = select_targets(matrix, targets)
    else:
        raise BenchError(f"targets must be 'enabled', 'all' or one of {distros}")
    if version:
        if targets not in distros:
            raise BenchError("a version can only be selected together with a single distro")
        if not VERSION_RE.match(version):
            raise BenchError("invalid version")
        chosen = [t for t in chosen if str(t["version"]) == version]
        if not chosen:
            raise BenchError(f"{targets} {version} is not in the matrix")
    if arch not in (*ARCHES, "all"):
        raise BenchError(f"arch must be one of {(*ARCHES, 'all')}")
    if not chosen:
        raise BenchError("the selection is empty")
    return chosen, (list(ARCHES) if arch == "all" else [arch])


def cmd_plan(args) -> int:
    matrix = valid_matrix(Path(args.matrix))
    targets, arches = plan_selection(matrix, args.targets, args.version or "", args.arch)
    run_id = utcnow().strftime("%Y%m%dT%H%M%SZ")
    shards = []
    for d in sorted({t["distro"] for t in targets}):
        versions = [str(t["version"]) for t in targets if t["distro"] == d]
        for a in arches:
            shards.append({"id": f"{d}-{a}", "distro": d, "arch": a, "versions": " ".join(versions)})
    plan = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "selection": {"targets": args.targets, "version": args.version or None, "arch": args.arch},
        "shards": shards,
        "images": [dict(zip(("distro", "version", "arch", "variant"), k, strict=True)) for k in expected_images(targets, arches, VARIANTS)],
    }
    write_json(Path(args.plan_out), plan)
    print(json.dumps({"run_id": run_id, "shards": shards}, separators=(",", ":")))
    return 0


def cmd_prepare_db(args) -> int:
    matrix = valid_matrix(Path(args.matrix))
    cache = Path(args.cache).expanduser()
    env = tool_env(cache)
    work = cache / "tmp"
    tools, mismatch = check_tools(matrix, env, work)
    dbs = prepare_dbs(env, cache, work, reuse=False)
    write_json(Path(args.out_file), {"prepared_at": iso(utcnow()), "tools": tools, "tool_version_mismatch": mismatch, "databases": dbs})
    print(json.dumps(dbs, indent=2, sort_keys=True))
    return 0


def missing_result(matrix, run_id, key, reason) -> dict:
    d, v, arch, variant = key
    t = find_target(matrix, d, v) or {"distro": d, "version": v, "arches": []}
    ref = variant_ref(matrix, t, variant)[0] if "standard" in t else None
    res = image_result(run_id, t, variant, arch, ref)
    set_all(res, "failed", reason)
    res["errors"].append({"step": "merge", "message": reason})
    return res


def cmd_merge(args) -> int:
    """Combine shard run directories. Every planned image ends up with a result: a shard that
    failed, timed out or was cancelled turns its images into explicit 'failed' results."""
    matrix = valid_matrix(Path(args.matrix))
    plan = load_json(Path(args.plan))
    prepared = load_json(Path(args.prepared))
    run_id = plan["run_id"]
    if not re.match(r"^[A-Za-z0-9._-]+$", run_id):
        raise BenchError("invalid run id in plan")
    run_dir = Path(args.out) / run_id
    if run_dir.exists():
        raise BenchError(f"{run_dir} already exists")
    expected = [(i["distro"], i["version"], i["arch"], i["variant"]) for i in plan["images"]]
    want = set(expected)
    shards_dir = Path(args.shards_dir)
    notes, got, shard_meta = [], {}, []

    # download-artifact extracts a lone matching artifact straight into shards_dir and several into one
    # sub-directory each, so a shard's run dir (<run_id>-<shard id>) sits at depth 1 or 2
    run_dirs = sorted({p.parent for pat in ("*/metadata.json", "*/*/metadata.json") for p in shards_dir.glob(pat)})
    for d in run_dirs:
        try:
            shard_meta.append((d, load_json(d / "metadata.json")))
        except m.EvidenceError as e:
            notes.append(f"unreadable shard metadata {d.name}: {e}")
    for rp in sorted(rp for d in run_dirs for rp in d.glob("images/*/*/*/result.json")):
        try:
            r = load_json(rp)
            key = (r["distro"], r["version"], r["arch"], r["variant"])
        except (m.EvidenceError, KeyError, TypeError) as e:
            notes.append(f"unreadable result {rp.relative_to(shards_dir)}: {e}")
            continue
        rel = rp.parent.relative_to(rp.parents[4])  # images/<d>-<v>/<arch>/<variant>
        if key not in want or rel != Path("images", f"{key[0]}-{key[1]}", key[2], key[3]):
            notes.append(f"ignored unexpected result {rp.relative_to(shards_dir)}")
            continue
        if key in got:
            notes.append(f"ignored duplicate result for {' '.join(key)}")
            continue
        got[key] = rp.parent

    shard_ids = {s["id"] for s in plan["shards"]}
    reported = {d.name.removeprefix(f"{run_id}-") for d, _ in shard_meta}  # run dirs are named <run_id>-<shard id>
    for key in expected:
        dest = run_dir / "images" / f"{key[0]}-{key[1]}" / key[2] / key[3]
        if key in got:
            shutil.copytree(got[key], dest)
            continue
        shard = f"{key[0]}-{key[2]}"
        why = "shard reported no result" if shard in reported else "shard produced no output (job failed, timed out or was cancelled)"
        res = missing_result(matrix, run_id, key, f"{why}: {shard}")
        res["evidence"] = {"dir": str(dest.relative_to(run_dir)), "files": {}}
        write_json(dest / "result.json", res)

    dbs = prepared["databases"]
    consistent = bool(shard_meta) and all(sm.get("databases") == dbs and sm.get("databases_consistent") is True for _, sm in shard_meta)
    tool_versions_seen = {json.dumps({t: v["version"] for t, v in sm.get("tools", {}).items()}, sort_keys=True) for _, sm in shard_meta}
    mismatch = (
        prepared.get("tool_version_mismatch", False)
        or len(tool_versions_seen) > 1
        or any(sm.get("tool_version_mismatch") for _, sm in shard_meta)
    )
    starts = sorted(sm["started_at"] for _, sm in shard_meta if sm.get("started_at"))
    meta = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "started_at": starts[0] if starts else prepared.get("prepared_at"),
        "finished_at": iso(utcnow()),
        "git": git_info(ROOT),
        "tools": prepared["tools"],
        "tool_version_mismatch": bool(mismatch),
        "databases": dbs,
        "databases_consistent": consistent,
        "config": config_meta(Path(args.matrix), {**plan["selection"], "variants": list(VARIANTS)}),
        "shards": [{"id": s["id"], "status": "reported" if s["id"] in reported else "missing"} for s in plan["shards"]],
        "merge_notes": notes,
    }
    if ci_meta():
        meta["ci"] = ci_meta()
    unknown = reported - shard_ids
    if unknown:
        meta["merge_notes"].append(f"unplanned shard output ignored: {sorted(unknown)}")
    write_json(run_dir / "metadata.json", meta)
    summary = report.build(run_dir, matrix)
    print(f"==> run {run_id}: {summary['run']['status']} -> {run_dir}")
    return {"complete": 0, "partial": 3}.get(summary["run"]["status"], 1)


def history_row(doc) -> dict:
    run = doc["run"]
    return {
        "run_id": run["run_id"],
        "status": run["status"],
        "started_at": run["started_at"],
        "finished_at": run["finished_at"],
        "commit": run["git"].get("commit"),
        "tools": {t: v["version"] for t, v in sorted(run["tools"].items())},
        "databases": {
            "grype_built": run["databases"]["grype"].get("built"),
            "grype_db_sha256": run["databases"]["grype"].get("db_sha256"),
            "trivy_updated_at": run["databases"]["trivy"].get("updated_at"),
            "trivy_db_sha256": run["databases"]["trivy"].get("db_sha256"),
        },
        "images": [{name: get(r) for name, get in report.CSV_COLUMNS if name != "run_id"} for r in doc["images"]],
    }


def cmd_publish(args) -> int:
    """Copy a run into the benchmark-data checkout. Only a complete, schema-valid run that is
    newer than the published one is accepted; anything else leaves the data untouched."""
    if args.keep < 1:
        raise BenchError("--keep must be at least 1")
    run_dir = Path(args.run_dir)
    doc = load_json(run_dir / "latest.json")
    errs = report.validate(doc)
    if errs:
        raise BenchError("refusing to publish a run that fails schema validation:\n  " + "\n  ".join(errs[:10]))
    run = doc["run"]
    if run["status"] != "complete" or not run["databases_consistent"]:
        raise BenchError(f"refusing to publish a {run['status']} run")
    sel = run["config"].get("selection") or {}
    if not args.allow_narrow_selection and (sel.get("targets") not in ("enabled", "all") or sel.get("arch") != "all"):
        # 'latest' must stay comparable week to week: a one-distro manual run would replace it
        raise BenchError(f"refusing to publish a narrow selection {sel} (only targets=enabled|all with arch=all)")
    data = Path(args.data_dir)
    current = data / "latest" / "latest.json"
    if current.is_file():
        cur = load_json(current)["run"]
        if (cur["started_at"], cur["run_id"]) >= (run["started_at"], run["run_id"]):
            print(f"published run {cur['run_id']} is not older than {run['run_id']}; nothing to do")
            return 0
    (data / "latest").mkdir(parents=True, exist_ok=True)
    for name in ("latest.json", "latest.csv", "summary.md", "metadata.json"):
        shutil.copyfile(run_dir / name, data / "latest" / name)
    hist = data / "history" / "runs.jsonl"
    rows = []
    if hist.is_file():
        for n, line in enumerate(hist.read_text().splitlines(), 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except ValueError as e:
                    raise BenchError(f"{hist}:{n} is not valid JSON; fix the history before publishing") from e
    rows = [r for r in rows if r.get("run_id") != run["run_id"]] + [history_row(doc)]
    rows = sorted(rows, key=lambda r: (r["started_at"], r["run_id"]))[-args.keep :]
    hist.parent.mkdir(parents=True, exist_ok=True)
    hist.write_text("".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in rows))
    print(f"published {run['run_id']}; history holds {len(rows)} run(s)")
    return 0


# ------------------------------------------------------------------ reporting: charts / site
REPO_URL_RE = re.compile(r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SITE_FILES = ("index.html", "app.js", "style.css", "favicon.svg")


def load_history(path: Path) -> list[dict]:
    rows = []
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError as e:
            raise BenchError(f"{path.name}:{n} is not valid JSON") from e
        if not isinstance(row, dict) or not isinstance(row.get("images"), list) or not row.get("run_id") or not row.get("started_at"):
            raise BenchError(f"{path.name}:{n} is not a benchmark history row")
        # the data branch is outside main's review: these fields become chart file names
        for r in row["images"]:
            if not (
                isinstance(r, dict)
                and NAME_RE.match(str(r.get("distro", "")))
                and VERSION_RE.match(str(r.get("version", "")))
                and r.get("arch") in ARCHES
                and r.get("variant") in VARIANTS
            ):
                raise BenchError(f"{path.name}:{n} has an image without a valid distro/version/arch/variant")
        rows.append(row)
    return sorted(rows, key=lambda r: (r["started_at"], r["run_id"]))


def load_valid_latest(path: Path) -> dict:
    doc = load_json(path)
    errs = report.validate(doc)
    if errs:
        raise BenchError(f"{path} fails schema validation: " + "; ".join(errs[:5]))
    return doc


def chart_history(latest: Path | None, history: Path | None) -> list[dict]:
    rows = load_history(history) if history and history.is_file() else []
    if latest:
        doc = load_valid_latest(latest)
        if doc["run"]["run_id"] not in {r["run_id"] for r in rows}:
            rows = sorted([*rows, history_row(doc)], key=lambda r: (r["started_at"], r["run_id"]))
    return rows


def cmd_charts(args) -> int:
    rows = chart_history(Path(args.latest) if args.latest else None, Path(args.history) if args.history else None)
    if not rows:
        raise BenchError("nothing to chart: give --latest and/or --history")
    files = charts.build(rows, Path(args.out))
    print(f"{len(files)} files -> {args.out}")
    return 0


def cmd_site(args) -> int:
    """Static dashboard: site/ assets + data/ (only validated data) + charts/. Invalid or missing
    data is never rendered as numbers: the page shows an 'invalid' or 'empty' state instead."""
    if args.repo_url and not REPO_URL_RE.match(args.repo_url):
        raise BenchError("--repo-url must look like https://github.com/<owner>/<repo>")
    out, data = Path(args.out), Path(args.data_dir)
    if out.exists() and any(out.iterdir()):
        raise BenchError(f"{out} is not empty")
    out.mkdir(parents=True, exist_ok=True)
    for name in SITE_FILES:
        shutil.copyfile(ROOT / "site" / name, out / name)
    (out / ".nojekyll").write_text("")
    repo = args.repo_url or "https://github.com/iamenr0s/docker-hardened-images"
    index = {
        "schema_version": 1,
        "state": "empty",
        "errors": [],
        "preview": args.preview or None,
        "links": {
            "repository": repo,
            "methodology": f"{repo}/blob/main/docs/METHODOLOGY.md",
            "operations": f"{repo}/blob/main/docs/BENCHMARKS.md",
            "workflow": f"{repo}/actions/workflows/benchmark.yml",
        },
        "latest_run_id": None,
        "runs": 0,
        "charts": [],
        "files": [],
    }
    latest, hist = data / "latest" / "latest.json", data / "history" / "runs.jsonl"
    if latest.is_file() or hist.is_file():
        try:
            rows = chart_history(latest if latest.is_file() else None, hist)
            if not rows:
                raise BenchError("history is empty")
        except (BenchError, m.EvidenceError) as e:
            index.update(state="invalid", errors=[str(e)[:500]])
        else:
            (out / "data").mkdir()
            if latest.is_file():
                for name in ("latest.json", "latest.csv", "metadata.json", "summary.md"):
                    if (data / "latest" / name).is_file():
                        shutil.copyfile(data / "latest" / name, out / "data" / name)
            (out / "data" / "history.jsonl").write_text("".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in rows))
            index.update(
                state="ok",
                files=sorted(f.name for f in (out / "data").iterdir()),
                latest_run_id=rows[-1]["run_id"],
                runs=len(rows),
                charts=charts.build(rows, out / "charts"),
            )
    write_json(out / "data" / "index.json", index)
    print(f"site ({index['state']}, {index['runs']} run(s)) -> {out}")
    return 0 if index["state"] != "invalid" else 1


def cmd_check_refs(args) -> int:
    matrix = load_matrix(Path(args.matrix))
    env = tool_env(Path(args.cache).expanduser())
    bad = 0
    for t in matrix["targets"]:
        for variant in VARIANTS:
            ref, reason = variant_ref(matrix, t, variant)
            for arch in [args.arch] if args.arch != "all" else ARCHES:
                if ref is None:
                    print(f"{t['distro']:<12}{t['version']:<7}{arch:<6}{variant:<18} n/a  {reason}")
                    continue
                check_ref(ref)
                rc, so, se = run_tool(["crane", "digest", "--platform", f"linux/{arch}", ref], env, None)
                ok = rc == 0 and DIGEST_RE.match(so.strip())
                verdict = "ok   " + so.strip() if ok else "FAIL " + classify_registry_error(rc, se)
                bad += 0 if ok else 1
                print(f"{t['distro']:<12}{t['version']:<7}{arch:<6}{variant:<18} {verdict}  {ref}")
    return 1 if bad else 0


def latest_run(out: Path) -> Path:
    runs = sorted(p for p in out.iterdir() if p.is_dir() and (p / "metadata.json").is_file()) if out.is_dir() else []
    if not runs:
        raise BenchError(f"no benchmark runs under {out}")
    return runs[-1]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matrix", default=str(HERE / "matrix.yaml"))
    ap.add_argument("--out", default=os.environ.get("BENCH_OUT") or str(HERE / "results"))
    ap.add_argument("--cache", default=os.environ.get("BENCH_CACHE") or "~/.cache/dhi-benchmark")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate-matrix")
    p = sub.add_parser("check-refs")
    p.add_argument("--arch", choices=[*ARCHES, "all"], default="amd64")
    p = sub.add_parser("run")
    p.add_argument("--distro")
    p.add_argument("--version", action="append", help="repeatable; requires --distro")
    p.add_argument("--arch", choices=[*ARCHES, "all"], default="amd64")
    p.add_argument("--variant", action="append", choices=VARIANTS)
    p.add_argument("--run-id")
    p.add_argument("--reuse-db", action="store_true", help="scan with the cached DBs instead of updating them")
    p.add_argument("--allow-tool-mismatch", action="store_true")
    p.add_argument("--expect-db", help="prepare-db output; refuse to scan unless the cached DBs match it")
    p = sub.add_parser("plan")
    p.add_argument("--targets", default="enabled", help="enabled | all | <distro>")
    p.add_argument("--version", default="")
    p.add_argument("--arch", default="all")
    p.add_argument("--plan-out", required=True)
    p = sub.add_parser("prepare-db")
    p.add_argument("--out-file", required=True)
    p = sub.add_parser("merge")
    p.add_argument("--plan", required=True)
    p.add_argument("--prepared", required=True)
    p.add_argument("--shards-dir", required=True)
    p = sub.add_parser("publish")
    p.add_argument("--run-dir", required=True)
    p.add_argument("--data-dir", required=True)
    p.add_argument("--keep", type=int, default=HISTORY_KEEP)
    p.add_argument("--allow-narrow-selection", action="store_true", help="local previews only")
    p = sub.add_parser("charts")
    p.add_argument("--latest", help="a latest.json (schema-validated)")
    p.add_argument("--history", help="a history runs.jsonl")
    p.add_argument("--out", required=True)
    p = sub.add_parser("site")
    p.add_argument("--data-dir", required=True, help="benchmark-data checkout (latest/, history/)")
    p.add_argument("--out", required=True)
    p.add_argument("--repo-url")
    p.add_argument("--preview", help="banner text: marks the build as a development preview")
    p = sub.add_parser("report")
    p.add_argument("run_dir", nargs="?")
    p = sub.add_parser("validate")
    p.add_argument("path", nargs="?")
    args = ap.parse_args(argv)

    try:
        if args.cmd == "validate-matrix":
            errs = validate_matrix(load_matrix(Path(args.matrix)), ROOT)
            print("\n".join(errs) or "matrix ok")
            return 1 if errs else 0
        if args.cmd == "check-refs":
            return cmd_check_refs(args)
        if args.cmd == "run":
            if args.version and not args.distro:
                raise BenchError("--version requires --distro")
            return cmd_run(args)
        cmds = {
            "plan": cmd_plan,
            "prepare-db": cmd_prepare_db,
            "merge": cmd_merge,
            "publish": cmd_publish,
            "charts": cmd_charts,
            "site": cmd_site,
        }
        if args.cmd in cmds:
            return cmds[args.cmd](args)
        if args.cmd == "report":
            run_dir = Path(args.run_dir) if args.run_dir else latest_run(Path(args.out))
            s = report.build(run_dir, load_matrix(Path(args.matrix)))
            print(f"{run_dir}: {s['run']['status']}")
            return 0
        if args.cmd == "validate":
            path = Path(args.path) if args.path else latest_run(Path(args.out)) / "latest.json"
            errs = report.validate(load_json(path))
            print("\n".join(errs) or f"{path}: valid")
            return 1 if errs else 0
    except (BenchError, m.EvidenceError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
