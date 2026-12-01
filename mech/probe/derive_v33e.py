# -*- coding: utf-8 -*-
"""derive_v33e.py - create build_v3_3e.py from build_v3_3d.py.

v3.3e = final: MSK12C02 switch, left-wall opening actually cut into both shell
halves, slider-cap STL, Q2/R20 front-side checks.
"""
import io
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "build_v3_3d.py")
dst = os.path.join(HERE, "build_v3_3e.py")
s = io.open(src, encoding="utf-8").read()

# ---------------------------------------------------------------- 1) HW_ENV
start = s.index("# Lead m02479/m02468: SW1 = C319013")
end = s.index("}\n\n\ndef lever_sweep")
new_env = '''# hw-eda m02722/m02733 (final): SW1 = MSK12C02 / C431540, SMD SPDT, H1.4,
# body 8.07 x 5.58, only drives the gate of AO3401A.  Body envelope
# case x2.50..8.08 / y11.14..19.20, z18.0..19.4; lever centre case(5.3,15.2),
# slides along y with ~2.0 mm travel (to be confirmed on the real part).
    "SW1_msk12c02_body": dict(
        bbox=(2.50, 11.14, 8.08, 19.20), z=(18.0, 19.4),
        source="hw-eda m02722: MSK12C02 body 8.07x5.58x1.4 (z18..19.4), "
               "anchor case(4.42,15.2) rot90 side F"),
    "SW1_msk12c02_knob_sweep": dict(
        bbox=(4.80, 13.95, 5.80, 16.45), z=(19.4, 20.4),
        source="knob 1.0(x) x 2.5(y) at case(5.3,15.2) + 2.0 mm y travel + "
               "0.5 mm print clearance; height assumed 1.0 above the body "
               "(to be confirmed on the real part)"),
    "SW1_slider_cap_sweep": dict(
        bbox=(-1.0, 12.70, 2.00, 17.70), z=(19.4, 21.9),
        source="printed slider cap 5 x 3 x 2.5, protrudes 1.0 mm outside the "
               "wall (-x), cap top z<=22"),
    # Q2 / R20 on the PCB front side near SYS/VSYS (hw m02733)
    "Q2_AO3401A": dict(
        bbox=(4.35, 26.35, 7.65, 29.65), z=(18.0, 19.1),
        source="hw m02733: Q2 AO3401A SOT-23 at case(6,28), 3.3x3.3, h1.1"),
    "R20_100k": dict(
        bbox=(7.75, 29.60, 9.25, 30.40), z=(18.0, 18.5),
        source="hw m02733: R20 0402 at case(8.5,30), 1.5x0.8, h0.5"),
'''
s = s[:start] + new_env + s[end:]

# ------------------------------------------------------- 2) opening constants
anchor = "SCREEN_FRAME_BOTTOM = 16.5"
opening = '''# --- final left-wall power-switch opening (hw m02722 / Lead m02728) ------------
# 6.0 (along y) x 3.5 (along z) at case y12.2..18.2 / z17.8..21.3, cut through
# the 1.5 mm wall; it replaces the old provisional 4x4 slot at y12..16 /
# z15.5..19.5.  The x span reaches past the 2.5 mm wide rim so the slot is a
# real through opening in both the back shell and the front shell.
OPEN_Y0, OPEN_Y1 = 12.2, 18.2
OPEN_Z0, OPEN_Z1 = 17.8, 21.3
OPEN_X0, OPEN_X1 = -0.5, 3.5
SCREEN_FRAME_BOTTOM = 16.5'''
s = s.replace(anchor, opening, 1)

# --------------------------------------------------- 3) region + band wrapper
anchor2 = "def main():"
wrapper = '''def _open_slot():
    return m.rect(OPEN_X0, OPEN_Y0, OPEN_X1, OPEN_Y1)


def back_region_e(z):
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
    return r


def back_levels():
    lv = [b[0] for b in b32.BACK_BANDS]
    if OPEN_Z0 not in lv:
        lv.append(OPEN_Z0)
    lv = sorted(set(lv))
    lv.append(18.0)
    return sorted(set(lv))


def front_levels():
    lv = [b[0] for b in b32.FRONT_BANDS] + [22.0, OPEN_Z1]
    return sorted(set(lv))


def main():'''
s = s.replace(anchor2, wrapper, 1)

