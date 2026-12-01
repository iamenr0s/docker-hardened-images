"""Pure normalisation of raw benchmark evidence (syft, grype, trivy, cosign, registry).

No I/O and no subprocesses here: every function takes already-parsed JSON (or text)
and returns plain data, so it can be unit-tested against synthetic fixtures. All input
is untrusted (it comes from registries and from scanners reading untrusted images):
shapes are checked and malformed evidence raises EvidenceError instead of being
silently counted as zero.
"""

from __future__ import annotations

import base64
import binascii
import json
import re

SEVERITIES = ("critical", "high", "medium", "low", "negligible", "unknown")
FIX_STATES = ("fixed", "not_fixed", "wont_fix", "unknown")

# syft emits Go's os.FileMode as an integer whose decimal digits are the octal value
# (e.g. 40000755 for a setuid 0755 file). Go's setuid/setgid bits are NOT Unix 04000/02000.
GO_MODE_SETUID = 0o40000000
GO_MODE_SETGID = 0o20000000

FILE_TYPES = ("RegularFile", "HardLink")
BIN_DIRS = ("/bin", "/usr/bin", "/sbin", "/usr/sbin", "/usr/local/bin", "/usr/local/sbin")
SHELLS = ("sh", "bash", "dash", "ash", "zsh", "ksh", "busybox")
PACKAGE_MANAGERS = ("apt", "apt-get", "dpkg", "dnf", "dnf-3", "dnf5", "microdnf", "yum", "rpm", "apk", "tdnf", "zypper")
NETWORK_TOOLS = ("curl", "wget", "nc", "netcat", "ncat", "telnet", "socat", "ftp", "tftp")
PACKAGE_DBS = (
    "/var/lib/dpkg/status",
    "/var/lib/rpm/rpmdb.sqlite",
    "/var/lib/rpm/Packages",
    "/usr/lib/sysimage/rpm/rpmdb.sqlite",
    "/lib/apk/db/installed",
)
OS_PACKAGE_TYPES = {"deb", "rpm", "apk", "alpm", "portage"}

_GRYPE_FIX = {"fixed": "fixed", "not-fixed": "not_fixed", "wont-fix": "wont_fix", "unknown": "unknown", "": "unknown"}
_TRIVY_STATUS = {
    "fixed": "fixed",
    "affected": "not_fixed",
    "fix_deferred": "not_fixed",
    "will_not_fix": "wont_fix",
    "end_of_life": "wont_fix",
    "under_investigation": "unknown",
    "unknown": "unknown",
}
# when duplicate findings disagree, keep the most informative fix state
_FIX_PRIORITY = {"fixed": 3, "wont_fix": 2, "not_fixed": 1, "unknown": 0}
_SEV_RANK = {s: i for i, s in enumerate(reversed(SEVERITIES))}  # critical highest


class EvidenceError(ValueError):
    """Raw evidence is missing or does not have the expected shape."""


def _req(obj, key, typ, where):
    if not isinstance(obj, dict) or key not in obj or not isinstance(obj[key], typ):
        raise EvidenceError(f"{where}: expected '{key}' of type {getattr(typ, '__name__', typ)}")
    return obj[key]


def _str(value) -> str:
    return value if isinstance(value, str) else ""


# --------------------------------------------------------------------- arithmetic
def reduction(baseline, candidate):
    """((baseline - candidate) / baseline) * 100, rounded to 2 dp.

    None when either side is unavailable (None) or the baseline is zero; negative
    values (candidate worse than baseline) are preserved, never clamped.
    """
    for v in (baseline, candidate):
        if v is None:
            return None
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError(f"reduction() needs numbers, got {v!r}")
    if baseline == 0:
        return None
    return round((baseline - candidate) / baseline * 100, 2)


def go_mode(value) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise EvidenceError(f"file mode is not a non-negative integer: {value!r}")
    text = str(value)
    if any(c not in "01234567" for c in text):
        raise EvidenceError(f"file mode is not octal-encoded: {value!r}")
    return int(text, 8)


# --------------------------------------------------------------------- filesystem
def file_index(syft: dict) -> dict:
    """path -> {type, link, mode} from syft's file-metadata cataloger output."""
    files = _req(syft, "files", list, "syft")
    index = {}
    for f in files:
        if not isinstance(f, dict):
            raise EvidenceError("syft: file entry is not an object")
        path = _str((f.get("location") or {}).get("path"))
        meta = f.get("metadata")
        if not path.startswith("/") or not isinstance(meta, dict):
            continue  # entries without metadata (e.g. content-only) carry no mode info
        index[path] = {
            "type": _str(meta.get("type")),
            "link": _str(meta.get("linkDestination")),
            "mode": go_mode(meta.get("mode", 0)),
        }
    if not index:
        raise EvidenceError("syft: no file metadata (was file.metadata.selection=all set?)")
    return index


