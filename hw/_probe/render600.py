import fitz
p=r"E:\6_harness\car-edc\hw\_probe\siq02fvs3.pdf"
doc=fitz.open(p)
pg=doc[2]
pix=pg.get_pixmap(dpi=600)
fn=r"E:\6_harness\car-edc\hw\_probe\siq_p3_600.png"
pix.save(fn)
print(fn,pix.width,pix.height)
from PIL import Image
im=Image.open(fn)
W,H=im.size
# lower half views: side view (d) approx x 0.55-0.78 W, y 0.58-0.85 H ; view (e) x 0.72-0.99
im.crop((int(0.52*W),int(0.55*H),int(0.75*W),int(0.86*H))).save(r"E:\6_harness\car-edc\hw\_probe\siq_hi_side.png")
im.crop((int(0.70*W),int(0.55*H),int(0.99*W),int(0.86*H))).save(r"E:\6_harness\car-edc\hw\_probe\siq_hi_axis.png")
print("crops ok", W, H)