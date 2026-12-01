import io
import os

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(path, subs):
    s = io.open(path, encoding="utf-8").read()
    for old, new in subs:
        assert old in s, (os.path.basename(path), old[:60])
        s = s.replace(old, new)
    io.open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("patched", os.path.basename(path))


# ---------------- template ----------------
tp = os.path.join(here, "make_template_v3_2.py")
patch(tp, [
    ("【定稿 v3.2-A-final】", "【定稿 v3.2-A-final-H4.5】"),
    ('''            "轻触按 4.0 mm 高绘制（帽顶 z22 与盘顶齐平）；器件外形按规格书推算（拨盘 Ø14.5、编码器体 11.1x10、"
            "微动 12.8x5.8），未拿到实物实测值。", size=4.4, col=C_DIM)''',
     '''            "轻触为 TS-1187A-B-I-B（5.1x5.1 P3.70，H4.5，帽顶 z22.5，比盘顶高 0.5 基本齐平）；器件外形按规格书"
            "推算（拨盘 Ø14.5、编码器体 11.1x10、微动 12.8x5.8），未拿到实物实测值。", size=4.4, col=C_DIM)'''),
    ('''        ("3", "点火 SW6：4.0mm 高轻触 @ (24,12.5)，底面 5.1x5.1，帽顶 z22"),
        ("4", "模式 SW7：4.0mm 高轻触 @ (36,12.5)，帽顶 z22（与盘齐平）"),''',
     '''        ("3", "点火 SW6：4.5mm 高轻触 @ (24,12.5)，5.1x5.1 底面，帽顶 22.5"),
        ("4", "模式 SW7：4.5mm 高轻触 @ (36,12.5)，帽顶 22.5（比盘高 0.5，基本齐平）"),'''),
    ('''        "轻触 4.0 高（底面 5.1x5.1，帽顶 z22 与盘齐平）",''',
     '''        "轻触 4.5 高（底面 5.1x5.1，帽顶 22.5，比盘顶 22 高 0.5，基本齐平）",'''),
    ('''        "2. 轻触按 4.0mm 高设计（帽顶 z22，与盘顶齐平，拇指可平搓）。若实",
        "    物只有 5.1mm 高件则帽顶 z23.1、高出 1.1mm（风险备注，可接受）。",''',
     '''        "2. 轻触选型 TS-1187A-B-I-B（5.1x5.1 P3.70，H4.5）：帽顶 z22.5，比",
        "    盘顶 z22 高 0.5mm，视觉/手感基本齐平；同封装不用改板/孔位。",'''),
    ('''                      ("SW6 ignition (24,12.5) / SW7 mode (36,12.5) - tact 4.0 high, cap top z22", 2, 34.2),''',
     '''                      ("SW6 ignition (24,12.5) / SW7 mode (36,12.5) - TS-1187A H4.5, cap top z22.5 (0.5 proud)", 2, 34.2),'''),
])

# ---------------- renders ----------------
rpath = os.path.join(here, "render_v3_2.py")
patch(rpath, [
    ('''        ((24, 12.5, 24.0), "点火 SW6 (24,12.5) 4.0mm 高轻触（帽顶 z22）", (-26, 26)),
        ((36, 12.5, 24.0), "模式 SW7 (36,12.5) 4.0mm 高轻触（帽顶 z22）", (10, 26)),''',
     '''        ((24, 12.5, 24.0), "点火 SW6 (24,12.5) H4.5 轻触（帽顶 z22.5）", (-26, 26)),
        ((36, 12.5, 24.0), "模式 SW7 (36,12.5) H4.5 轻触（帽顶 z22.5）", (10, 26)),'''),
    ('''            ax.add_patch(plt.Rectangle((y - 2.55, 18.0), 5.1, 4.0, fill=False,
                                       ls="--", ec="#1565c0", lw=0.6))
            ax.text(y - 2.55, 22.6, nm + " 4.0 高", fontsize=4.8, color="#1565c0")''',
     '''            ax.add_patch(plt.Rectangle((y - 2.55, 18.0), 5.1, 4.5, fill=False,
                                       ls="--", ec="#1565c0", lw=0.6))
            ax.text(y - 2.55, 23.1, nm + " H4.5", fontsize=4.8, color="#1565c0")'''),
])

