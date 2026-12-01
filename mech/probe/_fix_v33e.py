# -*- coding: utf-8 -*-
"""_fix_v33e.py - clip the restored old slot, update point checks & clearances."""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v3_3e.py")
s = io.open(p, encoding="utf-8").read()

# 1) region wrappers: restore only inside the wall / rim (do not grow the bbox)
old = '''def back_region_e(z):
    """v3.3e back shell: restore the superseded old slot, cut the final one."""
    r = m.u(b32.back_region(z), b3.pwr_slot())      # undo the old 4x4 slot
    if OPEN_Z0 <= z < 18.0:
        r = m.d(r, _open_slot())
    return r


def front_region_e(z):
    """v3.3e front shell: same slot, upper part (z18..21.3)."""
    r = m.u(b32.front_region(z), b3.pwr_slot())
    if 18.0 <= z < OPEN_Z1:
        r = m.d(r, _open_slot())
    return r'''
new = '''OLD_SLOT_WALL = None   # filled at first use (back wall part of the old slot)
OLD_SLOT_RIM = None    # filled at first use (front rim strip of the old slot)


def back_region_e(z):
    """v3.3e back shell: refill the superseded slot inside the wall, cut the new."""
    global OLD_SLOT_WALL
    if OLD_SLOT_WALL is None:
        OLD_SLOT_WALL = m.rect(0.0, 12.0, 1.5, 16.0)   # 1.5 mm wall only
    r = m.u(b32.back_region(z), OLD_SLOT_WALL)
    if OPEN_Z0 <= z < 18.0:
        r = m.d(r, _open_slot())
    return r


def front_region_e(z):
    """v3.3e front shell: refill the old rim notch strip, cut the new slot."""
    global OLD_SLOT_RIM
    if OLD_SLOT_RIM is None:
        OLD_SLOT_RIM = m.rect(0.0, 12.0, 2.5, 12.2)    # only the 0.2 mm strip
    r = m.u(b32.front_region(z), OLD_SLOT_RIM)
    if 18.0 <= z < OPEN_Z1:
        r = m.d(r, _open_slot())
    return r'''
if old not in s:
    print("WARN wrapper block not found")
    sys.exit(1)
s = s.replace(old, new, 1)

# 2) point checks: replace the stale slot checks
old_checks = '''        ("back pwr slot open", back, (0.7, 14.0, 17.0), False),'''
new_checks = '''        ("back old slot now refilled", back, (0.7, 14.0, 16.5), True),
        ("back power opening open", back, (0.7, 15.2, 17.9), False),
        ("back wall below opening solid", back, (0.7, 15.2, 16.5), True),'''
if old_checks not in s:
    print("WARN back slot check not found")
else:
    s = s.replace(old_checks, new_checks, 1)

old_front = '''        ("front pwr slot open", front, (0.7, 14.0, 19.0), False),'''
new_front = '''        ("front power opening open", front, (0.7, 15.2, 19.5), False),
        ("front frame above opening solid", front, (1.0, 15.2, 21.7), True),'''
if old_front in s:
    s = s.replace(old_front, new_front, 1)
else:
    print("WARN front slot check not found")

# 3) clearances: drop the stale pending note, add the final SW1 / opening numbers
old_pending = '''        "sw1_z_pending": True,
        "sw1_z_note": "C319013 body 12.7x6.7x6.4; 6.4 tall on the PCB top plane "
                      "z18 would reach z24.4 > 22 total thickness - hw is "
                      "confirming the mounting, so the z envelope (18..22) is "
                      "tentative",
    }'''
new_pending = '''    }
    # final SW1 (MSK12C02) and opening numbers (hw-eda m02722 / Lead m02728)
    sw1b = HW_ENV["SW1_msk12c02_body"]["bbox"]
    out.update({
        "sw1_part": "MSK12C02 / C431540 (SMD SPDT H1.4, 50 mA -> gate of "
                    "AO3401A, 1 A through Q2)",
        "sw1_body_bbox": [round(v, 3) for v in sw1b],
        "sw1_body_z": [18.0, 19.4],
        "sw1_knob_center": [5.3, 15.2],
        "sw1_knob_travel": "~2.0 mm along y (to be confirmed on the real part)",
        "disc_to_SW1_body": round(disc.bounds[0] - sw1b[2], 3),
        "enc_body_to_SW1_body": round(body_dial.bounds[0] - sw1b[2], 3),
        "power_opening": {"y": [OPEN_Y0, OPEN_Y1], "z": [OPEN_Z0, OPEN_Z1]},
        "opening_to_J1_y": round(OPEN_Y0 - 11.0, 3),
        "opening_to_dial_disc_x": round(11.0 - OPEN_X1, 3),
        "wall_above_opening_z": round(22.0 - OPEN_Z1, 3),
    })'''
if old_pending not in s:
    print("WARN pending block not found")
    sys.exit(1)
s = s.replace(old_pending, new_pending, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
