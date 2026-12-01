# -*- coding: utf-8 -*-
"""derive_v33g.py - produce build_v3_3g.py from build_v3_3f.py.

v3.3g (Lead m03035): only the left-wall USB-C opening changes.
  * J1 is now the non-sunk USB-C C9900000202: body case x0.98..9.42 /
    y3.17..12.43, front face x~0.93, z18.0..21.5 (worst case 3.5 high)
  * new opening 9.8 (y) x 3.8 (z) at case y2.9..12.7 / z17.7..21.5,
    cut through both shells; the old 9.0x3.5 opening (y2..11 / z16..19.5)
    is refilled first
  * SW1 opening recentred to the approved y11.6..17.6 (from y12.2..18.2);
    z 17.8..21.3 unchanged
Everything else is inherited from v3.3f.
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "build_v3_3f.py")
dst = os.path.join(HERE, "build_v3_3g.py")
s = io.open(src, encoding="utf-8").read()


def sub(old, new, count=1):
    global s
    assert old in s, "NOT FOUND: " + old[:80]
    s = s.replace(old, new, count)


# 1) header docstring
sub('"""build_v3_3d.py - car-edc V3.3d review geometry',
    '"""build_v3_3g.py - car-edc V3.3g review geometry')

# 2) SW1 opening recentred (Lead m03035: keep y11.6..17.6 / z17.8..21.3)
sub("OPEN_Y0, OPEN_Y1 = 12.2, 18.2", "OPEN_Y0, OPEN_Y1 = 11.6, 17.6")

# 3) J1 envelope (non-sunk USB-C C9900000202)
sub('''    "J1_USB_C16P": dict(bbox=(1.5, 2.75, 8.5, 10.65), z=(18.0, 21.5),
                        source="hw-eda v0.3g: case(2.5,6.5) opening 9x3.5, "
                               "receptacle body inward to x=8.5 and up to "
                               "y=10.65, z18..21.5"),''',
    '''    "J1_USB_C16P": dict(bbox=(0.98, 3.17, 9.42, 12.43), z=(18.0, 21.5),
                        source="hw-eda rev5 / Lead m03035 (C9900000202, "
                               "non-sunk): body case x0.98..9.42 / "
                               "y3.17..12.43, front face x=0.93, z18..21.5 "
                               "(worst case 3.5 high)"),''')

# 4) new USB-C opening constants after the CASE_X0 line
sub("CASE_X0, CASE_X1 = 1.5, 58.5         # inner side walls",
    '''CASE_X0, CASE_X1 = 1.5, 58.5         # inner side walls

# --- v3.3g J1 = non-sunk USB-C C9900000202 (Lead m03035) ---------------------
# The superseded 9.0 x 3.5 opening (case y2..11 / z16..19.5) is refilled and a
# 9.8 (y) x 3.8 (z) opening is cut at case y2.9..12.7 / z17.7..21.5 through
# both shells.  NOTE the wall only exists up to z19.5 in the deck region
# (back wall z0..18 + front rim z18..19.5), so the effective opening height
# is 17.7..19.5; above that the deck is open anyway.
UC_Y0, UC_Y1 = 2.9, 12.7
UC_Z0, UC_Z1 = 17.7, 21.5
UC_X0, UC_X1 = -0.5, 3.5
OLD_UC_BACK = m.rect(0.0, 2.0, 1.5, 11.0)
OLD_UC_FRONT = m.rect(0.0, 2.0, 2.5, 11.0)


def _uc_slot():
    return m.rect(UC_X0, UC_Y0, UC_X1, UC_Y1)''')

# 5) back shell region: refill old USB-C opening, cut the new one
sub('''    r = m.u(b32.back_region(z), OLD_SLOT_WALL)
    if OPEN_Z0 <= z < 18.0:
        r = m.d(r, _open_slot())
    return r''',
    '''    r = m.u(b32.back_region(z), OLD_SLOT_WALL)
    if 16.0 <= z < 18.0:
        r = m.u(r, OLD_UC_BACK)          # v3.3g: refill the old USB-C opening
    if OPEN_Z0 <= z < 18.0:
        r = m.d(r, _open_slot())
    if UC_Z0 <= z < 18.0:
        r = m.d(r, _uc_slot())           # v3.3g: new USB-C opening (back wall)
    return r''')

# 6) front shell region: refill old opening, cut the new one
sub('''    r = m.u(b32.front_region(z), OLD_SLOT_RIM)
    if 18.0 <= z < OPEN_Z1:
        r = m.d(r, _open_slot())
    return r''',
    '''    r = m.u(b32.front_region(z), OLD_SLOT_RIM)
    if 18.0 <= z < 19.5:
        r = m.u(r, OLD_UC_FRONT)         # v3.3g: refill the old USB-C opening
    if 18.0 <= z < OPEN_Z1:
        r = m.d(r, _open_slot())
    if 18.0 <= z < UC_Z1:
        r = m.d(r, _uc_slot())           # v3.3g: new USB-C opening (front rim)
    return r''')

