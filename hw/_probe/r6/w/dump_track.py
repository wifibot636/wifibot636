import json
p=r"E:\6_harness\car-edc\hw\_probe\r6\p6_out.json"
v=json.load(open(p,encoding="utf-8-sig"))["value"]
cfg=json.loads(v["_rulesJson"]) if isinstance(v["_rulesJson"],str) else v["_rulesJson"]
cfg=cfg.get("config",cfg)
tr=cfg["Physics"]["Track"]
print(json.dumps(tr,ensure_ascii=False,indent=1)[:4000])
