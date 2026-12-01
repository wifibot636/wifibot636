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
    raise SystemExit("no json from sch list")
L = out.get("result", out)
cur = {}
for c in L["components"]:
    if c.get("componentType") != "part":
        continue
    dv = (c.get("device") or {}).get("uuid") if isinstance(c.get("device"), dict) else None
    cur[c["designator"]] = {
        "device": dv,
        "pins": {str(x["pinNumber"]): (x.get("net") or "") for x in (c.get("pins") or [])},
    }

def pinmap(pins):
    if isinstance(pins, dict):
        return {str(k): (v or "") for k, v in pins.items()}
    return {str(x[0]): (x[1] or "") for x in pins}

tgt = {t: {"device": d.get("device"), "pins": pinmap(d["pins"])} for t, d in D["parts"].items()}

def jac(a, b):
    sa = {v for v in a.values() if v}; sb = {v for v in b.values() if v}
    return len(sa & sb) / max(1, len(sa | sb))

# group by device uuid, then match within group by net Jaccard
bydev_cur = defaultdict(list)
for k, v in cur.items():
    bydev_cur[v["device"]].append(k)
bydev_tgt = defaultdict(list)
for t, v in tgt.items():
    bydev_tgt[v["device"]].append(t)

mp = {}
for dev, ts in bydev_tgt.items():
    cs = list(bydev_cur.get(dev, []))
    cand = []
    for t in ts:
        for k in cs:
            cand.append((jac(tgt[t]["pins"], cur[k]["pins"]), t, k))
    cand.sort(reverse=True)
    ut, uc = set(), set()
    for s, t, k in cand:
        if t in ut or k in uc:
            continue
        ut.add(t); uc.add(k); mp[t] = (k, round(s, 2))
    for t in ts:
        if t not in mp:
            mp[t] = (None, 0)

print("paired", sum(1 for v in mp.values() if v[0]), "of", len(tgt))
un = [(t, v) for t, v in mp.items() if v[0] is None]
print("unpaired targets:", [u[0] for u in un][:10], "count", len(un))
low = [(t, v) for t, v in mp.items() if v[0] and v[1] < 0.5]
print("low sim:", low[:8], "count", len(low))
bad = []
for t, (k, s) in mp.items():
    if not k:
        continue
    for pin, net in tgt[t]["pins"].items():
        got = cur[k]["pins"].get(pin, "<nopin>")
        if got != net:
            bad.append((t, k, pin, net, got))
print("pin mismatches", len(bad), "of", sum(len(v["pins"]) for v in tgt.values()))
print(Counter((b[3], b[4]) for b in bad).most_common(8))
for b in bad[:12]:
    print(" ", b)
