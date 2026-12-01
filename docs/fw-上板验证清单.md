# f4_vcp_dash 固件上板验证清单（v2.8 / v2.9）

- 创建：2026-11-25
- 适用固件：`f4-preview\f4_vcp_dash_v29_shift4.hex`（v2.9，含 v2.8 峰值保持；**优先烧这个**）
  回退版本：`f4-preview\f4_vcp_dash_v28_shift3.hex`（v2.8，仅峰值保持）、
  `f4-preview\f4_vcp_dash_v27_dnspd.hex`（v2.7 现役）
- 状态：以上版本均**已构建、未烧录**（本机 ST-Link/COM 不在线）
- 说明文档：`docs\fw-v28-说明.md`、`docs\fw-v29-说明.md`

## 0. 前置条件与记录方式

1. ST-Link 在线、目标板供电后再烧录（**烧前先确认，按项目原有烧录流程**）。
2. USB CDC 枚举为 COM3（本机当前无 COM 口；换机器/首次连接以实际枚举为准），
   用串口工具打开日志（CDC 波特率任意，115200 即可），应看到 1Hz 心跳：
   `[DASH] t=... spd=... rpm=... gear=... fuel=... th=... brk=... turn=...`
3. 操作对照：**编码器按键按住 = 油门**（线性加深，松开回落）；**PC13 = 刹车**；
   双击刹车 = 开关机；待机状态长按 PC13 = 切换 VC/RS 皮肤。
4. 每条验证把串口日志存到 `f4-preview\`（建议 `serial_log_v29_board.txt`），
   在下面"实测"栏填 通过/失败 + 关键日志行 + 时间戳。

## 1. 验证项总表

| # | 版本适用 | 验证内容 | 关键判据 |
|---|---|---|---|
| ① | v2.8 / v2.9 | 107km/h 松油约 1.2s 才升挡，日志 `why=peak` | 松油到升挡间隔 ≥0.9s，`hold≈66%`、`why=peak` |
| ② | v2.8 / v2.9 | 全油升挡点仍 ~6200rpm | 每次 `up` 的 `rpm>6000` 且 `why=th` |
| ③ | v2.8 / v2.9 | 松油+刹车时不升挡 | `brk=1` 期间无 `[SHIFT] up` |
| ④ | v2.8 / v2.9 | RS 皮肤峰值保持阈值 5060rpm | RS 下 `why=peak` 时 `up≈5060`（VC 为 4940） |
| ⑤ | **v2.9** | 60km/h 滑行不再 5↔6 反复跳 | 10s 内换挡事件 ≤2，交替超 1 个来回即失败 |
| ⑥ | **v2.9** | 刹车到停挡位随车速 4→3→2→1，不原地连降 | 降挡顺序正确、间隔≥0.8s、停车后 `gear=1` |

## 2. 逐条操作步骤

### ① 松油延迟升挡（用户原始 bug）

1. 1 挡起步，全油门（按住编码器按键）加速到 3 挡、车速约 99~107km/h。
2. 保持 `th=100%` 约 0.5s，然后**完全松开**编码器按键。
3. 观察 `[THR] UP ...ms th=100%` 之后：

```
期望（v2.8/v2.9）：
  [THR] UP 4xxxms th=100%
  [SHIFT] up 3->4 rpm=48xx th=0% hold=66% up=478x spd=10x why=peak   <-- 松油后约 1.2s
判据：
  - 松油到升挡时间差 ≈1.0~1.5s（不是 v2.7 的 0.2s 立刻升）
  - rpm 在 4800~5000 之间，why=peak
失败表现：松油后 0.2s 内出现 [SHIFT] up 3->4（回到 v2.7 行为）
实测：______（日志行 / 时间戳）
```

### ② 全油升挡点不劣化

1. 1 挡全油门起步，一直加速到 6 挡（约 200km/h，注意在安全/测试台架上做）。
2. 观察每次 `[SHIFT] up`：

```
期望：rpm≈6277 / 6223 / 6212 / 6205 / 6201（1→2 / 2→3 / 3→4 / 4→5 / 5→6），why=th
判据：每次升挡 rpm > 6000；0-100km/h 加速约 5.7s（人工计时有误差即可）
失败表现：升挡 rpm < 5500 或 why=peak（踩油门阶段不该由峰值主导）
实测：______
```

### ③ 松油+刹车不升挡

1. 全油加速到 3 挡、约 90km/h（转速 ~4500rpm，尚未到升挡点）。
2. 同时**松开油门 + 按下 PC13 刹车**（保持刹车）。

```
期望：只出现 [SHIFT] dn ... brk=1 ... why=spd|rpm，不出现 [SHIFT] up
判据：日志里 brk=1 的区间内没有任何 [SHIFT] up 行
失败表现：刹车中仍打出 [SHIFT] up ... hold=6x% why=peak
实测：______
```

### ④ RS 皮肤峰值保持阈值

1. 待机状态（OFF）长按 PC13 切换到 RS 皮肤（日志 `[SKIN] RS`）。
2. 重复 ① 的操作（3 挡 ~99km/h 全油后松油）。

```
期望：RS 皮肤 [SHIFT] up 3->4 的 up≈5060（RS: 2400+3800*0.70），why=peak；
      升挡转速比 VC 略高，松油后同样约 1.2s 才升
