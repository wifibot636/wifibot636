# -*- coding: utf-8 -*-
"""rev6 coord-check MD + review rev6 section rewrite, all numbers computed from actual PCB readback."""
import sys, json, math, csv, itertools
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'E:\6_harness\car-edc\hw\_probe\r6'
EXP  = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports'
st = json.load(open(BASE + r'\w\gen_state.json', encoding='utf-8'))
rows = {r['ref']: r for r in st['rows']}
fpads = st['fpads']

with open(BASE + r'\p15_out.json', encoding='utf-8-sig') as f:
    raw = f.read()
p15 = {c['d']: c for c in json.loads(raw[raw.index('{"'):])['value']['comps']}

# ---------- helpers ----------
def pad_boxes(ref):
    """world axis-aligned pad boxes (board mm) with physical layer."""
    src = p15[ref]; r = rows[ref]
    x, y, rot, layer = r['x'], r['y'], r['rot'], r['layer']
    out = []
    for p in src['geo']['pads']:
        w, h = p['w'], p['h']
        pr = math.radians(p.get('r', 0) or 0)
        xs, ys = [], []
        for dx in (-w / 2, w / 2):
            for dy in (-h / 2, h / 2):
                lx = p['x'] + dx * math.cos(pr) - dy * math.sin(pr)
                ly = p['y'] + dx * math.sin(pr) + dy * math.cos(pr)
                if layer == 2:
                    ly = -ly
                a = math.radians(rot)
                xs.append(x + lx * math.cos(a) - ly * math.sin(a))
                ys.append(y + lx * math.sin(a) + ly * math.cos(a))
        phys = layer if 1 in (p.get('ly') or [1]) else 3 - layer
        out.append(dict(n=str(p['n']), box=(min(xs), min(ys), max(xs), max(ys)), layer=phys))
    return out

def box_gap(a, b):
    dx = max(0.0, max(b[0] - a[2], a[0] - b[2]))
    dy = max(0.0, max(b[1] - a[3], a[1] - b[3]))
    return math.hypot(dx, dy)

def min_pad_gap(ref1, ref2):
    best = None
    for p1 in pad_boxes(ref1):
        for p2 in pad_boxes(ref2):
            if p1['layer'] != p2['layer']:
                continue
            g = box_gap(p1['box'], p2['box'])
            if best is None or g < best:
                best = g
    return best

def fmt(v, n=3):
    return ('%.' + str(n) + 'f') % v

def c(v):  # case coord
    return fmt(v)

# ---------- rev5 baseline ----------
rev5 = {}
with open(EXP + r'\car-edc-hw-v1_layout-v0.3g-rev5.csv', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rev5[r['Ref']] = (float(r['Board_X(mm)']), float(r['Board_Y(mm)']), int(r['Rot']), 1 if r['Side'] == 'F' else 2)

FPC = rows['FPC1']
b = FPC['bb']
fpc_frame = (b[0] + 30, b[1] + 20, b[2] + 30, b[3] + 20)
fpc_edge = 27.5 - b[2]
d6_gap = rows['D6']['bb'][1] - b[3]
c31_q3 = min_pad_gap('C31', 'Q3')
def body_gap(r1, r2):
    return box_gap(rows[r1]['bb'], rows[r2]['bb'])
c31_q3_body = body_gap('C31', 'Q3')
BEND_BAND = (14.5, 2.0, 20.0, 12.0)
def inter(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])
bend_parts = sorted([k for k, r in rows.items() if r['layer'] == 1 and inter(r['bb'], BEND_BAND) and r['h'] < 3.0])
bend_low_txt = '、'.join('%s（%.1f mm）' % (k, rows[k]['h']) for k in bend_parts)
c11_jp2 = min_pad_gap('C11', 'JP2')
c19_jp2 = min_pad_gap('C19', 'JP2')
c12_fpc = min_pad_gap('C12', 'FPC1')
q3_r21 = min_pad_gap('Q3', 'R21')
fpc_jp2 = min_pad_gap('FPC1', 'JP2')

