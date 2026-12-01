"""_patch_bmap2.py - BOARD_A preconditions: README section + DXF notes layer."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- README map
p = os.path.join(HERE, "README-V3-case-to-board-map.md")
s = io.open(p, encoding="utf-8").read()

marker = "## 4. 固定与结构定稿（一句确认）"
assert marker in s

premise = """### 3.1 BOARD_A 的成立前提（Lead 已批准默认，写死）

BOARD_A（1.5 mm 局部缺口）成立依赖下面两条；任何一条不成立就改用 BOARD_B：

**前提 a — 编码器「本体 + 焊脚」在 x 方向不得越过 board x=+26.0（case x=56.0）。**
拿到 SIQ-02FVS3-360 的 2D 图纸后，把下面这张包络表补全（现在是占位，值来自 v3.0 结构假设）：

| 包络项 | v3.0 假设值 | 2D 实测值（待填） | 约束 |
|---|---|---|---|
| 本体沿 x 深度（贴轮侧起算） | 8.0 mm（case x50→58） | TBD | **≤ 8.5 mm**（见前提 b） |
| 本体沿 y 宽 | 12.0 mm（case y4→16） | TBD | 不越过电池 y5–35 的相交区即可（x 方向已分离） |
| 本体沿 z 高 | 9.4 mm（z7.0→16.4，贴 PCB 背面） | TBD | z 不越过 16.4（PCB 背面），前向不越过 18 |
| 引脚/焊盘 x 最外点 | ≤ case 56.0 | TBD | **≤ board x +26.0**（缺口边界） |
| 引脚/焊盘 y 范围 | case y 4–16 | TBD | 落在板面内 |
| 轴长（轮侧伸出） | 3.0 mm 露出右壁 | TBD | 露出 2–4 mm（用户要求） |
| 轮盘 Ø / 厚 | Ø14.5 / 6 | TBD | 轮缘露出 3 mm |

**前提 b — 编码器本体不能碰电池。**
电池 903040 占 **case x8–48 / y5–35 / z6.6–16.1**；编码器本体中心 case (54,10)，轮盘内侧面在 **case x=57.0**。
本体沿 x 深度 `d` 时，本体最内点 `x_min = 57.0 − d`：

| d（本体沿 x 深度） | x_min | 与电池 x_max=48 的间隙 | 结论 |
|---|---|---|---|
| 8.0 mm（v3.0 假设） | 50.0 | **+2.0 mm** | ✅ 够 |
| 8.5 mm | 48.5 | +0.5 mm | ⚠️ 极限 |
| > 8.5 mm | < 48.5 | < 0.5 或负 | ❌ 不够 → 电池左移或本体后移 |

**当前结论（v3.0 假设下）：够。** 本体按 8.0 mm 深（case x50–58）建模，电池 x_max=48，净间隙 **2.0 mm**。
若 2D 实测 `d > 8.5 mm`：① 电池中心由 case (28,20) 左移到 (26.5,20)（x_max→46.5，让出 0.5 mm 余量）或 ② 本体往 +x 后移（受右壁 z 槽限制）——届时 mech 出 v3.1 改结构并更新 CSV/DXF。

**任一前提不满足 → 切 BOARD_B（右边缘内缩到 board x=+17.0，深缺口 10.5 mm），并重新核算电池/喇叭空间。**

"""
s = s.replace(marker, premise + marker, 1)

# keepout note: add the premise reference
s = s.replace(
    "**请 hw-eda 用采购件 datasheet 确认选 A 还是 B，并回一句。**",
    "**Lead 已批准 BOARD_A 为默认（2026-11-30）**；BOARD_B 仅作备选保留在 DXF 的 BOARD_B 图层。**A 的成立前提见 §3.1（编码器 2D 包络 + 电池间隙），拿到 2D 后必须回填。**")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("README patched")

# ---------------------------------------------------------------- DXF notes
p2 = os.path.join(HERE, "make_board_map.py")
s2 = io.open(p2, encoding="utf-8").read()


def sub(old, new):
    global s2
    assert old in s2, old[:70]
    s2 = s2.replace(old, new, 1)


sub('''        for lay, col in (("CASE_OUTLINE", 7), ("BOARD_A", 5), ("BOARD_B", 1),
                         ("OPENINGS", 3), ("DEVICES", 2), ("KEEPOUT", 8)):''',
    '''        for lay, col in (("CASE_OUTLINE", 7), ("BOARD_A", 5), ("BOARD_B", 1),
                         ("OPENINGS", 3), ("DEVICES", 2), ("KEEPOUT", 8),
                         ("NOTES", 7)):''')

sub('''    def save(self, path):''',
    '''    def text(self, x, y, txt, h, layer):
        self.out += ["0", "TEXT", "8", layer, "10", "%.4f" % x,
                     "20", "%.4f" % y, "30", "0", "40", "%.3f" % h,
                     "1", txt]

    def save(self, path):''')

sub('''    d.rect(49.5, 4.0, 56.0, 16.0, "KEEPOUT")                # encoder body (back)
    d.save(path)''',
    '''    d.rect(49.5, 4.0, 56.0, 16.0, "KEEPOUT")                # encoder body (back)
    # BOARD_A preconditions (Lead-approved; batch NOT crossing board x=+26.0)
    d.text(CX, CY + 20.6, "BOARD_A IS DEFAULT (Lead approved 2026-11-30)", 1.0,
           "NOTES")
    d.text(CX, CY + 19.2,
           "PREMISE a: encoder BODY + PINS must NOT cross board x=+26.0 "
           "(case x=56.0); fill the 2D envelope table after purchase", 0.9, "NOTES")
    d.text(CX, CY + 17.9,
           "PREMISE b: battery x8-48 (case); body inner edge x_min = 57.0 - "
           "body_depth_x; need x_min >= 48.5 (depth <= 8.5 mm), v3.0 assumes "
           "8.0 mm -> 2.0 mm clearance", 0.9, "NOTES")
    d.text(CX, CY + 16.6,
           "if either premise fails -> use BOARD_B (right edge recessed to "
           "board x=+17.0) and re-check battery/speaker", 0.9, "NOTES")
    d.save(path)''')

# csv: add structural rows for the preconditions
sub('''        ("MOUNTING", 0.0, 0.0,''',
    '''        ("BOARD_A premise a", 56.0, 10.0,
         "encoder body+pins must not cross board x=+26.0 (case 56.0); "
         "2D envelope table TBD"),
        ("BOARD_A premise b", 48.0, 10.0,
         "battery x_max=48; body x_min=57.0-depth must be >=48.5 "
         "(depth<=8.5, v3.0=8.0 -> 2.0 mm clearance)"),
        ("MOUNTING", 0.0, 0.0,''')

io.open(p2, "w", encoding="utf-8", newline="\n").write(s2)
print("make_board_map.py patched")
