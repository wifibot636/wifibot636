# -*- coding: utf-8 -*-
import io, re, os
src = open("gen_layout03b.py", encoding="utf-8").read()
s = src

# 1) rename outputs & labels
s = s.replace("v0.3b", "v0.3c")
s = s.replace("BOARD_A", "BOARD")

# 2) plain board outline (no notch)
old = """    nx = BX + NOTCH_X                        # 56.0 case
    ny0, ny1 = BY + NOTCH_Y0, BY + NOTCH_Y1  # 2.5 .. 17.5 case
    pts = []
    # bottom-left corner -> bottom edge (towards notch bottom at x=56, R0.6 inner fillet)
    pts += arc_pts(x0 + R_CORNER, y0 + R_CORNER, R_CORNER, 180, 270)
    pts.append((nx - NOTCH_R, y0))
    pts += arc_pts(nx - NOTCH_R, y0 + NOTCH_R, NOTCH_R, 270, 360)
    # notch wall up
    pts.append((nx, ny1 - NOTCH_R))
    pts += arc_pts(nx + NOTCH_R, ny1 - NOTCH_R, NOTCH_R, 180, 90)
    pts.append((x1, ny1))
    # right edge up to top-right corner
    pts.append((x1, y1 - R_CORNER)); pts += arc_pts(x1 - R_CORNER, y1 - R_CORNER, R_CORNER, 0, 90)
    pts.append((x0 + R_CORNER, y1)); pts += arc_pts(x0 + R_CORNER, y1 - R_CORNER, R_CORNER, 90, 180)
    pts.append((x0, y0 + R_CORNER))"""
new = """    # v0.3c: plain 55x35 rounded rect R2 (no wheel notch; encoder = flat dial, axis \u22a5 board)
    pts = []
    pts += arc_pts(x0 + R_CORNER, y0 + R_CORNER, R_CORNER, 180, 270)
    pts.append((x1 - R_CORNER, y0))
    pts += arc_pts(x1 - R_CORNER, y0 + R_CORNER, R_CORNER, 270, 360)
    pts.append((x1, y1 - R_CORNER))
    pts += arc_pts(x1 - R_CORNER, y1 - R_CORNER, R_CORNER, 0, 90)
    pts.append((x0 + R_CORNER, y1))
    pts += arc_pts(x0 + R_CORNER, y1 - R_CORNER, R_CORNER, 90, 180)
    pts.append((x0, y0 + R_CORNER))"""
assert old in s
s = s.replace(old, new)

# 3) RGB into deck opening (visible from front through open deck)
s = s.replace('\u0022D3\u0022: (\u0022KT-0603R\u0022, -26.0, 1.0, \u0022F\u0022, 90, \u0022RGB-R\uff08\u7ed3\u6784\u672a\u5f00\u5bfc\u5149\u5b54\uff0c\u5f85 mech \u786e\u8ba4\uff09\u0022),',
              '\u0022D3\u0022: (\u0022KT-0603R\u0022, -24.0, -9.5, \u0022F\u0022, 0, \u0022RGB-R \u6b63\u9762\uff0c\u79fb\u5165\u7532\u677f\u5f00\u53e3\u533a\uff08board y-17.5..-3.5\uff09\u900f\u51fa\u53ef\u89c1\uff1bv0.3c\u7ed3\u8bba\uff09\u0022),')
s = s.replace('\u0022D4\u0022: (\u0022KT-0805G\u0022, -26.0, -1.0, \u0022F\u0022, 90, \u0022RGB-G\uff08\u5f85 mech \u786e\u8ba4\u5bfc\u5149\uff09\u0022),',
              '\u0022D4\u0022: (\u0022KT-0805G\u0022, -24.0, -12.0, \u0022F\u0022, 0, \u0022RGB-G \u6b63\u9762\uff0c\u7532\u677f\u5f00\u53e3\u533a\u53ef\u89c1\uff08v0.3c\uff09\u0022),')
s = s.replace('\u0022D5\u0022: (\u0022KT-0603B\u0022, -26.0, 3.0, \u0022F\u0022, 90, \u0022RGB-B\uff08\u5f85 mech \u786e\u8ba4\u5bfc\u5149\uff09\u0022),',
              '\u0022D5\u0022: (\u0022KT-0603B\u0022, -24.0, -14.5, \u0022F\u0022, 0, \u0022RGB-B \u6b63\u9762\uff0c\u7532\u677f\u5f00\u53e3\u533a\u53ef\u89c1\uff08v0.3c\uff09\u0022),')

