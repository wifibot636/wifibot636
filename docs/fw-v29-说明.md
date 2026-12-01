# f4_vcp_dash 固件 v2.9 说明：换挡滞回（修 60km/h 滑行 5↔6 振荡）

- 日期：2026-11-25
- 工程：`E:\6_harness\car-edc\f4_vcp_dash`（STM32F411CEU6，HAL，GCC Makefile）
- 版本标签：**v2.9 / v29_shift4**（hex 文件名 `f4_vcp_dash_v29_shift4.hex`）
- 前序版本：v2.8（升挡改油门峰值保持，`fw-v28-说明.md`），**已构建未烧录**
- 状态：**已构建通过，未烧录**（本机无 ST-Link、无 COM 口，见第 7 节）

## 1. 背景：v2.8 遗留的 60km/h 滑行 5↔6 振荡

v2.8 仿真场景 C（60km/h 4 挡纯松油滑行，`f4-preview\serial_log_v28_sim.txt`）复现出一个
**v2.7 就已存在**的问题：松油滑行时变速箱在 5 挡和 6 挡之间反复跳，约每 0.64s 一次：

```
t=+0.68s  UP 5->6 rpm=1696 why=coast     (coasting 升挡：rpm<2500 且升挡后 >1050)
t=+1.68s  DN 6->5 rpm=1370 why=spd       (降挡表：6 挡 <58km/h)
t=+2.28s  UP 5->6 rpm=1639 why=coast     (又被 coasting 条件升回 6 挡)
t=+2.92s  DN 6->5 rpm=1334 why=spd       ...
```

## 2. 根因：升挡条件与降挡表没有形成「死区」

两套判据各自独立、门限互相重叠：

| 方向 | 判据 | 60km/h 附近门限 |
|---|---|---|
| coasting 升挡 5→6 | `rpm < 2500` 且 `升挡后 rpm > 1050`（**只看转速**） | 约 45~87km/h 都满足 |
| 降挡 6→5 | `s_v*3.6 < s_dn_spd[6] = 58km/h`（**只看车速**） | < 58km/h |

于是车速在 58km/h 上下时：升到 6 挡 → 车速没过 58 → 被降挡表拉回 5 挡 → coasting 条件仍满足
→ 再升 6 挡 → 再拉回…… 而 450ms 防抖比这个循环（~0.64s）短，拦不住。
**升挡门限（转速判据）和降挡门限（车速判据）之间没有滞回，谁先满足就按谁动。**

## 3. 改动清单（`Src/dashboard.c`，行号为改后行号）

| # | 位置 | 内容 |
|---|---|---|
| 1 | `Src/dashboard.c:540-547` | 新增 v2.9 宏：`UP_SPD_HYST_KMH 3.0f`（升挡车速滞回）、`SHIFT_MIN_DWELL_MS 800U`（换挡最小驻留） |
| 2 | `Src/dashboard.c:828-835` | `demo_step()` 算法注释更新：450ms 防抖 → 800ms 最小驻留，补 v2.9 滞回说明 |
| 3 | `Src/dashboard.c:917-922` | 新增升挡车速门限：`float up_spd_min = s_dn_spd[s_gear+1] + UP_SPD_HYST_KMH;`（目标挡降挡阈值 +3km/h）与 `uint8_t up_spd_ok` |
| 4 | `Src/dashboard.c:926` | 换挡判定门 `if (since > 450)` → `if (since > (int32_t)SHIFT_MIN_DWELL_MS)`（800ms） |
| 5 | `Src/dashboard.c:930-931` | 常规升挡条件加 `up_spd_ok`：`(up_spd_ok != 0U) && (th_hold > 0.03f) && (br < 0.5f) && (s_rpm > up) && (s_gear < GEAR_COUNT)` |
| 6 | `Src/dashboard.c:956-960` | coasting 升挡条件加 `up_spd_ok`，注释说明原因 |

