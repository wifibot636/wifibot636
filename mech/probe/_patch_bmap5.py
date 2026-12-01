"""_patch_bmap5.py - record v0.3b cross-check + encoder dial-axis open issue."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V3-case-to-board-map.md")
s = io.open(p, encoding="utf-8").read()

marker = "## 4. 固定与结构定稿（一句确认）"
assert marker in s

add = """### 3.2 与 hw-eda v0.3b 的 0 误差复核（2026-11-30）

用 `mech\\coord_check.py` 对比 `hw\\car-edc-hw-v1\\exports\\car-edc-hw-v1_layout-v0.3b.csv`：

| 锚点 | case (x,y) | 结果 |
|---|---|---|
| M2 螺钉孔 L / R | (4.7,36) / (55.3,36) | 0.00 mm |
| 电源开关 SW1 | (2.5,14) | 0.00 mm |
| 微动 SW9 / SW10 | (14,7) / (46,7) | 0.00 mm |
| 轻触 SW6 / SW7 | (24,12.5) / (36,12.5) | 0.00 mm |
| 编码器本体 SW8 / 轮轴 | (54,10) / (60,10) | 0.00 mm |
| 喇叭 Ø20 | (30,13) | 0.00 mm |
| 电池 903040 | (28,20) | 0.00 mm |
| 屏模块 / 屏窗心 | (30,27.25) | 0.00 mm |
| 甲板开口中心 | (30,9.5) | 0.00 mm |

**待补/待确认**：① hw-eda CSV 缺 USB-C（usb-typec16p）一行（mech 表 = case(2.5,6.5) = board(−27.5,−13.5)）；② 编码器拨盘轴方向（见 §3.3）。

### 3.3 编码器安装口径：待 hw-eda footprint 3D 确认（**BOARD_A 缺口前提因此暂缓**）

hw-eda 量到 EDA footprint 外轮廓 **14.75 × 14.70 mm**，与电池 x_max=48 干涉 1.4 mm。但 datasheet 本体只有 **11.1 × 10 mm**，**Ø14.5 是拨盘**（[SIQ 系列](http://www.sunny-time.com/product_detail.php?pid=91&cid=45&id=73)），故 14.75 很可能是**拨盘外轮廓**，是否占空间取决于拨盘轴方向：

- **方案 F（平贴，轴 = z，装 PCB 背面；推荐、最省事）**：Ø14.5 拨盘在板下方 case z6.4–16.4，中心 case x≈55.75（盘占 case x48.5–63，轮缘露出右壁 3 mm）。
  → **电池不动**（x_max=48，盘 x_min=48.5，净 0.5 mm；建议电池中心 28→27.8 留 1 mm）；**PCB 不需要缺口**（板按普通 55×35 R2 即可，BOARD_A/BOARD_B 均无需）；侧壁槽缩为 **z6.4–16.4 × y2.75–17.25**；拨盘顶面与 PCB 背面留 0.2 mm。
- **方案 A（竖轮，轴 = x，轴向穿壁；v3.0 原假设）**：本体沿轴深 14.75 → 最内点 case 42.25，电池需左移到中心 22（仅 0.25 mm 余量）且本体 x 到 61.4 会顶右壁 → **建议换小封装编码器**。

**当前处置**：hw-eda 用普通 55×35 板框占位、暂不投板；拿到「拨盘轴方向 / 轴向高度 / footprint 原点与 6 焊盘坐标」后由 mech 拍板并出 v3.1。

"""
s = s.replace(marker, add + marker, 1)

# §4: note the notch is pending
s = s.replace(
    "**拨轮避让板边（最终）**",
    "**拨轮避让板边（BOARD_A 缺口，前提待 §3.3 确认，可能作废）**")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
