# f4_vcp_dash 固件 v2.8 说明：升挡点改用「油门峰值保持」

- 日期：2026-11-25
- 工程：`E:\6_harness\car-edc\f4_vcp_dash`（STM32F411CEU6，HAL，GCC Makefile）
- 版本标签：**v2.8 / v28_shift3**（对应 hex 文件名 `f4_vcp_dash_v28_shift3.hex`）
- 状态：**已构建通过，未烧录**（ST-Link 离线，见第 7 节）
- 后续版本：**v2.9**（`fw-v29-说明.md`，换挡滞回修 60km/h 滑行 5↔6 振荡；hex 同时包含本页逻辑）

## 1. 背景：v2.7 实板日志里的「松油提前升挡」

用户实测（`f4-preview\serial_log2.txt`，v2.7）关键行：

```
t=78389 spd=99 rpm=4399 gear=3 th=100
[THR] UP 4373ms th=100%
[SHIFT] up 3->4 rpm=4815 th=59% spd=107      <-- 松油后约 0.2s 就升挡
```

正常全油升挡点是 6200rpm 左右（日志里 1→2 6277、2→3 6209、3→4 6207）。
但松油瞬间 `[SHIFT] up 3->4 rpm=4815`，明显早于 6200 —— 不是转速到了，是升挡点被拉低了。

## 2. 根因

v2.7 升挡点用**瞬时油门**：

```
up = up0 + up1 * th        /* VC: 2000 + 4200*th；RS: 2400 + 3800*th */
```

松油后 `th` 按 2.0/秒 回落（`Dashboard_Tick` 的 dn_rate），1.2s 后 th 就只剩 0.59：

```
th=1.00 -> up=6200   （全油，正常）
th=0.59 -> up=4478   （松油 0.2s）  <-- rpm 4815 > 4478，立刻升挡
```

也就是说：**没松油时升挡点 6200，松油后升挡点自己掉到 4500 左右**，转速原地不动就被"越过"了。
日志里的 `rpm=4815 th=59%` 正是这一刻。松油越深、掉得越快，越容易提前升挡。

## 3. 改动清单（`Src/dashboard.c`，行号为改后行号）

| # | 位置 | 内容 |
|---|---|---|
| 1 | `Src/dashboard.c:530-538` | 新增 v2.8 宏与状态量：`TH_PEAK_WIN_MS 1200U`、`TH_HOLD_K 0.70f`、`TH_HOLD_DECAY 0.90f`、`static float s_th_peak`、`static uint32_t s_th_peak_t` |
| 2 | `Src/dashboard.c:815-822` | `demo_step()` 上方算法注释补充 v2.8 说明 |
| 3 | `Src/dashboard.c:838`、`841-858` | `demo_step()` 顶部：峰值采样 + `th_hold` 保持/回落/clamp（新增局部量 `float th_hold`） |
| 4 | `Src/dashboard.c:903` | `float up = up0 + up1 * th_hold;`（原来乘 `th`） |
| 5 | `Src/dashboard.c:912` | 升挡分支条件改为 `(th_hold > 0.03f) && (br < 0.5f) && (s_rpm > up) && (s_gear < GEAR_COUNT)`（新增保持值门槛、刹车不升挡） |
| 6 | `Src/dashboard.c:918-936` | 升挡日志新增 `hold=`、`up=`、`why=peak\|th`；`why=peak` 升完清峰值（防连锁升挡） |
| 7 | `Src/dashboard.c:944-948` | coasting 升挡日志增加 `th=`、`why=coast`（逻辑未改） |
| 8 | `Src/dashboard.c:812-813`（`demo_reset`） | 峰值状态清零 |
| 9 | `Src/dashboard.c:1009-1010`（`demo_ignition_off`） | 峰值状态清零 |

UI 布局、`rs_dash.c`、物理/换挡状态机参数（`up0/up1/dn0/dn1/比例/阻力` 等）均未改动。

## 4. 机制

```
每帧（25Hz，demo_step 顶部）：
  if (th >= s_th_peak) { s_th_peak = th; s_th_peak_t = now; }   -- 踩油门时每帧刷新峰值
  age  = now - s_th_peak_t
  hold = 0.70 * s_th_peak
  if (age > 1200ms) hold -= 0.90 * (age - 1200ms)/1000         -- 窗口过后线性回落
  hold = clamp(hold, th, 1.0)                                  -- 不低于瞬时油门

升挡点：up = up0 + up1 * hold
升挡条件：(hold > 0.03) 且 (未刹车) 且 (rpm > up) 且 (未到 6 挡)
```

行为要点：

- **踩油门时**：th 单调上升 → 每帧刷新峰值 → `hold == th`，升挡点与 v2.7 **完全一致**（全油仍 6200）。
- **松油后**：th 立刻回落，但 `hold` 仍保持 `0.70*peak` 约 **1.2s**；窗口过后才按 0.90/秒回落，
  回落过程越过当前转速时才升挡 → 用户案例（peak=1.0，阈值 2000+4200*0.7=4940rpm > 4815rpm）
  需要等回落，约 **松油后 1.2s** 才升 3→4。
- **一次松油最多一次"保持升挡"**：`why=peak` 触发升挡后清零峰值（`dashboard.c:931-936`），
  否则保持值继续回落会在下一个挡位再次越过转速，造成松油后连升 3 挡。
- **刹车优先**：`br >= 0.5` 时禁止升挡，避免保持值回落期间边刹车边升挡。
- `why` 判定：`th_hold > th + 0.005` 记 `peak`（此刻阈值由保持主导，即"松油后等回落"），
  否则记 `th`（油门仍在峰值附近，等同 v2.7 的正常升挡）。

