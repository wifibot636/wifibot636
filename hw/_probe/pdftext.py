import fitz
p=r"E:\6_harness\car-edc\hw\_probe\siq02fvs3.pdf"
doc=fitz.open(p)
print("pages",len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    print("=== page",i+1,"chars",len(t))
    print(t[:3000])