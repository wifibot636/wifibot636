# -*- coding: utf-8 -*-
"""B1 顶部扳机 vs B2 左侧拇指滑杆：正面 + 侧面剖视 + 对比表（60×40×18 方案 B）"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = r"E:\6_harness\car-edc\f4-preview\render_b1_b2.png"
SC = 15  # px / mm  （正面）


def font(sz, bold=False):
    for name in (["msyhbd.ttc", "msyh.ttc", "simhei.ttf"] if bold else ["msyh.ttc", "simhei.ttf"]):
        try:
            return ImageFont.truetype(name, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def front(d, x0, y0, mode):
    FW, FH = 60 * SC, 40 * SC
    rr(d, [x0, y0, x0 + FW, y0 + FH], int(4 * SC), fill=(34, 37, 44), outline=(70, 74, 86), width=2)
    rr(d, [x0 + 1, y0 + 1, x0 + FW - 1, y0 + FH - 1], int(4 * SC), outline=(52, 56, 66), width=1)
    # 屏幕
    sx, sy, sw, sh = x0 + int(12.75 * SC), y0 + int(3.5 * SC), int(34.5 * SC), int(18.5 * SC)
    rr(d, [sx, sy, sx + sw, sy + sh], 4, fill=(2, 3, 5), outline=(58, 62, 72), width=2)
    rr(d, [sx + 2, sy + 2, sx + sw - 2, sy + sh - 2], 3, fill=(8, 13, 20))
    f = font(11)
    d.text((sx + 8, sy + 6), "VC 320x172", font=f, fill=(70, 78, 92))
    d.line([sx + 8, sy + 24, sx + sw - 8, sy + 34], fill=(120, 128, 140), width=1)
    # 转向拨杆（左）
    d.text((x0 + int(9.0 * SC), y0 + int(33.0 * SC)), "转向拨杆", font=font(12), fill=(150, 154, 166))
    d.ellipse([x0 + int(10.4 * SC), y0 + int(29.4 * SC), x0 + int(11.6 * SC), y0 + int(30.6 * SC)], fill=(150, 154, 166))
    d.line([x0 + int(11.0 * SC), y0 + int(30.0 * SC), x0 + int(11.0 * SC), y0 + int(24.5 * SC)], fill=(170, 174, 186), width=max(2, SC))
    d.ellipse([x0 + int(10.6 * SC), y0 + int(24.0 * SC), x0 + int(11.4 * SC), y0 + int(25.0 * SC)], fill=(190, 194, 204))
    # 刹车（中）
    bx = x0 + int(23 * SC)
    rr(d, [bx, y0 + int(30 * SC), bx + int(13 * SC), y0 + int(35.4 * SC)], int(2.7 * SC), fill=(44, 48, 57), outline=(80, 85, 96), width=2)
    d.text((bx + int(2.0 * SC), y0 + int(32.3 * SC)), "BRAKE", font=font(11), fill=(150, 154, 166))
    # 点火（右）
    cx, cy = x0 + int(49 * SC), y0 + int(33.0 * SC)
    d.ellipse([cx - int(4.6 * SC), cy - int(4.6 * SC), cx + int(4.6 * SC), cy + int(4.6 * SC)], fill=(40, 44, 52), outline=(96, 100, 112), width=2)
    d.ellipse([cx - int(3.4 * SC), cy - int(3.4 * SC), cx + int(3.4 * SC), cy + int(3.4 * SC)], fill=(58, 63, 73), outline=(120, 126, 138), width=1)
    d.text((cx - 20, cy - 7), "START", font=font(11), fill=(210, 214, 222))
    d.text((cx - 22, cy + int(5.2 * SC)), "护圈点火", font=font(12), fill=(150, 154, 166))
    # 顶部/左侧 油门
    if mode == "B1":
        tx = x0 + int(26 * SC)
        rr(d, [tx, y0 - int(7 * SC), tx + int(8 * SC), y0 + int(2 * SC)], 3, fill=(52, 57, 67), outline=(96, 101, 112), width=2)
        for i in range(4):
            d.line([tx + 4 + i * 8, y0 - int(6 * SC), tx + 4 + i * 8, y0 - int(1.5 * SC)], fill=(84, 90, 101), width=2)
        d.text((tx - 26, y0 - int(10.5 * SC)), "扳机·油门（凸出 7mm）", font=font(12), fill=(196, 200, 210))
    else:
        # 左侧滑杆槽
        sx2 = x0 + int(2.0 * SC)
        d.rounded_rectangle([sx2, y0 + int(24 * SC), sx2 + int(2.6 * SC), y0 + int(36 * SC)], radius=4, fill=(12, 15, 20), outline=(70, 75, 86), width=1)
        d.rounded_rectangle([sx2 + int(0.2 * SC), y0 + int(28.8 * SC), sx2 + int(2.4 * SC), y0 + int(31.2 * SC)], radius=3, fill=(96, 102, 114), outline=(140, 146, 158), width=1)
        d.text((x0 + int(5.5 * SC), y0 + int(20.5 * SC)), "拇指滑杆（侧面）", font=font(12), fill=(196, 200, 210))


def side(d, x0, y0, mode):
    L, T = 60 * SC, 18 * SC
    rr(d, [x0, y0, x0 + L, y0 + T], int(3.5 * SC), fill=(30, 33, 39), outline=(80, 84, 96), width=2)
    d.line([x0 + 2, y0 + 3, x0 + L - 2, y0 + 3], fill=(70, 74, 86), width=1)
    d.text((x0 + 6, y0 + 5), "侧面剖视", font=font(11), fill=(120, 126, 140))
    d.text((x0 + L - 150, y0 + T + 6), "厚 18mm", font=font(12), fill=(150, 154, 166))
    # 屏幕位置
    d.line([x0 + int(12.75 * SC), y0 + 2, x0 + int(47.25 * SC), y0 + 2], fill=(70, 78, 96), width=4)
    if mode == "B1":
        tx = x0 + int(26 * SC)
        d.polygon([(tx, y0), (tx + int(7 * SC), y0 - int(7 * SC)), (tx + int(11 * SC), y0 - int(7 * SC)), (tx + int(11 * SC), y0 + 2), (tx + int(2 * SC), y0 + 2)], fill=(56, 61, 71), outline=(110, 116, 128))
        d.line([(tx + int(2 * SC), y0 + int(2 * SC)), (tx + int(6 * SC), y0 + int(2 * SC))], fill=(150, 156, 168), width=2)
        d.text((tx + 6, y0 - int(10 * SC)), "扳机 7mm 凸出", font=font(12), fill=(205, 210, 220))
        # 弹簧/霍尔示意
        for i in range(6):
            d.line([tx + int(2 * SC) + i * 9, y0 + int(4 * SC), tx + int(2 * SC) + i * 9 + 5, y0 + int(7 * SC)], fill=(96, 102, 114), width=1)
        d.text((tx - int(8 * SC), y0 + int(9 * SC)), "霍尔 + 磁铁", font=font(11), fill=(130, 136, 150))
    else:
        sx = x0 + int(1.0 * SC)
        rr(d, [sx - int(1 * SC), y0 + int(5 * SC), sx + int(3 * SC), y0 + int(13 * SC)], 4, fill=(12, 15, 20), outline=(76, 82, 94), width=2)
        d.rounded_rectangle([sx - int(1.8 * SC), y0 + int(8.3 * SC), sx + int(0.6 * SC), y0 + int(9.7 * SC)], radius=3, fill=(150, 156, 168), outline=(200, 206, 216))
        d.text((sx + int(4 * SC), y0 + int(20 * SC)), "滑杆：沉入 1.8mm，行程 10mm", font=font(12), fill=(205, 210, 220))
        d.line([sx + int(1.2 * SC), y0 + int(7 * SC), sx + int(1.2 * SC), y0 + int(11 * SC)], fill=(96, 102, 114), width=1)


def table(d, x0, y0, W):
    rows = [
        ("手感 / 汽车感", "★★★★★  真实油门行程与阻力", "★★★☆  接近推子，略轻"),
        ("口袋 / EDC", "差：顶部凸 7mm，容易勾挂", "好：平齐，外面只露 0.8mm 滑块"),
        ("结构影响", "顶部通腔 + 密封，PCB 顶部让位", "左侧开槽 + 导轨，PCB 左侧让位"),
        ("固件", "ADC 读霍尔，磁铁呈弧线运动", "ADC 读霍尔，磁铁直线运动（更线性）"),
        ("BOM 增量", "≈¥2~4（霍尔+磁铁+弹簧+打印件）", "≈¥3~5（滑杆+导轨+霍尔+磁铁）"),
        ("耐用 / 防尘", "开口朝上，易进灰；结构简单", "侧面开口可加挡片，导轨耐磨要求高"),
        ("推荐场景", "放桌上/掌机，优先手感", "随身 EDC，优先不勾口袋"),
    ]
    f1, f2 = font(15, True), font(14)
    d.text((x0, y0), "B1 顶部扳机 vs B2 左侧拇指滑杆", font=font(22, True), fill=(232, 236, 244))
    y = y0 + 40
    d.text((x0, y), "对比项", font=f1, fill=(150, 156, 168))
    d.text((x0 + 200, y), "B1 顶部扳机", font=f1, fill=(150, 156, 168))
    d.text((x0 + 780, y), "B2 左侧拇指滑杆", font=f1, fill=(150, 156, 168))
    y += 30
    for i, (k, a, b) in enumerate(rows):
        d.text((x0, y), k, font=f1, fill=(206, 210, 220))
        d.text((x0 + 200, y), a, font=f2, fill=(178, 182, 192))
        d.text((x0 + 780, y), b, font=f2, fill=(178, 182, 192))
        y += 26
        d.line([x0, y - 6, x0 + 1160, y - 6], fill=(46, 50, 58), width=1)


def main():
    W, H = 2600, 1640
    im = Image.new("RGB", (W, H), (17, 19, 24))
    d = ImageDraw.Draw(im)
    d.text((50, 36), "B 方案 · 油门形态两选（B1 顶部扳机 / B2 左侧滑杆）", font=font(34, True), fill=(238, 241, 248))
    d.text((50, 84), "机身 60×40×18mm（含喇叭腔建议 +2mm → 20mm）· 1.47\" 320×172 · 油门均为 SS49E 非接触霍尔", font=font(16), fill=(150, 156, 168))

    y0 = 300
    d.text((50, y0 - 26), "B1", font=font(20, True), fill=(214, 218, 228))
    front(d, 50, y0, "B1")
    side(d, 50, y0 + 40 * SC + 140, "B1")

    d.text((50 + 60 * SC + 90, y0 - 26), "B2", font=font(20, True), fill=(214, 218, 228))
    front(d, 50 + 60 * SC + 90, y0, "B2")
    side(d, 50 + 60 * SC + 90, y0 + 40 * SC + 140, "B2")

    table(d, 50, y0 + 40 * SC + 140 + 18 * SC + 70, W - 100)
    d.text((50, H - 30), "示意效果，尺寸为标称值；B1/B2 均需卡尺实测后定结构。", font=font(12), fill=(120, 126, 140))
    im.save(OUT, quality=92)
    print("saved", OUT, im.size)


if __name__ == "__main__":
    main()
