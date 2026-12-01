import json, re, subprocess, time
from collections import Counter

D = json.load(open("rebuild-data.json", encoding="utf-8"))
out = None
for attempt in range(6):
    p = subprocess.run(["easyeda", "--project", "car-edc-hw-v1", "--doc", "P14", "sch", "list", "--include-pins"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"\{.*\}", p.stdout or "", re.S)
    if m:
        out = json.loads(m.group(0))
        break
    time.sleep(2)
if out is None:
    raise SystemExit("no json from sch list")
L = out.get("result", out)
cur = {}
for c in L["components"]:
    if c.get("componentType") != "part":
        continue
    cur[c["designator"]] = {str(x["pinNumber"]): (x.get("net") or "") for x in (c.get("pins") or [])}
def pinmap(pins):
    if isinstance(pins, dict):
        return {str(k): (v or "") for k, v in pins.items()}
    out = {}
    for x in pins:
        if isinstance(x, (list, tuple)) and len(x) >= 2:
            out[str(x[0])] = x[1] or ""
        else:
            out[str(x.get("pinNumber", x.get("pin")))] = x.get("net") or ""
    return out

tgt = {t: pinmap(d["pins"]) for t, d in D["parts"].items()}

def jac(a, b):
    sa = {v for v in a.values() if v}
    sb = {v for v in b.values() if v}
    return len(sa & sb) / max(1, len(sa | sb))

pairs = []
for t, pt in tgt.items():
    for k, pc in cur.items():
        pairs.append((jac(pt, pc), t, k))
pairs.sort(reverse=True)
usedT, usedC, mp = set(), set(), {}
for s, t, k in pairs:
    if t in usedT or k in usedC:
        continue
    usedT.add(t); usedC.add(k); mp[t] = (k, round(s, 2))
print("paired", len(mp), "of", len(tgt), "cur", len(cur))
low = {t: v for t, v in mp.items() if v[1] < 0.5}
print("low(<0.5):", len(low), list(low.items())[:8])
bad = []
for t, (k, s) in mp.items():
    for pin, net in tgt[t].items():
        got = cur[k].get(pin, "<nopin>")
        if got != net:
            bad.append((t, k, pin, net, got))
print("pin mismatches", len(bad), "of", sum(len(v) for v in tgt.values()))
print(Counter((b[3], b[4]) for b in bad).most_common(8))
for b in bad[:10]:
    print(" ", b)
