import json, io

P = r"E:\6_harness\car-edc\hw\_pilot"

def loadj(name):
    b = open(P + "\\" + name, "rb").read()
    t = b.decode("utf-16") if b[:2] in (b"\xff\xfe", b"\xfe\xff") else b.decode("utf-8-sig")
    t = t[t.find("{"):t.rfind("}") + 1]
    return json.loads(t)

def netlist(d):
    ref = {c["id"]: c["ref"] for c in d["components"]}
    netname = {n["id"]: n["name"] for n in d["nets"]}
    out = {}
    for c in d["connections"]:
        nm = netname.get(c["netId"])
        if not nm:
            continue
        out.setdefault(nm, set()).add("%s.%s" % (ref.get(c["componentId"], c["componentId"]), c["pinNumber"]))
    return {k: sorted(v) for k, v in out.items()}

A = netlist(loadj("sch-before.json"))
B = netlist(loadj("sch-after.json"))

def dump(nl, path):
    lines = []
    for nm in sorted(nl):
        lines.append("%s (%d): %s" % (nm, len(nl[nm]), " ".join(nl[nm])))
    io.open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

dump(A, P + "\\netlist-before.txt")
dump(B, P + "\\netlist-after.txt")

diff = []
for nm in sorted(set(A) | set(B)):
    pa, pb = set(A.get(nm, [])), set(B.get(nm, []))
    add, rem = sorted(pb - pa), sorted(pa - pb)
    if add or rem:
        diff.append("%s: +[%s] -[%s]  (%d->%d)" % (nm, " ".join(add), " ".join(rem), len(pa), len(pb)))
io.open(P + "\\netlist-diff.txt", "w", encoding="utf-8", newline="\n").write("\n".join(diff) + "\n")
print("\n".join(diff))
