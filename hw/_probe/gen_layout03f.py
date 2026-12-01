# -*- coding: utf-8 -*-
"""v0.3f V3 板最终置位候选（Lead m01919）：删 V1/V2 五键 DNP 件 SW2/SW3/SW12/SW13/J3；
SW6/SW7 轻触换 4.5mm 高（TS-1187A-B-I-B C2885114，5.1x5.1 P3.70 **同封装**，帽顶 z22.5）；
SW8 正面 rot180 盘心 case(51.0,8.7)、SW10 case(34,5.9)、电池中心 28、板框普通 55x35 R2 不变。
输出：布局 CSV（case/board/EDA 三列，误差自检 0）+ 预览 PNG + 板框 DXF(BOARD, case 坐标) + 坐标对照 MD
坐标口径：mech README-V3-case-to-board-map.md v1
  CASE 原点=机身正面左下，+x 右 +y 上；BOARD 原点=板心=case(30,20)，同向无旋转；
  eda_x = board_x + 27.5, eda_y = 17.5 - board_y
"""
import csv, math, os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"E:\6_harness\car-edc"
HW = os.path.join(ROOT, "hw", "car-edc-hw-v1")
EXP = os.path.join(HW, "exports")
MECH = os.path.join(ROOT, "mech", "exports")
os.makedirs(EXP, exist_ok=True)

CW, CH = 60.0, 40.0
BX, BY = 30.0, 20.0
BW, BH = 55.0, 35.0
R_CORNER = 2.0
NOTCH_X = 26.0            # board x of notch inner wall
NOTCH_Y0, NOTCH_Y1 = -17.5, -2.5   # board y span of notch
NOTCH_R = 0.6
HOLE_R = 1.1              # dia 2.2
HOLES = [(-25.3, 16.0), (25.3, 16.0)]
BAT = (-2.0, 0.0, 40.0, 30.0)      # board center + w,h  (projection)
DECK = (0.0, -10.5, 57.0, 14.0)    # board center + w,h of deck opening (case x1.5-58.5, y2.5-16.5)
SCREEN = (0.0, 7.25, 40.0, 22.0)


def case_of(bx, by):
    return bx + BX, by + BY


def eda_of(bx, by):
    return bx + 27.5, 17.5 - by


