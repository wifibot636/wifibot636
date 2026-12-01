import io, os

ROOT = r'E:\6_harness\car-edc'

# 1) fix docs heading consistency
docs_dir = os.path.join(ROOT, 'docs')
doc = None
for n in os.listdir(docs_dir):
    if n.startswith('hw-v03-') and n.endswith('.md'):
        doc = os.path.join(docs_dir, n)
print('doc =', doc)
s = io.open(doc, encoding='utf-8').read()
s = s.replace('## 8.12 v0.3g-rev3', '## §8.12 v0.3g-rev3', 1)
io.open(doc, 'w', encoding='utf-8', newline='').write(s)
print('doc heading ok', len(s))

# 2) coord-check: append rev3 note
cc = os.path.join(ROOT, 'hw', 'car-edc-hw-v1', 'exports', 'car-edc-hw-v1_coord-check-v0.3g.md')
t = io.open(cc, encoding='utf-8').read()
note = """
## v0.3g-rev3 补充注记（SW1 换型后）
- 本表前述「SW1 内包络 x<=10.5 / SS12D00G3」已**作废**；v0.3g-rev3 实际 SW1 = **MSK12C02/C431540**，本体 case x2.50..8.08 / y11.14..19.20，弹簧行程按 ~2.0mm 估；左壁开口 6.0(y)×3.5(z) @ case y12.2..18.2 / z17.8..21.3；滑块帽 5×3×2.5 外凸 1mm。
- 新增 Q2 AO3401A case(6,28)、R20 100k case(8.5,30)（屏模块投影之外）。
- 与 SW1 相关的旧间距（盘缘距 SW1 0.5、本体距 SW1 2.75）仅作历史参考，以本段为准。
"""
if 'v0.3g-rev3 补充注记' not in t:
    t = t.rstrip() + '\n' + note
    io.open(cc, 'w', encoding='utf-8', newline='').write(t)
    print('coord-check appended', len(t))
else:
    print('coord-check skip')

# 3) generator: append a rev3 bullet so future runs keep it
g = os.path.join(ROOT, 'hw', '_probe', 'gen_layout03g.py')
s = io.open(g, encoding='utf-8').read()
anchor = '    lines.append("固件：SIQ-02FVS3 = 15 detent/圈'
if anchor in s and 'rev3 note' not in s:
    add = '    lines.append("**v0.3g-rev3 note**：SW1 已换 MSK12C02，上述 SW1 相关旧间距（x<=10.5）仅历史参考；当前见 CSV 的 SW1 supersede / opening 行。")  # rev3 note\n'
    s = s.replace(anchor, add + anchor, 1)
    io.open(g, 'w', encoding='utf-8', newline='').write(s)
    print('generator patched')
else:
    print('generator skip (anchor found=%s)' % (anchor in s))
