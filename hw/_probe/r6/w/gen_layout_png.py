# -*- coding: utf-8 -*-
"""rev6 layout preview: case coords + board + keepouts (top/bottom parts)."""
import sys, json
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image, ImageDraw, ImageFont

BASE = r'E:\6_harness\car-edc\hw\_probe\r6\w'
EXP  = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports'
st = json.load(open(BASE + r'\gen_state.json', encoding='utf-8'))
rows = st['rows']; fpads = st['fpads']

S = 16.0
OX, OY = 24, 24          # case (0,0) at left-bottom; image y grows down
LEG = 330
W = int(60 * S) + OX + LEG
H = int(40 * S) + OY + 34
img = Image.new('RGB', (W, H), 'white')
dr = ImageDraw.Draw(img)

def font(sz, bold=False):
    for name in (['arialbd.ttf', 'arial.ttf'] if bold else ['arial.ttf']):
        try:
            return ImageFont.truetype(name, sz)
        except Exception:
            pass
    return ImageFont.load_default()

f8, f9, f10, f12 = font(9), font(9), font(10, True), font(12, True)

def P(cx, cy):
    return (OX + cx * S, OY + (40 - cy) * S)

def rect_case(x0, y0, x1, y1, **kw):
    a = P(x0, y1); b = P(x1, y0)
    dr.rectangle([a, b], **kw)
    return a, b

def dashed(a, b, fill, width=1, dash=4):
    x0, y0 = a; x1, y1 = b
    # axis aligned only
    if x0 == x1:
        y = min(y0, y1); ye = max(y0, y1)
        while y < ye:
            dr.line([(x0, y), (x0, min(y + dash, ye))], fill=fill, width=width); y += dash * 2
    else:
        x = min(x0, x1); xe = max(x0, x1)
        while x < xe:
            dr.line([(x, y0), (min(x + dash, xe), y0)], fill=fill, width=width); x += dash * 2

def dashed_rect(x0, y0, x1, y1, fill, width=1):
    a = P(x0, y1); b = P(x1, y0)
    dashed((a[0], a[1]), (b[0], a[1]), fill, width)
    dashed((a[0], b[1]), (b[0], b[1]), fill, width)
    dashed((a[0], a[1]), (a[0], b[1]), fill, width)
    dashed((b[0], a[1]), (b[0], b[1]), fill, width)

# case body
rect_case(0, 0, 60, 40, outline=(90, 90, 90), width=2)
# board 55x35 at case x2.5..57.5 / y2.5..37.5  (board center case(30,20))
rect_case(2.5, 2.5, 57.5, 37.5, outline=(120, 0, 160), width=3)

# keepouts / mech refs (case coords)
dashed_rect(12.75, 21.5, 47.25, 40.0, (0, 140, 200))          # LCD 屏窗投影
dashed_rect(1.5, 2.5, 58.5, 16.5, (0, 150, 80))               # 甲板开口（前壳大开口）
dashed_rect(8.0, 5.0, 48.0, 35.0, (150, 150, 150))            # 电池 903040 投影
# FPC 座本体 + 插入/弯折净空（case = board + (30,20)）
rect_case(50.0, 22.5, 56.4, 31.9, outline=(220, 0, 0), width=2)
rect_case(44.5, 22.0, 50.0, 32.0, outline=(240, 160, 0), width=1)

# parts: bottom first, then top
for layer, fill, outline in ((2, (255, 226, 178), (200, 100, 0)), (1, (205, 222, 255), (0, 60, 170))):
    for r in rows:
        if r['layer'] != layer:
            continue
        x0, y0, x1, y1 = r['bb']
        rect_case(x0 + 30, y0 + 20, x1 + 30, y1 + 20, fill=fill, outline=outline, width=1)

# FPC pads (top, on connector bottom edge side)
for p in fpads:
    cx = p['x'] + 30; cy = p['y'] + 20
    w = p['h'] / 2.0; h = p['w'] / 2.0   # rot90: board x-extent = local h, y-extent = local w
    rect_case(cx - w, cy - h, cx + w, cy + h, fill=(255, 120, 120), outline=(150, 0, 0))

