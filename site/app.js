/* Benchmark dashboard. No dependencies and no HTML-string sinks: every value from the data files is
   inserted with textContent / setAttribute, and links are only built from validated URLs. */
"use strict";

const SEVERITIES = ["critical", "high", "medium", "low", "negligible", "unknown"];
const SCANNERS = { grype: "grype (raw)", grype_policy: "grype (release-policy view)", trivy: "trivy" };
const VARIANTS = ["upstream-standard", "upstream-minimal", "hardened-full", "hardened-micro"];
const PAIRS = [
  ["upstream-standard", "hardened-full", "Official standard vs hardened full"],
  ["upstream-minimal", "hardened-micro", "Official minimal vs hardened micro"],
];
const STALE_DAYS = 9; // weekly benchmark (Sun) + dashboard rebuild the next day (Mon)
const OLD_DAYS = 15;
const SVGNS = "http://www.w3.org/2000/svg";
const ALL = "*";

const state = { index: null, latest: null, runs: [], f: null };

// ------------------------------------------------------------------ DOM helpers
function el(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) if (v !== null && v !== undefined && v !== false) e.setAttribute(k, v === true ? "" : String(v));
  for (const k of kids.flat()) if (k !== null && k !== undefined && k !== false) e.append(k instanceof Node ? k : String(k));
  return e;
}
function svg(tag, attrs, ...kids) {
  const e = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, String(v));
  for (const k of kids.flat()) if (k !== null && k !== undefined) e.append(k instanceof Node ? k : String(k));
  return e;
}
const $ = (id) => document.getElementById(id);
const num = (v) => typeof v === "number" && Number.isFinite(v);
const str = (v) => (typeof v === "string" ? v : "");
const safeLink = (u) => (typeof u === "string" && /^https:\/\/github\.com\/[\w.-]+\/[\w.-]+(\/[\w./%#?=&+-]*)?$/.test(u) ? u : null);

function vkey(v) {
  return String(v).split(".").map((p) => (/^\d+$/.test(p) ? Number(p) : 0));
}
function cmpVersion(a, b) {
  const x = vkey(a), y = vkey(b);
  for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0);
  return 0;
}
function sortImages(rows) {
  return rows.slice().sort((a, b) =>
    a.distro.localeCompare(b.distro) || cmpVersion(a.version, b.version) || a.arch.localeCompare(b.arch) ||
    VARIANTS.indexOf(a.variant) - VARIANTS.indexOf(b.variant));
}
const imgKey = (r) => `${r.distro}|${r.version}|${r.arch}|${r.variant}`;
const label = (r) => `${r.distro} ${r.version} · ${r.variant}`;
const mb = (v) => (num(v) ? `${(v / 1e6).toFixed(1)} MB` : null);

function notMeasured(r, statusKey) {
  let s = statusKey ? r[statusKey] : null;
  if (!s || s === "ok") s = r.status !== "ok" ? r.status : null;
  return `not measured${s ? ` (${s})` : ""}`;
}
function nmSpan(text) {
  return el("span", { class: "nm" }, text);
}

// ------------------------------------------------------------------ data loading + validation
async function fetchText(path) {
  const res = await fetch(path, { cache: "no-cache", credentials: "omit" });
  if (!res.ok) throw new Error(`${path}: HTTP ${res.status}`);
  return res.text();
}

const IMG_STRINGS = ["distro", "version", "arch", "variant", "status"];
function validRun(row) {
  if (!row || typeof row !== "object" || Array.isArray(row)) return false;
  if (!str(row.run_id) || !str(row.started_at) || Number.isNaN(Date.parse(row.started_at)) || !Array.isArray(row.images)) return false;
  return row.images.every(
    (r) => r && typeof r === "object" && IMG_STRINGS.every((k) => str(r[k])) && VARIANTS.includes(r.variant));
}

function parseHistory(text) {
  const rows = [];
  text.split("\n").forEach((line, i) => {
    if (!line.trim()) return;
    let row;
    try { row = JSON.parse(line); } catch { throw new Error(`history line ${i + 1} is not valid JSON`); }
    if (!validRun(row)) throw new Error(`history line ${i + 1} is not a benchmark run`);
    rows.push(row);
  });
  return rows.sort((a, b) => Date.parse(a.started_at) - Date.parse(b.started_at) || a.run_id.localeCompare(b.run_id));
}

// ------------------------------------------------------------------ states
function banner(kind, title, lines) {
  const b = el("div", { class: `banner ${kind}`, role: kind === "error" ? "alert" : null }, el("strong", {}, title));
  if (lines && lines.length) b.append(el("ul", {}, lines.map((l) => el("li", {}, l))));
  $("banners").append(b);
}

function freshness(run) {
  const days = (Date.now() - Date.parse(run.started_at)) / 86400000;
  if (days > OLD_DAYS) return { cls: "old", text: `out of date: ${Math.floor(days)} days old` };
  if (days > STALE_DAYS) return { cls: "stale", text: `stale: ${Math.floor(days)} days old` };
  return { cls: "fresh", text: days < 1 ? "fresh: less than a day old" : `fresh: ${Math.floor(days)} day(s) old` };
}

// ------------------------------------------------------------------ filters
function option(value, text, selected) {
  const o = el("option", { value }, text);
  o.selected = !!selected;
  return o;
}
function checkbox(name, value, text, checked) {
  const id = `${name}-${value}`;
  const box = el("input", { type: "checkbox", id, name, value });
  box.checked = checked;
  return el("label", { for: id }, box, text);
}

function currentRun() {
  return state.runs.find((r) => r.run_id === state.f.run) || state.runs[state.runs.length - 1];
}

function buildFilters() {
  const f = state.f;
  const run = currentRun();
  const imgs = run.images;
  $("f-run").replaceChildren(...state.runs.slice().reverse().map((r, i) =>
    option(r.run_id, `${r.started_at.slice(0, 10)} · ${r.run_id}${i === 0 ? " (latest)" : ""}`, r.run_id === run.run_id)));
  const distros = [...new Set(imgs.map((r) => r.distro))].sort();
  if (f.distro !== ALL && !distros.includes(f.distro)) f.distro = ALL;
  $("f-distro").replaceChildren(option(ALL, "All distributions", f.distro === ALL), ...distros.map((d) => option(d, d, d === f.distro)));
  const versions = [...new Set(imgs.filter((r) => f.distro === ALL || r.distro === f.distro).map((r) => r.version))].sort(cmpVersion);
  if (f.version !== ALL && !versions.includes(f.version)) f.version = ALL;
  const vsel = $("f-version");
  vsel.replaceChildren(option(ALL, "All versions", f.version === ALL), ...versions.map((v) => option(v, v, v === f.version)));
  vsel.disabled = f.distro === ALL;
  const arches = [...new Set(imgs.map((r) => r.arch))].sort();
  if (f.arch !== ALL && !arches.includes(f.arch)) f.arch = ALL;
  $("f-arch").replaceChildren(option(ALL, "All architectures", f.arch === ALL), ...arches.map((a) => option(a, `linux/${a}`, a === f.arch)));
  $("f-scanner").replaceChildren(...Object.entries(SCANNERS).map(([k, t]) => option(k, t, k === f.scanner)));
  $("f-variants").replaceChildren(...VARIANTS.map((v) => checkbox("variant", v, v, f.variants.includes(v))));
  $("f-severities").replaceChildren(...SEVERITIES.map((s) => checkbox("severity", s, s, f.severities.includes(s))));
}

function readFilters() {
  const f = state.f;
  f.run = $("f-run").value;
  f.distro = $("f-distro").value;
  f.version = $("f-distro").value === ALL ? ALL : $("f-version").value;
  f.arch = $("f-arch").value;
  f.scanner = Object.hasOwn(SCANNERS, $("f-scanner").value) ? $("f-scanner").value : "grype";
  f.variants = [...document.querySelectorAll('input[name="variant"]:checked')].map((b) => b.value);
  f.severities = [...document.querySelectorAll('input[name="severity"]:checked')].map((b) => b.value);
}

function filtered(images) {
  const f = state.f;
  return sortImages(images.filter((r) =>
    (f.distro === ALL || r.distro === f.distro) && (f.version === ALL || r.version === f.version) &&
    (f.arch === ALL || r.arch === f.arch) && f.variants.includes(r.variant)));
}

// ------------------------------------------------------------------ metrics
function findings(r, scanner, sevs) {
  if (r[`${scanner}_status`] !== "ok") return null;
  let total = 0;
  for (const s of sevs) {
    if (!num(r[`${scanner}_${s}`])) return null;
    total += r[`${scanner}_${s}`];
  }
  return total;
}
const fixable = (r, scanner) => (r[`${scanner}_status`] === "ok" && num(r[`${scanner}_fix_fixed`]) ? r[`${scanner}_fix_fixed`] : null);

function sevNote() {
  const s = state.f.severities;
  return s.length === SEVERITIES.length ? "all severities" : s.length ? s.join(", ") : "no severity selected";
}

// ------------------------------------------------------------------ charts (SVG DOM)
function legend(items) {
  return el("ul", { class: "legend", "aria-hidden": "true" }, items.map(([cls, text]) => el("li", {}, el("span", { class: `sw ${cls}` }), text)));
}

function barChart(title, items, fmt) {
  // items: [{label, value|null, cls, note}]
  const lw = 230, bw = 380, rh = 22, top = 8;
  const max = Math.max(1, ...items.filter((i) => num(i.value)).map((i) => i.value));
  const h = top + rh * items.length + 8;
  const s = svg("svg", { viewBox: `0 0 ${lw + bw + 110} ${h}`, role: "img", "aria-label": title });
  s.append(svg("title", {}, title));
  s.append(svg("line", { class: "axis", x1: lw, y1: top, x2: lw, y2: top + rh * items.length }));
  items.forEach((it, i) => {
    const y = top + i * rh;
    s.append(svg("text", { x: lw - 6, y: y + 15, "text-anchor": "end" }, it.label));
    if (!num(it.value)) {
      s.append(svg("text", { class: "nm-t", x: lw + 6, y: y + 15 }, it.note));
      return;
    }
    const w = Math.round((bw * it.value / max) * 10) / 10;
    s.append(svg("rect", { class: it.cls, x: lw, y: y + 4, width: w, height: rh - 8 }, svg("title", {}, `${it.label}: ${fmt(it.value)}`)));
    s.append(svg("text", { x: lw + w + 5, y: y + 15 }, fmt(it.value)));
  });
  return el("div", { class: "chart" }, s);
}

function stackedChart(title, items, sevs) {
  // items: [{label, counts|null, note}]
  const lw = 230, bw = 380, rh = 22, top = 8;
  const totals = items.filter((i) => i.counts).map((i) => sevs.reduce((a, s) => a + i.counts[s], 0));
  const max = Math.max(1, ...totals);
  const s = svg("svg", { viewBox: `0 0 ${lw + bw + 110} ${top + rh * items.length + 8}`, role: "img", "aria-label": title });
  s.append(svg("title", {}, title));
  s.append(svg("line", { class: "axis", x1: lw, y1: top, x2: lw, y2: top + rh * items.length }));
  items.forEach((it, i) => {
    const y = top + i * rh;
    s.append(svg("text", { x: lw - 6, y: y + 15, "text-anchor": "end" }, it.label));
    if (!it.counts) {
      s.append(svg("text", { class: "nm-t", x: lw + 6, y: y + 15 }, it.note));
      return;
    }
    let x = lw, total = 0;
    for (const sev of sevs) {
      const w = (bw * it.counts[sev]) / max;
      total += it.counts[sev];
      if (w > 0) s.append(svg("rect", { class: `sev-${sev}`, x: x.toFixed(1), y: y + 4, width: w.toFixed(1), height: rh - 8 }, svg("title", {}, `${sev}: ${it.counts[sev]}`)));
      x += w;
    }
    s.append(svg("text", { x: (x + 5).toFixed(1), y: y + 15 }, String(total)));
  });
  return el("div", { class: "chart" }, s);
}

function lineChart(title, xlabels, series, markers, fmt) {
  // series: [{name, cls, values: [v|null], digestChanges: Set(index)}]; markers: [{i, text}]
  const left = 76, top = 10, pw = 560, ph = 170, n = xlabels.length;
  const vals = series.flatMap((s) => s.values.filter(num));
  const max = Math.max(1, ...vals);
  const px = (i) => left + (n === 1 ? pw / 2 : (pw * i) / (n - 1));
  const py = (v) => top + ph - (ph * v) / max;
  const s = svg("svg", { viewBox: `0 0 ${left + pw + 30} ${top + ph + 46}`, role: "img", "aria-label": title });
  s.append(svg("title", {}, title));
  for (let k = 0; k <= 4; k++) {
    const y = top + (ph * k) / 4;
    s.append(svg("line", { class: "grid", x1: left, y1: y, x2: left + pw, y2: y }));
    s.append(svg("text", { class: "muted", x: left - 6, y: y + 4, "text-anchor": "end" }, fmt((max * (4 - k)) / 4)));
  }
  xlabels.forEach((t, i) => s.append(svg("text", { class: "muted", x: px(i), y: top + ph + 16, "text-anchor": "middle" }, t)));
  for (const m of markers) {
    s.append(svg("line", { class: "axis", x1: px(m.i), y1: top, x2: px(m.i), y2: top + ph, "stroke-dasharray": "4 3" }));
    const right = px(m.i) > left + pw * 0.6; // keep labels near the right edge inside the chart
    s.append(svg("text", { class: "muted", x: px(m.i) + (right ? -3 : 3), y: top + ph + 32, "text-anchor": right ? "end" : "start" }, m.text));
  }
  for (const se of series) {
    let seg = [];
    const flush = () => {
      if (seg.length > 1) s.append(svg("polyline", { class: `ln ${se.cls}`, points: seg.join(" "), fill: "none", "stroke-width": 2 }));
      seg = [];
    };
    se.values.forEach((v, i) => (num(v) ? seg.push(`${px(i).toFixed(1)},${py(v).toFixed(1)}`) : flush()));
    flush();
    se.values.forEach((v, i) => {
      if (!num(v)) return;
      const tip = svg("title", {}, `${se.name} · ${xlabels[i]}: ${fmt(v)}${se.digestChanges.has(i) ? " · digest changed" : ""}`);
      s.append(se.digestChanges.has(i)
        ? svg("path", { class: se.cls, d: `M${px(i).toFixed(1)} ${(py(v) - 6).toFixed(1)}l6 6-6 6-6-6z` }, tip)
        : svg("circle", { class: se.cls, cx: px(i).toFixed(1), cy: py(v).toFixed(1), r: 3.5 }, tip));
    });
  }
  return el("div", { class: "chart" }, s);
}

function dataTable(caption, head, rows) {
  return el("div", { class: "scroll" }, el("table", {},
    el("caption", { class: "sr-only" }, caption),
    el("thead", {}, el("tr", {}, head.map((h) => el("th", { scope: "col" }, h)))),
    el("tbody", {}, rows.map((cells) => el("tr", {}, cells.map((c, i) =>
      i === 0 ? el("th", { scope: "row" }, c) : el("td", { class: typeof c === "string" && /^-?[\d.]+( MB)?$/.test(c) ? "n" : null }, c)))))));
}
const withTable = (chart, caption, head, rows) =>
  el("div", {}, chart, el("details", {}, el("summary", {}, "Show as a table"), dataTable(caption, head, rows)));

// ------------------------------------------------------------------ sections
function runFacts(run) {
  const latestRun = state.runs[state.runs.length - 1];
  const fr = freshness(latestRun);
  const tools = run.tools && typeof run.tools === "object" ? Object.entries(run.tools).sort().map(([k, v]) => `${k} ${str(v)}`).join(", ") : "";
  const db = run.databases || {};
  const facts = [
    ["Latest successful benchmark", el("span", {}, `${latestRun.started_at} `, el("span", { class: `badge ${fr.cls}` }, fr.text))],
    ["Viewing run", `${run.run_id}${run === latestRun ? " (latest)" : " (historical)"}`],
    ["Run status", run.status === "complete" ? "complete" : el("span", { class: "badge bad" }, str(run.status) || "unknown")],
    ["Images", String(run.images.length)],
    ["Scanner versions", tools || "unknown"],
    ["Grype DB built", str(db.grype_built) || "unknown"],
    ["Trivy DB updated", str(db.trivy_updated_at) || "unknown"],
    ["Commit", el("span", { class: "mono" }, str(run.commit) || "unknown")],
  ];
  $("run-facts").replaceChildren(...facts.map(([k, v]) => el("div", {}, el("dt", {}, k), el("dd", {}, v))));
}

function cmpCell(b, c, fmt) {
  if (!num(b) || !num(c)) return el("span", { class: "same" }, "n/a");
  if (b === c) return el("span", { class: "same" }, "same");
  const better = c < b;
  const pct = b === 0 ? "" : ` (${Math.abs(((c - b) / b) * 100).toFixed(1)}%)`;
  return el("span", { class: better ? "better" : "worse" }, `${better ? "better" : "worse"} ${c < b ? "−" : "+"}${fmt(Math.abs(c - b))}${pct}`);
}

function renderCompare(run) {
  const f = state.f;
  const imgs = filtered(run.images);
  const by = new Map(run.images.map((r) => [imgKey(r), r]));
  const targets = [...new Set(imgs.map((r) => `${r.distro}|${r.version}|${r.arch}`))];
  const ints = (v) => String(Math.round(v));
  const cards = [];
  for (const t of targets) {
    const [d, v, a] = t.split("|");
    for (const [bv, cv, title] of PAIRS) {
      if (!f.variants.includes(bv) || !f.variants.includes(cv)) continue;
      const b = by.get(`${t}|${bv}`), c = by.get(`${t}|${cv}`);
      if (!b || !c) continue;
      const metrics = [
        ["Compressed size", (r) => r.compressed_size_bytes, (x) => mb(x), (x) => mb(x), null],
        ["Installed packages", (r) => r.packages_total, ints, ints, "packages_status"],
        [`Findings, ${SCANNERS[f.scanner]} (${sevNote()})`, (r) => findings(r, f.scanner, f.severities), ints, ints, `${f.scanner}_status`],
        [`Fixable, ${SCANNERS[f.scanner]}`, (r) => fixable(r, f.scanner), ints, ints, `${f.scanner}_status`],
        ["setuid + setgid files", (r) => (num(r.setuid_count) && num(r.setgid_count) ? r.setuid_count + r.setgid_count : null), ints, ints, "hardening_status"],
      ];
      const rows = metrics.map(([name, get, fmt, dfmt, sk]) => {
        const bvv = get(b), cvv = get(c);
        return [name, num(bvv) ? fmt(bvv) : nmSpan(notMeasured(b, sk)), num(cvv) ? fmt(cvv) : nmSpan(notMeasured(c, sk)), cmpCell(bvv, cvv, dfmt)];
      });
      const official = b.status === "unavailable" && !b.ref ? el("p", { class: "note" }, `No official ${bv} image is published for ${d} ${v}.`) : null;
      cards.push(el("div", { class: "card" }, el("h3", {}, `${d} ${v} · linux/${a}`), el("p", { class: "note" }, `${title}: official = ${bv}, hardened = ${cv}`),
        official || dataTable(`${title}, ${d} ${v} linux/${a}, run ${run.run_id}`, ["Metric", "Official", "Hardened", "Change"], rows)));
    }
  }
  $("compare").replaceChildren(cards.length ? el("div", { class: "cards wide" }, cards) : el("p", { class: "note" }, "Select an official and its hardened variant (for example upstream-minimal and hardened-micro) to compare them."));
}

function renderVulns(run) {
  const f = state.f;
  const imgs = filtered(run.images);
  const sevs = f.severities;
  const arches = [...new Set(imgs.map((r) => r.arch))];
  const out = [legend(sevs.map((s) => [`sev-${s}`, s]))];
  for (const a of arches) {
    const ar = imgs.filter((r) => r.arch === a);
    const title = `Findings by severity, ${SCANNERS[f.scanner]}, linux/${a}, run ${run.run_id} (${run.started_at.slice(0, 10)}), count`;
    const items = ar.map((r) => {
      const ok = r[`${f.scanner}_status`] === "ok" && sevs.every((s) => num(r[`${f.scanner}_${s}`]));
      return { label: label(r), counts: ok ? Object.fromEntries(sevs.map((s) => [s, r[`${f.scanner}_${s}`]])) : null, note: notMeasured(r, `${f.scanner}_status`) };
    });
    out.push(el("h3", {}, `linux/${a}`), withTable(stackedChart(title, items, sevs), title, ["Image", ...sevs, "Fixable"],
      ar.map((r, i) => [label(r), ...sevs.map((s) => (items[i].counts ? String(items[i].counts[s]) : nmSpan(items[i].note))), num(fixable(r, f.scanner)) ? String(fixable(r, f.scanner)) : nmSpan(items[i].note)])));
    const fx = `Fixable findings, ${SCANNERS[f.scanner]}, linux/${a}, run ${run.run_id}, count`;
    out.push(el("p", { class: "note" }, `Fixable findings (the distribution publishes a fixed version), ${SCANNERS[f.scanner]}, linux/${a}:`),
      barChart(fx, ar.map((r) => ({ label: label(r), value: fixable(r, f.scanner), cls: `v-${r.variant}`, note: notMeasured(r, `${f.scanner}_status`) })), String));
  }
  if (!sevs.length) out.push(el("p", { class: "note" }, "No severity selected."));
  $("vulns").replaceChildren(...(imgs.length ? out : [el("p", { class: "note" }, "No images match the filters.")]));
}

function renderSize(run) {
  const imgs = filtered(run.images);
  const out = [legend(VARIANTS.filter((v) => state.f.variants.includes(v)).map((v) => [`v-${v}`, v]))];
  for (const a of new Set(imgs.map((r) => r.arch))) {
    const ar = imgs.filter((r) => r.arch === a);
    const t1 = `Compressed image size, linux/${a}, run ${run.run_id} (${run.started_at.slice(0, 10)}), MB (10^6 bytes)`;
    const t2 = `Installed packages, linux/${a}, run ${run.run_id}, count (syft)`;
    out.push(el("h3", {}, `linux/${a}`),
      withTable(barChart(t1, ar.map((r) => ({ label: label(r), value: r.compressed_size_bytes, cls: `v-${r.variant}`, note: notMeasured(r, null) })), mb), t1,
        ["Image", "Compressed", "Uncompressed", "Layers"], ar.map((r) => [label(r), mb(r.compressed_size_bytes) || nmSpan(notMeasured(r, null)), mb(r.uncompressed_size_bytes) || nmSpan("not measured"), num(r.layer_count) ? String(r.layer_count) : nmSpan("not measured")])),
      withTable(barChart(t2, ar.map((r) => ({ label: label(r), value: r.packages_total, cls: `v-${r.variant}`, note: notMeasured(r, "packages_status") })), String), t2,
        ["Image", "Total", "OS", "Application"], ar.map((r) => [label(r), ...["packages_total", "packages_os", "packages_application"].map((k) => (num(r[k]) ? String(r[k]) : nmSpan(notMeasured(r, "packages_status"))))])));
  }
  $("size").replaceChildren(...(imgs.length ? out : [el("p", { class: "note" }, "No images match the filters.")]));
}

function yesNo(v) {
  if (v === true) return "yes";
  if (v === false) return "no";
  if (Array.isArray(v)) return v.length ? v.join(", ") : "none";
  if (num(v)) return String(v);
  return nmSpan("not measured");
}

function renderHardening(run) {
  const imgs = filtered(run.images);
  const rows = imgs.map((r) => r.hardening_status !== "ok"
    ? [label(r) + ` · linux/${r.arch}`, nmSpan(notMeasured(r, "hardening_status")), "", "", "", "", "", ""]
    : [label(r) + ` · linux/${r.arch}`, yesNo(r.runs_as_root), yesNo(r.shells), yesNo(r.package_managers), yesNo(r.network_tools),
      `${yesNo(r.setuid_count)} / ${yesNo(r.setgid_count)}`, yesNo(r.root_locked), yesNo(r.package_metadata_present)]);
  $("hardening").replaceChildren(imgs.length
    ? dataTable(`Runtime hardening, run ${run.run_id} (${run.started_at.slice(0, 10)})`,
      ["Image", "Runs as root", "Shells", "Package managers", "Network tools", "setuid / setgid files", "Root locked", "Package metadata kept"], rows)
    : el("p", { class: "note" }, "No images match the filters."));
}

function renderSupply(run) {
  const imgs = filtered(run.images);
  const st = (v) => (str(v) ? el("span", { class: v === "verified" ? "better" : v === "failed" || v === "error" ? "worse" : null }, v) : nmSpan("not measured"));
  const rows = imgs.map((r) => [label(r) + ` · linux/${r.arch}`, st(r.signature), str(r.signature_identity_policy) || "-", st(r.sbom_attestation), st(r.provenance), st(r.in_index_attestations)]);
  $("supply").replaceChildren(imgs.length
    ? dataTable(`Signature and attestation verification, run ${run.run_id}`, ["Image", "Cosign signature", "Identity policy", "SBOM attestation", "Provenance", "In-index attestations"], rows)
    : el("p", { class: "note" }, "No images match the filters."));
}

function runChanges(prev, cur) {
  const out = [];
  const tools = new Set([...Object.keys(prev.tools || {}), ...Object.keys(cur.tools || {})]);
  for (const t of [...tools].sort()) if ((prev.tools || {})[t] !== (cur.tools || {})[t]) out.push(`${t} ${str((prev.tools || {})[t]) || "?"} → ${str((cur.tools || {})[t]) || "?"}`);
  const pd = prev.databases || {}, cd = cur.databases || {};
  if (pd.grype_built !== cd.grype_built) out.push("grype DB");
  if (pd.trivy_updated_at !== cd.trivy_updated_at) out.push("trivy DB");
  return out;
}

// x-axis labels: the date, plus the time when two runs share a date
function runLabels(runs) {
  const days = runs.map((r) => r.started_at.slice(0, 10));
  return runs.map((r, i) => (days.indexOf(days[i]) !== days.lastIndexOf(days[i]) ? r.started_at.slice(5, 16).replace("T", " ") : days[i]));
}

const digestMoved = (a, b) => Boolean(a && b && str(a.platform_digest) && str(b.platform_digest) && a.platform_digest !== b.platform_digest);
const findImage = (run, k) => run.images.find((x) => imgKey(x) === k);

function trendChangeRows(runs, keys, xl) {
  const rows = [];
  for (let i = 1; i < runs.length; i++) {
    const moved = [...keys.keys()].filter((k) => digestMoved(findImage(runs[i - 1], k), findImage(runs[i], k)))
      .map((k) => { const b = findImage(runs[i], k); return label(b) + ` · ${b.arch}`; });
    rows.push([`${xl[i]} · ${runs[i].run_id}`, runChanges(runs[i - 1], runs[i]).join(", ") || "none", moved.join("; ") || "none"]);
  }
  return rows;
}

// one series per selected variant of a target, dropped when it has no measured value
function trendSeries(runs, t, get) {
  return VARIANTS.filter((vv) => state.f.variants.includes(vv)).map((vv) => {
    const k = `${t}|${vv}`;
    const values = runs.map((run) => { const r = findImage(run, k); return r ? get(r) : null; });
    const digestChanges = new Set();
    for (let i = 1; i < runs.length; i++) if (digestMoved(findImage(runs[i - 1], k), findImage(runs[i], k))) digestChanges.add(i);
    return { name: vv, cls: `v-${vv}`, values, digestChanges };
  }).filter((s) => s.values.some(num));
}

function renderTrends() {
  const f = state.f;
  const runs = state.runs;
  const xl = runLabels(runs);
  const markers = [];
  for (let i = 1; i < runs.length; i++) {
    const c = runChanges(runs[i - 1], runs[i]);
    if (c.length) markers.push({ i, text: c.join(", ") });
  }
  const keys = new Map();
  for (const run of runs) for (const r of filtered(run.images)) keys.set(imgKey(r), r);
  const targets = [...new Set([...keys.values()].map((r) => `${r.distro}|${r.version}|${r.arch}`))].sort();
  const metrics = [
    [`Findings, ${SCANNERS[f.scanner]} (${sevNote()}), count`, (r) => findings(r, f.scanner, f.severities), (v) => String(Math.round(v))],
    ["Compressed image size, MB", (r) => (num(r.compressed_size_bytes) ? r.compressed_size_bytes : null), (v) => mb(v)],
    ["Installed packages, count", (r) => (num(r.packages_total) ? r.packages_total : null), (v) => String(Math.round(v))],
  ];
  const out = [legend(VARIANTS.filter((v) => f.variants.includes(v)).map((v) => [`v-${v}`, v]))];
  const changeRows = trendChangeRows(runs, keys, xl);
  for (const t of targets) {
    const [d, v, a] = t.split("|");
    const cards = [];
    for (const [title, get, fmt] of metrics) {
      const series = trendSeries(runs, t, get);
      if (!series.length) continue;
      const full = `${title}, ${d} ${v} linux/${a}, ${runs.length} run(s) ${xl[0]} to ${xl[xl.length - 1]}`;
      cards.push(el("div", { class: "card" }, el("h3", {}, title),
        withTable(lineChart(full, xl, series, markers, fmt), full, ["Variant", ...xl],
          series.map((s) => [s.name, ...s.values.map((x) => (num(x) ? fmt(x) : nmSpan("not measured")))]))));
    }
    if (cards.length) out.push(el("h3", {}, `${d} ${v} · linux/${a}`), el("div", { class: "cards wide" }, cards));
  }
  if (runs.length > 1) out.push(dataTable("Changes between consecutive runs (filtered images)", ["Run", "Scanner / DB changes", "Image digests changed"], changeRows));
  else out.push(el("p", { class: "note" }, "Only one run has been published so far; trends need at least two."));
  $("trends").replaceChildren(...out);
}

function renderLinks() {
  const L = (state.index && state.index.links) || {};
  const items = [];
  const add = (href, text, note) => href && items.push(el("li", {}, el("a", { href }, text), note ? ` - ${note}` : ""));
  add(safeLink(L.methodology), "Methodology", "what is measured, fairness controls, limitations");
  add(safeLink(L.operations), "Benchmark operations", "workflow, retention, costs");
  const ci = state.latest && state.latest.run && state.latest.run.ci;
  add(ci && safeLink(ci.run_url), "Workflow run of the latest benchmark", "raw scanner evidence as artifacts, kept 30 days");
  add(safeLink(L.workflow), "All benchmark workflow runs", null);
  if (state.index && state.index.state === "ok") {
    const files = Array.isArray(state.index.files) ? state.index.files : [];
    if (files.includes("latest.json")) add("data/latest.json", "latest.json", "latest run, schema-validated (results.schema.json)");
    if (files.includes("latest.csv")) add("data/latest.csv", "latest.csv", "one row per image");
    if (files.includes("summary.md")) add("data/summary.md", "summary.md", "latest run, full Markdown tables");
    add("data/history.jsonl", "history.jsonl", "one line per published run (metrics per image)");
    add("charts/report.md", "report.md", "Markdown report with the SVG charts");
  }
  add(safeLink(L.repository), "Source repository", null);
  $("links").replaceChildren(...items);
}

function render() {
  const run = currentRun();
  const latestRun = state.runs[state.runs.length - 1];
  $("banners").replaceChildren();
  if (state.index.preview) banner("warn", "Development preview", [String(state.index.preview)]);
  const fr = freshness(latestRun);
  if (fr.cls !== "fresh") banner("warn", "Data is not current", [`The latest successful benchmark is from ${latestRun.started_at} (${fr.text}); the benchmark normally runs weekly.`]);
  if (run !== latestRun) banner("info", `Showing historical run ${run.run_id}`, ["Select the latest run to see current results."]);
  if (run.status !== "complete") banner("error", "Incomplete run", ["Some metrics of this run were not measured; they are marked as such."]);
  runFacts(run);
  for (const id of ["run", "filters", "s-compare", "s-vulns", "s-size", "s-hardening", "s-supply", "s-trends"]) $(id).hidden = false;
  renderCompare(run);
  renderVulns(run);
  renderSize(run);
  renderHardening(run);
  renderSupply(run);
  renderTrends();
  renderLinks();
}

// ------------------------------------------------------------------ theme
function initTheme() {
  const modes = ["auto", "light", "dark"];
  let mode = "auto";
  try { mode = modes.includes(localStorage.getItem("theme")) ? localStorage.getItem("theme") : "auto"; } catch { /* storage unavailable */ }
  const apply = () => {
    if (mode === "auto") document.documentElement.removeAttribute("data-theme");
    else document.documentElement.setAttribute("data-theme", mode);
    $("theme").textContent = `Theme: ${mode === "auto" ? "automatic" : mode}`;
  };
  $("theme").addEventListener("click", () => {
    mode = modes[(modes.indexOf(mode) + 1) % modes.length];
    try { localStorage.setItem("theme", mode); } catch { /* storage unavailable */ }
    apply();
  });
  apply();
}

// ------------------------------------------------------------------ start
function done(st) {
  document.documentElement.dataset.state = st; // ready | empty | invalid | error (used by the browser tests)
}

async function main() {
  initTheme();
  try {
    state.index = JSON.parse(await fetchText("data/index.json"));
  } catch (e) {
    banner("error", "Benchmark data could not be loaded", [String(e.message || e)]);
    renderLinks();
    return done("error");
  }
  if (state.index.state === "empty") {
    banner("info", "No benchmark results published yet", ["The first complete weekly run will appear here. Nothing is shown until real, validated results exist."]);
    renderLinks();
    return done("empty");
  }
  if (state.index.state !== "ok") {
    banner("error", "Published benchmark data failed validation", (state.index.errors || []).map(String));
    renderLinks();
    return done("invalid");
  }
  try {
    state.runs = parseHistory(await fetchText("data/history.jsonl"));
    if (!state.runs.length) throw new Error("history.jsonl contains no runs");
  } catch (e) {
    banner("error", "Benchmark history is missing or invalid", [String(e.message || e)]);
    renderLinks();
    return done("error");
  }
  const files = Array.isArray(state.index.files) ? state.index.files : [];
  if (files.includes("latest.json")) {
    try { state.latest = JSON.parse(await fetchText("data/latest.json")); } catch { state.latest = null; }
  }
  state.f = { run: state.runs[state.runs.length - 1].run_id, distro: ALL, version: ALL, arch: ALL, scanner: "grype", variants: VARIANTS.slice(), severities: SEVERITIES.slice() };
  buildFilters();
  $("filters").addEventListener("change", (ev) => {
    readFilters();
    if (ev.target.id === "f-run" || ev.target.id === "f-distro") buildFilters();
    render();
  });
  render();
  done("ready");
}

main();
