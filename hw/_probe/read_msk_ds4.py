import fitz
p = r"E:\6_harness\car-edc\hw\_probe\msk12c02_ds.pdf"
d = fitz.open(p)
for i in [3, 4, 5]:
    pix = d[i].get_pixmap(dpi=200)
    out = r"E:\6_harness\car-edc\hw\_probe\msk_p%d.png" % (i + 1)
    pix.save(out)
    print("saved", out, pix.width, pix.height)
