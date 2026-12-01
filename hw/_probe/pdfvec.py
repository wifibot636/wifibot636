import fitz
p=r"E:\6_harness\car-edc\hw\_probe\siq02fvs3.pdf"
doc=fitz.open(p); pg=doc[2]
print("page rect", pg.rect)
dr=pg.get_drawings()
print("paths", len(dr))
# summarize bboxes
import collections
bs=[]
for i,d in enumerate(dr):
    bs.append((i,d["rect"]))
# print largest 40 by area
def area(r): return r.width*r.height
bs2=sorted(bs,key=lambda t:area(t[1]),reverse=True)
for i,r in bs2[:40]:
    print(i, round(r.x0,1),round(r.y0,1),round(r.x1,1),round(r.y1,1),round(r.width,1),round(r.height,1))