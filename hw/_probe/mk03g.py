# -*- coding: utf-8 -*-
"""Generate gen_layout03g.py from gen_layout03f.py (mech v3.3 placement: dial mirrored left, micro switches rotated 90)."""
import io, re, sys

SRC = r"E:\6_harness\car-edc\hw\_probe\gen_layout03f.py"
DST = r"E:\6_harness\car-edc\hw\_probe\gen_layout03g.py"

s = io.open(SRC, encoding="utf-8").read()


def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        raise SystemExit("REPLACE COUNT MISMATCH (%d != %d): %r" % (n, cnt, old[:80]))
    s = s.replace(old, new)


# ---------------- 1) SW notes (v3.3 coords)
rep('    "SW9": "HX DM1-3P 1A 油门微动（长柄穿甲板方孔 case(14,7)）",',
    '    "SW9": "HX DM1-3P 1A 油门微动（v3.3 最右）：**case(46,9)=board(16,-11)，本体转 90°（6.1x13.1 占位）**；打印长柄沿 +y 到 case y14.9",')
rep('    "SW10": "HX DM1-3P 1A 刹车微动（方案A 让位）：移到 **case(34,5.9)=board(4,-14.1)**（与 SW7 本体留 0.05mm 间隙）",',
    '    "SW10": "HX DM1-3P 1A 刹车微动（v3.3 内侧）：**case(26,9)=board(-4,-11)，本体转 90°**；与 SW9 中心距 20.0",')
rep('    "SW6": "TS-1187A 启动键，Ø5.6 露头孔 case(24,12.5)",',
    '    "SW6": "TS-1187A 启动键（v3.3）：**case(36,12)=board(6,-8)**，Ø5.6 露头",')
rep('    "SW7": "TS-1187A 模式键，Ø5.6 露头孔 case(36,12.5)",',
    '    "SW7": "TS-1187A 模式键（v3.3）：**case(53,5.5)=board(23,-14.5)**，距右壁内面 2.95",')
rep('    "SW8": "SIQ-02FVS3-360 编码器，**正面装（方案A）**：盘朝上、轴 z、盘 Ø14.5×2.0、总高 4.0mm（盘顶 z≈22）；rot180（封装原点 board(21.0,-8.84)=case(51.0,11.16)；盘心 board(21.0,-11.3)=case(51.0,8.7)）使 A/S/C/B 焊盘落在板内、盘外",',
    '    "SW8": "SIQ-02FVS3-360 编码器（v3.3 拨轮镜像左侧、正面装）：盘朝上、轴 z、盘 Ø14.5×2.0、盘 z20..22、本体 z18..20；**rot90**（封装原点 board(-18.54,-11.3)=case(11.46,8.7)；盘心=原点+rot90(BODY_OFF(0,2.46))=board(-21.0,-11.3)=case(9.0,8.7)）；信号焊盘 A/S/C/B 落 case x16.72 / y4.70..12.70（板内、盘缘外、SW10 本体 x22.95 之外）",')

# ---------------- 2) RGB moved out of dial keepout (deck opening, right of dial)
rep('    "D3": ("KT-0603R", -24.0, -9.5, "F", 0, "RGB-R 正面，移入甲板开口区（board y-17.5..-3.5）透出可见；v0.3f结论）"),',
    '    "D3": ("KT-0603R", -10.0, -9.5, "F", 0, "RGB-R 正面；v0.3g 移出拨盘 keepout（距盘心 11.2mm>7.55），仍甲板开口内可见"),')
rep('    "D4": ("KT-0805G", -24.0, -12.0, "F", 0, "RGB-G 正面，甲板开口区可见（v0.3f）"),',
    '    "D4": ("KT-0805G", -10.0, -12.0, "F", 0, "RGB-G 正面；v0.3g 同 D3"),')
rep('    "D5": ("KT-0603B", -24.0, -14.5, "F", 0, "RGB-B 正面，甲板开口区可见（v0.3f）"),',
    '    "D5": ("KT-0603B", -10.0, -14.5, "F", 0, "RGB-B 正面；v0.3g 同 D3"),')

