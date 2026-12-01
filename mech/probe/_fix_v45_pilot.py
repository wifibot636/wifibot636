# -*- coding: utf-8 -*-
"""_fix_v45_pilot.py - pilot holes must stop at PILOT_Z1 (blind, 0.1 skin).

Before: `if z >= POST_Z0: r = u(r, posts()); r = d(r, post_pilots())`
        -> pilot cut through the bezel and the 22.0 top face.
After:  pilot subtracted only for POST_Z0 <= z < PILOT_Z1, leaving a 0.1 skin.
"""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v4_5.py")
s = io.open(p, encoding="utf-8").read()

old = """        if z >= POST_Z0:
            r = m.u(r, posts())
            r = m.d(r, post_pilots())"""
new = """        if z >= POST_Z0:
            r = m.u(r, posts())
        if POST_Z0 <= z < PILOT_Z1:
            r = m.d(r, post_pilots())"""
assert old in s, "post/pilot block not found"
s = s.replace(old, new, 1)

# add pilot checks right after the "front screw hole open" check line
anchor = '("front screw hole open", front_A, (4.7, 36.0, 21.2), False),'
extra = anchor + """
        ("post pilot open (carrier screw)", front_A, (10.2, 35.5, 21.5), False),
        ("post pilot skin solid (0.1)", front_A, (10.2, 35.5, 21.95), True),"""
if anchor in s and "post pilot open" not in s:
    s = s.replace(anchor, extra, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched pilot logic")
