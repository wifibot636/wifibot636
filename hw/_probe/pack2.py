import json, io, math

data = json.load(io.open(r'E:\6_harness\car-edc\hw\_probe\positions.json', encoding='utf-8-sig'))['value']['comps']
pos = {r[0]: (r[1], r[2], r[3], r[4]) for r in data}

# full body (w, h) in mm, then half + swap for rot90/270
FULL = {
    'U1': (7.6, 8.45), 'U2': (6.7, 7.1), 'U3': (3.6, 3.7), 'U4': (3.5, 4.0), 'U5': (3.8, 3.6), 'U6': (2.6, 2.6),
    'Q1': (3.8, 5.8), 'Q2': (3.3, 3.3), 'Y1': (6.9, 3.95),
    'J1': (11.57, 8.29), 'J3': (21.0, 2.8), 'J5': (13.25, 5.61), 'J6': (7.8, 5.9), 'JP1': (7.8, 5.9), 'JP2': (7.8, 5.9),
    'SW1': (5.58, 8.07), 'SW6': (5.35, 7.0), 'SW7': (5.35, 7.0), 'SW9': (13.1, 6.1), 'SW10': (13.1, 6.1),
    'SW8': (14.75, 14.7), 'SW11': (13.9, 12.4), 'J2': (5.33, 7.65), 'J4': (5.33, 7.65),
}
BIG_PAD = 0.20
PAD = 0.22
SMALL = {  # full size including pads, mm
    'led': (2.4, 1.6), 'c0805': (2.4, 1.6), 'c0603': (2.2, 1.4), 'r0402': (1.9, 1.1),
}
def small_size(des):
    if des in ('D3', 'D4', 'D5'):
        return SMALL['led']
    if des in ('C3', 'C8'):
        return SMALL['c0805']
    if des in ('C1', 'C2', 'C4', 'C12', 'C13', 'C14', 'C19', 'C20', 'C21', 'C22', 'C26', 'C27', 'C28', 'C5', 'C17', 'C18', 'C23', 'C24', 'C25', 'C6', 'C7', 'C9', 'C10', 'C11', 'C15', 'C16'):
        return SMALL['c0603']
    return SMALL['r0402']

rects = []
for des, (x, y, layer, rot) in pos.items():
    if des in FULL:
        w, h = FULL[des]
        if rot in (90, 270) and des not in ('J3', 'J1', 'SW1', 'SW6', 'SW7', 'SW8', 'SW11'):
            w, h = h, w
        hx, hy = w / 2, h / 2
        rects.append([x - hx - BIG_PAD, y - hy - BIG_PAD, x + hx + BIG_PAD, y + hy + BIG_PAD, des])
circles = [(-11.75, -11.3, 7.9), (-25.3, 16, 2.4), (25.3, 16, 2.4)]
BX0, BX1, BY0, BY1 = -26.8, 26.8, -16.8, 16.8

def overlap(a, b):
    return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])

def free(rect):
    if rect[0] < BX0 or rect[2] > BX1 or rect[1] < BY0 or rect[3] > BY1:
        return False
    for r in rects:
        if overlap(rect, r):
            return False
    for cx, cy, cr in circles:
        nx = min(max(cx, rect[0]), rect[2]); ny = min(max(cy, rect[1]), rect[3])
        if math.hypot(nx - cx, ny - cy) < cr:
            return False
    return True

passives = [d for d in pos if d not in FULL and d[0] in 'RCD']
order = ['D3', 'D4', 'D5'] + [d for d in sorted(passives) if d not in ('D3', 'D4', 'D5')]
target = {}
fails = []
for d in order:
    x, y, layer, rot = pos[d]
    w, h = small_size(d)
    if rot in (90, 270):
        w, h = h, w
    hx, hy = w / 2, h / 2
    best = None; best_cost = 1e18
    gx = BX0 + 1.0
    while gx <= BX1 - 1.0:
        gy = BY0 + 1.0
        while gy <= BY1 - 1.0:
            rect = [gx - hx - PAD, gy - hy - PAD, gx + hx + PAD, gy + hy + PAD]
            if free(rect):
                cost = math.hypot(gx - x, gy - y)
                if cost < best_cost:
                    best_cost = cost; best = (gx, gy)
            gy += 0.45
        gx += 0.45
    if best is None:
        fails.append(d); continue
    rect = [best[0] - hx - PAD, best[1] - hy - PAD, best[0] + hx + PAD, best[1] + hy + PAD, d]
    rects.append(rect)
    target[d] = (round(best[0], 2), round(best[1], 2))
    print(d, (round(x, 1), round(y, 1)), '->', target[d], 'd=%.1f' % best_cost)

json.dump(target, io.open(r'E:\6_harness\car-edc\hw\_probe\pack_target.json', 'w'), indent=0)
print('placed', len(target), 'fails', fails)
