# -*- coding: utf-8 -*-
p = "CHANGELOG-v0.3.md"
L = open(p, encoding="utf-8").read().split("\n")

def find(sub):
    for i, ln in enumerate(L):
        if sub in ln:
            return i
    raise SystemExit("not found: " + sub)

i = find("本体沿 x 深度")
L[i] = "- 本体沿 x 深度：**11.1 或 10 两种读法**，datasheet 未直接标注本体长宽方向。**Lead 定稿（m01700）：电池中心 case x 28→27.0（投影 case x7..47 / board −23..+17）**，盘缘 case 48.5 与电池 x_max 47 间隙 **1.5 mm**，无需再判断本体 11.1/10 沿 x；v0.3c-batt 备选作废，主版即 v0.3c-final。"

i = find("7. 置位 CSV 行数不变")
L[i] = "7. 置位 CSV 行数 **92 行 = 80 器件 + 12 结构行**（新增 DIAL RIM 与 J5 pogo window 两行），与 mech 板心表逐项核对 **max error = 0.00 mm**。"
L.insert(i+1, "8. **电池投影**（结构行）更新为 case x7…47 / y5…35、z6.6…16.1，中心 case(27,20)=board(−3,0)。")
L.insert(i+2, "9. **J5 SWD pogo**：本体 board x −27.6…−22.0、y −6.6…+6.6；结构探针窗口 **case x2.4…8、case y13.4…26.6**（5×Ø1.8 + 1 mm 凹台）。")
L.insert(i+3, "10. **SW8 焊盘对应已核**：封装 10 pad = **4 信号（A/S/C/B）+ 6 机械脚（1/2/3/4/5/6）**，与 datasheet 页 3 land pattern 一致；原理图只接 A/S/C/B，机械脚未接（如需屏蔽可下一版并入 GND，需评估）。")

i = find("## 12. v0.3c 占位修订")
L[i] = "## 12. v0.3c-final：编码器 2D 定案 + 板框改普通 55×35 R2 + 电池中心 27（2026-11-30，task-33 收尾）"
i = find("### 12.3 v0.3c 本轮改动")
L[i] = "### 12.3 v0.3c-final 本轮改动（占位版，不投板、不布线）"
i = find("### 12.4 v0.3c 产物")
L[i] = "### 12.4 v0.3c-final 产物（交 Lead 复核）"
i = find("### 12.5 与 v0.3b 的关系")
# replace the two bullets under 12.5 (next non-empty lines until blank)
j = i + 1
while L[j].strip() == "":
    j += 1
k = j
while k < len(L) and L[k].strip() != "":
    k += 1
L[j:k] = ["- v0.3b（BOARD_A 缺口版）保留在 exports 目录供对照；**v0.3c-final 是当前定稿草案口径**（Lead m01700 确认）。",
          "- v0.3c-batt 备选不再需要：电池已按中心 27 定稿，0.6 mm 本体方向不确定性被 1.5 mm 间隙吸收。",
          "",
          "### 12.6 v0.4 原理图待办（先记着，不动手；Lead m01700 第 3 条）",
          "- J2/JST1.25 → 裸焊线盘符号；XH2.54 直插（J6/JP1/JP2）→ 1.25 卧贴或贴片焊盘；J5 5P-2.54 pogo 定义固定；等 V3 板框与结构定稿后统一改。",
          "- 可选：SW8 的 6 个机械脚是否并入 GND 做屏蔽（当前悬空），需 EMC 评估后再定。"]

open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L))
print("ok, lines:", len(L))