# ------------------------------------------------------- 4) mesh calls / files
s = s.replace(
    '    back = m.mesh_solid([b[0] for b in b32.BACK_BANDS] + [18.0], b32.back_region)\n'
    '    front = m.mesh_solid([b[0] for b in b32.FRONT_BANDS] + [22.0], b32.front_region)',
    '    back = m.mesh_solid(back_levels(), back_region_e)\n'
    '    front = m.mesh_solid(front_levels(), front_region_e)', 1)
s = s.replace('"case_v3_3d_back_shell.STL"', '"case_v3_3e_back_shell.STL"')
s = s.replace('"case_v3_3d_front_shell.STL"', '"case_v3_3e_front_shell.STL"')
s = s.replace('header="car-edc v3.3d review (left dial)"',
              'header="car-edc v3.3e final (MSK12C02 opening cut)"')
s = s.replace('"v3_3d_components.npz"', '"v3_3e_components.npz"')
s = s.replace('"build_v3_3d_report.json"', '"build_v3_3e_report.json"')
s = s.replace('"version": "v3.3d-sw1-2a-K3-1203S-E1"',
              '"version": "v3.3e-msk12c02-opening-cut"')

# --------------------------------------- 5) report: opening cut + cap + front
anchor3 = '    rep["assembly_size"] = [round(float(v), 3) for v in (hi - lo)]'
extra = '''    rep["opening_cut"] = {
        "opening": {"y": [OPEN_Y0, OPEN_Y1], "z": [OPEN_Z0, OPEN_Z1],
                    "y_size": 6.0, "z_size": 3.5, "through_wall": True,
                    "x": [OPEN_X0, OPEN_X1]},
        "status": "CUT in both shell halves (back z17.8..18.0, front "
                  "z18.0..21.3); replaces the old provisional 4x4 slot",
        "clearance_to_J1_opening_y": round(OPEN_Y0 - 11.0, 3),
        "clearance_to_dial_disc_x": round(11.0 - OPEN_X1, 3),
        "remaining_wall_above_opening_z": round(22.0 - OPEN_Z1, 3),
        "source": "hw-eda m02722 / Lead m02728 (provisional numbers to be "
                  "confirmed on the real switch)",
    }
    rep["slider_cap"] = {
        "file": os.path.join(OUT, "case_v3_3e_slider_cap.STL"),
        "size": [5.0, 3.0, 2.5],
        "outer_xy": {"x": [-1.0, 2.0], "y": [12.70, 17.70]},
        "pocket": {"x": [0.35, 1.75], "y": [13.85, 16.55],
                   "depth_from_bottom": 1.5},
        "protrude_outside_wall": 1.0,
        "cap_top_z": 21.9,
        "lever_travel_model": "2.0 mm along y",
        "status": "modelled; pocket depth / knob height to be confirmed on the "
                  "real switch before printing",
    }
    rep["deck_front_check_final"] = {
        "Q2": {"case": [6.0, 28.0], "bbox": [4.35, 26.35, 7.65, 29.65],
               "z": [18.0, 19.1],
               "to_screen_module_xy": round(10.0 - 7.65, 3),
               "to_bezel_underside_z": round(20.5 - 19.1, 3),
               "verdict": "OK - left of the screen-module footprint (x<10) and "
                          "1.4 mm below the bezel underside"},
        "R20": {"case": [8.5, 30.0], "bbox": [7.75, 29.60, 9.25, 30.40],
                "z": [18.0, 18.5],
                "to_screen_module_xy": round(10.0 - 9.25, 3),
                "to_bezel_underside_z": round(20.5 - 18.5, 3),
                "verdict": "OK - 0.75 mm left of the screen-module footprint"},
        "verdict": "Q2 / R20 do not clash with the front shell or screen module",
    }
''' + anchor3
s = s.replace(anchor3, extra, 1)

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("written", dst, len(s), "chars")
