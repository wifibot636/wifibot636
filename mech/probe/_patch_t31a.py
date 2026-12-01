import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "make_template_v3_1.py")
s = io.open(p, encoding="utf-8").read()
pairs = [
    ('"2  长柄微动 x2（油门左/刹车右）本体 12.8x5.8x7.3 + 打印长柄 ~10"',
     '"2  长柄微动 x2（油门左/刹车右）本体 12.8x5.8x7.3 + 柄 ~10"'),
    ('"4  SIQ-02FVS3-360 拨盘 Ø14.5 平贴：盘下 z12.4-16.4，右壁槽 y2.45-17.55"',
     '"4  拨盘 Ø14.5 平贴 z12.4-16.4，右壁槽 y2.45-17.55"'),
    ('"5  RGB 导光窗 3xØ1.8 @x4 / y19,21,23（内凹 0.6）"',
     '"5  RGB 导光窗 3xØ1.8 @x4（y19/21/23，内凹 0.6）"'),
    ('"6  SWD pogo 后盖窗 5xØ1.8 @x5.2 / y14.92-25.08（内凹 0.5）"',
     '"6  SWD pogo 窗 5xØ1.8 @x5.2（内凹 0.5）"'),
]
for old, new in pairs:
    assert old in s, old[:40]
    s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