# 4) notes for connectors
s = s.replace('"J2": "\u7535\u6c60\u8fde\u63a5\uff08JST1.25 \u5367\u8d34/\u710a\u7ebf\u76d8\uff09\uff0c\u677f\u80cc\u9762\u7535\u6c60\u4e0a\u7f18\u5916",',
              '"J2": "\u7535\u6c60\u8fde\u63a5\uff1av0.3c \u6539\u4e3a **\u88f8\u710a\u7ebf\u76d8 2 \u4e2a**\uff081.5x1.5mm\uff0c\u95f4\u8ddd 2.5mm\uff0c\u9ad8~0.1mm\uff09\uff1b\u53bb\u6389 5.33mm \u9ad8 JST \u5ea7\uff08\u677f\u4e0b\u53ea\u6709 0.3mm\uff09",')
s = s.replace('"J6": ("XH2.54-2P \u76f4\u63d2", 21.5, 1.5, "F", 0, "DNP \u970d\u5c14\u6d4b\u8bd5\u710a\u76d8 PA4/PA5\uff08V1/V2 \u9884\u7559\uff09"),',
              '"J6": ("XH2.54-2P \u76f4\u63d2", 21.5, 1.5, "F", 0, "DNP \u970d\u5c14\u6d4b\u8bd5\u710a\u76d8 PA4/PA5\uff08V1/V2 \u9884\u7559\uff09\uff1b\u76f4\u63d2 7mm \u9ad8\u4f1a\u9876\u524d\u58f3\uff0cv0.4 \u6362 1.25 \u5367\u8d34/\u8d34\u7247\u710a\u76d8"),')
s = s.replace('"JP1": ("XH2.54-2P \u76f4\u63d2", 10.5, 3.0, "F", 0, "BOOT0 \u8df3\u7ebf"),',
              '"JP1": ("XH2.54-2P \u76f4\u63d2", 10.5, 3.0, "F", 0, "BOOT0 \u8df3\u7ebf\uff1b\u76f4\u63d2 7mm \u9ad8\u4f1a\u9876\u524d\u58f3\uff08z18\u219220.5\uff09\uff0cv0.4 \u6362 1.25 \u5367\u8d34/\u8d34\u7247\u710a\u76d8"),')
s = s.replace('"JP2": ("XH2.54-2P \u76f4\u63d2", 17.5, 3.0, "F", 0, "GAIN \u8df3\u7ebf\uff1a\u77ed\u63a5=12dB / \u60ac\u7a7a=9dB"),',
              '"JP2": ("XH2.54-2P \u76f4\u63d2", 17.5, 3.0, "F", 0, "GAIN \u8df3\u7ebf\uff1a\u77ed\u63a5=12dB / \u60ac\u7a7a=9dB\uff1b\u76f4\u63d2 7mm \u9ad8\uff0cv0.4 \u6362 1.25 \u5367\u8d34"),')

# 5) struct rows: plain board, dial center, encoder 2D
s = s.replace('("--", "STRUCT: BOARD outline BOARD", 0, 0, "-", "board 55x35 R2, right notch depth1.5 from board x=26.0 for board y -17.5..-2.5, inner R0.6"),',
              '("--", "STRUCT: BOARD outline PLAIN", 0, 0, "-", "v0.3c: board 55x35 R2, **no wheel notch** (encoder flat dial, axis z; rim exits through right side wall)"),')
s = s.replace('("--", "WHEEL AXIS", 30.00, -10.00, "-", "axis along +x, outside board edge (board x max +27.5)"),',
              '("--", "DIAL CENTER (z axis)", 25.75, -10.00, "-", "v0.3c \u5224\u5b9a\uff1a\u62e8\u76d8\u8f74 = z\uff08\u5782\u76f4\u677f\u9762\uff09\uff0c\u76d8 \u00d814.5x2.0\uff0c\u4e2d\u5fc3 case(55.75,10)\uff0c\u8f6e\u7f18\u7a7f\u53f3\u58c1\u9732\u51fa 3mm"),')
