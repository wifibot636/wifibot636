import io, os, sys

src = r"E:\6_harness\car-edc\hw\_probe\gen_layout03e.py"
dst = r"E:\6_harness\car-edc\hw\_probe\gen_layout03f.py"
s = open(src, encoding="utf-8").read()

def rep(old, new, count=1):
    global s
    assert s.count(old) >= count, "MISSING: " + old[:80]
    s = s.replace(old, new, count)

# 1) docstring
rep('"""v0.3e 置位草案生成器（用户方案A：SW8 正面装 case(51.45,8.25)、SW10 移到 case(34,6)、电池中心 28）（task-33）',
    '"""v0.3f V3 板最终置位候选（Lead m01919）：删 V1/V2 五键 DNP 件 SW2/SW3/SW12/SW13/J3；\nSW6/SW7 轻触换 4.0mm 高（TS-1102S-6x6x4.0-250 C48533243，6x6 P4.50 LS9.0）；\nSW8 正面 rot180 盘心 case(51.0,8.7)、SW10 case(34,5.9)、电池中心 28、板框普通 55x35 R2 不变。')

# 2) remove V1/V2 five-key DNP parts from placement
rep('    "SW2": ("TS-1187A-B-A-B", -20.0, -6.0, "F", 0, "DNP 左转键（V1/V2 用）"),\n', '')
rep('    "SW3": ("TS-1187A-B-A-B", 0.0, -11.5, "F", 0, "DNP 右转键（V1/V2 用）"),\n', '')
rep('    "SW12": ("TS-1187A-B-A-B", -16.0, -5.0, "F", 0, "DNP 油门备用轻触（V1/V2 可贴，与 SW9 并联；距微动本体 3.3mm）"),\n', '')
rep('    "SW13": ("TS-1187A-B-A-B", 16.0, -5.0, "F", 0, "DNP 刹车备用轻触（与 SW10 并联）"),\n', '')

# 3) remove J3 (LCD 2.54 8P header, under screen) from V3 placement
rep('    "J3": ("TH2.54_8P_0.6", 0.0, -2.4, "F", 0, SW_NOTES["J3"]),\n', '')

# 4) DNP set (only those still placed)
rep('DNP = {"SW2", "SW3", "SW11", "J6", "SW12", "SW13"}', 'DNP = {"SW11", "J6"}')

# 5) BODY_OFF: drop J3
rep('"J3": (0.0, -0.7), ', '')

# 6) SIZE: new 4.0mm tact
rep('"TS-1187A-B-A-B": (5.35, 7.0),',
    '"TS-1187A-B-A-B": (5.35, 7.0), "TS-1102S-6x6x4.0-250": (6.0, 6.0),')

# 7) SW6/SW7 part change to 4.0mm tact (footprint swap deferred to v0.4)
rep('"SW6": ("TS-1187A-B-A-B", -6.0, -7.5, "F", 0, SW_NOTES["SW6"]),',
    '"SW6": ("TS-1102S-6x6x4.0-250", -6.0, -7.5, "F", 0, SW_NOTES["SW6"] + "；V3 换 4.0mm 高款 C48533243（6x6 P4.50 LS9.0），v0.4 换 symbol/footprint"),')
rep('"SW7": ("TS-1187A-B-A-B", 6.0, -7.5, "F", 0, SW_NOTES["SW7"]),',
    '"SW7": ("TS-1102S-6x6x4.0-250", 6.0, -7.5, "F", 0, SW_NOTES["SW7"] + "；V3 换 4.0mm 高款 C48533243（6x6 P4.50 LS9.0），v0.4 换 symbol/footprint"),')

# 8) struct rows: note removals + tact selection
rep('        ("--", "J5 pogo window (mech v3.1)", -24.80, 0.00, "B",',
    '        ("--", "REMOVED from V3 placement", 0.00, 0.00, "-", "V3 板不再共用 V1/V2 五键版：**SW2/SW3/SW12/SW13/J3 已从 PCB 置位移除**（原理图保留 DNP/件号，CSV 不列；mech v3.2-A 报的 SW3 与刹车干涉、SW12/SW13 伸出甲板、J3 在屏下全部消除）"),\n'
    '        ("--", "TACT 4.0mm selection (V3 BOM)", 0.00, 0.00, "-", "SW6/SW7 改 **TS-1102S-6x6x4.0-250（C48533243）**：6x6、H4.0、SMD、焊盘 6.0x6.0 P4.50 LS9.0 → 帽顶 z18+4.0=22.0 与盘顶齐平；原 TS-1187A-B-A-B（C318884，H5.1）帽顶 23.1 高 1.1mm。焊盘与 5.1x5.1 P3.70 不兼容 → **v0.4 换 symbol/footprint 并更新 BOM**；本 CSV 器件名已按新料号，封装尺寸按 6.0x6.0 画。"),\n'
    '        ("--", "J5 pogo window (mech v3.1)", -24.80, 0.00, "B",')

# 9) version strings
s = s.replace("v0.3e", "v0.3f")
s = s.replace("v0.3e", "v0.3f")  # idempotent

# 10) extra risk lines in coord-check MD (after global replace)
rep('    lines.append("- 固件：SIQ-02FVS3',
    '    lines.append("- **v0.3f（V3 板最终置位候选，Lead m01919）**：删 SW2/SW3/SW12/SW13/J3 共 5 件；SW6/SW7 换 4.0mm 高轻触（TS-1102S-6x6x4.0-250，C48533243）→ 帽顶 z22 与盘顶齐平，焊盘 6.0x6.0 P4.50 LS9.0（与旧 5.1x5.1 P3.70 不兼容，v0.4 换封装/BOM）；其余（电池28/SW8正面rot180盘心51.0,8.7/SW10 34,5.9/普通55x35 R2）不变。\\n")\n'
    '    lines.append("- 器件数变化：80 → **75**（删 5 件）；DNP 仅 SW11(MT-0-123)/J6(霍尔焊盘)；BOM 待 v0.4 原理图同步（轻触料号 + 删除五键件）。\\n")\n'
    '    lines.append("- 固件：SIQ-02FVS3')

open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst, len(s), "bytes")
