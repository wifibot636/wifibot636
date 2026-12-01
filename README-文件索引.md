# car-edc 文件索引（2026-12-01 整理后）

> **先看 `交付\00-最新版索引.md`**：固件/BOM/屏幕 datasheet/结构/原理图 PCB/预览图的最新版都在 `car-edc\交付\` 里，按编号分好、附版本与 sha。
> 本文件只说明仓库目录结构；`交付\` 是给“看结果”用的，下面是给开发用的原始目录。

## 快速入口

| 要找什么 | 去哪里 |
|---|---|
| **最新固件（烧录）** | `交付\01-固件\赛车固件-v2f4-声浪刹车.hex`（当前上板验证版）、`赛车固件-v2e5.hex`、`仪表盘固件-dev-v2d.hex` |
| **最新 BOM/价格** | `交付\02-BOM\BOM-v0.4-估价.xlsx` / `.md` |
| **屏幕引脚/datasheet** | `交付\03-屏幕与datasheet\`、`refs\DATASHEET\屏幕技术资料\` |
| **结构 STL/1:1 模板** | `交付\04-结构\`（当前有效 v3.3e） |
| **原理图/PCB** | `交付\05-原理图-PCB\`；工程本体 `hw\car-edc-hw-v1\` |
| **外观/赛道预览** | `交付\06-预览图\` |
| **引脚表/电源/调研/契约** | `交付\07-文档\`、`docs\` |
| **模板原理图（照抄基准）** | `refs\HDK-原理图\原理图\原理图v7.pdf` |
| **项目目标与里程碑** | `README-项目总览.md` |
| **F4 板点亮排查（历史）** | `README-点亮排查.md` |

## 目录结构

| 目录 | 内容 |
|---|---|
| `交付\` | **最新交付汇总**（固件/BOM/结构/原理图/预览/文档，按编号） |
| `docs\` | 文档源：pinmap、电源审计、接口契约、调研报告、BOM 说明；`docs\硬件\` 放硬件审计/交接/验收报告 |
| `f4_vcp_dash\` | **当前主固件工程**（STM32F411 + ST7789 + I2S；默认仪表盘，`RACE=on` 赛车）；构建产物不入库（`build-gcc\` 已在 `.gitignore`） |
| `hw\car-edc-hw-v1\` | 嘉立创 EDA 工程（`car-edc-hw-v1.eprj3`）、原理图 P13、PCB、网表、BOM、置位 CSV、DXF |
| `hw\_backup\rev6-pre-20261130\` | 11-30 rev6 硬件快照（改版前的回滚底本，95 文件） |
| `mech\` | 结构脚本（`build_*.py`/`make_*.py`）+ `exports\`（当前 v3.3e：前后壳 STL、滑钮、1:1 DXF/PDF）+ 结构 README |
| `refs\` | 参考资料：`HDK-原理图\`（厂商 v7 原理图、核心板 SchLib/PcbLib、位号图）、`DATASHEET\`（F401/F411/屏规格书） |
| `tools\` | `git-push.ps1`（远端推送；令牌走临时环境变量，不落盘） |

## 2026-12-01 整理说明

清掉了不再需要的中间物，原物全部移入 **`E:\6_harness\_trash\car-edc-clean-20261201\`**（同盘移动，可随时取回），仓库工作区从 **2129 MB / 7705 文件**降到 **83 MB / 669 文件**：

| 移出项 | 原因 |
|---|---|
| `STM32F401&411CxU6 KIT\`（1.76 GB） | 厂商 SDK/工具包；只保留 HDK 原理图与 datasheet → `refs\` |
| `lcd_cdc\`、`F4_LCD\`、`f4_kit_147\`（129 MB） | 早期点亮/CDC 验证工程，已被 `f4_vcp_dash` 取代 |
| `hw\_pilot\`（47.6 MB） | 原理图重画试点副本（网表已坏）；只留 4 份报告进 `docs\硬件\` |
| `hw\_probe\`（28.9 MB） | 旧 headless 探测脚本与日志；rev6 备份提到 `hw\_backup\` |
| `hw\car-edc-hw-v1-schclean\`（21.9 MB） | 无说明的第二工程副本 |
| `hw\car-edc-v1\`（2 MB） | rev1 旧工程 |
| `f4-preview\`（23 MB） | 历史 hex/预览/日志；当前 v2f4 hex 已存入 `交付\01-固件\` |
| `f4_vcp_dash\build-gcc\`（25.8 MB） | 编译产物，可重建 |
| `_scratch\`、`_archive\`、`.easyeda\`（22 MB） | 一次性脚本、rar 归档、EDA 导出临时件 |
| `mech\probe\`、`mech\exports` 旧版本（26 MB） | 结构探测与历史版本导出；当前 v3.3e 保留 |
| `tools\_*.ps1` | 串口探测/烧录的一次性脚本 |

保留原则：**只要现在会用到的东西** + 模板原理图（`refs\HDK-原理图\`，v7 排版照抄基准）+ rev6 回滚备份。

## 当前状态速记（2026-12-01）

- 固件：赛车 v2f4（`884F3090F502B4BE`，加声浪/刹车声/自动驾驶 PI，实测 fps 19）；仪表盘 dev v2d（`1DB1C3640F13AE06`）；赛车 v2e5（`565FA8255B56E15B`）。
- 原理图：**改人工重画**。工程内 `Schematic2/P1`（48 件，网表被工具写坏）+ `P13`（81 件/60 网/260 连接，干净旧页）；交接文档 `docs\原理图交接-20261201.md`；门禁脚本 `verify_sch.py`（48 件/43 网/174 连接逐脚一致才放行 PCB）。
- 硬件：PCB rev6 未布通（262 Connection Error、189 ratlines、layout-lint 0/100、440 crossings），rev6 快照在 `hw\_backup\rev6-pre-20261130\`。
- 结构：v3.3e 有效（60×40×22）；v4.5 压框净空 0.20 mm 待修。
- 屏幕：¥4.7 1.47" FPC 8P（1 LED+/2 GND/3 RESET/4 RS/5 SDA/6 SCL/7 VCC/8 CS），背光 PNP 低有效。
