import io, os
g = r'E:\6_harness\car-edc\hw\_probe\gen_layout03g.py'
s = io.open(g, encoding='utf-8').read()
anchor = '    lines.append("- 固件：SIQ-02FVS3'
if anchor in s and 'rev3 note' not in s:
    add = '    lines.append("- **v0.3g-rev3 note**：SW1 已换 MSK12C02，本文前述 SW1 旧间距（x<=10.5 / SS12D00G3）仅历史参考；当前见 CSV 的 SW1 supersede / opening 行。\\n")  # rev3 note\n'
    s = s.replace(anchor, add + anchor, 1)
    io.open(g, 'w', encoding='utf-8', newline='').write(s)
    print('generator patched')
else:
    print('skip', anchor in s, 'rev3 note' in s)
