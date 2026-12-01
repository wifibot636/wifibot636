# REBUILD 进展与未解风险（2026-12-01 11:40）

## 硬数字
- P14 `REBUILD`（`5c64b96d00967450`）：**48 件 / 31 网 / 174 连接**（目标 48/43/174）。
- 48 件全部落在 9 个区内，`sch geometry` 复核 0 器件重叠；已 snap 到 5 单位栅格（否则 `sch connect` 直接报 "pin sits OFF the 5-unit grid"）。
- 引脚级对账（按位置把当前位号映射回目标位号后比对 `rebuild-data.json`）：**174 脚里 97 脚一致，77 脚不一致**，不一致集中在 `GND→3V3`、`CC2→3V3`、以及 U1 引脚整体错位（U1.10 期望 LED_R 实得 J2S_DIN 等）。**尚未判定是我的位号映射不可靠，还是网标真的落错网**——没有完成验证，不能宣称电气等价。

## 两个已确认的平台行为（重要，写进结论）
1. **跨页位号重名会被平台自动重标**：把 P14 的 48 件改名成 U1/C4/…/Y1 后 `doc reload` 读回是对的，但随后任何一次 `sch save` 又把它们重标成 U2/J2/J6/J7/C1…（P13 占着原名）。因此**位号不能当稳定句柄**，`sch connect --pin` 只能靠"每次读新位号"。
2. **必须落在 5 单位栅格**：`sch modify --x/--y` 传 bbox 中心值会得到 .5 坐标，`sch connect` 报 `Pin (195.5,471.5) sits OFF the 5-unit schematic grid`，且 `ok:false` 里没有明确指向栅格（只在 error.message 里），容易误判成连接器坏了。

## 中途遇到并解决的坑（节省下次时间）
- 高频 `sch connect` 连打会把 EasyEDA 连接器压到 `DEGRADED`/掉窗口：限速 350ms + 每 10 脚 save 后稳住了。
- `--doc` 切换页后第一次 `sch connectivity` 常返回 `0/0/0`（stale），要重读。
- 引脚被相邻器件挡住时 `sch connect` 报 `schematic geometry guard failed (preflight)`，改偏移/方向都不行，必须挪开障碍件（本页把去耦列从 x205/265 挪到 x300/360 才解开 U1 右侧 4 个脚）。

## 未完成
- 未 apply `p14-frames.json`（9 个红框+区名）；未写回 otherProperty；未导出 `sch-rebuild.png`；未做 `sch check`。
- 位号方案待 lead 定：建议"先删 P13 → 再把 P14 改回原名 → 保存"，否则永远会被平台重标。

## 关键文件
`rebuild-data.json`（底本） / `designator-map.json`（位置映射） / `p14-frames.json` / `connect5.py`（最新连接脚本，先读几何再映射再连） / `diff_final.py`（引脚级对账，含 `diff-final.json`） / `conn-p14d.json` / `p13-*.json`。