**未改**：UI 布局、`rs_dash.c`、换挡状态机、物理参数、换挡点参数（`up0/up1/dn0/dn1`）、
降挡车速表 `s_dn_spd[]`、v2.8 峰值保持逻辑。日志格式不变（`why=peak|th|coast|spd|rpm`）。

## 4. 机制：统一升挡车速门限 + 最小驻留

### 4.1 升挡车速门限（核心）

升挡到 `g+1` 挡时，要求当前车速已高于「`g+1` 挡的降挡阈值 + 3km/h」：

```c
up_spd_min = s_dn_spd[s_gear + 1U] + UP_SPD_HYST_KMH;   /* 目标挡降挡阈值 + 3km/h */
up_spd_ok  = (s_v * 3.6f) >= up_spd_min;
```

对 6 个挡位，升挡门限与降挡门限之间都形成 3km/h 死区：

| 升挡 | 升挡要求车速 | 对应降挡 | 降挡触发车速 | 死区 |
|---|---|---|---|---|
| 1→2 | ≥ 13 km/h | 2→1 | < 10 km/h | 3 km/h |
| 2→3 | ≥ 27 km/h | 3→2 | < 24 km/h | 3 km/h |
| 3→4 | ≥ 39 km/h | 4→3 | < 36 km/h | 3 km/h |
| 4→5 | ≥ 51 km/h | 5→4 | < 48 km/h | 3 km/h |
| **5→6** | **≥ 61 km/h** | **6→5** | **< 58 km/h** | **3 km/h** |

于是 60km/h 滑行时：5→6 需要 ≥61km/h，够不到 → 稳定留在 5 挡；即使车速恰好 >61 升到 6 挡，
车速掉到 <58 被降回 5 挡后，要再升 6 挡得重新超过 61（滑行时车速只会继续掉）→ **最多一个来回，不会振荡**。

### 4.2 正常踩油门不受影响（关键回归验证）

升挡门限只在「低转/低车速」一侧起作用；踩油门时 v2.8 的 `th_hold` 等于瞬时油门，升挡转速对应车速
远高于门限（轻油 2000rpm 时）：1 挡 16km/h≥13、2 挡 30≥27、3 挡 44≥39、4 挡 59≥51、5 挡 70≥61，
全油 6200rpm 更不用说。仿真 0-100 与 v2.7/v2.8 逐点一致（见 5.5）。

### 4.3 换挡最小驻留 800ms

原 `since > 450` 防抖放宽到 800ms：任何方向换挡完成后至少 800ms 才允许下一次换挡，兜底其他
可能的快速抖动。代价：急刹到停时降挡序列稍慢（仿真：4→3 2.64s、3→2 3.56s、2→1 4.48s，
最终仍停稳在 1 挡）。

**回滚单点**：`#define UP_SPD_HYST_KMH 0.0f` + `#define SHIFT_MIN_DWELL_MS 450U` → 回到 v2.8 行为。

## 5. 仿真验证（未上板）

脚本：`f4-preview\_sim_v29_shift4.py`（25Hz、与 `demo_step()` 同模型，VC 皮肤；可同场景跑
v2.7/v2.8/v2.9 三套逻辑对比）
输出：`f4-preview\serial_log_v29_sim.txt`

| 场景 | v2.7 | v2.8 | **v2.9** |
|---|---|---|---|
| 1. 60km/h 4 挡纯滑行 8s（振荡复现） | 13 个换挡事件，反向 11 次 | 同 v2.7（13/11） | **1 个事件（4→5），反向 0 次；稳定在 5 挡** |
| 2. 60→55 滑行→油门加速到 65 | 5↔6 振荡 3 个来回后加速时 6→5→4→3 | 同 v2.7 | **无 5↔6 振荡；5→4（kickdown）→4→3，末态 3 挡 65km/h** |
| 3. 100km/h 4 挡刹车到停 | 4→3 2.64s、3→2 3.24s、2→1 3.84s，末态 1 挡 | 同 v2.7 | 4→3 2.64s、3→2 3.56s、2→1 4.48s，**末态 1 挡**（800ms 驻留使后续降挡稍晚） |
| 4. 99km/h 3 挡 4399rpm 松油（v2.8 验证项①） | 0.18s 升 3→4（why=th） | 1.22s 升 3→4（hold 66%, why=peak） | **与 v2.8 完全相同：1.22s，why=peak** |
| 5. 全油门 0-100（验证项②） | 5.76s，升挡 6277/6223/6212/6205/6201 | 逐点相同 | **逐点相同（5.76s，序列一致）** |
| 6. 62km/h 5 挡滑行（死区上沿） | — | 5→6 / 6→5 反复 5 次 | **升 6 挡一次、<58km/h 降回 5 挡后不再升，反向 1 次** |