def resolve(path: str, index: dict, max_links: int = 40):
    """Resolve `path` inside the image's own root using only the syft file index.

    Mirrors kernel path walking under chroot: '..' never climbs above '/', absolute
    symlink targets restart at the image root, and loops are cut after `max_links`.
    Nothing on the host filesystem is touched. Returns the final path or None.
    """
    parts = [p for p in path.split("/") if p not in ("", ".")]
    done: list[str] = []
    links = 0
    while parts:
        name = parts.pop(0)
        if name == "..":
            if done:
                done.pop()
            continue
        cand = "/" + "/".join(done + [name])
        entry = index.get(cand)
        if entry is None:
            if not parts:
                return None
            done.append(name)  # implicit directory (tar layers need not list every dir)
            continue
        if entry["type"] == "SymbolicLink":
            links += 1
            if links > max_links:
                return None
            target = entry["link"]
            if target.startswith("/"):
                done = []
            parts = [p for p in target.split("/") if p not in ("", ".")] + parts
            continue
        done.append(name)
    return "/" + "/".join(done)


def _is_file(path, index) -> bool:
    final = resolve(path, index)
    return final is not None and index.get(final, {}).get("type") in FILE_TYPES


def present_executables(names, index) -> list[str]:
    return sorted(n for n in set(names) if any(_is_file(f"{d}/{n}", index) for d in BIN_DIRS))


def file_contents(syft: dict, path: str):
    for f in syft.get("files") or []:
        if isinstance(f, dict) and (f.get("location") or {}).get("path") == path and isinstance(f.get("contents"), str):
            try:
                return base64.b64decode(f["contents"], validate=True).decode("utf-8", "replace")
            except (binascii.Error, ValueError) as e:
                raise EvidenceError(f"syft: undecodable contents for {path}") from e
    return None


def redact_contents(syft: dict) -> dict:
    """Drop captured file contents (/etc/shadow, /etc/passwd) before archiving evidence."""
    for f in syft.get("files") or []:
        if isinstance(f, dict) and "contents" in f:
            f["contents"] = "REDACTED-BY-BENCHMARK"
    return syft


def root_locked(shadow_text):
    """True if root's password field is locked ('!' or '*' prefix); None if unknown."""
    if shadow_text is None:
        return None
    for line in shadow_text.splitlines():
        fields = line.split(":")
        if fields[0] == "root" and len(fields) > 1:
            return fields[1].startswith(("!", "*"))
    return None


def runs_as_root(user, passwd_text):
    """Effective default user is root? None when a user name cannot be resolved."""
    u = (user or "").split(":")[0]
    if u == "":
        return True  # OCI default user is root
    if u.isdigit():
        return int(u) == 0
    for line in (passwd_text or "").splitlines():
        fields = line.split(":")
        if fields[0] == u and len(fields) > 2 and fields[2].isdigit():
            return int(fields[2]) == 0
    return True if u == "root" else None


def hardening(syft: dict, default_user):
    index = file_index(syft)
    setuid, setgid = [], []
    for path, e in index.items():
        if e["type"] in FILE_TYPES:
            if e["mode"] & GO_MODE_SETUID:
                setuid.append(path)
            if e["mode"] & GO_MODE_SETGID:
                setgid.append(path)
    shadow = file_contents(syft, "/etc/shadow")
    passwd = file_contents(syft, "/etc/passwd")
    return {
        "status": "ok",
        "default_user": default_user or "",
        "runs_as_root": runs_as_root(default_user, passwd),
        "shells": present_executables(SHELLS, index),
        "package_managers": present_executables(PACKAGE_MANAGERS, index),
        "network_tools": present_executables(NETWORK_TOOLS, index),
        "setuid_count": len(setuid),
        "setgid_count": len(setgid),
        "setuid_paths": sorted(setuid),
        "setgid_paths": sorted(setgid),
        "package_metadata_present": any(_is_file(p, index) for p in PACKAGE_DBS),
        "root_locked": root_locked(shadow),
    }


# --------------------------------------------------------------------- image + packages
def _b64json(value, where):
    try:
        return json.loads(base64.b64decode(value, validate=True))
    except (binascii.Error, ValueError, TypeError) as e:
        raise EvidenceError(f"{where}: not base64-encoded JSON") from e


