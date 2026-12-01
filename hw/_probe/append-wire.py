# 直接往 .esch2 文本里追加导线记录（WIRE + LINE*2 + ATTR NET），验证 eprj3 直接写文件可行性
# 目标：手工拼出与 EDA 自己写出的一致的记录格式（每行 outer||inner| ，行间 \n）
import json

path = r"E:\6_harness\car-edc\hw\_probe\handmade\handmade-wire-test\sch\Schematic1\P1.esch2"

WIRE_ID = "hwc0ffee00000001"


def rec(outer, inner):
    o = json.dumps(outer, ensure_ascii=False, separators=(",", ":"))
    i = json.dumps(inner, ensure_ascii=False, separators=(",", ":"))
    return o + "||" + i + "|"


base_line = {
    "fillColor": None,
    "fillStyle": None,
    "strokeColor": "#FF0000",
    "strokeStyle": "SOLID",
    "strokeWidth": 6,
    "lineGroup": WIRE_ID,
    "yAxisDirection": "up",
}
records = [
    rec({"type": "WIRE", "ticket": 200, "id": WIRE_ID}, {"zIndex": 1}),
    rec({"type": "LINE", "ticket": 201, "id": "hwc0ffee00000002"},
        dict(base_line, startX=600, startY=500, endX=1000, endY=500)),
    rec({"type": "LINE", "ticket": 202, "id": "hwc0ffee00000003"},
        dict(base_line, startX=1000, startY=500, endX=1000, endY=800)),
    rec({"type": "ATTR", "ticket": 203, "id": "hwc0ffee00000004"},
        {"x": 800, "y": 500, "rotation": None, "color": None, "fontFamily": None,
         "fontSize": None, "fontWeight": None, "italic": None, "underline": None,
         "align": None, "value": "HAND_NET", "keyVisible": False, "valueVisible": True,
         "key": "NET", "fillColor": None, "parentId": WIRE_ID, "zIndex": None,
         "yAxisDirection": "up"}),
]

with open(path, "rb") as f:
    raw = f.read()
print("before bytes:", len(raw), "ends_with_newline:", raw.endswith(b"\n"))

with open(path, "ab") as f:
    for r in records:
        f.write(b"\n")
        f.write(r.encode("utf-8"))

print("appended", len(records), "records; after bytes:", len(open(path, "rb").read()))
print(open(path, encoding="utf-8").read()[-700:])
