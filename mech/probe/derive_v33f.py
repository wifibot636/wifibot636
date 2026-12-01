# -*- coding: utf-8 -*-
"""derive_v33f.py - build_v3_3f.py = v3.3e + J1 support pad (only change).

The pad is a 0.9 mm tall shelf under the PCB, just above the J1 board notch:
    x 1.50 .. 7.40 ; y 11.20 .. 12.90 ; z 15.50 .. 16.40  (case frame)
It gives the notched PCB corner a local z support next to the USB-C socket.
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "build_v3_3e.py")
dst = os.path.join(HERE, "build_v3_3f.py")
s = io.open(src, encoding="utf-8").read()

anchor = '''def back_region_e(z):
    """v3.3e back shell: refill the superseded slot inside the wall, cut the new."""
'''
pad_block = '''PAD_X0, PAD_Y0, PAD_X1, PAD_Y1 = 1.50, 11.20, 7.40, 12.90
PAD_Z0, PAD_Z1 = 15.50, 16.40


def _j1_support_pad():
    """0.9 mm shelf right above the J1 board notch (v3.3f)."""
    return m.rect(PAD_X0, PAD_Y0, PAD_X1, PAD_Y1)


def back_region_f(z):
    r = back_region_e(z)
    if PAD_Z0 <= z < PAD_Z1:
        r = m.u(r, _j1_support_pad())
    return r


'''
assert anchor in s
s = s.replace(anchor, pad_block + anchor, 1)

# checks + clearances helpers appended after point_checks()
pc_anchor = "def _open_slot():"
pad_helpers = '''def _pad_checks(back, front):
    """v3.3f: point checks for the J1 support shelf (pad region)."""
    return [
        ("back j1 pad solid (inside pad)", back, (4.5, 12.2, 16.0), True),
        ("back j1 pad below is void", back, (4.5, 12.2, 15.2), False),
        ("back above pad y edge is void", back, (4.5, 13.3, 16.0), False),
        ("back under notch (y<11.1) still void", back, (4.5, 11.0, 16.0), False),
        ("front shell has no pad", front, (4.5, 12.2, 16.0), False),
    ]


def _pad_clearances():
    """v3.3f: gaps around the J1 support shelf (mm, axis-wise AABB gaps)."""
    # hw J1 body envelope from HW_ENV (case x1.5..8.5 / y2.75..10.65 / z18..21.5)
    j1 = (1.5, 2.75, 8.5, 10.65, 18.0, 21.5)
    pad = (PAD_X0, PAD_Y0, PAD_X1, PAD_Y1, PAD_Z0, PAD_Z1)

    def gap(a, b):
        gx = max(0.0, max(a[0], b[0]) - min(a[2], b[2]))
        gy = max(0.0, max(a[1], b[1]) - min(a[3], b[3]))
        gz = max(0.0, max(a[4], b[4]) - min(a[5], b[5]))
        gaps = [g for g in (gx, gy, gz) if g > 0.0]
        return round(min(gaps), 3) if gaps else 0.0

    battery = (8.0, 5.0, 48.0, 35.0, 6.6, 16.1)
    pwr_opening = (-0.5, 12.2, 3.5, 18.2, 17.8, 21.3)
    notch = (2.5, 1.9, 7.4, 11.1, 15.5, 16.4)   # assumed hw notch y1.9..11.1
    return dict(
        j1_support_pad=dict(
            x=[PAD_X0, PAD_X1], y=[PAD_Y0, PAD_Y1], z=[PAD_Z0, PAD_Z1],
            height=round(PAD_Z1 - PAD_Z0, 3),
            top_flush_with_pcb_bottom_z=16.4,
            pad_to_J1_envelope=gap(pad, j1),
            pad_to_battery=gap(pad, battery),
            pad_to_pwr_opening=gap(pad, pwr_opening),
            pad_to_assumed_notch_y=round(PAD_Y0 - notch[3], 3),
            note="pad must stay clear of B-side SMT in x1.50-7.40 / y11.20-12.90; "
                 "if the final J1 notch y-range moves >0.5 mm the pad y must follow",
        ),
        pad_checks_rule=dict(
            notch_corner_r_min=0.5,
            notch_edge_to_j1_pads_min=1.0,
            shell_pad_blocked_area="x1.50-7.40 / y11.20-12.90 on the PCB B side",
        ),
    )


'''
assert pc_anchor in s
s = s.replace(pc_anchor, pad_helpers + pc_anchor, 1)

# use the pad region and the extra checks
s = s.replace("back = m.mesh_solid(back_levels(), back_region_e)",
              "back = m.mesh_solid(back_levels(), back_region_f)", 1)
s = s.replace("for nm, tris, pt, want in point_checks(back, front):",
              "for nm, tris, pt, want in point_checks(back, front) + _pad_checks(back, front):", 1)
s = s.replace("    cl = clearances()\n",
              "    cl = clearances()\n    cl.update(_pad_clearances())\n", 1)

# version / filenames / header
s = s.replace('"version": "v3.3e-msk12c02-opening-cut",',
              '"version": "v3.3f-j1-support-pad",', 1)
s = s.replace('"case_v3_3e_back_shell.STL"', '"case_v3_3f_back_shell.STL"')
s = s.replace('"case_v3_3e_front_shell.STL"', '"case_v3_3f_front_shell.STL"')
s = s.replace('header="car-edc v3.3e final (MSK12C02 opening cut)"',
              'header="car-edc v3.3f (v3.3e + J1 support pad)"', 1)
s = s.replace('os.path.join(OUT, "case_v3_3e_slider_cap.STL")',
              'os.path.join(OUT, "case_v3_3e_slider_cap.STL")', 1)

# report: add the pad block right after the opening_cut block
marker = '    rep["slider_cap"] = {'
pad_report = '''    rep["j1_support_pad"] = dict(
        version="v3.3f",
        geometry={"x": [PAD_X0, PAD_X1], "y": [PAD_Y0, PAD_Y1],
                  "z": [PAD_Z0, PAD_Z1], "height": round(PAD_Z1 - PAD_Z0, 3)},
        purpose="local z-support for the PCB edge next to the J1 sunk USB-C "
                "board notch (9.2 x 4.9 at the left edge); only shell change "
                "compared with v3.3e",
        assumptions={"notch_y": [1.9, 11.1],
                     "notch_x": [2.5, 7.4],
                     "source": "hw布线中间结果 / Lead m02907; final notch "
                               "coordinates pending hw"},
        gating="if the final notch y-range moves more than 0.5 mm, the pad y "
               "range must be moved accordingly and the back shell re-exported",
        pcb_b_side_keep_clear={"x": [1.50, 7.40], "y": [11.20, 12.90],
                               "reason": "pad top is flush with the PCB bottom "
                                         "z16.4 - no bottom-side SMT there"},
    )
'''
assert marker in s
s = s.replace(marker, pad_report + marker, 1)

# keep the slider-cap file name (it is unchanged)
io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("written", dst)
