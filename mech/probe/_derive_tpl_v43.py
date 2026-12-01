# -*- coding: utf-8 -*-
"""_derive_tpl_v43.py - make_template_v4_3.py from the v4.2 template."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(HERE, "make_template_v4_2.py")
dst = os.path.join(HERE, "make_template_v4_3.py")
s = io.open(src, encoding="utf-8").read()


def sub(old, new, cnt=1):
    global s
    assert old in s, "NOT FOUND: " + old[:80]
    s = s.replace(old, new, cnt)


sub('"""make_template_v4_1.py - v4.1 screen-bay', '"""make_template_v4_3.py - v4.3 screen-bay')
sub('OUT = os.path.join(HERE, "exports", "_draft_v4_2")',
    'OUT = os.path.join(HERE, "exports", "_draft_v4_3")')
sub('PAN_W, PAN_H, PAN_T = 36.86, 19.75, 1.60',
    'PAN_W, PAN_H, PAN_T = 36.86, 19.75, 1.56')
sub('PAN_Z0, PAN_Z1 = 18.84, 20.44         # front face 20.40 = plate back 20.5 - 0.1 adhesive',
    'PAN_Z0, PAN_Z1 = 19.40, 20.96         # raised panel (glass 1.56), 1.40 clear to PCB')
sub('PLATE_Z0, PLATE_Z1 = 20.44, 22.0', 'PLATE_Z0, PLATE_Z1 = 20.96, 22.0   # frame 1.04')
sub('("面板 1.60  z18.84-20.44", C_TXT),', '("面板 1.56  z19.40-20.96", C_TXT),')
sub('("窗框 1.56  z20.44-22.0", C_TXT),', '("窗框 1.04  z20.96-22.0", C_TXT),')
sub('("泡棉槽 0.5  z20.44-20.94", C_DIM),', '("泡棉槽 0.5  z20.96-21.46", C_DIM),')
sub('"c a r - e d c    V 4 . 2  屏仓草案（裸 FPC 屏 · 仅评审）"',
    '"c a r - e d c    V 4 . 3  屏仓草案（裸 FPC 屏 · 面板抬高 · 仅评审）"')
sub('"LCM 36.86x19.75（玻璃 max 1.60）；AA 32.83x17.65；窗口 34.6x18.6 R1；窗框 20.44-22.0（1.56）+ 0.5 泡棉槽。"',
    '"LCM 36.86x19.75（玻璃 1.56，z19.40-20.96）；AA 32.83x17.65；窗口 34.6x18.6 R1；窗框 20.96-22.0（1.04）+ 0.5 泡棉槽。"')
sub('"FPC 空间 2.44  z18.0-20.44（竖槽/连接器让位）",',
    '"屏下净高 1.40  z18.0-19.40（容 MCU/晶振/SOT-23）",')
sub('"裸屏面板 1.60  z18.84-20.44（前面 20.44 贴 0.1 胶）",',
    '"裸屏面板 1.56  z19.40-20.96（前面 20.96 贴 0.1 胶）",')
sub('"前壳窗框 1.56  z20.44-22.0，背面泡棉槽 0.5 深",',
    '"前壳窗框 1.04  z20.96-22.0，背面泡棉槽 0.5 深",')
sub('"泡棉槽 0.5  z20.44-20.94（窗+0.2..+3.0 环）",',
    '"泡棉槽 0.5  z20.96-21.46（窗+0.2..+3.0 环）",')
sub('"1. 本页为 v4.2 屏仓草案（FH20 定稿 → A 深槽 z18-21，槽沿 0.8 加强带；只评审、不打印壳体、不下单）。",',
    '"1. 本页为 v4.3 屏仓草案（面板抬高 19.40-20.96；FH20 A 深槽 z18-21 + 0.8x1.0 加强带；只评审、不打印壳体、不下单）。",')
sub('"3. 面板 0.1 双面胶 + 泡棉槽内 0.5 泡棉压到窗框背面 z20.44；窗框 20.44-22.0（1.56）。",',
    '"3. 面板 0.1 双面胶 + 泡棉槽内 0.5 泡棉压到窗框背面 z20.96；窗框 20.96-22.0（1.04）；屏下净高 1.40。",')
sub('"4. FPC 出右短边（x48.43）→ 竖槽 x48.43-49.9（宽 1.47、高 2.44）→ 座（口朝 -x）；21mm 余量在面板背面平铺 S 折。",',
    '"4. FPC 21mm S 折结论：槽 2.0x9.6x3.0（r>=0.8）最多约 9-10mm，21mm 放不下 → 需尾长缩到 <=8-10mm 或供应商预折（详见 README + FPC 折法图）。",')
sub('"7. 座按 HC-FPC-0.5-8P-FH20 9.15x6.14xH2.0 建模；待 hw 最终包络 ±0.2 再微调。",',
    '"7. 让位槽三条边加 0.8x1.0 加强带（z20.0-21.0，高度受座顶 z20.0 限制）；座按 FH20 9.15x6.14xH2.0。",')

io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", dst)
