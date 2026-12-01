# -*- coding: utf-8 -*-
"""_fix_tpl_v44_layout.py - fix the v4.4 template layout (section ranges, columns)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_4.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, 1)


sub("FX, FY = 20.0, 28.0", "FX, FY = 20.0, 34.0")
sub("SX, SY = 140.0, 44.0", "SX, SY = 122.0, 42.0")

# --- section: fix y-ranges (vertical axis is y, 0..40) ---------------------
old_sec = s[s.index("def draw_section(pg):"):s.index("def draw_text(pg):")]
new_sec = '''def draw_section(pg):
    # y-z section, 1:1 (horizontal = z 0..22, vertical = y 0..40)
    def srect(z0, z1, y0, y1, col, w=0.4):
        brect(pg, X(z0), Y(y1), X(z1), Y(y0), col, w)

    srect(0.0, 22.0, 0.0, 40.0, C_REF, 0.4)          # outline
    srect(0.0, 1.5, 0.0, 40.0, C_REF)                # back plate
    srect(1.5, 5.6, 3.0, 27.0, C_REF, 0.3)           # speaker chamber
    srect(6.6, 16.1, 8.0, 35.0, C_REF)               # battery 903040
    srect(16.4, 18.0, 2.5, 37.5, C_REF)              # PCB
    srect(18.0, 19.5, 0.0, 16.5, C_REF, 0.3)         # deck rim
    srect(18.2, 19.4, 17.5, 37.0, C_GRN)             # carrier frame
    srect(19.4, 20.96, 17.57, 36.93, C_PCB)          # panel
    srect(20.96, 22.0, 17.5, 37.0, C_REF)            # bezel
    # dims / labels
    pg.dim_v(Y(0), Y(22.0), X(22.0) + 6.0, "22.0", size=5.0)
    pg.text(X(0) - 12.0, Y(20.0), "z=0", size=4.2, col=C_TXT)
    pg.text(X(0) - 12.0, Y(2.0), "z=22", size=4.2, col=C_TXT)
    pg.text(X(-2.0), Y(41.6), "y-z 剖面 1:1（沿 +x 看；z 向右、y 向上）", size=4.4, col=C_TXT)
    pg.text(X(23.6), Y(33.0), "压框\\nz18.2-19.4", size=3.4, col=C_GRN)
    pg.text(X(23.6), Y(25.0), "面板\\nz19.40-20.96", size=3.4, col=C_PCB)
    pg.text(X(23.6), Y(13.0), "窗框 1.04", size=3.4, col=C_REF)


'''
s = s.replace(old_sec, new_sec)

# --- header lines: keep clear of the top view ------------------------------
sub('pg.text(FX - 2.0, t + 5.6,', 'pg.text(FX - 2.0, t + 5.4,')
sub('pg.text(FX - 2.0, t + 10.4,', 'pg.text(FX - 2.0, t + 10.2,')

# --- legend: shorter rows --------------------------------------------------
old_items = s[s.index("    items = ["):s.index("    ly = 86.0")]
new_items = '''    items = [
        ("1", "窗口 34.6×18.6 R1；前壳窗框 1.04（z20.96-22.0），背面 0.5 泡棉槽"),
        ("2", "裸屏面板 36.28×19.36×1.56（AA 32.35×17.39），z19.40-20.96"),
        ("3", "3D 打印压框 36.4×19.5×1.2（z18.2-19.4 厚 1.2），开口 33×16，正面 0.5 泡棉槽"),
        ("4", "压框 FPC 通过槽 1.7×10（x46.5-48.2 / y22.4-32.4，通到外缘）"),
        ("5", "2×M2×3.5 自攻：压框 tab 上 Ø2.2 通孔 + Ø3.6×0.5 沉孔；拧入前壳 Ø4.6 吊柱（导孔 Ø1.6）"),
        ("6", "FH20 座 9.15×6.14×H2.0（x49.9-56.4 / y22.4-31.9，口朝 −x，插入 4.5）"),
        ("7", "FPC 20.09：压框开口内 180° 回折两层（2t+r≈1.1 < 1.4 净空）→ 槽 → 90° → 插入"),
        ("8", "屏投影区正面器件 ≤1.3（hw2）：MCU 0.8 / SOT-23 1.0 / 晶振 0.8 / 0402 0.5"),
    ]
'''
s = s.replace(old_items, new_items)

# --- key sizes: shorter rows ----------------------------------------------
old_keys = s[s.index("    rows = ["):s.index("    # notes")]
new_keys = '''    rows = [
        "整机 60×40×22（厚度不变）；前后壳仅改窗口/让位/吊柱，其余同 v3.3e",
        "面板 36.28×19.36×1.56；屏下净高 1.40（PCB 18.0 → 玻璃底 19.40）",
        "压框 36.4×19.5×1.2（z18.2-19.4）；开口 33×16；泡棉槽 0.5（z18.9-19.4）",
        "压框槽 1.7×10 @ x46.5-48.2 / y22.4-32.4（改通到外缘，原 1.5 会留壁挡 FPC）",
        "吊柱 Ø4.6 @ (10.2,35.5)/(49.8,35.5)，z19.4-20.96；导孔 Ø1.6 至 z21.4",
        "螺钉 2×M2×3.5 自攻；压框底沉孔 Ø3.6×0.5，咬合吊柱 1.56",
        "FPC 20.09：180° 回折（2t+r≈1.1）+ 90° 入座；折弯 r≥0.5，层间 0.60",
        "连接器让位 x49.9-56.4 / y22.4-31.9 / z18.0-21.0（A 深槽）+ 0.8 加强带",
        "窗框 1.04（z20.96-22.0）+ 背面泡棉槽 0.5（z20.96-21.46）",
        "v3.3e 为有效交付；本页 v4.4 草案，不打印壳体、不下单",
    ]
'''
s = s.replace(old_keys, new_keys)
sub("kx, ky = 146.0, 86.0", "kx, ky = 152.0, 86.0")
sub("nx, ny = 146.0, 148.0", "nx, ny = 152.0, 150.0")

# --- legend font a bit tighter -------------------------------------------
sub('pg.text(FX + 6.6, ly + 3.1, s, size=3.9, col=C_TXT)',
    'pg.text(FX + 6.6, ly + 3.1, s, size=3.6, col=C_TXT)')
sub('pg.text(kx, ky + 4.8 + i * 4.9, s, size=3.8, col=C_TXT)',
    'pg.text(kx, ky + 4.8 + i * 4.9, s, size=3.5, col=C_TXT)')
sub('pg.text(nx, ny + 5.6 + i * 4.9, s, size=3.8, col=C_TXT)',
    'pg.text(nx, ny + 5.6 + i * 4.9, s, size=3.5, col=C_TXT)')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("layout patched")
