import io, sys
src = r'E:\6_harness\car-edc\hw\_probe\gen_layout03g.py'
s = io.open(src, encoding='utf-8').read()

def rep(old, new):
    global s
    if old not in s:
        print('MISS:', old[:80]); sys.exit(1)
    s = s.replace(old, new, 1)

# 1) SW1 note
rep('"SW1": "\u7535\u6e90\u62e8\u52a8\u5f00\u5173\uff0c\u8d34\u677f\u5de6\u8fb9\u7f18\uff0c\u62e8\u67c4\u671d -x\uff1b\u987b\u6362 1A \u989d\u5b9a\u578b\u53f7",',
    '"SW1": "**v0.3g-rev3 \u6362\u578b**\uff1aMSK12C02/C431540\uff08\u5367\u8d34 SPDT, H1.4, 50mA\uff0c\u53ea\u8d70\u6805\u6781 47\u00b5A\uff09+ Q2 AO3401A \u627f\u62c5 1A\uff1b\u672c\u4f53 x case2.50..8.08 / y11.14..19.20\uff1brot90 \u4f7f\u6ed1\u52a8\u65b9\u5411\u6cbf y\uff1b\u62e8\u67c4\u4e2d\u5fc3\u7ea6 case(5.3,15.2)",')
# 2) SW1 device + Q2/R20
rep('"SW1": ("SS12D00G3_C50377147", -27.5, -6.0, "E", 270, SW_NOTES["SW1"]),',
    '"SW1": ("MSK12C02", -25.58, -4.80, "F", 90, SW_NOTES["SW1"]),\n    "Q2": ("AO3401A_P", -13.0, 8.0, "F", 0, "P-MOS \u9ad8\u4fa7\u5f00\u5173\uff1aS=VSYS/D=SYS/G=GATE\uff08SOT-23\uff0c\u9ad8~1.1mm\uff09\uff1bR20=100k \u4e0a\u62c9 VSYS \u9ed8\u8ba4\u5173\uff0cSW1 \u628a G \u62c9\u4f4e\u5f00"),\n    "R20": ("0402WGF1003TCE", -13.0, 5.5, "F", 0, "100k 0402 \u6805\u6781\u4e0a\u62c9\uff08VSYS\u2192GATE\uff09"),')
# 3) SIZE
rep('"USB-TYPE_C16P\u6c89": (11.6, 8.3), "SS12D00G3_C50377147": (8.8, 3.8), "TH2.54_8P_0.6": (21.0, 2.8),',
    '"USB-TYPE_C16P\u6c89": (11.6, 8.3), "MSK12C02": (8.07, 5.58), "AO3401A_P": (3.3, 3.3), "TH2.54_8P_0.6": (21.0, 2.8),')
# 4) BODY_OFF
rep('"J1": (5.81, 0.0), "SW1": (4.4, 0.0),', '"J1": (5.81, 0.0), "MSK12C02": (-0.03, -0.87),')
# 5) DRAW_OFF
rep('DRAW_OFF = {"J1": (2.28, 0.0), "SW1": (2.0, 0.0)}', 'DRAW_OFF = {"J1": (2.28, 0.0)}')
# 6) checks
rep('("J1", "USB-C J1"), ("SW1", "Power switch SW1"),', '("J1", "USB-C J1"),')
# 7) struct rows appended
idx = s.index('("--", "SW8 BODY bbox (rot90, true body)"')
end = s.index('\n    ]', idx)
add = ('\n    ("--", "SW1 supersede (v0.3g-rev3)", -25.58, -4.80, "F", "\u65e7\u4ef6 SS12D00G3(0.5A,H7.2) \u4e0e C319013(H6.4) \u5747\u88c5\u4e0d\u8fdb 4mm \u51c0\u7a7a\uff1bv0.3g-rev3 \u6539\u4e3a **MSK12C02 \u4f4e\u77ee\u5f00\u5173(H1.4) + Q2 AO3401A \u9ad8\u4fa7\u5f00\u5173**\uff1b\u65e7\u884c\u91cc \'SW1 x<=10.5 / SS12D00G3\' \u5305\u7edc**\u4f5c\u5e9f**\uff0c\u6309\u65b0\u4ef6\u672c\u4f53 x<=8.08 / y11.14..19.20 \u770b"),\n'
       '    ("--", "SW1\' LEFT-WALL opening (provisional)", 5.30, 0.00, "F", "\u62e8\u67c4\u4e2d\u5fc3\u7ea6 case(5.3,15.2)\u3001\u6ed1\u52a8\u6cbf y\u3001\u884c\u7a0b\u6309 ~2.0mm \u4f30\uff08\u5e93\u53c2\u6570\u672a\u7ed9\uff0c\u9700\u5b9e\u7269/datasheet \u6838\uff09\uff1b\u5de6\u58c1\u5f00\u53e3\u6682\u5b9a **6.0(y) x 3.5(z) @ case y12.2..18.2 / z17.8..21.3**\uff1b\u6253\u5370\u6ed1\u5757\u5e3d\u5efa\u8bae 5x3x2.5\uff08\u6263\u5728\u62e8\u67c4\u4e0a\u5411 -x \u5ef6\u4f38\u81f3\u58c1\u9762\u3001\u7a7f\u51fa 1mm\uff0c\u5e3d\u9876 z<=22\uff09\uff1b\u5f00\u53e3/\u5e3d\u5c3a\u5bf8\u5f85 mech \u6309\u5b9e\u7269\u4ef6\u590d\u6838"),\n'
       '    ("--", "Q2/R20 (new parts)", -13.00, 8.00, "F", "Q2 AO3401A SOT-23 \u7f6e\u4f4d board(-13,8)=case(17,12)\u3001\u9ad8~1.1mm\uff1bR20 100k 0402 board(-13,5.5)\uff1b\u5747\u5728\u5c4f\u6a21\u5757\u6295\u5f71(case x10..50/y16.25..38.25)\u4e4b\u5916\u3001\u4e0d\u9876\u524d\u58f3\uff1bGATE \u7f51\u7edc SW1:2-Q2:G-R20:1"),')
s = s[:end] + add + s[end:]
# 8) caption
rep('"V3 PCB layout v0.3g (mech v3.3b)', '"V3 PCB layout v0.3g-rev3 (mech v3.3b)')
# 9) docstring header
rep('"""v0.3g V3 \u677f\u6700\u7ec8\u7f6e\u4f4d\u5019\u9009', '"""v0.3g-rev3 V3 \u677f\u7f6e\u4f4d\uff08Lead m02289\uff1aSW1 \u6362 MSK12C02 \u4f4e\u77ee\u5f00\u5173 + Q2 AO3401A + R20\uff09\uff1b\u539f v0.3g')

io.open(src, 'w', encoding='utf-8', newline='').write(s)
print('patched', len(s))
