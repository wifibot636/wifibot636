# -*- coding: utf-8 -*-
"""Append v0.3g sections to CHANGELOG and docs."""
import io

CL = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\CHANGELOG-v0.3.md"
DC = r"E:\6_harness\car-edc\docs\hw-v03-原理图与布局说明.md"

cl_add = """
---

## 12.11 v0.3g：mech v3.3 置位（拨轮镜像左侧 + 微动转 90°）— 2026-11-30

### 12.11.1 本轮改动（相对 v0.3f，全部来自 mech `v3_3_case_coords_for_hw.csv` / `README §12`）

1. **SW8 拨轮镜像到机身左侧、仍正面装**：盘心 **case(9.0,8.7)=board(-21.0,-11.3)**；盘 Ø14.5、盘 z20..22、本体 z18..20；keepout 盘心 **r7.55**；本体真尺寸 11.1×10（v3.3 排版按未转 11.1×10，本表按 **rot90 后 10×11.1** 落 bbox case x4.0..14.0 / y3.15..14.25）。
2. **SW8 封装方向改为 rot90**（封装原点 board(-18.54,-11.3)=case(11.46,8.7)）。理由：焊盘距盘心 7.72mm，按盘心 case y8.7 → rot0 焊盘落 case y0.98（出板）、rot180 落 case y16.42（顶到屏框 16.5、屏模块下沿 16.25 内 0.17）、rot270 进左壁 x1.28；**只有 rot90 使 A/S/C/B 朝 +x 落板内**（case x16.72 / y4.70..12.70，全部在板内且盘缘外 0.47mm）。
3. **SW10 刹车 → case(26.0,9.0)=board(-4.0,-11.0)**、**SW9 油门 → case(46.0,9.0)=board(16.0,-11.0)**，两件**本体转 90°**（6.1×13.1 占位）；SW10 与 SW9 中心距 20.0。
4. **SW6 点火 → case(36.0,12.0)=board(6.0,-8.0)**；**SW7 模式 → case(53.0,5.5)=board(23.0,-14.5)**（距右壁内面 2.95）。
5. **RGB D3/D4/D5 移出拨盘 keepout**：case(20,5.5)/(20,8)/(20,10.5)（board -10,-14.5/-12/-9.5），距盘心 11.2mm > 7.55，仍在甲板开口内可见。
6. 删除件维持：SW2/SW3/SW12/SW13/J3 不在 V3 置位（原理图保留 DNP/件号）；J2 裸焊盘、J5 pogo、J4 喇叭、J1 USB-C 坐标不变。
7. 电池中心 28 不变；板框普通 55×35 R2 不变；器件 75 个、结构行 16、CSV 91 行。

### 12.11.2 校验结论

- 与 mech 发布表 8 个锚点逐项核对 **maxerr = 0.0**（J1/SW1/SW8/SW9/SW10/SW6/SW7/J2）。
- 盘缘 case x1.75..16.25 / y1.45..15.95：距左壁内面 **0.25mm** ✓、距屏框 y16.5 **0.55mm** ✓（mech 实测）；下沿 y1.45 在底条 y0..2.5 投影内但 mech 确认**不需月牙让位**（盘 z20..22 高于甲板凸边 z18..19.5 0.5mm）。
- SW10/SW9 转 90°：SW10 case x22.95..29.05/y2.45..15.55、SW9 x42.95..49.05/y2.45..15.55；SW10↔SW6 间隙 4.27、SW9↔SW7 间隙 1.28、SW9 与 J4（背面）异面不冲突。
- SW8 rot90 机械脚 1..6 落 board x -23.80..-15.58 / y -16.70..-5.90（case x6.20..14.42 / y3.30..14.10），全在板内。

### 12.11.3 待 mech / Lead 确认（阻塞布线）

1. **J1 USB-C / SW1 电源开关与拨盘/编码器本体的 z 冲突**：壳未改，左壁两器件仍在盘投影 case x1.75..16.25 / y1.45..15.95 内。编码器本体 z18..20 与其平面重叠。若 J1/SW1 **正面装**（USB-C 本体顶面约 z21.2、SS12D00 开关约 z22.5）会直接顶住编码器本体/拨盘；若**背面装或沉板到顶面 ≤18** 则不冲突。左壁开口 z16.0..19.5 暗示顶面 ≤19.5 —— 请 mech 明确 J1/SW1 安装面与 z 包络；若无法满足，候选方案：(a) J1/SW1 改背面贴装；(b) 两器件移到右壁（镜像，需改壳）；(c) 盘心再右移到 case x≥20（用户可能不接受，拨轮就不在左手位置）。
2. **微动长柄 z25.3..31.3** 超出壳厚 22 达 9.3mm：请确认是外凸柄（甲板开放可伸到 z31+，与前面开口关系）还是笔误（柄顶应在 z≤22）。
3. 编码器机械脚/信号焊盘与 J1 焊盘是否重叠，需 mech 给 J1 安装面后由 EDA 实际 DRC 复核（本表只做平面定位）。

### 12.11.4 产物（exports/，均以 v0.3g 命名）

- 置位：`car-edc-hw-v1_layout-v0.3g.csv`（91 行 12 列：Ref/Device/Side/Rot/Case_X/Case_Y/Board_X/Board_Y/Board_Y_raw/EDA_X/EDA_Y/Note）
- 预览：`car-edc-hw-v1_pcb-layout-v0.3g.png`
- 叠图：`car-edc-hw-v1_pcb-v0.3g_overlay-mech.png`
- 对照：`car-edc-hw-v1_coord-check-v0.3g.md`
- 板框：`car-edc-hw-v1_board_outline_v0.3g.dxf`（case 坐标，层 BOARD_A/HOLES/KEEPOUT_REF/DECK_REF，普通 55×35 R2）
- 复现：`hw\\_probe\\gen_layout03g.py`（由 gen_layout03f.py 经 `mk03g.py` 派生）

### 12.11.5 与 v0.3f 的关系

- v0.3f 保留在 exports 供对照；**v0.3g 为当前最新置位草案**。mech 答复 12.11.3 的 1、2 两项后再出 v0.3h（预计仅微调，不动原理图）。
- 原理图（P8）不受影响，仍需 v0.4 处理 J2/J6/JP1/JP2/J5/轻触料号/BOM 删除五键件（见 §12.10.4）。
"""

