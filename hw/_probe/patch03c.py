# -*- coding: utf-8 -*-
p = "gen_layout03c.py"
s = open(p, encoding="utf-8").read()

# SW8 note -> flat dial framing
old_sw8 = 'SIQ-02FVS3-360 \u62e8\u8f6e\u7f16\u7801\u5668\uff0c**\u677f\u80cc\u9762**\uff1b\u5c01\u88c5\u672c\u4f53 14.75\u00d714.70mm\uff08\u5b9e\u6d4b\u8d85\u51fa mech \u5047\u8bbe\uff0c\u89c1 CHANGELOG \u98ce\u9669\uff09'
new_sw8 = 'SIQ-02FVS3-360 \u7f16\u7801\u5668\uff0c\u677f\u80cc\u9762\uff1b**\u5e73\u8d34\u62e8\u76d8\uff08\u8f74 z\uff09**\uff1a\u76d8 \u00d814.5\u00d72.0\u3001\u5c01\u88c5\u603b\u9ad8 4.0mm\u3001\u672c\u4f53 11.1\u00d710\uff08datasheet \u98753\uff09\uff1b\u5c01\u88c5\u5916\u8f6e\u5ed3 14.75\u00d714.70 \u542b\u76d8\u6295\u5f71'
assert old_sw8 in s
s = s.replace(old_sw8, new_sw8)

# J2 risk line
old_j2 = 'lines.append("- J2 \u7535\u6c60\u5ea7\u5728 board (-12,+16.3)\uff1a\u672c\u4f53 5.3mm \u9ad8\u4f1a\u8d8a\u8fc7\u677f\u9876\u8fb9 1.4mm \u5e76\u538b\u5230\u7535\u6c60\u4e0a\u7f18\uff0c\u5efa\u8bae\u6539\u710a\u7ebf\u76d8\u6216\u7528\u66f4\u77ee\u8fde\u63a5\u5668\u3002\\n")'
new_j2 = 'lines.append("- J2 \u7535\u6c60\u63a5\u53e3 v0.3c \u6539\u88f8\u710a\u7ebf\u76d8\uff081.5x1.5mm x2\u3001\u95f4\u8ddd 2.5mm\u3001\u9ad8~0.1mm\uff09\uff0c\u4f4d\u7f6e board(-12,+16.5)\uff1b\u53bb\u6389 5.33mm \u9ad8 JST \u5ea7\uff08\u677f\u4e0b\u4ec5 0.3mm\uff09\uff1b\u539f\u7406\u56fe v0.4 \u540c\u6b65\u6362\u6599\u7b26\u53f7\u3002\\n")'
assert old_j2 in s
s = s.replace(old_j2, new_j2)

# J5 risk line -> add y range
old_j5 = 'lines.append("- J5 SWD pogo \u5728\u80cc\u9762\u5de6\u6761\u5e26 (board x -27.6..-22.0)\uff0c\u9700\u7ed3\u6784\u5728\u540e\u76d6/\u4fa7\u58c1\u7559\u63a2\u9488\u7a97\u53e3\u3002\\n")'
new_j5 = 'lines.append("- J5 SWD pogo \u80cc\u9762\u5de6\u6761\u5e26\uff1aboard x -27.6..-22.0\u3001**board y -6.6..+6.6**\uff085x2.54 \u6cbf y\uff09\uff0c\u7ed3\u6784\u9700 5\u00d7\u00d81.8 \u63a2\u9488\u5b54 + 1mm \u51f9\u53f0\uff08case x2.4..8\uff09\u3002\\n")'
assert old_j5 in s
s = s.replace(old_j5, new_j5)

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
