import io, sys
p = r'E:\6_harness\car-edc\hw\_probe\gen_layout03g.py'
s = io.open(p, encoding='utf-8').read()
old = '    crect(0.0, 12.0, 1.6, 16.0, (160, 90, 200), 2)  # power switch opening'
new = ('    crect(0.0, 12.2, 1.6, 18.2, (160, 90, 200), 2, label="SW1 opening 3.5x6.0 z")  # power switch opening 6.0(y)x3.5(z)\n'
       '    crect(-1.0, 13.2, 0.0, 17.2, (120, 60, 160), 1, dash=True, label="cap 5x3x2.5")  # slider cap protrudes 1mm')
if old not in s:
    print('MISS'); sys.exit(1)
s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
