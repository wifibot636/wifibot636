# -*- coding: utf-8 -*-
"""_fix_section_v45.py - correct bezel span and fold position."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_section_v45.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new, count=1):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, count)


# bezel only above the panel border zone (window edge 47.30 .. carrier outer 48.30)
sub('''ax.add_patch(Rectangle((WIN_X1 - 3.0, FRAME_Z0), CAR_R_X1 - (WIN_X1 - 3.0),
                       FRAME_Z1 - FRAME_Z0, fc="#dfe6ee", ec="#6b7787", lw=0.9, zorder=2))
ax.add_patch(Rectangle((WIN_X1 - 3.0, FRAME_Z0), 3.0, RELIEF_Z1 - FRAME_Z0,
                       fc="#c9d3df", ec="#6b7787", lw=0.6, hatch="///", zorder=3))
ax.text(WIN_X1 - 2.9, FRAME_Z0 + 0.09, "0.2 遮光让位", fontsize=6.6, va="center", color="#334155", zorder=4)''',
    '''ax.add_patch(Rectangle((WIN_X1, FRAME_Z0), CAR_R_X1 - WIN_X1,
                       FRAME_Z1 - FRAME_Z0, fc="#dfe6ee", ec="#6b7787", lw=0.9, zorder=3))
ax.add_patch(Rectangle((WIN_X1, FRAME_Z0), CAR_R_X1 - WIN_X1, RELIEF_Z1 - FRAME_Z0,
                       fc="#c9d3df", ec="#6b7787", lw=0.6, hatch="///", zorder=4))
ax.text(WIN_X1 + 0.06, FRAME_Z0 + 0.055, "0.2 让位", fontsize=6.2, va="center", color="#334155", zorder=5)''')

# fold at the panel right edge
sub("ax.add_patch(Rectangle((44.35, L1_Z0), (CAR_R_X0 - 0.55) - 44.35, L1_Z1 - L1_Z0,",
    "ax.add_patch(Rectangle((44.35, L1_Z0), (PAN_X1 - 0.55) - 44.35, L1_Z1 - L1_Z0,")
sub("ax.add_patch(Rectangle((44.35, L2_Z0), (CAR_R_X0 - 0.75) - 44.35, L2_Z1 - L2_Z0,",
    "ax.add_patch(Rectangle((CAR_R_X0, L2_Z0), (PAN_X1 - 0.75) - CAR_R_X0, L2_Z1 - L2_Z0,")
sub('''ax.plot([CAR_R_X0 - 0.30 + R * math.sin(t) for t in th],
        [L1_Z0 - R + R * math.cos(t) for t in th],''',
    '''ax.plot([PAN_X1 - 0.55 + R * math.sin(t) for t in th],
        [L1_Z0 - R + R * math.cos(t) for t in th],''')
sub('''ax.plot([CAR_R_X0 - 0.75, CAR_R_X0 + 0.35, 49.30, 49.52, CONN_X0],
        [L2_Z0 + FPC_T / 2, L2_Z0 + FPC_T / 2, MOUTH_Z0 + FPC_T / 2,
         MOUTH_Z0 + FPC_T / 2, MOUTH_Z0 + FPC_T / 2],''',
    '''ax.plot([PAN_X1 - 0.75, CAR_R_X1 + 0.45, 49.30, 49.52, CONN_X0],
        [L2_Z0 + FPC_T / 2, L2_Z0 + FPC_T / 2, MOUTH_Z0 + FPC_T / 2,
         MOUTH_Z0 + FPC_T / 2, MOUTH_Z0 + FPC_T / 2],''')
sub('ax.text(45.35, 20.10, "180° 回折 r0.5", fontsize=7.0, color="#8a5a00", zorder=9)',
    'ax.text(45.60, 19.72, "180° 回折 r0.5（示意）", fontsize=6.8, color="#8a5a00", zorder=9)')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