# ---------------- 3) locked devices (v3.3)
rep('    "SW8": ("SIQ-02FVS3", 21.00, -8.84, "F", 180, SW_NOTES["SW8"]),',
    '    "SW8": ("SIQ-02FVS3", -18.54, -11.30, "F", 90, SW_NOTES["SW8"]),')
rep('    "SW9": ("HX DM1-3P 1A", -16.0, -13.0, "F", 0, SW_NOTES["SW9"]),',
    '    "SW9": ("HX DM1-3P 1A", 16.0, -11.0, "F", 90, SW_NOTES["SW9"]),')
rep('    "SW10": ("HX DM1-3P 1A", 4.0, -14.1, "F", 0, SW_NOTES["SW10"]),',
    '    "SW10": ("HX DM1-3P 1A", -4.0, -11.0, "F", 90, SW_NOTES["SW10"]),')
rep('    "SW6": ("TS-1187A-B-I-B", -6.0, -7.5, "F", 0,',
    '    "SW6": ("TS-1187A-B-I-B", 6.0, -8.0, "F", 0,')
rep('    "SW7": ("TS-1187A-B-I-B", 6.0, -7.5, "F", 0,',
    '    "SW7": ("TS-1187A-B-I-B", 23.0, -14.5, "F", 0,')

# ---------------- 4) mech reference rows (v3.3)
old_mech = '''MECH_ROWS = {
    "M2 screw hole L": (-25.30, 16.00), "M2 screw hole R": (25.30, 16.00),
    "USB-C J1": (-27.50, -13.50), "Power switch SW1": (-27.50, -6.00),
    "Wheel axis": (30.00, -10.00), "Encoder body": (24.00, -10.00),
    "Micro switch SW9 throttle": (-16.00, -13.00), "Micro switch SW10 brake": (4.00, -14.10), "SW8 dial center (planA)": (21.00, -11.30),
    "Tact SW6 start": (-6.00, -7.50), "Tact SW7 mode": (6.00, -7.50),
    "Speaker": (0.00, -7.00), "Battery 903040": (-2.00, 0.00),
    "Screen module": (0.00, 7.25), "Speaker wire pads (rec.)": (14.00, -9.00),
    "Battery J6 (rec.)": (-12.00, 16.50),
}'''
new_mech = '''MECH_ROWS = {
    "M2 screw hole L": (-25.30, 16.00), "M2 screw hole R": (25.30, 16.00),
    "USB-C J1": (-27.50, -13.50), "Power switch SW1": (-27.50, -6.00),
    "SW8 dial center (v3.3)": (-21.00, -11.30),
    "Micro switch SW9 throttle": (16.00, -11.00), "Micro switch SW10 brake": (-4.00, -11.00),
    "Tact SW6 start": (6.00, -8.00), "Tact SW7 mode": (23.00, -14.50),
    "Speaker": (0.00, -7.00), "Battery 903040": (-2.00, 0.00),
    "Screen module": (0.00, 7.25), "Speaker wire pads (rec.)": (14.00, -9.00),
    "Battery J6 (rec.)": (-12.00, 16.50),
}'''
rep(old_mech, new_mech)

# ---------------- 5) structural rows (v3.3)
old_struct_start = '        ("--", "STRUCT: BOARD outline PLAIN", 0, 0, "-", "v0.3f: board 55x35 R2, **no wheel notch** (encoder flat dial on FRONT, axis z; dial rim overhangs board right edge)"),'
new_struct_start = '        ("--", "STRUCT: BOARD outline PLAIN", 0, 0, "-", "v0.3g: board 55x35 R2, **no wheel notch** (encoder flat dial on FRONT at LEFT, axis z; dial rim overhangs board left edge)"),'
rep(old_struct_start, new_struct_start)

