import fitz
p=r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_pcb_doc.pdf"
d=fitz.open(p)
for i in [0,1,4,5]:
    t=d[i].get_text().replace("\n"," | ")
    print(i, repr(t[:160]))