# SCH-LAYOUT-20261201 · P13 分区版式重排报告

工程 `car-edc-hw-v1` · 页 `P13`（documentUuid `260d00fb47e8bb63`）· EasyEDA 4.1.105 / daemon v1.22.0
结论摘要：**分区版式未落地**（工具在 phase B 打包处硬拒绝），**电气 0 差异**，**未新增 ERROR**，图签已补填，图面已导出。

---

## 1. 结论先说

| 项 | 结果 |
|---|---|
| 10 个分区是否落位 | **否** —— `sch zone-arrange` 4 次 dry-run 全部 `verdict: blocked`，从未进入 apply |
| 电气是否 0 差异 | **是** —— 84 器件 / 60 网络 / 267 连接逐网逐脚完全一致 |
| 是否新增 ERROR | **否** —— check 41 findings（1 error + 40 warn），与改前逐项相同 |
| 页面是否被破坏 | **否** —— 除图签文字外页面几何未改动；zone 认领已 `zones clear` 复原 |
| 图签 | **已补填**（Name / Drawed / Description 已写入并回读校验） |

---

## 2. 分区表（区名 → 位号）

| 区名 | 位号 | 数量 |
|---|---|---|
| POWER & CHARGE | U2, U3, U5, Q1, Q2, D6, SW1, R3, R13, R14, R15, R19, R20, C1, C2, C3, C19, C20, C21, C22, C26, C28 **+ U6（未归区，临时并入）** | 23 |
| USB-C | J1, R4, R5, R11, R12, R17, R18, D1, D2, C27 | 10 |
| MCU CORE | U1, C4, C5, C7, C8, C9, C10, C11, C12, C13, C14, C17, C18, C29, C30, R6 | 16 |
| XTAL / BOOT | Y1, C15, C16, JP1, R7 | 5 |
| DEBUG / SWD | J5 | 1 |
| DISPLAY | FPC1, Q3, R16, R21, C31 | 5 |
| AUDIO | U4, JP2, J4 | 3 |
| INPUT (ENC+KEY) | SW6, SW7, SW8, SW9, SW10, R22, R23, R24, C23, C24, C25 | 11 |
| RGB LED | D3, D4, D5, R8, R9, R10 | 6 |
| BATTERY | J2, R1, R2, C6 | 4 |
| **合计** | | **84** |

### 未归区清单

- **U6**（LM66100DCKR，理想二极管；引脚 VIN=BAT_RAW / GND / CE#=CE_N / NC / ST(NC) / VOUT=VSYS）。
  用户给出的 10 区清单合计 83 个位号，`sch list` 全量 84 个器件，唯一漏网就是 U6。
  已按语义并入 **POWER & CHARGE**（BAT_RAW→VSYS 的电源路径），未新增/删除任何器件。
- 校验方式：脚本比对 84 个 part 的位号集合 → 认领 84 / 唯一 84 / 遗漏 0 / 多余 0。
- 注：`sch list` 返回 89 个条目 = 84 part + 1 sheet 图框 + 4 个 netflag（3V3×3、GND×1），不是器件。

---

## 3. 每步命令与回读证据

| # | 命令 | 结果 |
|---|---|---|
| 0 | `easyeda health` | ok，daemon v1.22.0 @127.0.0.1:60832，EasyEDA 4.1.105 |
| 1 | `easyeda doc open P13 --project car-edc-hw-v1` | 成功切页 |
| 2 | `easyeda sch checkpoint`（无 `create`） | **`sch checkpoint` 只有 `list`/`restore`，没有 `create`**，`-m` 报 `unknown shorthand flag: 'm'`。改用环境变量 `EASYEDA_CHECKPOINT_LABEL=before-zone-layout` 给自动 checkpoint 打标；每个写命令前平台自动记录 checkpoint（本次记录 id 例 `20261201T014523934960500-30bc`） |
| 3 | `easyeda sch list --include-bbox --include-pins` | 89 条目 → 84 part；存档 `_list-before.json` |
| 4 | `easyeda sch connectivity --page P13` | 84 comps / 60 nets / 267 conns → `layout-before.json` |
| 5 | `easyeda sch gate` / `sch check` | 基线存档 `_gate-before.json` / `_check-before.txt` |
| 6 | `easyeda sch zones set --module "NAME=ZONE:D1,D2" ...`（两轮，10 模块 84 件） | 均成功写入 workflow JSON |
| 7 | `easyeda sch zone-plan` | 见 §4（量的是未排布现状） |
| 8 | `easyeda sch zone-arrange`（dry-run，4 组参数） | **全部 `verdict: blocked`**，见 §5 |
| 9 | `easyeda sch zones clear` | `cleared 10 schematic zone claim(s)` |
| 10 | `easyeda sch titleblock --data {...}` | 3 次尝试后成功，回读校验见 §6 |
| 11 | `easyeda sch save` → `doc reload P13` → `sch connectivity` | `saved: true`；`layout-after.json` |
| 12 | `_diff.py` 对账 | **0 差异**（§7） |
| 13 | `easyeda sch gate` / `sch check` | 与基线一致（§8） |
| 14 | `easyeda sch export-image --format png --scope page --out ...` | `✓ wrote layout-after.png (932035 bytes)` |

