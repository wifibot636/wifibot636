"""_append_readme_v31.py - append the V3.1 section and pin the +y convention."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mech = HERE

# ---------------------------------------------------------------- README-V3
p1 = os.path.join(mech, "README-V3-结构说明.md")
s1 = io.open(p1, encoding="utf-8").read()
if "## 10. v3.1 草案" not in s1:
    s1 += """

---

## 10. v3.1 草案（拨盘平贴 · 2026-11-30，待 hw footprint 3D 确认）

> Lead 决策（m01330）：采纳「拨盘轴垂直板面、平贴装在 PCB 背面」方案，
> **原 BOARD_A / BOARD_B 板边缺口方案作废**；板框回到普通 55×35 R2。
> 本节数字来自 `mech\\build_v3_1.py` 目视评审稿，**不是打印件**。

### 10.1 相对 v3.0 的改动

| 项 | v3.0 | v3.1 草案 |
|---|---|---|
| 拨轮 | 轴沿 X，轮盘 Ø14.5×6 穿右壁，侵入板边 0.5 mm | **拨盘轴沿 Z（垂直板面）、平贴在 PCB 背面**，盘 Ø14.5×4（z12.4-16.4） |
| 右壁槽 | 竖槽 z6.75-21.25 | **4 mm 高横槽 z12.4-16.4，y2.45-17.55**，盘缘露出 3 mm |
| PCB 板框 | 55×35 R2 + 右边缘缺口 1.5×15 | **普通 55×35 R2，无缺口** |
| RGB | 无 | 前壳导光窗 3×Ø1.8 @x4（y19/21/23）+ 内侧 0.6 深凹台 |
| SWD | 无 | 后盖探针窗 5×Ø1.8 @x5.2（y14.92-25.08）+ 外侧 0.5 深凹台 |
| 电池 | 903040 40×30×9.5 | 不变（x8-48 / y5-35 / z6.6-16.1） |

### 10.2 拨盘关键尺寸（mm）

- 盘心 case **(55.75, 10)**，盘 Ø14.5，厚 4，z **12.4-16.4**（PCB 背面 z16.4 之下 4 mm）；
- 盘外廓 x **48.5-63**（右壁外 3 mm 露出）、y 2.75-17.25；
- **电池 x_max = 48，与盘 x_min = 48.5 净间隙 0.5 mm**（Lead 要求 ≥0.5，满足但无余量，
  建议 hw 把电池中心从 28 移到 27.8 换 1 mm 余量，未改结构）；
- 右壁槽：z 12.4-16.4（高 4）、y 2.45-17.55（比盘宽 0.3/边），槽只在右壁 x58.5-60 上开；
- 编码器本体按公开资料 **11.1×10×4**（占 x50.2-61.3 / y5-15 / z12.4-16.4），
  **需 hw 用 footprint 3D 确认「本体+焊脚」包络与焊盘中心**；
- 盘缘露出后整机右侧局部最宽 **63 mm**（机身本体仍 60）——卡尺/手握以本体 60 为准。

### 10.3 几何自检（`python build_v3_1.py`，`meshutil` 复核）

```
back_shell  tris=  9510  size=60.000 x 40.000 x 18.000  vol=11.47 cm3  open=0 nonman=0
front_shell tris=  2808  size=60.000 x 40.000 x  4.000  vol= 2.66 cm3  open=0 nonman=0
assembly    size = 60.000 x 40.000 x 22.000   (target 60/40/22)
point checks = 25/25 ok
```

自检点覆盖：背板/喇叭沉台/孔阵/腔体、pogo 孔与沉台、拨盘槽开/右壁上下实体、
螺柱与导向孔、USB-C/开关槽、前壳边框/甲板开口/屏窗/bezel、RGB 窗与凹台、螺柱过孔。

### 10.4 本轮交付文件

- STL（仅评审）：`exports\\case_v3_1_back_shell.STL`、`exports\\case_v3_1_front_shell.STL`
- 1:1 模板：`exports\\front_template_1to1_v3_1.pdf`、`.dxf`、`exports\\case_v3_1_openings.dxf`
- 3D 评审图：`exports\\render_v3_1_iso.png`、`render_v3_1_front.png`、`render_v3_1_side.png`
- 自检报告：`probe\\build_v3_1_report.json`
- 生成脚本：`mech\\build_v3_1.py`、`mech\\make_template_v3_1.py`、`mech\\render_v3_1.py`

### 10.5 风险 / 待确认（优先级从上到下）

1. **拨盘轴向与焊盘位置未经 3D 确认**——盘中心 (55.75,10) 是按「盘心在封装原点上方、
   轴向 z」假设的；若实际轴向/焊盘不同，槽位、盘心 z、电池间隙全部要重算。
2. 编码器本体（11.1×10）与电池间隙仅 0.5 mm（见 10.2），量产建议电池左移 2 mm。
3. RGB 只开 Ø1.8 孔 + 0.6 凹台，**未做导光柱**；要均匀发光需加导光柱或改侧发光。
4. SWD pogo 窗位置按 hw CSV 的 J5 case(5.2,20)，pitch 2.54；若 hw 改板需同步。
5. J2 电池连接器已按「裸焊线盘、线侧出」处理，**结构上不留 JST 座腔**。
6. XH2.54 直插（J6/JP1/JP2）按 DNP，前壳不为其让位；量产若仍用直插会顶前壳。
7. 甲板区 PCB 裸露，微动/轻触焊点与 PCB 齐平，**装配时注意 ESD 与汗渍**（可加贴膜）。
"""
io.open(p1, "w", encoding="utf-8", newline="\n").write(s1)
print("v3.1 section ->", p1)

# ---------------------------------------------------- README-V3-case-to-board
p2 = os.path.join(mech, "README-V3-case-to-board-map.md")
s2 = io.open(p2, encoding="utf-8").read()
line = ("> **坐标系铁律（Lead 2026-11-30 定稿）：case +x 向右、+y 向上（朝屏幕）、"
        "+z 朝前；board 与 case 同向，无旋转、无镜像。**\n")
if "坐标系铁律" not in s2:
    anchor = s2.split("\n", 1)
    s2 = anchor[0] + "\n" + line + "\n" + (anchor[1] if len(anchor) > 1 else "")
    io.open(p2, "w", encoding="utf-8", newline="\n").write(s2)
print("+y convention ->", p2)
