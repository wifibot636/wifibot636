import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

rows = [
    (1, "电容", "10uF 陶瓷电容", "CL10A106KP8NNNC", "C0603", 4, "C1,C2,C4,C28", "C19702", 0.05),
    (2, "电容", "100uF 电容", "CL31A107MPHNNNE", "C1206", 1, "C3", "C52922", 0.35),
    (3, "电容", "1uF 电容", "CL05A105KA5NQNC", "C0402", 3, "C5,C17,C19", "C52923", 0.02),
    (4, "电容", "100nF 电容", "CL05B104KO5NNNC", "C0402", 17, "C6,C7,C9-C14,C18,C20-C27", "C1525", 0.01),
    (5, "电容", "4.7uF 电容", "CL10A475KO8NNNC", "C0603", 1, "C8", "C19666", 0.06),
    (6, "电容", "20pF 晶振电容", "C1005NPO200JGTS", "C0402", 2, "C15,C16", "C513751", 0.03),
    (7, "LED", "红色 LED 0603（警告灯）", "KT-0603R", "0603", 2, "D1,D3", "C2286", 0.08),
    (8, "LED", "绿色 LED 0805（电源灯）", "KT-0805G", "0805", 2, "D2,D4", "C2296", 0.08),
    (9, "LED", "蓝色 LED 0603（RGB 灯）", "KT-0603B", "0603", 1, "D5", "C2290", 0.10),
    (10, "二极管", "SS14 肖特基", "SS14", "SMA", 1, "D6", "C53058726", 0.15),
    (11, "连接器", "USB-C 16P 母座（板上四脚）", "C9900000202", "USB-SMD", 1, "J1", "C9900000202", 0.60),
    (12, "连接器", "JST 1.25mm 2P 卧贴（电池/喇叭）", "WT125AL-1.25-2P", "SMD 2P", 2, "J2,J4", "C9900020374", 0.25),
    (13, "连接器", "5P 2.54 弹簧探针（SWD）", "POGO 5P", "SMD", 1, "J5", "C9900295955", 2.50),
    (14, "连接器", "XH2.54 2P 直插（DNP）", "XH2.54-2P", "THT", 2, "JP1,JP2", "-", 0.10),
    (15, "MOS", "FS8205A 双 N-MOS（电池保护）", "FS8205A", "SOT-23-6", 1, "Q1", "C32254", 0.45),
    (16, "MOS", "AO3401A P-MOS（电源开关）", "AO3401A", "SOT-23", 1, "Q2", "C15127", 0.20),
    (17, "电阻", "100kΩ", "-", "0402", 7, "R1,R2,R15,R17-R20", "C25741", 0.01),
    (18, "电阻", "2.4kΩ（充电电流）", "-", "0402", 1, "R3", "C2907730", 0.01),
    (19, "电阻", "1kΩ", "-", "0402", 2, "R4,R5", "-", 0.01),
    (20, "电阻", "10kΩ", "-", "0402", 2, "R6,R7", "-", 0.01),
    (21, "电阻", "330Ω（LED 限流）", "-", "0402", 3, "R8-R10", "-", 0.01),
    (22, "电阻", "5.1kΩ（USB CC）", "-", "0402", 2, "R11,R12", "-", 0.01),
    (23, "电阻", "100Ω（LCD 背光）", "-", "0402", 2, "R13,R16", "-", 0.01),
    (24, "电阻", "2kΩ（充电指示）", "-", "0402", 1, "R14", "-", 0.01),
    (25, "开关", "电源拨动开关 MSK12C02（H1.4）", "MSK12C02", "SMD", 1, "SW1", "C431540", 0.50),
    (26, "开关", "轻触开关 TS-1187A（H4.5）", "TS-1187A-B-A-B", "SMD 5.1x5.1", 2, "SW6,SW7", "C2885114", 0.12),
    (27, "开关", "拨轮编码器 SIQ-02FVS3-360", "SIQ-02FVS3", "SMD", 1, "SW8", "-", 7.00),
    (28, "开关", "长柄微动 HX DM1-3P（油门/刹车）", "HX DM1-3P 1A", "THT", 2, "SW9,SW10", "-", 1.50),
    (29, "芯片", "MCU STM32F411CEU6", "STM32F411CEU6", "UFQFPN48", 1, "U1", "-", 13.00),
    (30, "芯片", "TP4056 锂电池充电", "TP4056", "ESOP-8", 1, "U2", "C382139", 0.60),
    (31, "芯片", "AP2112K-3.3 LDO", "AP2112K-3.3TRG1", "SOT-25-5", 1, "U3", "-", 0.55),
    (32, "芯片", "MAX98357A I2S 功放", "MAX98357AETE+T", "TQFN-16", 1, "U4", "-", 7.50),
    (33, "芯片", "DW01A 锂电保护", "DW01A", "SOT-23-6", 1, "U5", "-", 0.30),
    (34, "芯片", "LM66100 理想二极管", "LM66100DCKR", "SC-70-6", 1, "U6", "-", 2.50),
    (35, "晶振", "25MHz 无源晶振", "NX5032GA-25MHz", "5032", 1, "Y1", "-", 1.80),
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "BOM 估价 v0.4"
hdr = ["序号", "类别", "中文名称/用途", "型号", "封装", "数量", "位号", "立创编号", "参考单价(元)", "小计(元)", "备注"]
ws.append(hdr)
for r in rows:
    no, cat, name, mpn, fp, qty, refs, lcsc, up = r
    ws.append([no, cat, name, mpn, fp, qty, refs, lcsc, up, round(qty * up, 2), ""])
total = round(sum(r[5] * r[8] for r in rows), 2)
ws.append([])
ws.append(["", "", "元件合计（不含屏/电池/喇叭/PCB/外壳）", "", "", "", "", "", "", total, "参考价"])

# 整机估算
ws2 = wb.create_sheet("整机成本估算")
items = [
    ("PCB 打样 5 片（55×35 2 层，JLC 含邮，按 5 片摊 1 片）", 10.00, 1),
    ("贴片元件（上表合计）", total, 1),
    ("锂电池 903040 1000mAh", 12.00, 1),
    ("20mm 4Ω 喇叭", 3.00, 1),
    ("屏幕（FPC 裸屏 + 转接板，现款）", 18.00, 1),
    ("外壳 3D 打印（光敏/树脂，2 件+帽）", 12.00, 1),
    ("杂项（排线/螺丝/泡棉/胶）", 8.00, 1),
]
ws2.append(["项目", "参考单价(元)", "数量", "小计(元)", "备注"])
for n, p, q in items:
    ws2.append([n, p, q, round(p * q, 2), "参考价，实际按采购为准"])
ws2.append(["整机单套合计（首套，PCB 按 5 片摊 1 片）", "", "", round(sum(p*q for _, p, q in items) / 1, 2), "PCBA 手焊；若外发 SMT 另加 50-100 元/次"])
ws2.append(["若只买 1 片 PCB（打样费全摊）", "", "", round(sum(p*q for _, p, q in items) + 50 - 10, 2), "打样 5 片更划算"])

for sh in (ws, ws2):
    for c in sh[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="305496")
    widths = [6, 8, 30, 24, 16, 6, 26, 14, 12, 10, 14]
    for i, w in enumerate(widths[: sh.max_column], start=1):
        sh.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

out = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_BOM_v0.4-估价.xlsx"
wb.save(out)

md = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\BOM_v0.4-估价.md"
with open(md, "w", encoding="utf-8") as f:
    f.write("# V3 硬件 BOM（v0.4 估价版）\n\n> 参考价为立创常见价，实际以下单为准；DNP/预留件不计入。\n\n")
    f.write("| 序号 | 类别 | 中文名称/用途 | 型号 | 封装 | 数量 | 位号 | 立创编号 | 参考单价 | 小计 |\n")
    f.write("|---|---|---|---|---|---:|---|---|---:|---:|\n")
    for r in rows:
        no, cat, name, mpn, fp, qty, refs, lcsc, up = r
        f.write(f"| {no} | {cat} | {name} | {mpn} | {fp} | {qty} | {refs} | {lcsc} | ¥{up:.2f} | ¥{qty*up:.2f} |\n")
    f.write(f"\n**元件合计（不含屏/电池/喇叭/PCB/外壳）：≈ ¥{total:.2f}**\n\n")
    f.write("## 整机成本估算\n\n| 项目 | 参考单价 | 数量 | 小计 |\n|---|---:|---:|---:|\n")
    for n, p, q in items:
        f.write(f"| {n} | ¥{p:.2f} | {q} | ¥{p*q:.2f} |\n")
    f.write(f"| **整机单套合计（首套，PCB 按 5 片摊 1 片）** |  |  | **≈ ¥{sum(p*q for _, p, q in items):.2f}** |\n")
    f.write(f"| 若只做1片（打样费全摊） |  |  | ≈ ¥{sum(p*q for _, p, q in items)+50-10:.2f} |\n")
print("saved", out, md, "components total", total)