# ---------------- README ----------------
rm = os.path.join(here, "README-V3-结构说明.md")
patch(rm, [
    ("| 点火 SW6 / 模式 SW7 | (24, 12.5) / (36, 12.5) | **4.0 mm 高轻触**（底面 5.1×5.1），帽顶 z22 与盘顶齐平；5.1 mm 高件只作风险备注 |",
     "| 点火 SW6 / 模式 SW7 | (24, 12.5) / (36, 12.5) | **TS-1187A-B-I-B（5.1×5.1 P3.70，H4.5）**，帽顶 z22.5，比盘顶 z22 高 **0.5 mm（基本齐平）**；同封装不改板 |"),
    ("| 轻触帽顶 → 盘顶 | **0.00**（4.0 mm 高件，帽顶 z22 = 盘顶 z22，齐平） | =0 |",
     "| 轻触帽顶 → 盘顶 | **+0.50**（H4.5 件帽顶 z22.5 − 盘顶 z22.0，帽比盘高 0.5） | 基本齐平 |"),
    ("| 自检 | **25/25 项 `inside_point` 点检通过**（含 4.0 mm 帽高、盘顶齐平、DNP 删除位为空甲板） | 全过 |",
     "| 自检 | **25/25 项 `inside_point` 点检通过**（含 H4.5 帽高、盘顶差 0.5、DNP 删除位为空甲板） | 全过 |"),
    ("### 11.5 轻触帽高：**定稿按 4.0 mm 高**（与盘齐平）",
     "### 11.5 轻触帽高：**定稿选 TS-1187A-B-I-B（H4.5，帽顶 z22.5，比盘高 0.5 基本齐平）**"),
    ("- **定稿采用 4.0 mm 高轻触**：帽顶 z22.0 = 盘顶 z22.0，**完全齐平**，拇指可平搓。BOM 选型时按「总高 4.0 mm、底面 5.1×5.1」约束。\n"
     "- 风险备注：若实物只有 **5.1 mm 高件**，帽顶 z23.1 会高出盘面 1.1 mm（指尖先碰键帽，仍可搓）；采购时必须按 4.0 mm 高选，否则需在 v3.3 调整盘心 z。",
     "- **定稿选型 TS-1187A-B-I-B**（5.1×5.1 P3.70，**H4.5 mm**）：帽顶 z22.5，比盘顶 z22.0 高 **0.5 mm**，视觉/手感基本齐平，拇指可平搓；**与 v3.2 同封装，不用改板/不改 BOM 主封装/不改结构孔**。\n"
     "- 否决项：精确 4.0 mm 高的 6×6 款会牵动封装/BOM/结构孔，已否决（Lead m01949）。\n"
     "- report 口径：`tact.height=4.5, top_z=22.5, dial_top_z=22.0, delta_proud=0.5, flush_with_dial=false, judgement=basically flush`。"),
    ("2. 轻触定稿按 4.0 mm 高（帽顶 z22 齐平）；若采购误用 5.1 mm 高件，帽顶会高出 1.1 mm（见 11.5，风险）。",
     "2. 轻触定稿 TS-1187A-B-I-B H4.5：帽顶 z22.5 比盘顶高 0.5 mm（基本齐平，见 11.5）；若采购误用 5.1 mm 高件会高出 1.1 mm（风险）。"),
    ("| `mech\\probe\\build_v3_2_report.json` | **version=v3.2-A-final**：`tact{height 4.0, top_z 22.0, flush_with_dial true, 5.1 alternative 23.1}`、`dnp_removed_on_v3[7 项]`、25 项点检查（0 失败）、两件水密、装配 60×40×22、clearances |",
     "| `mech\\probe\\build_v3_2_report.json` | **version=v3.2-A-final-H4.5**：`tact{height 4.5, top_z 22.5, dial_top_z 22.0, delta_proud 0.5, flush_with_dial false, part TS-1187A-B-I-B}`、`dnp_removed_on_v3[7 项]`、25 项点检查（0 失败）、两件水密、装配 60×40×22、clearances |"),
    ("| `mech\\exports\\top_template_1to1_v3_2.pdf` | **定稿 v3.2-A-final，1:1 A4 顶视模板（可打印）**",
     "| `mech\\exports\\top_template_1to1_v3_2.pdf` | **定稿 v3.2-A-final-H4.5，1:1 A4 顶视模板（可打印）**"),
    ("- 两处收口已完成：① 轻触按 **4.0 mm 高**绘制/标注（帽顶 z22 = 盘顶 z22，`report.tact.flush_with_dial=true`），5.1 mm 仅风险备注；",
     "- 两处收口已完成：① 轻触按 **TS-1187A-B-I-B H4.5** 绘制/标注（帽顶 z22.5，比盘顶 22.0 高 0.5 mm，`flush_with_dial=false / basically flush`）；"),
])