判据：up 值 5000~5100；VC 皮肤该值为 4940
失败表现：RS 下 up 仍≈4940（皮肤参数没生效）或松油立即升挡
实测：______
```

### ⑤ 60km/h 滑行不再 5↔6 跳（v2.9 核心）

1. 加速到 5 挡、车速约 60~62km/h。
2. **完全松开油门**，不踩刹车，让车自然滑行 10s 以上，同时看日志。

```
期望（v2.9）：
  - 车速 60km/h 时停在 5 挡（不升 6 挡，因为 5→6 门限=61km/h）；
  - 若车速曾 >61 升到 6 挡，则 <58km/h 时出现一次 dn 6->5 why=spd，之后不再升回 6；
  - 全程 [SHIFT] 事件 ≤2，且 5↔6 交替最多 1 个来回。
失败表现（v2.7/v2.8 现象）：每 ~0.64s 出现 up 5->6 / dn 6->5 交替，持续不停
实测：______
```

### ⑥ 刹车到停降挡序列（v2.9 驻留 800ms 回归）

1. 5 挡 ~100km/h 巡航，按下 PC13 刹车并保持到停车。
2. 观察降挡序列与时刻：

```
期望：
  dn 4/5->... 随车速降：4→3（spd≈36）→ 3→2（spd≈24）→ 2→1（spd≈10 或停车后）
  相邻两次换挡间隔 ≥0.8s（v2.9 最小驻留）
  停车后 gear=1，不再出现原地连续降挡
