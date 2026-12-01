import fitz, sys
sys.stdout.reconfigure(encoding='utf-8')
p=r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_pcb_v0.3g-rev6.pdf'
d=fitz.open(p)
print('pages',d.page_count)
for i,pg in enumerate(d):
    r=pg.rect
    txt=pg.get_text().strip().replace('\n',' | ')[:160]
    print(i, 'size', round(r.width,1), round(r.height,1), 'imgs', len(pg.get_images()), 'txt', txt)
