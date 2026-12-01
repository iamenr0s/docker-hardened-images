"""SVG charts and the Markdown benchmark report, from published benchmark rows.

Input is the history format written by `bench.py publish` (one row per complete run, each with
the flat per-image metrics of report.CSV_COLUMNS), so the charts, the report and the dashboard
read exactly the same data. Stdlib only and deterministic: the same rows give byte-identical
files (no timestamps, sorted inputs, fixed number formatting). Every text value is XML- or
Markdown-escaped. A metric that was not measured is drawn as "not measured (<status>)", never as
a zero-length bar.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

import report

SEVERITIES = ("critical", "high", "medium", "low", "negligible", "unknown")
SCANNERS = {"grype": "grype (raw)", "trivy": "trivy"}
VARIANTS = report.VARIANT_ORDER
VARIANT_COLORS = {
    "upstream-standard": "#8a6d00",
    "upstream-minimal": "#b5651d",
    "hardened-full": "#1f6fb2",
    "hardened-micro": "#2a8a4a",
}
SEV_COLORS = {
    "critical": "#7f1d1d",
    "high": "#c2410c",
    "medium": "#d97706",
    "low": "#2563eb",
    "negligible": "#64748b",
    "unknown": "#a3a3a3",
}
STYLE = (
    "<style>text{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;fill:#1f2328}"
    ".t{font-size:15px;font-weight:600}.s{font-size:11px;fill:#57606a}.l{font-size:11px}"
    ".n{font-size:11px;font-style:italic;fill:#9a3412}.g{stroke:#d0d7de}.ax{stroke:#57606a}"
    ".bg{fill:#ffffff}"
    "@media (prefers-color-scheme:dark){text{fill:#e6edf3}.s{fill:#9da7b3}.n{fill:#fdba74}"
    ".g{stroke:#30363d}.ax{stroke:#9da7b3}.bg{fill:#0d1117}}</style>"
)
NOT_MEASURED = "not measured"


def num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def fmt(v, unit="") -> str:
    if not num(v):
        return NOT_MEASURED
    if unit == "MB":
        return f"{v / 1e6:.1f} MB"
    return f"{int(v)}" if float(v).is_integer() else f"{v:.1f}"


def label(r) -> str:
    return f"{r['distro']} {r['version']} · {r['variant']}"


def why(r, status_key) -> str:
    """'not measured (<reason>)' from the metric's own status, else the image status."""
    s = r.get(status_key) if status_key else None
    if not s or s == "ok":
        s = r.get("status") if r.get("status") != "ok" else None
    return f"{NOT_MEASURED} ({s})" if s else NOT_MEASURED


def date(run) -> str:
    return (run.get("started_at") or "")[:10]


def subtitle(run, arch, scanner=None) -> str:
    parts = [f"run {run['run_id']}", f"{date(run)} UTC", f"linux/{arch}"]
    if scanner:
        db = run.get("databases") or {}
        dbv = db.get("grype_built") if scanner == "grype" else db.get("trivy_updated_at")
        parts.append(f"{scanner} {(run.get('tools') or {}).get(scanner, '?')}, DB {(dbv or '?')[:16]}")
    return " · ".join(parts)


def _svg(width, height, title, desc, body) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img" aria-labelledby="t d">{STYLE}<title id="t">{escape(title)}</title>'
        f'<desc id="d">{escape(desc)}</desc><rect class="bg" width="{width}" height="{height}"/>'
        f'<text class="t" x="12" y="22">{escape(title)}</text><text class="s" x="12" y="40">{escape(desc)}</text>'
        f"{''.join(body)}</svg>\n"
    )


