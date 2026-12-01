from PIL import Image
im = Image.open(r"E:\6_harness\car-edc\hw\_probe\siq_p3_600.png").convert("L")
W,H = im.size
print("page size", W, H)
px = im.load()
# find dark pixel bounding boxes: simple scan for columns/rows with dark counts
import numpy as np
a = np.array(im)
dark = a < 128
print("dark px", dark.sum())
# locate lower part (FVS3 side view region approx y 1200..1700 in 600dpi? page is 600dpi 4.96x7.01in => W~2976,H~4207)
# print row dark profile summary every 50 rows
rows = dark.sum(axis=1)
cols = dark.sum(axis=0)
for y in range(0,H,100):
    print(y, int(rows[y]))
