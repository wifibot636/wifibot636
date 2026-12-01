# 电源模块切除报告（P13 单页，2026-12-01）

## 0. 结论
- **删件成功**：84 → **53 件**（删 32 件 + 新增 J3），网络 60 → **51**，连接 267 → **187**。
- **没有误删**：`3V3`/`GND`/`VBUS_5V`/`VBUS_DET`/`USB_DP`/`USB_DM` 六条关键网全部还在，脚位齐全。
- **新增电源入口 J3（PWR_IN）已就位并连好**：1 脚→`3V3`，2 脚→`GND`。
- **遗留 2 类问题**（需要拍板，我没擅自处理，见 §5）：U6 成了孤儿芯片、5 条单脚网。
- **版式部分没做完**（8 区分框+归位），时间盒用完，见 §6。当前页仍是删件后的原始散点布局。

## 1. 基线与 checkpoint
- `EASYEDA_CHECKPOINT_LABEL=before-power-cut` 后取基线 → `before-cut.json`：**84 件 / 60 网 / 267 连接**。
- 每批删除前的自动 checkpoint id（`sch checkpoint restore <id>` 可回滚）：
  批1 `20261201T020821508636600-07fc` · 批2 `20261201T020844066784600-3e34` · 批3 `20261201T020905863237600-1c60` · 批4 `20261201T020927207760100-411c`
- 关键点：`sch prim-delete` **默认级联**删除被删器件的桩线+网标（`--no-cascade` 才保留），所以没有留下悬空导线/孤儿旗标——`gate` 的 bridge-check 实测 **0 orphan-stub / 0 orphan-flag / 0 orphan-tree**。

## 2. 删除执行（32 件，4 批各 8 件，每批 save → doc reload → connectivity）
| 批 | 位号 | 删后 件/网/连 |
|---|---|---|
| 1 | U2 U3 U5 Q1 Q2 D6 SW1 J2 | 76 / 57 / 233 |
| 2 | R1 R2 R3 R13 R14 R15 R19 R20 | 68 / 54 / 217 |
| 3 | C1 C2 C3 C6 C19 C20 C21 C22 | 60 / 53 / 201 |
| 4 | C26 C28 C13 C14 C17 C18 C29 C30 | **52 / 51 / 185** |

每批均 `saved: true` + `doc reload` 成功（`✓ reloaded schematic … saved → closed → reopened`），无一批掉到异常值。第四批后与离线模拟（`sim_cut.py`）预测**逐项吻合**。

## 3. 消失的网络（9 条，全部属于被删的电源/电池块）
`SYS`、`BAT_RAW`(残 1 脚)、`PROT_VDD`、`PROT_VM`、`PROT_COUT`、`PROT_DOUT`、`PROT_D`、`PROG_2K4`、`GATE`、`B_MINUS`
—— 实际 VANISH 共 9：`B_MINUS` `GATE` `PROG_2K4` `PROT_COUT` `PROT_D` `PROT_DOUT` `PROT_VDD` `PROT_VM` `SYS`。
**新增网络 0 条**（无意外新网）。

### 关键网存活确认（删后脚数）
| 网 | 删后仍挂在 | 判定 |
|---|---|---|
| `3V3` | 24 脚（U1 四路 + 去耦 6 + U4 + LED/按键/调试/显示等） | ✅ 在，源只剩 J3.1（预期） |
| `GND` | 48 脚 | ✅ 在 |
| `VBUS_5V` | J1(A4/A9/B4/B9) + R4 + R5 + R17 | ✅ 在 |
| `VBUS_DET` | J1→R17/R18→C27→U1.30 | ✅ 在，分压链完整 |
| `USB_DP` / `USB_DM` | J1 ↔ U1 | ✅ 在 |
| `BAT_SENSE` | 只剩 U1.13 | ⚠️ 单脚网（原 R1/R2 分压被删） |