# ---------------------------------------------------------------- device table
# ref: (device, board_x, board_y, side, rot, note)   side: F=正面 / B=背面 / E=板边
DEV = {}
SW_NOTES = {
    "J1": "USB-C 16P 沉板母座，贴板左边缘(board x=-27.5)，开口朝 -x",
    "SW1": "电源拨动开关，贴板左边缘，拨柄朝 -x；须换 1A 额定型号",
    "SW9": "HX DM1-3P 1A 油门微动（长柄穿甲板方孔 case(14,7)）",
    "SW10": "HX DM1-3P 1A 刹车微动（方案A 让位）：移到 **case(34,5.9)=board(4,-14.1)**（与 SW7 本体留 0.05mm 间隙）",
    "SW6": "TS-1187A 启动键，Ø5.6 露头孔 case(24,12.5)",
    "SW7": "TS-1187A 模式键，Ø5.6 露头孔 case(36,12.5)",
    "SW8": "SIQ-02FVS3-360 编码器，**正面装（方案A）**：盘朝上、轴 z、盘 Ø14.5×2.0、总高 4.0mm（盘顶 z≈22）；rot180（封装原点 board(21.0,-8.84)=case(51.0,11.16)；盘心 board(21.0,-11.3)=case(51.0,8.7)）使 A/S/C/B 焊盘落在板内、盘外",
    "J3": "2.54 8P 排针接 1.47in LCD；模块 40×22 覆盖板正面 y -3.75..+18.25",
    "J5": "5P 2.54 pogo SWD，板背面左边缘条带",
    "J2": "电池连接：v0.3f 改为 **裸焊线盘 2 个**（1.5x1.5mm，间距 2.5mm，高~0.1mm）；去掉 5.33mm 高 JST 座（板下只有 0.3mm）",
    "J4": "喇叭 2pin，板背面电池右侧（偏离 mech 建议 (+14,-9)，该点落在电池投影内）",
}
# majors
D_MAJORS = {
    "U1": ("STM32F411CEU6", 2.0, 7.0, "F", 0, "UFQFPN-48 7x7 主控"),
    "U2": ("TP4056_C382139", -20.0, 12.5, "F", 0, "线性充电 IC（C382139）"),
    "U3": ("AP2112K-3.3TRG1", -20.0, 9.0, "F", 0, "3.3V LDO 600mA"),
    "U4": ("MAX98357AETE+T", 14.0, 10.0, "F", 0, "I2S 功放"),
    "U5": ("DW01A_C18164398", -25.0, 3.0, "F", 0, "锂电保护"),
    "U6": ("LM66100DCKR", -20.0, 5.5, "F", 0, "电池侧理想二极管"),
    "Q1": ("FS8205A", -25.0, 0.0, "F", 0, "双 NMOS（电池负端开关）"),
    "D6": ("SS14_C53058726", -15.0, 14.0, "F", 0, "VBUS 侧肖特基"),
    "Y1": ("NX5032GA-25MHZ-STD-CSK-4", -6.0, 3.5, "F", 0, "25MHz 晶振"),
    "D1": ("KT-0603R", -17.0, 13.0, "F", 0, "充电指示红"),
    "D2": ("KT-0805G", -17.0, 10.5, "F", 0, "充满指示绿"),
    "D3": ("KT-0603R", -24.0, -9.5, "F", 0, "RGB-R 正面，移入甲板开口区（board y-17.5..-3.5）透出可见；v0.3f结论）"),
    "D4": ("KT-0805G", -24.0, -12.0, "F", 0, "RGB-G 正面，甲板开口区可见（v0.3f）"),
    "D5": ("KT-0603B", -24.0, -14.5, "F", 0, "RGB-B 正面，甲板开口区可见（v0.3f）"),
    "JP1": ("XH2.54-2P 直插", 10.5, 3.0, "F", 0, "BOOT0 跳线；直插 7mm 高会顶前壳（z18→20.5），v0.4 换 1.25 卧贴/贴片焊盘"),
    "JP2": ("XH2.54-2P 直插", 17.5, 3.0, "F", 0, "GAIN 跳线：短接=12dB / 悬空=9dB；直插 7mm 高，v0.4 换 1.25 卧贴"),
    "SW11": ("MT-0-123-L001-D000-RS", -9.0, 12.5, "F", 0, "DNP 金属拨杆（V3 不贴）"),
}
# edge/mech-locked
D_LOCK = {
    "J1": ("USB-TYPE_C16P沉", -27.5, -13.5, "E", 270, SW_NOTES["J1"]),
    "SW1": ("SS12D00G3_C50377147", -27.5, -6.0, "E", 270, SW_NOTES["SW1"]),
    "SW8": ("SIQ-02FVS3", 21.00, -8.84, "F", 180, SW_NOTES["SW8"]),
    "SW9": ("HX DM1-3P 1A", -16.0, -13.0, "F", 0, SW_NOTES["SW9"]),
    "SW10": ("HX DM1-3P 1A", 4.0, -14.1, "F", 0, SW_NOTES["SW10"]),
    "SW6": ("TS-1187A-B-I-B", -6.0, -7.5, "F", 0, SW_NOTES["SW6"] + "；V3 轻触 **4.5mm 高** TS-1187A-B-I-B（C2885114，5.1x5.1 P3.70 同封装，H4.5）→ 帽顶 z22.5，仅比盘顶 z22 高 0.5mm；封装/坐标不变（Lead m02004 已定）"),
    "SW7": ("TS-1187A-B-I-B", 6.0, -7.5, "F", 0, SW_NOTES["SW7"] + "；V3 轻触 **4.5mm 高** TS-1187A-B-I-B（C2885114，5.1x5.1 P3.70 同封装，H4.5）→ 帽顶 z22.5，仅比盘顶 z22 高 0.5mm；封装/坐标不变（Lead m02004 已定）"),
    "J5": ("5P-2.54PH", -24.8, 0.0, "B", 90, SW_NOTES["J5"]),
    "J2": ("WT125AL_1.25MMX2PIN", -12.0, 16.5, "B", 0, SW_NOTES["J2"]),
    "J4": ("WT125AL_1.25MMX2PIN", 20.0, -3.0, "B", 0, SW_NOTES["J4"]),
    "J6": ("XH2.54-2P 直插", 21.5, 1.5, "F", 0, "DNP 霍尔测试焊盘 PA4/PA5（V1/V2 预留）；直插 7mm 高会顶前壳，v0.4 换 1.25 卧贴/贴片焊盘"),
}
# passives front
D_PASS = {
    "R1": ("0402WGF1003TCE", -17.0, 4.5), "R2": ("0402WGF1003TCE", -17.0, 2.5),
    "R3": ("RMC04022.4K1%N", -23.0, 14.8), "R4": ("0402WGF1001TCE", -16.5, 11.0),
    "R5": ("0402WGF1001TCE", -16.5, 9.0), "R6": ("0402WGF1002TCE", 9.0, 8.0),
    "R7": ("0402WGF1002TCE", 11.0, 8.0), "R8": ("0402WGF3300TCE", -24.0, 4.0),
    "R9": ("0402WGF3300TCE", -24.0, 2.0), "R10": ("0402WGF3300TCE", -24.0, 0.0),
    "R11": ("0402WGF5101TCE", -21.0, -8.0), "R12": ("0402WGF5101TCE", -19.0, -8.0),
    "R13": ("0402WGF1000TCE", -22.5, 4.5), "R14": ("0402WGF2001TCE", -22.5, 1.5),
    "R15": ("0402WGF1003TCE", -12.0, 7.0), "R16": ("0402WGF1000TCE", 12.0, -0.5),
    "R17": ("0402WGF1003TCE", -9.0, 6.0), "R18": ("0402WGF1003TCE", -9.0, 4.0),
    "R19": ("0402WGF1003TCE", -12.0, 5.0),
    "C1": ("CL10A106KP8NNNC", -17.0, 16.0), "C2": ("CL10A106KP8NNNC", -14.0, 16.0),
    "C3": ("CL31A107MPHNNNE", -11.0, 16.0), "C4": ("CL10A106KP8NNNC", -3.5, 12.5),
    "C5": ("CL05A105KA5NQNC", -2.0, 2.0), "C6": ("CL05B104KO5NNNC", 6.5, 2.5),
    "C7": ("CL05B104KO5NNNC", 6.5, 11.5), "C8": ("CL10A475KO8NNNC", -8.5, 16.0),
    "C9": ("CL05B104KO5NNNC", 10.0, 9.0), "C10": ("CL05B104KO5NNNC", 11.5, 9.0),
    "C11": ("CL05B104KO5NNNC", 13.0, 9.0), "C12": ("CL05B104KO5NNNC", 18.5, 9.0),
    "C13": ("CL05B104KO5NNNC", 19.5, 6.0), "C14": ("CL05B104KO5NNNC", 17.0, 6.5),
    "C15": ("C1005NPO200JGTS", -6.0, 0.5), "C16": ("C1005NPO200JGTS", -3.5, 0.5),
    "C17": ("CL05A105KA5NQNC", -16.0, 3.0), "C18": ("CL05B104KO5NNNC", -13.0, 3.0),
    "C19": ("CL05A105KA5NQNC", 10.0, 6.0), "C20": ("CL05B104KO5NNNC", 12.0, 4.5),
    "C21": ("CL05B104KO5NNNC", 17.5, 12.0), "C22": ("CL05B104KO5NNNC", 10.5, 12.0),
    "C23": ("CL05B104KO5NNNC", -13.5, -5.0), "C24": ("CL05B104KO5NNNC", 13.5, -5.0),
    "C25": ("CL05B104KO5NNNC", -3.0, -5.0), "C26": ("CL05B104KO5NNNC", -21.5, 6.5),
    "C27": ("CL05B104KO5NNNC", -6.0, 7.5), "C28": ("CL10A106KP8NNNC", 14.0, 13.5),
}
for ref, (name, x, y, side, rot, note) in D_LOCK.items():
    DEV[ref] = (name, x, y, side, rot, note)
