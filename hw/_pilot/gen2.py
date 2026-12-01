# -*- coding: utf-8 -*-
"""生成报告附录表格：net->pins 全表、37 条未连接脚判定表、固件映射核对表。"""
import json, io, html

P = r"E:\6_harness\car-edc\hw\_pilot"
sc = json.load(open(r"E:\6_harness\_tools\easyeda-build\sch-now.json", encoding='utf-8'))
ref = {c['id']: c['ref'] for c in sc['components']}
netname = {n['id']: n['name'] for n in sc['nets']}
nets = {}
for cn in sc['connections']:
    nets.setdefault(netname[cn['netId']], []).append(ref[cn['componentId']] + '.' + cn['pinNumber'])

order = sorted(nets, key=lambda n: (-len(nets[n]), n))
lines = []
lines.append("### 附录 A：从 IR 重建的 60 个网络（`sch connectivity --all-pages` 快照，逐条可与 `PM-BASELINE-SCH.json` 对齐）\n")
lines.append("完整原始表另存 `E:\\6_harness\\car-edc\\hw\\_pilot\\netlist.txt`；下表按引脚数排序。\n")
lines.append("| # | 网络 | 引脚数 | 成员（位号.引脚） |")
lines.append("|---|---|---|---|")
for i, n in enumerate(order, 1):
    mem = sorted(nets[n])
    if n == 'GND':
        mem_s = "（68 脚，全部为器件地/连接器 GND/屏蔽脚，全表见 netlist.txt）"
    elif len(mem) > 30:
        mem_s = "（%d 脚，全表见 netlist.txt）" % len(mem)
    else:
        mem_s = ", ".join(mem)
    lines.append("| %d | **%s** | %d | %s |" % (i, n, len(nets[n]), mem_s))

# 未连接脚判定
JUDGE = {
 ('J1','A8'): ("正常", "USB-C SBU1，USB2.0 不用", ""),
 ('J1','B8'): ("正常", "USB-C SBU2，USB2.0 不用", ""),
 ('J2','3'): ("正常", "1.25mm 2P 座定位脚", ""),
 ('J2','4'): ("正常", "1.25mm 2P 座定位脚", ""),
 ('J4','3'): ("正常", "1.25mm 2P 座定位脚", ""),
 ('J4','4'): ("正常", "1.25mm 2P 座定位脚", ""),
 ('JP2','2'): ("**缺陷**", "GAIN 跳线另一端悬空，跳线形同虚设，增益无法选择", "W-2"),
 ('SW1','3'): ("正常", "3P 拨动开关的空 throw（只用了 1=GND / 2=GATE）", ""),
 ('SW6','2'): ("可选改进", "4 脚轻触 B 脚（内部与 A 同极），建议 B 并 A、D 并 C 提升可靠性", "N-6"),
 ('SW6','4'): ("可选改进", "同上（D 脚）", "N-6"),
 ('SW7','2'): ("可选改进", "同上（B 脚）", "N-6"),
 ('SW7','4'): ("可选改进", "同上（D 脚）", "N-6"),
 ('SW8','1'): ("正常", "编码器 EH 机械固定脚", ""),
 ('SW8','2'): ("正常", "编码器 EH 机械固定脚", ""),
 ('SW8','3'): ("正常", "编码器 EH 机械固定脚", ""),
 ('SW8','4'): ("正常", "编码器 EH 机械固定脚", ""),
 ('SW8','5'): ("正常", "编码器 EH 机械固定脚", ""),
 ('SW8','6'): ("正常", "编码器 EH 机械固定脚", ""),
 ('SW9','3'): ("正常", "3P 行程开关常闭脚（用 1=GND/2=信号）", ""),
 ('SW10','3'): ("正常", "同 SW9", ""),
 ('U1','3'): ("正常", "PC14，LSE 未装（Y2 不存在）", ""),
 ('U1','4'): ("正常", "PC15，LSE 未装", ""),
 ('U1','14'): ("正常", "PA4 未用（hw-rev6 §3 曾计划作 I2C1 预留，无焊盘）", "N-7"),
 ('U1','15'): ("正常", "PA5 未用（同上）", "N-7"),
 ('U1','19'): ("**Blocker 关联**", "PB1，FORMAL 固件 BTN_TURN_R，原理图/PCB 均无焊盘", "B-1"),
 ('U1','20'): ("**Blocker 关联**", "PB2，FORMAL 固件 BTN_TURN_L，原理图/PCB 均无焊盘", "B-1"),
 ('U1','31'): ("正常", "PA10 未用（pinmap 称 UART1 测试点，实际无测试点）", "W-8"),
 ('U1','45'): ("正常", "PB8 未用（pinmap 称 I2C1 预留，无焊盘）", "N-7"),
 ('U1','46'): ("正常", "PB9 未用（同上）", "N-7"),
 ('U3','4'): ("正常", "AP2112K 的 NC 脚", ""),
 ('U4','5'): ("正常", "MAX98357A N.C.", ""),
 ('U4','6'): ("正常", "MAX98357A N.C.", ""),
 ('U4','12'): ("正常", "MAX98357A N.C.", ""),
 ('U4','13'): ("正常", "MAX98357A N.C.", ""),
 ('U5','4'): ("正常", "DW01A NC", ""),
 ('U6','4'): ("正常", "LM66100 NC", ""),
 ('U6','5'): ("正常", "LM66100 ST（状态输出，不用可悬空）", "N-2"),
}
lines.append("\n### 附录 B：37 条 unconnected-pin 逐条判定（`sch check` 的 37 条 floating-pin = `sch drc` 的 CHECKFLOATPIN）\n")
lines.append("| 位号.引脚 | 该脚功能 | 判定 | 依据 / 报告条目 |")
lines.append("|---|---|---|---|")
fl = [(i['componentId'], i['pinNumber']) for i in sc['issues'] if i['code'] == 'unconnected-pin']
pinname = {}
for c in sc['components']:
    for p in (c.get('pins') or []):
        pinname[(c['id'], str(p.get('number')))] = p.get('name') or ''
