import json, re, subprocess, time
from collections import Counter, defaultdict

D = json.load(open("rebuild-data.json", encoding="utf-8"))
out = None
for attempt in range(8):
    p = subprocess.run(["easyeda", "--project", "car-edc-hw-v1", "--doc", "P14", "sch", "list", "--include-pins"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"\{.*\}", p.stdout or "", re.S)
    if m:
        out = json.loads(m.group(0)); break
    time.sleep(2)
if out is None:
    raise SystemExit("no json")
L = out.get("result", out)
cur = {}
for c in L["components"]:
    if c.get("componentType") != "part":
        continue
    fp = (c.get("footprint") or {}).get("name") or ""
    cur[c["designator"]] = {"fp": fp, "pins": {str(x["pinNumber"]): (x.get("net") or "") for x in (c.get("pins") or [])}}

def pinmap(p):
    if isinstance(p, dict):
        return {str(k): (v or "") for k, v in p.items()}
    return {str(x[0]): (x[1] or "") for x in p}

tgt = {t: {"fp": d.get("footprint") or "", "pins": pinmap(d["pins"])} for t, d in D["parts"].items()}

def jac(a, b):
    sa = {v for v in a.values() if v}; sb = {v for v in b.values() if v}
    return len(sa & sb) / max(1, len(sa | sb))

byfp_cur = defaultdict(list)
for k, v in cur.items():
    byfp_cur[v["fp"]].append(k)
byfp_tgt = defaultdict(list)
for t, v in tgt.items():
    byfp_tgt[v["fp"]].append(t)
print("fp groups tgt/cur:", len(byfp_tgt), len(byfp_cur))
missing = [fp for fp in byfp_tgt if fp not in byfp_cur]
print("fp missing on page:", missing)

mp = {}
for fp, ts in byfp_tgt.items():
    cs = list(byfp_cur.get(fp, []))
    cand = [(jac(tgt[t]["pins"], cur[k]["pins"]), t, k) for t in ts for k in cs]
    cand.sort(reverse=True)
    ut, uc = set(), set()
    for s, t, k in cand:
        if t in ut or k in uc:
            continue
        ut.add(t); uc.add(k); mp[t] = (k, round(s, 2))
    for t in ts:
        mp.setdefault(t, (None, 0))
bad = []
for t, (k, s) in mp.items():
    if not k:
        bad.append((t, None, "-", "PART", "UNPAIRED")); continue
    for pin, net in tgt[t]["pins"].items():
        got = cur[k]["pins"].get(pin, "<nopin>")
        if got != net:
            bad.append((t, k, pin, net, got))
print("paired", sum(1 for v in mp.values() if v[0]), "/", len(tgt))
print("pin mismatches", len(bad), "/", sum(len(v["pins"]) for v in tgt.values()))
print(Counter((b[3], b[4]) for b in bad).most_common(10))
for b in bad[:12]:
    print(" ", b)
json.dump({t: v[0] for t, v in mp.items()}, open("cur-designator-map.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
