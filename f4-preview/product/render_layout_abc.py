# -*- coding: utf-8 -*-
"""三种按键/操纵件布局对比：A 原版复刻 / B 小键 2+2+1 / C 混合"""
import math
from PIL import Image, ImageDraw, ImageFont

OUT = r"E:\6_harness\car-edc\f4-preview\product\render_layout_abc.png"
S = 13  # px/mm


def font(sz, bold=False):
    for name in (["msyhbd.ttc", "msyh.ttc", "simhei.ttf"] if bold else ["msyh.ttc", "simhei.ttf"]):
        try:
            return ImageFont.truetype(name, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


C_SHELL = (44, 48, 58)
C_EDGE = (96, 102, 116)
C_PCB = (12, 26, 24)
C_TXT = (206, 210, 220)
C_DIM = (138, 144, 158)
C_ACC = (226, 200, 150)
C_GREEN = (120, 190, 160)


def shell(d, x0, y0):
    W, FH = 60 * S, 40 * S
    rr(d, [x0, y0, x0 + W, y0 + FH], int(3 * S), fill=C_SHELL, outline=C_EDGE, width=2)
    sx, sy = x0 + int(12.75 * S), y0 + int(2.5 * S)
    rr(d, [sx, sy, sx + int(34.5 * S), sy + int(18.5 * S)], 3, fill=(3, 4, 6), outline=(90, 96, 110), width=2)
    rr(d, [sx + 2, sy + 2, sx + int(34.5 * S) - 2, sy + int(18.5 * S) - 2], 2, fill=(8, 12, 18))
    d.text((sx + 8, sy + 6), "1.47\" 320×172", font=font(10), fill=(64, 72, 88))
    dx, dy = x0 + int(3.2 * S), y0 + int(23.5 * S)
    dw, dh = int(53.5 * S), int(15.8 * S)
    rr(d, [dx, dy, dx + dw, dy + dh], 3, fill=C_PCB, outline=(34, 54, 48), width=2)
    for i in range(6):
        yy = dy + 4 + i * dh // 6
        d.line([dx + 3, yy, dx + dw - 3, yy], fill=(22, 48, 40), width=1)
    return dx, dy, dw, dh


def cap_round(d, cx, cy, r_mm=3.0, r_sc=None):
    r = int((r_sc if r_sc else r_mm * S))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(78, 84, 96), outline=(128, 134, 148), width=2)
    d.ellipse([cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3], fill=(118, 124, 136), outline=(176, 182, 194), width=1)


