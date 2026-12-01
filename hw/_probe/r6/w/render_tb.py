# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
import fitz
EXP = r'E:\6_harness\car-edc\hw\car-edc-hw-v1\exports'
src = EXP + r'\car-edc-hw-v1_pcb_v0.3g-rev6.pdf'
d = fitz.open(src)
print('pages', d.page_count)
for i, pg in enumerate(d):
    print(i, round(pg.rect.width, 1), round(pg.rect.height, 1))
for page, name in ((0, 'top'), (1, 'bottom')):
    pix = d[page].get_pixmap(dpi=260)
    out = EXP + r'\car-edc-hw-v1_pcb_%s_v0.3g-rev6.png' % name
    pix.save(out)
    print('saved', out, pix.width, pix.height)
