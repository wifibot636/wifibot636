import json, io, math

data = json.load(io.open(r'E:\6_harness\car-edc\hw\_probe\positions.json', encoding='utf-8-sig'))['value']['comps']
pos = {r[0]: (r[1], r[2], r[3], r[4]) for r in data}
print('comps', len(pos))

MM = 39.3701
BIG = {
    'U1': (4.1, 4.6), 'U2': (3.6, 3.8), 'U3': (2.0, 2.1), 'U4': (2.0, 2.2), 'U5': (2.1, 2.0), 'U6': (1.6, 1.6),
    'Q1': (2.1, 3.0), 'Q2': (1.9, 1.9), 'Y1': (3.6, 2.2),
    'J1': (6.2, 4.6), 'J3': (10.8, 1.8), 'J5': (6.7, 2.9), 'J6': (4.0, 3.1), 'JP1': (4.0, 3.1), 'JP2': (4.0, 3.1),
    'SW1': (3.0, 4.3), 'SW6': (3.0, 3.8), 'SW7': (3.0, 3.8), 'SW9': (3.6, 7.2), 'SW10': (3.6, 7.2),
    'SW8': (5.6, 5.9), 'SW11': (7.0, 6.2), 'J2': (2.0, 3.0), 'J4': (2.0, 3.0),
}
def half(des):
    if des in BIG:
        return BIG[des], 0.45
    if des.startswith('D'):
        if des in ('D3', 'D4', 'D5'):
            return (1.10, 0.80), 0.30     # LED 0603/0805
        return (1.10, 0.80), 0.30
    if des in ('C3', 'C8'):
        return (1.65, 1.3), 0.30         # 1206/47uF 0805? use 0603
    if des in ('C28', 'C1', 'C2', 'C4', 'C12', 'C13', 'C14', 'C21', 'C22', 'C19', 'C20', 'C26', 'C27'):
        return (1.15, 0.70), 0.30        # 0603
    return (0.95, 0.55), 0.30            # 0402 R/C

# fixed occupancy: big parts + back-side parts (J2/J4/J5) stay
rects = []
for des, (x, y, layer, rot) in pos.items():
    if des in BIG:
        (hx, hy), pad = half(des)
        if rot in (90, 270) and des != 'J3':
            hx, hy = hy, hx
        rects.append([x - hx - pad, y - hy - pad, x + hx + pad, y + hy + pad, des])
circles = [(-11.75, -11.3, 7.9), (-25.3, 16, 2.4), (25.3, 16, 2.4)]
BX0, BX1, BY0, BY1 = -26.9, 26.9, -16.9, 16.9

def free(rect, skip=None):
    x0, y0, x1, y1 = rect
    if x0 < BX0 or x1 > BX1 or y0 < BY0 or y1 > BY1:
        return False
    for r in rects:
        if r[4] == skip:
            continue
        if not (x1 <= r[0] or x0 >= r[2] or y1 <= r[1] or y0 >= r[3]):
            return False
    for cx, cy, cr in circles:
        nx = min(max(cx, x0), x1); ny = min(max(cy, y0), y1)
        if math.hypot(nx - cx, ny - cy) < cr:
            return False
    return True

passives = [d for d in pos if d not in BIG and d[0] in 'RCD']
print('passives', len(passives))
# keep LEDs (D3-D5) at left edge; place them first anchored
order = ['D3', 'D4', 'D5'] + sorted([d for d in passives if d not in ('D3', 'D4', 'D5')])
target = {}
STEP = 0.9
for d in order:
    x, y, layer, rot = pos[d]
    (hx, hy), pad = half(d)
    if rot in (90, 270):
        hx, hy = hy, hx
    best = None; best_cost = 1e18
    # spiral-ish scan around current position, then whole board
    for gx in [BX0 + 1.0 + i * STEP for i in range(int((BX1 - BX0 - 2.0) / STEP) + 1)]:
        for gy in [BY0 + 1.0 + j * STEP for j in range(int((BY1 - BY0 - 2.0) / STEP) + 1)]:
            rect = [gx - hx - pad, gy - hy - pad, gx + hx + pad, gy + hy + pad]
            if not free(rect):
                continue
            cost = abs(gx - x) + abs(gy - y)
            if cost < best_cost:
                best_cost = cost; best = (gx, gy)
    if best is None:
        print('NO SLOT', d)
        continue
    (hx2, hy2), pad2 = half(d)
    if rot in (90, 270):
        hx2, hy2 = hy2, hx2
    rects.append([best[0] - hx2 - pad2, best[1] - hy2 - pad2, best[0] + hx2 + pad2, best[1] + hy2 + pad2, d])
    target[d] = (round(best[0], 3), round(best[1], 3))
    print(d, 'from', (round(x, 2), round(y, 2)), '->', target[d], 'dist', round(best_cost, 2))

json.dump(target, io.open(r'E:\6_harness\car-edc\hw\_probe\pack_target.json', 'w'), indent=0)
print('placed', len(target))
