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
