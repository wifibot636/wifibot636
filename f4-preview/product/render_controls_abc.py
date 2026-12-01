# -*- coding: utf-8 -*-
"""三种操作件方案 A/B/C 效果图（60×40×18）。A=驾驶舱拨杆风 B=汽车中控风 C=按键改良。"""
import os
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = r"E:\6_harness\car-edc\f4-preview"
OUT = os.path.join(BASE, "render_controls_abc.png")
FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"
MM = 14.0            # px per mm（三栏并排）
FW, FH = int(60 * MM), int(40 * MM)   # 840 × 560
PAD_X, PAD_TOP = 60, 150
COL_W = FW + 120


def font(size, bold=False):
    p = FONT_B if bold and os.path.exists(FONT_B) else FONT
    return ImageFont.truetype(p, size)


def vgrad(w, h, c1, c2):
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        px[0, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return img.resize((w, h))


def paste_rrect(base, box, rad, c1, c2, outline=None, ow=2):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad = vgrad(w, h, c1, c2)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=rad, fill=255)
    base.paste(grad, (x0, y0), mask)
    if outline:
        ImageDraw.Draw(base).rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=rad, outline=outline, width=ow)


def drop_shadow(base, box, rad, blur=10, alpha=120, dy=6):
    x0, y0, x1, y1 = box
    w, h = x1 - x0 + 40, y1 - y0 + 40
    lay = Image.new("L", (w, h), 0)
    ImageDraw.Draw(lay).rounded_rectangle([20, 20 + dy, 20 + (x1 - x0), 20 + dy + (y1 - y0)], radius=rad, fill=alpha)
    lay = lay.filter(ImageFilter.GaussianBlur(blur))
    base.paste(Image.new("RGB", (w, h), (0, 0, 0)), (x0 - 20, y0 - 20), lay)


def knob(d, cx, cy, r, metal=(176, 180, 190), ring=(96, 99, 106), label=None, fs=13):
    """金属旋钮/按键：外圈 + 径向渐变 + 高光。"""
    d.ellipse([cx - r - 5, cy - r + 4, cx + r + 5, cy + r + 12], fill=(10, 10, 12))
    for i in range(r, 0, -1):
        t = i / r
        c = tuple(int(metal[k] * (1 - 0.42 * t) + ring[k] * 0.42 * t) for k in range(3))
        d.ellipse([cx - i, cy - i, cx + i, cy + i], fill=c)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ring, width=2)
    d.arc([cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3], 205, 330, fill=(232, 235, 242), width=2)
    if label:
        f = font(fs, bold=True)
        bb = d.textbbox((0, 0), label, font=f)
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), label, font=f, fill=(58, 60, 66))


def guard_ring(base, d, cx, cy, r):
    """护圈：双弧 + 立体侧壁。"""
    for k, col in ((0, (150, 154, 164)), (1, (78, 81, 88))):
        d.arc([cx - r - k, cy - r - k, cx + r + k, cy + r + k], 190, 350, fill=col, width=4)
    d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=(210, 214, 222), width=2)


def toggle_lever(d, cx, cy, length, tilt_deg, guard=False, width=9, label=None):
    """面向观察者的拨杆：底座螺母 + 倾斜杆 + 球头。"""
    a = math.radians(-90 + tilt_deg)
    tipx, tipy = cx + math.cos(a) * length, cy + math.sin(a) * length
    if guard:
        d.arc([cx - length * 0.62, cy - length * 0.95, cx + length * 0.62, cy + length * 0.35], 180, 360,
              fill=(150, 154, 164), width=4)
        d.arc([cx - length * 0.62 + 4, cy - length * 0.95 + 4, cx + length * 0.62 - 4, cy + length * 0.35 - 4],
              185, 355, fill=(86, 89, 96), width=2)
    d.ellipse([cx - 15, cy - 6, cx + 15, cy + 14], fill=(12, 12, 14))
    knob(d, cx, cy, 15, metal=(168, 172, 182), ring=(88, 91, 98))
    pts = [(cx - width / 2, cy), (cx + width / 2, cy), (tipx + width / 2 * 0.85, tipy), (tipx - width / 2 * 0.85, tipy)]
    d.polygon(pts, fill=(178, 182, 192))
    d.line([(cx - width / 2, cy), (tipx - width / 2 * 0.85, tipy)], fill=(226, 230, 238), width=2)
    d.line([(cx + width / 2, cy), (tipx + width / 2 * 0.85, tipy)], fill=(92, 95, 102), width=2)
    br = width * 0.92
    d.ellipse([tipx - br, tipy - br, tipx + br, tipy + br], fill=(196, 200, 208), outline=(96, 99, 106), width=2)
    d.ellipse([tipx - br * 0.5, tipy - br * 0.5, tipx + br * 0.25, tipy + br * 0.25], fill=(234, 237, 243))
    if label:
        f = font(13)
        bb = d.textbbox((0, 0), label, font=f)
        d.text((cx - (bb[2] - bb[0]) / 2, cy + 18), label, font=f, fill=(160, 164, 174))


