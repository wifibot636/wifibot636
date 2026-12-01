import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "make_template_v3_2.py")
s = io.open(p, encoding="utf-8").read()
i0 = s.index("def draw_text(pg):")
i1 = s.index("def build_pdf(")
new = '''def draw_detail(pg):
    """1:1 side detail (y-z plane): bottom rim vs dial disc, no scallop needed."""
    dx, dy = 150.0, 118.0          # page origin: dx = y0, dy = z 22.0
    def px(y):
        return dx + y

    def py(z):
        return dy + (22.0 - z)
    pg.text(dx, dy - 4.0, "让位细节（侧视局部 1:1，y–z 剖面）", size=5.8, col=C_TXT)
    # body outline between z18 and z22, y 0..20
    line(pg, px(0), py(18.0), px(20), py(18.0), C_OUT, 0.4)
    line(pg, px(0), py(18.0), px(0), py(22.0), C_OUT, 0.4)
    line(pg, px(0), py(22.0), px(20), py(22.0), C_REF, 0.3, "dash")
    # bottom rim (front shell bead): y 0..2.5, z 18..19.5
    pg.rect(px(0.0), py(19.5), px(2.5), py(18.0), C_HOLE, 0.5)
    pg.text(px(2.9), py(18.75), "底条 z18–19.5", size=4.6, col=C_HOLE)
    # dial disc section: y 1.45..15.95, z 20..22
    pg.rect(px(1.45), py(22.0), px(15.95), py(20.0), C_OUT, 0.6)
    pg.text(px(6.0), py(21.0), "拨盘 Ø14.5，z20–22", size=4.6, col=C_TXT)
    # gaps
    pg.dim_v(py(20.0), py(19.5), px(-3.0), "0.5", size=4.4)
    pg.text(px(-2.2), py(19.75), "", size=4.0)
    pg.dim_h(px(15.95), px(16.5), py(21.0) - 9.0, "0.55", size=4.4)
    pg.text(px(16.4), py(21.0) - 11.0, "屏框(bezel)下沿 y16.5", size=4.4, col=C_DIM)
    pg.text(dx, py(17.0) + 3.0,
            "结论：底条只有 z18–19.5（1.5mm 高），盘底 z20 → 0.5mm 间隙；盘缘 y15.95 距屏框 0.55mm。"
            "\\n故 v3.2-A 不需要月牙形让位，盘心 (51.0, 8.7) 可直接用（盘缘 x43.75–58.25，距右壁内面 0.25mm）。",
            size=4.8, col=C_GRN)


def draw_text(pg):
    pg.text(FX - 2.0, 12.0,
            "c a r - e d c      V 3 . 2 - A      赛车版结构指板（半开放甲板 + 正面拨轮）"
            "      60 x 40 x 22      1 : 1 顶视模板", size=10.6, col=C_TXT)
    pg.text(FX - 2.0, 18.0,
            "打印：A4 横向 / 100 %（实际大小）/ 不要勾选“适合页面”；先用下方 60 mm 校核尺验证缩放。   "
            "用途：剪下后放在甲板上比对拨盘 / 微动 / 轻触位置，纸面确认手感。",
            size=5.4, col=C_TXT)
    pg.text(FX - 2.0, 22.2,
            "注：结构评审纸样，器件外形按规格书推算（拨盘 Ø14.5、编码器本体 11.1x10、微动 12.8x5.8 本体 + 打印长柄、"
            "轻触 5.1），未拿到实物实测值。", size=4.8, col=C_DIM)

    # legend: downward from y = 84
    lx, ly = FX - 2.0, 84.0
    pg.text(lx, ly, "图例（1:1，可直接剪下比对）", size=5.8, col=C_TXT)
    items = [
        ("1", "屏窗 34.5x18.5 R1（前壳屏框，屏下压 1.2 边）"),
        ("2", "转向拨轮 SW8：盘 Ø14.5 甲板面平贴；盘顶 z22，盘缘 x43.75-58.25 / y1.45-15.95"),
        ("3", "点火 SW6：5.1x5.1 轻触 @ (24,12.5)，露头无帽"),
        ("4", "模式 SW7：5.1x5.1 轻触 @ (36,12.5)，露头无帽"),
        ("5", "油门 SW9：长柄微动 @ (14,7)；本体 12.8x5.8x7.3 + 打印长柄约 10（虚线=柄扫掠 4x7）"),
        ("6", "刹车 SW10：长柄微动 @ (34,5.9)（因拨轮占位从 46,7 左移）"),
        ("7", "左壁：USB-C 16P 开口 9.0x3.5（z16.0-19.5）+ 电源开关 13x6（z15.5-19.5）"),
        ("8", "2xM2 自攻 @ (4.7,36)/(55.3,36)，Ø2.7 过孔 + Ø6 螺柱（后侧另有 2 卡扣）"),
    ]
    for i, (n, txt) in enumerate(items):
        yy = ly + 4.6 + i * 3.6
        pg.badge(int(n), lx + 2.2, yy - 0.9)
        pg.text(lx + 5.8, yy, txt, size=4.8, col=C_TXT)

    # key sizes column
    kx, ky = 150.0, 84.0
    pg.text(kx, ky, "关键尺寸（mm，待实测复核）", size=5.8, col=C_TXT)
    lines_txt = [
        "整机 60x40x22，四角 R3，壁 1.5（甲板凸边 1.5）",
        "屏窗 34.5x18.5，中心距上边 12.75；屏模块 40x22x2.5",
        "甲板开口 55x14（y2.5-16.5）；PCB 55x35x1.6 R2 居中",
        "拨轮盘心 (51.0,8.7)：盘 Ø14.5 厚 2，盘底 z20 盘顶 z22",
        "编码器本体 11.1x10x2，占 x45.45-56.55 / y3.7-13.7",
        "油门 (14,7)；刹车 (34,5.9)；点火 (24,12.5)；模式 (36,12.5)",
        "刹车柄扫掠 4x7 距模式 0.55；本体距拨盘 keepout 3.05",
        "电池 903040 40x30x9.5 中心 (28,20)，z6.6-16.1 不动",
        "转向 8°/格：SIQ 为 15 detent=24°/格，需固件 3:1 映射",
    ]
    for i, sline in enumerate(lines_txt):
        pg.text(kx, ky + 4.8 + i * 3.5, sline, size=4.8, col=C_TXT)

    # notes column
    nx, ny = 150.0, 124.0
    pg.text(nx, ny, "注意（v3.2-A 评审件，不打印壳体、不下单）", size=5.8, col=C_TXT)
    notes = [
        "1. 与 v3.1 差异：拨轮由侧壁改到甲板面（盘顶 z22）；取消右壁槽与 63mm 局部加宽；",
        "    电池中心 28 不动、左上螺柱不动；刹车 (46,7) -> (34,5.9)。",
        "2. 轻触帽高：若用 5.1mm 高件，帽顶 z23.1，比盘顶 z22 高 1.1mm；",
        "    若要与盘面齐平，选 4.0mm 高轻触（帽顶=22.0）——建议 A 接受盘略低/或选 4.0mm。",
        "3. 需 hw 处理：SW3(30,8.5) 与刹车焊盘冲突；SW12(14,15)/SW13(46,15) 本体伸出甲板；",
        "    J3(30,17.6) 屏下需确认；SW8 由 B 面改 F 面（rot180 后信号盘距盘心 7.86-8.70）。",
        "4. 拨盘 0.3 keepout（图中绿虚线）内不得放元件；盘上方 z>22 不得有壳。",
        "5. 待实测：拨盘/编码器实物总高 4.0±0.3、盘心相对焊盘 (0,+2.46)、微动柄行程。",
    ]
    for i, sline in enumerate(notes):
        pg.text(nx, ny + 4.8 + i * 3.3, sline, size=4.8, col=C_TXT)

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
# call the detail drawing
s = s.replace("    draw_top(pg)\n    draw_mirror(pg)\n    draw_text(pg)",
              "    draw_top(pg)\n    draw_mirror(pg)\n    draw_detail(pg)\n    draw_text(pg)")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("rewrote text/detail sections")
