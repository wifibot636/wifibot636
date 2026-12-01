# -*- coding: utf-8 -*-
"""结构讨论效果图 v4：半开放甲板 + 小按键布局（2+2+1：转向/油门刹车/启动）"""
import math
from PIL import Image, ImageDraw, ImageFont

OUT = r"E:\6_harness\car-edc\f4-preview\product\render_open_deck_pedal.png"
S = 16  # px/mm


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
C_SHELL2 = (56, 61, 72)
C_EDGE = (96, 102, 116)
C_PCB = (12, 26, 24)
C_METAL = (150, 156, 168)
C_TXT = (206, 210, 220)
C_DIM = (138, 144, 158)
C_ACC = (226, 200, 150)
C_GREEN = (120, 190, 160)


def small_key(d, cx, cy, sc, r_mm=2.75):
    r = int(r_mm * sc)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(78, 84, 96), outline=(128, 134, 148), width=2)
    d.ellipse([cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3], fill=(118, 124, 136), outline=(176, 182, 194), width=1)
    d.arc([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5], 205, 315, fill=(210, 216, 226), width=2)


def pedal_cap(d, cx, cy, sc, w_mm=9.0, h_mm=5.0, ang=8.0):
    """俯视小踏板键帽：8° 斜面用高光/阴影表现，带 3 道防滑筋"""
    w, h = w_mm * sc, h_mm * sc
    box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    rr(d, box, 4, fill=(86, 92, 104), outline=(158, 164, 178), width=2)
    # 斜面高光（上亮下暗）
    d.rectangle([box[0] + 3, box[1] + 3, box[2] - 3, box[3] - 3], fill=(66, 72, 84))
    for i in range(3):
        t = (i - 1) * 0.22
        bx = cx + t * w
        d.line([bx, box[1] + 6, bx, box[3] - 6], fill=(104, 110, 122), width=2)
    d.line([box[0] + 4, box[1] + 4, box[2] - 4, box[1] + 4], fill=(196, 202, 212), width=2)


def start_btn(d, cx, cy, sc):
    r = int(3.25 * sc)
    d.ellipse([cx - r - int(1.2 * sc), cy - r - int(1.2 * sc), cx + r + int(1.2 * sc), cy + r + int(1.2 * sc)],
              outline=(120, 126, 140), width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(146, 152, 164), outline=(196, 202, 212), width=2)
    d.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5], fill=(112, 118, 130), outline=(176, 182, 194), width=1)
    d.text((cx - 12, cy - 7), "START", font=font(9, True), fill=(30, 34, 42))


def badge(d, cx, cy, n):
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(226, 226, 230), outline=(30, 30, 36))
    d.text((cx - 4, cy - 8), str(n), font=font(12, True), fill=(20, 20, 24))


def front(d, x0, y0):
    W = 60 * S
    hh = int(23.5 * S)
    rr(d, [x0, y0, x0 + W, y0 + hh], int(3 * S), fill=C_SHELL, outline=C_EDGE, width=2)
    sx, sy = x0 + int(12.75 * S), y0 + int(2.5 * S)
    rr(d, [sx, sy, sx + int(34.5 * S), sy + int(18.5 * S)], 4, fill=(2, 3, 5), outline=(90, 96, 110), width=2)
    rr(d, [sx + 2, sy + 2, sx + int(34.5 * S) - 2, sy + int(18.5 * S) - 2], 3, fill=(7, 11, 17))
    d.text((sx + 10, sy + 10), "1.47\" 320×172", font=font(13), fill=(64, 72, 88))
    d.line([sx + 12, sy + 42, sx + 96, sy + 74], fill=(120, 128, 140), width=2)
    # 两侧导轨
    rr(d, [x0 + 1, y0 + int(23 * S), x0 + int(3.2 * S), y0 + int(39.6 * S)], 4, fill=C_SHELL2, outline=C_EDGE)
    rr(d, [x0 + W - int(3.2 * S), y0 + int(23 * S), x0 + W - 1, y0 + int(39.6 * S)], 4, fill=C_SHELL2, outline=C_EDGE)

    dx, dy = x0 + int(3.2 * S), y0 + int(23.5 * S)
    dw, dh = int(53.5 * S), int(15.8 * S)
    rr(d, [dx, dy, dx + dw, dy + dh], 4, fill=C_PCB, outline=(34, 54, 48), width=2)
    for i in range(10):
        yy = dy + int(1.0 * S) + i * dh // 10
        d.line([dx + int(0.8 * S), yy, dx + dw - int(0.8 * S), yy], fill=(22, 48, 40), width=1)
    d.text((dx + 4, dy + 1), "开放甲板：PCB 直接外露（无壳包裹）", font=font(9), fill=C_GREEN)

    # 布局：上排 左转/右转；下排 油门踏板/刹车踏板；右侧 启动
    small_key(d, dx + int(6.0 * S), dy + int(5.6 * S), S)
    badge(d, dx + int(6.0 * S) - 14, dy + int(5.6 * S) - 14, 1)
    small_key(d, dx + int(14.0 * S), dy + int(5.6 * S), S)
    badge(d, dx + int(14.0 * S) - 14, dy + int(5.6 * S) - 14, 2)

    pedal_cap(d, dx + int(8.0 * S), dy + int(11.6 * S), S, 9.0, 5.0, 8)
    badge(d, dx + int(8.0 * S) - 58, dy + int(11.6 * S) - 10, 3)
    pedal_cap(d, dx + int(18.0 * S), dy + int(11.6 * S), S, 9.0, 5.0, 8)
    badge(d, dx + int(18.0 * S) - 58, dy + int(11.6 * S) - 10, 4)

    start_btn(d, dx + int(45.0 * S), dy + int(8.0 * S), S)
    badge(d, dx + int(45.0 * S) + int(4.6 * S), dy + int(8.0 * S) - 14, 5)

    for (mx, my) in [(6, 6), (W - 6, 6)]:
        d.ellipse([x0 + mx - 5, y0 + my - 5, x0 + mx + 5, y0 + my + 5], fill=(80, 86, 98), outline=(140, 146, 158))
    return hh


