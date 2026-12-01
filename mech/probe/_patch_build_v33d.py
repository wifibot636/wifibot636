"""_patch_build_v33d.py - derive build_v3_3d.py from build_v3_3c.py.

v3.3d = envelope/collision update only (per Lead m02511):
  * SW1 is now C319013 SS-12D10L3 (SPDT 3A, body 12.7 x 6.7 x 6.4, lever 3 mm,
    THT 3 pins).  Envelope: x 2.5..9.2 (inward reach), y 11.15..23.85,
    z 18..22 **tentative** (hw is checking the mounting: a 6.4 mm tall body on
    the PCB top face at z18 would reach z24.4 > 22, so it may move / change).
  * Left-wall power-switch opening: 13.0 (along y) x 6.5 (along z) at
    y 11.0..24.0, z 15.0..21.5 (Lead m02511).  The shell STL is NOT re-cut yet
    because the switch z placement is pending; the opening spec is recorded in
    the report and template only.
  * Encoder envelope = rot90 body + pad ring r7.8 (was r7.72 fine check; the
    ring radius is recorded as 7.8 and the 4 pads stay as collision boxes).
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "build_v3_3c.py")
DST = os.path.join(HERE, "build_v3_3d.py")

s = io.open(SRC, encoding="utf-8").read()
subs = []


def sub(old, new):
    subs.append((old, new))


# --- SW1 envelope: real part + tentative z -------------------------------
sub('''    # SW1 real part is SS12D00G3_C50377147: body 8.8 x 3.8 (NOT 13 x 6);
    # hw is switching to a 1 A part -> envelope is provisional.
    "SW1_power_slide_A": dict(bbox=(1.5, 9.6, 6.3, 18.4), z=(18.0, 23.0),
                              source="hw-eda v0.3g variant A: 13 mm along y, "
                                     "body inward only 3.8 -> x<=6.3, body "
                                     "8.8 spans y9.6..18.4, z18..23 (1 A "
                                     "replacement pending)"),
}''',
    '''    # Lead m02479/m02468: SW1 = C319013 SS-12D10L3 (SPDT 3 A, body
    # 12.7 x 6.7 x 6.4, lever 3 mm, THT 3 pins).  Body inward reach x<=9.2;
    # body spans y11.15..23.85 (12.7 along y, travel along y ~2 mm).
    # z is TENTATIVE: a 6.4 mm tall body on the PCB top plane (z18) would
    # reach z24.4 > 22, so hw is checking back-mounting / a lower part.
    "SW1_power_slide_C319013": dict(
        bbox=(2.5, 11.15, 9.2, 23.85), z=(18.0, 22.0),
        source="Lead m02479: C319013 SS-12D10L3 body 12.7(y) x 6.7(x) x 6.4(z), "
               "inward x<=9.2, body y11.15..23.85; z18..22 is a TENTATIVE "
               "envelope (z placement pending hw answer, see risk note)"),
    "SW1_body_z_pending": dict(
        bbox=(2.5, 11.15, 9.2, 23.85), z=(0.0, 0.0),
        source="marker entry: SW1 z placement NOT confirmed (6.4 mm body on "
               "PCB top z18 -> z24.4 > 22 total thickness)"),
}''')

# --- encoder ring radius 7.8 -------------------------------------------
sub('"encoder_pads": "ring r7.72, case x25.97, y4.70/7.23/10.17/12.70",',
    '"encoder_pads": "ring r7.8 (hw pad ring 7.72), case x25.97, "\n'
    '                             "y4.70/7.23/10.17/12.70",')
sub('"sw1": "SS12D00G3 body 8.8x3.8; 1 A replacement pending, envelope "\n'
    '                   "provisional (variant A: inward 3.8 -> x<=6.3)",',
    '"sw1": "C319013 SS-12D10L3 12.7x6.7x6.4, inward x<=9.2, "\n'
    '                   "body y11.15..23.85; z18..22 TENTATIVE - z placement "\n'
    '                   "pending hw confirmation",')

# --- power-switch opening spec (recorded only, STL not re-cut yet) ------
sub('''        "envelope_update": {''',
    '''        "power_switch_opening": {
            "spec": "13.0 (along y) x 6.5 (along z) at case y11.0..24.0, "
                    "z15.0..21.5 (Lead m02511)",
            "status": "RECORDED ONLY - shell STL not re-cut yet, because the "
                      "switch z placement is pending hw confirmation",
            "old_spec": "13 x 6 at case y11..17 (model had a 4x4 cut at "
                        "y12..16 / z15.5..19.5)",
        },
        "envelope_update": {''')

# --- version / output names -------------------------------------------
sub('"version": "v3.3c-envelope-update-pads-ring"',
    '"version": "v3.3d-sw1-C319013-envelope"')
sub('case_v3_3c_back_shell.STL', 'case_v3_3d_back_shell.STL')
sub('case_v3_3c_front_shell.STL', 'case_v3_3d_front_shell.STL')
sub('v3_3c_components.npz', 'v3_3d_components.npz')
sub('build_v3_3c_report.json', 'build_v3_3d_report.json')
sub('car-edc v3.3c review (left dial)', 'car-edc v3.3d review (left dial)')

for old, new in subs:
    assert old in s, "pattern not found: %r" % old[:80]
    s = s.replace(old, new)

s = s.replace("build_v3_3c.py - car-edc V3.3c", "build_v3_3d.py - car-edc V3.3d", 1)
io.open(DST, "w", encoding="utf-8", newline="\n").write(s)
print("written", DST, len(s), "chars")