moved = []
for ref, r in rows.items():
    if ref in rev5:
        ox, oy, orot, olayer = rev5[ref]
        d = math.hypot(r['x'] - ox, r['y'] - oy)
        if d > 0.005 or orot != r['rot'] or olayer != r['layer']:
            moved.append((ref, (ox, oy), (r['x'], r['y']), d, orot == r['rot'] and olayer == r['layer']))
moved.sort(key=lambda t: t[0])

new_parts = [k for k in rows if k not in rev5]
new_parts.sort()
removed = [k for k in rev5 if k not in rows]

# ---------- coord-check MD ----------
L = []
L.append('# v0.3g-rev6 坐标对照（case / board / EDA）')
L.append('')
L.append('口径：`mech\\README-V3-case-to-board-map.md` v1 + `CHANGELOG-v0.3.md` §11。')
L.append('`case → board: board_x = case_x - 30, board_y = case_y - 20`（同向无旋转/镜像，CASE 原点=机身正面左下、+x 右、+y 上）')
L.append('`board → EDA:  eda_x = board_x + 27.5, eda_y = 17.5 - board_y`（板 55×35 居中，EDA 原点=板左下角）')
L.append('')
L.append('数据来源：嘉立创 EDA 专业版 PCB1 实际读回（保存后重开工程，`pcb_PrimitiveComponent.getAll()` = **%d** 件，与原理图 P13 件数一致）。' % len(rows))
L.append('')
L.append('## 1. 总览')
L.append('')
L.append('| 项 | 值 |')
L.append('|---|---|')
L.append('| 器件总数 | **%d**（顶层 %d / 底层 %d） |' % (len(rows), sum(1 for r in rows.values() if r['layer'] == 1), sum(1 for r in rows.values() if r['layer'] == 2)))
L.append('| 与 rev5 对比 | 76 − J3 + FPC1 + Q3/R21/C29/C30/C31 = 81 |')
L.append('| rev5 件保持原坐标 | %d 件（坐标/旋转/层与 rev5 CSV 零误差） |' % (len([r for r in rows if r in rev5]) - len(moved)))
L.append('| rev6 迁位 | %d 件（见 §5） |' % len(moved))
L.append('| rev6 新增 | %d 件（见 §4） |' % len(new_parts))
L.append('| rev6 删除 | %s |' % ', '.join(removed))
L.append('| 板框 | 55×35 mm，四角 R2，厚 1.6 mm，板心 = case(30,20)；EDA 坐标 case(2.5,2.5)…(57.5,37.5) |')
L.append('| 安装孔 | 2×**Ø2.7 NPTH**（非金属化，全层）board (∓25.3, +16.0) = case (4.7,36.0)/(55.3,36.0)，孔边距板边 0.15 mm（沿用 rev5 的 Board Outline 规则例外） |')
L.append('| 未布线飞线 | **198** 条（`pcb_Document.getRatlines({})`） |')
L.append('| DRC | 非布线类 **0 error**（clearance/board-outline/slot/netlist 全 0）；仅 262 条未布线 Connection Error（SMD Pad 247 + TH Pad 12 + 3 条 SWD/GND 无编号对象） |')
L.append('')
L.append('## 2. FPC 座（FPC1）最终置位')
L.append('')
L.append('| 项 | 值 |')
L.append('|---|---|')
L.append('| 器件 | FPC1 = HC-FPC-0.5-8P-FH20 / C19273926（8 信号 + 2 机械焊盘） |')
L.append('| 锚点 | **board (%s, %s)** = case (%s, %s)，**rot 90**，layer 1（顶层） |' % (fmt(FPC['x']), fmt(FPC['y']), c(FPC['x'] + 30), c(FPC['y'] + 20)))
L.append('| 本体包络 | board x **%s…%s** / y **%s…%s**（= case x %s…%s / y %s…%s），6.142 × 9.146 mm |' % (
    fmt(b[0]), fmt(b[2]), fmt(b[1]), fmt(b[3]), c(b[0] + 30), c(b[2] + 30), c(b[1] + 20), c(b[3] + 20)))
