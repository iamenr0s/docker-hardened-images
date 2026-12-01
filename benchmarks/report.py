"""Aggregate per-image results into latest.json, latest.csv and summary.md.

Pure file-in/file-out; deterministic for a given run directory (sorted inputs, sorted
JSON keys, no wall-clock timestamps). Values from images and scanners are untrusted and
are escaped before they reach Markdown.
"""

from __future__ import annotations

import copy
import csv
import io
import json
from pathlib import Path

import metrics as m

VARIANT_ORDER = ("upstream-standard", "upstream-minimal", "hardened-full", "hardened-micro")
SCHEMA_PATH = Path(__file__).resolve().parent / "schemas" / "results.schema.json"


NOT_MEASURED = {"failed", "skipped", "unavailable", "unsupported", "not_applicable"}


def _g(r, *path):
    """Value at path, or None when any group on the path was not measured."""
    node = r
    for key in path:
        if not isinstance(node, dict) or key not in node:
            return None
        node = node[key]
        if isinstance(node, dict) and node.get("status") in NOT_MEASURED:
            return None
    return node


def _vuln(scanner, *path):
    return lambda r: _g(r, "vulnerabilities", scanner, *path)


COMPARED = [
    ("compressed_size_bytes", lambda r: _g(r, "image", "compressed_size_bytes")),
    ("uncompressed_size_bytes", lambda r: _g(r, "image", "uncompressed_size_bytes")),
    ("layer_count", lambda r: _g(r, "image", "layer_count")),
    ("packages_total", lambda r: _g(r, "packages", "total")),
    ("grype_findings", _vuln("grype", "findings")),
    ("grype_unique_ids", _vuln("grype", "unique_ids")),
    ("grype_critical", _vuln("grype", "severity", "critical")),
    ("grype_high", _vuln("grype", "severity", "high")),
    ("grype_fixable", _vuln("grype", "fixable")),
    ("grype_policy_findings", _vuln("grype_policy", "findings")),
    ("trivy_findings", _vuln("trivy", "findings")),
    ("trivy_unique_ids", _vuln("trivy", "unique_ids")),
    ("trivy_critical", _vuln("trivy", "severity", "critical")),
    ("trivy_high", _vuln("trivy", "severity", "high")),
    ("trivy_fixable", _vuln("trivy", "fixable")),
    ("setuid_count", lambda r: _g(r, "hardening", "setuid_count")),
    ("setgid_count", lambda r: _g(r, "hardening", "setgid_count")),
]


def _vkey(version: str):
    return tuple(int(p) if p.isdigit() else 0 for p in version.split("."))


def sort_key(r):
    return (r["distro"], _vkey(r["version"]), r["arch"], VARIANT_ORDER.index(r["variant"]))


def load_results(run_dir: Path):
    results = [json.loads(p.read_text()) for p in sorted((run_dir / "images").glob("*/*/*/result.json"))]
    return sorted(results, key=sort_key)


def comparisons(results, matrix):
    by = {(r["distro"], r["version"], r["arch"], r["variant"]): r for r in results}
    out = []
    for d, v, a in sorted({(r["distro"], r["version"], r["arch"]) for r in results}, key=lambda k: (k[0], _vkey(k[1]), k[2])):
        for c in matrix.get("comparisons") or []:
            base, cand = by.get((d, v, a, c["baseline"])), by.get((d, v, a, c["candidate"]))
            if base is None or cand is None:
                continue  # not part of this run's selection
            entry = {"distro": d, "version": v, "arch": a, "baseline": c["baseline"], "candidate": c["candidate"], "label": c["label"]}
            if c.get("caveat"):
                entry["caveat"] = c["caveat"]
            mets = {}
            for name, get in COMPARED:
                b, k = get(base), get(cand)
                mets[name] = {"baseline": b, "candidate": k, "reduction_pct": m.reduction(b, k)}
            if base["status"] in ("unavailable", "unsupported") or cand["status"] in ("unavailable", "unsupported"):
                entry["status"] = "unavailable"
            elif any(x["baseline"] is None or x["candidate"] is None for x in mets.values()):
                entry["status"] = "incomplete"
            else:
                entry["status"] = "ok"
            entry["metrics"] = mets
            out.append(entry)
    return out


def _acceptable(r) -> bool:
    if r["status"] == "ok":
        return True
    if r["status"] == "unavailable" and r["ref"] is None:
        return True  # matrix declares no such official image (e.g. Ubuntu minimal)
    return r["status"] == "unsupported" and not r["errors"]  # arch not built per matrix


