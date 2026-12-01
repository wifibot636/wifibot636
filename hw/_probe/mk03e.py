# -*- coding: utf-8 -*-
"""生成 gen_layout03e.py（v0.3e：盘心 case(51.0,8.7)、SW10 case(34,5.9)、电池 28）"""
src = open("gen_layout03d.py", encoding="utf-8").read()
s = src.replace("v0.3d", "v0.3e")

# --- SW8 新锚点（盘心 board(21.0,-11.3) → rot180 锚点 = 盘心 + (0,+2.46)）
old = '"SW8": ("SIQ-02FVS3", 21.45, -9.29, "F", 180, SW_NOTES["SW8"]),'
assert old in s
s = s.replace(old, '"SW8": ("SIQ-02FVS3", 21.00, -8.84, "F", 180, SW_NOTES["SW8"]),')

# --- SW10 -> board(4,-14.1) = case(34,5.9)
old = '"SW10": ("HX DM1-3P 1A", 4.0, -14.0, "F", 0, SW_NOTES["SW10"]),'
assert old in s
s = s.replace(old, '"SW10": ("HX DM1-3P 1A", 4.0, -14.1, "F", 0, SW_NOTES["SW10"]),')

# --- 结构行：盘心 / 锚点 / 盘缘 / keepout
old = [l for l in s.split("\n") if l.lstrip().startswith('("--", "DIAL CENTER (front, plan A)"')][0]
s = s.replace(old,
    '        ("--", "DIAL CENTER (front, plan A)", 21.00, -11.30, "F", "\u7528\u6237\u65b9\u6848A\uff08v0.3e\uff09\uff1a\u76d8\u5fc3 board(21.0,-11.3)=case(51.0,8.7)\uff1b\u76d8 \u00d814.5 \u2192 \u76d8\u7f18 case x43.75..58.25 / y1.45..15.95\uff08r=7.25\uff09\uff1b\u76d8\u9876 z\u224822.0\uff08\u672c\u4f53 z18..20\u3001\u76d8 z20..22\uff09"),')
old = [l for l in s.split("\n") if l.lstrip().startswith('("--", "SW8 anchor (front, rot180)"')][0]
s = s.replace(old,
    '        ("--", "SW8 anchor (front, rot180)", 21.00, -8.84, "F", "\u5c01\u88c5\u539f\u70b9 board(21.0,-8.84)=case(51.0,11.16)\uff1b\u76d8\u5fc3=\u539f\u70b9+rot180(BODY_OFF(0,2.46))=(21.0,-11.3)\uff1bA/S/C/B \u710a\u76d8 board x 17.00/19.53/22.47/25.00\u3001y -3.58\uff0c\u8ddd\u76d8\u5fc3 7.86~8.70mm > 7.25"),')
old = [l for l in s.split("\n") if l.lstrip().startswith('("--", "SW8 DIAL keepout (front)"')][0]
s = s.replace(old,
    '        ("--", "SW8 DIAL keepout (front)", 21.00, -11.30, "F", "\u6b63\u9762\u76d8\u6295\u5f71 \u00d814.5\uff08\u76d8\u4e0b\u65b9\u5355\u72ec\u5360\u7528\uff09\uff1b\u6b63\u9762\u8be5\u533a\u57df\u4e0d\u80fd\u518d\u653e\u5668\u4ef6\uff1bSW10 \u5df2\u79fb\u5230 case(34,5.9)"),')
old = [l for l in s.split("\n") if l.lstrip().startswith('("--", "DIAL RIM (front, plan A)"')][0]
s = s.replace(old,
    '        ("--", "DIAL RIM (front, plan A)", 13.75, -11.30, "F", "\u76d8\u7f18 board x 13.75..28.25 / case x43.75..58.25\uff08r7.25\uff09\uff1b\u76d8\u7f18\u79bb\u53f3\u58c1\u5185\u9762 58.5 \u7559 **0.25mm** \u2713\uff1b\u4e0b\u6cbf case y1.45 \u4ecd\u5728\u5e95\u6761 y0..2.5 \u533a\uff081.05mm\uff09\u2192 \u5e95\u6761/\u5c4f bezel \u5f00\u6708\u7259\u8ba9\u4f4d\u7531 mech \u51fa\u56fe"),')

# --- MECH_ROWS / 注解
s = s.replace('"SW8 dial center (planA)": (21.45, -11.75),', '"SW8 dial center (planA)": (21.00, -11.30),')
s = s.replace('"Micro switch SW10 brake": (4.00, -14.00),', '"Micro switch SW10 brake": (4.00, -14.10),')

