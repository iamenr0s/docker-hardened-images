// Live dashboard check over the Chrome DevTools protocol: filters change what is shown,
// no console errors or exceptions, and every link on the page is collected for checking.
import { spawn } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const [, , CHROME, URL, OUT] = process.argv;
const profile = mkdtempSync(join(tmpdir(), "live-chk-"));
const chrome = spawn(CHROME, ["--headless=new", "--no-sandbox", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const wsBrowser = await new Promise((res, rej) => {
  let b = "";
  chrome.stderr.on("data", (d) => { b += d; const m = b.match(/DevTools listening on (ws:\/\/\S+)/); if (m) res(m[1]); });
  setTimeout(() => rej(new Error("chrome did not start")), 60000);
});
const port = new globalThis.URL(wsBrowser).port;
const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: "PUT" })).json();
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r));
let id = 0; const pend = new Map(); const problems = [];
ws.addEventListener("message", (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); }
  if (m.method === "Runtime.exceptionThrown") problems.push("exception: " + m.params.exceptionDetails.text);
  if (m.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(m.params.type)) problems.push(`console.${m.params.type}: ` + m.params.args.map((a) => a.value).join(" "));
  if (m.method === "Log.entryAdded" && ["error", "warning"].includes(m.params.entry.level)) problems.push(`log.${m.params.entry.level}: ${m.params.entry.text} ${m.params.entry.url || ""}`);
});
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (expr) => (await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true })).result.result.value;
// Run fn in the page with args passed as CDP call arguments, never spliced into source text
// (changed after live-dashboard-check.json, a condensed copy of this script's output at d050afd;
// rerun on 2026-12-02 with this version: same results on every condensed field).
const call = async (fn, ...args) => {
  const g = (await send("Runtime.evaluate", { expression: "globalThis" })).result.result;
  return (await send("Runtime.callFunctionOn", { objectId: g.objectId, functionDeclaration: fn.toString(), arguments: args.map((value) => ({ value })), awaitPromise: true, returnByValue: true })).result.result.value;
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
await send("Runtime.enable"); await send("Log.enable"); await send("Page.enable");
await send("Page.navigate", { url: URL });
for (let i = 0; i < 60 && !(await ev(`!!document.querySelector("#f-run option")`)); i++) await sleep(500);

// what the page shows: number of rendered SVG charts and table rows per section, and which images are listed
const snap = `(() => { const s = (id) => { const e = document.getElementById(id); return e ? { svg: e.querySelectorAll("svg").length, rows: e.querySelectorAll("tr").length, text: e.textContent.length } : null; };
  const t = document.body.textContent;
  return { summary: s("summary"), compare: s("compare"), vulns: s("vulns"), trends: s("trends"),
    distros: ["almalinux","debian","fedora","ubuntu"].filter(d => (document.getElementById("vulns")||document.body).textContent.includes(d)),
    arches: ["linux/amd64","linux/arm64"].filter(a => (document.getElementById("vulns")||document.body).textContent.includes(a)),
    scannerTitle: (t.match(/Findings by severity, ([^,]+)/)||[])[1] || null,
    banner: (document.querySelector(".banner, [role=alert]")||{}).textContent || null }; })()`;
const setSel = (sel, v) => call((sel, v) => { const e = document.getElementById(sel); e.value = v; e.dispatchEvent(new Event("change", { bubbles: true })); return e.value; }, sel, v);
const opts = (sel) => call((sel) => [...document.getElementById(sel).options].map((o) => o.value), sel);
const toggle = (b) => call((b) => { const e = [...document.querySelectorAll("#filters fieldset input[type=checkbox]")].find((x) => (x.value || x.name) === b); e.checked = !e.checked; e.dispatchEvent(new Event("change", { bubbles: true })); }, b);
const res = { url: URL, initial: await ev(snap), selects: {}, checks: {} };
res.title = await ev("document.title");
res.status_text = await ev(`(document.body.textContent.match(/(fresh|stale|out of date)[^.\\n]{0,40}/)||[])[0]||null`);

for (const sel of ["f-run", "f-distro", "f-version", "f-arch", "f-scanner"]) {
  const values = await opts(sel); res.selects[sel] = { options: values, results: {} };
  for (const v of values) { await setSel(sel, v); await sleep(300); res.selects[sel].results[v] = await ev(snap); }
  await setSel(sel, values[0]); await sleep(300);
}
// checkbox groups (variants, severities): unticking one must change the output, re-ticking restores it
const boxes = await ev(`[...document.querySelectorAll("#filters fieldset input[type=checkbox]")].map(b => b.value || b.name)`);
for (const b of boxes) {
  const before = await ev(snap);
  await toggle(b);
  await sleep(300); const after = await ev(snap);
  await toggle(b);
  await sleep(300); const restored = await ev(snap);
  res.checks[b] = { changed: JSON.stringify(before) !== JSON.stringify(after), restored: JSON.stringify(before) === JSON.stringify(restored) };
}
// version filter as a user can use it: disabled under "All distributions", enabled per distro
res.version_flow = { disabled_under_all: await ev(`document.getElementById("f-version").disabled`) };
for (const d of (await opts("f-distro")).filter((v) => v !== "*")) {
  await setSel("f-distro", d); await sleep(300);
  const vs = (await opts("f-version")).filter((v) => v !== "*");
  const per = {};
  for (const v of vs) { await setSel("f-version", v); await sleep(300); const s = await ev(snap); per[v] = s.distros; }
  res.version_flow[d] = { enabled: !(await ev(`document.getElementById("f-version").disabled`)), versions: vs, shows: per };
  await setSel("f-version", "*"); await setSel("f-distro", "*"); await sleep(300);
}
res.links = await ev(`[...new Set([...document.querySelectorAll("a[href]")].map(a => a.href))]`);
res.problems = problems;
writeFileSync(OUT, JSON.stringify(res, null, 2));
chrome.kill();
process.exit(0);
