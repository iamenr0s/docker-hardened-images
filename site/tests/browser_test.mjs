// Browser tests for the dashboard, driven over the Chrome DevTools Protocol with Node's built-in
// WebSocket: no npm dependencies. Serves each site under a GitHub Pages-style subpath.
//
//   CHROME=/path/to/chrome node site/tests/browser_test.mjs <fixture sites dir> <screenshot dir> [real site dir]
//
// <fixture sites dir> comes from site/tests/make_fixture_sites.py (SYNTHETIC data only).
import { spawn } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";

const [sitesDir, shotDir, realDir] = process.argv.slice(2);
const CHROME = process.env.CHROME;
if (!sitesDir || !shotDir || !CHROME) {
  console.error("usage: CHROME=... node browser_test.mjs <sites dir> <screenshot dir> [real site dir]");
  process.exit(2);
}
const PREFIX = "/docker-hardened-images/";
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".jsonl": "application/x-ndjson", ".svg": "image/svg+xml", ".md": "text/markdown", ".csv": "text/csv" };
const results = [];
const check = (name, ok, detail = "") => {
  results.push({ name, ok: !!ok });
  console.log(`${ok ? "ok  " : "FAIL"} ${name}${!ok && detail ? ` -- ${detail}` : ""}`);
};

// ------------------------------------------------------------------ static server (subpath only)
const roots = {};
const requests = [];
const server = http.createServer((req, res) => {
  const url = new URL(req.url, "http://x");
  requests.push(url.pathname);
  const m = url.pathname.startsWith(PREFIX) ? url.pathname.slice(PREFIX.length).match(/^([\w-]+)\/(.*)$/) : null;
  const root = m && roots[m[1]];
  const rel = m ? (m[2] === "" ? "index.html" : decodeURIComponent(m[2])) : null;
  const file = root && path.resolve(root, rel);
  if (!file || !file.startsWith(path.resolve(root) + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
    res.writeHead(404).end("not found");
    return;
  }
  res.writeHead(200, { "content-type": TYPES[path.extname(file)] || "application/octet-stream" }).end(fs.readFileSync(file));
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const base = `http://127.0.0.1:${server.address().port}${PREFIX}`;

// ------------------------------------------------------------------ chrome + CDP
const profile = fs.mkdtempSync(path.join(os.tmpdir(), "dash-test-"));
// CHROME_NO_SANDBOX=1 only where the OS blocks Chromium's sandbox (e.g. Ubuntu's AppArmor userns
// restriction); the pages under test are local files with synthetic data.
const flags = ["--headless", "--no-first-run", "--disable-gpu", "--remote-debugging-port=0", `--user-data-dir=${profile}`];
if (process.env.CHROME_NO_SANDBOX === "1") flags.push("--no-sandbox");
const chrome = spawn(CHROME, [...flags, "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const wsUrl = await new Promise((resolve, reject) => {
  let buf = "";
  chrome.stderr.on("data", (d) => {
    buf += d;
    const m = buf.match(/DevTools listening on (ws:\/\/\S+)/);
    if (m) resolve(m[1]);
  });
  // GitHub runners occasionally need more than 15 s to start Chrome (PR #312, first attempt)
  setTimeout(() => reject(new Error("chrome did not start within 60 s")), 60000);
});
const ws = new WebSocket(wsUrl);
await new Promise((r) => ws.addEventListener("open", r));
let seq = 0;
const pending = new Map();
const listeners = [];
ws.addEventListener("message", (ev) => {
  const msg = JSON.parse(ev.data);
  if (msg.id && pending.has(msg.id)) {
    const { resolve, reject } = pending.get(msg.id);
    pending.delete(msg.id);
    msg.error ? reject(new Error(msg.error.message)) : resolve(msg.result);
  } else if (msg.method) listeners.forEach((l) => l(msg));
});
const send = (method, params = {}, sessionId) =>
  new Promise((resolve, reject) => {
    const id = ++seq;
    pending.set(id, { resolve, reject });
    ws.send(JSON.stringify({ id, method, params, sessionId }));
  });

const { targetId } = await send("Target.createTarget", { url: "about:blank" });
const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
const S = (method, params) => send(method, params, sessionId);
const consoleErrors = [];
listeners.push((m) => {
  if (m.sessionId !== sessionId) return;
  if (m.method === "Runtime.exceptionThrown") consoleErrors.push(m.params.exceptionDetails.text);
  if (m.method === "Runtime.consoleAPICalled" && m.params.type === "error") consoleErrors.push(JSON.stringify(m.params.args.map((a) => a.value)));
  if (m.method === "Log.entryAdded" && ["error", "warning"].includes(m.params.entry.level)) consoleErrors.push(m.params.entry.text);
});
await S("Runtime.enable");
await S("Page.enable");
await S("Log.enable");

const evaluate = async (expression) => {
  const r = await S("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(`${expression}: ${r.exceptionDetails.text} ${JSON.stringify(r.exceptionDetails.exception?.description)}`);
  return r.result.value;
};
// Run fn in the page with args passed as CDP call arguments, never spliced into source text.
const call = async (fn, ...args) => {
  const { result: g } = await S("Runtime.evaluate", { expression: "globalThis" });
  const r = await S("Runtime.callFunctionOn", { objectId: g.objectId, functionDeclaration: fn.toString(), arguments: args.map((value) => ({ value })), returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(`${fn.name || "call"}: ${r.exceptionDetails.text} ${JSON.stringify(r.exceptionDetails.exception?.description)}`);
  return r.result.value;
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function open(site, root) {
  roots[site] = root;
  consoleErrors.length = 0;
  requests.length = 0;
  await S("Page.navigate", { url: `${base}${site}/` });
  for (let i = 0; i < 100; i++) {
    await sleep(100);
    const st = await evaluate("document.documentElement.dataset.state || ''").catch(() => "");
    if (st) return st;
  }
  return "timeout";
}
async function viewport(width, height, mobile = false) {
  await S("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile });
}
async function scheme(value) {
  await S("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value }] });
}
async function shot(name) {
  const { data } = await S("Page.captureScreenshot", { format: "png", captureBeyondViewport: true });
  fs.mkdirSync(shotDir, { recursive: true });
  fs.writeFileSync(path.join(shotDir, `${name}.png`), Buffer.from(data, "base64"));
}
const set = (id, value) => call((id, value) => { const e = document.getElementById(id); e.value = value; e.dispatchEvent(new Event("change", { bubbles: true })); }, id, value);
const tick = (name, value, on) => call((name, value, on) => { const e = [...document.querySelectorAll("input")].find((x) => x.name === name && x.value === value); e.checked = on; e.dispatchEvent(new Event("change", { bubbles: true })); }, name, value, on);
const count = (sel) => call((sel) => document.querySelectorAll(sel).length, sel);
const text = (sel) => call((sel) => (document.querySelector(sel) || {}).textContent || "", sel);
const bannerText = () => text("#banners");

// in-page accessibility and contrast probes
const A11Y = `(() => {
  const issues = [];
  if (!document.documentElement.lang) issues.push("html lang missing");
  document.querySelectorAll("select, input").forEach((c) => { if (!c.labels || !c.labels.length) issues.push("unlabelled control " + (c.id || c.name)); });
  document.querySelectorAll("svg[role=img]").forEach((s) => { if (!s.getAttribute("aria-label")) issues.push("svg without aria-label"); });
  document.querySelectorAll("button").forEach((b) => { if (!b.textContent.trim() && !b.getAttribute("aria-label")) issues.push("button without name"); });
  if (document.querySelectorAll("h1").length !== 1) issues.push("h1 count " + document.querySelectorAll("h1").length);
  let last = 1;
  document.querySelectorAll("main h1, main h2, main h3, main h4").forEach((h) => { if (h.offsetParent === null) return; const l = +h.tagName[1]; if (l > last + 1) issues.push("heading skip to " + h.tagName + " " + h.textContent); last = l; });
  document.querySelectorAll("th").forEach((t) => { if (!t.getAttribute("scope")) issues.push("th without scope"); });
  return issues;
})()`;
const CONTRAST = `(() => {
  const rgb = (c) => (c.match(/[\\d.]+/g) || []).map(Number);
  const lum = ([r, g, b]) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const bg = (e) => { for (; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c.length === 3 || (c.length === 4 && c[3] > 0)) return c.slice(0, 3); } return [255, 255, 255]; };
  const worst = [];
  const els = [...document.querySelectorAll("body *")].filter((e) => e.offsetParent !== null && [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) && !(e instanceof SVGElement));
  for (const e of els) {
    const a = lum(rgb(getComputedStyle(e).color).slice(0, 3)), b = lum(bg(e));
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    if (ratio < 4.5) worst.push(e.tagName + "." + e.className + " " + ratio.toFixed(2) + " '" + e.textContent.trim().slice(0, 30) + "'");
  }
  return worst.slice(0, 10);
})()`;

// ------------------------------------------------------------------ tests
try {
  await viewport(1280, 900);
  await scheme("light");

  // ---- synthetic, complete history
  let st = await open("ok", path.join(sitesDir, "ok"));
  check("ok: renders", st === "ready", st);
  check("ok: no console errors or CSP violations", consoleErrors.length === 0, consoleErrors.join(" | "));
  check("ok: every request stays under the Pages subpath", requests.every((p) => p.startsWith(`${PREFIX}ok/`)), requests.join(", "));
  check("ok: preview banner shown", (await bannerText()).includes("SYNTHETIC test fixture"));
  check("ok: stale data flagged", (await bannerText()).includes("Data is not current"));
  check("ok: injection rendered as text, never executed", (await evaluate("window.__pwned === undefined && document.querySelectorAll('img').length === 0")) && (await bannerText()).includes('<img src=x onerror="window.__pwned=1">'));
  check("ok: all 16 images in the hardening table", (await count("#hardening tbody tr")) === 16);
  check("ok: version filter disabled until a distro is chosen", await evaluate("document.getElementById('f-version').disabled"));
  check("ok: comparison cards (2 targets x 2 arches x 2 pairs)", (await count("#compare .card")) === 8);
  check("ok: unfavourable results are labelled worse", (await count("#compare .worse")) > 0 && (await count("#compare .better")) > 0);
  check("ok: failed metric shown as not measured", (await text("#vulns")).includes("not measured (failed)"));
  check("ok: history trends drawn", (await count("#trends svg")) >= 3);
  check("ok: digest change marked (diamond)", (await count("#trends svg path")) > 0);
  check("ok: scanner/DB change marked (dashed line)", (await count("#trends line[stroke-dasharray]")) > 0);
  check("ok: tool change listed in the changes table", (await text("#trends")).includes("grype v0.1.0 → v0.2.0"));
  let issues = await evaluate(A11Y);
  check("ok: accessibility probes (labels, names, headings, table scopes)", issues.length === 0, issues.join("; "));
  let low = await evaluate(CONTRAST);
  check("ok: text contrast >= 4.5:1 (light)", low.length === 0, low.join("; "));
  await shot("synthetic-desktop-light");

  await set("f-distro", "alpha");
  check("filter distro: 8 rows", (await count("#hardening tbody tr")) === 8);
  check("filter distro: version select enabled", !(await evaluate("document.getElementById('f-version').disabled")));
  await set("f-arch", "arm64");
  check("filter arch: 4 rows", (await count("#hardening tbody tr")) === 4);
  await tick("variant", "hardened-full", false);
  check("filter variant: 3 rows", (await count("#hardening tbody tr")) === 3);
  check("filter variant: pair without both sides is not compared", (await count("#compare .card")) === 1);
  await tick("variant", "hardened-full", true);
  await set("f-distro", "beta");
  await set("f-scanner", "trivy");
  check("filter scanner: unsupported scanner is not measured, not zero", (await text("#vulns")).includes("not measured (unsupported)") && (await count("#vulns rect[class^=sev-]")) === 0);
  await set("f-scanner", "grype");
  check("filter scanner: grype bars present", (await count("#vulns rect[class^=sev-]")) > 0);
  for (const s of ["high", "medium", "low", "negligible", "unknown"]) await tick("severity", s, false);
  check("filter severity: only critical segments drawn", (await evaluate("[...document.querySelectorAll('#vulns rect[class^=sev-]')].every((r) => r.getAttribute('class') === 'sev-critical')")));
  check("filter severity: comparison names the severity", (await text("#compare")).includes("(critical)"));
  await set("f-run", "SYN-1");
  check("history selection: historical banner", (await bannerText()).includes("Showing historical run SYN-1"));
  check("history selection: run facts follow", (await text("#run-facts")).includes("SYN-1 (historical)"));

  // ---- themes and mobile
  st = await open("ok", path.join(sitesDir, "ok"));
  await scheme("dark");
  check("dark: follows prefers-color-scheme", (await evaluate("getComputedStyle(document.body).backgroundColor")) === "rgb(13, 17, 23)");
  low = await evaluate(CONTRAST);
  check("dark: text contrast >= 4.5:1", low.length === 0, low.join("; "));
  await shot("synthetic-desktop-dark");
  await evaluate("document.getElementById('theme').click()");
  check("theme toggle: light overrides a dark system", (await evaluate("getComputedStyle(document.body).backgroundColor")) === "rgb(255, 255, 255)");
  await evaluate("document.getElementById('theme').click()");
  check("theme toggle: dark", (await evaluate("document.documentElement.dataset.theme")) === "dark");
  await evaluate("document.getElementById('theme').click()");
  await scheme("light");
  await viewport(375, 812, true);
  await sleep(200);
  check("mobile: no horizontal page scroll at 375px", (await evaluate("document.documentElement.scrollWidth")) <= 375, String(await evaluate("document.documentElement.scrollWidth")));
  await shot("synthetic-mobile-light");
  await viewport(1280, 900);

  // ---- empty, invalid and corrupted data
  st = await open("empty", path.join(sitesDir, "empty"));
  check("empty: empty state", st === "empty" && (await bannerText()).includes("No benchmark results published yet"));
  check("empty: no results sections shown", (await evaluate("document.getElementById('filters').hidden && document.getElementById('s-vulns').hidden")));
  await shot("synthetic-empty");
  st = await open("invalid", path.join(sitesDir, "invalid"));
  check("invalid: failed-validation state, nothing rendered", st === "invalid" && (await bannerText()).includes("failed validation") && (await evaluate("document.getElementById('s-compare').hidden")));
  st = await open("broken-history", path.join(sitesDir, "broken-history"));
  check("corrupted history: error state, no numbers", st === "error" && (await bannerText()).includes("history is missing or invalid") && (await evaluate("document.getElementById('s-compare').hidden && window.__pwned === undefined")));
  await shot("synthetic-broken-history");

  // ---- real data (optional): render only, plus screenshots
  if (realDir) {
    st = await open("real", realDir);
    check("real data: renders without errors", st === "ready" && consoleErrors.length === 0, st + " " + consoleErrors.join(" | ") + " " + requests.join(","));
    issues = await evaluate(A11Y);
    check("real data: accessibility probes", issues.length === 0, issues.join("; "));
    await shot("real-desktop-light");
    await scheme("dark");
    await shot("real-desktop-dark");
    await scheme("light");
    await viewport(375, 812, true);
    await sleep(200);
    check("real data: no horizontal page scroll at 375px", (await evaluate("document.documentElement.scrollWidth")) <= 375);
    await shot("real-mobile");
  }
} catch (e) {
  check("test harness", false, e.stack);
} finally {
  ws.close();
  // wait for Chrome to exit: it keeps writing its profile until then (ENOTEMPTY on removal)
  const exited = chrome.exitCode !== null ? Promise.resolve() : new Promise((r) => chrome.once("exit", r));
  chrome.kill();
  await Promise.race([exited, sleep(5000)]);
  server.close();
  // Chrome's helper processes can outlive the browser and still write here; a leftover temp dir is not a test failure
  try {
    fs.rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 });
  } catch (e) {
    console.warn(`warning: could not remove ${profile}: ${e.code}`);
  }
}
const failed = results.filter((r) => !r.ok).length;
console.log(`\n${results.length} checks, ${failed} failed`);
process.exit(failed ? 1 : 0);