def bar_chart(title, desc, unit, items) -> str:
    """items: [(label, value|None, color, note_if_missing)] drawn as horizontal bars."""
    lw, bw, rh, top = 250, 360, 20, 58
    vmax = max([v for _, v, _, _ in items if num(v)] or [1]) or 1
    body = [f'<line class="ax" x1="{lw}" y1="{top - 4}" x2="{lw}" y2="{top + rh * len(items)}"/>']
    for i, (lab, v, color, note) in enumerate(items):
        y = top + i * rh
        body.append(f'<text class="l" x="{lw - 6}" y="{y + 13}" text-anchor="end">{escape(lab)}</text>')
        if not num(v):
            body.append(f'<text class="n" x="{lw + 6}" y="{y + 13}">{escape(note)}</text>')
            continue
        w = round(bw * v / vmax, 1)
        body.append(f'<rect x="{lw}" y="{y + 3}" width="{w}" height="{rh - 6}" fill="{color}"/>')
        body.append(f'<text class="l" x="{lw + w + 5}" y="{y + 13}">{escape(fmt(v, unit))}</text>')
    return _svg(lw + bw + 90, top + rh * len(items) + 16, title, desc, body)


def stacked_chart(title, desc, items) -> str:
    """items: [(label, {severity: count}|None, note_if_missing)] stacked by severity."""
    lw, bw, rh, top = 250, 360, 20, 76
    vmax = max([sum(c.values()) for _, c, _ in items if c is not None] or [1]) or 1
    body, x = [], 12
    for s in SEVERITIES:
        body.append(f'<rect x="{x}" y="50" width="10" height="10" fill="{SEV_COLORS[s]}"/>')
        body.append(f'<text class="l" x="{x + 14}" y="59">{s}</text>')
        x += 24 + 7 * len(s)
    body.append(f'<line class="ax" x1="{lw}" y1="{top - 4}" x2="{lw}" y2="{top + rh * len(items)}"/>')
    for i, (lab, counts, note) in enumerate(items):
        y = top + i * rh
        body.append(f'<text class="l" x="{lw - 6}" y="{y + 13}" text-anchor="end">{escape(lab)}</text>')
        if counts is None:
            body.append(f'<text class="n" x="{lw + 6}" y="{y + 13}">{escape(note)}</text>')
            continue
        x = lw
        for s in SEVERITIES:
            w = round(bw * counts[s] / vmax, 1)
            if w > 0:
                body.append(
                    f'<rect x="{round(x, 1)}" y="{y + 3}" width="{w}" height="{rh - 6}" fill="{SEV_COLORS[s]}">'
                    f"<title>{s}: {counts[s]}</title></rect>"
                )
            x += w
        body.append(f'<text class="l" x="{round(x, 1) + 5}" y="{y + 13}">{sum(counts.values())}</text>')
    return _svg(lw + bw + 90, top + rh * len(items) + 16, title, desc, body)


def line_chart(title, desc, unit, xlabels, series, markers, digest_changes) -> str:
    """series: {name: [value|None per run]}; markers: [(run index, text)] where scanner or DB
    versions changed; digest_changes: {name: [run index]} where that image's digest changed."""
    left, top, pw, ph = 70, 96, 560, 200
    vmax = max([v for s in series.values() for v in s if num(v)] or [1]) or 1
    n = len(xlabels)

    def px(i):
        return left + (pw / 2 if n == 1 else pw * i / (n - 1))

    def py(v):
        return top + ph - ph * v / vmax

    body, x = [], 12
    for name in series:
        body.append(f'<rect x="{x}" y="50" width="10" height="10" fill="{VARIANT_COLORS.get(name, "#555")}"/>')
        body.append(f'<text class="l" x="{x + 14}" y="59">{escape(name)}</text>')
        x += 30 + 7 * len(name)
    body.append(
        '<text class="s" x="12" y="78">diamond: image digest changed · dashed line: scanner or DB '
        "version changed · gap: not measured</text>"
    )
    for k in range(5):
        y = top + ph * k / 4
        body.append(f'<line class="g" x1="{left}" y1="{y}" x2="{left + pw}" y2="{y}"/>')
        body.append(f'<text class="s" x="{left - 6}" y="{y + 4}" text-anchor="end">{escape(fmt(vmax * (4 - k) / 4, unit))}</text>')
    for i, lab in enumerate(xlabels):
        body.append(f'<text class="s" x="{px(i)}" y="{top + ph + 16}" text-anchor="middle">{escape(lab)}</text>')
    for i, text in markers:
        body.append(f'<line class="ax" x1="{px(i)}" y1="{top}" x2="{px(i)}" y2="{top + ph}" stroke-dasharray="4 3"/>')
        right = px(i) > left + pw * 0.6  # keep labels near the right edge inside the chart
        anchor = f'x="{px(i) - 3}" text-anchor="end"' if right else f'x="{px(i) + 3}"'
        body.append(f'<text class="s" {anchor} y="{top + ph + 30}">{escape(text)}</text>')
    for name, values in series.items():
        color = VARIANT_COLORS.get(name, "#555")
        seg = []
        for i, v in enumerate([*values, None]):
            if num(v):
                seg.append(f"{px(i):.1f},{py(v):.1f}")
                continue
            if len(seg) > 1:
                body.append(f'<polyline points="{" ".join(seg)}" fill="none" stroke="{color}" stroke-width="2"/>')
            seg = []
        for i, v in enumerate(values):
            if not num(v):
                continue
            tip = f"<title>{escape(name)} {escape(xlabels[i])}: {escape(fmt(v, unit))}</title>"
            if i in digest_changes.get(name, []):
                body.append(f'<path d="M{px(i):.1f} {py(v) - 6:.1f}l6 6-6 6-6-6z" fill="{color}">{tip}</path>')
            else:
                body.append(f'<circle cx="{px(i):.1f}" cy="{py(v):.1f}" r="3.5" fill="{color}">{tip}</circle>')
    return _svg(left + pw + 30, top + ph + 44, title, desc, body)


