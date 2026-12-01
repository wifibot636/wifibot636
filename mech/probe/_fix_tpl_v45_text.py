# -*- coding: utf-8 -*-
"""_fix_tpl_v45_text.py - finish the v4.5 wording / geometry in the template."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_5.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new, count=1):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, count)


sub("v4.4 = v4.3 shell + 3D-printed carrier frame (2x M2 self-tapping) + smaller",
    "v4.5 = v4.4 carrier frame thinned to 0.9 + 0.3 compressed foam ring; smaller")
sub("panel 36.28 x 19.36 (cavity 36.4 x 19.5).  Draft only: NOT for production.",
    "panel 36.28 x 19.36 (cavity 36.6 x 19.7).  Draft only: NOT for production.")
sub("rrect(pg, fx(CX), fy(CY), 36.4, 19.5, 1.2, C_GRN, 0.8)",
    "rrect(pg, fx(CX), fy(CY), CAR_W, CAR_H, 1.2, C_GRN, 0.8)")
sub('pg.dim_h(fx(CX - 18.2), fx(CX + 18.2), fy(CY - 9.75) - 1.6, "36.4 压框", size=4.6)',
    'pg.dim_h(fx(CX - CAR_W / 2), fx(CX + CAR_W / 2), fy(CY - CAR_H / 2) - 1.6, "36.6 压框", size=4.6)')
sub("srect(18.2, 19.4, 17.5, 37.0, C_GRN)             # carrier frame",
    "srect(CAR_Z0, CAR_Z1, 17.5, 37.0, C_GRN)           # carrier frame 0.9\n"
    "    srect(CAR_Z1, PAN_Z0, 17.62, 36.88, C_BADGE)       # 0.3 compressed foam ring")
sub('pg.text(FX - 2.0, t, "c a r - e d c    V 4 . 4    屏仓草案（裸 FPC 屏 + 3D 打印压框）    仅评审",',
    'pg.text(FX - 2.0, t, "c a r - e d c    V 4 . 5    屏仓草案（裸 FPC 屏 + 0.9 压框 + 压缩泡棉）    仅评审",')
sub('"面板 36.28×19.36×1.56（玻璃底 z19.40、顶 z20.96，屏下净高 1.40）；屏腔 36.4×19.5；"',
    '"面板 36.28×19.36×1.56（玻璃底 z19.40、顶 z20.96，屏下净高 1.40）；屏腔 36.6×19.7；"')
sub('("1", "窗口 34.6×18.6 R1；窗框 1.04（z20.96-22.0），背面 0.5 泡棉槽"),',
    '("1", "窗口 34.6×18.6 R1；窗框 1.04（z20.96-22.0），背面 0.2 遮光让位"),')
sub('("3", "3D 打印压框 36.4×19.5×1.2；开口 33×16；正面 0.5 泡棉槽"),',
    '("3", "3D 打印压框 36.6×19.7×0.9；开口 33×16；正面 0.3 泡棉槽 + 0.3 压缩泡棉"),')
sub('"压框 36.4×19.5×1.2（z18.2-19.4）",', '"压框 36.6×19.7×0.9（z18.2-19.1）",')
sub('"开口 33×16；泡棉槽 0.5（z18.9-19.4）",', '"开口 33×16；泡棉槽 0.3（z18.8-19.1）+ 0.3 压缩泡棉（19.1-19.4）",')
sub('"v3.3e 有效；本页 v4.4 草案，不打印不下单",', '"v3.3e 有效；本页 v4.5 草案，不打印不下单",')
sub('pg.text(nx, ny, "注意（v4.4 草案；v3.3e 为有效交付）", size=5.0, col=C_TXT)',
    'pg.text(nx, ny, "注意（v4.5 草案；v3.3e 为有效交付）", size=5.0, col=C_TXT)')
sub('"2. 压框正面 0.5 泡棉槽，装入泡棉后与 z19.40 齐平。"',
    '"2. 压框正面 0.3 泡棉槽；贴 0.3 压缩泡棉（装入后顶面 19.40 与屏背齐平）。"')
sub('"5. 若折弯困难：窗框 1.04 → 0.9（净空 1.54），复核强度/泡棉槽。"',
    '"5. 若折弯困难：窗框 1.04 → 0.9（净空 1.54），复核强度与 0.2 让位。"')

# CAR_W / CAR_H helper constants (top view uses them now)
sub("PAN_W, PAN_H, PAN_T = 36.28, 19.36, 1.56",
    "PAN_W, PAN_H, PAN_T = 36.28, 19.36, 1.56\nCAR_W, CAR_H = 36.6, 19.7")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