def run_status(meta, results):
    reasons = []
    if not meta.get("databases_consistent", False):
        reasons.append("vulnerability databases changed during the run")
    if meta.get("tool_version_mismatch"):
        reasons.append("tool versions differ from the pinned versions")
    if not any(r["status"] in ("ok", "partial") for r in results):
        reasons.append("no image produced usable measurements")
        return "failed", reasons
    bad = [f"{r['distro']} {r['version']} {r['arch']} {r['variant']}: {r['status']}" for r in results if not _acceptable(r)]
    reasons.extend(bad)
    if not meta.get("databases_consistent", False):
        return "failed", reasons
    return ("partial" if reasons else "complete"), reasons


def strip_items(r):
    r = copy.deepcopy(r)
    for v in r["vulnerabilities"].values():
        v.pop("items", None)
    return r


# ------------------------------------------------------------------ CSV
CSV_COLUMNS = [
    ("run_id", lambda r: r["run_id"]),
    ("distro", lambda r: r["distro"]),
    ("version", lambda r: r["version"]),
    ("arch", lambda r: r["arch"]),
    ("variant", lambda r: r["variant"]),
    ("ref", lambda r: r["ref"]),
    ("status", lambda r: r["status"]),
    ("index_digest", lambda r: _g(r, "image", "index_digest")),
    ("platform_digest", lambda r: _g(r, "image", "platform_digest")),
    ("created", lambda r: _g(r, "image", "created")),
    ("age_days", lambda r: _g(r, "image", "age_days")),
    ("compressed_size_bytes", lambda r: _g(r, "image", "compressed_size_bytes")),
    ("uncompressed_size_bytes", lambda r: _g(r, "image", "uncompressed_size_bytes")),
    ("layer_count", lambda r: _g(r, "image", "layer_count")),
    ("default_user", lambda r: _g(r, "image", "default_user")),
    ("packages_status", lambda r: r["packages"]["status"]),
    ("packages_total", lambda r: _g(r, "packages", "total")),
    ("packages_os", lambda r: _g(r, "packages", "os")),
    ("packages_application", lambda r: _g(r, "packages", "application")),
]
for _s in ("grype", "grype_policy", "trivy"):
    CSV_COLUMNS += [
        (f"{_s}_status", (lambda s: lambda r: r["vulnerabilities"][s]["status"])(_s)),
        (f"{_s}_findings", _vuln(_s, "findings")),
        (f"{_s}_unique_ids", _vuln(_s, "unique_ids")),
        *[(f"{_s}_{sev}", _vuln(_s, "severity", sev)) for sev in m.SEVERITIES],
        *[(f"{_s}_fix_{st}", _vuln(_s, "fix_state", st)) for st in m.FIX_STATES],
        (f"{_s}_affected_packages", _vuln(_s, "affected_packages")),
    ]
CSV_COLUMNS += [
    ("grype_policy_ignored", _vuln("grype_policy", "policy_ignored")),
    ("hardening_status", lambda r: r["hardening"]["status"]),
    ("runs_as_root", lambda r: _g(r, "hardening", "runs_as_root")),
    ("shells", lambda r: _g(r, "hardening", "shells")),
    ("package_managers", lambda r: _g(r, "hardening", "package_managers")),
    ("network_tools", lambda r: _g(r, "hardening", "network_tools")),
    ("setuid_count", lambda r: _g(r, "hardening", "setuid_count")),
    ("setgid_count", lambda r: _g(r, "hardening", "setgid_count")),
    ("package_metadata_present", lambda r: _g(r, "hardening", "package_metadata_present")),
    ("root_locked", lambda r: _g(r, "hardening", "root_locked")),
    ("signature", lambda r: _g(r, "supply_chain", "signature", "status")),
    ("signature_identity_policy", lambda r: _g(r, "supply_chain", "signature", "identity_policy")),
    ("sbom_attestation", lambda r: _g(r, "supply_chain", "sbom_attestation", "status")),
    ("in_index_attestations", lambda r: _g(r, "supply_chain", "in_index_attestations", "status")),
    ("provenance", lambda r: _g(r, "supply_chain", "provenance", "status")),
]


def _csv_value(v):
    if v is None:
        return ""  # unavailable; the matching *_status column says why
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    text = ";".join(v) if isinstance(v, list) else str(v)
    # untrusted strings (refs, users, tool names) must not become spreadsheet formulas
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def to_csv(results) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([c for c, _ in CSV_COLUMNS])
    for r in results:
        w.writerow([_csv_value(get(r)) for _, get in CSV_COLUMNS])
    return buf.getvalue()


# ------------------------------------------------------------------ Markdown
def md(value) -> str:
    """Escape untrusted text for a Markdown table cell."""
    text = str(value)
    for a, b in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ("|", "\\|"), ("`", "'"), ("\r", " "), ("\n", " ")):
        text = text.replace(a, b)
    return text


