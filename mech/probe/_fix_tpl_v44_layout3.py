# -*- coding: utf-8 -*-
"""_fix_tpl_v44_layout3.py - final clean rewrite of draw_section/draw_text."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_4.py")
s = io.open(p, encoding="utf-8").read()

start = s.index("def draw_section(pg):")
end = s.index("def build_pdf():")
new = '''def draw_section(pg):
    # y-z section, 1:1 (horizontal = z 0..22, vertical = y 0..40)
    def srect(z0, z1, y0, y1, col, w=0.4):
        brect(pg, X(z0), Y(y1), X(z1), Y(y0), col, w)

    srect(0.0, 22.0, 0.0, 40.0, C_REF, 0.45)         # outline
    srect(0.0, 1.5, 0.0, 40.0, C_REF)                # back plate
    srect(1.5, 5.6, 3.0, 27.0, C_REF, 0.3)           # speaker chamber
    srect(6.6, 16.1, 8.0, 35.0, C_REF)               # battery 903040
    srect(16.4, 18.0, 2.5, 37.5, C_REF)              # PCB
    srect(18.0, 19.5, 0.0, 16.5, C_REF, 0.3)         # deck rim
    srect(18.2, 19.4, 17.5, 37.0, C_GRN)             # carrier frame
    srect(19.4, 20.96, 17.57, 36.93, C_PCB)          # panel
    srect(20.96, 22.0, 17.5, 37.0, C_REF)            # bezel
    pg.dim_v(Y(0), Y(22.0), X(22.0) + 5.0, "22.0", size=4.8)
    pg.text(X(0) - 11.0, Y(20.5), "z=0", size=3.8, col=C_TXT)
    pg.text(X(0) - 11.0, Y(1.5), "z=22", size=3.8, col=C_TXT)
    pg.text(X(0), Y(0) + 8.4, "y-z 剖面 1:1（沿 +x 看；z 向右、y 向上）", size=3.9, col=C_TXT)


def draw_text(pg):
    t = 11.0
    pg.text(FX - 2.0, t, "c a r - e d c    V 4 . 4    屏仓草案（裸 FPC 屏 + 3D 打印压框）    仅评审",
            size=9.0, col=C_TXT)
    pg.text(FX - 2.0, t + 5.2,
            "打印：A4 横向 / 100 %（实际大小）/ 不要勾选“适合页面”；先用下方 60 mm 校核尺验证。本页 1:1，可剪下比对压框 / 螺孔 / 开口。",
            size=4.3, col=C_TXT)
    pg.text(FX - 2.0, t + 10.0,
            "面板 36.28×19.36×1.56（玻璃底 z19.40、顶 z20.96，屏下净高 1.40）；屏腔 36.4×19.5；"
            "窗口 34.6×18.6 R1；压框 36.4×19.5×1.2（z18.2–19.4，开口 33×16，0.5 泡棉槽），2×M2×3.5 自攻。",
            size=3.8, col=C_TXT)

    items = [
        ("1", "窗口 34.6×18.6 R1；窗框 1.04（z20.96-22.0），背面 0.5 泡棉槽"),
        ("2", "裸屏面板 36.28×19.36×1.56（AA 32.35×17.39），z19.40-20.96"),
        ("3", "3D 打印压框 36.4×19.5×1.2；开口 33×16；正面 0.5 泡棉槽"),
        ("4", "压框 FPC 通过槽 1.7×10（x46.5-48.2 / y22.4-32.4，通到外缘）"),
        ("5", "2×M2×3.5 自攻：tab 上 Ø2.2 通孔 + Ø3.6×0.5 沉孔，拧入前壳 Ø4.6 吊柱"),
        ("6", "FH20 座 9.15×6.14×H2.0（x49.9-56.4 / y22.4-31.9，口朝 −x，插入 4.5）"),
        ("7", "FPC 20.09：开口内 180° 回折两层（2t+r≈1.1 < 1.4）→ 槽 → 90° → 插入"),
        ("8", "屏投影区正面器件 ≤1.3（hw2）"),
    ]
    ly = 88.0
    pg.text(FX - 2.0, ly - 2.6, "图例（1 : 1，可直接剪下比对）", size=5.8, col=C_TXT)
    for (n, txt) in items:
        pg.badge(int(n), FX + 3.2, ly + 2.4, 1.6)
        pg.text(FX + 6.4, ly + 2.9, txt, size=3.4, col=C_TXT)
        ly += 5.0

    kx, ky = 158.0, 86.0
    pg.text(kx, ky - 2.6, "关键尺寸 / 间隙自检（mm）", size=5.4, col=C_TXT)
    rows = [
        "整机 60×40×22（厚度不变）",
        "面板 36.28×19.36×1.56；屏下净高 1.40",
        "压框 36.4×19.5×1.2（z18.2-19.4）",
        "开口 33×16；泡棉槽 0.5（z18.9-19.4）",
        "FPC 槽 1.7×10 @ x46.5-48.2 / y22.4-32.4",
        "吊柱 Ø4.6 @ (10.2,35.5)/(49.8,35.5)",
        "吊柱 z19.4-20.96；导孔 Ø1.6 至 z21.4",
        "螺钉 2×M2×3.5 自攻，咬合 1.56",
        "FPC 20.09；折弯 r≥0.5，层间 0.60",
        "让位槽 x49.9-56.4 / y22.4-31.9 / z18-21",
        "窗框 1.04（z20.96-22.0）",
        "v3.3e 有效；本页 v4.4 草案，不打印不下单",
    ]
    for i, txt in enumerate(rows):
        pg.text(kx, ky + 3.6 + i * 4.6, txt, size=3.2, col=C_TXT)

    nx, ny = 158.0, 152.0
    pg.text(nx, ny, "注意（v4.4 草案；v3.3e 为有效交付）", size=5.0, col=C_TXT)
    notes = [
        "1. 装配：前壳 → 放屏 → 贴 0.5 泡棉 → 压框 → 2×M2×3.5。",
        "2. 压框正面 0.5 泡棉槽，装入泡棉后与 z19.40 齐平。",
        "3. 压框打印方向：背面 z18.2 朝下。",
        "4. FPC：右短边出 → 180° 回折 → 通过槽 → 90° → FH20 4.5。",
        "5. 若折弯困难：窗框 1.04 → 0.9（净空 1.54），复核强度/泡棉槽。",
        "6. 屏投影区正面器件 ≤1.3（hw2）。",
    ]
    for i, txt in enumerate(notes):
        pg.text(nx, ny + 4.8 + i * 4.6, txt, size=3.2, col=C_TXT)

    ry = 198.0
    pg.text(FX - 2.0, ry - 2.6, "0", size=4.2, col=C_TXT)
    for k in range(61):
        x = fx(k)
        h = 2.2 if k % 10 == 0 else (1.4 if k % 5 == 0 else 0.8)
        line(pg, x, ry, x, ry + h, C_OUT, 0.35)
        if k % 10 == 0:
            pg.text(x - 1.4, ry + 3.0, str(k), size=3.8, col=C_TXT)
    line(pg, fx(0), ry, fx(60), ry, C_DIM, 0.5)
    pg.text(fx(60) + 2.0, ry + 1.0, "mm  校核尺（这段应为 60 mm）", size=4.2, col=C_TXT)


'''
s = s[:start] + new + s[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("rewrote section+text")
