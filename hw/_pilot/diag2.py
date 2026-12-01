import json,re,subprocess,time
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
for kind in ("power","gnd","ground"):
    run(["sch","disconnect","--pin","J7:17"]); time.sleep(0.4)
    r=run(["sch","connect","--pin","J7:17","--kind",kind,"--net","GND","--offset","16"])
    ok = '"ok": true' in r
    time.sleep(0.3)
    print(kind,"ok",ok,"net",repr(net_of("J7","17")),flush=True)
