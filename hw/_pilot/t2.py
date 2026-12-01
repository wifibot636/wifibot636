import json
from tidy_lib import *

g = res(load('tidy-geom-before.json'))
comps = g['components']
print('sample comp keys:', list(comps[0].keys()))
print(json.dumps(comps[0], ensure_ascii=False)[:600])

# title block intersect
print('\n--- parts intersecting title keepout ---')
for c in comps:
    b = comp_bbox(c)
    if overlap(b, TITLE_KEEPOUT) and b[2] > 468 and b[1] < 198:
        print('%-6s %-28s bbox=(%.1f,%.1f,%.1f,%.1f) mod=%s' % (
            c.get('designator'), (c.get('name') or '')[:26], *b, DES2MOD.get(c.get('designator'), '?')))

print('\n--- module bboxes ---')
for m, ds in MODS.items():
    bs = [(d, comp_bbox(c)) for c, d in ((c, c.get('designator')) for c in comps) if False]
    sel = [(c.get('designator'), comp_bbox(c)) for c in comps if c.get('designator') in ds]
    if not sel:
        print(m, 'MISSING')
        continue
    mnx = min(b[0] for _, b in sel); mny = min(b[1] for _, b in sel)
    mxx = max(b[2] for _, b in sel); mxy = max(b[3] for _, b in sel)
    print('%-18s n=%2d bbox=(%.0f,%.0f)-(%.0f,%.0f) w=%.0f h=%.0f' % (
        m, len(sel), mnx, mny, mxx, mxy, mxx - mnx, mxy - mny))

alld = set(c.get('designator') for c in comps)
claimed = set(DES2MOD)
print('\nunclaimed:', sorted(alld - claimed))
print('claimed-not-live:', sorted(claimed - alld))