def wide_key(d, cx, cy, w, h, label=None, fs=14):
    """宽面长行程键（刹车）。"""
    x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle([x0 - 4, y0 + 6, x0 + w + 4, y0 + h + 10], radius=h / 2, fill=(12, 12, 14))
    paste_rrect(d._image if hasattr(d, "_image") else None, (0, 0, 0, 0), 0, (0, 0, 0), (0, 0, 0)) if False else None
    for i in range(3):
        d.rounded_rectangle([x0 + i, y0 + i, x0 + w - i, y0 + h - i], radius=h / 2,
                            fill=(int(96 - 18 * i), int(99 - 18 * i), int(107 - 18 * i)))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=h / 2, outline=(158, 162, 172), width=2)
    d.arc([x0 + 3, y0 + 3, x0 + w - 3, y0 + h - 3], 200, 340, fill=(214, 218, 226), width=2)
    if label:
        f = font(fs)
        bb = d.textbbox((0, 0), label, font=f)
        d.text((cx - (bb[2] - bb[0]) / 2, cy - (bb[3] - bb[1]) / 2 - bb[1]), label, font=f, fill=(226, 230, 238))


def dome_key(d, cx, cy, r, label=None, fs=13):
    """改良长行程凹面键（方案 C）。"""
    d.ellipse([cx - r - 4, cy - r + 7, cx + r + 6, cy + r + 14], fill=(10, 10, 12))
    for i in range(r, 0, -1):
        t = i / r
        c = (int(120 - 42 * t), int(123 - 42 * t), int(131 - 42 * t))
        d.ellipse([cx - i, cy - i, cx + i, cy + i], fill=c)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(168, 172, 182), width=2)
    d.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72], fill=(52, 54, 60))
    d.arc([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72], 210, 330, fill=(120, 124, 133), width=2)
    if label:
        f = font(fs)
        bb = d.textbbox((0, 0), label, font=f)
        d.text((cx - (bb[2] - bb[0]) / 2, cy + r + 12), label, font=f, fill=(160, 164, 174))


def top_trigger(d, x0, y0, w=28, h=44):
    """顶部扳机（油门）：从顶边伸出的小舌片。"""
    d.rounded_rectangle([x0, y0 - h, x0 + w, y0 + 10], radius=10, fill=(70, 73, 80), outline=(150, 154, 164), width=2)
    for k in range(3):
        d.line([(x0 + 6, y0 - h + 12 + k * 9), (x0 + w - 6, y0 - h + 14 + k * 9)], fill=(44, 46, 52), width=3)
    d.arc([x0 + 2, y0 - h + 2, x0 + w - 2, y0 - h + 20], 200, 340, fill=(190, 194, 202), width=2)