回滚单点：把 `TH_HOLD_K` 改成 `0.0f` → `hold == max(th,0) == th`，升挡点回到 v2.7（仅保留刹车保护）。

## 5. 仿真验证（未上板）

脚本：`f4-preview\_sim_v28_shift3.py`（25Hz、与 `demo_step()` 同模型，VC 皮肤参数，可跑 v2.7/v2.8 两套逻辑对比）
输出：`f4-preview\serial_log_v28_sim.txt`

| 场景 | v2.7（瞬时 th） | v2.8（峰值保持） |
|---|---|---|
| A. 99km/h 3 挡 4399rpm 松油（用户 bug） | t=+0.18s 升 3→4（rpm 4821, th 60%） | **t=+1.22s** 升 3→4（rpm 4857, th 0%, hold 66%, why=peak） |
| B. 202km/h 5 挡 5820rpm 松油 | t=+0.06s 升 5→6 | t=+0.06s 升 5→6（why=th，见下"已超阈值"说明） |
| C. 60km/h 4 挡纯滑行 | 4→5、5→6（coasting） | 完全相同（coasting 逻辑未改） |
| D. 全油门 0-100 | 5.76s，升挡 rpm 6277/6223/6212/6205/6201 | **5.76s，升挡点逐点相同** |
| E. 138km/h 4 挡松油 | t=+0.18s 升 4→5 | t=+1.26s 升 4→5（why=peak，单次，无连锁） |

结论：踩油门阶段无回归（0-100 与升挡点不变），松油后升挡从 ~0.2s 推迟到 ~1.2s。

## 6. 构建

```powershell
# PATH 前置（CubeIDE 自带 make + arm-none-eabi-gcc 12.3.1）
$make='D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.make.win32_2.2.0.202409170845\tools\bin'
$gcc='D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.gnu-tools-for-stm32.12.3.rel1.win32_1.1.0.202410251130\tools\bin'
$env:Path="$make;$gcc;$env:Path"
& "$make\make.exe" -C "E:\6_harness\car-edc\f4_vcp_dash\build-gcc" -f Makefile all
```

- 结果：`--- f4_vcp_dash build OK ---`
- **RAM 80800 B / 128 KB = 61.65%**（新增 8 字节静态变量）
- **ROM 60864 B / 512 KB = 11.61%**
- `text 60296  data 560  bss 80240  dec 141096`
- stderr 的 `_close/_lseek/_read/_write is not implemented` 是 newlib-nano nosys 正常告警；PowerShell 会把它当 exit 1，看输出里的 `build OK` 即可。

产物：

- `f4-preview\f4_vcp_dash_v28_shift3.hex`（171254 字节，2026-11-25 22:16）
- `f4-preview\f4_vcp_dash_v28_shift3.bin`
- 源产物：`f4_vcp_dash\build-gcc\build\f4_vcp_dash.hex/.bin/.elf`

## 7. 未验证项 / 上板验证清单（未烧录）

烧录状态：**未烧录**。检查时 ST-Link 不在线（`Get-PnpDevice` 无 ST-Link/STM32 设备，系统也没有 COM 口），
按要求不烧录、不猜。上板后建议逐条验证：

1. 复现用户场景：3 挡 ~99km/h 全油，松油 → 应看到约 **1.2s 后** `[SHIFT] up 3->4 ... why=peak`，
   而不是松油后 0.2s 立刻升挡。
2. 全油加速：升挡点应仍是 ~6200rpm（`why=th`），0-100 不劣化。
3. 松油+刹车：保持值回落期间不应升挡（`br<0.5` 保护）。
4. 5 挡/6 挡高转松油：可能立刻升挡（见下）。
5. RS 皮肤（待机长按 PC13 切换）：RS 用 `up0=2400/up1=3800`，0.70 保持阈值 = 5060rpm，行为同 VC。

## 8. 未验证项与风险

- **未上板**：结论来自编译 + Python 模型仿真（模型与 `demo_step()` 同参数），25Hz 采样会让升挡时刻有 ±40ms 量化误差。
- **「已超阈值」仍会立即升挡**：松油瞬间转速已经高于 `0.70*peak` 对应的升挡点（VC 全油 = 4940rpm）时，
  保持值不构成额外延迟，会立即升挡。例：202km/h 5 挡 5820rpm 松油仍立刻 5→6（日志 `why=th`）。
  这是"转速已超过保持阈值"的自然结果，不是原来的提前升挡 bug；判据看 `why=`。
- **连锁升挡**：已用"`why=peak` 后清峰值"限制为一次松油最多一次保持升挡；若实板仍观察到连升，先看日志 `why=`。
- **既有现象（v2.7 就有，本次未改）**：60km/h 附近松油滑行会在 5↔6 之间来回
  （coasting 升挡条件 rpm<2500 与降挡表 6→5 车速<58km/h 冲突；仿真场景 C 可复现）。
  **已在 v2.9 修复**（统一升挡车速滞回 + 800ms 最小驻留，见 `fw-v29-说明.md`；
  v2.9 的 hex 同时包含本页的峰值保持逻辑，优先烧 v2.9）。
- **日志格式变化**：`[SHIFT] up` 行新增 `hold=`/`up=`/`why=` 字段，coast 行新增 `th=`/`why=coast`。
  按字段名解析的脚本（如 `_analyze_log2.py`）不受影响；按整行正则严格匹配旧格式的需更新。
- **ST-Link**：烧录前需确认在线；烧录命令/工具遵循项目原有流程，本次未执行。