# ------------------------------------------------------------------ data selection
def key(r):
    return (r["distro"], r["version"], r["arch"], r["variant"])


def vuln_counts(r, scanner):
    if r.get(f"{scanner}_status") != "ok" or not all(num(r.get(f"{scanner}_{s}")) for s in SEVERITIES):
        return None
    return {s: r[f"{scanner}_{s}"] for s in SEVERITIES}


def run_changes(prev, cur) -> list[str]:
    """Why two consecutive runs are not like-for-like: scanner or DB versions changed."""
    out = []
    for tool in sorted(set(prev.get("tools") or {}) | set(cur.get("tools") or {})):
        a, b = (prev.get("tools") or {}).get(tool), (cur.get("tools") or {}).get(tool)
        if a != b:
            out.append(f"{tool} {a} → {b}")
    pd, cd = prev.get("databases") or {}, cur.get("databases") or {}
    if pd.get("grype_built") != cd.get("grype_built"):
        out.append("grype DB")
    if pd.get("trivy_updated_at") != cd.get("trivy_updated_at"):
        out.append("trivy DB")
    return out


def digest_changed(prev, cur, k) -> bool:
    a = next((r for r in prev["images"] if key(r) == k), None)
    b = next((r for r in cur["images"] if key(r) == k), None)
    return bool(a and b and a.get("platform_digest") and b.get("platform_digest") and a["platform_digest"] != b["platform_digest"])


def _sorted(rows):
    return sorted(rows, key=lambda r: (r["distro"], report._vkey(r["version"]), r["arch"], VARIANTS.index(r["variant"])))


