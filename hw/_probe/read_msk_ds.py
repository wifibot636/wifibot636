import fitz
p = r"E:\6_harness\car-edc\hw\_probe\msk12c02_ds.pdf"
d = fitz.open(p)
print("pages", len(d))
for i in range(min(6, len(d))):
    t = d[i].get_text()
    print("---P%d---" % (i + 1))
    print(t[:2500])
