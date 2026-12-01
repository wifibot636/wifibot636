import fitz, io, sys
p=r"E:\6_harness\car-edc\hw\_probe\siq02fvs3.pdf"
doc=fitz.open(p)
buf=io.StringIO()
for i,pg in enumerate(doc):
    t=pg.get_text()
    buf.write("=== page %d ===\n"% (i+1))
    buf.write(t.replace("\u2126","ohm"))
    # also list drawings bbox hint
open(r"E:\6_harness\car-edc\hw\_probe\siq02fvs3.txt","w",encoding="utf-8").write(buf.getvalue())
print("written", len(buf.getvalue()))
# render pages to png for visual dimension reading
for i,pg in enumerate(doc):
    pix=pg.get_pixmap(dpi=200)
    fn=r"E:\6_harness\car-edc\hw\_probe\siq_p%d.png"% (i+1)
    pix.save(fn)
    print(fn, pix.width, pix.height)