def _cell(r, group, value, fmt=str):
    node = r[group] if group in r else r["vulnerabilities"][group]
    if node.get("status") != "ok":
        return f"_{md(node.get('status'))}_"
    if value is None:
        return "_unknown_"
    return md(fmt(value))


def _mb(n):
    return f"{n / 1e6:.1f} MB"


def _lst(v):
    return ", ".join(v) if v else "none"


def _sev(s):
    return f"{s['critical']}/{s['high']}/{s['medium']}/{s['low']}/{s['negligible']}/{s['unknown']}"


def _pct(x):
    return "n/a" if x is None else f"{x:+.1f}%"


def _num(x):
    return "n/a" if x is None else str(x)


def to_markdown(doc) -> str:
    run, results = doc["run"], doc["images"]
    L = [f"# Benchmark summary - run {md(run['run_id'])}", ""]
    gdb, tdb = run["databases"]["grype"], run["databases"]["trivy"]
    L += [
        f"- **Status:** {run['status']}" + (f" ({md('; '.join(run.get('status_reasons', [])))})" if run.get("status_reasons") else ""),
        f"- **Started / finished (UTC):** {md(run['started_at'])} / {md(run['finished_at'])}",
        f"- **Commit:** {md(run['git'].get('commit'))}{' (dirty working tree)' if run['git'].get('dirty') else ''}",
        "- **Tools:** " + ", ".join(f"{md(k)} {md(v['version'])}" for k, v in sorted(run["tools"].items())),
        f"- **Grype DB:** {md(gdb.get('schema_version'))} built {md(gdb.get('built'))} ({md(gdb.get('archive_checksum'))})",
        f"- **Trivy DB:** v{md(tdb.get('version'))} updated {md(tdb.get('updated_at'))} ({md(tdb.get('db_sha256'))})",
        f"- **Same DB snapshot for every image:** {'yes' if run['databases_consistent'] else 'NO - not comparable'}",
        "",
        "Severity columns are critical/high/medium/low/negligible/unknown. "
        "`_failed_`, `_unavailable_`, `_unsupported_` and `_skipped_` mean the metric "
        "was **not measured** - they are never zero. Zero reported findings do not mean an image is free of vulnerabilities. "
        # plain path, not a relative link: this file is copied to the data branch, the site and job summaries
        "See `docs/METHODOLOGY.md` in the source repository for definitions and limitations.",
        "",
    ]
    groups = {}
    for r in results:
        groups.setdefault((r["distro"], r["version"], r["arch"]), []).append(r)
    for (d, v, a), rs in groups.items():
        rs = sorted(rs, key=sort_key)
        L += [
            f"## {md(d)} {md(v)} - {md(a)}",
            "",
            "| Metric | " + " | ".join(md(r["variant"]) for r in rs) + " |",
            "|---|" + "---|" * len(rs),
        ]
        rows = [
            ("Reference", lambda r: md(r["ref"]) if r["ref"] else "_not published_"),
            ("Status", lambda r: md(r["status"])),
            ("Index digest", lambda r: _cell(r, "image", _g(r, "image", "index_digest"), lambda x: x[:19] + "...")),
            (
                "Image created (age days)",
                lambda r: _cell(r, "image", _g(r, "image", "created"), lambda x: f"{x} ({_g(r, 'image', 'age_days')})"),
            ),
            ("Compressed size", lambda r: _cell(r, "image", _g(r, "image", "compressed_size_bytes"), _mb)),
            ("Uncompressed size", lambda r: _cell(r, "image", _g(r, "image", "uncompressed_size_bytes"), _mb)),
            ("Layers", lambda r: _cell(r, "image", _g(r, "image", "layer_count"))),
            ("Default user", lambda r: _cell(r, "image", _g(r, "image", "default_user"), lambda x: x or "(empty = root)")),
            ("Packages (unique)", lambda r: _cell(r, "packages", _g(r, "packages", "total"))),
            ("Grype findings", lambda r: _cell(r, "grype", _vuln("grype", "findings")(r))),
            ("Grype unique IDs", lambda r: _cell(r, "grype", _vuln("grype", "unique_ids")(r))),
            ("Grype by severity", lambda r: _cell(r, "grype", _vuln("grype", "severity")(r), _sev)),
            ("Grype fixable", lambda r: _cell(r, "grype", _vuln("grype", "fixable")(r))),
            ("Grype release-policy view", lambda r: _cell(r, "grype_policy", _vuln("grype_policy", "findings")(r))),
            ("Trivy findings", lambda r: _cell(r, "trivy", _vuln("trivy", "findings")(r))),
            ("Trivy unique IDs", lambda r: _cell(r, "trivy", _vuln("trivy", "unique_ids")(r))),
            ("Trivy by severity", lambda r: _cell(r, "trivy", _vuln("trivy", "severity")(r), _sev)),
            ("Trivy fixable", lambda r: _cell(r, "trivy", _vuln("trivy", "fixable")(r))),
            ("Runs as root", lambda r: _cell(r, "hardening", _g(r, "hardening", "runs_as_root"))),
            ("Shells", lambda r: _cell(r, "hardening", _g(r, "hardening", "shells"), _lst)),
            ("Package managers", lambda r: _cell(r, "hardening", _g(r, "hardening", "package_managers"), _lst)),
            ("Network tools", lambda r: _cell(r, "hardening", _g(r, "hardening", "network_tools"), _lst)),
            (
                "setuid / setgid files",
                lambda r: _cell(
                    r, "hardening", _g(r, "hardening", "setuid_count"), lambda x: f"{x} / {_g(r, 'hardening', 'setgid_count')}"
                ),
            ),
            ("Package metadata kept", lambda r: _cell(r, "hardening", _g(r, "hardening", "package_metadata_present"))),
            ("Root account locked", lambda r: _cell(r, "hardening", _g(r, "hardening", "root_locked"))),
            (
                "Cosign signature",
                lambda r: _cell(
                    r, "supply_chain", _g(r, "supply_chain", "signature"), lambda x: f"{x['status']} ({x['identity_policy']} identity)"
                ),
            ),
            (
                "Cosign SBOM attestation",
                lambda r: _cell(
                    r,
                    "supply_chain",
                    _g(r, "supply_chain", "sbom_attestation"),
                    lambda x: f"{x['status']} ({x['identity_policy']} identity)",
                ),
            ),
            ("Provenance (in-index)", lambda r: _cell(r, "supply_chain", _g(r, "supply_chain", "provenance", "status"))),
            (
                "Other in-index attestations",
                lambda r: _cell(r, "supply_chain", _g(r, "supply_chain", "in_index_attestations", "predicate_types"), _lst),
            ),
        ]
        for label, fn in rows:
            L.append(f"| {label} | " + " | ".join(fn(r) for r in rs) + " |")
        L.append("")
        for c in (c for c in doc["comparisons"] if (c["distro"], c["version"], c["arch"]) == (d, v, a)):
            L += [
                f"**{md(c['label'])}** - {c['status']}" + (f"  \n_{md(c['caveat'])}_" if c.get("caveat") else ""),
                "",
                "| Metric | Baseline | Candidate | Reduction |",
                "|---|---|---|---|",
            ]
            for name, met in c["metrics"].items():
                L.append(f"| {name} | {_num(met['baseline'])} | {_num(met['candidate'])} | {_pct(met['reduction_pct'])} |")
            L.append("")
        errs = [(r["variant"], e) for r in rs for e in r["errors"]]
        if errs:
            L += ["Errors:", ""] + [f"- `{md(var)}` {md(e['step'])}: {md(e['message'][:300])}" for var, e in errs] + [""]
    return "\n".join(L).rstrip() + "\n"


