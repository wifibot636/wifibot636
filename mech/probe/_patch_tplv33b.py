"""_patch_tplv33b.py - derive make_template_v3_3b.py from make_template_v3_3.py.

One-shot source-to-source patch (run once, then this file can stay as a record).
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "make_template_v3_3.py")
DST = os.path.join(HERE, "make_template_v3_3b.py")

s = io.open(SRC, encoding="utf-8").read()
subs = []


def sub(old, new):
    subs.append((old, new))


sub("DIAL_CX, DIAL_CY, DIAL_R = 9.0, 8.7, 7.25",
    "DIAL_CX, DIAL_CY, DIAL_R = 18.25, 8.7, 7.25")
sub("BRAKE = (26.0, 9.0)", "BRAKE = (30.0, 9.0)")
sub("THROTTLE = (46.0, 9.0)", "THROTTLE = (50.0, 9.0)")
sub("IGNITION = (36.0, 12.0)", "IGNITION = (36.5, 12.5)")
sub("MODE = (53.0, 5.5)", "MODE = (41.5, 5.5)")
sub('"9.0 盘心"', '"18.25 盘心"')

# short feature names: v3.3 put them in the gap between dial and body; v3.3b has
# no such gap, so put them below the bodies / in free rows.
sub('''    pg.text(fx(16.6), fy(10.2), "刹车", size=3.0, col=C_HOLE)
    pg.text(fx(49.3), fy(10.2), "油门", size=3.0, col=C_HOLE)
    pg.text(fx(34.9), fy(6.4), "点火", size=3.0, col=C_HOLE)
    pg.text(fx(50.0), fy(1.5), "模式", size=3.0, col=C_HOLE)''',
    '''    pg.text(fx(30.0), fy(1.6), "刹车", size=2.8, col=C_HOLE, ha="center")
    pg.text(fx(50.0), fy(1.6), "油门", size=2.8, col=C_HOLE, ha="center")
    pg.text(fx(36.5), fy(9.0), "点火", size=2.8, col=C_HOLE, ha="center")
    pg.text(fx(41.5), fy(1.6), "模式", size=2.8, col=C_HOLE, ha="center")''')

sub('''            "c a r - e d c    V 3 . 3 左盘竖踏候选（仅评审 · 不打印壳体）"
            "    1 : 1 顶视模板", size=9.8, col=C_TXT)''',
    '''            "c a r - e d c    V 3 . 3 b 左盘竖踏（已避左壁连接器 · 仅评审）"
            "    1 : 1 顶视模板", size=9.8, col=C_TXT)''')

sub('''            "盘心 (9.0,8.7)，盘缘 x1.75-16.25；两长柄微动转 90°（本体 5.8x12.8，心 y=9.0），"
            "打印长柄朝 +y（朝屏幕）；刹车在内 x26、油门在外 x46。", size=4.8, col=C_DIM)''',
    '''            "盘心 (18.25,8.7)，盘缘 x11.0-25.5；避左壁 USB-C/开关本体（x≤10.5）净 0.5；"
            "两柄转 90°、心 y9.0、朝 +y；刹车 x30、油门 x50。", size=4.8, col=C_DIM)''')

sub('''        ("2", "方向盘 SW8：盘 Ø14.5，盘心 (9.0,8.7) 在左侧，盘顶 z22"),
        ("3", "刹车 SW10 @(26.0,9.0)：本体转 90° = 5.8x12.8，内侧"),
        ("4", "油门 SW9 @(46.0,9.0)：同转 90°，最右；两心距 x 20.0"),
        ("5", "点火 SW6 @(36.0,12.0)：H4.5 轻触，帽顶 z22.5"),
        ("6", "模式 SW7 @(53.0,5.5)：H4.5 轻触，靠右下"),''',
    '''        ("2", "方向盘 SW8：盘 Ø14.5，盘心 (18.25,8.7)；盘缘 x11.0-25.5，距屏框 0.55"),
        ("3", "刹车 SW10 @(30.0,9.0)：本体转 90° = 5.8x12.8，内侧；距盘缘 1.6"),
        ("4", "油门 SW9 @(50.0,9.0)：同转 90°，最右；两心距 x 20.0"),
        ("5", "点火 SW6 @(36.5,12.5)：H4.5 轻触，帽顶 z22.5"),
        ("6", "模式 SW7 @(41.5,5.5)：H4.5 轻触，靠中下"),''')

sub('''        "盘：盘缘 x1.75-16.25 / y1.45-15.95；距左壁内面 0.25、距屏框下沿 0.55",
        "盘 0.3 keepout：本体距 keepout 6.55（远）；盘底 z20 高于底条顶 z19.5",
        "微动本体 bbox：刹车 x23.1-28.9、油门 x43.1-48.9，y 均 2.6-15.4（在 PCB 上）",
        "长柄扫掠：x±2.5、y8.5-15.4；柄尖距屏框下沿 1.6（≥1.5 要求）",
        "轻触：点火距刹车/油门本体均 4.55、距柄扫掠 4.95",
        "轻触：模式距油门本体 1.55、距右壁内面 2.95、距底内壁 1.45",''',
    '''        "盘：盘缘 x11.0-25.5 / y1.45-15.95；距屏框下沿 0.55；距左壁连接器净 0.5",
        "编码器本体 x12.7-23.8 / y3.7-13.7；距 J1 包络 4.2、距 SW1 包络 2.2",
        "微动本体 bbox：刹车 x27.1-32.9、油门 x47.1-52.9，y 均 2.6-15.4（在 PCB 上）",
        "长柄扫掠：x±2.5、y8.5-15.4；柄尖距屏框下沿 1.6（≥1.5 要求）",
        "轻触：点火距刹车本体 1.05、距刹车柄扫掠 1.45；距油门本体 8.05",
        "轻触：模式距油门本体 3.05、距右壁内面 14.45、距底内壁 1.45；两轻触间距 1.9",''')

sub('''        "1. 本页为 v3.3 单一布局：拨轮镜像到左侧 + 两长柄微动转 90°、柄朝上。",
        "2. 壳体（前壳/后壳）与 v3.2-A 完全相同，STL 已重新导出并复核水密。",
        "3. 踏板本体心 y=9.0 使本体落在 PCB 上（y≥2.5），柄尖离屏框下沿 1.6。",
        "4. 长柄为打印件：柄长/支点/行程（2-3mm）需实物确认后再定最终板位。",
        "5. 用户确认后：出正式 1:1 模板 + 该布局 STL/STEP + README 更新 + 下单包。",''',
    '''        "1. 本页为 v3.3b：拨轮左移后仍避开左壁连接器本体（净 0.5）。",
        "2. 壳体（前壳/后壳）与 v3.2-A 完全相同，STL 已重新导出并复核水密。",
        "3. 盘心 x 由 v3.3 的 9.0 移到 18.25：盘缘须离 SW1 本体 x10.5 至少 0.5。",
        "4. 踏板本体心 y=9.0 使本体落在 PCB 上（y≥2.5），柄尖离屏框下沿 1.6。",
        "5. 长柄为打印件：柄长/支点/行程（2-3mm）需实物确认后再定最终板位。",''')

sub('"car-edc V3.3 LEFT DIAL + VERTICAL PEDALS - case frame mm, "',
    '"car-edc V3.3b LEFT DIAL (clears left-wall connectors) + VERTICAL PEDALS - "')
sub('"dial centre case (9.0,8.7) D14.5 z20-22; brake (26,9) throttle (46,9) "',
    '"dial centre (18.25,8.7) D14.5 z20-22; brake (30,9) throttle (50,9) "')
sub('"body 5.8x12.8 lever +y 9.0->14.9; ignition (36,12) mode (53,5.5) H4.5"',
    '"body 5.8x12.8 lever +y 9.0->14.9; ignition (36.5,12.5) mode (41.5,5.5) H4.5"')

sub('''    pdf = os.path.join(EXP, "top_template_1to1_v3_3.pdf")
    png = os.path.join(PROBE, "top_template_1to1_v3_3.png")
    dxf = os.path.join(EXP, "top_template_1to1_v3_3.dxf")''',
    '''    pdf = os.path.join(EXP, "top_template_1to1_v3_3b.pdf")
    png = os.path.join(PROBE, "top_template_1to1_v3_3b.png")
    dxf = os.path.join(EXP, "top_template_1to1_v3_3b.dxf")''')

for old, new in subs:
    assert old in s, "pattern not found: %r" % old[:60]
    s = s.replace(old, new, 1)

s = s.replace("make_template_v3_3.py - car-edc V3.3",
              "make_template_v3_3b.py - car-edc V3.3b", 1)
io.open(DST, "w", encoding="utf-8", newline="\n").write(s)
print("written", DST, len(s), "chars")
