import fitz
p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_pcb_doc.pdf"
d = fitz.open(p)
print("pages", len(d))
for i in range(len(d)):
    pg = d[i]
    print(i, round(pg.rect.width), round(pg.rect.height), len(pg.get_text()))
for i in [0, 1, 4, 5, 6]:
    d[i].get_pixmap(dpi=170).save(rf"E:\6_harness\car-edc\hw\_probe\pcb_doc_p{i}.png")
print("done")