dc_add = """
---

## §8.10 v0.3g 置位（mech v3.3：拨轮镜像左侧 + 微动转 90°）

**状态**：草案（不布线、不投板），产物见 `hw\\car-edc-hw-v1\\exports\\*v0.3g*`，与 mech 发布表 8 锚点 maxerr=0.0。

1. **SW8 拨轮**：镜像到机身左侧、仍正面装；盘心 case(9.0,8.7)、盘 Ø14.5、盘 z20..22、本体 11.1×10 z18..20、keepout r7.55。封装须 **rot90**（原点 board(-18.54,-11.3)）才能让 A/S/C/B 焊盘落在板内（case x16.72 / y4.70..12.70）；rot0/180/270 分别出板/顶屏框/进左壁。
2. **SW10 刹车 / SW9 油门**：case(26,9) 与 case(46,9)，本体转 90°（6.1×13.1）。
3. **SW6 点火 / SW7 模式**：case(36,12) / case(53,5.5)。
4. **RGB**：D3/D4/D5 移到 case(20,5.5)/(20,8)/(20,10.5)，避开拨盘 keepout，甲板开口内可见。
5. **删除件**：SW2/SW3/SW12/SW13/J3 仍不在 V3 置位。
6. **待确认（阻塞）**：①J1 USB-C 与 SW1 电源开关仍在盘投影内，需确认安装面/z 包络（正面装会与编码器本体 z18..20 冲突）；②微动长柄标 z25.3..31.3 超壳厚 22，需确认是否外凸或笔误。详见 CHANGELOG §12.11.3。
7. 电池 28、板框普通 55×35 R2、原理图 P8 均不变。
"""

for path, add in ((CL, cl_add), (DC, dc_add)):
    s = io.open(path, encoding="utf-8").read()
    if "12.11" in s or "§8.10" in s:
        raise SystemExit("already has section: " + path)
    if not s.endswith("\n"):
        s += "\n"
    io.open(path, "w", encoding="utf-8", newline="\n").write(s + add)
    print("appended", path, len(add))