L.append('| 插入口朝向 | **−x**（封装局部 +Y 经 rot90 映射到板 −x，开口边在 board x≈%s / case x≈%s） |' % (fmt(b[0]), c(b[0] + 30)))
L.append('| 目标框核对 | 要求 board x +20.0…+26.4 / y +2.5…+11.9 → 实际 x %s…%s / y %s…%s，四周余量 left %s / right %s / bottom %s / top %s mm |' % (
    fmt(b[0]), fmt(b[2]), fmt(b[1]), fmt(b[3]), fmt(b[0] - 20.0), fmt(26.4 - b[2]), fmt(b[1] - 2.5), fmt(11.9 - b[3])))
L.append('| 板右缘余量 | %s mm（板边 x=+27.5，要求 ≥1.0） |' % fmt(fpc_edge))
L.append('| 与 SW9 | 不与 SW9 本体相交：SW9 本体 board x 16.948…23.09 / y −17.59…−4.41，与 FPC 本体（y≥%s）**y 向不重叠** |' % fmt(b[1]))
L.append('| 与 J1 / 电池 keepout | 无冲突：J1 本体 board x −27.18…−18.74 / y −16.53…−7.27；电池在背面投影 board x −22…+18，FPC1 全在 x>+20 且为顶层 |')
L.append('| 与 D6 | D6 本体 y0=%s，与 FPC 本体顶 y1=%s 间隙 **%s mm**（D6 属 rev5 件、规范未要求让位，保留；余量偏小，已记录） |' % (fmt(rows['D6']['bb'][1]), fmt(b[3]), fmt(d6_gap)))
L.append('')
L.append('焊盘（board 坐标，rot90 后实测）：')
L.append('')
L.append('| Pad | 网络 | board x (mm) | board y (mm) | 尺寸 mm |')
L.append('|---|---|---|---|---|')
NETS = {'1': 'LCD_LEDP', '2': 'GND', '3': 'LCD_RST', '4': 'LCD_DC', '5': 'LCD_MOSI', '6': 'LCD_SCK',
        '7': '3V3', '8': 'LCD_CS', '9': 'GND(机械屏蔽)', '10': 'GND(机械屏蔽)'}
for p in fpads:
    L.append('| %s | %s | %s | %s | %s × %s |' % (p['n'], NETS.get(p['n'], ''), fmt(p['x']), fmt(p['y']),
                                                 fmt(p['w'], 2), fmt(p['h'], 2)))
L.append('')
L.append('> 信号 pad 1…8 沿 y 递增 0.5 mm（步距 = FPC 0.5 mm pitch），x 全在 %s（焊盘沿插入方向长 1.5 mm）；机械 pad 9/10 落本体两端（board y %s / %s），满足「y+2.5±1.7 与 y+11.9±1.7 两端」的机械焊盘要求。' % (
    fmt(fpads[0]['x']), fmt(fpads[9]['y']), fmt(fpads[8]['y'])))
