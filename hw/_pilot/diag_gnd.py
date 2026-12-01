import json,re,subprocess
def run(a):
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14"]+a,capture_output=True,text=True,encoding="utf-8",errors="replace")
    return (p.stdout or "")+(p.stderr or "")
def net_of(ref,pin):
    L=run(["sch","list","--include-pins"]); m=re.search(r"\{.*\}",L,re.S)
    if not m: return "NOJSON"
    d=json.loads(m.group(0)).get("result",{})
    for c in d.get("components",[]):
        if c.get("designator")==ref:
            for p in c.get("pins",[]):
                if str(p["pinNumber"])==str(pin): return p.get("net")
    return "NOTFOUND"
print("net before:", repr(net_of("J7","17")))
print("disc:", "ok" if '"ok": true' in run(["sch","disconnect","--pin","J7:17"]) else "no")
print("net after disc:", repr(net_of("J7","17")))
r=run(["sch","connect","--pin","J7:17","--kind","ground","--net","GND","--offset","16"])
m=re.search(r'"error": \{.*?\}', r, re.S)
print("conn ok:", '"ok": true' in r, (m.group(0)[:200] if m else ""))
print("net after conn:", repr(net_of("J7","17")))