for ref, (name, x, y, side, rot, note) in D_MAJORS.items():
    DEV[ref] = (name, x, y, side, rot, note)
for ref, (name, x, y) in D_PASS.items():
    DEV[ref] = (name, x, y, "F", 0, "")

DNP = {"SW11", "J6"}

# approximate footprint body sizes (mm, x,y) for preview only
SIZE = {
    "STM32F411CEU6": (7.6, 8.5), "TP4056_C382139": (6.7, 7.1), "MAX98357AETE+T": (3.5, 4.0),
    "AP2112K-3.3TRG1": (3.6, 3.7), "DW01A_C18164398": (3.8, 3.6), "LM66100DCKR": (2.6, 2.6),
    "FS8205A": (3.8, 3.6), "SS14_C53058726": (6.9, 2.9), "NX5032GA-25MHZ-STD-CSK-4": (6.9, 3.9),
    "KT-0603R": (1.6, 0.8), "KT-0805G": (2.0, 1.2), "KT-0603B": (1.6, 0.8),
    "TS-1187A-B-A-B": (5.35, 7.0), "TS-1187A-B-I-B": (5.35, 7.0), "HX DM1-3P 1A": (13.1, 6.1), "MT-0-123-L001-D000-RS": (8.0, 8.0),
    "USB-TYPE_C16P沉": (11.6, 8.3), "SS12D00G3_C50377147": (8.8, 3.8), "TH2.54_8P_0.6": (21.0, 2.8),
    "5P-2.54PH": (13.25, 5.6), "WT125AL_1.25MMX2PIN": (7.65, 5.33), "XH2.54-2P 直插": (7.8, 5.9),
    "SIQ-02FVS3": (14.5, 14.5),
}
DEFAULT_SIZE = (1.0, 0.5)
# 板边/背面器件的"本体相对封装原点"偏移（mm），仅用于预览画本体
BODY_OFF = {"J1": (5.81, 0.0), "SW1": (4.4, 0.0), "SW8": (0.0, 2.46), "J5": (-2.8, 0.0),
            "J4": (0.0, 0.0), "J2": (0.0, 0.0)}
# 预览专用：把板边器件本体画进壳内（仅示意图，CSV 坐标不动）
DRAW_OFF = {"J1": (2.28, 0.0), "SW1": (2.0, 0.0)}


def part_rect(dev, bx, by, rot, side):
    w, h = SIZE.get(dev, DEFAULT_SIZE)
    ox, oy = BODY_OFF.get(dev, (0.0, 0.0))
    if rot in (90, 270):
        w, h = h, w
        ox, oy = oy, -ox
    elif rot == 180:
        ox, oy = -ox, -oy
    cx, cy = bx + ox, by + oy
    dx, dy = DRAW_OFF.get(dev, (0.0, 0.0))
    cx, cy = cx + dx, cy + dy
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


# ---------------------------------------------------------------- mech reference rows for zero-error check
MECH_ROWS = {
    "M2 screw hole L": (-25.30, 16.00), "M2 screw hole R": (25.30, 16.00),
    "USB-C J1": (-27.50, -13.50), "Power switch SW1": (-27.50, -6.00),
    "Wheel axis": (30.00, -10.00), "Encoder body": (24.00, -10.00),
    "Micro switch SW9 throttle": (-16.00, -13.00), "Micro switch SW10 brake": (4.00, -14.10), "SW8 dial center (planA)": (21.00, -11.30),
    "Tact SW6 start": (-6.00, -7.50), "Tact SW7 mode": (6.00, -7.50),
    "Speaker": (0.00, -7.00), "Battery 903040": (-2.00, 0.00),
    "Screen module": (0.00, 7.25), "Speaker wire pads (rec.)": (14.00, -9.00),
    "Battery J6 (rec.)": (-12.00, 16.50),
}