# ------------------------------------------------------------------ build
def latest_charts(run):
    """{file: svg} and {arch: [(file, caption)]} for one run."""
    files, sections = {}, {}
    rows = _sorted(run["images"])
    for arch in sorted({r["arch"] for r in rows}):
        ar = [r for r in rows if r["arch"] == arch]
        sec = sections.setdefault(arch, [])

        def add(f, svg, caption, sec=sec):
            files[f] = svg
            sec.append((f, caption))

        add(
            f"size-compressed-{arch}.svg",
            bar_chart(
                f"Compressed image size (MB, linux/{arch})",
                subtitle(run, arch),
                "MB",
                [(label(r), r.get("compressed_size_bytes"), VARIANT_COLORS[r["variant"]], why(r, None)) for r in ar],
            ),
            "Compressed image size: sum of the registry layer sizes; 1 MB = 10^6 bytes.",
        )
        add(
            f"packages-{arch}.svg",
            bar_chart(
                f"Installed packages (count, linux/{arch})",
                subtitle(run, arch) + " · syft " + str((run.get("tools") or {}).get("syft", "?")),
                "",
                [(label(r), r.get("packages_total"), VARIANT_COLORS[r["variant"]], why(r, "packages_status")) for r in ar],
            ),
            "Installed packages: unique (type, name, version) entries found by syft.",
        )
        for scanner, name in SCANNERS.items():
            add(
                f"severity-{scanner}-{arch}.svg",
                stacked_chart(
                    f"Findings by severity - {name} (count, linux/{arch})",
                    subtitle(run, arch, scanner),
                    [(label(r), vuln_counts(r, scanner), why(r, f"{scanner}_status")) for r in ar],
                ),
                f"{name}: findings (vulnerability × package), unfixed included, by severity.",
            )
            add(
                f"fixable-{scanner}-{arch}.svg",
                bar_chart(
                    f"Fixable findings - {name} (count, linux/{arch})",
                    subtitle(run, arch, scanner),
                    "",
                    [
                        (
                            label(r),
                            r.get(f"{scanner}_fix_fixed") if r.get(f"{scanner}_status") == "ok" else None,
                            VARIANT_COLORS[r["variant"]],
                            why(r, f"{scanner}_status"),
                        )
                        for r in ar
                    ],
                ),
                f"{name}: findings for which the distribution publishes a fixed version.",
            )
    return files, sections


TREND_METRICS = (
    ("findings-grype", "Findings - grype (raw, count)", "", lambda r: r.get("grype_findings") if r.get("grype_status") == "ok" else None),
    ("findings-trivy", "Findings - trivy (count)", "", lambda r: r.get("trivy_findings") if r.get("trivy_status") == "ok" else None),
    ("size", "Compressed image size (MB)", "MB", lambda r: r.get("compressed_size_bytes")),
    ("packages", "Installed packages (count)", "", lambda r: r.get("packages_total")),
)


def trend_charts(history):
    files, trends = {}, []
    days = [date(h) for h in history]
    xlabels = [h["started_at"][5:16].replace("T", " ") if days.count(days[i]) > 1 else days[i] for i, h in enumerate(history)]
    markers = [(i, ", ".join(c)) for i in range(1, len(history)) if (c := run_changes(history[i - 1], history[i]))]
    targets = sorted(
        {(r["distro"], r["version"], r["arch"]) for h in history for r in h["images"]},
        key=lambda k: (k[0], report._vkey(k[1]), k[2]),
    )
    for d, v, a in targets:
        for slug, title, unit, get in TREND_METRICS:
            series, digests = {}, {}
            for variant in VARIANTS:
                k = (d, v, a, variant)
                vals = [next((get(x) for x in h["images"] if key(x) == k), None) for h in history]
                if any(num(x) for x in vals):
                    series[variant] = vals
                    digests[variant] = [i for i in range(1, len(history)) if digest_changed(history[i - 1], history[i], k)]
            if not series:
                continue
            f = f"trend-{slug}-{d}-{v}-{a}.svg"
            files[f] = line_chart(
                f"{title} over time - {d} {v} linux/{a}",
                f"{len(history)} run(s), {days[0]} to {days[-1]} UTC",
                unit,
                xlabels,
                series,
                markers,
                digests,
            )
            trends.append(f)
    return files, trends


def build(history, out: Path) -> list[str]:
    """Write the charts for the newest run, the trend charts and report.md; return the file names."""
    if not history:
        raise ValueError("no benchmark runs to chart")
    history = sorted(history, key=lambda h: (h["started_at"], h["run_id"]))
    files, sections = latest_charts(history[-1])
    tfiles, trends = trend_charts(history)
    files.update(tfiles)
    files["report.md"] = to_markdown(history, sections, trends)
    out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (out / name).write_text(text)
    return sorted(files)


# ------------------------------------------------------------------ Markdown report
def _t(v):
    if v is None:
        return f"_{NOT_MEASURED}_"
    if isinstance(v, list):
        return report.md(", ".join(v) or "none")
    return report.md(v)


