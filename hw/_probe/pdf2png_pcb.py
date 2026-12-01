import fitz, os
p=r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_pcb_doc.pdf"
d=fitz.open(p)
print("pages",len(d))
for i in range(min(len(d),6)):
    pg=d[i]
    print(i, pg.rect, len(pg.get_text()))
    pix=pg.get_pixmap(dpi=150)
    pix.save(rf"E:\6_harness\car-edc\hw\_probe\pcb_doc_p{i}.png")
print("ok")
