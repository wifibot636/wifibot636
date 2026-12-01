import fitz
p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_sch_v0.3.pdf"
doc = fitz.open(p)
print("pages", doc.page_count)
print("rect", doc[0].rect)
pix = doc[0].get_pixmap(dpi=230)
pix.save(r"E:\6_harness\car-edc\hw\_probe\sch_v03_p0.png")
print("saved", pix.width, pix.height)
