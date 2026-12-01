# -*- coding: utf-8 -*-
p = "gen_layout03c.py"
s = open(p, encoding="utf-8").read()

# 1) battery center case 28 -> 27  => board x -3
s = s.replace('BAT = (-2.0, 0.0, 40.0, 30.0)', 'BAT = (-3.0, 0.0, 40.0, 30.0)')
old_row = '("--", "BATTERY 903040 projection", -2.00, 0.00, "B", "40x30mm: board x -22..+18, y -15..+15, z6.6-16.1; no parts on back inside (gap to PCB 0.3mm)"),'
new_row = '("--", "BATTERY 903040 projection", -3.00, 0.00, "B", "v0.3c-final\uff1a\u7535\u6c60\u4e2d\u5fc3 case 27\uff08board x \u22123\uff09\u2192 board x \u221223..+17 / case x7..47\uff0cy \u221215..+15 / case y5..35\uff0cz6.6-16.1\uff1b\u80cc\u9762\u8be5\u6295\u5f71\u5185\u4e0d\u653e\u5668\u4ef6\uff0c\u76d8\u7f18 case 48.5 \u4e0e\u7535\u6c60 x_max 47 \u95f4\u9699 **1.5mm**"),'
assert old_row in s
s = s.replace(old_row, new_row)

# 2) extra struct row: dial rim clearance + J5 window (insert after encoder keepout row)
anchor = '("--", "ENCODER KEEPOUT back", 23.00, -10.00, "B", "board x 19.5..26.0, y -16..-4: encoder pads/tracks only"),'
add = anchor + '''
        ("--", "DIAL RIM x_min (ref)", 18.50, -10.00, "-", "\u76d8\u4e2d\u5fc3 board(25.75,-10)\u3001\u76d8 \u00d814.5 \u2192 \u76d8\u7f18 x_min board 18.50 = case 48.5\uff0c\u4e0e\u7535\u6c60 x_max board 17 / case 47 \u95f4\u9699 **1.5mm**\uff08v0.3c-final\uff09"),
        ("--", "J5 pogo window (mech v3.1)", -24.80, 0.00, "B", "pogo board x -27.6..-22.0 / y -6.6..+6.6\uff1b\u540e\u76d6\u63a2\u9488\u7a97\u53e3 case x2.4..8\u3001case y13.4..26.6\uff085\u00d7\u00d81.8 + 1mm \u51f9\u53f0\uff09"),'''
assert anchor in s
s = s.replace(anchor, add)

# 3) coord-check risk lines: battery clearance + SW8 pad mapping + J5 window
old_risk_bat = 'lines.append("- v0.3c \u677f\u6846\u6539\u666e\u901a 55x35 R2\uff08\u65e0\u7f3a\u53e3\uff09\u3002\u7f16\u7801\u5668 2D\uff1a\u8f74 z \u5e73\u8d34\u3001\u76d8 \u00d814.5x2.0\u3001\u603b\u9ad8 4.0mm\u3001\u672c\u4f53 11.1x10\u3001\u76d8\u4e2d\u5fc3\u76f8\u5bf9\u5c01\u88c5\u539f\u70b9 local(0,+2.46)\uff1b\u9700\u6309\u5b9e\u7269\u590d\u6838\u3002\\n")'
new_risk_bat = 'lines.append("- **v0.3c-final**\uff1a\u677f\u6846\u666e\u901a 55x35 R2\uff08\u65e0\u7f3a\u53e3\uff09\u3002\u7f16\u7801\u5668 2D\uff1a\u8f74 z \u5e73\u8d34\u3001\u76d8 \u00d814.5x2.0\u3001\u603b\u9ad8 4.0mm\u3001\u672c\u4f53 11.1x10\uff08datasheet \u98753\uff09\u3001\u76d8\u4e2d\u5fc3 local(0,+2.46)\u3002\\n")\nlines.append("- \u7535\u6c60\u4e2d\u5fc3\u7531 case 28 \u6539\u4e3a **27**\uff08x7..47 / board \u221223..+17\uff09\uff1b\u76d8\u7f18 case 48.5 \u4e0e\u7535\u6c60 x_max 47 \u95f4\u9699 **1.5mm**\uff1b\u8fd9\u4e2a\u6539\u52a8\u540c\u65f6\u6d88\u9664\u4e86\u300c\u672c\u4f53 11.1 \u6216 10 \u6cbf x\u300d\u7684 0.6mm \u4e0d\u786e\u5b9a\u6027\u3002\\n")\nlines.append("- SW8 \u5c01\u88c5\u710a\u76d8\u5bf9\u5e94\uff1a**10 \u4e2a\u710a\u76d8 = 4 \u4fe1\u53f7\uff08A/S/C/B\uff0c\u5e95\u8fb9\u6392\u5217\uff09+ 6 \u673a\u68b0\u811a\uff081/2/3/4/5/6\uff09**\uff0c\u4e0e datasheet \u98753 land pattern\uff084-1.2/4-1.3/2-1.2/2-0.85\uff09\u4e00\u81f4\uff1b\u539f\u7406\u56fe\u53ea\u7528 A/S/C/B\uff0c\u673a\u68b0\u811a\u672a\u63a5\uff08\u5fc5\u8981\u65f6 v0.4 \u53ef\u5e76\u5165 GND \u505a\u5c4f\u853d\uff0c\u9700\u8bc4\u4f30\uff09\u3002\\n")\nlines.append("- J5 pogo\uff1aboard x \u221227.6..\u221222.0\u3001y \u22126.6..+6.6\uff1b\u7ed3\u6784\u7a97\u53e3 case x2.4..8\u3001**case y13.4..26.6**\uff085\u00d7\u00d81.8 + 1mm \u51f9\u53f0\uff09\u3002\\n")'
assert old_risk_bat in s
s = s.replace(old_risk_bat, new_risk_bat)

# 4) header/legend mark final
s = s.replace('"V3 PCB layout v0.3c  CASE 60x40 / BOARD 55x35 R2 (plain, no notch) - flat-dial encoder"',
              '"V3 PCB layout v0.3c-FINAL  CASE 60x40 / BOARD 55x35 R2 (plain, no notch) - flat-dial encoder, battery case x7..47"')
s = s.replace('lines.append("# v0.3c \u5750\u6807\u5bf9\u7167\uff08case / board / EDA\uff09\\n")',
              'lines.append("# v0.3c-final \u5750\u6807\u5bf9\u7167\uff08case / board / EDA\uff09\\n")')

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched final")