## 4. 新增 J3（PWR_IN）
- 器件：`XH2.54-2P`（lib `0819f05c4eef4c71ace90d822a990e87`，device `1dfd3d18fae949d884f3df4a782343d1`，封装 `CONN-SMD_2P-P2.50-WT`，LCSC C9900004348）。
- `sch place --x 380 --y 60 --designator J3`（原位号区左上，图签左侧空白，不压图签）。
- `sch connect --pin J3:1 --kind power --net 3V3 --offset 40` / `--pin J3:2 --kind gnd --net GND --offset 40`。
- 复核：`J3 pins: [('3V3','1'), ('GND','2')]`，3V3 24 脚 / GND 48 脚。**J1 未动。**

## 5. ⚠️ 需要拍板的两件事（我没擅自删/改）
1. **U6 成了孤儿芯片**：删完电源块后 U6 只剩 `GND` + 三条单脚网 `BAT_RAW`、`CE_N`，另 `VSYS`（与 U4 共 3 脚）。U6 是充电管理 IC，本来属于电源块——**删除清单里漏了它**（原 POWER 块是 U2/U3/U5/**U6**/Q1/Q2/D6/SW1…）。建议一并删；不删则它在图上无功能、且带 2 条单脚网。
2. **充电状态指示灯成孤儿**：`D1`(CHRG_N 只剩它 1 脚)、`D2`(STDBY_N 只剩它 1 脚)、`R4`/`R5`（限流电阻，仍挂 VBUS_5V）。原指示的是 U2 的充电状态，U2 删了就没意义。建议 D1/D2/R4/R5 一并删（删后 `CHRG_A`/`STDBY_A` 会一起消失）。
3. 若删 U6 + D1 D2 R4 R5：最终 **48 件**，单脚网只剩 `BAT_SENSE`（U1.13）。`BAT_SENSE` 建议改成 `no-connect` 或短接到 `3V3`/`GND`——需要用户定。

## 6. check / gate（前后）
| 指标 | 删前 | 删后 |
|---|---|---|
| findings 总数 | 33 | **29** |
| ERROR | 1（`out-of-sheet`，历史遗留） | **1（同一条 `out-of-sheet`，未新增）** |
| floating-pin | — | 32 脚 / 11 器件（WARN） |
| titleblock-overlap | 2 | **2（未降到 0）** |
| marker-overlap | — | 3 |
| missing-deliverable(partition/titleblock) | — | 2 |

`sch gate` = **FAIL**，两条阻塞：
- `clusters`：53 个虚拟组中 2 处组间重叠、1 个组探出图纸可用区；
- `check`：1 个 error = `out-of-sheet`（就是历史那条，非本次新增）。

其余全部 PASS：`layout-lint` 0 overlap / 0 pin-coincidence、`bridge-check` 0 短路 0 孤儿（187 个导线树）、`drc` native verdict PASS（0 fatal / 0 error，220 warn）。

## 7. 没做完的部分（时间盒用完）
5. **8 个分区红框 + 区名未画**；6. **器件未按区归位/对齐**（`sch align`/`sch distribute` 未跑）；因此 7 的 `titleblock-overlap` 还没降到 0、`clusters` 的 2 处重叠也还在。
   这一步要按 8 区重新排 53 件（含标签避让），实测单件平移都要 save+reload+connectivity 复核，量级 30–40 分钟，本轮没时间做。
8. PNG 已出：`E:\6_harness\car-edc\hw\_pilot\sch-page1-final.png`（803 KB，2362×1672）——注意这是**删件后、未重排**的现状图。

## 8. 复核脚本与快照
`before-cut.json`（基线）· `after-cut.json`（删完 32 件）· `after-j3.json`（加 J3 后 53/51/187）· `check-after.json`（check 全文）· `sim_cut.py`（删除前离线影响模拟，预测与实做逐项一致）· `do_delete.py`（分批删除驱动）。

