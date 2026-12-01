import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "make_template_v3_2.py")
s = io.open(p, encoding="utf-8").read()

# ---------- replacement 1: tail of draw_top ----------
i0 = s.index("    # ---- dimensions (kept outside")
i1 = s.index("def draw_mirror(")
tail = '''    # ---- dimensions, all outside the body ----
    pg.dim_h(fx(0), fx(W), fy(0) - 7.0, "60.0")
    pg.dim_v(fy(0), fy(H), fx(0) - 9.0, "40.0")
    pg.dim_h(fx(12.75), fx(47.25), FY - 4.0, "34.5 屏窗")
    pg.dim_v(fy(18.0), fy(36.5), fx(W) + 6.0, "18.5")
    pg.dim_h(fx(0), fx(DIAL_CX), fy(0) - 3.4, "51.0 盘心")
    pg.dim_v(fy(0), fy(DIAL_CY), fx(W) + 11.0, "8.7")
    # dial diameter leader (left of the disc)
    pg.line(fx(DIAL_CX - DIAL_R), fy(DIAL_CY), fx(DIAL_CX - DIAL_R) - 7.0,
            fy(DIAL_CY) + 2.0, C_DIM, 0.3)
    pg.text(fx(DIAL_CX - DIAL_R) - 12.0, fy(DIAL_CY) + 2.6, "Ø14.5", size=4.8,
            col=C_DIM)

    # badges (page-up = smaller page y)
    pg.badge(1, fx(SCR_CX), FY + 1.0)                                  # above body
    pg.badge(2, fx(DIAL_CX), fy(DIAL_CY + DIAL_R) - 6.0)
    pg.badge(3, fx(24.0), fy(12.5) - 3.8)
    pg.badge(4, fx(36.0), fy(12.5) - 3.8)
    pg.badge(5, fx(14.0) - 8.6, fy(7.0))
    pg.badge(6, fx(34.0) + 8.6, fy(5.9))
    pg.badge(7, fx(0.0) - 3.4, fy(6.5))
    pg.badge(8, fx(4.7), fy(36.0) - 5.4)


'''
s = s[:i0] + tail + s[i1:]

