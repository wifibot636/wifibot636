# EDC 汽车仪表玩具 — 项目总览（多智能体协作）

> 2026-11-25 建立。Lead = 项目主管（DSH 会话）；4 个 durable agent 并行开发。
> 相关文档：`README-点亮排查.md`（固件/屏幕调试史）、`docs/jlc-eda-cli-使用手册.md`（硬件 agent）、`docs/research-*.md`、`mech/README-结构说明.md`。

## 1. 目标

把"抖音 ESP32 汽车仪表盘"复刻成一个**口袋 EDC 小玩具**：
- 双表 UI（VC 经典 / RS 曲棍球棍两种皮肤）+ 自动换挡 + 编码器油门/转向灯 + PC13 刹车 + 双击开关机 + 速度线特效；
- 声浪（MAX98357A + 小喇叭，后续阶段）；
- 3D 打印外壳 + 定制 PCB，最终单台可玩、可复刻。

当前可玩状态：STM32F411CEU6 开发板 + 1.47" 320×172 ST7789 SPI 屏 + EC11 编码器 + PC13 按键，USB CDC 日志；固件 v2.7 已构建（降挡按车速表），**待烧录**（ST-Link 暂时掉线）。

## 2. 工具链盘点（已验证）

| 工具 | 位置/版本 | 结论 |
|---|---|---|
| 嘉立创EDA专业版 | `E:\jlc\lceda-pro\lceda-pro.exe` v4.1.105.0339a6cd | CLI 可用：`doctor` ok、`session list`、`open`（`.eprj3` 目录工程支持**与编辑器双向同步**、可 `--headless`）、`invoke`（在编辑器内执行 JS 调扩展 API）、`doc api/format`（查 API 与文件格式）、`functions`、`session close`；MCP 模式见 `--mcp` |
| JLC 离线文档 | `E:\jlc\lceda-pro\docs\` | cli-for-ai.md / easyeda-cli.md / easyeda-format.md（文件格式：日志文档、`||` 分隔、坐标单位 10mil/mil） |
| SolidWorks | `D:\sw\SOILDWORKS Crop\SOLIDWORKS\SLDWORKS.exe` 2024 (32.0.1.0004) | `SldWorks.Application` COM ProgID 已注册；Python 3.14 + pywin32 可驱动（mech agent 正在验证许可证/弹窗） |
| 编译/烧录 | CubeIDE 1.17.0 自带 arm-none-eabi-gcc 12.3 + make；`STM32_Programmer_CLI.exe` | 固件构建 OK（v2.7：RAM 61.64% / ROM 11.54%）；烧录需 ST-Link 在线 |
| Node | node v24.15 / npm 11.12 / pnpm 12.3 | 可用于扩展开发/CLI 脚本 |

## 3. 团队编制（Agent Teams）

| Agent | 角色 | 写入域（workspace 相对） | 交付物 | 任务板 |
|---|---|---|---|---|
| **lead** | 项目主管：架构、接口契约、集成评审、最终验收 | 全局（评审用） | 本总览、接口契约、里程碑、集成结论 | — |
| **hw-eda** | 硬件设计：嘉立创EDA 原理图/PCB/制造文件 | `car-edc/hw/`、`car-edc/docs/jlc-*` | CLI 手册、原理图草案、后续 PCB/Gerber/BOM | task-1 |
| **mech-sw** | 结构设计：SolidWorks COM 参数化外壳 | `car-edc/mech/` | sw_probe、参数化外壳、STEP/STL/DXF、渲染图 | task-2 |
| **fw-dev** | 软件设计：STM32 固件持续开发 | `car-edc/f4_vcp_dash/`、`car-edc/f4-preview/`、`car-edc/docs/fw-*` | v2.8 及后续 hex、日志、说明 | task-3 |
| **research** | 调研：JLC EDA AI 集成 / SW COM / BOM 采购 | `car-edc/docs/research-*` | 3 份调研报告 | task-4 |
| （待增）audio-dsp | 声浪 DSP（I2S + MAX98357A） | 后续 | 合成算法、板级 bring-up | 待开 |
| （待增）qa-verify | 烧录/串口/回归测试 | `car-edc/preview/`、`car-edc/test/` | 测试报告、日志证据 | 待开 |

协作规则：
1. 每个 agent 只写自己的写入域；跨域改动先在任务板/消息里对齐；
2. 结论必须落盘（AGENTS.md：以后还会用的结论写文件，不只留在对话）；
3. Lead 做集成评审：每轮交付先看产物（文件/截图/日志）再合并结论；
4. 长操作（打样、GUI 导出、批量烧录）提前在消息里说明。

## 4. 产品三层架构与接口

```
        ┌──────────────── UI / HMI ────────────────┐
        │ 320×172 屏 UI（VC/RS 皮肤）、编码器、按键、LED │  固件 fw-dev
        ├────────────── 控制/仿真 ─────────────────┤
        │ 车辆模型（扭矩/换挡/刹车）、日志、调参协议     │  固件 fw-dev
        ├────────────── 硬件 ─────────────────────┤
        │ F411 核心、LCD、编码器、USB-C、充电、功放     │  hw-eda
        ├────────────── 结构 ─────────────────────┤
        │ 上下壳、屏幕窗、旋钮、按键、USB 口、电池仓、喇叭腔 │ mech-sw
        └─────────────────────────────────────────┘
