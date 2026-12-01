# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_race_cockpit_options.py"
s = open(p, encoding="utf-8").read()
s = s.replace('''    d.text((234, 124), "4", font=f(F_MONOB, 24), fill=(242, 233, 216))
    d.text((232, 152), "GEAR", font=f(F_MONO, 7), fill=(150, 156, 166))
    for i in range(6):
        col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
        d.rectangle([180 + i * 8, 124, 184 + i * 8, 127], fill=col)
    d.rectangle([180, 134, 280, 138], fill=(38, 40, 48))
    d.rectangle([180, 134, 180 + int(100 * 0.62), 138], fill=(224, 96, 58))
    d.text((180, 140), "RPM", font=f(F_MONO, 6), fill=(132, 138, 148))''',
'''    for i in range(6):
        col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
        d.rectangle([186 + i * 9, 124, 190 + i * 9, 127], fill=col)
    d.text((250, 116), "4", font=f(F_MONOB, 28), fill=(242, 233, 216))
    d.text((248, 150), "GEAR", font=f(F_MONO, 7), fill=(150, 156, 166))''')
open(p, "w", encoding="utf-8").write(s)
print("patched2")