def to_markdown(history, sections, trends) -> str:
    md = report.md
    run = history[-1]
    rows = _sorted(run["images"])
    db = run.get("databases") or {}
    L = [
        f"# Benchmark report - run {md(run['run_id'])}",
        "",
        f"- **Run status:** {md(run.get('status', 'unknown'))}"
        + (" - incomplete: some metrics were not measured" if run.get("status") != "complete" else ""),
        f"- **Benchmark date (UTC):** {md(run['started_at'])}",
        f"- **Commit:** {md(run.get('commit'))}",
        "- **Tools:** " + ", ".join(f"{md(k)} {md(v)}" for k, v in sorted((run.get("tools") or {}).items())),
        f"- **Grype DB built:** {md(db.get('grype_built'))} · **Trivy DB updated:** {md(db.get('trivy_updated_at'))}",
        f"- **Images:** {len(rows)} ({md(', '.join(sorted({r['distro'] + ' ' + r['version'] for r in rows})))})",
        "",
        "_Not measured_ means the metric could not be collected (the reason is shown); it is never zero. "
        "Zero reported findings do not mean an image has no vulnerabilities. Definitions and limitations: "
        "[docs/METHODOLOGY.md](https://github.com/iamenr0s/docker-hardened-images/blob/main/docs/METHODOLOGY.md).",
        "",
    ]
    for arch, charts in sections.items():
        L += [f"## linux/{md(arch)}", ""]
        for f, caption in charts:
            L += [f"![{md(caption)}]({f})", "", f"_{md(caption)}_", ""]
        L += [
            "### Runtime hardening",
            "",
            "| Image | Runs as root | Shells | Package managers | Network tools "
            "| setuid / setgid files | Root locked | Package metadata kept |",
            "|---|---|---|---|---|---|---|---|",
        ]
        ar = [r for r in rows if r["arch"] == arch]
        for r in ar:
            if r.get("hardening_status") != "ok":
                L.append(f"| {md(label(r))} | _{md(why(r, 'hardening_status'))}_ | | | | | | |")
                continue
            L.append(
                f"| {md(label(r))} | {_t(r.get('runs_as_root'))} | {_t(r.get('shells'))} | {_t(r.get('package_managers'))} | "
                f"{_t(r.get('network_tools'))} | {_t(r.get('setuid_count'))} / {_t(r.get('setgid_count'))} | "
                f"{_t(r.get('root_locked'))} | {_t(r.get('package_metadata_present'))} |"
            )
        L += [
            "",
            "### Signatures and attestations",
            "",
            "Hardened images are verified against the exact release-workflow identity, upstream images against "
            "any keyless identity. In-index provenance is reported as present but unverified (it is not signed).",
            "",
            "| Image | Cosign signature (identity policy) | SBOM attestation | Provenance | In-index attestations |",
            "|---|---|---|---|---|",
        ]
        for r in ar:
            L.append(
                f"| {md(label(r))} | {_t(r.get('signature'))} ({_t(r.get('signature_identity_policy'))}) | "
                f"{_t(r.get('sbom_attestation'))} | {_t(r.get('provenance'))} | {_t(r.get('in_index_attestations'))} |"
            )
        L.append("")
    L += ["## History", "", "| Run | Date (UTC) | Images | Not like-for-like with the previous run because |", "|---|---|---|---|"]
    for i, h in enumerate(history):
        changes = run_changes(history[i - 1], h) if i else []
        moved = sum(digest_changed(history[i - 1], h, key(r)) for r in h["images"]) if i else 0
        if moved:
            changes.append(f"{moved} image digest(s) changed")
        text = "; ".join(changes) or ("first run" if i == 0 else "nothing changed")
        L.append(f"| {md(h['run_id'])} | {md(h['started_at'])} | {len(h['images'])} | {md(text)} |")
    L.append("")
    for f in trends:
        L += [f"![{md(f[:-4])}]({f})", ""]
    return "\n".join(L)
