# -*- coding: utf-8 -*-
"""_fix_tpl_v43_text.py - replace the stale FPC-behind-panel wording."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "make_template_v4_3.py")
s = io.open(p, encoding="utf-8").read()


def sub(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:70]
    s = s.replace(old, new, 1)


sub('"FPC 21.0 / 8P-0.5 右短边出 → 竖槽 x48.43-49.9 → 座 x49.9-56.4 / y22.4-31.9（H2.0，口朝 -x）。",',
    '"FPC 21.0 / 8P-0.5 右短边出（z20.2）→ 竖槽 x48.4-50.4（净 2.0）→ 座 x49.9-56.4 / y22.4-31.9（H2.0，口朝 -x）。",')
sub('"FPC 21.0：余量在面板背面 0.84 间隙内平铺 S 折（见放大图）",',
    '"FPC 21.0：竖槽内容量仅约 9-10mm（2 层，r>=0.8，见放大图）→ 需尾长缩到 <=8-10mm 或供应商预折；不占屏下元件区",')
sub('"FPC 21.0 出右短边 → 竖槽下折 r0.8 → 连接器",',
    '"FPC 21.0 出右短边 → 竖槽 r>=0.8 S 折 → 连接器（容量见放大图）",')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched text")
