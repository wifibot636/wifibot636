"""_patch_rv33b.py - derive render_v3_3b.py from render_v3_3.py (one-shot)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "render_v3_3.py")
DST = os.path.join(HERE, "render_v3_3b.py")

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

# iso labels
sub('''         "方向盘 SW8 移到左侧\\n盘 Ø14.5，盘心 (9.0,8.7)，盘顶 z22", (-42, -14)),''',
    '''         "方向盘 SW8 左侧（已避左壁连接器）\\n盘 Ø14.5，盘心 (18.25,8.7)，盘顶 z22",
         (-34, -16)),''')
sub('''         "刹车 SW10 (26,9) 内侧\\n本体转 90° 5.8x12.8，长柄朝 +y", (-34, -18)),''',
    '''         "刹车 SW10 (30,9) 内侧\\n本体转 90° 5.8x12.8，长柄朝 +y", (-30, -20)),''')
sub('''         "油门 SW9 (46,9) 最右\\n同转 90°，两心距 20.0", (10, -20)),''',
    '''         "油门 SW9 (50,9) 最右\\n同转 90°，两心距 20.0", (10, -20)),''')
sub('''         "点火 SW6 (36,12) H4.5 轻触（帽顶 z22.5）", (-12, 26)),''',
    '''         "点火 SW6 (36.5,12.5) H4.5 轻触（帽顶 z22.5）", (-14, 24)),''')
sub('''        ((MODE[0], MODE[1], 23.0), "模式 SW7 (53,5.5) H4.5 轻触", (14, 14)),''',
    '''        ((MODE[0], MODE[1], 23.0), "模式 SW7 (41.5,5.5) H4.5 轻触", (16, 12)),''')

# titles
sub('title="car-edc V3.3 (60x40x22, iso review) - dial LEFT, pedals vertical"',
    'title="car-edc V3.3b (60x40x22, iso review) - dial LEFT / clear of left-wall connectors"')
sub('title="car-edc V3.3 front view - reference only (NOT 1:1)"',
    'title="car-edc V3.3b front view - reference only (NOT 1:1)"')
sub('ax.set_title("car-edc V3.3 side section (y-z) - reference only, mm", fontsize=8.4,',
    'ax.set_title("car-edc V3.3b side section (y-z) - reference only, mm", fontsize=8.4,')

# front label
sub('"方向盘 SW8 盘心 (9.0,8.7)"', '"方向盘 SW8 盘心 (18.25,8.7)"')

# side view: ignition tact y range moves with its centre (12.5 +/- 2.55)
sub("    rect(9.45, 14.55, 18.0, 22.5, BLUE, \"--\", 0.7)         # ignition tact",
    "    rect(9.95, 15.05, 18.0, 22.5, BLUE, \"--\", 0.7)         # ignition tact")
# side view: left-wall connector body envelopes (x<=10.5) so the review shows
# what the dial was moved away from
sub('''    rect(2.95, 8.05, 18.0, 22.5, BLUE, "--", 0.7)          # mode tact''',
    '''    rect(2.95, 8.05, 18.0, 22.5, BLUE, "--", 0.7)          # mode tact
    rect(4.75, 8.25, 18.0, 21.5, "#7b1fa2", "-.", 0.8)     # J1 USB-C body x<=8.5
    rect(11.0, 17.0, 18.0, 23.0, "#7b1fa2", "-.", 0.8)     # SW1 power slide x<=10.5''')
sub('''    note((53.0, 20.0), "轻触 H4.5\\n帽顶 z22.5", (46.0, 30.0), BLUE)''',
    '''    note((41.5, 20.0), "轻触 H4.5\\n帽顶 z22.5", (40.0, 30.0), BLUE)
    note((7.5, 20.0), "左壁 J1/SW1 本体包络\\n(内伸至 x=8.5/10.5)", (14.0, 8.5), "#7b1fa2")''')

# file names (do this last, generic replacements)
sub("case_v3_3_back_shell.STL", "case_v3_3b_back_shell.STL")
sub("case_v3_3_front_shell.STL", "case_v3_3b_front_shell.STL")
sub("v3_3_components.npz", "v3_3b_components.npz")
sub("render_v3_3_iso.png", "render_v3_3b_iso.png")
sub("render_v3_3_front.png", "render_v3_3b_front.png")
sub("render_v3_3_side.png", "render_v3_3b_side.png")

for old, new in subs:
    assert old in s, "pattern not found: %r" % old[:70]
    s = s.replace(old, new)

s = s.replace("render_v3_3.py - review renders for V3.3",
              "render_v3_3b.py - review renders for V3.3b", 1)
s = s.replace("Uses the v3.3 shell STLs", "Uses the v3.3b shell STLs", 1)
s = s.replace("proxies saved by build_v3_3.py", "proxies saved by build_v3_3b.py", 1)
io.open(DST, "w", encoding="utf-8", newline="\n").write(s)
print("written", DST, len(s), "chars")
