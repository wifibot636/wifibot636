import re

p = r"E:\6_harness\car-edc\hw\_probe\gen_layout03f.py"
s = open(p, encoding="utf-8").read()

def sub1(pat, new, flags=0):
    global s
    m = re.search(pat, s, flags | re.S)
    assert m, "MISSING pattern: " + pat[:70]
    s = s[:m.start()] + new + s[m.end():]

# docstring line 3
sub1(r"SW6/SW7 轻触换 4\.0mm 高（TS-1102S-6x6x4\.0-250 C48533243，6x6 P4\.50 LS9\.0）；",
     "SW6/SW7 轻触换 4.5mm 高（TS-1187A-B-I-B C2885114，5.1x5.1 P3.70 **同封装**，帽顶 z22.5）；")

# SW6 / SW7 device names + notes
sub1(r'"SW6": \("TS-1102S-6x6x4\.0-250", -6\.0, -7\.5, "F", 0, SW_NOTES\["SW6"\] \+ "；V3 换 4\.0mm 高款 C48533243（6x6 P4\.50 LS9\.0），v0\.4 换 symbol/footprint"\),',
     '"SW6": ("TS-1187A-B-I-B", -6.0, -7.5, "F", 0, SW_NOTES["SW6"] + "；V3 轻触 **4.5mm 高** TS-1187A-B-I-B（C2885114，5.1x5.1 P3.70 同封装，H4.5）→ 帽顶 z22.5，仅比盘顶 z22 高 0.5mm；封装/坐标不变（Lead m02004 已定）"),')
sub1(r'"SW7": \("TS-1102S-6x6x4\.0-250", 6\.0, -7\.5, "F", 0, SW_NOTES\["SW7"\] \+ "；V3 换 4\.0mm 高款 C48533243（6x6 P4\.50 LS9\.0），v0\.4 换 symbol/footprint"\),',
     '"SW7": ("TS-1187A-B-I-B", 6.0, -7.5, "F", 0, SW_NOTES["SW7"] + "；V3 轻触 **4.5mm 高** TS-1187A-B-I-B（C2885114，5.1x5.1 P3.70 同封装，H4.5）→ 帽顶 z22.5，仅比盘顶 z22 高 0.5mm；封装/坐标不变（Lead m02004 已定）"),')

# SIZE table
sub1(r'"TS-1187A-B-A-B": \(5\.35, 7\.0\), "TS-1102S-6x6x4\.0-250": \(6\.0, 6\.0\),',
     '"TS-1187A-B-A-B": (5.35, 7.0), "TS-1187A-B-I-B": (5.35, 7.0),')

# struct row
sub1(r'\("--", "TACT 4\.0mm selection \(V3 BOM\)".*?\),\n',
     '("--", "TACT 4.5mm same-footprint (V3 BOM)", 0.00, 0.00, "-", "SW6/SW7 轻触定 **TS-1187A-B-I-B（C2885114）**：5.1x5.1、H4.5、SMD、焊盘 P3.70 LS6.5（**与现 TS-1187A-B-A-B 同封装，封装/置位不动**）→ 帽顶 z18+4.5=22.5，仅比盘顶 z22 高 0.5mm，基本齐平；原 TS-1187A-B-A-B（C318884，H5.1）帽顶 23.1 高 1.1mm。Lead m02004 拍板否决 6x6 4.0mm 方案（换封装+BOM+结构孔不值得）。v0.4 只需替换料号并更新 BOM。"),\n')

# coord-check bullet
sub1(r'lines\.append\("- \*\*v0\.3f（V3 板最终置位候选，Lead m01919）\*\*.*?\\n"\)',
     'lines.append("- **v0.3f（V3 板最终置位候选，Lead m01919/m02004）**：删 SW2/SW3/SW12/SW13/J3 共 5 件；SW6/SW7 轻触定 **TS-1187A-B-I-B（C2885114，H4.5，5.1x5.1 P3.70 同封装）**→ 帽顶 z22.5，仅比盘顶 z22 高 0.5mm，封装/置位不动；其余（电池28/SW8正面rot180盘心51.0,8.7/SW10 34,5.9/普通55x35 R2）不变。\\n")')

sub1(r'lines\.append\("- 器件数变化：80 → \*\*75\*\*.*?\\n"\)',
     'lines.append("- 器件数变化：80 → **75**（删 5 件）；DNP 仅 SW11(MT-0-123)/J6(霍尔焊盘)；v0.4 BOM 仅需换轻触料号 TS-1187A-B-I-B + 删除五键件（封装不变）。\\n")')

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched gen_layout03f.py OK")