# 7) z levels must include the new opening band edges
sub('''    lv = [b[0] for b in b32.BACK_BANDS]
    if OPEN_Z0 not in lv:
        lv.append(OPEN_Z0)''',
    '''    lv = [b[0] for b in b32.BACK_BANDS]
    if OPEN_Z0 not in lv:
        lv.append(OPEN_Z0)
    lv.append(UC_Z0)''')
sub("    lv = [b[0] for b in b32.FRONT_BANDS] + [22.0, OPEN_Z1]",
    "    lv = [b[0] for b in b32.FRONT_BANDS] + [22.0, OPEN_Z1, UC_Z1]")

# 8) point checks: drop the two old USB-C checks, add the v3.3g ones
sub('''    checks = [c for c in b32.point_checks(back, front)
              if c[0] not in ("back pwr slot open", "front pwr slot open")]''',
    '''    checks = [c for c in b32.point_checks(back, front)
              if c[0] not in ("back pwr slot open", "front pwr slot open",
                              "back usb-c open", "front usb-c open")]''')
sub('''        ("front bezel right of screen frame solid", front, (56.0, 27.25, 21.0), True),
    ]''',
    '''        ("front bezel right of screen frame solid", front, (56.0, 27.25, 21.0), True),
        # --- v3.3g: USB-C opening recut (old spot refilled, new spot open) ---
        ("back old usb-c spot refilled (y2.5)", back, (0.7, 2.5, 16.5), True),
        ("back new usb-c opening open", back, (0.7, 6.0, 17.9), False),
        ("back below new usb-c opening solid", back, (0.7, 6.0, 17.5), True),
        ("front new usb-c opening open", front, (0.7, 6.0, 19.0), False),
        ("front old usb-c rim refilled (y2.4)", front, (0.7, 2.4, 18.5), True),
        ("front rim above usb-c opening is open deck", front, (0.7, 6.0, 19.7), False),
    ]''')

# 9) output names / version strings
sub('"version": "v3.3f-j1-support-pad",', '"version": "v3.3g-j1-nonsunk-usbc-opening",')
sub('for name, tris, fn in (("back_shell", back, "case_v3_3f_back_shell.STL"),\n'
    '                           ("front_shell", front, "case_v3_3f_front_shell.STL")):',
    'for name, tris, fn in (("back_shell", back, "case_v3_3g_back_shell.STL"),\n'
    '                           ("front_shell", front, "case_v3_3g_front_shell.STL")):')
sub('mu.write_stl(tris, path, header="car-edc v3.3f (v3.3e + J1 support pad)")',
    'mu.write_stl(tris, path, header="car-edc v3.3g (v3.3f + new USB-C opening)")')
sub('os.path.join(PROBE, "v3_3e_components.npz")',
    'os.path.join(PROBE, "v3_3g_components.npz")')
sub('os.path.join(PROBE, "build_v3_3f_report.json")',
    'os.path.join(PROBE, "build_v3_3g_report.json")')
sub('print("report ->", os.path.join(PROBE, "build_v3_3f_report.json"))',
    'print("report ->", os.path.join(PROBE, "build_v3_3g_report.json"))')

# 10) report: add the USB-C opening block + adjust the SW1 opening numbers
sub('''    rep["slider_cap"] = {''',
    '''    rep["usbc_opening"] = {
        "status": "CUT in both shells (replaces the old 9.0x3.5 opening)",
        "opening": {"y": [UC_Y0, UC_Y1], "z": [UC_Z0, UC_Z1],
                    "y_size": round(UC_Y1 - UC_Y0, 2),
                    "z_size": round(UC_Z1 - UC_Z0, 2),
                    "x": [UC_X0, UC_X1], "through_wall": True},
        "J1_body": {"case": [0.98, 3.17, 9.42, 12.43], "z": [18.0, 21.5],
                    "front_face_x": 0.93},
        "clearance_J1": {"y_min": round(3.17 - UC_Y0, 2),
                         "y_max": round(UC_Y1 - 12.43, 2),
                         "z_min": round(18.0 - UC_Z0, 2),
                         "z_max": round(UC_Z1 - 21.5, 2)},
        "effective_wall_extent": "the deck-region wall only exists up to z19.5 "
                                 "(back wall z0..18 + front rim z18..19.5); the "
                                 "cut above 19.5 removes no material, so the real "
                                 "opening is z17.7..19.5 and there is NO 0.5 mm "
                                 "wall left above it (the deck is open there)",
        "SW1_opening_interaction": {"sw1_y": [OPEN_Y0, OPEN_Y1],
                                    "j1_y": [UC_Y0, UC_Y1],
                                    "overlap_y": round(UC_Y1 - OPEN_Y0, 2),
                                    "note": "the two openings overlap in y "
                                            "11.6..12.7 and merge into one "
                                            "continuous cut on the left wall"},
        "source": "hw-eda rev5 CSV + Lead m03035",
    }
    rep["slider_cap"] = {''')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst, len(s), "chars")