# ------------------------------------------------------------------ build + validate
def validate(doc) -> list[str]:
    import jsonschema  # imported lazily so the pure parts stay stdlib-only

    schema = json.loads(SCHEMA_PATH.read_text())
    v = jsonschema.Draft202012Validator(schema)
    return [
        f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message[:300]}"
        for e in sorted(v.iter_errors(doc), key=lambda e: list(map(str, e.absolute_path)))
    ]


def build(run_dir: Path, matrix) -> dict:
    meta = json.loads((run_dir / "metadata.json").read_text())
    results = load_results(run_dir)
    status, reasons = run_status(meta, results)
    counts = {"images": len(results)}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    run = {**meta, "status": status, "status_reasons": reasons, "counts": dict(sorted(counts.items()))}
    run.setdefault("finished_at", meta.get("started_at"))
    run.setdefault("databases_consistent", False)
    doc = {
        "schema_version": meta["schema_version"],
        "run": run,
        "images": [strip_items(r) for r in results],
        "comparisons": comparisons(results, matrix),
    }
    errs = validate(doc)
    if errs:
        doc["run"]["status"] = "failed"
        doc["run"]["status_reasons"] = reasons + [f"schema: {e}" for e in errs[:20]]
    (run_dir / "latest.json").write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    (run_dir / "latest.csv").write_text(to_csv(results))
    (run_dir / "summary.md").write_text(to_markdown(doc))
    (run_dir / "metadata.json").write_text(json.dumps(run, indent=2, sort_keys=True) + "\n")
    return doc
