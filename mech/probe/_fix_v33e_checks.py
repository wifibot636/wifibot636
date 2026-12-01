# -*- coding: utf-8 -*-
"""_fix_v33e_checks.py - replace the inherited slot checks in build_v3_3e.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v3_3e.py")
s = io.open(p, encoding="utf-8").read()

old = '''def point_checks(back, front):
    checks = b32.point_checks(back, front)
    checks += ['''
new = '''def point_checks(back, front):
    checks = [c for c in b32.point_checks(back, front)
              if c[0] not in ("back pwr slot open", "front pwr slot open")]
    checks += [
        ("back old slot now refilled", back, (0.7, 14.0, 16.5), True),
        ("back power opening open", back, (0.7, 15.2, 17.9), False),
        ("back wall below opening solid", back, (0.7, 15.2, 16.5), True),
        ("front power opening open", front, (0.7, 15.2, 19.5), False),
        ("front frame above opening solid", front, (1.0, 15.2, 21.7), True),'''
if old not in s:
    print("WARN point_checks header not found")
else:
    s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
