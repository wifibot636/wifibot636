import json,re,subprocess,time
def run(a,wait=1.2):
    p=subprocess.run(["easyeda","--project","car-edc-hw-v1","--doc","P14"]+a,capture_output=True,text=True,encoding="utf-8",errors="replace")
    time.sleep(wait)
    return (p.stdout or "")+(p.stderr or "")
def net_of(ref,pin):
    L=run(["sch","list","--include-pins"])
    m=re.search(r"\{.*\}",L,re.S)
    if not m: return "NOJSON"
    d=json.loads(m.group(0)).get("result",{})
    for c in d.get("components",[]):
        if c.get("designator")==ref:
            for p in c.get("pins",[]):
                if str(p["pinNumber"])==str(pin): return p.get("net")
    return "NOTFOUND"
run(["sch","disconnect","--pin","J7:17"]); print("disc net",repr(net_of("J7","17")))
r=run(["sch","connect","--pin","J7:17","--kind","power","--net","GND","--offset","16"])
print("ok", '"ok": true' in r)
print("read1",repr(net_of("J7","17")))
print("read2",repr(net_of("J7","17")))
