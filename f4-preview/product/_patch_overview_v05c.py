# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_system_overview.py"
s = open(p, encoding="utf-8").read()

s = s.replace('''text(ex - 4, ey1 + 14, "拨轮编码器", 12, DIM, anchor="ma")
text(ex - 4, ey1 + 30, "V3 赛车版", 12, GRY, anchor="ma")''',
'''text(ex - 88, DY0 + 10, "拨轮编码器（V3）", 11, DIM, anchor="la")
d.line([(ex - 68, DY0 + 24), (ex - 2, ey0 + 8)], fill=(150, 156, 168), width=1)''')

open(p, "w", encoding="utf-8").write(s)
print("patched v05c")
