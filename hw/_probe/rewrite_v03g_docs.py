# -*- coding: utf-8 -*-
"""Rewrite CHANGELOG 12.11 and docs 8.10 to mech v3.3b / PCB v0.3g."""
import io

CL = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\CHANGELOG-v0.3.md"
DC = r"E:\6_harness\car-edc\docs\hw-v03-原理图与布局说明.md"

cl_new = """## 12.11 v0.3g：mech v3.3b 置位（拨轮右移到 case 18.25 / 微动与轻触重排）— 2026-11-30

### 12.11.1 本轮改动（依据 mech `v3_3b_case_coords_for_hw.csv`，壳体与 v3.2-A 相同）

1. **SW8 拨轮右移到 case(18.25,8.7)=board(-11.75,-11.3)**（仍正面装、盘朝上、轴 z）：盘 Ø14.5、盘 z20..22、本体 11.1×10 z18..20、keepout **r7.55**；盘缘 case x11.0..25.5 / y1.45..15.95。相比 v3.3（盘心 9.0）右移 9.25mm，从而消解与左壁 J1(x≤8.5)/SW1(x≤10.5) 的冲突。
2. **SW8 封装 rot90**（封装原点 board(-9.29,-11.3)=case(20.71,8.7)）：信号焊盘 A/S/C/B 落 **case x25.97 / y4.70..12.70**（board x -4.03 / y -15.30..-7.30），距盘心 7.72mm；机械脚 1..6 落 case x15.45..23.81 / y3.30..14.10。rot90 是本盘心唯一可行方向（rot0 焊盘出板、rot180 焊盘顶屏框 16.42、rot270 进左壁）。
3. **SW10 刹车 → case(30,9)=board(0,-11)**、**SW9 油门 → case(50,9)=board(20,-11)**，两件**本体 rot90**（5.8×12.8 占位）、长柄沿 +y 到 y14.9（z25.3..31.3 外凸，mech 已确认）。
4. **SW6 点火 → case(36.5,12.5)=board(6.5,-7.5)**；**SW7 模式 → case(41.5,5.5)=board(11.5,-14.5)**（轻触 TS-1187A-B-I-B，H4.5，帽顶 z22.5）。
5. **RGB D3/D4/D5 → case(33.8,4.5)/(33.8,6.3)/(33.8,8.1)**（SW10 与 SW9 之间空档；距盘心 15.6mm > keepout 7.55，距 SW10 本体 0.9，避开 SW6 bbox）。
6. J1 USB-C case(2.5,6.5)、SW1 电源开关 case(2.5,14) 不变；删除件 SW2/SW3/SW12/SW13/J3 仍不在 V3 置位；J2 裸焊盘、J5 pogo、J4 喇叭不变；电池中心 28、板框普通 55×35 R2 不变。
7. 器件 75 个 + 结构行 17 → CSV **92 行**。

### 12.11.2 校验结论

- 与 mech 发布表 8 锚点 **maxerr = 0.0**（J1/SW1/SW8/SW9/SW10/SW6/SW7/J2）。
- mech collapse 实测（`build_v3_3b_report.json` collision_check）：盘缘↔SW1 **0.50**、刹车↔点火 **1.05**、盘缘↔刹车 **1.60**、点火↔模式 **1.90**、编码器本体↔SW1 **2.20**、盘缘↔J1 **2.50**、J1↔SW1 **2.75**、油门↔模式 **3.05** → 0 干涉。
- 本表按真实封装复核：SW8 rot90 真本体 bbox（10×11.1）= case x13.25..23.25 / y3.15..14.25 → 与 SW1 内包络 x≤10.5 间隙 **2.75**（比 mech 的 2.20 略优）；焊盘 case x25.97 在盘 keepout 圆外 0.17、距 SW10 本体 x27.1 有 **1.13**。
- SW10/SW9 body bbox（5.8×12.8）：x27.1..32.9 / y2.6..15.4 与 x47.1..52.9；SW10↔SW6（x33.95）间隙 1.05 ✓；SW9↔SW7（x38.95..44.05）间隙 3.05 ✓。
- 盘缘 y 下沿 1.45 仍在底条 y0..2.5 投影内，mech 确认不需月牙（盘 z20..22 高于凸边 z18..19.5 0.5mm）。

### 12.11.3 待 mech / Lead 确认（不阻塞本版 CSV，但阻塞布线）

1. **SW1 电源开关 13mm 的方向**：我们的库件 `SS12D00G3_C50377147` 本体为 **8.8×3.8mm**（13mm 不是本体尺寸，可能是开孔/行程）。两种装法：①13 沿 y（行程贴壁）、本体长边沿 y → 向板内仅 **3.8**（x≤6.3），与 J1 y 重叠约 1.05 需微调；②13 沿 x（行程朝板内）→ 向板内 **8.8**（x≤11.3），会与盘缘 x11.0 **干涉 0.3**，不可行。另外 SS12D00 额定仅 **0.5A**，V3 系统峰值 0.6~1A，需换 **1A 型**（封装/开孔尺寸可能变，选型后本表 SW1 行需更新）。
2. **微动 rot90 可行性**：HX DM1-3P 为 TH 3 脚（pins 1/2/3 均 bottom，实测），封装整体转 90° 在 EDA 中可行（焊盘随转、脚距不变）；**长柄是打印件**，不随封装旋转，故 rot90 只影响焊盘排向，结构侧按长柄朝 +y 建模即可。
3. **编码器焊盘必然超出 mech 给的「本体 bbox x12.7–23.8」**：该封装焊盘环距盘心 **7.72mm**（本体只到 5.55），rot90 后焊盘在 case x25.97/y4.70..12.70。请 mech 接受口径「焊盘可在本体 bbox 外，但必须在板内、盘 keepout 外、不撞器件」，本表三项均满足（板内 ✓、keepout 外 0.17 ✓、距 SW10 1.13 ✓）。
4. 微动长柄 z25.3..31.3 外凸已在 v3.3b 中确认（甲板开放），结构需保证按下行程。

### 12.11.4 产物（exports/，v0.3g 命名 = mech v3.3b 口径）

- 置位：`car-edc-hw-v1_layout-v0.3g.csv`（92 行 12 列）
- 预览：`car-edc-hw-v1_pcb-layout-v0.3g.png`
- 叠图：`car-edc-hw-v1_pcb-v0.3g_overlay-mech.png`
- 对照：`car-edc-hw-v1_coord-check-v0.3g.md`
- 板框：`car-edc-hw-v1_board_outline_v0.3g.dxf`（case 坐标，层 BOARD_A/HOLES/KEEPOUT_REF/DECK_REF，普通 55×35 R2）
- 复现：`hw\\_probe\\gen_layout03g.py`（= gen_layout03h.py 内容按 v0.3g 命名，均由 gen_layout03f.py 经 mk03g/mk03h 派生）

### 12.11.5 与 v0.3f 的关系 / 下一步

- v0.3f（拨轮在右）保留供对照；**v0.3g 为当前最新置位（拨轮左手、踏板竖柄朝上、刹车内油门外）**。
- 等 mech 回 12.11.3 的 1)（SW1 方向与 1A 型号）/ 3)（焊盘口径）后再定是否出 v0.3h；原理图 P8 不受影响，v0.4 事项见 §12.10.4。
"""

