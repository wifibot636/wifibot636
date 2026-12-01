import fitz, os
p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_pcb_v0.3g-rev5.pdf"
d = fitz.open(p)
print("pages", len(d), [ (round(pg.rect.width), round(pg.rect.height)) for pg in d ])
out = r"E:\6_harness\car-edc\hw\_probe"
for i, pg in enumerate(d):
    pix = pg.get_pixmap(dpi=260)
    f = os.path.join(out, "rev5_p%d.png" % i)
    pix.save(f)
    print("saved", f, pix.width, pix.height)