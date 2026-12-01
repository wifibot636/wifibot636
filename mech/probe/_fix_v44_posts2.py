# -*- coding: utf-8 -*-
"""_fix_v44_posts2.py - widen carrier tabs so the dia3.6 counterbore fits."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

p = os.path.join(HERE, "build_v4_4.py")
s = io.open(p, encoding="utf-8").read()
pairs = [
    ("POST_XY = [(10.4, 35.5), (49.6, 35.5)]", "POST_XY = [(10.2, 35.5), (49.8, 35.5)]"),
    ("CARRIER_TAB_X = [(9.2, 11.6), (48.4, 50.8)]",
     "CARRIER_TAB_X = [(8.0, 12.4), (47.6, 52.0)]"),
]
for old, new in pairs:
    assert old in s, old
    s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)

p2 = os.path.join(HERE, "build_carrier_v4_4.py")
s2 = io.open(p2, encoding="utf-8").read()
pairs2 = [
    ("TABS = [(9.2, 34.0, 11.6, 37.0), (48.4, 34.0, 50.8, 37.0)]",
     "TABS = [(8.0, 34.0, 12.4, 37.0), (47.6, 34.0, 52.0, 37.0)]"),
    ("POSTS = [(10.4, 35.5), (49.6, 35.5)]", "POSTS = [(10.2, 35.5), (49.8, 35.5)]"),
    ('("carrier tab solid", (10.0, 35.5, 19.0), True),',
     '("carrier tab solid", (8.7, 34.5, 19.0), True),'),
    ('("carrier screw hole void", (10.4, 35.5, 19.0), False),',
     '("carrier screw hole void", (10.2, 35.5, 19.0), False),'),
    ('("carrier counterbore void (bottom)", (10.4, 36.6, 18.4), False),',
     '("carrier counterbore void (bottom)", (10.2, 36.8, 18.4), False),'),
]
for old, new in pairs2:
    assert old in s2, old
    s2 = s2.replace(old, new, 1)
io.open(p2, "w", encoding="utf-8", newline="\n").write(s2)
print("patched tabs/posts")