def base_device(img, x0, y0, label, sub, screen_path, crop):
    d = ImageDraw.Draw(img)
    box = (x0, y0, x0 + FW, y0 + FH)
    drop_shadow(img, box, rad=30, blur=16, alpha=140, dy=10)
    paste_rrect(img, box, 30, (60, 62, 70), (30, 31, 37), outline=(96, 99, 108), ow=2)
    # 屏幕
    sw, sh = int(34.5 * MM), int(18.5 * MM)
    sx = x0 + (FW - sw) // 2
    sy = y0 + int(3.5 * MM)
    d.rounded_rectangle([sx - 8, sy - 8, sx + sw + 8, sy + sh + 8], radius=10, fill=(8, 8, 10), outline=(68, 71, 79), width=2)
    crop_img = Image.open(screen_path).crop(crop).resize((sw, sh), Image.LANCZOS)
    img.paste(crop_img, (sx, sy))
    gl = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(gl).polygon([(0, 0), (sw * 0.55, 0), (0, sh * 0.75)], fill=22)
    img.paste(Image.new("RGB", (sw, sh), (255, 255, 255)), (sx, sy), gl)
    d.rectangle([sx, sy, sx + sw, sy + sh], outline=(36, 38, 44), width=1)
    # 左上角文字
    f = font(26, bold=True)
    d.text((x0, y0 - 74), label, font=f, fill=(238, 240, 246))
    f = font(15)
    d.text((x0, y0 - 42), sub, font=f, fill=(150, 154, 164))
    return d, sx, sy, sw, sh


def variant_A(img, x0, y0):
    d, sx, sy, sw, sh = base_device(img, x0, y0, "方案 A · 驾驶舱拨杆风",
                                    "2 根拨杆 + 护罩 + 扳机油门 + 宽刹车键",
                                    os.path.join(BASE, "f4-audi-mock.png"), (0, 0, 960, 516))
    # 转向灯 3 位自复拨杆（左）
    toggle_lever(d, x0 + int(10.5 * MM), y0 + int(34.2 * MM), int(8.2 * MM), 22, label="转向")
    # 点火带护罩拨杆（右）
    toggle_lever(d, x0 + int(49.5 * MM), y0 + int(34.2 * MM), int(8.0 * MM), -18, guard=True, label="点火")
    # 刹车宽键（中）
    wide_key(d, x0 + int(30 * MM), y0 + int(33 * MM), int(15 * MM), int(5.4 * MM), "BRAKE")
    # 顶部扳机（油门）
    top_trigger(d, x0 + int(46 * MM), y0, w=int(6.0 * MM), h=int(3.0 * MM))
    f = font(12)
    d.text((x0 + int(44.5 * MM), y0 - 20), "扳机·油门", font=f, fill=(190, 194, 204))
    return d


def variant_B(img, x0, y0):
    d, sx, sy, sw, sh = base_device(img, x0, y0, "方案 B · 汽车中控风",
                                    "1 根转向拨杆 + 护圈 START + 扳机油门 + 宽刹车键",
                                    os.path.join(BASE, "f4-audi-mock.png"), (0, 0, 960, 516))
    toggle_lever(d, x0 + int(10.5 * MM), y0 + int(33.8 * MM), int(7.6 * MM), 20, label="转向")
    wide_key(d, x0 + int(28 * MM), y0 + int(33 * MM), int(13 * MM), int(5.2 * MM), "BRAKE")
    # 护圈 START
    cx, cy = x0 + int(48 * MM), y0 + int(31.5 * MM)
    guard_ring(img, d, cx, cy, int(6.2 * MM))
    knob(d, cx, cy, int(4.6 * MM), metal=(168, 172, 182), ring=(86, 89, 96), label="START", fs=10)
    f = font(12)
    bb = d.textbbox((0, 0), "点火", font=f)
    d.text((cx - (bb[2] - bb[0]) / 2, cy + int(5.4 * MM)), "点火", font=f, fill=(160, 164, 174))
    top_trigger(d, x0 + int(46 * MM), y0, w=int(6.0 * MM), h=int(3.0 * MM))
    d.text((x0 + int(44.5 * MM), y0 - 20), "扳机·油门", font=font(12), fill=(190, 194, 204))
    return d


def variant_C(img, x0, y0):
    d, sx, sy, sw, sh = base_device(img, x0, y0, "方案 C · 按键改良（结构不变）",
                                    "5×Ø8.5 → 长行程凹面金属键帽 + 键裙",
                                    os.path.join(BASE, "f4-audi-mock.png"), (0, 0, 960, 516))
    labels = ["左转", "油门", "刹车", "右转", "点火"]
    by = y0 + int(29 * MM)
    for i in range(5):
        cx = x0 + FW // 2 + (i - 2) * int(11 * MM)
        dome_key(d, cx, by, int(4.9 * MM), labels[i])
    return d