rep('        ("--", "DIAL CENTER (front, plan A)", 21.00, -11.30, "F", "用户方案A（v0.3f）：盘心 board(21.0,-11.3)=case(51.0,8.7)；盘 Ø14.5 → 盘缘 case x43.75..58.25 / y1.45..15.95（r=7.25）；盘顶 z≈22.0（本体 z18..20、盘 z20..22）"),',
    '        ("--", "DIAL CENTER (front, v3.3 LEFT)", -21.00, -11.30, "F", "v3.3：盘心 board(-21.0,-11.3)=case(9.0,8.7)；盘 Ø14.5 → 盘缘 case x1.75..16.25 / y1.45..15.95（r=7.25）；盘 z20..22、本体 z18..20；盘距左壁内面 1.5 留 0.25、距屏框 y16.5 留 0.55（mech 实测）"),')
rep('        ("--", "SW8 anchor (front, rot180)", 21.00, -8.84, "F", "封装原点 board(21.0,-8.84)=case(51.0,11.16)；盘心=原点+rot180(BODY_OFF(0,2.46))=(21.0,-11.3)；A/S/C/B 焊盘 board x 17.00/19.53/22.47/25.00、y -3.58，距盘心 7.86~8.70mm > 7.25"),',
    '        ("--", "SW8 anchor (front, rot90)", -18.54, -11.30, "F", "封装原点 board(-18.54,-11.3)=case(11.46,8.7)；盘心=原点+rot90(BODY_OFF(0,2.46))=board(-21.0,-11.3)；**rot90 使信号焊盘朝 +x 落板内**：A/S/C/B 在 board x -13.28、y -15.30/-12.77/-9.83/-7.30（case x16.72、y4.70..12.70），距盘心 7.72mm>7.25 且在盘缘外；机械脚 1..6 均落 board x -23.80..-15.58 / y -16.70..-5.90（板内）"),')
rep('        ("--", "BATTERY 903040 projection", -2.00, 0.00, "B", "v0.3f：电池中心回 **case 28**（board x −2）→ case x8..48 / board −22..+18，y −15..+15 / case y5..35，z6.6-16.1；正面装 SW8 不碰电池（盘 z20..22 在板上方）"),',
    '        ("--", "BATTERY 903040 projection", -2.00, 0.00, "B", "v3.3：电池中心 **case 28**（board x −2）不变 → case x8..48 / board −22..+18，y −15..+15 / case y5..35，z6.6-16.1；SW8 正面装不碰电池"),')
rep('        ("--", "SW8 DIAL keepout (front)", 21.00, -11.30, "F", "正面盘投影 Ø14.5（盘下方单独占用）；正面该区域不能再放器件；SW10 已移到 case(34,5.9)"),',
    '        ("--", "SW8 DIAL keepout (front)", -21.00, -11.30, "F", "正面盘投影 Ø14.5 + keepout r7.55（mech v3.3）：盘心 case(9.0,8.7) → 覆盖 case x1.45..16.55 / y1.15..16.25；该区内正面禁放器件（RGB 已移到 case(20,5.5/8/10.5)）"),')
rep('        ("--", "DIAL RIM (front, plan A)", 13.75, -11.30, "F", "盘缘 board x 13.75..28.25 / case x43.75..58.25（r7.25）；盘缘离右壁内面 58.5 留 **0.25mm** ✓；下沿 case y1.45 仍在底条 y0..2.5 区（1.05mm）→ 底条/屏 bezel 开月牙让位由 mech 出图"),',
    '        ("--", "DIAL RIM (front, v3.3 LEFT)", -28.25, -11.30, "F", "盘缘 board x -28.25..-13.75 / case x1.75..16.25、case y1.45..15.95（r7.25）；距左壁内面 1.5 留 **0.25mm** ✓、距屏框 y16.5 留 0.55 ✓；下沿 y1.45 在底条 y0..2.5 平面投影内 → mech 已确认不需月牙（盘 z20..22 悬于凸边 z18..19.5 上方 0.5mm）"),')