判据：顺序严格递减、无跳挡、停车后 1~2s 内停在 1 挡
失败表现：停车后 gear 仍 ≥2，或在 0km/h 连降 2 次以上
实测：______
```

## 3. 失败时怎么定位 / 调参

| 现象 | 先看什么 | 调整建议 |
|---|---|---|
| 松油后立刻升挡 | `[SHIFT] up` 行的 `th%`、`hold%`、`why=` | `why=th` 且 rpm 已超 4940 → "已超阈值"自然升挡（见 fw-v28 §8）；`why=peak` 但太快 → 调大 `TH_PEAK_WIN_MS` |
| 松油后连锁升挡 | 相邻 `why=peak` 行 | 峰值应在 `why=peak` 后清零（`dashboard.c:947-952`），若仍连升查日志字段 |
| 60km/h 仍 5↔6 跳 | 每次 `up ... why=coast` 前的 `spd=` | 若 spd<61 仍升 → 门限未生效；若 spd 在 61~62 反复 → `UP_SPD_HYST_KMH` 加到 5.0f |
| 急刹降挡拖沓 | `dn` 行时间间隔 | `SHIFT_MIN_DWELL_MS` 改 600U |
| RS 行为与 VC 相同 | `[SKIN]` 行、`up=` 值 | 检查是否在 OFF 待机态长按 PC13 切换 |

## 5. v3.0 双版本验证（验证板 / 正式版）

v3.0 产物（已构建、未烧录）：验证板 `f4-preview\f4_vcp_dash_v30_val.hex`、正式版 `f4-preview\f4_vcp_dash_v30_formal.hex`，
详见 `docs\fw-v30-说明.md`。**先验证板零回归，再正式版按钮，最后做 DFU 闭环。**

### 5.1 验证板（BOARD_VALIDATION，默认构建）

烧 `f4-preview\f4_vcp_dash_v30_val.hex`，启动横幅应为 `[SYS] board=VALIDATION build=v3.0`。

- [ ] ①~⑥ 全部复测一遍（本文件 §2）：输入/换挡逻辑应与 v2.9 完全一致，作为**零回归**验收；
- [ ] 编码器：转=左右转向灯（互斥、5 下自动灭）、按住=线性油门、松开回落；
- [ ] PC13：按住=刹车、待机双击=点火、行车双击=熄火、待机长按 1s=切 VC/RS；
- [ ] DFU 入口（可选、放最后）：CDC 发整行 `DFU\r\n` → 应打印
      `[SYS] DFU: CDC -> system bootloader @0x1FFF0000`，之后应用日志停止、设备变 DFU（0483:DF11）。
      做完需重新烧录才能回应用；只想验证"能收到命令"可先不测。

### 5.2 正式版（BOARD_FORMAL）

烧 `f4-preview\f4_vcp_dash_v30_formal.hex`；硬件未回板时可用验证板飞线：按钮一端接
PB2/PB1/PB10/PB14/PA8，另一端接 GND（内部上拉）。启动横幅 `[SYS] board=FORMAL build=v3.0`。

| # | 操作 | 期望日志/现象 |
|---|---|---|
| B1 | 待机单击 START | `[KEY] START click -> engine ON` + `[SYS] engine ON`；再单击 → OFF |
| B2 | 行车单击右转，再点左转 | `[TURN] RIGHT ON` →（左转互斥）`[TURN] LEFT ON`；再点左转 → `[TURN] LEFT OFF` |
| B3 | 转向灯不操作 | ~4.5s 后 `[TURN] AUTO OFF` |
| B4 | 按住油门按钮 1s | `[THR] DOWN`，约 0.8s 到地板；松开 `[THR] UP ...ms th≈80%`，随后回落 |
| B5 | 按住刹车按钮 | `[KEY] BRAKE DOWN`，松开 `[KEY] BRAKE UP`；刹车期间无 `[SHIFT] up` |
| B6 | 待机长按 START 1s | `[SKIN] RS` / `[SKIN] VC` 切换，**不点火**；松开不补发点火 |
| B7 | 待机单击 MODE（焊了才有） | `[SKIN] RS`；不点火 |
| B8 | 长按 START 2s | `[KEY] START long 2s` + `[SYS] DFU: START-2s -> ...`，设备变 DFU（见 5.3） |

判据：每个事件行只出现一次（抖动不重复）、开关机/转向无卡死、刹车/油门斜坡时间与 VC 参数一致。

### 5.3 DFU 升级闭环（首次，务必记录）

1. **[已做，2026-11-25]** 用 ST-Link 只读确认系统 bootloader 向量表：

   ```powershell
   & 'D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.cubeprogrammer.win32_2.2.0.202409170845\tools\bin\STM32_Programmer_CLI.exe' -c port=SWD mode=UR -r32 0x1FFF0000 8
   ```

   实读 `0x1FFF0000 = 0x20002E58`（合法 MSP：SRAM 内、8 字节对齐）、`0x1FFF0004 = 0x1FFF4253`
   （Thumb 复位向量，入口 0x1FFF4252 在系统存储器 0x1FFF0000~0x1FFF7FFF）→ **0x1FFF0000 地址可信**。
   原始值/判断/设备信息见 `docs\fw-v30-说明.md` §6.2；BOOT0 按键（K_BOOT）/焊桥（SB1/SB2）位置见 §6.3。
2. 正常烧应用 → 上电启动 → CDC 发 `DFU`（或正式版长按 START 2s）→ PC 识别 DFU 设备 **0483:DF11**；
3. `STM32_Programmer_CLI.exe -c port=USB1` 能连上，再
   `-c port=USB1 -w f4_vcp_dash_v30_formal.bin 0x08000000 -v -rst` 下载成功；
   （CLI 绝对路径见 `docs\fw-v30-说明.md` §6.3；也可用 CubeProgrammer GUI → USB → Connect → Download）
4. 复位后应用重新打印 `[USB] CDC configured, log start` + 1Hz `[DASH]`，说明从应用区正常启动；
5. 命令与输出存 `f4-preview\serial_log_v30_dfu.txt`。
6. （备选/救砖，BOOT0 硬件法）断电 → 按住 K_BOOT（4.2×3.2mm 按键）→ 上电/复位 →
   PC 枚举 `STM32 BOOTLOADER`（0483:DF11）→ 按步骤 3 下载 → 松开 K_BOOT → 断电重上电。
   若按住仍不出现 DFU：万用表量 BOOT0（pin 44）对地电压，并查 SB1（默认 Close）/SB2（默认 Open）状态。

失败时先看 `[SYS] DFU:` 行是否存在、设备管理器是否出现 `STM32 BOOTLOADER`（0483:DF11），
再查 BOOT0 电平与 hex/bin 写入地址。

## 6. v3.1 音频 bring-up（I2S2 → MAX98357A，验证板飞线）

产物：`f4-preview\f4_vcp_dash_v31_i2s.hex`（VAL，**含 v3.0 全部功能 + 音频 + v3.1 日志修复/行命令**；`AUDIO=on` 构建，2026-11-25 22:58 日志修复版，hex sha256 前16 `E695F0015AEAF30E`）。
详见 `docs\fw-i2s-bringup.md`（接线表/时钟推导/行命令表/示波器判据/无声排查）。**验证板一次烧这个 hex，即可同时回归 §2 车辆逻辑、§5.1 输入行为与本节音频。**

接线（详见 fw-i2s-bringup §2，依据 audio-hardware-bom）：PB13→BCLK、PB12→LRC、PB15→DIN；模块 VIN 接开发板 **5V**；GND 单点共地；SD 悬空/分压到 **0.16–0.77V**（(L+R)/2）；GAIN **悬空 = 9dB**；喇叭**跨接 OUT+/OUT−**（禁止一端接 GND）。

| # | 操作 | 期望日志/现象 |
|---|---|---|
| A1 | 接线完成，上电 | 依次 `[USB] CDC configured, log start` → `[SYS] board=VALIDATION build=v3.1` → `[I2S] start fs=32000` → `[I2S] bclk=1024000 16bit dma=2x256f ht=<n> tc=<n>`（**修复版 4 行齐全**；旧版只有第一行） |
| A2 | 耳朵听 | 连续 1kHz 蜂鸣，无断音/爆音/沙沙；音量偏小正常（-12dBFS≈0.1W/4Ω） |
| A3 | 示波器/逻辑分析仪 PB13/PB12 | **1.024MHz** / **32.000kHz**；PB15 有数据翻转 |
| A4 | 万用表量 SD 电压 | 0.16–0.77V = (L+R)/2（最佳）；>1.4V = 左声道（本固件 L/R 同值也能响）；<0.16V = 关断（无声） |
| A5 | `i2s?` 命令 | `[I2S] stats started=1 fs=32000 bclk=1024000 ht=<n> tc=<n>`，多次查询 ht/tc 递增 |
| A6 | `tone off` / `tone on` | `[I2S] tone off` 静音（ht/tc 仍增，DMA 在跑）；`[I2S] tone on 1000 Hz` 恢复蜂鸣 |
| A7 | `tone 2000` | `[I2S] tone on 2000 Hz`，音调升高；PB13/PB12 频率不变，PB15 数据周期变密 |
| A8 | `boot?` | 立即重打 `[SYS] board=... build=v3.1` + `[I2S] start` + `[I2S] bclk` 三行（连续多行不丢，验证修复） |
| A9 | 音量加测试（可选） | `audio_i2s.c` 的 `AUDIO_AMP_Q15` 8192→16384 重编，应明显变响且不破音 |
| A10 | 零回归 | §2 车辆/换挡、§5.1 编码器/PC13 行为不受音频/CLI 影响；1Hz `[DASH]` 正常 |
| A11 | 无声 | 按 `docs\fw-i2s-bringup.md` §8 五步；先看串口有无 `[I2S] not started err=<n>` |
| A12 | `DFU`（仅准备升级时发） | 打印 `[SYS] DFU: CDC -> system bootloader @0x1FFF0000` 后板子枚举为 0483:DF11；按 §5.3 烧录流程操作 |

判据：启动 4 行**必须**齐全（缺 `[SYS]`/`[I2S]` → 烧的是旧版 hex，sha256 前16 应为 `E695F0015AEAF30E`）；ht/tc 非 0（DMA 已循环）；耳朵连续纯音（周期性断音 → DMA underrun 或主循环被卡）；示波器频率偏差应 <0.1%（PLL/分频为零误差理论值）；`tone`/`i2s?`/`boot?` 命令均有回显。
失败表现：`err=1` PLL 配置/读回复核失败、`err=2` DMA1_Stream4 初始化失败、`err=3` `HAL_I2S_Init` 失败、`err=4` `HAL_I2S_Transmit_DMA` 失败——排查见 fw-i2s-bringup §8。
风险提示：SD 常使能，上电/复位/掉电可能有轻微 pop；5V 与屏共地可能引入底噪（9dB 档更明显，属正常）；本 hex **未烧录未实测**，首次上电先看日志再听声。

