import fitz
doc = fitz.open(r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_sch.pdf")
print("pages", doc.page_count)
for i, p in enumerate(doc):
    print(i, p.rect)
    pix = p.get_pixmap(dpi=220)
    pix.save(r"E:\6_harness\car-edc\hw\_probe\sch_pdf_p%d.png" % i)
    print("saved", pix.width, pix.height)