rep('        ("--", "J5 pogo window (mech v3.1)", -24.80, 0.00, "B", "pogo board x -27.6..-22.0 / y -6.6..+6.6；后盖探针窗口 case x2.4..8、case y13.4..26.6（5×Ø1.8 + 1mm 凹台）"),',
    '        ("--", "J5 pogo window (mech v3.1)", -24.80, 0.00, "B", "pogo board x -27.6..-22.0 / y -6.6..+6.6；后盖探针窗口 case x2.4..8、case y13.4..26.6（5×Ø1.8 + 1mm 凹台）"),\n'
    '        ("--", "DIAL vs LEFT-WALL parts (z check)", -21.00, -11.30, "F", "**待 mech 确认**：J1 USB-C（case(2.5,6.5)，本体向板内 ~8.3）与 SW1 电源开关（case(2.5,14)，本体 8.8x3.8）在盘投影 case x1.75..16.25/y1.45..15.95 内；若两者顶面 z<=19.5（左壁开口 z16..19.5）则盘底 z20 留 0.5 可过；若为正面装（顶面 z~21+）则与编码器本体 z18..20 冲突 -> 需改背面装/移右壁/改壳"),\n'
    '        ("--", "SW8 BODY bbox (rot90, true body)", -21.00, -11.30, "F", "真本体 11.1x10 转 90 度 -> 10(x)x11.1(y)：case x4.0..14.0 / y3.15..14.25（z18..20）；全部在板内、屏框 y16.5 之下；mech 若按未转 bbox(11.1x10) 排版请按此更新"),')

# ---------------- 6) checks key rename
rep('        ("J1", "USB-C J1"), ("SW1", "Power switch SW1"), ("SW8", "SW8 dial center (planA)"),',
    '        ("J1", "USB-C J1"), ("SW1", "Power switch SW1"), ("SW8", "SW8 dial center (v3.3)"),')

# ---------------- 7) SW8 offset special-case: rot90 (two places)
old_case = '''            ox, oy = BODY_OFF["SW8"]
            if rot == 180:
                ox, oy = -ox, -oy'''
new_case = '''            ox, oy = BODY_OFF["SW8"]
            if rot == 90:
                ox, oy = -oy, ox
            elif rot == 180:
                ox, oy = -ox, -oy'''
rep(old_case, new_case, cnt=2)

# ---------------- 8) coord-check risk section (v3.3)
start_anchor = '    lines.append("- **v0.3e→v0.3f 不变项（Lead m01890）**'
end_anchor = '    open(mdp, "w", encoding="utf-8").write("".join(lines))'
i = s.index(start_anchor)
j = s.index(end_anchor)
new_risk = '''    lines.append("- **v3.3 置位（mech m02037 / v3_3_case_coords_for_hw.csv）**：拨轮镜像到左侧，盘心 case(9.0,8.7)；SW10/SW9 本体转 90°；SW6/SW7 移到 case(36,12)/(53,5.5)；电池 28 不变。\\n")
    lines.append("- 盘缘 case x **1.75..16.25** / y **1.45..15.95**：距左壁内面 1.5 留 **0.25mm** ✓；距屏框 y16.5 留 0.55 ✓；下沿在底条 y0..2.5 投影内但 mech 确认不需月牙（盘 z20..22 高于凸边 z18..19.5）。\\n")
    lines.append("- SW8 焊盘：rot90 锚点 board(-18.54,-11.3)=case(11.46,8.7)；信号焊盘 A/S/C/B 在 **board x -13.28、board y -15.30/-12.77/-9.83/-7.30（case x16.72 / y4.70..12.70）**，距盘心 7.72mm > 7.25 → 盘缘外可焊；机械脚 1..6 落 board x -23.80..-15.58 / y -16.70..-5.90，全部在板内（case x6.20..14.42 / y3.30..14.10）。**注：rot0 焊盘出板、rot180 焊盘顶到屏框 16.42、rot270 焊盘进左壁，故只能 rot90**。\\n")
    lines.append("- **待 mech 确认①**：J1 USB-C（case(2.5,6.5)）与 SW1 电源开关（case(2.5,14)）都在盘投影内。若为正面装（本体顶面 z~21+）会与编码器本体 z18..20 冲突；若为背面装/顶面 <=19.5 则盘底 z20 留 0.5mm 可过。请确认两者安装面与 z 包络（壳未改，左壁开口 z16..19.5 意味着顶面 <=19.5）。\\n")
    lines.append("- **待 mech 确认②**：微动长柄标 z25.3..31.3，超壳厚 22 达 9.3mm；请确认是否外凸（甲板开放）或笔误（预期柄顶 <=22）。\\n")
    lines.append("- SW10/SW9 本体转 90°（6.1x13.1）：SW10 case x22.95..29.05 / y2.45..15.55；SW9 case x42.95..49.05 / y2.45..15.55（mech 按 5.8x12.8 填 x23.1..28.9/y2.6..15.4，差 0.15 为封装真实尺寸）；SW10 与 SW6 间隙 4.27 ✓、SW9 与 SW7 间隙 1.28 ✓、SW9 与 J4（背面 case(50,17)）异面不冲突。\\n")
    lines.append("- RGB D3/D4/D5 v0.3g 移到 case(20,5.5)/(20,8)/(20,10.5)（board -10,-14.5/-12/-9.5）：距盘心 11.2mm > keepout 7.55，避开盘体与 SW10 本体，仍在甲板开口内可见。\\n")
    lines.append("- SW8 6 个机械脚当前悬空（原理图只接 A/S/C/B）；如需屏蔽并入 GND 待评估。\\n")
    lines.append("- 固件：SIQ-02FVS3 = 15 detent/圈 = 24°/格；8°/格 = 每 detent 拆 3 步（24/3）。\\n")
'''
s = s[:i] + new_risk + s[j:]

