import fitz
p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_sch_rev6.pdf"
d = fitz.open(p)
print("pages", d.page_count)
pix = d[0].get_pixmap(dpi=200)
out = r"E:\6_harness\car-edc\hw\_probe\sch_rev6_p0.png"
pix.save(out)
print("saved", out, pix.width, pix.height)