def fmt(v):
    return ("%.2f" % v).rstrip("0").rstrip(".") if abs(v - round(v, 2)) < 1e-9 else "%.2f" % v


def main():
    rows = []
    errs = []
    # structural rows
    struct = [
        ("--", "STRUCT: BOARD outline PLAIN", 0, 0, "-", "v0.3f: board 55x35 R2, **no wheel notch** (encoder flat dial on FRONT, axis z; dial rim overhangs board right edge)"),
        ("M2", "M2 screw hole L (dia2.2)", -25.30, 16.00, "-", "through hole, self-tapping M2"),
        ("M2", "M2 screw hole R (dia2.2)", 25.30, 16.00, "-", "through hole"),
        ("--", "DIAL CENTER (front, plan A)", 21.00, -11.30, "F", "用户方案A（v0.3f）：盘心 board(21.0,-11.3)=case(51.0,8.7)；盘 Ø14.5 → 盘缘 case x43.75..58.25 / y1.45..15.95（r=7.25）；盘顶 z≈22.0（本体 z18..20、盘 z20..22）"),
        ("--", "SW8 anchor (front, rot180)", 21.00, -8.84, "F", "封装原点 board(21.0,-8.84)=case(51.0,11.16)；盘心=原点+rot180(BODY_OFF(0,2.46))=(21.0,-11.3)；A/S/C/B 焊盘 board x 17.00/19.53/22.47/25.00、y -3.58，距盘心 7.86~8.70mm > 7.25"),
        ("--", "BATTERY 903040 projection", -2.00, 0.00, "B", "v0.3f：电池中心回 **case 28**（board x −2）→ case x8..48 / board −22..+18，y −15..+15 / case y5..35，z6.6-16.1；正面装 SW8 不碰电池（盘 z20..22 在板上方）"),
        ("--", "DECK opening limit", 0.00, -10.50, "F", "case x1.5-58.5/y2.5-16.5 (=board y -17.5..-3.5): front parts <=1.5mm"),
        ("--", "SCREEN module 40x22", 0.00, 7.25, "F", "on PCB front, covers board y -3.75..+18.25; parts under it <=2.5mm"),
        ("--", "SPEAKER dia20", 0.00, -7.00, "B", "in rear shell cavity (not on PCB); wire pads J4 at board (+20,-3)"),
        ("--", "SW8 DIAL keepout (front)", 21.00, -11.30, "F", "正面盘投影 Ø14.5（盘下方单独占用）；正面该区域不能再放器件；SW10 已移到 case(34,5.9)"),
        ("--", "DIAL RIM (front, plan A)", 13.75, -11.30, "F", "盘缘 board x 13.75..28.25 / case x43.75..58.25（r7.25）；盘缘离右壁内面 58.5 留 **0.25mm** ✓；下沿 case y1.45 仍在底条 y0..2.5 区（1.05mm）→ 底条/屏 bezel 开月牙让位由 mech 出图"),
        ("--", "REMOVED from V3 placement", 0.00, 0.00, "-", "V3 板不再共用 V1/V2 五键版：**SW2/SW3/SW12/SW13/J3 已从 PCB 置位移除**（原理图保留 DNP/件号，CSV 不列；mech v3.2-A 报的 SW3 与刹车干涉、SW12/SW13 伸出甲板、J3 在屏下全部消除）"),
        ("--", "TACT 4.5mm same-footprint (V3 BOM)", 0.00, 0.00, "-", "SW6/SW7 轻触定 **TS-1187A-B-I-B（C2885114）**：5.1x5.1、H4.5、SMD、焊盘 P3.70 LS6.5（**与现 TS-1187A-B-A-B 同封装，封装/置位不动**）→ 帽顶 z18+4.5=22.5，仅比盘顶 z22 高 0.5mm，基本齐平；原 TS-1187A-B-A-B（C318884，H5.1）帽顶 23.1 高 1.1mm。Lead m02004 拍板否决 6x6 4.0mm 方案（换封装+BOM+结构孔不值得）。v0.4 只需替换料号并更新 BOM。"),
        ("--", "J5 pogo window (mech v3.1)", -24.80, 0.00, "B", "pogo board x -27.6..-22.0 / y -6.6..+6.6；后盖探针窗口 case x2.4..8、case y13.4..26.6（5×Ø1.8 + 1mm 凹台）"),
    ]
    for sid, name, bx, by, side, note in struct:
        cx, cy = case_of(bx, by)
        ex, ey = eda_of(bx, by)
        rows.append([sid, name, side, "", fmt(cx), fmt(cy), fmt(bx), fmt(by), fmt(20 - by), fmt(ex), fmt(ey), note])
    # devices
    for ref in sorted(DEV.keys(), key=lambda r: (r[0], r[1:].zfill(3))):
        dev, bx, by, side, rot, note = DEV[ref]
        cx, cy = case_of(bx, by)
        ex, ey = eda_of(bx, by)
        if ref in DNP:
            note = ((note + "；") if note else "") + "DNP(不贴)"
        rows.append([ref, dev, side, rot, fmt(cx), fmt(cy), fmt(bx), fmt(by), fmt(20 - by), fmt(ex), fmt(ey), note])
        # zero-error check against mech published table (case coords)
        for key, (mx, my) in MECH_ROWS.items():
            if key.split()[-1] == ref or key.endswith(" " + ref):
                pass
    # explicit zero-error checks
    checks = [
        ("J1", "USB-C J1"), ("SW1", "Power switch SW1"), ("SW8", "SW8 dial center (planA)"),
        ("SW9", "Micro switch SW9 throttle"), ("SW10", "Micro switch SW10 brake"),
        ("SW6", "Tact SW6 start"), ("SW7", "Tact SW7 mode"),
        ("J2", "Battery J6 (rec.)"),
    ]
    maxerr = 0.0
    for ref, key in checks:
        dev, bx, by, side, rot, note = DEV[ref]
        mx, my = MECH_ROWS[key]
        if ref == "SW8":
            ox, oy = BODY_OFF["SW8"]
            if rot == 180:
                ox, oy = -ox, -oy
            px_check, py_check = bx + ox, by + oy
        else:
            px_check, py_check = bx, by
        e = max(abs(px_check - mx), abs(py_check - my))
        maxerr = max(maxerr, e)
        if e > 1e-9:
            errs.append("%s vs mech %s: d=%s" % (ref, key, e))
    # holes as devices? keep separate rows above
    csvp = os.path.join(EXP, "car-edc-hw-v1_layout-v0.3f.csv")
    with open(csvp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Ref", "Device", "Side(F/B/E)", "Rot(deg)", "Case_X", "Case_Y", "Board_X", "Board_Y",
                    "Board_Y_raw", "EDA_X", "EDA_Y", "Note"])
        w.writerows(rows)
    print("csv rows:", len(rows), "devices:", len(DEV), "maxerr_vs_mech:", maxerr, "errs:", errs)

    # ------------------------------------------------------------ board outline DXF (case coords, BOARD)
    def arc_pts(cx, cy, r, a0, a1, n=8):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                 cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    x0, x1 = BX - BW / 2, BX + BW / 2      # 2.5 .. 57.5 case
    y0, y1 = BY - BH / 2, BY + BH / 2      # 2.5 .. 37.5
    # v0.3f: plain 55x35 rounded rect R2 (no wheel notch; encoder = flat dial, axis ⊥ board)
    pts = []
    pts += arc_pts(x0 + R_CORNER, y0 + R_CORNER, R_CORNER, 180, 270)
    pts.append((x1 - R_CORNER, y0))
    pts += arc_pts(x1 - R_CORNER, y0 + R_CORNER, R_CORNER, 270, 360)
    pts.append((x1, y1 - R_CORNER))
    pts += arc_pts(x1 - R_CORNER, y1 - R_CORNER, R_CORNER, 0, 90)
    pts.append((x0 + R_CORNER, y1))
    pts += arc_pts(x0 + R_CORNER, y1 - R_CORNER, R_CORNER, 90, 180)
    pts.append((x0, y0 + R_CORNER))

    dxf = []
    def L(layer, xa, ya, xb, yb):
        dxf.extend([0, "LINE", 8, layer, 10, "%.4f" % xa, 20, "%.4f" % ya, 30, "0",
                    11, "%.4f" % xb, 21, "%.4f" % yb, 31, "0"])
    def C(layer, cx, cy, r):
        dxf.extend([0, "CIRCLE", 8, layer, 10, "%.4f" % cx, 20, "%.4f" % cy, 30, "0", 40, "%.4f" % r])
    for i in range(len(pts) - 1):
        L("BOARD", pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
    L("BOARD", pts[-1][0], pts[-1][1], pts[0][0], pts[0][1])
    for hx, hy in HOLES:
        C("HOLES", BX + hx, BY + hy, HOLE_R)
    # reference layers
    C("KEEPOUT_REF", BX + 21.45, BY - 11.75, 7.25)
    L("KEEPOUT_REF", BX - 22, BY - 15, BX + 18, BY - 15); L("KEEPOUT_REF", BX + 18, BY - 15, BX + 18, BY + 15)
    L("KEEPOUT_REF", BX + 18, BY + 15, BX - 22, BY + 15); L("KEEPOUT_REF", BX - 22, BY + 15, BX - 22, BY - 15)
    L("DECK_REF", BX - 28.5, BY - 17.5, BX + 28.5, BY - 17.5)
    L("DECK_REF", BX + 28.5, BY - 17.5, BX + 28.5, BY - 3.5)
    L("DECK_REF", BX + 28.5, BY - 3.5, BX - 28.5, BY - 3.5)
    L("DECK_REF", BX - 28.5, BY - 3.5, BX - 28.5, BY - 17.5)
    hdr = [0, "SECTION", 2, "HEADER", 9, "$ACADVER", 1, "AC1009", 9, "$INSUNITS", 70, 4, 0, "ENDSEC",
           0, "SECTION", 2, "TABLES", 0, "TABLE", 2, "LAYER", 70, 4]
    for nm, col in [("BOARD", 7), ("HOLES", 1), ("KEEPOUT_REF", 8), ("DECK_REF", 8)]:
        hdr += [0, "LAYER", 2, nm, 70, 0, 62, col, 6, "CONTINUOUS"]
    hdr += [0, "ENDTAB", 0, "ENDSEC", 0, "SECTION", 2, "ENTITIES"]
    dxfp = os.path.join(EXP, "car-edc-hw-v1_board_outline_v0.3f.dxf")
    with open(dxfp, "w", encoding="ascii") as f:
        f.write("\n".join(str(v) for v in hdr + dxf + [0, "ENDSEC", 0, "EOF"]) + "\n")
    print("dxf:", dxfp)

    # ------------------------------------------------------------ preview PNG (case coords, +y up)
    S = 16
    MG = 34
    W, H = int(CW * S + 2 * MG), int(CH * S + 2 * MG + 40)
    img = Image.new("RGB", (W, H), (255, 255, 255))
    dr = ImageDraw.Draw(img)

    def P(cx, cy):
        return (MG + cx * S, MG + (CH - cy) * S)

    def rect(board_rect, color, width=1, dash=False):
        bx0, by0, bx1, by1 = board_rect
        cx0, cy0 = case_of(bx0, by0); cx1, cy1 = case_of(bx1, by1)
        p0 = P(cx0, cy1); p1 = P(cx1, cy0)
        if dash:
            # simple dashed rectangle
            for xx in range(int(p0[0]), int(p1[0]), 6):
                dr.line([(xx, p0[1]), (min(xx + 3, p1[0]), p0[1])], fill=color)
                dr.line([(xx, p1[1]), (min(xx + 3, p1[0]), p1[1])], fill=color)
            for yy in range(int(p0[1]), int(p1[1]), 6):
                dr.line([(p0[0], yy), (p0[0], min(yy + 3, p1[1]))], fill=color)
                dr.line([(p1[0], yy), (p1[0], min(yy + 3, p1[1]))], fill=color)
        else:
            dr.rectangle([p0, p1], outline=color, width=width)

    def poly_case(pts_c, color, width=1):
        pp = [P(x, y) for x, y in pts_c]
        dr.line(pp + [pp[0]], fill=color, width=width)

    # case outline R3
    case_pts = []
    case_pts += arc_pts(0 + 3, 0 + 3, 3, 180, 270); case_pts.append((CW - 3, 0)); case_pts += arc_pts(CW - 3, 3, 3, 270, 360)
    case_pts.append((CW, CH - 3)); case_pts += arc_pts(CW - 3, CH - 3, 3, 0, 90)
    case_pts.append((3, CH)); case_pts += arc_pts(3, CH - 3, 3, 90, 180)
    poly_case(case_pts, (0, 0, 0), 2)
    # board
    poly_case(pts, (0, 90, 200), 2)
    def crect(x0, y0, x1, y1, color, width=1, dash=False, label=None):
        p0 = P(x0, y1); p1 = P(x1, y0)
        if dash:
            for xx in range(int(p0[0]), int(p1[0]), 6):
                dr.line([(xx, p0[1]), (min(xx + 3, p1[0]), p0[1])], fill=color)
                dr.line([(xx, p1[1]), (min(xx + 3, p1[0]), p1[1])], fill=color)
            for yy in range(int(p0[1]), int(p1[1]), 6):
                dr.line([(p0[0], yy), (p0[0], min(yy + 3, p1[1]))], fill=color)
                dr.line([(p1[0], yy), (p1[0], min(yy + 3, p1[1]))], fill=color)
        else:
            dr.rectangle([p0, p1], outline=color, width=width)
        if label:
            dr.text((p0[0] + 2, p0[1] + 1), label, fill=color)

    # case-coordinate features
    crect(12.75, 18.0, 47.25, 36.5, (200, 60, 60), 2, label="screen window 34.5x18.5")
    crect(1.5, 2.5, 58.5, 16.5, (170, 170, 170), 1, dash=True, label="deck opening")
    crect(0.0, 2.0, 1.6, 11.0, (200, 120, 0), 2)   # USB-C opening in left wall
    crect(0.0, 12.0, 1.6, 16.0, (160, 90, 200), 2)  # power switch opening
    crect(14 - 3.2, 7 - 2.9, 14 + 3.2, 7 + 2.9, (120, 120, 120), 1, label="SW9 hole")
    crect(34 - 3.2, 5.9 - 2.9, 34 + 3.2, 5.9 + 2.9, (120, 120, 120), 1, label="SW10 hole (moved)")
    for hx in (24, 36):
        px, py = P(hx, 12.5)
        dr.ellipse([px - 2.8 * S, py - 2.8 * S, px + 2.8 * S, py + 2.8 * S], outline=(120, 120, 120), width=1)
    # speaker & wheel (light reference circles)
    px, py = P(30, 13)
    dr.ellipse([px - 10 * S, py - 10 * S, px + 10 * S, py + 10 * S], outline=(200, 200, 200), width=1)
    dr.text((px - 30, py - 4), "speaker D20", fill=(190, 190, 190))
    px, py = P(51.0, 8.7)
    dr.ellipse([px - 7.25 * S, py - 7.25 * S, px + 7.25 * S, py + 7.25 * S], outline=(200, 140, 0), width=2)
    dr.text((px - 26, py - 4), "dial D14.5 (front)", fill=(200, 140, 0))
    crect(58.5, 1.5, 60.0, 20.0, (200, 170, 220), 1, label="right wall")
    # battery projection (back side)
    rect((BAT[0] - BAT[2] / 2, BAT[1] - BAT[3] / 2, BAT[0] + BAT[2] / 2, BAT[1] + BAT[3] / 2), (0, 160, 0), 1, dash=True)
    # devices
    for ref, (dev, bx, by, side, rot, note) in DEV.items():
        col = (0, 90, 200) if side == "F" else ((0, 150, 90) if side == "B" else (200, 40, 40))
        if ref in DNP:
            col = (150, 150, 150)
        r = part_rect(dev, bx, by, rot, side)
        rect(r, col, 1)
        px, py = P(*case_of(bx, by))
        dr.text((px - 5, py - 4), ref, fill=(40, 40, 40))
    # holes
    for hx, hy in HOLES:
        px, py = P(*case_of(hx, hy))
        dr.ellipse([px - HOLE_R * S, py - HOLE_R * S, px + HOLE_R * S, py + HOLE_R * S], outline=(255, 0, 0), width=2)
    # legend
    lx, ly = MG, H - 34
    dr.text((lx, ly), "V3 PCB layout v0.3f (plan A)  CASE 60x40 / BOARD 55x35 R2 (plain) - SW8 FRONT dial case(51.0,8.7), SW10 case(34,5.9), battery center 28", fill=(0, 0, 0))
    dr.text((lx, ly + 14), "blue=FRONT  green=BACK  red=EDGE  gray=DNP  dash-green=battery projection(back)  orange=dial D14.5(front)", fill=(60, 60, 60))
    pngp = os.path.join(EXP, "car-edc-hw-v1_pcb-layout-v0.3f.png")
    img.save(pngp)
    print("png:", pngp)

    # ------------------------------------------------------------ overlay PNG with mech fit DXF
    def parse_dxf(path):
        lines = [l.strip() for l in open(path, encoding="utf-8", errors="ignore").read().splitlines()]
        ents = []
        i = 0
        cur = None
        while i + 1 < len(lines):
            code, val = lines[i], lines[i + 1]
            if code == "0":
                if cur: ents.append(cur)
                cur = {"type": val, "layer": "", "data": {}}
            elif cur is not None:
                if code == "8":
                    cur["layer"] = val
                else:
                    cur["data"].setdefault(code, []).append(val)
            i += 2
        if cur: ents.append(cur)
        return ents

    try:
        ents = parse_dxf(os.path.join(MECH, "v3_board_fit_for_eda.dxf"))
    except Exception as e:
        ents = []
        print("dxf parse fail", e)
    W2, H2 = int(CW * S + 2 * MG) + 120, int(CH * S + 2 * MG) + 80
    ov = Image.new("RGB", (W2, H2), (255, 255, 255))
    d2 = ImageDraw.Draw(ov)
    laycol = {"CASE_OUTLINE": (0, 0, 0), "OPENINGS": (200, 40, 40), "DEVICES": (120, 120, 120),
              "KEEPOUT": (255, 140, 0), "BOARD": (0, 90, 200), "BOARD_B": (150, 150, 255)}
    for e in ents:
        c = laycol.get(e["layer"])
        if not c:
            continue
        dd = e["data"]
        try:
            if e["type"] == "LINE":
                a = (MG + float(dd["10"][0]) * S, MG + (CH - float(dd["20"][0])) * S)
                b = (MG + float(dd["11"][0]) * S, MG + (CH - float(dd["21"][0])) * S)
                d2.line([a, b], fill=c, width=1)
            elif e["type"] == "CIRCLE":
                cx, cy, r = float(dd["10"][0]), float(dd["20"][0]), float(dd["40"][0])
                px, py = MG + cx * S, MG + (CH - cy) * S
                d2.ellipse([px - r * S, py - r * S, px + r * S, py + r * S], outline=c, width=1)
        except Exception:
            pass
    # our board outline (case coords) on top
    poly_case(pts, (0, 0, 255), 3)
    for hx, hy in HOLES:
        px, py = P(*case_of(hx, hy))
        d2.ellipse([px - HOLE_R * S, py - HOLE_R * S, px + HOLE_R * S, py + HOLE_R * S], outline=(0, 0, 255), width=2)
    for ref, (dev, bx, by, side, rot, note) in DEV.items():
        px, py = P(*case_of(bx, by))
        d2.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(0, 120, 255))
    d2.text((MG, H2 - 46), "overlay: BLACK=CASE_OUTLINE  RED=OPENINGS  GRAY=DEVICES  ORANGE=KEEPOUT (mech v3_board_fit_for_eda.dxf)  BLUE=our BOARD + device anchors", fill=(0, 0, 0))
    d2.text((MG, H2 - 30), "NOTE: v0.3f = plain 55x35 R2 (no notch). mech DXF BOARD layer still draws the old notch at case x~26 + diagonal left edge -> ignore its BOARD layer; trust CSV/README numbers", fill=(150, 30, 30))
    ovp = os.path.join(EXP, "car-edc-hw-v1_pcb-v0.3f_overlay-mech.png")
    ov.save(ovp)
    print("overlay:", ovp, "dxf_ents:", len(ents))

    # ------------------------------------------------------------ coord check MD
    mdp = os.path.join(EXP, "car-edc-hw-v1_coord-check-v0.3f.md")
    lines = []
    lines.append("# v0.3f 坐标对照（case / board / EDA）\n")
    lines.append("口径：`mech\\README-V3-case-to-board-map.md` v1（2026-11-30）。\n")
    lines.append("`case → board: board_x = case_x - 30, board_y = case_y - 20`（同向无旋转/镜像）\n")
    lines.append("`board → EDA: eda_x = board_x + 27.5, eda_y = 17.5 - board_y`\n")
    lines.append("`Board_Y_raw = 20 - case_y`（若上游采用 y 向下口径，用它回改；本表主列 Board_Y 与 mech 表一致）\n")
    lines.append("\n器件总数 **%d**（其中 DNP %d：%s），结构行 %d。\n" % (len(DEV), len(DNP), ", ".join(sorted(DNP)), len(struct)))
    lines.append("\n## 与 mech 发布表逐项核对（board 坐标，误差须为 0）\n")
    lines.append("| Ref | mech board (x,y) | 本 CSV board (x,y) | 误差 |\n|---|---|---|---|\n")
    for ref, key in checks:
        dev, bx, by, side, rot, note = DEV[ref]
        mx, my = MECH_ROWS[key]
        if ref == "SW8":
            ox, oy = BODY_OFF["SW8"]
            if rot == 180:
                ox, oy = -ox, -oy
            cbx, cby = bx + ox, by + oy
        else:
            cbx, cby = bx, by
        e = max(abs(cbx - mx), abs(cby - my))
        lines.append("| %s | (%s, %s) | (%s, %s) | %s |\n" % (ref, mx, my, cbx, cby, "0" if e < 1e-9 else "%.3f" % e))
    lines.append("\n最大误差 = **%s**；未对齐项：%s\n" % (maxerr, errs if errs else "无"))
    lines.append("\n## 需确认/风险\n")
    lines.append("- **v0.3e→v0.3f 不变项（Lead m01890）**：盘心 case(51.0,8.7)、SW10 case(34,5.9)、电池中心 28、SW8 side F / rot180、板框普通 55x35 R2。\n")
    lines.append("- 盘缘：case x **43.75..58.25**（离右壁内面 58.5 留 **0.25mm** ✓）／y **1.45..15.95**；下沿 case y1.45 落在底条 case y0..2.5 的**平面投影内**，但 mech v3.2-A 已确认**不需要月牙让位**：甲板凸边只到 z18..19.5，盘体在 z20..22 悬于其上方 0.5mm；屏框在 y16.5 之上留 0.55mm。\n")
    lines.append("- SW8 焊盘：rot180 锚点 board(21.0,-8.84)=case(51.0,11.16)；信号焊盘 A/S/C/B 在 board x **17.00/19.53/22.47/25.00**、y **-3.58**，距盘心 7.86~8.70mm（>7.25，盘外 0.47mm 以上）→ **可焊不被挡**；6 机械脚在盘投影内（正常贴装）。\n")
    lines.append("- SW10 让位（本体 13.1x6.1，中心 case(34,5.9) → x27.45..40.55 / y **2.85..8.95**）：与 SW7（y9.00..16.00）**间隙 0.05mm** ✓（不再重叠）；与 SW9 间隙 6.90mm ✓；与 SW6 间隙 0.775mm ✓；下沿距板边 0.35mm ✓；距盘缘（case x43.75）3.20mm ✓。\n")
    lines.append("- **mech v3.2-A 已确认（m01914）**：盘缘 case x43.75..58.25/y1.45..15.95，距右壁内面 0.25mm、距屏框 0.55mm；本体投影 11.1x10 -> case x45.45..56.55/y3.7..13.7；keepout 盘心 r7.55；无需月牙让位/板框缺口。剩余仅「键帽顶面标高」归结构处理（PCB 不动）。\n")
    lines.append("- **v0.3f（V3 板最终置位候选，Lead m01919/m02004）**：删 SW2/SW3/SW12/SW13/J3 共 5 件；SW6/SW7 轻触定 **TS-1187A-B-I-B（C2885114，H4.5，5.1x5.1 P3.70 同封装）**→ 帽顶 z22.5，仅比盘顶 z22 高 0.5mm，封装/置位不动；其余（电池28/SW8正面rot180盘心51.0,8.7/SW10 34,5.9/普通55x35 R2）不变。\n")
    lines.append("- 器件数变化：80 → **75**（删 5 件）；DNP 仅 SW11(MT-0-123)/J6(霍尔焊盘)；v0.4 BOM 仅需换轻触料号 TS-1187A-B-I-B + 删除五键件（封装不变）。\n")
    lines.append("- 固件：SIQ-02FVS3 = **15 detent/圈 = 24°/格**；8°/格 = 每 detent 拆 3 步（24/3）。\n")
    lines.append("- SW8 6 个机械脚当前悬空（原理图只接 A/S/C/B）；如需屏蔽并入 GND 待评估。\n")
    open(mdp, "w", encoding="utf-8").write("".join(lines))
    print("md:", mdp)


if __name__ == "__main__":
    main()