def cap_pedal(d, cx, cy, w_mm=7.0, h_mm=11.0):
    w, h = int(w_mm * S), int(h_mm * S)
    # 踏板帽：略向前倾的长柄
    d.polygon([(cx - w // 2, cy + h // 2), (cx + w // 2, cy + h // 2),
               (cx + w // 2 - 3, cy - h // 2 + 4), (cx - w // 2 + 3, cy - h // 2 + 4)],
              fill=(92, 98, 110), outline=(160, 166, 180))
    d.polygon([(cx - w // 2 + 3, cy + h // 2 - 4), (cx + w // 2 - 3, cy + h // 2 - 4),
               (cx + w // 2 - 5, cy - h // 2 + 8), (cx - w // 2 + 5, cy - h // 2 + 8)],
              fill=(70, 76, 88))
    for i in range(4):
        t = cy - h // 2 + 14 + i * (h - 24) // 4
        d.line([cx - w // 2 + 6, t, cx + w // 2 - 6, t], fill=(112, 118, 130), width=2)
    d.ellipse([cx - 6, cy + h // 2 - 4, cx + 6, cy + h // 2 + 8], fill=(120, 126, 138), outline=(176, 182, 194))


def rocker(d, cx, cy, w_mm=7.5, h_mm=12.0):
    w, h = int(w_mm * S), int(h_mm * S)
    rr(d, [cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], 4, fill=(70, 76, 88), outline=(150, 156, 170), width=2)
    d.polygon([(cx - w // 2 + 3, cy - 2), (cx, cy - h // 3), (cx + w // 2 - 3, cy - 2)],
              fill=(96, 102, 114), outline=(170, 176, 190))
    d.polygon([(cx - w // 2 + 3, cy + 2), (cx, cy + h // 3), (cx + w // 2 - 3, cy + 2)],
              fill=(96, 102, 114), outline=(170, 176, 190))
    d.text((cx - w // 2 + 4, cy - 6), "◀", font=font(9), fill=(200, 206, 216))
    d.text((cx + w // 2 - 12, cy - 6), "▶", font=font(9), fill=(200, 206, 216))


def toggle(d, cx, cy):
    r = int(2.6 * S)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 126, 138), outline=(180, 186, 198), width=2)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(70, 76, 88), outline=(150, 156, 170))
    # 球头拨杆
    d.line([cx, cy, cx, cy - int(4.2 * S)], fill=(190, 196, 208), width=max(3, int(0.7 * S)))
    d.ellipse([cx - 6, cy - int(4.2 * S) - 6, cx + 6, cy - int(4.2 * S) + 6], fill=(200, 206, 216),
              outline=(150, 156, 170))


def badge(d, cx, cy, n):
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(228, 228, 232), outline=(28, 28, 34))
    d.text((cx - 4, cy - 8), str(n), font=font(11, True), fill=(18, 18, 22))


def panel(d, x0, y0, title, sub, layout):
    d.text((x0, y0), title, font=font(22, True), fill=(238, 241, 248))
    d.text((x0, y0 + 30), sub, font=font(12), fill=(150, 156, 168))
    dx, dy, dw, dh = shell(d, x0, y0 + 58)
    cy = dy + dh // 2
    if layout == "A":
        rocker(d, dx + int(8.0 * S), cy)
        badge(d, dx + int(8.0 * S) - int(6.0 * S), dy + 6, 1)
        cap_pedal(d, dx + int(21.0 * S), cy)
        badge(d, dx + int(21.0 * S) - int(6.0 * S), dy + 6, 2)
        cap_pedal(d, dx + int(30.0 * S), cy)
        badge(d, dx + int(30.0 * S) - int(6.0 * S), dy + 6, 3)
        toggle(d, dx + int(40.0 * S), cy)
        badge(d, dx + int(40.0 * S) - int(6.0 * S), dy + 6, 4)
        cap_round(d, dx + int(49.5 * S), cy, 2.6)
        badge(d, dx + int(49.5 * S) + int(3.4 * S), dy + 6, 5)
    elif layout == "B":
        cap_round(d, dx + int(6.0 * S), dy + int(5.6 * S), 2.5)
        cap_round(d, dx + int(14.0 * S), dy + int(5.6 * S), 2.5)
        cap_round(d, dx + int(24.0 * S), dy + int(11.6 * S), 2.5)
        cap_round(d, dx + int(32.0 * S), dy + int(11.6 * S), 2.5)
        cap_round(d, dx + int(46.0 * S), cy, 3.0)
    else:  # C
        cap_round(d, dx + int(6.5 * S), cy, 2.6)
        cap_round(d, dx + int(15.0 * S), cy, 2.6)
        badge(d, dx + int(6.5 * S) - int(5.4 * S), dy + 6, 1)
        badge(d, dx + int(15.0 * S) - int(5.4 * S), dy + 6, 2)
        cap_pedal(d, dx + int(25.0 * S), cy)
        badge(d, dx + int(25.0 * S) - int(5.4 * S), dy + 6, 3)
        cap_pedal(d, dx + int(34.0 * S), cy)
        badge(d, dx + int(34.0 * S) - int(5.4 * S), dy + 6, 4)
        toggle(d, dx + int(43.0 * S), cy)
        badge(d, dx + int(43.0 * S) - int(5.4 * S), dy + 6, 5)
        cap_round(d, dx + int(51.5 * S), cy, 2.4)
        badge(d, dx + int(51.5 * S) + int(3.2 * S), dy + 6, 6)


def main():
    W, H = 3000, 1340
    im = Image.new("RGB", (W, H), (17, 19, 24))
    d = ImageDraw.Draw(im)
    d.text((46, 30), "按键/操纵件布局三选（60×40×22mm，甲板开放）", font=font(32, True), fill=(240, 242, 248))
    d.text((46, 76), "按原视频真实用件：转向开关 + 鼠标微动长柄踏板 + 序列换挡拨杆；对比纯小键方案", font=font(15), fill=(150, 156, 168))

    panel(d, 46, 130, "A · 原版复刻", "①转向(3位自复中) ②油门微动+柄 ③刹车微动+柄 ④换挡拨杆 ⑤启动", "A")
    panel(d, 1046, 130, "B · 小键 2+2+1", "上排左右转向小键；下排油门/刹车小踏板帽；右侧启动", "B")
    panel(d, 2046, 130, "C · 混合（推荐）", "①左转向 ②右转向 ③油门微动+柄 ④刹车微动+柄 ⑤换挡拨杆 ⑥启动", "C")

    rows = [
        ("零件数", "5 类（拨杆+微动×2+拨杆+键）", "5 键（无拨杆/无微动）", "6 件（2 键 + 微动×2 + 拨杆 + 启动）"),
        ("手感/车感", "★★★★★ 最像车（踏板有长柄、拨杆换挡）", "★★★ 紧凑、偏玩具", "★★★★☆ 踏板+换挡拨杆保留，转向用键"),
        ("结构难度", "高：拨杆/长柄通腔，厚度 22~24", "低：只需甲板开孔", "中：换挡拨杆+微动通腔，转向键简单"),
        ("口袋友好", "一般：拨杆/踏板凸出易勾", "好：键帽全平", "较好：仅换挡拨杆凸出"),
        ("成本(打样)", "≈¥90~120", "≈¥70~90", "≈¥85~110"),
        ("推荐", "情怀/桌面向", "口袋 EDC 首选", "★ 兼顾手感与口袋"),
    ]
    y = 900
    d.text((46, y), "对比", font=font(20, True), fill=C_TXT)
    y += 40
    cols = [46, 260, 940, 1620, 2300]
    for i, hh in enumerate(["对比项", "A 原版复刻", "B 小键 2+2+1", "C 混合（推荐）"]):
        d.text((cols[i], y), hh, font=font(14, True), fill=(150, 156, 168))
    y += 30
    for r in rows:
        for i, v in enumerate(r):
            d.text((cols[i], y), v, font=font(13, True if i == 0 else False), fill=C_TXT if i == 0 else (180, 184, 194))
        y += 30
        d.line([46, y - 8, W - 46, y - 8], fill=(46, 50, 58), width=1)
    d.text((46, H - 52), "说明：A 的转向开关用 MT-0-123 三位自复中；踏板 = 鼠标微动（D2FC 类）+ 打印长柄；换挡拨杆同款 MT-0-123。C 为折中：转向用小键，保留踏板与换挡拨杆。", font=font(12), fill=(150, 156, 168))
    im.save(OUT, quality=92)
    print("saved", OUT, im.size)


if __name__ == "__main__":
    main()
