# -*- coding: utf-8 -*-
"""_fix_v44_posts.py - move the two carrier posts to (10.4,35.5)/(49.6,35.5)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "build_v4_4.py")
s = io.open(p, encoding="utf-8").read()
old = "POST_XY = [(9.2, 35.5), (50.8, 35.5)]   # outside the panel footprint, clear of FPC"
new = "POST_XY = [(10.4, 35.5), (49.6, 35.5)]   # outside the panel footprint, clear of FPC"
assert old in s
s = s.replace(old, new, 1)
old2 = "CARRIER_TAB_X = [(9.2, 11.8), (48.2, 50.8)]"
new2 = "CARRIER_TAB_X = [(9.2, 11.6), (48.4, 50.8)]"
assert old2 in s
s = s.replace(old2, new2, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("posts moved")
