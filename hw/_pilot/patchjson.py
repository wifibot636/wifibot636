# -*- coding: utf-8 -*-
import json
P = r"E:\6_harness\car-edc\hw\_pilot\HW-AUDIT-SCH-20261201.json"
d = json.load(open(P, encoding='utf-8'))
by = {e["id"]: e for k in d for e in d[k]}
by["D-1"]["evidence"] = ("见 B-1。board_config.h:42 `#define BOARD_HAS_ENCODER 0`；:64-69 BTN_TURN_L=PB2 / BTN_TURN_R=PB1；"
    "sch-now.json 的 connections 里没有任何 U1.19/U1.20 记录（sch check 列为 floating-pin）；"
    "pilot-board.json 的 U1 有 9 个无网络 pad；docs/pinmap.md:42 承诺 SW2(PB2)/SW3(PB1) 保留焊盘，BOM 中无此位号。")
by["D-3"]["evidence"] = ("见 W-4。网表：LCD_LEDA(Q3.3, R21.1)—R21(10Ω)—LCD_LEDP(FPC1.1, R21.2)；"
    "BOM `R21,10Ω,QR0603J10R0P05Z,C176153`（0603/0.1W）；"
    "docs/hw-rev6-LCD接口与P13分块规范.md §1 未给面板 LED 串并数与 Vf → 电流无法定量，必须实测。")
by["D-6"]["evidence"] = ("见 W-1。附录 A 第 48/49/50 行：ENC_A/ENC_B/ENC_SW 各仅 2 个引脚（SW8.A—U1.16、SW8.B—U1.17、SW8.S—U1.18）；"
    "docs/pinmap.md:38-39 写『10k 上拉』；f4_vcp_dash/Src/encoder.c:37-41 只有 `GPIO_PULLUP`（内部 30~50k）。")
by["N-3"]["fix"] = "无冲突，设计正确：插 USB 时 U6 被 CE# 关断、D6 反偏截止，VSYS=4.6V，电池只走 TP4056 充电。"
by["N-4"]["fix"] = "无需改；网表完整性已通过（60 网 / 260 连接 / 0 单 pin 网 / 0 分裂网 / 0 短路）。"
open(P, "w", encoding='utf-8', newline='\r\n').write(json.dumps(d, ensure_ascii=False, indent=2))
print("ok", {k: len(v) for k, v in d.items()})
print("D-1 ev len", len(by["D-1"]["evidence"]), "| D-3", len(by["D-3"]["evidence"]), "| D-6", len(by["D-6"]["evidence"]))
json.load(open(P, encoding='utf-8'))
print("reparse OK")