def image_metadata(syft: dict):
    src = _req(syft, "source", dict, "syft")
    meta = _req(src, "metadata", dict, "syft.source")
    manifest = _b64json(_req(meta, "manifest", str, "syft.source.metadata"), "manifest")
    config = _b64json(_req(meta, "config", str, "syft.source.metadata"), "config")
    layers = _req(manifest, "layers", list, "manifest")
    if any(not isinstance(lyr, dict) or not isinstance(lyr.get("size"), int) for lyr in layers):
        raise EvidenceError("manifest: layer without integer size")
    distro = syft.get("distro") if isinstance(syft.get("distro"), dict) else {}
    user = _str((config.get("config") or {}).get("User"))
    return {
        "platform_digest": _str(meta.get("manifestDigest")),
        "media_type": _str(manifest.get("mediaType") or meta.get("mediaType")),
        "os": _str(config.get("os")),
        "architecture": _str(config.get("architecture")),
        "distro_id": _str(distro.get("id")),
        "distro_version": _str(distro.get("versionID")),
        "compressed_size_bytes": sum(lyr["size"] for lyr in layers),
        "uncompressed_size_bytes": meta.get("imageSize") if isinstance(meta.get("imageSize"), int) else None,
        "layer_count": len(layers),
        "default_user": user,
        "created": _str(config.get("created")) or None,
    }


def packages(syft: dict):
    arts = _req(syft, "artifacts", list, "syft")
    uniq = set()
    for a in arts:
        if not isinstance(a, dict):
            raise EvidenceError("syft: artifact is not an object")
        uniq.add((_str(a.get("type")), _str(a.get("name")), _str(a.get("version"))))
    by_type: dict[str, int] = {}
    for t, _, _ in uniq:
        by_type[t] = by_type.get(t, 0) + 1
    os_count = sum(n for t, n in by_type.items() if t in OS_PACKAGE_TYPES)
    return {
        "status": "ok",
        "total": len(uniq),
        "os": os_count,
        "application": len(uniq) - os_count,
        "raw_artifacts": len(arts),
        "by_type": dict(sorted(by_type.items())),
    }


# --------------------------------------------------------------------- vulnerabilities
def _severity(value) -> str:
    s = _str(value).lower()
    return s if s in SEVERITIES else "unknown"


def grype_findings(doc: dict, key: str = "matches"):
    matches = _req(doc, key, list, "grype") if key == "matches" else (doc.get(key) or [])
    out = []
    for m in matches:
        if not isinstance(m, dict) or not isinstance(m.get("vulnerability"), dict) or not isinstance(m.get("artifact"), dict):
            raise EvidenceError("grype: malformed match")
        v, a = m["vulnerability"], m["artifact"]
        if not _str(v.get("id")):
            raise EvidenceError("grype: match without vulnerability id")
        fix = v.get("fix") if isinstance(v.get("fix"), dict) else {}
        related = [_str(r.get("id")) for r in (m.get("relatedVulnerabilities") or []) if isinstance(r, dict)]
        out.append(
            {
                "id": v["id"],
                "aliases": sorted({r for r in (v["id"], *related) if r.startswith("CVE-")}),  # a CVE id is its own alias (as for trivy)
                "package": _str(a.get("name")),
                "installed": _str(a.get("version")),
                "type": _str(a.get("type")),
                "severity": _severity(v.get("severity")),
                "fix_state": _GRYPE_FIX.get(_str(fix.get("state")), "unknown"),
                "fixed_versions": sorted({x for x in fix.get("versions") or [] if isinstance(x, str)}),
            }
        )
    return out


def trivy_findings(doc: dict):
    if not isinstance(doc, dict) or doc.get("SchemaVersion") != 2:
        raise EvidenceError("trivy: not a SchemaVersion 2 report")
    results = doc.get("Results") or []
    if not isinstance(results, list):
        raise EvidenceError("trivy: Results is not a list")
    out = []
    for r in results:
        if not isinstance(r, dict):
            raise EvidenceError("trivy: malformed result")
        for v in r.get("Vulnerabilities") or []:
            if not isinstance(v, dict) or not _str(v.get("VulnerabilityID")):
                raise EvidenceError("trivy: malformed vulnerability")
            status = _str(v.get("Status"))
            fixed = [x.strip() for x in _str(v.get("FixedVersion")).split(",") if x.strip()]
            if status:
                fix_state = _TRIVY_STATUS.get(status, "unknown")
            else:  # older reports omit Status: a fixed version is the only signal
                fix_state = "fixed" if fixed else "unknown"
            vid = v["VulnerabilityID"]
            out.append(
                {
                    "id": vid,
                    "aliases": [vid] if vid.startswith("CVE-") else [],
                    "package": _str(v.get("PkgName")),
                    "installed": _str(v.get("InstalledVersion")),
                    "type": _str(r.get("Type")),
                    "severity": _severity(v.get("Severity")),
                    "fix_state": fix_state,
                    "fixed_versions": sorted(set(fixed)),
                }
            )
    return out


