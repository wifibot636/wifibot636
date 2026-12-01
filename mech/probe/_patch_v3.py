"""_patch_v3.py - one-shot patch of build_v3.py parameters (speaker fit + z levels)."""
import io
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v3.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, old[:60]
    s = s.replace(old, new, 1)


sub('    Z_CHAMBER_TOP=4.9, Z_LID_TOP=5.9,',
    '    Z_CHAMBER_TOP=5.6, Z_LID_TOP=6.6,')
sub('    Z_POST_BOT=5.9, Z_POST_TOP=16.4, Z_POST_PILOT_BOT=11.0,',
    '    Z_POST_BOT=6.6, Z_POST_TOP=16.4, Z_POST_PILOT_BOT=11.0,')
sub('    SPK_CX=30.0, SPK_CY=9.0, SPK_R=10.0, SPK_DRV_T=3.6,',
    '    SPK_CX=30.0, SPK_CY=13.0, SPK_R=10.0, SPK_DRV_T=4.1,')
sub('    WHL_CX=60.0, WHL_CY=10.0, WHL_CZ=13.5, WHL_R=7.25, WHL_LEN=6.0,',
    '    WHL_CX=60.0, WHL_CY=10.0, WHL_CZ=14.0, WHL_R=7.25, WHL_LEN=6.0,')

old_bands = s[s.index("BACK_BANDS = ["):s.index("]", s.index("BACK_BANDS = [")) + 1]
new_bands = '''BACK_BANDS = [
    (0.0, 1.0, "plate + speaker recess"),
    (1.0, 1.5, "plate + grille holes"),
    (1.5, 5.6, "speaker chamber walls"),
    (5.6, 6.6, "chamber lid"),
    (6.6, 6.95, "walls + posts"),
    (6.95, 10.5, "walls + posts + wheel slot"),
    (10.5, 15.5, "walls + post rings + wheel slot"),
    (15.5, 16.0, "walls + post rings + wheel slot + pwr slot"),
    (16.0, 16.4, "walls + post rings + wheel slot + pwr + usb-c"),
    (16.4, 18.0, "pcb ledge + wheel slot + pwr + usb-c"),
]'''
s = s.replace(old_bands, new_bands, 1)

sub('''    if z < 4.9:
        return m.d(base, m.rect(2.5, 2.5, 57.5, 37.5))
    if z < 5.9:
        return base''',
    '''    if z < 5.6:
        return m.d(base, m.rect(2.5, 2.5, 57.5, 37.5))
    if z < 6.6:
        return base''')
sub('        if z >= 6.25:\n            reg = m.d(reg, wheel_slot())',
    '        if z >= 6.95:\n            reg = m.d(reg, wheel_slot())')

# ---- components
sub('    comp["battery"] = box_center(P["BAT_CX"], P["BAT_CY"], (5.9 + 15.4) / 2,',
    '    comp["battery"] = box_center(P["BAT_CX"], P["BAT_CY"], (6.6 + 16.1) / 2,')
sub('''    comp["speaker"] = cyl_z(P["SPK_CX"], P["SPK_CY"], P["SPK_R"],
                            P["Z_SPK_RECESS"], P["Z_SPK_RECESS"] + P["SPK_DRV_T"])''',
    '''    comp["speaker"] = cyl_z(P["SPK_CX"], P["SPK_CY"], P["SPK_R"],
                            P["Z_BACK_PLATE"], P["Z_BACK_PLATE"] + P["SPK_DRV_T"])''')

# ---- point checks
sub('("back speaker recess open", back, (P["SPK_CX"] + 8.0, P["SPK_CY"], 0.5), False),',
    '("back speaker recess open", back, (P["SPK_CX"] + 8.0, P["SPK_CY"], 0.5), False),')
sub('("back grille hole open", back, (P["SPK_CX"], P["SPK_CY"] + P["GRILLE_R1"], 1.25), False),',
    '("back grille hole open", back, (P["SPK_CX"], P["SPK_CY"] + P["GRILLE_R1"], 1.25), False),')
sub('("back chamber empty", back, (30.0, 25.0, 3.0), False),',
    '("back chamber empty", back, (30.0, 30.0, 3.0), False),')
sub('("back chamber lid solid", back, (30.0, 25.0, 5.4), True),',
    '("back chamber lid solid", back, (30.0, 30.0, 6.1), True),')
sub('("back cavity empty", back, (20.0, 20.0, 10.0), False),',
    '("back cavity empty", back, (20.0, 20.0, 10.0), False),')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
