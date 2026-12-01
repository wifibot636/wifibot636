import fitz
p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_pcb_v0.3g-rev6.pdf"
d = fitz.open(p)
print("pages", len(d))
for i in range(len(d)):
    print(i, round(d[i].rect.width, 1), round(d[i].rect.height, 1))
for i in [0, 1]:
    pix = d[i].get_pixmap(dpi=200)
    out = r"E:\6_harness\car-edc\hw\_probe\rev6_p%d.png" % i
    pix.save(out)
    print("saved", out, pix.width, pix.height)
