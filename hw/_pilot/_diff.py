# -*- coding: utf-8 -*-
import json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
B = r"E:\6_harness\car-edc\hw\_pilot\layout-before.json"
A = r"E:\6_harness\car-edc\hw\_pilot\layout-after.json"

def load(p):
    raw = open(p, "rb").read()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        d = json.loads(raw.decode("utf-16"))
    else:
        d = json.loads(raw.decode("utf-8-sig"))
    # unwrap daemon envelope if present
    if "result" in d and "components" not in d:
        d = d["result"]
    return d

b, a = load(B), load(A)
print("before: comps=%d nets=%d conns=%d" % (len(b["components"]), len(b["nets"]), len(b["connections"])))
print("after : comps=%d nets=%d conns=%d" % (len(a["components"]), len(a["nets"]), len(a["connections"])))

def comps(d):
    return {c["id"]: c for c in d["components"]}
cb, ca = comps(b), comps(a)
print("component id sets equal:", set(cb) == set(ca), "| only-before:", len(set(cb)-set(ca)), "| only-after:", len(set(ca)-set(cb)))

def designator(c):
    return c.get("designator") or c.get("name")

db = {designator(c): c["id"] for c in b["components"]}
da = {designator(c): c["id"] for c in a["components"]}
print("designator sets equal:", set(db) == set(da), "| n=", len(db), len(da))
if set(db) != set(da):
    print("  only-before:", sorted(set(db)-set(da)))
    print("  only-after :", sorted(set(da)-set(db)))

def netmap(d, idtoname):
    nm = {n["id"]: n["name"] for n in d["nets"]}
    out = {}
    for c in d["connections"]:
        out.setdefault(nm.get(c["netId"], c["netId"]), set()).add((c["componentId"], c["pinNumber"]))
    return out

nmb = {n["id"]: n["name"] for n in b["nets"]}
nma = {n["id"]: n["name"] for n in a["nets"]}
nb, na = netmap(b, nmb), netmap(a, nma)
print("net name sets equal:", set(nb) == set(na))
print("  only-before:", sorted(set(nb)-set(na)), "| only-after:", sorted(set(na)-set(nb)))

diffs = 0
for k in sorted(set(nb) | set(na)):
    sb = nb.get(k, set()); sa = na.get(k, set())
    if sb != sa:
        diffs += 1
        print("DIFF net %r: -%s +%s" % (k, sorted(sb-sa), sorted(sa-sb)))
print("nets-with-pin-set-diff:", diffs)

# also compare pin-level totals
pb = {(c["componentId"], c["pinNumber"]) for c in b["connections"]}
pa = {(c["componentId"], c["pinNumber"]) for c in a["connections"]}
print("pin-level connection sets equal:", pb == pa, "| diff:", len(pb ^ pa))
print("VERDICT:", "0 差异" if (set(cb)==set(ca) and set(nb)==set(na) and diffs==0 and pb==pa) else "存在差异")