# ---------- replacement 2: detail + text ----------
i0 = s.index("def draw_detail(pg):")
i1 = s.index("def build_pdf(")
new = '''def draw_detail(pg):
    """1:1 side detail (y-z plane): bottom rim vs dial disc -> no scallop needed."""
    dx, dy = 22.0, 140.0
    def px(y):
        return dx + y

    def py(z):
        return dy + (22.0 - z)

    pg.text(dx, 134.5, "让位细节（侧视局部 1:1，y–z 剖面，靠右)" if False else
            "让位细节（侧视局部 1:1，y–z 剖面）", size=5.4, col=C_TXT)
    pg.text(dx, 148.0, "左：底条 z18–19.5（前壳凸边）；上：拨盘 z20–22。盘底与底条顶间隙 0.5mm；",
            size=4.4, col=C_GRN)
    pg.text(dx, 152.0, "盘缘 y15.95 与屏框下沿 y16.5 间隙 0.55mm → 不需要月牙让位槽。",
            size=4.4, col=C_GRN)
    pg.text(dx, 156.0, "盘缘 x43.75–58.25：距右壁内面 58.5 留 0.25mm；盘顶 z22 与前面板齐平。",
            size=4.4, col=C_GRN)
    # ground z18 / front z22
    line(pg, px(-1.0), py(18.0), px(20.0), py(18.0), C_OUT, 0.5)
    line(pg, px(-1.0), py(22.0), px(20.0), py(22.0), C_REF, 0.3, "dash")
    pg.text(px(20.5), py(18.0) - 1.0, "z18（PCB 面）", size=4.2, col=C_DIM)
    pg.text(px(20.5), py(22.0) - 1.0, "z22（前面板）", size=4.2, col=C_DIM)
    # bottom rim section
    pg.rect(px(0.0), py(19.5), px(2.5), py(18.0), C_HOLE, 0.5)
    pg.text(px(2.9), py(18.4), "底条 1.5 厚", size=4.2, col=C_HOLE)
    # disc section
    pg.rect(px(1.45), py(22.0), px(15.95), py(20.0), C_OUT, 0.6)
    pg.text(px(5.2), py(21.0) + 1.2, "拨盘 Ø14.5（z20–22）", size=4.2, col=C_TXT)
    pg.dim_v(py(20.0), py(19.5), px(-2.4), "0.5", size=4.0)
    pg.text(px(16.6), py(21.4), "屏框 y16.5（间隙 0.55）", size=4.0, col=C_DIM)


def draw_text(pg):
    pg.text(FX - 2.0, 12.0,
            "c a r - e d c    V 3 . 2 - A    赛车版结构指板（半开放甲板 + 正面拨轮）"
            "    1 : 1 顶视模板", size=10.4, col=C_TXT)
    pg.text(FX - 2.0, 17.6,
            "打印：A4 横向 / 100 %（实际大小）/ 不要勾选“适合页面”；先用下方 60 mm 校核尺验证。   "
            "用途：剪下后放在甲板上比对拨盘 / 微动 / 轻触位置。", size=5.2, col=C_TXT)
    pg.text(FX - 2.0, 21.4,
            "注：结构评审纸样；器件外形按规格书推算（拨盘 Ø14.5、编码器体 11.1x10、微动 12.8x5.8、轻触 5.1），"
            "未拿到实物实测值。", size=4.4, col=C_DIM)

    # legend (left column)
    lx, ly = FX - 2.0, 84.0
    pg.text(lx, ly, "图例（1:1，可直接剪下比对）", size=5.4, col=C_TXT)
    items = [
        ("1", "屏窗 34.5x18.5 R1（前壳屏框）"),
        ("2", "转向拨轮 SW8：盘 Ø14.5 平贴甲板面，盘顶 z22"),
        ("3", "点火 SW6：5.1 轻触 @ (24,12.5)"),
        ("4", "模式 SW7：5.1 轻触 @ (36,12.5)"),
        ("5", "油门 SW9：长柄微动 @ (14,7)，打印长柄约 10"),
        ("6", "刹车 SW10：长柄微动 @ (34,5.9)"),
        ("7", "左壁：USB-C 9.0x3.5（z16-19.5）+ 电源开关 13x6（z15.5-19.5）"),
        ("8", "2xM2 自攻 @ (4.7,36)/(55.3,36)，Ø2.7 孔 + Ø6 螺柱"),
    ]
    for i, (n, txt) in enumerate(items):
        yy = ly + 5.4 + i * 4.9
        pg.badge(int(n), lx + 2.0, yy - 0.9)
        pg.text(lx + 5.4, yy, txt, size=4.6, col=C_TXT)

    # key sizes (right column)
    kx, ky = 148.0, 84.0
    pg.text(kx, ky, "关键尺寸（mm，待实测复核）", size=5.4, col=C_TXT)
    lines_txt = [
        "整机 60x40x22，四角 R3，壁 1.5（甲板凸边 1.5）",
        "屏窗 34.5x18.5，中心距上边 12.75；屏模块 40x22x2.5",
        "甲板开口 55x14（y2.5-16.5）；PCB 55x35x1.6 R2 居中",
        "拨轮盘心 (51.0,8.7)；盘 Ø14.5 厚 2；盘底 z20 盘顶 z22",
        "编码器体 11.1x10x2，占 x45.45-56.55 / y3.7-13.7",
        "油门 (14,7)；刹车 (34,5.9)；点火 (24,12.5)；模式 (36,12.5)",
        "刹车柄扫掠 4x7 距模式 0.55；本体距拨盘 keepout 3.05",
        "电池 903040 40x30x9.5 中心 (28,20)，z6.6-16.1 不动",
        "转向 8°/格：SIQ 为 15 detent=24°/格，需固件 3:1 映射",
    ]
    for i, sline in enumerate(lines_txt):
        pg.text(kx, ky + 5.4 + i * 4.9, sline, size=4.6, col=C_TXT)

    # notes (right column, below key sizes)
    nx, ny = 148.0, 136.0
    pg.text(nx, ny, "注意（v3.2-A 评审件：不打印壳体、不下单）", size=5.4, col=C_TXT)
    notes = [
        "1. 与 v3.1 差异：拨轮由侧壁改到甲板面（盘顶 z22）；取消右壁槽与",
        "    63mm 局部加宽；电池中心 28 不动；刹车 (46,7) -> (34,5.9)。",
        "2. 轻触帽高：5.1mm 高件帽顶 z23.1，比盘顶 z22 高 1.1mm；要与盘齐",
        "    平请选 4.0mm 高轻触（帽顶 22.0）——建议接受盘略低或选 4.0mm。",
        "3. 需 hw 处理：SW3(30,8.5) 与刹车焊盘冲突；SW12(14,15)/SW13(46,15)",
        "    本体伸出甲板；J3(30,17.6) 屏下待确认；SW8 由 B 面改 F 面。",
        "4. 拨盘 0.3 keepout（图中绿虚线）内不得放元件；盘上方 z>22 不得有壳。",
        "5. 待实测：编码器总高 4.0±0.3、盘心相对焊盘 (0,+2.46)、微动柄行程。",
    ]
    for i, sline in enumerate(notes):
        pg.text(nx, ny + 5.4 + i * 4.9, sline, size=4.4, col=C_TXT)

    # 60 mm ruler
    ry = 200.0
    pg.line(FX, ry, FX + 60.0, ry, C_TXT, 0.6)
    for i in range(0, 61):
        h = 2.2 if i % 10 == 0 else (1.2 if i % 5 == 0 else 0.7)
        pg.line(FX + i, ry, FX + i, ry - h, C_TXT, 0.4)
        if i % 10 == 0:
            pg.text(FX + i - 1.0, ry - 4.6, str(i), size=4.8, col=C_TXT)
    pg.text(FX + 62.0, ry - 1.2, "mm  校核尺（这段应为 60 mm）", size=5.0, col=C_TXT)


'''
s = s[:i0] + new + s[i1:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("rewrote dims/detail/text")