# --- SW_NOTES 文本
old = [l for l in s.split("\n") if l.strip().startswith('"SW10": "HX DM1-3P')][0]
s = s.replace(old,
    '    "SW10": "HX DM1-3P 1A \u5239\u8f66\u5fae\u52a8\uff08\u65b9\u6848A \u8ba9\u4f4d\uff09\uff1a\u79fb\u5230 **case(34,5.9)=board(4,-14.1)**\uff08\u4e0e SW7 \u672c\u4f53\u7559 0.05mm \u95f4\u9699\uff09",')

# --- 预览：盘圈/孔/图注
s = s.replace('px, py = P(51.45, 8.25)', 'px, py = P(51.0, 8.7)')
s = s.replace('crect(34 - 3.2, 6 - 2.9, 34 + 3.2, 6 + 2.9, (120, 120, 120), 1, label="SW10 hole (moved)")',
              'crect(34 - 3.2, 5.9 - 2.9, 34 + 3.2, 5.9 + 2.9, (120, 120, 120), 1, label="SW10 hole (moved)")')
s = s.replace('dr.text((lx, ly), "V3 PCB layout v0.3e (plan A)  CASE 60x40 / BOARD 55x35 R2 (plain) - SW8 FRONT dial case(51.45,8.25), SW10 case(34,6), battery center 28", fill=(0, 0, 0))',
              'dr.text((lx, ly), "V3 PCB layout v0.3e (plan A)  CASE 60x40 / BOARD 55x35 R2 (plain) - SW8 FRONT dial case(51.0,8.7), SW10 case(34,5.9), battery center 28", fill=(0, 0, 0))')

# --- coord-check 风险段整体替换
start = s.index('    lines.append("\\n## \u9700\u786e\u8ba4/\u98ce\u9669\\n")')
end = s.index('    open(mdp, "w", encoding="utf-8")')
risk = '''    lines.append("\\n## 需确认/风险\\n")
    lines.append("- **v0.3e（用户方案 A 最后一次微调，Lead m01890）**：盘心 case(51.0,8.7)、SW10 case(34,5.9)、电池中心 28 不变；SW8 side F / rot180；板框普通 55x35 R2。\\n")
    lines.append("- 盘缘：case x **43.75..58.25**（离右壁内面 58.5 留 **0.25mm** ✓）／y **1.45..15.95**；下沿仍进入底条 case y0..2.5 区 **1.05mm** → **底条/屏 bezel 开月牙让位由 mech v3.2-A 出图**（Lead 已定）。\\n")
    lines.append("- SW8 焊盘：rot180 锚点 board(21.0,-8.84)=case(51.0,11.16)；信号焊盘 A/S/C/B 在 board x **17.00/19.53/22.47/25.00**、y **-3.58**，距盘心 7.86~8.70mm（>7.25，盘外 0.47mm 以上）→ **可焊不被挡**；6 机械脚在盘投影内（正常贴装）。\\n")
    lines.append("- SW10 让位（本体 13.1x6.1，中心 case(34,5.9) → x27.45..40.55 / y **2.85..8.95**）：与 SW7（y9.00..16.00）**间隙 0.05mm** ✓（不再重叠）；与 SW9 间隙 6.90mm ✓；与 SW6 间隙 0.775mm ✓；下沿距板边 0.35mm ✓；距盘缘（case x43.75）3.20mm ✓。\\n")
    lines.append("- **仍待 mech v3.2-A**：①底条/屏 bezel 月牙让位形状（盘缘在 y1.45..2.5 需 1.05mm 避让）；②甲板开口在盘心处是否扩到 Ø≥15.5 露盘；③键帽顶面标高与「和开关同一平面」的差值（盘顶 z22 vs 帽顶 20.5~21.5，结构处理，PCB 不动）。\\n")
    lines.append("- 固件：SIQ-02FVS3 = **15 detent/圈 = 24°/格**；8°/格 = 每 detent 拆 3 步（24/3）。\\n")
    lines.append("- SW8 6 个机械脚当前悬空（原理图只接 A/S/C/B）；如需屏蔽并入 GND 待评估。\\n")
'''
s = s[:start] + risk + s[end:]

open("gen_layout03e.py", "w", encoding="utf-8", newline="\n").write(s)
print("gen_layout03e.py written", len(s))