def side(d, x0, y0):
    L, T = 60 * S, 22 * S
    rr(d, [x0, y0, x0 + L, y0 + T], int(3 * S), fill=C_SHELL, outline=C_EDGE, width=2)
    lay = [(0.0, 1.5, (58, 63, 74)), (1.5, 2.5, (18, 22, 30)), (4.0, 1.6, (20, 44, 36)),
           (5.6, 9.5, (34, 54, 44)), (15.1, 1.5, (48, 52, 64))]
    for z, h, col in lay:
        d.rectangle([x0 + 4, y0 + int(z * S), x0 + L - 4, y0 + int((z + h) * S)], fill=col)
    d.line([x0 + int(12.75 * S), y0 + 3, x0 + int(47.25 * S), y0 + 3], fill=(90, 110, 140), width=3)
    # 开放甲板段：顶面下沉
    dx1, dx2 = x0 + int(4.5 * S), x0 + int(56.5 * S)
    d.rectangle([dx1, y0, dx2, y0 + int(2.2 * S)], fill=(12, 20, 18))
    d.line([dx1, y0 + int(2.2 * S), dx2, y0 + int(2.2 * S)], fill=(30, 60, 52), width=2)
    # 踏板剖面（油门）
    ang = math.radians(8)
    piv = (x0 + int(14.0 * S), y0 + int(2.2 * S))
    Lp = int(4.4 * S)
    ex = piv[0] + Lp * math.cos(ang)
    ey = piv[1] - Lp * math.sin(ang)
    tth = int(1.2 * S)
    d.polygon([piv, (ex, ey), (ex + tth, ey + int(0.2 * S)), (piv[0] + tth, piv[1] + int(0.2 * S))],
              fill=(96, 102, 114), outline=(170, 176, 190))
    d.line([(piv[0] + ex) / 2, piv[1] + 2, (piv[0] + ex) / 2, piv[1] + int(2.0 * S)], fill=(200, 206, 216), width=2)
    d.rectangle([(piv[0] + ex) / 2 - 7, piv[1] + int(2.0 * S), (piv[0] + ex) / 2 + 7, piv[1] + int(2.9 * S)],
                fill=(40, 44, 54), outline=(130, 136, 150))
    d.line([ex + 12, ey, ex + 12, piv[1] + int(2.2 * S)], fill=(222, 172, 52), width=2)
    d.polygon([(ex + 12, piv[1] + int(2.2 * S)), (ex + 5, piv[1] + int(3.4 * S)), (ex + 19, piv[1] + int(3.4 * S))],
              fill=(222, 172, 52))
    d.text((ex + 16, ey - 6), "8° / 2.5mm", font=font(11), fill=C_ACC)
    # 启动键剖面（右）
    sxp = x0 + int(45.0 * S)
    d.rectangle([sxp - int(3.2 * S), y0, sxp + int(3.2 * S), y0 + int(4.0 * S)], fill=(120, 126, 138), outline=(170, 176, 190))
    d.text((sxp - 18, y0 + int(4.6 * S)), "启动键", font=font(10), fill=C_DIM)
    d.line([x0 - 16, y0, x0 - 16, y0 + T], fill=(150, 156, 168), width=2)
    d.text((x0 - 116, y0 + T // 2 - 8), "22mm", font=font(16, True), fill=C_TXT)
    d.text((x0 + int(4 * S), y0 + int(23.2 * S)), "屏幕/电池全封闭；甲板段敞开；踏板/启动都藏在壳内", font=font(11), fill=C_GREEN)


def pedal_detail(d, x0, y0):
    w, h = 560, 470
    rr(d, [x0, y0, x0 + w, y0 + h], 8, fill=(24, 27, 34), outline=(60, 66, 78))
    d.text((x0 + 16, y0 + 12), "油门/刹车踏板（剖面，同一结构）", font=font(16, True), fill=C_TXT)
    ydeck = y0 + 330
    d.line([x0 + 20, ydeck, x0 + w - 20, ydeck], fill=(60, 120, 100), width=3)
    d.text((x0 + 24, ydeck + 120), "PCB 甲板", font=font(11), fill=C_GREEN)
    # 键帽
    ang = math.radians(8)
    px, py = x0 + 120, ydeck
    L = 150
    ex, ey = px + L * math.cos(ang), py - L * math.sin(ang)
    tth = 22
    nx, ny = math.sin(ang), math.cos(ang)
    d.polygon([(px, py), (ex, ey), (ex + tth * nx, ey + tth * ny), (px + tth * nx, py + tth * ny)],
              fill=(96, 102, 114), outline=(170, 176, 190))
    for i in range(3):
        t = (i + 1) / 4.0
        bx, by = px + t * L * math.cos(ang), py - t * L * math.sin(ang)
        d.line([bx, by + 4, bx, by + 20], fill=(104, 110, 122), width=2)
    # 导向柱 + 弹簧 + 轻触开关
    for bx in (px + 40, px + 110):
        d.rectangle([bx, ydeck + 26, bx + 8, ydeck + 40], fill=(150, 156, 168))
    for i in range(5):
        d.line([px + 70, ydeck + 26 + i * 6, px + 96, ydeck + 30 + i * 6], fill=(190, 160, 80), width=2)
    d.rectangle([px + 62, ydeck + 44, px + 104, ydeck + 62], fill=(40, 44, 54), outline=(130, 136, 150))
    d.text((px + 20, ydeck + 70), "轻触开关（TS-1187A）", font=font(11), fill=C_DIM)
    d.line([px + 83, ydeck + 62, px + 83, ydeck + 96], fill=(130, 136, 150), width=1)
    d.text((px - 40, py + 30), "键帽 9×5 / 8° 斜面", font=font(11), fill=C_DIM)
    d.text((px - 40, py + 50), "行程 2.5mm / 2~3N", font=font(11), fill=C_ACC)
    # 螺丝
    d.ellipse([ex - 4, ey + 10, ex + 10, ey + 24], outline=(160, 166, 178), width=2)
    d.text((ex + 14, ey + 12), "M1.6×2", font=font(11), fill=C_DIM)


def deck_variants(d, x0, y0):
    w, h = 560, 470
    rr(d, [x0, y0, x0 + w, y0 + h], 8, fill=(24, 27, 34), outline=(60, 66, 78))
    d.text((x0 + 16, y0 + 12), "布局与键帽尺寸", font=font(16, True), fill=C_TXT)
    sc = 9
    d.text((x0 + 20, y0 + 48), "① 推荐：上排转向 / 下排踏板 / 右侧启动", font=font(13, True), fill=C_ACC)
    # 迷你甲板
    dx, dy = x0 + 20, y0 + 74
    dw, dh = int(53.5 * sc), int(15.8 * sc)
    rr(d, [dx, dy, dx + dw, dy + dh], 3, fill=C_PCB, outline=(34, 54, 48), width=2)
    for i in range(4):
        yy = dy + 6 + i * dh // 4
        d.line([dx + 4, yy, dx + dw - 4, yy], fill=(22, 48, 40), width=1)
    small_key(d, dx + int(6.0 * sc), dy + int(5.6 * sc), sc, 2.5)
    small_key(d, dx + int(14.0 * sc), dy + int(5.6 * sc), sc, 2.5)
    pedal_cap(d, dx + int(8.0 * sc), dy + int(11.6 * sc), sc, 9.0, 5.0)
    pedal_cap(d, dx + int(18.0 * sc), dy + int(11.6 * sc), sc, 9.0, 5.0)
    start_btn(d, dx + int(45.0 * sc), dy + int(8.0 * sc), sc)
    d.text((dx + int(3.0 * sc), dy + dh + 6), "转向左 转向右 ｜ 油门 刹车 ｜ 启动", font=font(10), fill=C_DIM)
    d.text((x0 + 20, y0 + 250), "② 键帽尺寸对比（为什么用小键）", font=font(13, True), fill=(176, 182, 194))
    cy = y0 + 300
    d.text((x0 + 34, cy - 34), "旧 Ø8.5（大、松）", font=font(11), fill=C_DIM)
    d.text((x0 + 190, cy - 34), "新 Ø5.5（小、密、更像车）", font=font(11), fill=C_GREEN)
    r1, r2 = int(4.25 * 10), int(2.75 * 10)
    d.ellipse([x0 + 34, cy - r1, x0 + 34 + 2 * r1, cy + r1], fill=(78, 84, 96), outline=(128, 134, 148), width=2)
    d.ellipse([x0 + 190, cy - r2, x0 + 190 + 2 * r2, cy + r2], fill=(78, 84, 96), outline=(128, 134, 148), width=2)
    d.text((x0 + 34, cy + 78), "键距 8mm；帽顶低于甲板凸边 0.3mm；按下行程 2.5mm", font=font(11), fill=C_DIM)
    d.text((x0 + 20, y0 + 420), "踏板用同一 TS-1187A 轻触开关，只换键帽：\n9×5 斜面帽 + 防滑筋，行程 2.5mm、2~3N", font=font(11), fill=C_ACC)


def table(d, x0, y0, W):
    rows = [
        ("包裹方式", "屏幕+按键全包（最整）", "只包屏幕/电池，按键裸露甲板（推荐）", "只有边框，PCB 全露"),
        ("按键手感", "隔一层壳，行程受公差影响", "小键直按，行程 2.5mm、干脆", "同上，更“裸”"),
        ("打印/装配", "前壳一体，孔多公差大", "少一半结构，装配快、易维修", "最简单，PCB 承力"),
        ("防尘/误触", "最好，但口袋仍会误触", "中等：1.5mm 凸边 + 按键低于边沿", "最差"),
        ("厚度", "22mm", "22mm（踏板/电池藏后层）", "21~22mm"),
        ("推荐", "稳妥但笨", "★ 推荐", "仅桌面把玩"),
    ]
    d.text((x0, y0), "三种包裹方式对比", font=font(20, True), fill=C_TXT)
    y = y0 + 36
    cols = [x0, x0 + 190, x0 + 640, x0 + 1180]
    for i, hh in enumerate(["对比项", "全包壳（v0.3.1）", "半开放甲板（推荐）", "全开放框"]):
        d.text((cols[i], y), hh, font=font(14, True), fill=(150, 156, 168))
    y += 26
    for r in rows:
        d.text((cols[0], y), r[0], font=font(13, True), fill=C_TXT)
        for i in range(1, 4):
            d.text((cols[i], y), r[i], font=font(13), fill=(178, 182, 192))
        y += 24
        d.line([x0, y - 5, x0 + W, y - 5], fill=(46, 50, 58), width=1)


def main():
    W, H = 2800, 1760
    im = Image.new("RGB", (W, H), (17, 19, 24))
    d = ImageDraw.Draw(im)
    d.text((50, 34), "结构讨论：半开放按键甲板 + 小按键布局（60×40×22mm）", font=font(34, True), fill=(238, 241, 248))
    d.text((50, 82), "参考视频布局：上排左右转向，下排油门/刹车两个小踏板键，右侧启动；按钮全部改小（Ø5.5）", font=font(16), fill=(150, 156, 168))

    hh = front(d, 60, 170)
    d.text((60, 170 + hh + 20), "正面：上半壳夹屏，下半为开放甲板；①左转 ②右转 ③油门 ④刹车 ⑤启动", font=font(13), fill=(160, 166, 178))

    side(d, 60, 900)
    d.text((60, 900 + 22 * S + 22), "侧面：屏幕/电池封闭，甲板敞开；踏板 8°/2.5mm，启动键也缩短到 4mm", font=font(13), fill=(160, 166, 178))

    pedal_detail(d, 1150, 170)
    deck_variants(d, 1150, 690)
    table(d, 60, 1360, W - 120)
    d.text((60, 1612), "说明：踏板 = 小键帽 + 轻触开关，和普通键同款开关，只换 9×5 斜面帽与防滑筋；后续可换 SS49E 霍尔做线性。", font=font(13), fill=(150, 156, 168))
    d.text((60, 1638), "开放甲板四周留 1.5mm 凸边，按键帽顶低于凸边；所有 SMT 器件放 PCB 背面，正面只有键帽/踏板。", font=font(13), fill=(150, 156, 168))
    d.text((60, H - 26), "示意效果，尺寸为标称值；由 mech-sw 出纸面布局后再定，不打印不下单。", font=font(12), fill=(120, 126, 140))
    im.save(OUT, quality=92)
    print("saved", OUT, im.size)


if __name__ == "__main__":
    main()
