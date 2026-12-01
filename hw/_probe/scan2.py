from PIL import Image
import numpy as np
im = Image.open(r"E:\6_harness\car-edc\hw\_probe\siq_p3_600.png").convert("L")
a = np.array(im); dark = a < 128
# FVS3 side view crop (600dpi): approximate x 2800..4300, y 4000..6700
sub = dark[4000:6700, 2800:4300]
rows = sub.sum(axis=1); cols = sub.sum(axis=0)
def runs(v, thr):
    out=[]; s=None
    for i,x in enumerate(v):
        if x>thr and s is None: s=i
        elif x<=thr and s is not None: out.append((s,i-1)); s=None
    if s is not None: out.append((s,len(v)-1))
    return out
print("row runs>5:", runs(rows,5)[:20])
print("col runs>5:", runs(cols,5)[:20])