dc_new = """## §8.10 PCB 置位 v0.3g（mech v3.3b：拨轮左手 case18.25 / 微动 rot90 / 轻触重排）

**状态**：置位草案（不布线、不投板）。产物 `hw\\car-edc-hw-v1\\exports\\*v0.3g*`，与 mech `v3_3b_case_coords_for_hw.csv` 8 锚点 **maxerr=0.0**。

1. **SW8 拨轮**：正面装、盘朝上、轴 z；盘心 case(18.25,8.7)、盘 Ø14.5、盘 z20..22、本体 11.1×10 z18..20、keepout r7.55。封装 **rot90**，原点 board(-9.29,-11.3)=case(20.71,8.7)；信号焊盘 A/S/C/B 在 case x25.97 / y4.70..12.70，机械脚在 case x15.45..23.81 / y3.30..14.10。
2. **SW10 刹车 / SW9 油门**：case(30,9) / case(50,9)，本体 rot90（5.8×12.8），长柄 +y 到 y14.9（z25.3..31.3 外凸）。
3. **SW6 点火 / SW7 模式**：case(36.5,12.5) / case(41.5,5.5)，TS-1187A-B-I-B（5.1×5.1，H4.5，帽顶 z22.5）。
4. **RGB D3/D4/D5**：case(33.8,4.5)/(33.8,6.3)/(33.8,8.1)，在 SW10/SW9 之间的空档，距盘 keepout 15.6mm，甲板开口内可见。
5. **J1/SW1 不变**（左壁）；删除件 SW2/SW3/SW12/SW13/J3 仍不置位；电池 28、普通 55×35 R2 板框不变。
6. **待确认**：① SW1 的 13mm 方向（库件 SS12D00G3 本体仅 8.8×3.8，只有「长边沿 y、内伸 3.8」可行；且需换 1A 型号）；② 微动 rot90 仅转焊盘排向（长柄为打印件，结构按 +y 建模）；③ 编码器焊盘距盘心 7.72mm，必然超出 mech 的本体 bbox，需按「焊盘在板内/keepout 外/不撞器件」口径确认。详见 CHANGELOG §12.11.3。
"""

for path, marker, new in ((CL, "## 12.11", cl_new), (DC, "## §8.10", dc_new)):
    s = io.open(path, encoding="utf-8").read()
    i = s.find(marker)
    if i < 0:
        raise SystemExit("marker not found: " + path)
    # keep everything before marker, drop old section (to EOF if it is last)
    s = s[:i] + new
    io.open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("rewritten", path, "len", len(s))