def callouts(img, x0, y0, items, title="要点"):
    d = ImageDraw.Draw(img)
    f = font(16, bold=True)
    d.text((x0, y0), title, font=f, fill=(214, 218, 228))
    f = font(14)
    y = y0 + 32
    for it in items:
        d.text((x0, y), it, font=f, fill=(172, 176, 186))
        y += 30


def main():
    W = PAD_X * 2 + COL_W * 3
    H = 150 + FH + 80 + 500
    img = Image.new("RGB", (W, H), (14, 15, 19))
    d = ImageDraw.Draw(img)
    # 背景渐变
    bg = vgrad(W, H, (14, 15, 19), (26, 28, 34))
    img.paste(bg, (0, 0))

    f = font(40, bold=True)
    d.text((60, 40), "正式版操作件三方案 · 效果图", font=f, fill=(238, 240, 246))
    f = font(18)
    d.text((62, 92), "整机 60×40×18mm · 屏幕 34.5×18.5 · 目标：更像汽车、且能塞进口袋", font=f, fill=(150, 154, 164))

    xs = [PAD_X + i * COL_W for i in range(3)]
    ys = 190
    variant_A(img, xs[0], ys)
    variant_B(img, xs[1], ys)
    variant_C(img, xs[2], ys)

    cy = ys + FH + 80
    callouts(img, xs[0], cy, [
        "① 3 位自复拨杆 → 转向灯（松手回中，可加咔哒）",
        "② 带护罩双位拨杆 → 点火（防误触，航空感）",
        "③ 宽面长行程键 → 刹车（行程 1.5~2.5mm）",
        "④ 顶部扳机 + 霍尔 → 油门（长行程线性）",
        "⚠ 拨杆外露 12~18mm，口袋易勾；机身局部加厚",
    ], "A · 要点")
    callouts(img, xs[1], cy, [
        "① 1 根 3 位自复拨杆 → 转向灯（最像车的一根）",
        "② 带护圈 START 按钮 → 点火（圆钮+护圈）",
        "③ 宽面长行程键 → 刹车（居中，拇指位）",
        "④ 顶部扳机 + 霍尔 → 油门（食指位）",
        "✓ 拨杆短、风险低；最贴近驾驶舱但装配略复杂",
    ], "B · 要点")
    callouts(img, xs[2], cy, [
        "① 5×Ø8.5 保留，换长行程凹面金属键帽",
        "② 行程 1.5~2.5mm + 硅胶碗阻尼，消除清脆感",
        "③ 键帽加高 1~1.2mm、加键裙，防误触",
        "④ 结构/PCB/固件都不改，成本最低，可立即打样",
        "△ 手感提升有限，仍偏“仪器键”",
    ], "C · 要点")

    # 底部对比表
    ty = cy + 224
    d.line([60, ty - 16, W - 60, ty - 16], fill=(60, 63, 70), width=1)
    f = font(15, bold=True)
    cols = [60, 300, 760, 1220, 1600, 1980]
    heads = ["方案", "手感/汽车感", "厚度/口袋", "结构改动", "成本(打样)", "风险"]
    for cx, h in zip(cols, heads):
        d.text((cx, ty), h, font=f, fill=(214, 218, 228))
    rows = [
        ["A 驾驶舱", "★★★★★ 拨杆+护罩最硬核", "外露 12~18mm，需厚 22~26mm", "面板孔+沉孔+护罩，中", "¥90~140", "勾口袋/拨杆断/装配难"],
        ["B 中控", "★★★★☆ 转向杆+护圈钮很车", "18~20mm，短拨杆", "面板孔+护圈+扳机，中偏高", "¥70~110", "零件多、要找小号自复拨杆"],
        ["C 按键改良", "★★☆ 长行程凹面键", "18mm 不变", "仅键帽+硅胶碗，低", "¥25~45", "提升有限，仍偏仪器感"],
    ]
    f = font(13)
    for i, r in enumerate(rows):
        y = ty + 38 + i * 32
        for cx, txt in zip(cols, r):
            d.text((cx, y), txt, font=f, fill=(178, 182, 192))

    f = font(13)
    d.text((60, H - 46), "注：示意效果，拨杆/按钮为选型示意；B 方案需确认“自复中点 3 位拨杆”能买到小尺寸型号。", font=f, fill=(110, 114, 124))

    img.save(OUT)
    print("saved", OUT, img.size)


if __name__ == "__main__":
    main()