s = s.replace('("--", "ENCODER BODY keepout", 24.00, -10.00, "B", "printed envelope 14.75x14.70mm (measured from footprint), CONFLICT with battery x_max=+18 -> see CHANGELOG"),',
              '("--", "ENCODER BODY keepout", 24.00, -10.00, "B", "\u672c\u4f53 11.1x10\uff08datasheet \u5b89\u88c5\u9762\u79ef\uff09\uff0c\u5c01\u88c5\u5916\u8f6e\u5ed3 14.75x14.70 \u542b\u76d8\u00d814.5\uff1b\u4f53\u539a\uff08\u5782\u76f4\u677f\u9762\uff09\u603b\u9ad8 4.0mm"),')

# 6) coord-check risk block rewrite
s = s.replace('lines.append("- SW8 \u7f16\u7801\u5668\u5c01\u88c5\u5b9e\u6d4b\u672c\u4f53 **14.75 \u00d7 14.70 mm**\uff08mech \u5047\u8bbe 8\u00d712\uff09\uff1a\u672c\u4f53 x_min=case 46.6 \u4e0e\u7535\u6c60 x_max=48 \u5e72\u6d89\u7ea6 1.4mm\uff1b\u4e14\u8d8a\u8fc7 BOARD \u524d\u63d0 a/b\uff08d\u22648.5\uff09\u3002\u9700 mech \u51b3\u5b9a\uff1a\u7535\u6c60\u5de6\u79fb\uff08\u4e2d\u5fc3 26.5\u2192x_max 46.5\uff09\u6216\u7f16\u7801\u5668\u5916\u79fb/\u6362\u5c01\u88c5\u3002\\n")',
              'lines.append("- v0.3c \u677f\u6846\u6539\u666e\u901a 55x35 R2\uff08\u65e0\u7f3a\u53e3\uff09\u3002\u7f16\u7801\u5668 2D\uff1a\u8f74 z \u5e73\u8d34\u3001\u76d8 \u00d814.5x2.0\u3001\u603b\u9ad8 4.0mm\u3001\u672c\u4f53 11.1x10\u3001\u76d8\u4e2d\u5fc3\u76f8\u5bf9\u5c01\u88c5\u539f\u70b9 local(0,+2.46)\uff1b\u9700\u6309\u5b9e\u7269\u590d\u6838\u3002\\n")')
s = s.replace('lines.append("- RGB D3/D4/D5 \u653e\u677f\u6b63\u9762\u5de6\u8fb9\u7f18\uff0c**mech V3 \u7ed3\u6784\u672a\u5f00\u5bfc\u5149\u5b54**\uff0c\u9700\u786e\u8ba4\u3002\\n")',
              'lines.append("- RGB D3/D4/D5 \u5df2\u79fb\u5165\u7532\u677f\u5f00\u53e3\u533a\uff08board x-24\uff0cy -9.5/-12/-14.5\uff09\uff0c\u5f00\u53e3\u5904\u76f4\u63a5\u53ef\u89c1\uff1b\u82e5\u8981\u5bfc\u5149\u67f1\u8bf7 mech \u6309\u6b64\u5750\u6807\u5f00 \u00d82.5 \u5b54\u3002\\n")')
s = s.replace('lines.append("# v0.3c \u5750\u6807\u5bf9\u7167\uff08case / board / EDA\uff09\\n")',
              'lines.append("# v0.3c \u5750\u6807\u5bf9\u7167\uff08case / board / EDA\uff09\\n")')

# 7) legend / overlay notes
s = s.replace('"V3 PCB layout v0.3c  CASE 60x40 (outline) / BOARD 55x35 R2, BOARD notch 1.5x15 @ right"',
              '"V3 PCB layout v0.3c  CASE 60x40 / BOARD 55x35 R2 (plain, no notch) - flat-dial encoder"')
s = s.replace('"NOTE: mech DXF BOARD layer draws the wheel notch at case x~26 (should be 56) and its left edge as a diagonal -> trust mech CSV/README numbers (our blue outline)"',
              '"NOTE: v0.3c = plain 55x35 R2 (no notch). mech DXF BOARD layer still draws the old notch at case x~26 + diagonal left edge -> ignore its BOARD layer; trust CSV/README numbers"')

open("gen_layout03c.py", "w", encoding="utf-8", newline="\n").write(s)
print("written", len(s))
