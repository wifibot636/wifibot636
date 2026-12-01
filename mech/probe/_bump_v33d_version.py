# -*- coding: utf-8 -*-
"""_bump_v33d_version.py - report version string -> 2a switch."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for name in ("build_v3_3d.py",):
    p = os.path.join(HERE, name)
    s = io.open(p, encoding="utf-8").read()
    old = '"version": "v3.3d-sw1-C319013-envelope",'
    new = '"version": "v3.3d-sw1-2a-K3-1203S-E1",'
    if old in s:
        s = s.replace(old, new, 1)
        io.open(p, "w", encoding="utf-8", newline="\n").write(s)
        print("patched", name)
    else:
        print("WARN version string not found in", name)
