import json, io
p = r"E:\6_harness\car-edc\hw\_pilot\HW-AUDIT-SCH-20261201.json"
d = json.load(io.open(p, encoding="utf-8"))
d["audit_snapshot"] = {"sch": "sch-now.json @ 2026-12-01 09:22", "note": "本报告基于 hw-edit 动手前的快照；hw-edit 改动（3x10k 上拉 / JP2.2->GND / U6.5 NC）之后的回归见 edit_impact 与 MD §十六"}
d["edit_impact"] = [
 {"id":"EI-1","refs":["SW8","R(新增3只)"],"net":"ENC_A / ENC_B / ENC_SW","pin":"SW8.A / SW8.B / SW8.S",
  "before":"三网各只有 2 个引脚（SW8.x + U1.16/17/18），无外部上拉；pinmap L38-39 写 10k 上拉",
  "expect":"三网各 3 个成员（+10k）；3V3 网成员 27->30；连接数 +3",
  "verify":"新增 10k 的另一端必须落 3V3；若落 VSYS/GND 或漏焊则 W-1 未闭环",
  "related":["W-1"]},
 {"id":"EI-2","refs":["JP2","U4"],"net":"GAIN","pin":"JP2.2 -> GND",
  "before":"JP2.2 悬空，GAIN 只有 JP2.1+U4.2，MAX98357A 锁存默认 9dB",
  "expect":"GAIN 网 3 个成员（+GND）；连接数 +1；器件数不变",
  "verify":"MAX98357A GAIN 接 GND 的档位本审计无法确认（见 notes 无法确认 #2），改完必须实测 1kHz 正弦音量/THD，防止落到 15dB 削顶",
  "related":["W-2"]},
 {"id":"EI-3","refs":["U6"],"net":"(NC 标记)","pin":"5 (ST)",
  "before":"unconnected-pin 37 条，其中 U6.5 ST 属电气可用",
  "expect":"unconnected 37->36；若打 NC 标记则网表仍 60 网；若接到新 NC 网络则 61 网且出现 1 个单 pin 网",
  "verify":"重算单 pin 网数量；若为 1 需在报告 N-4 里注明是 NC 网而非悬空网",
  "related":["N-2","N-4"]},
 {"id":"EI-4","refs":["SCH","PCB1"],"net":"*","pin":"*",
  "before":"sch 60 网 / 260 连接 与 pcb 305 pad 逐网 0 差异（netted pad 260）",
  "expect":"改动后 sch 连接数 264（或 265），PCB 必须重新 ECO/导入，netted pad 260->264",
  "verify":"未做 PCB 同步前，`pcb dump` 仍应是 260 netted pad —— 出现差异即视为「改图未同步」，这是本任务定义的返工风险",
  "related":["N-4"]}
]
io.open(p,"w",encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2))
print("json keys:", list(d.keys()))
print("counts:", {k: len(d[k]) for k in ("blockers","warnings","notes","decisions","edit_impact")})