CLI 事实修正（供后续复用）：
- `sch checkpoint` 无 `create`；`-m` 非法；checkpoint 由写命令自动产生，标签用 `EASYEDA_CHECKPOINT_LABEL`。
- zone 枚举**没有** `top-center`/`bottom-center`，只有 `center-top`/`center-bottom`；完整枚举：
  `any, bottom, center, center-bottom, center-right, center-top, left, left-bottom, left-center, left-top, right, right-bottom, right-top, top`。
- `--module "NAME=ZONE:D1,D2"`；认领存 `~/.easyeda-agent/workflow/<project>.json`，按页持久化。
- `sch save/export-image` 正常成功时也走 stderr 打 checkpoint 行，PowerShell `2>&1` 会把它当 NativeCommandError（exit 1），属噪声，需看 `saved: true` 与 `✓ wrote` 判定。
- `--data` 传中文 JSON 时 PowerShell 5.1 会吞引号，必须用 Python `subprocess` 直接传 argv（本报告脚本 `_tb.py` / `_tb2.py`）。

---

## 4. zone-plan 校验数字

首次 `sch zone-plan`（默认参数，10 区已认领）：

```
sheetOverflow      0   ✅
partitionOverlap  44   ❌
titleBlockHits     6   ❌
moduleOutsideZone  0   ✅
labelCollisions    0   ✅
sheetMarginHits    1   ❌
```

**原因不是参数：`zone-plan` 量的是「未经 zone-arrange 的当前散乱几何」**，所以任何页在排布前跑它必然大量重叠。
即任务步骤 3（plan 必须全 0）→ 步骤 4（arrange）的顺序在本页自相矛盾：plan 只能在 arrange **之后**才有意义。
这一点已在 4 组不同 `--margin/--gutter/--title-band` 下复现，非参数问题。

---

## 5. zone-arrange 为何 blocked（核心阻塞）

4 次 dry-run，参数与结果：

| 参数 (margin/gutter/title-band) | verdict |
|---|---|
| 28 / 12 / 30（默认） | blocked |
| 16 / 8 / 22 | blocked |
| 10 / 6 / 14 | blocked |
| 8 / 5 / 10 | blocked |
| 6 / 4 / 8 | blocked |

报错原文（每次一字不差，说明 claims 分区无关，phase B 只按「边归属(质心回退+回退链)」打包）：

```
phase B 落位:blocked —— INPUT (ENC+KEY) 无处可放,搜索预算耗尽
(未证明无解,但本域界内没搜到):S(306)被MCU CORE挡→N(520)被图签挡→W(560)被图签挡→E(610)被图签挡
verdict: blocked(出路:进一步收敛该区,或 `sch page-new` 拆页 —— A4-only,不建议换纸)
```

定量的容量瓶颈（margin10/gutter6/band14 实测单区框）：

| 区 | 框 (raw) | 面积 |
|---|---|---|
| POWER & CHARGE | 337.0 × 424.0 | 142,888 |
| MCU CORE | 288.0 × 455.0 | 131,040 |
| INPUT (ENC+KEY) | 295.0 × 389.5 | 114,903 |
| USB-C | 331.5 × 266.0 | 88,179 |
| RGB LED | 80.0 × 355.0 | 28,400 |
| XTAL / BOOT | 79.0 × 309.0 | 24,411 |
| BATTERY | 79.0 × 298.0 | 23,542 |
| AUDIO | 169.5 × 271.0 | 45,935 |
| DISPLAY | 164.0 × 261.0 | 42,804 |
| DEBUG / SWD | 79.0 × 175.0 | 13,825 |
| **合计** | | **655,927** |

- 可用区 = 图框 1170×825 减边距减图签 keep-out `[468,0 → 1170,198]`（硬约束，702×198）≈ **795,000**。
- 填充率 **82%**，且可用区是 **L 形**（右下方被图签咬掉一块）。
- 用 `_pack.py` 做 bottom-left + 6 万次随机序列装箱（含 keepout 与 5 单位间隙）→ **no tiling found**。
  手工推导同样证伪：左列 460×809 只能容 2 个大件 + 1 列窄件；右上 694×619 里三高件
  （POWER 424 / MCU 455 / INPUT 389）无法与 DISPLAY 261 / AUDIO 271 / RGB 355 共存。
  → **10 个矩形分区在本 A4 + 该图签（Title Block Position=3）下排不下**，与参数无关。

已排除的替代路径：

- `sch autolayout --engine template --apply`：**明确拒绝**「已布线」的页 ——
  "only moves parts ... `--apply` REFUSES an active page that already has any wire, bus, netflag, netport, or netlabel"。
  本页 267 连接即已布线，故不可用。
- `sch autolayout --engine official`：破坏性整页重排（~2 min、off-grid、需 `--rewire`），违背「电气不可变」铁律，未采用。
- `sch sheet tidy`：只对「已存在的 zone 刚体」做行排；没有 zone 就无从排。

