"""Independent recount of published metrics from raw scanner output (not using benchmarks/metrics.py)."""
import csv, glob, json, os, sys
shards, csvp = sys.argv[1], sys.argv[2]
pub = {(r["distro"], r["version"], r["arch"], r["variant"]): r for r in csv.DictReader(open(csvp))}
RANK = {"critical": 5, "high": 4, "medium": 3, "low": 2, "negligible": 1, "unknown": 0}
def grype(p):
    f = {}
    for m in json.load(open(p)).get("matches", []):
        v, a = m["vulnerability"], m["artifact"]
        k = (v["id"], a["name"], a["version"])
        sev = (v.get("severity") or "unknown").lower()
        fixed = (v.get("fix") or {}).get("state") == "fixed"
        o = f.get(k)
        f[k] = (max(sev, o[0], key=RANK.get) if o else sev, fixed or (o[1] if o else False))
    return f
def trivy(p):
    f = {}
    for res in json.load(open(p)).get("Results") or []:
        for v in res.get("Vulnerabilities") or []:
            k = (v["VulnerabilityID"], v["PkgName"], v["InstalledVersion"])
            sev = (v.get("Severity") or "unknown").lower()
            fixed = v.get("Status") == "fixed" or (not v.get("Status") and bool(v.get("FixedVersion")))
            o = f.get(k)
            f[k] = (max(sev, o[0], key=RANK.get) if o else sev, fixed or (o[1] if o else False))
    return f
checks = fails = 0
for raw in sorted(glob.glob(f"{shards}/*/*/images/*/*/*/raw")):
    var, arch, dv = raw.split("/")[-2], raw.split("/")[-3], raw.split("/")[-4]
    distro, version = dv.split("-", 1)
    r = pub[(distro, version, arch, var)]
    got = {}
    syft = json.load(open(f"{raw}/syft.json"))
    got["packages_total"] = len({(a.get("type"), a["name"], a["version"]) for a in syft["artifacts"]})
    if r["grype_status"] == "ok":
        g = grype(f"{raw}/grype.json")
        got.update(grype_findings=len(g), grype_fix_fixed=sum(x[1] for x in g.values()),
                   **{f"grype_{s}": sum(x[0] == s for x in g.values()) for s in ("critical", "high", "medium", "low", "negligible", "unknown")})
    if r["trivy_status"] == "ok":
        t = trivy(f"{raw}/trivy.json")
        got.update(trivy_findings=len(t), trivy_fix_fixed=sum(x[1] for x in t.values()),
                   **{f"trivy_{s}": sum(x[0] == s for x in t.values()) for s in ("critical", "high", "medium", "low", "unknown")})
    for k, v in got.items():
        checks += 1
        if str(v) != r[k]:
            fails += 1
            print(f"MISMATCH {distro} {version} {arch} {var} {k}: raw={v} published={r[k]}")
print(f"{checks} checks, {fails} mismatches over {len(glob.glob(f'{shards}/*/*/images/*/*/*/raw'))} images with raw evidence")
