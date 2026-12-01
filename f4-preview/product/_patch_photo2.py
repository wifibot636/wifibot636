# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_photo_cockpit.py"
s = open(p, encoding="utf-8").read()

start = s.index("def draw_cockpit(")
end = s.index("def hud_overlay(")
new_cockpit = '''def draw_cockpit(im, cluster="round", brake=False):
    d = ImageDraw.Draw(im)
    # 车顶内衬
    d.rectangle([0, 0, W - 1, 6], fill=(12, 13, 16))
    d.rectangle([0, 6, W - 1, 8], fill=(30, 31, 37))
    # A 柱
    d.polygon([(0, 0), (26, 0), (13, 130), (0, 130)], fill=(10, 11, 14))
    d.polygon([(W - 1, 0), (W - 27, 0), (W - 14, 130), (W - 1, 130)], fill=(10, 11, 14))
    d.line([(26, 0), (13, 130)], fill=(46, 48, 57), width=1)
    d.line([(W - 27, 0), (W - 14, 130)], fill=(46, 48, 57), width=1)
    # 后视镜
    d.rounded_rectangle([138, 2, 182, 10], 2, fill=(14, 15, 19), outline=(52, 55, 64))
    d.rectangle([142, 4, 178, 8], fill=(32, 40, 48))
    # 仪表台
    d.rectangle([0, 130, W - 1, H - 1], fill=(20, 21, 26))
    d.line([(0, 130), (W - 1, 130)], fill=(50, 52, 61), width=1)
    d.line([(0, 133), (W - 1, 133)], fill=(30, 32, 39), width=1)
    # 仪表罩 + 黑玻璃
    d.rounded_rectangle([40, 88, 280, 136], 10, fill=(14, 15, 20), outline=(46, 49, 58))
    d.rounded_rectangle([44, 92, 276, 132], 8, fill=(8, 9, 13))
    if cluster == "round":
        # 大转速表（左）
        cx, cy, r = 104, 112, 33
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(84, 88, 102), width=1)
        for k in range(13):
            a = math.radians(-210 + k * 20)
            col = (224, 60, 48) if k >= 9 else (214, 218, 226)
            d.line([cx + math.cos(a) * (r - 7), cy + math.sin(a) * (r - 7),
                    cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2)], fill=col, width=1)
        d.arc([cx - r, cy - r, cx + r, cy + r], -210, 80, fill=(238, 240, 246), width=2)
        d.arc([cx - r, cy - r, cx + r, cy + r], 80, 120, fill=(216, 58, 46), width=3)
        d.text((cx - 9, cy - 9), "7", font=f(F_MONOB, 15), fill=(238, 240, 246))
        d.text((cx - 14, cy + 8), "RPM", font=f(F_MONO, 7), fill=(132, 138, 148))
        # 车速（右大数字）
        d.text((146, 94), "132", font=f(F_MONOB, 30), fill=(242, 233, 216))
        d.text((150, 122), "km/h", font=f(F_MONO, 8), fill=(150, 156, 166))
        # 挡位
        d.text((234, 96), "4", font=f(F_MONOB, 26), fill=(242, 233, 216))
        d.text((232, 122), "GEAR", font=f(F_MONO, 7), fill=(150, 156, 166))
        # 换挡灯
        for i in range(6):
            col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
            d.rectangle([146 + i * 9, 88, 151 + i * 9, 91], fill=col)
    else:
        d.text((52, 94), "132", font=f(F_MONOB, 30), fill=(242, 233, 216))
        d.text((56, 122), "km/h", font=f(F_MONO, 8), fill=(150, 156, 166))
        d.rectangle([122, 104, 236, 109], fill=(38, 40, 48))
        d.rectangle([122, 104, 122 + int(114 * 0.62), 109], fill=(224, 96, 58))
        d.text((122, 111), "RPM", font=f(F_MONO, 7), fill=(132, 138, 148))
        d.text((242, 94), "4", font=f(F_MONOB, 30), fill=(242, 233, 216))
        d.text((240, 122), "GEAR", font=f(F_MONO, 7), fill=(150, 156, 166))
        for i in range(6):
            col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
            d.rectangle([56 + i * 9, 88, 61 + i * 9, 91], fill=col)
    # 方向盘：顶部弧线压住仪表台边，两侧握把
    d.arc([40, 128, 280, 330], 196, 344, fill=(11, 12, 16), width=16)
    d.arc([44, 132, 276, 326], 196, 344, fill=(40, 42, 50), width=3)
    d.arc([54, 142, 266, 316], 200, 340, fill=(22, 23, 30), width=10)
    d.line([(160, 150), (160, 176)], fill=(24, 25, 32), width=13)
    d.line([(104, 146), (142, 158)], fill=(24, 25, 32), width=9)
    d.line([(216, 146), (178, 158)], fill=(24, 25, 32), width=9)
    if brake:
        d.text((60, 140), "BRAKE", font=f(F_MONO, 9), fill=(220, 60, 50))


'''
s = s[:start] + new_cockpit + s[end:]

# 地平线雾更柔和
s = s.replace("for y in range(44, 96):", "for y in range(48, 88):")
s = s.replace("k = max(0.0, 1.0 - abs(y - 66) / 26.0) * 0.75", "k = max(0.0, 1.0 - abs(y - 66) / 22.0) * 0.55")
open(p, "w", encoding="utf-8").write(s)
print("rewritten2")
