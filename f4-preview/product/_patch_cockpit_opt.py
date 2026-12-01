# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_race_cockpit_options.py"
s = open(p, encoding="utf-8").read()
start = s.index("def cockpit_full(")
end = s.index("def cockpit_light(")
new = '''def cockpit_full(im, brake=False):
    d = ImageDraw.Draw(im)
    draw_pillars(d, top=26, bottom=13, ybot=118, roof=7)
    # 仪表台（从 y=118 开始，仪表集成在台面里）
    d.rectangle([0, 118, W - 1, H - 1], fill=(20, 21, 26))
    d.line([(0, 118), (W - 1, 118)], fill=(52, 54, 63))
    d.line([(0, 121), (W - 1, 121)], fill=(30, 32, 39))
    d.rounded_rectangle([28, 122, 292, 170], 8, fill=(10, 11, 15), outline=(46, 49, 58))
    tach(d, 86, 144, 22)
    d.text((120, 122), "132", font=f(F_MONOB, 26), fill=(242, 233, 216))
    d.text((124, 150), "km/h", font=f(F_MONO, 7), fill=(150, 156, 166))
    d.text((234, 124), "4", font=f(F_MONOB, 24), fill=(242, 233, 216))
    d.text((232, 152), "GEAR", font=f(F_MONO, 7), fill=(150, 156, 166))
    for i in range(6):
        col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
        d.rectangle([180 + i * 8, 124, 184 + i * 8, 127], fill=col)
    d.rectangle([180, 134, 280, 138], fill=(38, 40, 48))
    d.rectangle([180, 134, 180 + int(100 * 0.62), 138], fill=(224, 96, 58))
    d.text((180, 140), "RPM", font=f(F_MONO, 6), fill=(132, 138, 148))
    # 方向盘只露下沿
    d.arc([24, 148, 296, 360], 200, 340, fill=(11, 12, 16), width=15)
    d.arc([28, 152, 292, 356], 200, 340, fill=(40, 42, 50), width=3)
    d.arc([38, 162, 282, 346], 202, 338, fill=(22, 23, 30), width=9)
    d.line([(160, 154), (160, 176)], fill=(24, 25, 32), width=12)
    if brake:
        d.text((34, 124), "BRAKE", font=f(F_MONO, 9), fill=(220, 60, 50))
    return im


'''
s = s[:start] + new + s[end:]
s = s.replace('② 完整座舱 A（概念图方案）', '② 完整座舱 A（仪表集成在仪表台）')
s = s.replace('"路面可视 64..130，66 行；A 柱/车顶/后视镜/圆表/方向盘"',
              '"路面可视 64..118，54 行；A 柱/车顶/后视镜/圆形转速表/方向盘"')
open(p, "w", encoding="utf-8").write(s)
print("patched")
