import json, io

P = r"E:\6_harness\car-edc\hw\_pilot"

def loadj(name):
    b = open(P + "\\" + name, "rb").read()
    t = b.decode("utf-16") if b[:2] in (b"\xff\xfe", b"\xfe\xff") else b.decode("utf-8-sig")
    t = t[t.find("{"):t.rfind("}") + 1]
    return json.loads(t)

a = loadj("sch-before.json")
b = loadj("sch-after.json")

with io.open(P + "\\sch-after.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(b, f, ensure_ascii=False, indent=1)

def pinmap(d):
    ref = {c["id"]: c["ref"] for c in d["components"]}
    netname = {n["id"]: n["name"] for n in d["nets"]}
    out = {}
    for c in d["connections"]:
        nm = netname.get(c["netId"])
        if not nm:
            continue
        out.setdefault(nm, set()).add("%s.%s" % (ref.get(c["componentId"], c["componentId"]), c["pinNumber"]))
    return {k: sorted(v) for k, v in out.items()}

A, B = pinmap(a), pinmap(b)

rows = []
for nm in ("ENC_A", "ENC_B", "ENC_SW", "GAIN", "3V3", "GND"):
    pa, pb = A.get(nm, []), B.get(nm, [])
    rows.append((nm, pa, pb))

summary = {
    "components": [len(a["components"]), len(b["components"])],
    "connections": [len(a["connections"]), len(b["connections"])],
    "nets": [len(a["nets"]), len(b["nets"])],
    "issues": [len(a["issues"]), len(b["issues"])],
}
json.dump({"summary": summary, "rows": rows}, open(P + "\\_netsummary.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False))
for nm, pa, pb in rows:
    print("%s %d -> %d" % (nm, len(pa), len(pb)))
    print("  before:", ", ".join(pa))
    print("  after :", ", ".join(pb))
print("issues after:", len(b["issues"]))
print("U6 in issues:", [i for i in b["issues"] if i.get("componentId") == "cmp-U6" or "U6" in json.dumps(i)])
