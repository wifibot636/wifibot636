# -*- coding: utf-8 -*-
import json, subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
# hide the sheet-level duplicate render of Name/Description (they floated outside the paper,
# adding 2 out-of-sheet WARNs) while keeping the stored values.
data = {
    "Name": {"value": "car-edc 原理图", "showTitle": False, "showValue": False},
    "Drawed": {"value": "lead", "showTitle": False, "showValue": True},
    "Description": {"value": "STM32F411CEU6 汽车仪表 · 60x40mm · 2 层",
                     "showTitle": False, "showValue": False},
}
p = subprocess.run(["easyeda", "sch", "titleblock", "--data", json.dumps(data, ensure_ascii=False),
                    "--project", "car-edc-hw-v1"], capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
print("exit:", p.returncode, "| stderr:", p.stderr.strip()[-200:])
p2 = subprocess.run(["easyeda", "sch", "titleblock-get", "--project", "car-edc-hw-v1"],
                    capture_output=True, text=True, encoding="utf-8", errors="replace")
d = json.loads(p2.stdout)
tb = d["result"]["titleBlockData"]
for k in ("Name", "Drawed", "Description"):
    print(k, json.dumps(tb[k], ensure_ascii=False))
