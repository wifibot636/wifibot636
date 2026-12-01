import fitz
p = r"E:\6_harness\car-edc\hw\_probe\msk12c02_ds.pdf"
d = fitz.open(p)
print("pages", len(d))
for i in range(6, len(d)):
    t = d[i].get_text()
    print("---P%d---" % (i + 1))
    print(t[:3000])
    pix = d[i].get_pixmap(dpi=200)
    out = r"E:\6_harness\car-edc\hw\_probe\msk_p%d.png" % (i + 1)
    pix.save(out)
    print("saved", out, pix.width, pix.height)