def trivy_os_coverage(doc: dict):
    """(scanned, reason). trivy exits 0 with an empty Results list for OS families it does
    not support (e.g. Fedora: "WARN Unsupported os"), which must not be read as zero findings.
    A scanned OS always yields an 'os-pkgs' result, even with no vulnerabilities."""
    os_ = (doc.get("Metadata") or {}).get("OS") if isinstance(doc, dict) else None
    if not isinstance(os_, dict) or not _str(os_.get("Family")):
        return False, "trivy detected no operating system"
    if not any(isinstance(r, dict) and r.get("Class") == "os-pkgs" for r in doc.get("Results") or []):
        return False, f"trivy does not scan OS family {os_['Family']!r} (no os-pkgs result)"
    return True, None


def grype_os_coverage(doc: dict):
    """(scanned, reason). Without a detected distro grype cannot match OS packages."""
    distro = doc.get("distro") if isinstance(doc, dict) else None
    if not isinstance(distro, dict) or not _str(distro.get("name")):
        return False, "grype could not identify the distro"
    return True, None


def dedupe(findings):
    """One finding per (vulnerability id, package, installed version)."""
    merged: dict[tuple, dict] = {}
    for f in findings:
        key = (f["id"], f["package"], f["installed"])
        cur = merged.get(key)
        if cur is None:
            merged[key] = dict(f)
            continue
        if cur["severity"] == "unknown" or (f["severity"] != "unknown" and _SEV_RANK[f["severity"]] > _SEV_RANK[cur["severity"]]):
            cur["severity"] = f["severity"]
        if _FIX_PRIORITY[f["fix_state"]] > _FIX_PRIORITY[cur["fix_state"]]:
            cur["fix_state"] = f["fix_state"]
        cur["fixed_versions"] = sorted(set(cur["fixed_versions"]) | set(f["fixed_versions"]))
        cur["aliases"] = sorted(set(cur["aliases"]) | set(f["aliases"]))
    return [merged[k] for k in sorted(merged)]


def summarize(findings):
    items = dedupe(findings)
    ids = set()
    for f in items:
        ids.update(f["aliases"] or [f["id"]])
    sev = dict.fromkeys(SEVERITIES, 0)
    fix = dict.fromkeys(FIX_STATES, 0)
    for f in items:
        sev[f["severity"]] += 1
        fix[f["fix_state"]] += 1
    return {
        "status": "ok",
        "findings": len(items),
        "unique_ids": len(ids),
        "severity": sev,
        "fix_state": fix,
        "fixable": fix["fixed"],
        "affected_packages": len({(f["package"], f["installed"]) for f in items}),
        "items": items,
    }


# --------------------------------------------------------------------- supply chain
def classify_cosign(rc: int, stderr: str) -> str:
    """verified | failed (evidence exists but does not verify) | not_found | error."""
    if rc == 0:
        return "verified"
    s = (stderr or "").lower()
    if "expected san" in s or "expected oidc issuer" in s or "none of the expected identities" in s:
        return "failed"
    if "no signatures found" in s or "no matching attestations" in s or "no matching signatures" in s:
        return "not_found"
    return "error"


def attestation_digests(index_manifest, platform_digest):
    """Digests of in-index (buildkit) attestation manifests that describe one platform."""
    if not isinstance(index_manifest, dict) or not isinstance(index_manifest.get("manifests"), list):
        return []  # single-manifest image: no index, no in-index attestations
    out = []
    for m in index_manifest["manifests"]:
        ann = (m.get("annotations") if isinstance(m, dict) else None) or {}
        if (
            ann.get("vnd.docker.reference.type") == "attestation-manifest"
            and ann.get("vnd.docker.reference.digest") == platform_digest
            and isinstance(m.get("digest"), str)
            and re.fullmatch(r"sha256:[0-9a-f]{64}", m["digest"])  # registry data, passed on to crane
        ):
            out.append(m["digest"])
    return sorted(out)


def predicate_types(attestation_manifests):
    """Predicate types declared by attestation manifests (presence only, not verified)."""
    types = set()
    for att in attestation_manifests:
        for layer in (att or {}).get("layers") or []:
            pt = ((layer or {}).get("annotations") or {}).get("in-toto.io/predicate-type")
            if isinstance(pt, str) and pt:
                types.add(pt)
    return sorted(types)


def provenance_status(types):
    if any(p.startswith("https://slsa.dev/provenance/") for p in types):
        return "present_unverified"
    return "not_found"