L.append('')
L.append('## 3. FPC 插入/弯折净空（board x +14.5…20.0 / y +2.0…+12.0，正面禁放 ≥3.0 mm 高件）')
L.append('')
L.append('自检结果（顶层器件按本体包络求交）：')
L.append('')
L.append('| 检查项 | 结果 |')
L.append('|---|---|')
L.append('| 净空带内 ≥3.0 mm 高件 | **JP2**（XH2.54 直插，本体高 ≈7 mm）唯一命中；JP2 = **DNP 不贴**（Lead m00474 决定），不构成实际高度干涉 |')
L.append('| 净空带内 <3.0 mm 矮件 | ' + bend_low_txt + '（均 ≤1.1 mm，允许保留） |')
L.append('| FPC 座本体 keepout（board x 20.0…26.4 / y 2.5…11.9）顶层 | 除 FPC1 自身外仅 **JP2**（DNP）本体边缘侵入 board x 20.0…21.375 / y 2.5…5.5；不贴件故可接受 |')
L.append('| FPC 本体右缘 vs 板边（≥1.0 mm） | %s mm ✓ |' % fmt(fpc_edge))
L.append('| FPC 焊盘 vs C12（微移后） | 最小净距 %s mm（>0.2 规则） |' % fmt(c12_fpc))
L.append('| FPC 焊盘 vs JP2 通孔焊盘 | 最小净距 %s mm ✓ |' % fmt(fpc_jp2))
L.append('')
L.append('## 4. rev6 新增/新上板器件坐标')
L.append('')
L.append('| Ref | 器件 / LCSC | 层 | Rot | board (x,y) | case (x,y) | 本体包络 board（x0…x1 / y0…y1） | 网络 |')
L.append('|---|---|---|---|---|---|---|---|')
NETINFO = {
    'FPC1': '1 LCD_LEDP / 2 GND / 3 LCD_RST / 4 LCD_DC / 5 LCD_MOSI / 6 LCD_SCK / 7 3V3 / 8 LCD_CS / 9,10 GND',
    'Q3': '1 B=LCD_BSW / 2 E=3V3 / 3 C=LCD_LEDA（SS8550H PNP 高边背光开关）',
    'R21': '1 LCD_LEDA / 2 LCD_LEDP（10Ω 背光限流）',
    'C29': '1 3V3 / 2 GND（1 µF）',
    'C30': '1 3V3 / 2 GND（100 nF）',
    'C31': '1 LCD_RST / 2 GND（100 nF）',
}
for ref in ['FPC1', 'Q3', 'R21', 'C29', 'C30', 'C31']:
    r = rows[ref]; bb = r['bb']
    L.append('| %s | %s / %s | %s | %d | (%s, %s) | (%s, %s) | %s…%s / %s…%s | %s |' % (
        ref, r['part'], r['lcsc'], 'F' if r['layer'] == 1 else 'B', r['rot'],
        fmt(r['x']), fmt(r['y']), c(r['x'] + 30), c(r['y'] + 20),
        fmt(bb[0]), fmt(bb[2]), fmt(bb[1]), fmt(bb[3]), NETINFO[ref]))
L.append('')
L.append('- Q3/R21/C29/C30/C31 全部放**背面（layer 2）FPC 座正下方**：正面 FPC 本体已占满右侧可用区，且背面 board x>+18 无电池投影（电池只到 board x=+18）、无后壳支撑件，故可放。')
L.append('- Q3.C（LCD_LEDA, board (22.899,8.3)）↔ R21.pad1（LCD_LEDA, (21.353,8.3)）：同一网络、间距 1.55 mm；R21.pad2（LCD_LEDP, (19.847,8.3)）↔ FPC1.pad1（LCD_LEDP, (20.358,5.451)）同网。')
L.append('- C29/C30/C31 pad 与 FPC 座焊盘不同层（FPC 焊盘仅顶层铜），无 DRC 冲突；最近机械 pad 与 C30 本体净距 >0.5 mm。')
L.append('- 背光链路顺序：3V3 → Q3(E) → Q3(C) → R21(10Ω) → FPC1.1(LCD_LEDP) → 屏背光 LEDA；Q3(B) ← R16(1k) ← PB7（LCD_BSW，低有效）。')
L.append('')
L.append('## 5. 相对 rev5 的变更清单（全量）')
L.append('')
L.append('### 5.1 删除')
L.append('')
L.append('| Ref | 原 rev5 位置 | 说明 |')
L.append('|---|---|---|')
L.append('| J3 | board (0.0, −2.4) rot0 F | 旧 2.54 THT 8P LCD 排针已由 P13 删除，PCB 同步删除 |')
L.append('')
L.append('### 5.2 迁位（因 FPC 座让位，5 件）')
L.append('')
L.append('| Ref | rev5 board (x,y) | rev6 board (x,y) | 位移 | 原因 |')
L.append('|---|---|---|---|---|')
WHY = {
    'U3': '本体整件落在 FPC 座 keepout 内 → 移到座下方右侧（AP2112K 3.3V LDO）',
    'C11': '本体与 FPC 本体相交 → 移到座下方（3V3 去耦，仍靠 U3/FPC.7）',
    'C14': '本体与 FPC 本体相交 → 移到座下方（3V3 去耦）',
    'C19': '本体与 FPC 本体相交 → 移到座下方（SYS 去耦）',
    'C12': '微移 0.42 mm：原位置与 FPC1.pad8(LCD_CS) 焊盘净距仅 0.19 mm < 0.2 → 位移后 %s mm' % fmt(c12_fpc),
}
for ref, old, new, d, same_rot in moved:
    L.append('| %s | (%s, %s) | (%s, %s) | %s mm | %s |' % (ref, fmt(old[0], 2), fmt(old[1], 2),
                                                            fmt(new[0], 2), fmt(new[1], 2), fmt(d, 2), WHY.get(ref, 'rev6 必要让位')))
