# -*- coding: utf-8 -*-
"""derive_tpl_v33g.py - make_template_v3_3g.py from make_template_v3_3e.py.

Changes for v3.3g (Lead m03035):
  * J1 = non-sunk USB-C C9900000202 -> opening 9.8(y) x 3.8(z) at
    case y2.9..12.7 / z17.7..21.5 (old 9.0x3.5 opening gone)
  * SW1 opening stays at the approved y11.6..17.6 / z17.8..21.3
  * the two openings overlap in y 11.6..12.7 -> they merge into one cut
  * slider cap is deferred to v3.3h (knob data pending)

Text replacements are scoped to the draw_text() function so the DXF
annotation lines are not touched.
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "make_template_v3_3e.py")
dst = os.path.join(HERE, "make_template_v3_3g.py")
lines = io.open(src, encoding="utf-8").read().split("\n")

# function span of draw_text
i0 = next(i for i, ln in enumerate(lines) if ln.startswith("def draw_text("))
i1 = next(i for i in range(i0 + 1, len(lines)) if lines[i].startswith("def "))
print("draw_text spans", i0 + 1, i1)

TITLE = '            "c a r - e d c    V 3 . 3 g 左盘竖踏（J1 换非沉板 · USB-C 开口重切）"'
TITLE2 = '            "    1 : 1 顶视模板", size=9.8, col=C_TXT)'
PRINT2 = '            "壳体沿用 v3.2-A（仅左壁 USB-C 开口重切）；本页核对左盘 + 竖踏 + 两个左壁开口。", size=5.0, col=C_TXT)'
HDR1 = '            "盘心 (18.25,8.7)，盘缘 x11.0-25.5；J1 换非沉板 USB-C（本体 x0.98-9.42 / y3.17-12.43，前脸 x0.93）；"'
HDR2 = '            "左壁开口：USB-C 9.8×3.8 @ y2.9-12.7 / z17.7-21.5 + SW1 6.0×3.5 @ y11.6-17.6 / z17.8-21.3（两孔在 y11.6-12.7 合并）。",'
ITEM9 = '        ("9", "左壁 USB-C 开口（v3.3g）：9.8(y)x3.8(z) @ y2.9-12.7 / z17.7-21.5；SW1 开口 6.0x3.5 @ y11.6-17.6（两孔合并）"),'
ITEM10 = '        ("10", "滑块帽（v3.3h）：待 MSK12C02 拨柄实测后出图；本页仅评审"),'
ROW_USBC = '        "左壁 USB-C 开口：9.8(y)x3.8(z) @ y2.9-12.7 / z17.7-21.5；距本体 y 各 0.27、z 下 0.30 / 上 0.00",'
ROW_SW1 = '        "左壁开关开口：6.0(y)x3.5(z) @ y11.6-17.6 / z17.8-21.3；与 USB-C 开口 y 向重叠 1.1 → 合并为连续开口",'
NOTE1 = '        "1. 本页为 v3.3g 评审：J1 换非沉板 USB-C（C9900000202），壳体仅重切左壁 USB-C 开口；SW1 开口按批准值 y11.6-17.6。",'
NOTE2 = '        "2. USB-C 开口 9.8(y)x3.8(z) @ y2.9-12.7 / z17.7-21.5；甲板区立面只到 z19.5，实际开口 17.7-19.5，其上方为开敞甲板（无残壁）。",'
NOTE8 = '        "8. 壳体（前/后壳）除左壁两个开口外与 v3.2-A 几何相同；两件 STL 水密复核通过。",'
NOTE9 = '        "9. 滑块帽（v3.3h）等 MSK12C02 拨柄实测后出；本页仅评审，不打印壳体、不下单。",'

swapped_hdr = 0
swapped_row = 0
out = []
for i, ln in enumerate(lines):
    # global replacements -----------------------------------------------------
    ln = ln.replace('USBC = (9.0, 3.5, 6.5)', 'USBC = (9.8, 3.8, 7.8)')
    ln = ln.replace('PWR = (13.0, 6.0, 14.0)', 'PWR = (6.0, 3.5, 14.6)')
    ln = ln.replace('top_template_1to1_v3_3e', 'top_template_1to1_v3_3g')
    ln = ln.replace('V3.3b', 'V3.3g')
    # text block scoped to draw_text ----------------------------------------
    if i0 <= i < i1:
        st = ln.strip()
        if '"c a r - e d c    V 3 . 3 e' in ln:
            ln = TITLE
        elif st.startswith('"1 : 1 ') and 'size=9.8' in ln:
            ln = TITLE2
        elif 'v3.2-A' in ln and 'size=5.0' in ln:
            ln = PRINT2
        elif '18.25,8.7' in ln and 'J1' in ln and swapped_hdr == 0:
            ln = HDR1
            swapped_hdr = 1
        elif '6.0×3.5' in ln and 'y12.2-18.2' in ln and swapped_hdr == 1:
            ln = HDR2
            swapped_hdr = 2
        elif st.startswith('("9",'):
            ln = ITEM9
        elif st.startswith('("10",'):
            ln = ITEM10
        elif 'y12.2-18.2 / z17.8-21.3' in ln and swapped_row == 0:
            ln = ROW_USBC
            swapped_row = 1
        elif 'y12.2-18.2 / z17.8-21.3' in ln:
            ln = ROW_SW1
        elif st.startswith('"1.') and 'v3.3e' in ln:
            ln = NOTE1
        elif st.startswith('"2.') and 'y12.2-18.2' in ln:
            ln = NOTE2
        elif st.startswith('"8.') and 'v3.2-A' in ln:
            ln = NOTE8
        elif st.startswith('"9.') and '不打印' in ln:
            ln = NOTE9
    out.append(ln)

io.open(dst, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("wrote", dst, "hdr", swapped_hdr, "row", swapped_row)
