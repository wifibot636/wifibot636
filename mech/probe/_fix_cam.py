"""_fix_cam.py - one-shot patch: fix the mirrored x axis of the STL renderer."""
import io
import os

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render_case.py")
s = io.open(p, encoding="utf-8").read()
old = """    right = np.cross(view, up_world)
    right /= np.linalg.norm(right)
    up = np.cross(right, view)"""
new = """    right = np.cross(up_world, view)
    right /= np.linalg.norm(right)
    up = np.cross(view, right)"""
assert old in s
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", p)