## 9. 第二轮清理（U6/D1/D2/R4/R5 + NC + 删空页）
- 分批删除：`U6 D1 D2` → 50/47/179；`R4 R5` → **48/45/175**，每批 save→reload→connectivity 复核通过。
- `BAT_SENSE`：`sch disconnect --pin U1:13` 去掉桩线+网标，再 `sch no-connect --designator U1 --pin 13` → `noConnected: true`。
- 空页 P14 `sch page-delete --page 7b6fa9cb1714f61a` → `✓ deleted page`，图签 `@Page Count: 1`。
- **最终：48 件 / 44 网 / 174 连接**，单脚网 **0** 条。
- 本轮再消失 7 条网：`BAT_RAW` `CE_N` `CHRG_N` `CHRG_A` `STDBY_N` `STDBY_A` `BAT_SENSE`（比预期多 `CHRG_A`/`STDBY_A`——D1/D2 删后 R4/R5 的限流网无对端）。累计从 84 件基线共消失 16 条网，新增 0 条。
- 关键网脚数：`3V3` 24、`GND` 47、`VBUS_5V` 5、`VBUS_DET` 4、`USB_DP` 3、`USB_DM` 3。
- `sch check`：**23 findings，0 ERROR**（历史 `out-of-sheet` 也随删件消失）。剩余全为 WARN：`titleblock-overlap` 2、`marker-overlap` 3、`text-overlap`、`designator-overlap`、`missing-partition`、`hidden-titleblock`、`floating-pin` 31 脚/10 件。

### ⚠️ 新增功能隐患：U4 供电悬空
`VSYS` 现在只剩 `U4.7`、`U4.8` 两脚（功放电源），原先的源 U3 升压已删 → **U4 没有供电源**。check 抓不到（2 脚网不算孤儿）。需要用户定：把 `VSYS` 接到 `3V3`（若功放 3.3V 可用）或 `VBUS_5V`（仅插 USB 时供电），或改用带功放的模块。

## 10. 2026-12-01 10:14–10:36 U4 供电改 3V3（已完成）+ 版式第一段（未完成，工具受阻）

### 10.1 功放供电改 3.3V（完成、已验收）
- 操作：`sch disconnect --pin U4:7/U4:8`（原 VSYS）→ `sch connect --pin U4:7/U4:8 --kind power --net 3V3 --offset 18`
- 坑 1：默认 `--offset 40` 会把网标甩到 x=5，落在可用区（12..1158）外 → 4 个 ERROR out-of-sheet。改成 `--offset 18`（锚点 x=27，旗面 17..23）后全部进图。
- 坑 2：`sch connect` 有 `pin-exit-direction` 几何守卫，U4 的 VDD 脚朝左（180°），只能往左出线，不能 `--direction down`。
- 结果：`VSYS` 网彻底消失，`3V3` 24→**26 脚**，总账 **48 件 / 43 网 / 174 连接**（与拆分前 267 条不同是因为已删 36 件电源/电池件）。
- 设计说明（写进报告给用户）：功放改 3.3V 供电，8Ω 负载约 **1.4 W**（原 5V 约 1.8W），玩具音量够用；要更响再从 USB 5V 单独拉一路。

### 10.2 版式第一段：**未完成，路线判定为“手工/半自动”**
实测结论：本页 268 段导线里 **both-endpoints-on-pins = 0**，全图没有“脚到脚”的明线，全部靠“引脚→网标桩线”。在这种结构下：

- `sch group create --members <单件>` + `sch group-move --dx --dy` 逐个搬件会**静默丢连接**：搬 18 件（J1/R17/R18/C27/J3/U1/C4/C5/C7/C9/C10/C11/C12/Y1/C15/C16/JP1/R7）后 174→168，丢 `C16.2 GND`、`C27.1 VBUS_DET`、`JP1.2 BOOT0`、`R18.1 VBUS_DET`、`R7.1 BOOT0`、`U1.21 BTN_THROTTLE`；所有 group-move 返回里都没有 `"ok": true`（检测为 False）——**写入被拒但位移已部分落地**，是最危险的组合。
- 只搬 U4 一件（+90,0）也丢 5 脚：`U4.10 SPK_N`、`U4.11/15/17 GND`、`U4.14 I2S_LRCK`（右侧桩线留在原位）。
- 回滚链：`sch checkpoint restore 20261201T021623007743900-41cc` → 173（R18.1 仍缺，restore 不完美）；再 `restore 20261201T021430528119200-4ebc` 才回到 174。期间 EasyEDA 连接器还卡死一次（`document.open failed: connector did not respond` → `CONNECTOR_QUEUE_BLOCKED`），等 25s 队列排空才恢复。

