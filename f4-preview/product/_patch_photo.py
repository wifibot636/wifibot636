# -*- coding: utf-8 -*-
import re
p = r"E:\6_harness\car-edc\f4-preview\product\render_photo_cockpit.py"
s = open(p, encoding="utf-8").read()

start = s.index("def draw_cockpit(")
end = s.index("def hud_overlay(")
new_cockpit = '''def draw_cockpit(im, cluster="round", brake=False):
    d = ImageDraw.Draw(im)
    # 车顶内衬
    d.rectangle([0, 0, W - 1, 6], fill=(12, 13, 16))
    d.rectangle([0, 6, W - 1, 8], fill=(30, 31, 37))
    # A 柱（细一点）
    d.polygon([(0, 0), (30, 0), (16, 128), (0, 128)], fill=(10, 11, 14))
    d.polygon([(W - 1, 0), (W - 31, 0), (W - 17, 128), (W - 1, 128)], fill=(10, 11, 14))
    d.line([(30, 0), (16, 128)], fill=(46, 48, 57), width=1)
    d.line([(W - 31, 0), (W - 17, 128)], fill=(46, 48, 57), width=1)
    # 后视镜
    d.rounded_rectangle([138, 2, 182, 10], 2, fill=(14, 15, 19), outline=(52, 55, 64))
    d.rectangle([142, 4, 178, 8], fill=(32, 40, 48))
    # 仪表台
    d.rectangle([0, 126, W - 1, H - 1], fill=(20, 21, 26))
    d.line([(0, 126), (W - 1, 126)], fill=(48, 50, 59), width=1)
    d.line([(0, 129), (W - 1, 129)], fill=(30, 32, 39), width=1)
    # 仪表罩
    d.rounded_rectangle([52, 96, 268, 128], 10, fill=(15, 16, 21), outline=(44, 47, 56))
    d.rounded_rectangle([56, 100, 264, 126], 8, fill=(9, 10, 14))
    if cluster == "round":
        # 左转速表
        cx, cy, r = 106, 122, 24
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(78, 82, 96), width=1)
        for k in range(13):
            a = math.radians(-210 + k * 20)
            x0 = cx + math.cos(a) * (r - 6)
            y0 = cy + math.sin(a) * (r - 6)
            x1 = cx + math.cos(a) * (r - 2)
            y1 = cy + math.sin(a) * (r - 2)
            d.line([x0, y0, x1, y1], fill=(210, 214, 222) if k < 9 else (220, 60, 50), width=1)
        d.arc([cx - r, cy - r, cx + r, cy + r], -210, 80, fill=(236, 238, 244), width=2)
        d.arc([cx - r, cy - r, cx + r, cy + r], 80, 120, fill=(214, 58, 46), width=3)
        d.text((cx - 10, cy - 4), "7", font=f(F_MONOB, 14), fill=(236, 238, 244))
        d.text((cx - 12, cy + 8), "x1000", font=f(F_MONO, 6), fill=(120, 126, 136))
        # 右车速
        cx2, cy2, r2 = 214, 122, 24
        d.ellipse([cx2 - r2, cy2 - r2, cx2 + r2, cy2 + r2], outline=(78, 82, 96), width=1)
        d.text((cx2 - 24, cy2 - 12), "132", font=f(F_MONOB, 20), fill=(242, 233, 216))
        d.text((cx2 - 12, cy2 + 8), "km/h", font=f(F_MONO, 7), fill=(140, 146, 156))
        # 中央挡位
        d.text((152, 108), "4", font=f(F_MONOB, 20), fill=(242, 233, 216))
        d.text((150, 130), "GEAR", font=f(F_MONO, 6), fill=(140, 146, 156))
        # 换挡灯
        for i in range(7):
            col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
            d.rectangle([136 + i * 9, 100, 141 + i * 9, 103], fill=col)
    else:
        d.rounded_rectangle([58, 100, 262, 124], 6, fill=(10, 11, 15), outline=(52, 55, 64))
        d.text((64, 102), "132", font=f(F_MONOB, 24), fill=(242, 233, 216))
        d.text((66, 116), "km/h", font=f(F_MONO, 7), fill=(140, 146, 156))
        d.rectangle([108, 108, 230, 112], fill=(40, 42, 50))
        d.rectangle([108, 108, 108 + int(122 * 0.64), 112], fill=(224, 96, 58))
        d.text((108, 113), "RPM", font=f(F_MONO, 6), fill=(120, 126, 136))
        d.text((238, 102), "4", font=f(F_MONOB, 24), fill=(242, 233, 216))
        d.text((236, 116), "GEAR", font=f(F_MONO, 6), fill=(140, 146, 156))
        for i in range(7):
            col = (96, 220, 110) if i < 3 else ((250, 190, 60) if i < 5 else (230, 60, 50))
            d.rectangle([62 + i * 8, 100, 67 + i * 8, 103], fill=col)
    # 方向盘：只露下沿 + 两侧握把（压住仪表台最下方）
    d.arc([56, 118, 264, 300], 205, 335, fill=(11, 12, 16), width=15)
    d.arc([60, 122, 260, 296], 205, 335, fill=(38, 40, 48), width=3)
    d.arc([68, 130, 252, 288], 208, 332, fill=(22, 23, 30), width=9)
    d.line([(160, 150), (160, 176)], fill=(24, 25, 32), width=12)
    d.line([(112, 140), (144, 154)], fill=(24, 25, 32), width=9)
    d.line([(208, 140), (176, 154)], fill=(24, 25, 32), width=9)
    if brake:
        d.text((64, 134), "BRAKE", font=f(F_MONO, 9), fill=(220, 60, 50))


'''
s = s[:start] + new_cockpit + s[end:]

# hud_overlay：只留最底部一条淡渐变
start = s.index("def hud_overlay(")
end = s.index("def frame(")
new_hud = '''def hud_overlay(im2):
    ov = Image.new("RGBA", im2.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for yy in range(164 * 2, H * 2):
        a = int(200 * (yy - 164 * 2) / (H * 2 - 164 * 2))
        od.rectangle([0, yy, W * 2, yy], fill=(6, 7, 10, a))
    im2.alpha_composite(ov)
    return im2


'''
s = s[:start] + new_hud + s[end:]

# frame：照片后加地平线雾，让照片融进道路
old = '''    if photo:
        band = photo_band(photo, 0.0, sat=(0.9 if quant == "565" else 0.75), quant=quant)
        im.paste(band, (0, 0))
        fog = sample_horizon(band)
'''
new = '''    if photo:
        band = photo_band(photo, 0.0, sat=(0.9 if quant == "565" else 0.75), quant=quant)
        im.paste(band, (0, 0))
        fog = sample_horizon(band)
        px = im.load()
        for y in range(44, 96):
            k = max(0.0, 1.0 - abs(y - 66) / 26.0) * 0.75
            for x in range(W):
                r, g, b = px[x, y]
                px[x, y] = (int(r + (fog[0] - r) * k), int(g + (fog[1] - g) * k), int(b + (fog[2] - b) * k))
'''
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("rewritten")