结论：场景 1/2/6 证明 5↔6 振荡消除；场景 3/4/5 证明 v2.8 峰值保持与全油升挡点无回归。

## 6. 构建

```powershell
# PATH 前置（CubeIDE 自带 make + arm-none-eabi-gcc 12.3.1）
$make='D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.make.win32_2.2.0.202409170845\tools\bin'
$gcc='D:\7_cubeIDE\STM32CubeIDE_1.17.0\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.gnu-tools-for-stm32.12.3.rel1.win32_1.1.0.202410251130\tools\bin'
$env:Path="$make;$gcc;$env:Path"
& "$make\make.exe" -C "E:\6_harness\car-edc\f4_vcp_dash\build-gcc" -f Makefile all
```

- 结果：`--- f4_vcp_dash build OK ---`
- **RAM 80800 B / 128 KB = 61.65%**（与 v2.8 相同，未新增静态变量）
- **ROM 60856 B / 512 KB = 11.61%**（比 v2.8 少 8 字节：450→800 常量折叠）
- `text 60288  data 560  bss 80240  dec 141088`
- stderr 的 `_close/_lseek/_read/_write is not implemented` 是 newlib-nano nosys 正常告警；
  PowerShell 会误报 exit 1，看输出里的 `build OK` 即可。

产物：

- `f4-preview\f4_vcp_dash_v29_shift4.hex`（171225 字节，2026-11-25 22:18）
- `f4-preview\f4_vcp_dash_v29_shift4.bin`（60856 字节）
- 源产物：`f4_vcp_dash\build-gcc\build\f4_vcp_dash.hex/.bin/.elf`

## 7. 未验证项 / 风险

- **未上板**：结论来自编译 + Python 模型仿真（与 `demo_step()` 同参数）；25Hz 采样让换挡时刻有 ±40ms 量化误差。
- **滞回只覆盖「车速-降挡表」冲突**：若实板仍观察到 5↔6 跳，先看日志：`why=coast` 升 5→6 前
  的 `spd=` 是否 ≥61km/h；若 800ms 驻留也不够，把 `UP_SPD_HYST_KMH` 加大到 5。
- **800ms 驻留**：急刹到停的 2→1 比 v2.7 晚约 0.6s（仿真 4.48s vs 3.84s，停车后 1 次降挡），
  属接受范围；若实板觉得降挡拖沓，改 `SHIFT_MIN_DWELL_MS` 600U。
- **60~61km/h 边界**：正好在 61km/h 附近加速再松油，可能出现一次「升 6→降 5」，不会振荡
  （死区存在）；这是滞回的正常代价。
- **日志**：字段格式未变，`_analyze_log2.py` 可继续解析；coasting 升挡仍打 `why=coast`，
  常规升挡仍是 `why=peak|th`。
- 上板验证按 `docs\fw-上板验证清单.md` 逐条执行；v2.8 各验证项在 v2.9 上同样适用。
- **ST-Link 未在线，未烧录**；烧录前需确认在线，遵守"先问 lead 再烧"的约定。

## 8. 关联文件

- 任务板：task-5（本任务）、task-3（v2.8）
- 前序说明：`docs\fw-v28-说明.md`
- 上板验证清单：`docs\fw-上板验证清单.md`
- 用户实板日志：`f4-preview\serial_log2.txt`（v2.7）
- 仿真：`f4-preview\_sim_v29_shift4.py` → `f4-preview\serial_log_v29_sim.txt`
