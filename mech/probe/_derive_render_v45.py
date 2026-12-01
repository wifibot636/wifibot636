# -*- coding: utf-8 -*-
"""_derive_render_v45.py - render_v4_4.py -> render_v4_5.py.

v4.5: carrier 0.9 (z18.20-19.10) + 0.3 compressed foam ring (19.10-19.40).
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "render_v4_4.py")
dst = os.path.join(HERE, "render_v4_5.py")
s = io.open(src, encoding="utf-8").read()


def sub(old, new, count=1):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, count)


sub('"""render_v4_4.py - review renders for the v4.4 screen-bay draft (carrier frame + screws)."""',
    '"""render_v4_5.py - review renders for the v4.5 screen-bay draft (0.9 carrier + compressed foam)."""')
sub('OUT = os.path.join(HERE, "exports", "_draft_v4_4")',
    'OUT = os.path.join(HERE, "exports", "_draft_v4_5")')
sub("CAR_Z0, CAR_Z1 = 18.20, 19.40", "CAR_Z0, CAR_Z1 = 18.20, 19.10\nFOAM_Z0, FOAM_Z1 = 19.10, 19.40")
sub('draft_case_v4_4_A_back_shell.STL', 'draft_case_v4_5_A_back_shell.STL')
sub('draft_case_v4_4_A_front_shell.STL', 'draft_case_v4_5_A_front_shell.STL')
sub('draft_carrier_v4_4.STL', 'draft_carrier_v4_5.STL')
sub('"3D 打印压框 36.4x19.5x1.2（z18.2-19.4）"',
    '"0.9 压框 36.6x19.7（z18.2-19.1）+ 0.3 压缩泡棉"')
sub('draft_render_v4_4_iso.png', 'draft_render_v4_5_iso.png')
sub('draft_render_v4_4_explode.png', 'draft_render_v4_5_explode.png')

# add the foam ring as four thin bars on top of the carrier
sub('    parts["carrier"] = carrier + np.array([0.0, 0.0, dz_carrier])',
    '    parts["carrier"] = carrier + np.array([0.0, 0.0, dz_carrier])\n'
    '    fw = 3.0\n'
    '    fx0, fx1 = CX - 36.6 / 2, CX + 36.6 / 2\n'
    '    fy0, fy1 = CY - 19.7 / 2, CY + 19.7 / 2\n'
    '    foam = [\n'
    '        r40.box_tris(fx0, fy1 - fw, FOAM_Z0 + dz_carrier, fx1, fy1, FOAM_Z1 + dz_carrier),\n'
    '        r40.box_tris(fx0, fy0, FOAM_Z0 + dz_carrier, fx1, fy0 + fw, FOAM_Z1 + dz_carrier),\n'
    '        r40.box_tris(fx0, fy0 + fw, FOAM_Z0 + dz_carrier, fx0 + fw, fy1 - fw, FOAM_Z1 + dz_carrier),\n'
    '        r40.box_tris(fx1 - fw, fy0 + fw, FOAM_Z0 + dz_carrier, fx1, fy1 - fw, FOAM_Z1 + dz_carrier),\n'
    '    ]\n'
    '    parts["foam"] = np.concatenate(foam, axis=0)')
sub('r3.C.setdefault("carrier", "#b9d8b9")',
    'r3.C.setdefault("carrier", "#b9d8b9")\nr3.C.setdefault("foam", "#f0a04b")')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst)