for cid, pn in sorted(fl, key=lambda x: (ref[x[0]], x[1])):
    j = JUDGE.get((ref[cid], pn), ("正常", "", ""))
    pname = pinname.get((cid, pn), '')
    lines.append("| %s.%s (%s) | %s | %s |" % (ref[cid], pn, pname, j[1], j[0] + (" → " + j[2] if j[2] else "")))
lines.append("\n> 只有 **JP2.2** 属真缺陷；PB1/PB2 属 B-1 的硬件侧空缺；其余 34 条为机械脚、器件 NC 脚或本版不用的功能脚。**单 pin 网络 = 0**，没有悬空命名网络。\n")

# 固件映射表
lines.append("### 附录 C：固件引脚映射逐条核对（证据：`f4_vcp_dash\\Inc\\board_config.h`、`Src\\encoder.c`、`Src\\gpio.c`、`Src\\main.c`、`docs\\pinmap.md` v0.3）\n")
lines.append("| 功能 | 固件证据 | 原理图 net / 物理脚 | 判定 |")
lines.append("|---|---|---|---|")
rows = [
 ("LCD SCK", "main.h / LCD 初始化（SPI3 24Mbit/s）", "LCD_SCK：FPC1.6 — U1.39 (PB3/SPI3_SCK)", "一致"),
 ("LCD MOSI(SDA)", "同上", "LCD_MOSI：FPC1.5 — U1.41 (PB5/SPI3_MOSI)", "一致"),
 ("LCD CS", "同上", "LCD_CS：FPC1.8 — U1.38 (PA15)", "一致"),
 ("LCD DC", "gpio.c:27 初值 RESET", "LCD_DC：FPC1.4 — U1.40 (PB4)", "一致"),
 ("LCD RST", "lcd 初始化", "LCD_RST：FPC1.3 — U1.42 (PB6) + C31 100nF", "一致"),
 ("背光", "lcd_core.c:81-82 lcd_io_bl(io,0) → 低=亮", "LCD_PWR：U1.43 (PB7) — R16 1k — Q3.B；Q3.E=3V3，C→LCD_LEDA", "一致（低有效，PNP 高边）"),
 ("编码器 A", "encoder.c:37-41 PA6 = AF_PP+TIM3_CH1(AF2)+内部上拉", "ENC_A：SW8.A — U1.16 (PA6)", "一致，但 FORMAL 未启用（B-1）"),
 ("编码器 B", "encoder.c PA7 = TIM3_CH2", "ENC_B：SW8.B — U1.17 (PA7)", "一致，同上"),
 ("编码器按下", "encoder.c:124 读 GPIOB PIN_0", "ENC_SW：SW8.S — U1.18 (PB0)", "一致"),
 ("油门", "board_config.h:141 FORMAL KM_THR_* = PB10", "BTN_THROTTLE：U1.21 (PB10) — SW9.2 + C23 100nF", "一致"),
 ("刹车", "board_config.h:144 FORMAL KM_BRK_* = PB14", "BTN_BRAKE：U1.27 (PB14) — SW10.2 + C24 100nF", "一致"),
 ("点火/START", "board_config.h:69 BTN_START = PC13", "BTN_START：U1.2 (PC13) — SW6.1 + C25 100nF", "一致（输入 + 内部上拉，备份域脚可用）"),
 ("模式", "board_config.h:71 BTN_MODE = PA8", "BTN_MODE：U1.29 (PA8) — SW7.1", "一致"),
 ("**转向**", "board_config.h:42 BOARD_HAS_ENCODER 0；:66-69 TURN_L=PB2 / TURN_R=PB1", "**PB1/PB2 无网络、无焊盘**", "**✗ 不一致 → B-1（Blocker）**"),
 ("LED R/G/B", "gpio.c:25 写 SET=灭（低=亮）", "LED_R：U1.10 (PA0)—R8 330Ω—D3；LED_G：PA1—R9—D4；LED_B：PA2—R10—D5", "一致（共阳、低有效）"),
 ("USB DP/DM", "USB FS Device", "USB_DP：U1.33 (PA12) — J1.A6/B6；USB_DM：U1.32 (PA11) — J1.A7/B7", "一致"),
 ("VBUS 检测", "board_config.h:161 VBUS_DET = PA9", "VBUS_DET：U1.30 (PA9) — R17 100k/R18 100k — C27 0.1µF", "一致"),
 ("SWD", "—", "SWDIO：U1.34 (PA13) — J5.2；SWCLK：U1.37 (PA14) — J5.3；NRST：U1.7 — J5.4 — C7 100nF — R6 10k→3V3", "一致"),
 ("BOOT0", "—", "BOOT0：U1.44 — R7 10k→GND，JP1.1→3V3", "一致"),
 ("HSE 晶振", "main.c:140 HSE 25MHz ×25/192/2 → 96MHz；hal_conf HSE_VALUE 25000000", "OSC_IN：U1.5 — Y1.1 — C15 20pF；OSC_OUT：U1.6 — Y1.2 — C16 20pF", "频率一致；**负载电容需改 → W-3**"),
 ("I2S", "docs\\pinmap.md L69-71 PB13/PB12/PB15", "I2S_BCLK：U1.26 (PB13) — U4.16；I2S_LRCK：U1.25 (PB12) — U4.14；I2S_DIN：U1.28 (PB15) — U4.1", "一致"),
 ("VCAP", "—", "VCAP/VCAP：U1.22 — C8 4.7µF（网络被起了两个名字，见 5.1）", "电气正确"),
]
for r in rows:
    lines.append("| %s | %s | %s | %s |" % r)

open(P + r"\_tables.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("tables ok", len(order), "nets,", len(fl), "floating")
