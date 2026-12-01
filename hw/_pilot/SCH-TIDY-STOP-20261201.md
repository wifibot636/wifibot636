# SCH-TIDY 中断记录 2026-12-01（lead 改选拆页方案，立即停手）

状态：**已停手**。最后一次写命令 = `sch save`（saved:true）。画布几何 = 「基线 + 5 件上移 30」。

## 1. 已执行的写命令（时间顺序，全部带 EASYEDA_CHECKPOINT_LABEL）

| # | 命令 | label | 结果 |
|---|---|---|---|
| 1 | `easyeda sch destagger --project car-edc-hw-v1 --apply --max-rounds 4 --json` | `tidy-A1-destagger-apply` | applied:true，搬 2 个 3V3 netflag（x=80：right/15→down/40、right/15→up/15），markerOverlaps 2→0。**但打断了 R23**：pin1 `ENC_B`、pin2 `3V3` 丢失，conns 267→265 |
| 2 | `easyeda sch group create --members C1,C2,C3,C4,U6 --name tidy-titleblock-out` | `tidy-B1-out-titleblock` | 仅登记虚拟组 g1，无画布写入 |
| 3 | `easyeda sch group-move --group g1 --dx 0 --dy 30` | `tidy-B1-out-titleblock` | 5 件 +30 raw；内核称逐脚一致 |
| 4 | `easyeda sch checkpoint restore 20261201T015013302731900-20b0` | `tidy-rollback-A` | 回滚 #1/#3；`verified:true`，`sourceEqual:false`（平台原文比对），随后 reload 复核 **267 conns / 0 网差异** |
| 5 | `easyeda doc reload P13 --project car-edc-hw-v1` | — | 重开成功 |
| 6 | `easyeda sch group-move --group g1 --dx 0 --dy 30` | `tidy-B1-out-titleblock` | 回滚后重做「图签让位」：5 件 +30、12 棵桩线树刚性重建 |
| 7 | `easyeda sch save --project car-edc-hw-v1` | `tidy-save-stop` | `saved:true` |

未执行：分区框（`sch frame apply`）、对齐（`sch align`/`distribute`）、任何导线手改、PCB 操作。

## 2. 当前电气状态（save 后回读）
- 器件 84 / 网络 60 / 连接 267 ✔
- 与 `layout-before.json` 逐网逐脚比对：**0 差异**（`tidy-conn-final.json` vs `layout-before.json`）

## 3. 几何改动
- **改动了**，且只有 5 个器件：C1、C2、C3、C4、U6，整体 Δ=(0,+30) raw（y-up），随带 12 棵桩线/旗树同位移。
- destagger 的 2 个 netflag 位移已被 checkpoint 回滚，不在当前页面上。
- 其余 79 个器件、全部导线拓扑未动。
- 回到纯净基线只需一条：`easyeda sch checkpoint restore 20261201T015013302731900-20b0`（restore 前会自动把当前页记成 undoCheckpoint）。

## 4. check 变化（基线 41 → 33，无新增 ERROR）
- `titleblock-overlap` 7 → 2（5 个器件已出图签；剩 2 条是 x=945/975 的竖导线，y 189→205 穿 198 线）
- `titleblock-text-on-line` 5 → 0
- 新增 WARN：`designator-wire-overlap` 1、`peripheral-not-direct` 1
- 电气类（floating-pin 14、marker-overlap 2、out-of-sheet 1）与基线持平
- 历史 1 个 ERROR（出纸导线）未变

## 5. 教训（拆页方案要用）
- **`sch destagger --apply` 在本页不安全**：它重建「旗所在引脚」的桩树时，把同一 3V3 旗树下 R23 的两只脚一起丢了；它自己的对账报绿，但 `sch connectivity` 少 2 条连接。判据只能是 connectivity 快照比对。
- 安全做法：先 `sch connectivity` 存快照 → destagger apply → 立刻 connectivity 比对 → 不等就 restore。
