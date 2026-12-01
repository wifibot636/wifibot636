import json
from tidy_lib import *

g = res(load('tidy-geom-before.json'))
comps = g['components']
want = ['U6', 'C1', 'C2', 'C3', 'C4']
B = {c['designator']: comp_bbox(c) for c in comps}
for d in want:
    b = B[d]
    print('\n%s bbox=(%.1f,%.1f,%.1f,%.1f)' % (d, *b))
    for c in comps:
        o = comp_bbox(c)
        if c['designator'] == d:
            continue
        # any part within x range +-10, y in [b1, b3+70]
        if o[2] > b[0] - 10 and o[0] < b[2] + 10 and o[3] > b[1] and o[1] < b[3] + 70:
            print('   near: %-5s (%.0f,%.0f,%.0f,%.0f)' % (c['designator'], *o))

# global: highest part top in title zone band
print('\n--- what sits just above y=198 (y in 198..280) ---')
for c in comps:
    b = comp_bbox(c)
    if b[1] < 280 and b[3] > 198:
        print('  %-5s (%.0f,%.0f,%.0f,%.0f)' % (c['designator'], *b))