---

## 6. 图签

`easyeda sch titleblock` 三次尝试：
1. PowerShell 5.1 吞引号 → `unknown command "原理图",...`（改用 Python argv）。
2. 缺少显式显隐位 → `图签显隐未知…缺少 Description.showTitle/showValue, Name.showTitle/showValue`（硬拒绝，符合预期）。
3. 补齐 `showTitle/showValue` 布尔后成功；`titleblock-get` 回读：

| 字段 | value | showTitle | showValue |
|---|---|---|---|
| Name | car-edc 原理图 | false | false |
| Drawed | lead | false | true |
| Description | STM32F411CEU6 汽车仪表 · 60x40mm · 2 层 | false | false |

说明：Name/Description 置 `showValue:false` 是因为置 true 后，平台会把这两个字段**同时**渲染成 sheet 级浮动属性，
落在纸面外 `(0..143 × -10..-2)`，多出 2 条 `out-of-sheet` WARN 且图面难看（第一版导出的 PNG 左下角可见）。
值仍完整保存在文件里；图签表格中实际显示的是 原理图 / Schematic1 / Board1 / 绘制 lead / car-edc-hw-v1 / V1.0 / P13。

---

## 7. 电气对账（`_diff.py`）

```
before: comps=84 nets=60 conns=267
after : comps=84 nets=60 conns=267
component id sets equal: True | only-before: 0 | only-after: 0
net name sets equal: True | only-before: [] | only-after: []
nets-with-pin-set-diff: 0
pin-level connection sets equal: True | diff: 0
VERDICT: 0 差异
```

逐网逐脚的 `(componentId, pinNumber)` 集合、网名集合、器件 id 集合三者全等 → **0 差异**。
`bridge-check` 同时 PASS：`0 bridge(short), 0 orphan-stub, 0 orphan-flag, 0 orphan-tree (267 wire tree(s))`。
未跑 PCB、未跑 `pcb import-changes`。

---

## 8. gate / check 前后对比

| 阶段 | layout-lint | clusters | check | bridge-check | drc |
|---|---|---|---|---|---|
| 改前 | FAIL 1 overlap / 60 off-grid | FAIL 3 重叠 / 1 出图纸 | 41 findings（**1 error/fatal** + 40 warn） | PASS 267 tree | PASS 325 warn |
| 改后 | FAIL 1 overlap / 60 off-grid | FAIL 3 重叠 / 1 出图纸 | 41 findings（**1 error/fatal** + 40 warn） | PASS 267 tree | PASS 325 warn |

**未新增 ERROR**：唯一 error 仍是历史遗留的 `out-of-sheet`（导线 `edafd24f8beb1c81` 线段 (1145,225)→(1161,225) 出纸），逐项与改前相同。

---

## 9. 遗留问题与建议

1. **10 分区排不下**是硬事实（82% 填充率 + L 形可用区 + 图签吃 702×198）。可行出路，按推荐排序：
   - **缩图签**：`Title Block Position` 由 `3` 换成占位更小的版式，或换用参考图那种细条图签模板 → 可用区从 795k 升到 ~965k，填充率降到 68%，分区大概率可排。
   - **拆页**：`sch page-new` 把 POWER/USB-C/INPUT 拆到 P14，A4 保留 7 区（工具自己给的建议）。
   - **换 A3**：平台无 set-paper-size API，需换图纸模板，改动面大。
2. 图签单元格 `<U6>`/`C4`/`C1`/`C2`/`C3` 的位号文字压在 y=190 表格横线上（`titleblock-text-on-line` WARN，历史遗留，非本次引入），可用 `sch attribute-move` 挪进格内。
3. 现有 84 组 L1 虚拟组里有 3 处组间重叠、1 组出图纸（历史遗留，`sch destagger` 或 `sch autolayout` 可治）。
4. 35 条 `floating-pin`（14 个器件）如需消警，用 `sch no-connect --designator <REF> --pin <n>` 逐个确认后再标。
5. 顺序陷阱：任务书步骤 3（zone-plan 全 0 才 apply）在本工具实现下不成立 —— plan 必须**在 arrange 之后**跑才有意义。建议把 CLI 的 zone-plan 加上「未排布」检测，或文档里改成 plan→arrange→plan 两遍。

---

## 10. 产出文件

| 文件 | 说明 |
|---|---|
| `SCH-LAYOUT-20261201.md` | 本报告 |
| `layout-before.json` | 改前连接快照（84/60/267） |
| `layout-after.json` | 改后连接快照（84/60/267，与 before 0 差异） |
| `layout-after.png` | 当前页面导出（2380×1672，932,035 B，sha256 `0523066…69702`） |
| `_list-before.json` | 改前位号+bbox+引脚全量 |
| `_gate-before.json` / `_check-before.txt` / `_gate-after.json` / `_check-after.txt` | 门禁前后存档 |
| `_diff.py` | 电气对账脚本 |
| `_pack.py` | 分区装箱可行性验证脚本 |
| `_tb.py` / `_tb2.py` | 图签写入脚本（绕开 PS 5.1 引号问题） |
