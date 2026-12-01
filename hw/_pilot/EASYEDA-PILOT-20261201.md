# easyeda-agent 试点报告 — car-edc rev6 PCB

**日期**：2026-12-01　**对象**：`hw\car-edc-hw-v1`（副本 `hw\_pilot\car-edc-hw-v1`，原工程未动）
**环境**：EasyEDA Pro 4.1.105 / connector v1.22.0 / CLI v1.22.0 / daemon 60832

## 1. 结论

插件**能用、值得保留**，但它没有替我们解决 rev6 的核心问题 —— 它把问题**量化清楚了**：

> rev6 现在布不通，不是布线器不行，是**布局根本没给布线留路**。

三条独立证据互相印证：

| 检查 | 结果 | 含义 |
|---|---|---|
| `pcb drc` | **262 条 Connection Error，横跨 60 个网络** | 全板未布通（此前 JSON 里的 247 项是间距类） |
| `pcb layout-lint` | **score 0/100（very-hard）**；81 器件 / 56 信号网 / 飞线总长 **51,305 mil** / **440 条跨网交叉** | 2 层下几乎不可能布通 |
| `pcb route-short --dry-run` | 计划 **103 段 / 17 网 / 39 过孔**，但 **65 个 hop 被跳过**，几乎全是 `no clearance-safe path (other-net pad field)` | 连"短短一跳"都出不了焊盘阵 |

也就是说：77–81 个器件塞进 35×35 mm、双面、还要留 FPC/编码器/按键，placement 已经把通道吃光了。换布线器、换自动布线引擎都救不回来，**必须先重排**。

## 2. 插件在哪些环节真省时间

- **DRC 原生化**：不用再跑 `lceda-pro invoke` 脚本，`pcb drc --json` 直接给结构化违规（按网络分组、带坐标、带 primitive id）。旧 `hw\_probe` 那条路在自动布线处就崩（`getLayerStatus is not a function`）。
- **可布性预判**：`layout-lint` 在动手前就给出 0/100 与 440 crossings，避免"先布三天再说"。
- **写操作有回读验证**：typed action + save/reload/readback 契约，比脚本盲改安全。
- **离线可复算**：`pcb dump --include-copper --out` 出快照，`layout-score --from` 可离线回归，适合当 fixture。

## 3. 现在的三个选项

1. **重排（推荐先做）**：`pcb layout-plan` / `auto-place` 出候选，人工定模块分区（USB-C / 电源 / MCU / LCD-FPC / 编码器 / 按键五区），把 440 crossings 压到 100 以内再布线。
2. **改 4 层**：`pcb power-planes` 直接给 GND 内电层 + 电源层，2 层布线压力立刻减半；代价是打样价。
3. **维持 2 层硬布**：先 `route-critical` 锁电源/差分，再 `autoroute` + 手工补；以当前 score 看成功率低。

## 4. 复用命令

```powershell
cd E:\6_harness\car-edc\hw\_pilot
easyeda health
easyeda pcb docs --project car-edc-hw-v1
easyeda pcb drc --project car-edc-hw-v1 --doc PCB1 --json > drc.json
easyeda pcb layout-lint --project car-edc-hw-v1 --doc PCB1
easyeda pcb route-short --dry-run --project car-edc-hw-v1 --doc PCB1
```

产物留在 `E:\6_harness\_tools\easyeda-build\`：`pilot-board.json`（含铜快照）、`pilot-drc.json`（262 项）、`pilot-diagnose*.json`（因缺 copperToEdge 规则未完成，见操作手册坑 2）。

## 5. 待办

- [ ] 决定走「重排 / 4 层 / 硬布」哪条路，再开 `pcb layout-plan`。
- [ ] 若要 `route-diagnose`：先在板子上补「走线↔板框」间距规则（Safe Spacing 里那格空着）。
- [ ] 真写测试（track/via/rip-up）尚未做，只在副本上做了只读 + dry-run。
- [ ] 原工程 `hw\car-edc-hw-v1` 始终未被修改；试点只在 `_pilot` 副本。
