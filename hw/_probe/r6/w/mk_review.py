# -*- coding: utf-8 -*-
"""Replace the (wrong) rev6 section in exports/_pcb-layout-review.md with the measured rev6 result."""
import sys, json, math, csv
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'E:\6_harness\car-edc\hw\_probe\r6\w'
EXP  = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports'
st = json.load(open(BASE + r'\gen_state.json', encoding='utf-8'))
rows = {r['ref']: r for r in st['rows']}
fpads = st['fpads']
FPC = rows['FPC1']; b = FPC['bb']
ntop = sum(1 for r in rows.values() if r['layer'] == 1)
nbot = sum(1 for r in rows.values() if r['layer'] == 2)

def fmt(v, n=3):
    return ('%.' + str(n) + 'f') % v

rev5_n = 76
SEC = f'''
## rev6（FPC 屏 / 2026-11-30）

- 依据：rev5 clean 置位（`backup-rev6-pre-20261130\\pcb\\PCB1.epcb2`，SHA256 `38E8BFA0…8EA5FA`）+ 原理图 P13 rev6 网表（81 器件：J3 2.54 THT 8P 删除 → FPC1 HC-FPC-0.5-8P-FH20/C19273926；新增 Q3 SS8550H / R21 10Ω 0603 / C29 1µF / C30 100nF / C31 100nF；LCD_BLK 删除）。
- 执行方式：可见会话 `open --headless false` → `pcb_Document.importChanges('12ed5522a3996984', true)`（force import 会把全部器件打回画布外 parking 区且 rot/layer 复位）→ **整表重写 81 件坐标/旋转/层** → 补 2×Ø2.7 NPTH → 恢复 2 条规则例外 → DRC → `pcb_Document.save()` → 关进程重开校验。
- 结果：**81 器件**（顶层 {ntop} / 底层 {nbot}）；保存后重开工程读回 81 件 = 原理图 P13 81 件；`PCB1.epcb2` = 1,598,356 B（15:43:40）。
- **DRC：clearance / board-outline / slot / netlist = 0**；仅剩未布线 **Connection Error 262**（SMD Pad 247 + TH Pad 12 + 3 条 SWD/GND 无编号对象，SWD 过孔飞线）→ `pcb_Drc.check(true,false,false)` 仍 false（有飞线未布线，符合本轮口径）。
- **未布线飞线 198 条**（`pcb_Document.getRatlines({{}})`）。
- 规则例外（沿用 rev5，已写入当前规则配置并保存）：① Board Outline ↔ 任意对象 Safe Spacing = 0（J1 封装引导线 / 安装孔距板边 0.15 mm）；② Slot Region ↔ 任意对象 = 0（J1/J5/SW9/SW10 封装 molding 槽）。
- 未做：autoroute / 铺铜 / 投板 / 下单。

### FPC 座（FPC1）置位

- 锚点 **board (21.658, 7.200)** = case (51.658, 27.200)，**rot 90**，layer 1；插入口朝 **−x**。
- 本体包络 **board x 20.001…26.142 / y 2.627…11.773**（= case x 50.001…56.142 / y 22.627…31.773；本体 6.142 × 9.146 mm）→ 落在规范框 board x +20.0…+26.4 / y +2.5…+11.9 内（余量 0.001 / 0.258 / 0.127 / 0.127 mm）；右缘距板边 x=+27.5 **1.358 mm**（≥1.0 ✓）。
- 焊盘（rot90 后）：信号 pad 1…8 全在 board **x 20.358**、y **5.450 → 8.950**（0.5 mm 步距，0.30×1.50 mm，顶层）；机械 pad 9/10 在 board **(22.958, 10.650) / (22.958, 3.750)**（2.00×1.70 mm），落本体两端。
- 网络：1=LCD_LEDP / 2=GND / 3=LCD_RST / 4=LCD_DC / 5=LCD_MOSI / 6=LCD_SCK / 7=3V3 / 8=LCD_CS / 9,10=GND。
- 净空自检：FPC 座本体 keepout 内除自身外仅 **JP2（DNP）** 本体边缘侵入 board x 20.0…21.375 / y 2.5…5.5（不贴件）；插入/弯折带（board x 14.5…20 / y 2…12）内 ≥3.0 mm 高件仅 **JP2（DNP，7 mm）**，其余为 C12/C13/C21/D6/Q1/U4 等 ≤1.1 mm 低矮件。
- 与 SW9 本体（board x 16.948…23.09 / y −17.59…−4.41）**y 向不重叠**；与 J1（x −27.18…−18.74 / y −16.53…−7.27）、电池背面投影（x −22…+18）无冲突；D6 本体（y0 11.907）与 FPC 本体顶（11.773）间隙 **0.134 mm**（D6 不在规范让位范围，保留，记录为已知例外）。

### rev6 新上板器件坐标（board / case）

| Ref | 器件 | 层 | Rot | board (x,y) | case (x,y) | 本体包络 board |
|---|---|---|---|---|---|---|
| FPC1 | HC-FPC-0.5-8P-FH20 / C19273926 | F | 90 | (21.658, 7.200) | (51.658, 27.200) | x 20.001…26.142 / y 2.627…11.773 |
| Q3 | SS8550H SOT-23 / C388536 | B | 0 | (24.000, 8.300) | (54.000, 28.300) | x 22.573…25.850 / y 6.698…9.902 |
| R21 | 10Ω 0603 / C176153 | B | 180 | (20.600, 8.300) | (50.600, 28.300) | x 19.139…22.061 / y 7.563…9.037 |
| C29 | 1µF 0402 / C52923 | B | 0 | (21.000, 4.300) | (51.000, 24.300) | x 20.050…21.950 / y 3.724…4.876 |
| C30 | 100nF 0402 / C1525 | B | 0 | (23.000, 4.300) | (53.000, 24.300) | x 22.050…23.950 / y 3.724…4.876 |
| C31 | 100nF 0402 / C1525 | B | 0 | (22.600, 6.000) | (52.600, 26.000) | x 21.650…23.550 / y 5.424…6.576 |

- 5 个背光/滤波件放**背面 FPC 座正下方**：正面右侧已被 FPC 本体占满，且背面 board x>+18 无电池投影（电池只到 x=+18）、无后壳支撑件；FPC 焊盘仅顶层铜，与背面器件无 DRC 冲突。
- 背光链路：3V3 → Q3(E) → Q3(C) → R21(10Ω) → FPC1.1(LCD_LEDP) → 屏 LEDA；Q3(B) ← R16(1k) ← PB7（LCD_BSW，低有效）。
- 就近性：Q3.C（LCD_LEDA，board (22.899, 8.3)）↔ R21.1（LCD_LEDA，(21.353, 8.3)）= 同网 1.55 mm；R21.2（LCD_LEDP，(19.847, 8.3)）↔ FPC1.pad1（(20.358, 5.451)）同网；C31 贴 LCD_RST，C29/C30 贴 3V3。

### 相对 rev5 的变更清单（全量，其余 70 件零改动）

- **删除 1 件**：J3（旧 2.54 THT 8P，原 board (0, −2.4) rot0 F）。
- **迁位 5 件**（FPC 座让位）：
  - C11 (21.45, 12.10) → (21.00, 1.90)，位移 10.21 mm（原位置压 FPC 本体）
  - C14 (25.05, 10.75) → (23.00, 1.90)，位移 9.08 mm（同上）
  - C19 (25.05, 5.80) → (21.00, −0.60)，位移 7.57 mm（同上）
  - U3 (24.00, 6.00) → (24.20, −0.60)，位移 6.60 mm（AP2112K 整件落在 FPC keepout 内）
  - C12 (18.75, 9.40) → (18.45, 9.10)，位移 0.42 mm（与 FPC1.pad8 焊盘净距 0.19 → **0.488 mm**）
- **新增 6 件**：FPC1 / Q3 / R21 / C29 / C30 / C31（见上表）。
- 大件（J1/J2/J4/J5/U1/U2/U4/SW1/SW6/SW7/SW8/SW9/SW10/JP1/JP2）坐标/旋转/层均未动。

### 已知例外 / 需 Lead 决策

1. **JP1（BOOT0）/JP2（GAIN）保持 rev5 原位且本体侵入 FPC 弯折净空带**：XH2.54 直插高 ≈7 mm，几何上无法在 FPC 座区外找到合法位置（正面右侧仅 7.37 mm 宽 < 7.75 mm 本体，背面被电池 0.3 mm 净空封死）。Lead m00474 决定：**保持原位、标 DNP 不贴件**（不贴则无高度干涉，只占 THT 焊盘位），网表与 P13 一致、未删除。→ rev6 BOM 需在 SMT 侧标 DNP；若要贴装需 v0.4 换 1.25 卧贴或 0Ω 桥接。
2. D6 与 FPC1 本体间隙 0.134 mm；C31 与 Q3 本体间隙 0.122 mm（pad 净距 1.544 mm）——本体边缘贴近不重叠，`clearance DRC = 0`。
3. C11/C19 本体落在 JP2（DNP）本体投影内（pad 净距 C11↔JP2 0.730 mm / C19↔JP2 2.585 mm）——不贴件故可接受。
4. 板正面屏窗投影区（board x −17.25…17.25 / y 1.5…17.5）除 JP1/JP2（DNP）外全部 ≤1.1 mm；甲板开口区高件（SW8/SW9/SW10/SW6/SW7）为 rev5 既定设计，未动。
5. 安装孔 2×Ø2.7 NPTH 落 board (∓25.3, +16.0)，孔边距板边 0.15 mm，靠 Board Outline 规则例外放行（与 rev5 口径一致）。

### rev6 产物（`exports\\`，全部由本次实际 PCB 重新导出）

- `car-edc-hw-v1_pcb_v0.3g-rev6.pdf`（692,434 B，7 页：顶/底位号图 + BOM 2 页 + 顶/底装配图 + 1 页）
- `car-edc-hw-v1_pcb_top_v0.3g-rev6.png` / `car-edc-hw-v1_pcb_bottom_v0.3g-rev6.png`（600×392，PDF 第 0/1 页 260 dpi）
- `car-edc-hw-v1_pcb-layout-v0.3g-rev6.png`（case 坐标预览：板框/禁布区/顶底器件/安装孔/FPC keepout）
- `car-edc-hw-v1_layout-v0.3g-rev6.csv`（81 件，Case/Board/EDA 三套坐标 + DNP/迁位/新增标注）
- `car-edc-hw-v1_CPL_v0.3g-rev6.xlsx`（贴片坐标 mm）
- `car-edc-hw-v1_coord-check-v0.3g-rev6.md`（坐标对照 + keepout 自检 + 例外清单）

> 说明：15:27 曾由并发 agent 写入过一版 rev6 节（声称 79 器件、删除 JP1/JP2、DRC 0、飞线 195、FPC1 覆盖 x20.13–26.27），与盘上实际不符（当时 epcb2 为 parking 垃圾态）且违反「JP1/JP2 保持 DNP」裁决 → **本节已整段替换为上述实测结果**；该版导出的 `car-edc-hw-v1_pcb_v0.3g-rev6.pdf` / `_CPL_…` / `_layout-…csv` / `_BOM_pcb_…` / `_gerber_…zip` 已全部重做或移入 `hw\\_probe\\stale-rev6-attempt\\` 作废，不得使用。

### 下一步（待 Lead 复核后）

1. 复核本 rev6 置位（FPC 座 / 新器件 / 让位件 / DRC / 飞线）。
2. 确认后 autoroute：先把 Safe Spacing 恢复 0.2 mm，用 `startAutoRouting` + `getAutoJobStatus` 作业模型（不要用阻塞 `autoRouting`，CLI 会超时丢结果），按网络分批；随后手修加粗 VSYS/SYS/VBAT/3V3、USB 差分、SPI/I2S 短直。
3. 铺铜 + 缝合孔 → DRC 复核 → 正式 Gerber/CPL/BOM。仍未投板、未下单。
'''

p = EXP + r'\_pcb-layout-review.md'
txt = open(p, encoding='utf-8').read()
i = txt.find('## rev6（FPC 屏 / 2026-11-30）')
if i < 0:
    print('rev6 section not found!')
    sys.exit(1)
new = txt[:i].rstrip() + '\n\n' + SEC.strip() + '\n'
open(p, 'w', encoding='utf-8').write(new)
print('review updated, old chars', len(txt), 'new chars', len(new))