# mounting holes M2 NPTH d2.7 at case (4.7,36.0)/(55.3,36.0)
for cx, cy in ((4.7, 36.0), (55.3, 36.0)):
    a = P(cx, cy)
    dr.ellipse([a[0] - 1.35 * S / 2, a[1] - 1.35 * S / 2, a[0] + 1.35 * S / 2, a[1] + 1.35 * S / 2], outline=(0, 0, 0), width=2)

# labels for key parts
LABELS = {'FPC1': (0, -12), 'Q3': (60, 0), 'R21': (0, -11), 'C29': (-34, 6), 'C30': (-34, 6),
          'C31': (-34, 6), 'SW9': (0, 14), 'SW8': (0, 14), 'JP2': (-8, -10), 'U3': (34, 0),
          'J1': (40, 0), 'J5': (0, 12), 'J4': (0, 12)}
for r in rows:
    if r['ref'] in LABELS:
        x0, y0, x1, y1 = r['bb']
        a = P((x0 + x1) / 2 + 30, (y0 + y1) / 2 + 20)
        dx, dy = LABELS[r['ref']]
        col = (200, 0, 0) if r['ref'] in ('FPC1', 'Q3', 'R21', 'C29', 'C30', 'C31') else (60, 60, 60)
        tx, ty = a[0] - 8 + dx, a[1] - 5 + dy
        bb = dr.textbbox((tx, ty), r['ref'], font=f10)
        dr.rectangle([bb[0] - 2, bb[1] - 1, bb[2] + 2, bb[3] + 1], fill=(255, 255, 255))
        dr.text((tx, ty), r['ref'], fill=col, font=f10)

# north arrow + scale
dr.text((OX + 6, OY - 20), 'case 60x40 (front view, +y up)   board 55x35 R2 @ case 2.5..57.5 / 2.5..37.5', fill=(0, 0, 0), font=f12)
dr.line([(OX + 6, H - 16), (OX + 6 + 10 * S, H - 16)], fill=(0, 0, 0), width=2)
dr.text((OX + 8, H - 30), '10 mm', fill=(0, 0, 0), font=f9)

# legend
lx = OX + int(60 * S) + 12; ly = OY + 4
dr.text((lx, ly), 'rev6 (v0.3g) layout preview', fill=(0, 0, 0), font=f12); ly += 22
for txt, col in (('case outline', (90, 90, 90)), ('board outline', (120, 0, 160)),
                 ('top parts', (0, 60, 170)), ('bottom parts', (200, 100, 0)),
                 ('FPC1 body keepout', (220, 0, 0)), ('FPC bend/insert band', (240, 160, 0)),
                 ('FPC pads', (150, 0, 0)), ('LCD window projection', (0, 140, 200)),
                 ('deck opening', (0, 150, 80)), ('battery 903040 projection', (150, 150, 150)),
                 ('M2 NPTH d2.7', (0, 0, 0))):
    dr.rectangle([lx, ly + 1, lx + 14, ly + 11], fill=col)
    dr.text((lx + 20, ly), txt, fill=(0, 0, 0), font=f9); ly += 17
ly += 8
notes = [
    'FPC1 board(21.658,7.2) rot90, body',
    'board x20.001..26.142 / y2.627..11.773',
    '= case x50.001..56.142 / y22.627..31.773',
    'insert mouth faces -x; bend band',
    'case x44.5..50.0 / y22.0..32.0 (no >3mm',
    'tall part on top side)',
    '',
    'JP1/JP2 = DNP (Lead m00474); body',
    'intrudes FPC bend band, not fitted.',
    '',
    'Q3/R21/C29/C30/C31 on BOTTOM,',
    'under FPC1 body (x>18: no battery).',
]
for t in notes:
    dr.text((lx, ly), t, fill=(0, 0, 0), font=f9); ly += 13

out = EXP + r'\car-edc-hw-v1_pcb-layout-v0.3g-rev6.png'
img.save(out)
print('saved', out, img.size)