```

接口契约（lead 维护，全部落盘）：
- `docs/pinmap.md`：MCU 引脚 ↔ 功能 ↔ 外设 ↔ 模块（固件与硬件唯一事实源）；
- `docs/interface-mech-hw.md`：PCB 外形/安装孔/连接器位置/屏幕开窗/喇叭腔/电池仓/公差；
- `docs/interface-fw-hw.md`：电气接口（SPI 速率、I2C 地址、I2S 采样率、编码器上拉、背光 PWM）；
- 结构↔硬件：JLC EDA 导出的 PCB STEP 进 SolidWorks 装配做干涉检查。

## 5. 里程碑（Gate 制）

| 阶段 | 内容 | Gate（可验收） |
|---|---|---|
| **P0 工具链** | JLC CLI/MCP 手册、SW COM 探针、v2.8 固件、BOM 调研 | 4 份文档/产物落盘 + `doctor`/probe 证据 |
| **P1 原型** | 现有开发板 + 3D 打印壳 v0.1；PCB 原理图 v0.1 | 装上电、能玩 5 分钟；原理图 ERC 通过 |
| **P2 PCB v1** | 2 层定制板（F411+LCD+EC11+USB-C+充电+功放），打样贴片 | 板到货点亮、串口日志、UI 正常 |
| **P3 结构 v1** | 按 PCB 定稿外壳，装电池、旋钮、喇叭 | 整机装配、口袋尺寸、连续运行 1h |
| **P4 声浪** | I2S + MAX98357A + 合成引擎，UI/手感打磨 | 声浪随油门/换挡变化，延迟 < 30ms |

## 6. 主要风险

1. **SolidWorks 破解版 COM 自动化**：可能弹许可证/激活窗，需用户点一下；无人值守不可用则改 CadQuery 生成 STEP 再导 SW。
2. **JLC CLI 演进中**：命令/API 随版本变，一律以本机 `--help`/`doc` 为准；GUI-only 步骤（登录、库里选型、导出某些文件）需用户操作。
3. **硬件尺寸未实测**：板/屏/编码器/电池尺寸需卡尺实测，否则外壳白打一版。
4. **ST-Link 掉线**：v2.7/v2.8 烧录被阻塞，需重插 USB。
5. **供应链**：1.47" 320×172 ST7789 屏与 F411 芯片的货期/单价波动；打样前锁 BOM。

## 7. 待用户确认（阻塞 P1 的决策）

1. **产品形态**：继续用 1.47" 320×172 横屏（当前固件已适配）、还是改 1.28" 圆屏口袋版？目标整机尺寸/重量？
2. **硬件路线**：A=定制底板 + 现有 F411 开发板（快，1~2 周出样） vs B=全定制 2 层板（小、像产品，3~4 周）——建议先 A 验证手感和结构，再 B。
3. **结构**：有没有 3D 打印机/打印服务？材料 PLA/PETG/树脂？需要用户提供卡尺实测尺寸。
4. **声浪器件**：这次是否一起采购 MAX98357A + 20~28mm 喇叭（约 ¥15）？
5. **电池**：1000mAh 软包？充电口用 USB-C（与调试口共用一个口）？

## 8. 赛车 demo 固件 v2d 交付（2026-11-30）

> 由 fw-dev 交付，Lead 已独立重建审核通过（hex/sha/RAM/ROM 复核一致、-Wall 干净）。

**产物与校验**
| 配置 | 文件 | 大小 | sha256 前16 | RAM | ROM |
|---|---|---|---|---|---|
| DEV 开发板 EDC（默认仪表） | `f4-preview\f4_vcp_dash_dev_v2d.hex` | 175995 B | `1DB1C3640F13AE06` | 80888 B (61.71%) | 62552 B (11.93%) |
| DEV 开发板赛车 demo | `f4-preview\f4_vcp_dash_race_v2d.hex` | 190748 B | `1E4877910927BDE2` | 66928 B (51.06%) | 67788 B (12.93%) |
| FORMAL 正式版 EDC / 赛车 | 只编译不烧（等 V3 板） | — | — | 80840 / 66928 B | 62100 / 67772 B |

**构建命令**（工作目录 `car-edc\f4_vcp_dash\build-gcc`，CubeIDE 自带 make/gcc 需在 PATH）
- DEV EDC：`build.cmd`（或 `make all`）
- DEV 赛车：`make RACE=on all` → `build_race\f4_vcp_dash_race_f411.hex`
- FORMAL：`make BOARD=formal all` / `make BOARD=formal RACE=on all`（只编译）

**烧录**：ST-Link（`STM32_Programmer_CLI -c port=SWD -w <hex>` 或 CubeProgrammer GUI）烧完后复位；不复位时串口应出现
`[USB] CDC configured, log start`、`[SYS] board=VALIDATION keymap=DEV build=v3.2`、`[RACE] keymap=DEV thr=PC13 brk=PB0 ...`。

**DEV 按键映射（v2d 起）**：油门 = **PC13 按住**；刹车 = **编码器按下 PB0**；转向 = 编码器 PA6/PA7（1 格 = 8°，松手 700ms 后自动回中）；模式/VC-RS = **PA8 单击**（或长按刹车 ≥1s 备用）；**取消 PC13 双击待机，上电直接点火进入行车**。FORMAL（V3 板）：油门 PB10、刹车 PB14、点火 PC13、模式 PA8、PB0 预留 aux。

**玩法**：MENU（长按刹车 800ms 开始）→ COUNTDOWN 3-2-1-GO → 3 圈 × 1500m（每 500m 检查点，过起点算圈）→ FINISH 结果页（总时间/最佳圈/名次/超车）→ 任意键回 MENU；HUD 有 LAP/POS/当前圈/BEST/距离；1Hz 日志含 `fps/draw_us/spi_us/wait_us/bands/px/spi_err/dma/presc` 与 `col/off/lap/cp/state`。

**v2d 主要变更**：两层视差山丘（随车/弯道横向偏移）、相机随 `s_car_x` 横移、出界草地纹理+裸土+红边警示+放大 OFF TRACK+尘土/持续抖动、转向自动回中、auto 接管改为任一编码器格即手动、DEV/FORMAL 按键映射宏化（`board_config.h` §9）。

**已知风险 / 待实测**
1. 山丘层按量化偏移整宽刷新天空带，实板 `bands` 可能短时 +2~4、`spi_us` 略升；若 fps<28 或 draw>12ms，把 `RACE_HILL_OFF_Q` 从 10 改 6 或只刷近层。
2. 自动回中手感（`RACE_CENTER_IDLE_MS=700`、`RACE_CENTER_DPS=90`）需用户实机确认，可调延迟/速率。
3. **dev EDC hex 因 DEV 映射变更，不再等于 v2b 的 `A4D0D739B3914352`**（预期变更，构建 hash 对比基线需更新）。
4. 24Mbit SPI 稳定性沿用 v1f/v1g 结论；异常时可 `RACE_SPI_PRESC=4` 回退 12Mbit（帧率约降一半）。
5. FORMAL 两套 build 仅编译验证，未上板；V3 硬件到位后再测。
