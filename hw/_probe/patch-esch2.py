# 在 car-edc-v1 的副本上直接手写追加一条导线记录，验证「eprj3 直接写文件」是否被编辑器接受
import json
import os
import shutil

src = r"E:\6_harness\car-edc\hw\car-edc-v1"
dst = r"E:\6_harness\car-edc\hw\_probe\eprj3-patch-test\car-edc-v1-patched"
if os.path.isdir(os.path.dirname(dst)):
    shutil.rmtree(os.path.dirname(dst))
os.makedirs(os.path.dirname(dst), exist_ok=True)
shutil.copytree(src, dst)
print("copied to", dst)

path = os.path.join(dst, "sch", "Schematic2", "P1.esch2")
WIRE_ID = "hwc0ffee00000011"


def rec(outer, inner):
    o = json.dumps(outer, ensure_ascii=False, separators=(",", ":"))
    i = json.dumps(inner, ensure_ascii=False, separators=(",", ":"))
    return o + "||" + i + "|"


base = {
    "fillColor": None, "fillStyle": None, "strokeColor": "#0000FF",
    "strokeStyle": "SOLID", "strokeWidth": 8, "lineGroup": WIRE_ID,
    "yAxisDirection": "up",
}
records = [
    rec({"type": "WIRE", "ticket": 400, "id": WIRE_ID}, {"zIndex": 1}),
    rec({"type": "LINE", "ticket": 401, "id": "hwc0ffee00000012"},
        dict(base, startX=5000, startY=4000, endX=5400, endY=4000)),
    rec({"type": "LINE", "ticket": 402, "id": "hwc0ffee00000013"},
        dict(base, startX=5400, startY=4000, endX=5400, endY=4300)),
    rec({"type": "ATTR", "ticket": 403, "id": "hwc0ffee00000014"},
        {"x": 5200, "y": 4000, "rotation": None, "color": None, "fontFamily": None,
         "fontSize": None, "fontWeight": None, "italic": None, "underline": None,
         "align": None, "value": "HAND_WIRE_TEST", "keyVisible": False, "valueVisible": True,
         "key": "NET", "fillColor": None, "parentId": WIRE_ID, "zIndex": None,
         "yAxisDirection": "up"}),
]

with open(path, "rb") as f:
    raw = f.read()
print("before bytes:", len(raw), "ends_with_newline:", raw.endswith(b"\n"), "ends_with_pipe:", raw.endswith(b"|"))
with open(path, "ab") as f:
    for r in records:
        f.write(b"\n")
        f.write(r.encode("utf-8"))
print("after bytes:", os.path.getsize(path))
