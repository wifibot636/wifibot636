# -*- coding: utf-8 -*-
import json, subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
def F(v):
    return {"value": v, "showTitle": False, "showValue": True}
data = {
    "Name": F("car-edc 原理图"),
    "Drawed": F("lead"),
    "Description": F("STM32F411CEU6 汽车仪表 · 60x40mm · 2 层"),
}
p = subprocess.run(["easyeda", "sch", "titleblock", "--data", json.dumps(data, ensure_ascii=False),
                    "--project", "car-edc-hw-v1"], capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
print("exit:", p.returncode)
print(p.stdout[-2500:])
print("ERR:", p.stderr[-1500:])
