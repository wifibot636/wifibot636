import io, os

enc = "utf-8"
cl = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\CHANGELOG-v0.3.md"
dc = r"E:\6_harness\car-edc\docs\hw-v03-原理图与布局说明.md"

def patch(path, pairs):
    s = open(path, encoding=enc).read()
    for old, new in pairs:
        assert old in s, "MISSING in %s:\n%s" % (path, old[:120])
        s = s.replace(old, new, 1)
    open(path, "w", encoding=enc, newline="\n").write(s)
    print("patched", path, len(s), "chars")

cl_pairs = [
(
"""2. **SW6/SW7 轻触改 4.0mm 高**：换 **TS-1102S-6x6x4.0-250（C48533243）**，6×6、H4.0、SMD、焊盘 6.0×6.0 P4.50 LS9.0 → 帽顶 z18+4.0 = **22.0**，与拨盘顶 z22 齐平（原 TS-1187A-B-A-B H5.1 → 帽顶 23.1，高 1.1mm）。
   - **焊盘不兼容**：新件 6×6 P4.50 LS9.0 ≠ 旧 5.1×5.1 P3.70 LS6.5 → **v0.4 需同步换 symbol/footprint 并更新 BOM**。本版 CSV 的器件名与预览尺寸已按新料号（6.0×6.0），封装实体仍是旧的，仅作占位。
   - **同封装替代（若不想换封装）**：`TS-1187A-B-I-B`（C2885114，5.1×5.1 P3.70，H4.5）→ 帽顶 22.5，比目标高 0.5mm，可直接沿用现封装；待 Lead 在「精确 4.0 + 换封装」与「4.5 + 不换封装」之间拍板。""",
"""2. **SW6/SW7 轻触定 4.5mm 高（同封装，Lead m02004 拍板）**：选 **`TS-1187A-B-I-B`（C2885114，5.1×5.1 P3.70 LS6.5，H4.5）** → 帽顶 z18+4.5 = **22.5**，仅比拨盘顶 z22 高 0.5mm，视觉/手感基本齐平；**封装/置位/坐标不变**，v0.4 只需换料号并更新 BOM（原 TS-1187A-B-A-B C318884，H5.1，帽顶 23.1，高 1.1mm）。
   - 精确 4.0mm 方案（6×6 `TS-1102S-6x6x4.0-250` C48533243，焊盘 P4.50 LS9.0）**否决**：需换 symbol/footprint + BOM + 结构孔，为 0.5mm 不值得（Lead 理由）。"""
),
(
"①轻触 symbol/footprint 换 TS-1102S-6x6x4.0-250 或按 Lead 决定用 4.5mm 同封装件；",
"①轻触**已定** `TS-1187A-B-I-B`（C2885114，H4.5，5.1×5.1 P3.70 **同封装**）→ 只需换料号/更新 BOM 标注，不动 symbol/footprint；"
),
]

dc_pairs = [
(
"""2. **SW6/SW7 轻触换 4.0mm 高（帽顶 z22 = 盘顶）**：`TS-1102S-6x6x4.0-250`（C48533243，6×6，H4.0，SMD，焊盘 6.0×6.0 P4.50 LS9.0）。原 `TS-1187A-B-A-B`（C318884，H5.1）帽顶 23.1 高 1.1mm。**焊盘与旧 5.1×5.1 P3.70 不兼容 → v0.4 换 symbol/footprint + BOM**；本 CSV 器件名/尺寸按新料号占位。若不想换封装，可改 `TS-1187A-B-I-B`（C2885114，5.1×5.1 P3.70，H4.5，帽顶 22.5，高 0.5mm），待 Lead 拍板。""",
"""2. **SW6/SW7 轻触定 4.5mm 高（同封装，Lead m02004）**：`TS-1187A-B-I-B`（C2885114，5.1×5.1 P3.70，H4.5）→ 帽顶 z22.5，仅比盘顶 z22 高 0.5mm，基本齐平；**封装/坐标不变**，v0.4 只换料号 + 更新 BOM。原 TS-1187A-B-A-B（C318884，H5.1，帽顶 23.1）高 1.1mm。精确 4.0mm 的 6×6 P4.50 方案否决（换封装/结构孔不值得）。"""
),
(
"6. **v0.4 待办**：轻触封装/料号、J2 裸焊盘符号、J6/JP1/JP2 改 1.25 卧贴、J5 pogo 定义、BOM 删五键/更新轻触、原理图重导复核 29/29 + 0 error。",
"6. **v0.4 待办**：轻触**已定 4.5 同封装**（只换料号/BOM）；其余：J2 裸焊盘符号、J6/JP1/JP2 改 1.25 卧贴、J5 pogo 定义、BOM 删五键件、原理图重导复核 29/29 + 0 error。"
),
]

patch(cl, cl_pairs)
patch(dc, dc_pairs)
print("DONE")