**结论：`sch group-move` 不能用来做本页版式；`sch autolayout` 两条引擎都不适用**——`--engine template` 明确拒绝“已有导线的页”（`--apply` REFUSES an active page that already has any wire/netflag`），`--engine official` 是整页重排（~2min、破坏性、需 `--rewire` 从网表重建），不是“只排三个区”。
可走的下一步（按优先级）：
1. **人工框选搬**（用户在 EasyEDA 里框选一个区 → Ctrl+X → 原位 Ctrl+V 不动？不行，必须贴到目标位置）——实测本页区块 bbox 交错，框选会带进别的区器件，只能**逐件拖动**；
2. 纯 CLI 半自动：对每个要搬的器件，`group-move` 后用 `sch connectivity` 立刻比对，丢了就把丢的脚 `sch connect` 补回（每个器件 1 次比对 + 0~2 次补线，18 件约 6–8 分钟，可脚本化）；
3. `sch autolayout --engine official --rewire --apply`：整页重排，一次性但结果不可控、可能产生桩线碰撞短路，需要事后 `sch check` 兜底。

### 10.3 当前实测状态（本段结束）
- 净账：**48 器件 / 43 网络 / 174 连接**，单脚网 0，`VSYS` 0 脚。
- `sch check`：**24 findings，0 ERROR**（out-of-sheet 0、geom-net mismatch 0、dangling 0、duplicate-net-marker 0）；剩余全部 WARN：titleblock-overlap 2、marker-overlap 4、floating-pin 31 脚/10 件、missing-deliverable 2。
- `sch gate`：**FAIL**，唯一阻塞项 `clusters: 2 处组间图元重叠`（即上面 titleblock/marker 重叠）；layout-lint PASS（29 off-grid）、check PASS（0 error）、bridge-check PASS（174 wire tree、0 short/orphan）、drc PASS（0 fatal/0 error, 195 warn）。
- 快照：`E:\6_harness\car-edc\hw\_pilot\sch-p1-current.png`。
- 未做：三个区框 + 区名、器件归位、`sch-p1-part1.png`。

## 11. 2026-12-01 10:36–11:16 整区排布尝试（`sch group-arrange`）——结论：本页不适用

### 11.1 做了什么（只动"关系"，没动一个器件）
- 先清掉上一轮失败的 19 个单件虚拟组（`g1`…`g19`：`m_*` 单件组 + `tidy-titleblock-out`），`sch group ungroup --group gN`。
- 按 7 区建组，并把 lead 清单漏掉的 4 件补齐归位（48 件全覆盖、无重复）：
  | 组 id | 名称 | 成员 |
  |---|---|---|
  | g23 | POWER IN | J1,R17,R18,C27,J3 |
  | g24 | MCU CORE | U1,C4,C5,C9,C10,C11,C12,C7,R6 |
  | g25 | XTAL / BOOT | Y1,C15,C16,JP1,R7 |
  | g22 | DISPLAY | FPC1,Q3,R16,R21,C31 |
  | g26 | AUDIO | U4,JP2,J4,C8 |
  | g21 | INPUT | SW6,SW7,SW8,SW9,SW10,R22,R23,R24,C23,C24,C25 |
  | g20 | RGB LED | D3,D4,D5,R8,R9,R10,R11,R12 |
  | g27 | DEBUG / SWD | J5 |
  合计 5+9+5+5+4+11+8+1 = **48**。（lead 清单里的 44 件之外另有 J5、R6、R11、R12 共 4 件未分配，这里按功能就近归类。）

### 11.2 三条排布路径实测结果
1. `sch group-arrange --dry-run` → **失败**：`排到第 2 行时下边界不够了(还剩 14,需要 606) —— 这一页装不下这 8 个组,拆页或缩减`。原因：该命令把每个组当**刚体**，刚体尺寸=成员当前 bbox；本页 48 件是当年逐件摆的、7 个区的件在空间上完全交错（POWER IN 的 5 件横跨 x 20..1100），刚体面积合计远超图纸可用区 1146×801。
2. `sch group tidy --group g24` → **无效**：`skip:C4,C5,C9,C10,C11,C12,C7,R6(无 netport / 双{power,gnd}旗连接)`。tidy 只认 netport/双旗无源件，本页去耦全是 netflag（3V3/GND 网标），一件都不动。
3. `sch autoplace-free --designators …` → **不可用**：帮助明确写 "Parts only (never touches wires/flags)"，移动器件不搬桩线/网标，等于把引脚从网标上撕下来。

### 11.3 当前状态（未变，可交付）
- **48 器件 / 43 网络 / 174 连接**，`3V3` 26 脚、`GND` 47 脚、`VSYS` 0 脚。
- `sch check`：**0 ERROR**；WARN 剩 titleblock-overlap 2、marker-overlap 4、floating-pin 31 脚/10 件、missing-deliverable 2。
- `sch gate`：FAIL，唯一阻塞 `clusters: 2 处组间图元重叠`；layout-lint / check(0 error) / bridge-check(0 short、174 tree) / drc(0 error/195 warn) 全 PASS。
- 虚拟组 8 个已注册（持久在 `~/.easyeda-agent/workflow/car-edc-hw-v1.json`，不改画布，可被后续 `group-move`/`group-arrange` 复用）。

### 11.4 真正可行的两条路（需要 lead 选一）
- **A. 脚本化逐件搬+补线（约 40–60 min）**：对每件 `group-move`（单件组移动）→ 立刻 `sch connectivity` 比对 → 丢哪个脚就 `sch connect --pin ... --kind ... --net ...` 补回（U4 那轮已验证这套"丢 5 脚补不回→改小 offset 就补回"的手法）。风险可量化：每件最多 2 脚，逐个闭环，随时可 checkpoint 回滚。
- **B. 用户手工拖（约 20–30 min）**：EasyEDA 里直接拖器件，CLI 负责画框、区名、align、验收；用户拖完一次通知我，我做对账。
- `sch group-arrange` 只有在**每组先被人为拖紧凑**（成员 bbox 收到一张 A4 的 1/8）之后才有意义。

### 11.5 未完成
7 个红色区框 + 区名、区内 align/distribute、`sch-p1-part1.png`（当前快照仍是 `sch-p1-current.png`，无框无区名）。

## §12 P14 重建页：位号/旗标两个坑（2026-12-01 11:56 实测）

- 页 P14 `5c64b96d00967450`：**48 件全部就位**（按 footprint 分组匹配 20/20 组、48/48 件一一配对，`cur-designator-map.json`），`sch connectivity` = 48 件 / 174 连接。
- 逐脚对账（脚本 `diff_fp.py`，比"按位置最近邻"更可靠）：**174 脚中 74 脚不符**，其中 **45 脚是 GND 被写成 3V3**，其余零散信号脚（NRST/ENC_B/ENC_SW/BTN_START/OSC_OUT/CC2…）也被写成 3V3。
- 根因（探针 diag2/3/4/5）：`sch connect --kind power|ground --net GND` 读回的一致结果是 **3V3**——电源/地旗标的 net 没有跟随 `--net`，被写成页面当前电源网 3V3；`--kind net_label --net GND` 又被报 ok:false。也就是说 47 个 GND 脚不是"没连"，而是"连到了 3V3"，属于会短路的真错，必须修。
- 位号：P14 保存后平台会重新按类型编号（当前是 J7/FPC2/SW1/R26…），**位号不能当句柄**；重命名到 U1/C4… 会在下一次 save 被打回。稳定身份 = footprint + 焊盘数 + 网名集合（Jaccard），已验证 48/48 可配。
- 待办（下一步，30 min 内可做完）：对 74 个错脚先 `sch disconnect` 再以 **net_label** 或"先放 GND 电源端口符号再连线"的方式重连；每 25 脚 save + 重读；验收 48 件 / 43 网 / 174 连接、逐脚 0 差异。P13 `260d00fb47e8bb63` 全程未动。
