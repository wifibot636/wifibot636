"""_patch_bmap.py - add the battery connector (J6) row to make_board_map.py."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_board_map.py")
s = io.open(p, encoding="utf-8").read()
old = '''        ("Deck opening", 30.0, 9.5, "front",'''
new = '''        ("Battery J6 (rec.)", 18.0, 36.5, "back", "JST 1.25 or 2 pin 2.0 mm "
         "on the PCB back side just above the battery; wire 8 mm", ""),
        ("Deck opening", 30.0, 9.5, "front",'''
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
