import json
p=r"E:\6_harness\car-edc\hw\_probe\r6\p6_out.json"
d=json.load(open(p,encoding="utf-8-sig"))
v=d.get("value")
print("value keys:", list(v.keys()) if isinstance(v,dict) else type(v))
rj=v.get("_rulesJson")
cfg = json.loads(rj) if isinstance(rj,str) else rj
cfg = cfg.get("config",cfg)
print("top:", list(cfg.keys()))
for k,val in cfg.items():
    if isinstance(val,dict):
        print(" ",k,"->",list(val.keys())[:12])