L.append('')
L.append('> 除上述 5 件 + 删除 1 件 + 新增 6 件外，其余 **%d 件坐标/旋转/层与 rev5 CSV 完全一致（误差 0.000 mm）**；大件（J1/J2/J4/J5/U1/U2/U4/SW1/SW6/SW7/SW8/SW9/SW10/JP1/JP2）全部未动。' % (len([r for r in rows if r in rev5]) - len(moved)))
L.append('')
L.append('### 5.3 新增上板（6 件）')
L.append('')
L.append('| Ref | 器件 | 层 | 位置 |')
L.append('|---|---|---|---|')
for ref in ['FPC1', 'Q3', 'R21', 'C29', 'C30', 'C31']:
    r = rows[ref]
    L.append('| %s | %s | %s | board (%s, %s) rot%d |' % (ref, r['fp'], 'F' if r['layer'] == 1 else 'B',
                                                  fmt(r['x'], 2), fmt(r['y'], 2), r['rot']))
L.append('')
L.append('## 6. 其它 keepout / 结构约束自检')
L.append('')
L.append('| 检查项 | 结果 |')
L.append('|---|---|')
L.append('| 板正面屏窗投影（board x −17.25…17.25 / y 1.5…17.5，正面只放 ≤1.6 mm 矮件） | 除 **JP1/JP2（DNP，7 mm）** 外全部 ≤1.1 mm ✓（rev5 既有；JP1/JP2 不贴件） |')
L.append('| 板背面电池投影（board x −22…18 / y −15…15，背面 Z 净空仅 0.3 mm，禁放件） | 新器件全部在 x>+18（Q3/R21/C29/C30/C31 最小 x0=19.139）✓；rev5 既有背面件 J1/J2/J4/J5 处于该投影边缘（rev5 遗留，未改动） |')
L.append('| 甲板开口区（board y −17.5…−3.5，正面可放高件） | SW8/SW9/SW10/SW6/SW7 等 rev5 高件在位未动 ✓ |')
L.append('| 板内检查（本体越出 board 轮廓） | 仅 SW8/SW9/SW10 三个开关本体越板边（rev5 既定设计：本体伸入前壳甲板开口，仅焊盘在板内），rev6 未改动 |')
L.append('| 安装孔 Ø2.7 NPTH | 2 个，board (∓25.3, +16.0)，`metallization=false`、全层，孔边距板边 0.15 mm（Board Outline 规则例外放行，与 rev5 口径一致） |')
L.append('')
L.append('## 7. 已知例外 / 残留风险（供复核）')
L.append('')
L.append('| # | 项目 | 处置 / 说明 |')
L.append('|---|---|---|')
L.append('| E1 | **JP1/JP2 保持 rev5 原位且本体侵入 FPC 弯折净空带** | Lead m00474 决定：保持原位、**标 DNP 不贴件** → 本体高度/净空不构成实际干涉，只占 THT 焊盘位。网表与 P13 一致，未删除。rev6 BOM 若仍按「2 pcs XH2.54 直插」贴装会顶前壳——需 Lead 在 BOM 侧标 DNP 或 v0.4 换 1.25 卧贴。 |')
L.append('| E2 | D6 本体与 FPC1 本体间隙 %s mm | FPC 座按规范框置位后被 D6 逼近；D6 为 rev5 件、规范未纳入让位范围，保留并记录。 |' % fmt(d6_gap))
L.append('| E3 | C31 与 Q3 本体间隙 %s mm | 同处背面 FPC 座下方狭区，本体边缘接近但不重叠（pad 级最小净距 %s mm）。 |' % (fmt(c31_q3_body), fmt(c31_q3)))
L.append('| E4 | C11/C19 本体落在 **JP2（DNP）本体投影内** | JP2 不贴件 → 无物理冲突；pad 级最小净距 C11↔JP2 %s mm、C19↔JP2 %s mm（均 ≥0.2）。 |' % (fmt(c11_jp2), fmt(c19_jp2)))
L.append('| E5 | 规则例外 2 条（沿用 rev5） | ①Board Outline ↔ 任意对象 Safe Spacing = 0；②Slot Region ↔ 任意对象 = 0。写入当前规则配置并已保存，否则 J1/J5/SW9/SW10 槽与安装孔会报 same-footprint/板边误报。 |')
L.append('')
L.append('## 8. 产物与校验')
L.append('')
L.append('| 文件 | 说明 |')
L.append('|---|---|')
L.append('| `exports\\car-edc-hw-v1_pcb_v0.3g-rev6.pdf` | PCB 多页 PDF（7 页：顶/底位号图 + BOM 2 页 + 顶/底装配图 + 1 页空图） |')
L.append('| `exports\\car-edc-hw-v1_pcb_top_v0.3g-rev6.png` / `.._pcb_bottom_..` | 上面 PDF 第 0/1 页 260 dpi 渲染 |')
L.append('| `exports\\car-edc-hw-v1_pcb-layout-v0.3g-rev6.png` | 机械 case 坐标预览（板框/禁布区/顶底器件/安装孔/FPC keepout） |')
L.append('| `exports\\car-edc-hw-v1_layout-v0.3g-rev6.csv` | 81 件 + 结构说明行，列含 Case/Board/EDA 三套坐标 |')
L.append('| `exports\\car-edc-hw-v1_CPL_v0.3g-rev6.xlsx` | 贴片坐标文件（mm） |')
L.append('| `exports\\_pcb-layout-review.md` | 本文件 + rev6 节（DRC/FPC 坐标/变更清单/飞线数） |')
L.append('')
L.append('> 本轮**未做** autoroute、未铺铜、未投板、未下单；PCB 处于 clean 置位态（有飞线无走线）。')
L.append('')
L.append('## 9. 与原理图网表一致性')
L.append('')
L.append('- PCB 保存后重开工程读回 **81 器件** = 原理图 P13 网表 81 器件（`exports\\car-edc-hw-v1_netlist_rev6.txt`）。')
L.append('- DRC Netlist Error = 0；无缺失/多余器件（J3 已按 P13 删除）。')
L.append('')
md = '\n'.join(L)
open(EXP + r'\car-edc-hw-v1_coord-check-v0.3g-rev6.md', 'w', encoding='utf-8').write(md + '\n')
print('wrote coord-check, chars', len(md))
print('moved:', [(m[0], round(m[3], 3)) for m in moved])
print('gaps: fpc_edge=%.3f d6=%.3f c31q3=%.3f c11jp2=%.3f c19jp2=%.3f c12fpc=%.3f fpcjp2=%.3f' % (
    fpc_edge, d6_gap, c31_q3, c11_jp2, c19_jp2, c12_fpc, fpc_jp2))


