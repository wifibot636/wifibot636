# -*- coding: utf-8 -*-
"""三种本地开车游戏画风/玩法概念图（320x172 实机分辨率，2x 拼图）。"""
import os
from PIL import Image, ImageDraw, ImageFont

D = r"E:\6_harness\car-edc\f4-preview\product"
W, H = 320, 172
S2 = 2

F_MONO = "C:/Windows/Fonts/consola.ttf"
F_MONOB = "C:/Windows/Fonts/consolab.ttf"
F_CN = "C:/Windows/Fonts/msyh.ttc"
F_CNB = "C:/Windows/Fonts/msyhbd.ttc"


def f(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def new_im():
    im = Image.new("RGB", (W, H), (8, 10, 14))
    return im, ImageDraw.Draw(im)


def frame_a(curve, anim, ai_dx=0.0, speed=132, gear=5, t_left="0:47", dist=1820):
    im, d = new_im()
    hy = 46
    # 天空
    for y in range(0, hy):
        t = y / hy
        c = (int(12 + 30 * t), int(16 + 38 * t), int(26 + 52 * t))
        d.rectangle([0, y, W, y], c)
    # 远山
    d.polygon([(0, hy), (40, 30), (78, hy)], fill=(22, 30, 40))
    d.polygon([(60, hy), (120, 22), (180, hy)], fill=(18, 26, 36))
    d.polygon([(150, hy), (230, 34), (300, hy)], fill=(22, 30, 40))
    # 路
    for y in range(hy, H):
        t = (y - hy) / (H - hy)
        off = curve * (t ** 2) * 150
        hw = 7 + 150 * (t ** 1.55)
        z = 1.0 / max(t, 1e-3)
        seg = int(z * 0.55 + anim)
        cx = W / 2 + off
        grass = (18, 46, 26) if seg % 2 == 0 else (22, 54, 30)
        d.rectangle([0, y, W, y], grass)
        d.rectangle([cx - hw, y, cx + hw, y], (46, 48, 52) if seg % 2 == 0 else (52, 54, 58))
        if seg % 2 == 0:
            d.rectangle([cx - 1.5, y, cx + 1.5, y], (220, 220, 225))
        sc = (226, 52, 52) if seg % 2 == 0 else (236, 236, 240)
        d.rectangle([cx - hw - 4, y, cx - hw, y], sc)
        d.rectangle([cx + hw, y, cx + hw + 4, y], sc)
    # 前方 AI 车
    ay = 78
    at = (ay - hy) / (H - hy)
    a_hw = 7 + 150 * (at ** 1.55)
    a_cx = W / 2 + curve * (at ** 2) * 150 + ai_dx * a_hw
    cw, ch = 18, 11
    d.rectangle([a_cx - cw / 2, ay - ch / 2, a_cx + cw / 2, ay + ch / 2], fill=(180, 184, 190), outline=(120, 124, 130))
    d.rectangle([a_cx - cw / 2 + 2, ay - ch / 2 + 2, a_cx - cw / 2 + 6, ay - ch / 2 + 5], fill=(210, 60, 60))
    d.rectangle([a_cx + cw / 2 - 6, ay - ch / 2 + 2, a_cx + cw / 2 - 2, ay - ch / 2 + 5], fill=(210, 60, 60))
    # 玩家车（中下）
    py = 150
    d.rectangle([W / 2 - 24, py - 9, W / 2 + 24, py + 10], fill=(30, 32, 36), outline=(120, 40, 40))
    d.rectangle([W / 2 - 20, py - 6, W / 2 + 20, py + 4], fill=(210, 44, 44))
    d.rectangle([W / 2 - 14, py - 12, W / 2 + 14, py - 6], fill=(24, 26, 30))
    out = im.resize((W * S2, H * S2), Image.NEAREST)
    dd = ImageDraw.Draw(out)
    dd.text((14, 8), "TIME " + t_left, font=f(F_MONOB, 26), fill=(240, 240, 245))
    dd.text((W * S2 - 162, 8), f"{speed:3d} km/h", font=f(F_MONOB, 26), fill=(240, 240, 245))
    dd.text((14, H * S2 - 34), f"GEAR {gear}", font=f(F_MONOB, 26), fill=(240, 240, 245))
    dd.text((W * S2 - 150, H * S2 - 34), f"{dist} m", font=f(F_MONOB, 26), fill=(240, 240, 245))
    return out


def frame_b(angle, ai_angle=0.30, lap=1, speed=88, gear=3):
    im, d = new_im()
    big = im.resize((W * 3, H * 3), Image.NEAREST)
    db = ImageDraw.Draw(big)
    x0, y0, x1, y1 = 24 * 3, 22 * 3, 296 * 3, 150 * 3
    r = 46 * 3
    # 路缘红白
    for k in range(24):
        a0 = k * 15
        db.arc([x0, y0, x1, y1], a0, a0 + 7, fill=(226, 52, 52), width=26)
        db.arc([x0, y0, x1, y1], a0 + 7, a0 + 15, fill=(236, 236, 240), width=26)
    # 沥青赛道（铺在路缘石内侧），中间挖空
    db.rounded_rectangle([x0 + 34, y0 + 34, x1 - 34, y1 - 34], radius=max(r - 34, 10), fill=(54, 56, 60))
    db.rounded_rectangle([x0 + 78, y0 + 78, x1 - 78, y1 - 78], radius=max(r - 78, 10), fill=(8, 10, 14))
    # 中心虚线（沿着赛道中心线，半径取在沥青带中间）
    import math
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    axr, ayr = (x1 - x0) / 2 - 56, (y1 - y0) / 2 - 56
    for k in range(48):
        a0 = k * (2 * math.pi / 48)
        a1 = a0 + 0.045
        db.line([cx + axr * math.cos(a0), cy + ayr * math.sin(a0),
                 cx + axr * math.cos(a1), cy + ayr * math.sin(a1)],
                fill=(204, 204, 210), width=3)
    # 起跑线
    db.rectangle([cx - 3, y1 - 74, cx + 26, y1 - 68], fill=(240, 240, 240))

    def car_at(a, body=(210, 44, 44), length=30, width=16):
        px = cx + axr * math.cos(a)
        py = cy + ayr * math.sin(a)
        tx, ty = -axr * math.sin(a), ayr * math.cos(a)
        ln = math.hypot(tx, ty) or 1.0
        tx, ty = tx / ln, ty / ln
        nx, ny = -ty, tx
        def corner(f, s):
            return (px + tx * length * f + nx * width * s, py + ty * length * f + ny * width * s)
        db.polygon([corner(0.5, 0.5), corner(0.5, -0.5), corner(-0.5, -0.5), corner(-0.5, 0.5)],
                   fill=body, outline=(240, 210, 210))
        db.polygon([corner(0.22, 0.28), corner(0.22, -0.28), corner(-0.05, -0.28), corner(-0.05, 0.28)],
                   fill=(28, 30, 36))

    car_at(angle)
    car_at(ai_angle, body=(186, 190, 198), length=26, width=14)
    out = big.resize((W * S2, H * S2), Image.LANCZOS)
    dd = ImageDraw.Draw(out)
    dd.text((14, 8), f"LAP {lap}/3", font=f(F_MONOB, 26), fill=(240, 240, 245))
    dd.text((W * S2 - 162, 8), f"{speed:3d} km/h", font=f(F_MONOB, 26), fill=(240, 240, 245))
    dd.text((14, H * S2 - 34), f"GEAR {gear}", font=f(F_MONOB, 26), fill=(240, 240, 245))
    dd.text((W * S2 - 150, H * S2 - 34), "1:24.6", font=f(F_MONOB, 26), fill=(240, 240, 245))
    return out


def frame_c(anim, speed=168, score=1240, player_x=1, cars=None):
    im = Image.new("RGB", (W * S2, H * S2), (8, 10, 14))
    d = ImageDraw.Draw(im)
    # 在 2x 画布上画"像素"逻辑（每逻辑像素 2px）
    def px(x, y, w, h, c):
        d.rectangle([x * 2, y * 2, (x + w) * 2 - 1, (y + h) * 2 - 1], fill=c)

    # 草地
    px(0, 0, W, H, (16, 40, 24))
    # 路面
    px(56, 0, 208, H, (44, 46, 50))
    # 车道线（滚动）
    for lane in (56, 160, 264):
        pass
    for lane_x in (108, 212):
        for k in range(-4, 10):
            y = int(k * 24 + anim) % 240 - 24
            px(lane_x - 2, y, 4, 12, (220, 220, 225))
    # 路边障碍/树
    for k in range(-3, 8):
        y = int(k * 34 + anim * 1.0) % 240 - 30
        px(18 + (k % 2) * 8, y, 12, 14, (24, 70, 40))
        px(290 - (k % 2) * 10, y + 12, 12, 14, (24, 70, 40))
    # 玩家车（1x 逻辑 = 2px）
    pxc = 56 + 104 * player_x + 52
    px(pxc - 18, 136, 36, 26, (210, 44, 44))
    px(pxc - 12, 130, 24, 8, (24, 26, 30))
    px(pxc - 14, 150, 8, 6, (12, 14, 18))
    px(pxc + 6, 150, 8, 6, (12, 14, 18))
    # AI 车
    for (lane, y) in (cars or [(0, 60), (2, 20), (1, -40)]):
        xx = 56 + 104 * lane + 38
        px(xx, y, 32, 24, (168, 172, 180))
        px(xx + 4, y + 4, 24, 8, (90, 94, 100))
    # HUD
    fnt = f(F_MONO, 26)
    d.text((16, 8), f"SCORE {score:05d}", font=fnt, fill=(235, 235, 240))
    d.text((W * S2 - 160, 8), f"{speed:3d} km/h", font=fnt, fill=(235, 235, 240))
    d.text((16, H * S2 - 34), "SPD", font=fnt, fill=(150, 155, 165))
    d.text((W * S2 - 120, H * S2 - 34), "STAGE 1", font=fnt, fill=(150, 155, 165))
    return im


def label(im, text, xy, size=26, color=(235, 235, 240), bold=True):
    d = ImageDraw.Draw(im)
    d.text(xy, text, font=f(F_CNB if bold else F_CN, size), fill=color)


def dash_panel(im, xy, w, h, title, lines, color=(210, 214, 220)):
    d = ImageDraw.Draw(im)
    x, y = xy
    d.rectangle([x, y, x + w, y + h], outline=(52, 56, 64), width=2)
    d.text((x + 14, y + 10), title, font=f(F_CNB, 24), fill=color)
    yy = y + 44
    for ln in lines:
        d.text((x + 14, yy), ln, font=f(F_CN, 19), fill=(160, 166, 176))
        yy += 26


def main():
    PW, PH = W * S2, H * S2
    gap, top, left = 24, 96, 40
    rows = []
    # 三种画风，每种两帧
    rows.append(("A", "伪 3D 公路（OutRun / 拉力视角）", [
        frame_a(0.0, 0.0, 0.2, 132, 5, "0:47", 1820),
        frame_a(-0.55, 2.4, -0.35, 104, 4, "0:36", 2310)], [
        "· 透视公路+弯道+路肩红白条+前方 AI 车",
        "· 车速/挡位/剩余时间/距离 HUD",
        "· 最像\"开车\"，工作量 8~12 人日",
    ]))
    rows.append(("B", "2D 俯视赛道（圈速赛）", [
        frame_b(2.1, 0.35, 1, 88, 3),
        frame_b(4.0, 2.5, 2, 121, 4)], [
        "· 椭圆/自定义赛道，3 圈计时，AI 车",
        "· 读数清晰、适合小屏；工作量 5~7 人日",
        "· 观感更\"玩具赛道\"，不像公路",
    ]))
    rows.append(("C", "复古像素纵向卷轴（无尽公路）", [
        frame_c(0, 168, 1240, 1, [(0, 54), (2, 18)]),
        frame_c(72, 196, 2860, 0, [(1, 40), (2, 86), (0, 4)])], [
        "· 160×86 逻辑像素放大 2 倍，最省带宽，帧率最高",
        "· 躲车流、速度递增、比距离；工作量 3~5 人日",
        "· 像素风与 EDC 味道搭，但\"汽车感\"弱",
    ]))

    total_h = top + len(rows) * (PH + 118) + 30
    total_w = left * 2 + PW * 2 + gap + 430
    sheet = Image.new("RGB", (total_w, total_h), (6, 7, 10))
    d = ImageDraw.Draw(sheet)
    d.text((left, 26), "本地开车游戏：三种画风 / 玩法方案（320×172 实机分辨率，2x 预览）",
           font=f(F_CNB, 36), fill=(240, 240, 245))
    d.text((left, 66), "统一前提：无整帧缓存（逐行/8 行带渲染）、SPI3 24Mbit/s 目标 25~30fps；编码器=方向盘、微动=油门/刹车、拨杆=换挡",
           font=f(F_CN, 20), fill=(150, 156, 166))

    y = top
    for tag, title, frames, notes in rows:
        d.text((left, y + 6), f"{tag} · {title}", font=f(F_CNB, 28), fill=(226, 90, 90) if tag == "A" else (220, 224, 230))
        fy = y + 46
        sheet.paste(frames[0], (left, fy))
        sheet.paste(frames[1], (left + PW + gap, fy))
        d.rectangle([left, fy, left + PW, fy + PH], outline=(44, 48, 56), width=2)
        d.rectangle([left + PW + gap, fy, left + PW * 2 + gap, fy + PH], outline=(44, 48, 56), width=2)
        dash_panel(sheet, (left + PW * 2 + gap * 2, fy), 430, PH, "要点", notes)
        y = fy + PH + 66

    d.text((left, total_h - 34), "同一套操作与固件框架：车库/仪表待机 → 长按进入游戏 → 比赛结束回仪表；三种画风共用控制层与声浪",
           font=f(F_CN, 20), fill=(120, 126, 136))
    out = os.path.join(D, "render_game_styles.png")
    sheet.save(out)
    print("saved", out, sheet.size)


if __name__ == "__main__":
    main()
