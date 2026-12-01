import json, io

PILOT = r'E:\6_harness\car-edc\hw\_pilot'

def load(name):
    p = PILOT + '\\' + name
    for enc in ('utf-8-sig', 'utf-8', 'utf-16'):
        try:
            with io.open(p, 'r', encoding=enc) as f:
                return json.load(f)
        except Exception:
            continue
    raise SystemExit('cannot load ' + name)

def res(d):
    return d.get('result', d) if isinstance(d, dict) else d

MODULES = {
 'POWER & CHARGE': 'U2,U3,U5,U6,Q1,Q2,D6,SW1,R3,R13,R14,R15,R19,R20,C1,C2,C3,C19,C20,C21,C22,C26,C28',
 'USB-C': 'J1,R4,R5,R11,R12,R17,R18,D1,D2,C27',
 'MCU CORE': 'U1,C4,C5,C7,C8,C9,C10,C11,C12,C13,C14,C17,C18,C29,C30,R6',
 'XTAL / BOOT': 'Y1,C15,C16,JP1,R7',
 'DEBUG / SWD': 'J5',
 'DISPLAY': 'FPC1,Q3,R16,R21,C31',
 'AUDIO': 'U4,JP2,J4',
 'INPUT (ENC+KEY)': 'SW6,SW7,SW8,SW9,SW10,R22,R23,R24,C23,C24,C25',
 'RGB LED': 'D3,D4,D5,R8,R9,R10',
 'BATTERY': 'J2,R1,R2,C6',
}
MODS = {k: [x.strip() for x in v.split(',')] for k, v in MODULES.items()}
DES2MOD = {d: m for m, ds in MODS.items() for d in ds}

TITLE_KEEPOUT = (468, 0, 1170, 198)  # minX,minY,maxX,maxY

def comp_bbox(c):
    """return (minX,minY,maxX,maxY) for a geometry component"""
    for k in ('bbox',):
        if k in c and isinstance(c[k], dict):
            b = c[k]
            return (b['minX'], b['minY'], b['maxX'], b['maxY'])
    x, y = c.get('x'), c.get('y')
    w, h = c.get('width'), c.get('height')
    if x is None:
        raise KeyError('no bbox for ' + str(c.get('designator')))
    return (x, y, x + (w or 0), y + (h or 0))

def overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

def inter_area(a, b):
    dx = min(a[2], b[2]) - max(a[0], b[0])
    dy = min(a[3], b[3]) - max(a[1], b[1])
    return max(0, dx) * max(0, dy)
