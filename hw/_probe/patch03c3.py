# -*- coding: utf-8 -*-
p = "gen_layout03c.py"
s = open(p, encoding="utf-8").read()

# drop duplicate J5 line
dup = '    lines.append("- J5 SWD pogo \u80cc\u9762\u5de6\u6761\u5e26\uff1aboard x -27.6..-22.0\u3001**board y -6.6..+6.6**\uff085x2.54 \u6cbf y\uff09\uff0c\u7ed3\u6784\u9700 5\u00d7\u00d81.8 \u63a2\u9488\u5b54 + 1mm \u51f9\u53f0\uff08case x2.4..8\uff09\u3002\\n")\n'
assert dup in s
s = s.replace(dup, "")

# refresh J4 battery-projection numbers
old = '\u7535\u6c60\u6295\u5f71 (x \u221222..18, y \u221215..15)'
new = '\u7535\u6c60\u6295\u5f71 (case x7..47 / board \u221223..+17, y \u221215..+15)'
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
