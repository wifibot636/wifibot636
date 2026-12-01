import io, sys
p = r'E:\6_harness\car-edc\hw\_probe\gen_layout03g.py'
s = io.open(p, encoding='utf-8').read()

def rep(a, b):
    global s
    if a not in s:
        print('MISS', a[:70]); sys.exit(1)
    s = s.replace(a, b, 1)

rep('"Q2": ("AO3401A_P", -13.0, 8.0, "F", 0,', '"Q2": ("AO3401A_P", -24.0, 8.0, "F", 0,')
rep('"R20": ("0402WGF1003TCE", -13.0, 5.5, "F", 0,', '"R20": ("0402WGF1003TCE", -21.5, 10.0, "F", 0,')
rep('Q2 AO3401A SOT-23 \u7f6e\u4f4d board(-13,8)=case(17,12)',
    'Q2 AO3401A SOT-23 \u7f6e\u4f4d board(-24,8)=case(6,28)\uff08\u5c4f\u6a21\u5757\u6295\u5f71 x10..50 \u4e4b\u5916\uff09')
rep('R20 100k 0402 board(-13,5.5)', 'R20 100k 0402 board(-21.5,10)')
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s))
