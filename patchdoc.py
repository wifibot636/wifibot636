# -*- coding: utf-8 -*-
# 1) CHANGELOG 12.2 rim line refresh
p = r"hw\car-edc-hw-v1\CHANGELOG-v0.3.md"
s = open(p, encoding="utf-8").read()
old = "，与电池 x_max=48 留 0.5 mm ✓；盘缘外露 case x 58.5…60 壁厚后再出 3 mm（到 case x=63）。"
new = "，与电池 x_max=**47** 留 **1.5 mm** ✓（v0.3c-final 电池中心 27）；盘缘外露 case x 58.5…60 壁厚后再出 3 mm（到 case x=63）。"
assert old in s, "rim line not found"
s = s.replace(old, new)
open(p, "w", encoding="utf-8", newline="\n").write(s)

# 2) docs §8.6 item 2 / item 8 refresh
p2 = r"docs\hw-v03-原理图与布局说明.md"
d = open(p2, encoding="utf-8").read()
o2 = "盘缘 x_min=case 48.5，与电池 x_max=48 留 0.5 mm（前提：本体沿 x 为 10 mm；若为 11.1 则干涉 0.6 mm → 备选把电池中心左移 1 mm）。"
n2 = "盘缘 x_min=case 48.5，与电池 x_max=**47** 留 **1.5 mm**（Lead 定稿：电池中心 case 28→**27**，投影 x7…47，v0.3c-final；这样本体 11.1/10 沿 x 的 0.6 mm 不确定性被吸收）。"
assert o2 in d, "docs item2 not found"
d = d.replace(o2, n2)
o3 = "- **电池投影**（结构行）更新为 case x7…47 / y5…35、z6.6…16.1，`BAT903040 (projection)` 中心 case(27,20)=board(−3,0)。"
if o3 not in d:
    d = d.replace("8. **待确认**：①编码器本体 11.1 与 10 哪个沿 x（实物卡尺）；②盘体在板下是否需要让位（盘与电池投影 y 向是否叠加）；③侧壁槽按「盘厚 2 mm 那一层（z≈12.4…14.4）」开，请结构定 v3.1 槽尺寸；④mech DXF 的 BOARD 图层仍是旧缺口版，请以本合同 CSV/README 数字为准。",
                  "8. **电池/结构定稿（Lead m01700）**：电池中心 case 28→**27**（case x7…47 / board −23…+17，y5…35，z6.6…16.1），与盘缘 48.5 留 **1.5 mm**；J5 pogo 结构窗 case x2.4…8、**case y13.4…26.6**（5×Ø1.8 + 1mm 凹台）。\n9. **待确认**：①盘体在板下是否需要让位（盘与电池投影 y 向是否叠加）；②侧壁槽按「盘厚 2 mm 那一层（z≈12.4…14.4）」开，请结构定 v3.1 槽尺寸；③mech DXF 的 BOARD 图层仍是旧缺口版，请以本合同 CSV/README 数字为准。")
open(p2, "w", encoding="utf-8", newline="\n").write(d)
print("docs/changelog refreshed")
