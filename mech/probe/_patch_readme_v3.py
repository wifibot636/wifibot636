"""_patch_readme_v3.py - replace README-V3 section 4 with the canonical map pointer
and add the coordinate-convention / 1:1 proof notes."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V3-结构说明.md")
s = io.open(p, encoding="utf-8").read()

start = s.index("## 4. 给 hw-eda 的配合尺寸")
end = s.index("## 5. 装配顺序")
new_sec = """## 4. case ↔ board 坐标映射与 PCB 置位

**正式口径见 [`README-V3-case-to-board-map.md`](README-V3-case-to-board-map.md)**（含三套坐标系公式、板心原点器件表、拨轮避让板边、J6/喇叭焊盘建议）。本节只留索引：

- CASE：原点 = 机身正面左下角，+x 右、+y 上（朝屏幕）、+z 朝前；机身中心 (30, 20)。
- BOARD：原点 = 板心 = case (30,20)；`board_x = case_x − 30`、`board_y = case_y − 20`（**与 case 同向，无旋转/无镜像**）。
- EDA（嘉立创画布，原点左上、+y 向下）：`eda_x = board_x + 27.5`、`eda_y = 17.5 − board_y`。

关键板心坐标（mm）：M2 孔 **(±25.3, +16)**；USB-C **(−27.5, −13.5)**（贴板左边缘）、电源开关 **(−27.5, −6.0)**；拨轮轴心 **(+30, −10)**（板外）、编码器本体 (+24, −10)（板背面）；微动 **(−16, −13) / (+16, −13)**；轻触 **(−6, −7.5) / (+6, −7.5)**；屏模块 (0, +7.25)；喇叭 (0, −7)；电池中心 (−2, 0)。

**拨轮避让板边（最终）**：板 55×35 R2，右边缘在 board y −17.5…−2.5 内缩到 **board x = +26.0**（case x 56.0，缺口 1.5 × 15 mm）；备用深缺口形状（board x = +17.0）同放在 `exports\\v3_board_fit_for_eda.dxf` 的 BOARD_B 图层。板框/开孔/器件中心/keepout 都在这份 DXF 的 case 坐标系里，可直接与 `case_v3_openings.dxf` 叠图。

机器可读表：`exports\\v3_case_board_map.csv`（每器件 case/board/EDA 三列，误差 0）。

"""
s = s[:start] + new_sec + s[end:]

# add the 1:1 proof note into the deliverables section
s = s.replace(
    "| `exports\\front_template_1to1_v3.pdf` | **1:1 A4 横向模板**（100 % 打印、剪下试握）+ 60 mm 校核尺 |",
    "| `exports\\front_template_1to1_v3.pdf` | **1:1 A4 横向模板**（100 % 打印、剪下试握）+ 60 mm 校核尺；机身 60×40 位于页坐标 (22,34)–(82,74)，校核尺 (20,190)–(80,190) |")

# conclusions for the wheel dust guard / speaker seal in the risk section
s = s.replace(
    "2. **拨轮槽挡尘**：本版只在槽内壁做 0.8 挡边，没有毛刷/迷宫；沙尘环境会进灰，需后续加迷宫或毛毡。",
    "2. **拨轮槽挡尘**：本版只在槽内壁做 0.8 挡边，没有毛刷/迷宫；沙尘环境会进灰，需后续加迷宫或毛毡。**结论（v3.0）：能挡大颗粒，不防细沙尘；v3.1 若需要可加毛毡/迷宫（宽度 +1 mm）。**")
s = s.replace(
    "1. **喇叭后腔 6.6 cm³ 靠腔盖密封**，任何漏气都会把低音变成\"手机免提\"；需要做一次气密测试（嘴吹/水检）。",
    "1. **喇叭后腔 6.6 cm³ 靠腔盖密封**，任何漏气都会把低音变成\"手机免提\"。**结论（v3.0）：未做气密验证（等打样）；按 Ø20 腔 + 1.0 腔盖 + 喇叭四周 0.5 泡棉压紧设计，打样后必须做吹检/水检，负偏差约损失 1 个八度低音。**")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