# ---------------- 8b) preview fixes (CCW rotation, v3.3 fixtures)
rep('''    if rot in (90, 270):
        w, h = h, w
        ox, oy = oy, -ox''',
    '''    if rot == 90:
        w, h = h, w
        ox, oy = -oy, ox
    elif rot == 270:
        w, h = h, w
        ox, oy = oy, -ox''')
rep('''    crect(14 - 3.2, 7 - 2.9, 14 + 3.2, 7 + 2.9, (120, 120, 120), 1, label="SW9 hole")
    crect(34 - 3.2, 5.9 - 2.9, 34 + 3.2, 5.9 + 2.9, (120, 120, 120), 1, label="SW10 hole (moved)")
    for hx in (24, 36):
        px, py = P(hx, 12.5)
        dr.ellipse([px - 2.8 * S, py - 2.8 * S, px + 2.8 * S, py + 2.8 * S], outline=(120, 120, 120), width=1)''',
    '''    crect(26 - 3.2, 9 - 2.9, 26 + 3.2, 9 + 2.9, (120, 120, 120), 1, label="SW10 hole")
    crect(46 - 3.2, 9 - 2.9, 46 + 3.2, 9 + 2.9, (120, 120, 120), 1, label="SW9 hole")
    for hx, hy in ((36, 12), (53, 5.5)):
        px, py = P(hx, hy)
        dr.ellipse([px - 2.8 * S, py - 2.8 * S, px + 2.8 * S, py + 2.8 * S], outline=(120, 120, 120), width=1)''')
rep('    px, py = P(51.0, 8.7)\n    dr.ellipse([px - 7.25 * S, py - 7.25 * S, px + 7.25 * S, py + 7.25 * S], outline=(200, 140, 0), width=2)',
    '    px, py = P(9.0, 8.7)\n    dr.ellipse([px - 7.25 * S, py - 7.25 * S, px + 7.25 * S, py + 7.25 * S], outline=(200, 140, 0), width=2)')
rep('"V3 PCB layout v0.3f (plan A)  CASE 60x40 / BOARD 55x35 R2 (plain) - SW8 FRONT dial case(51.0,8.7), SW10 case(34,5.9), battery center 28"',
    '"V3 PCB layout v0.3g (mech v3.3)  CASE 60x40 / BOARD 55x35 R2 (plain) - SW8 FRONT dial case(9.0,8.7) LEFT, SW10 case(26,9), SW9 case(46,9), battery center 28"')

# ---------------- 9) global version rename
s = s.replace("v0.3f", "v0.3g")

io.open(DST, "w", encoding="utf-8", newline="\n").write(s)
print("written", DST, len(s))
