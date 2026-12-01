# 调研：嘉立创EDA专业版 AI / 自动化集成（task-4 · 报告 1/3）

> 调研日期：**2026-11-25** ｜ 调研 agent（research）｜ 目标读者：lead / hw-eda
> 本机基线：`E:\jlc\lceda-pro\lceda-pro.exe` = **JLCEDA Pro 4.1.105.0339a6cd**；文档 `E:\jlc\lceda-pro\docs\`
> 证据等级：[实测] 本机跑过 · [官方文档] prodocs/仓库 README · [推断] 基于以上推理，未验证

---

## 0. 一页结论（TL;DR）

1. **官方链路已可用，且应当作为唯一主链路**：`lceda-pro.exe` 自带 CLI（`open / invoke / doc api / --mcp`），`invoke --ext-uuid eda` 能直接在已打开的编辑器里执行官方 `eda.*` JS API。本机 [实测] `doctor` ok、`session list` 正常、`doc api` 能列出真实类/方法/签名——不需要任何第三方 MCP 就可以让 agent 调 EDA。
2. **"agent 从零画到 Gerber" 在 API 层面是通的**：官方 API 覆盖 建工程 → 搜库（带 LCSC 料号）→ 摆符号/连线 → ERC/DRC → 网表/BOM → 板框/布局/自动布线 → Gerber/STEP 导出。真板端到端尚未跑（本项目还没画第一版），**最大不确定性在自动布线质量与 headless 稳定性**，不在能力有无。
3. **官方同时给了第二条路：直接写 `.eprj3` 文件**（文本+JSON 行格式，`id`/`ticket` 规则严格）。AI 生成文件、编辑器自动重载，适合"批量生成 + 快速迭代"，但格式校验严格、必须人工看截图复核。
4. **社区 MCP 全部是官方 Run API Gateway / Bridge 的上层封装**，不是独立能力：`hyl64/jlcmcp`（59 工具）、`i1619khz/jlceda`（72 工具）、`easyeda-api-skill`（官方 skill + Bridge）。可借鉴、可试用，但**多一层常驻服务就多一个故障点**；`lceda-connect` 的 CDP 模式会强杀客户端，**不建议**用于本项目。
5. **落地上限与人工边界**：原理图"生成"可全自动、必须人审电源/USB/晶振；布局可 AI 摆 + 人工定连接器/屏幕/按键位置；布线建议自动跑一遍再人工修；**下单、选型最终确认、GUI 登录/库权限必须人做**。

---

## 1. 本机基线（已实测）

| 项 | 事实 | 证据 |
|---|---|---|
| 客户端 | JLCEDA Pro **4.1.105.0339a6cd** | `--help` 第一行 [实测] |
| CLI 命令 | `activate / open / stop / doctor / session(list,close,abort) / invoke / functions / doc(api,external,format)`；全局 `--help`、`--search`、`--mcp stdio\|http` | `--help` [实测] |
| CLI 文档 | `E:\jlc\lceda-pro\docs\cli-for-ai.md`、`easyeda-cli.md`、`easyeda-format.md`（内容≈官方 /storage/texts 的 md） | [实测] |
| session | `session list` 能看到窗口：用户窗口（origin=user，title「示例工程_3D外壳设计」）+ hw-eda/我开过的 cli headless 窗口 | [实测] |
| API 查询 | `doc api --class-name SCH_ManufactureData`、`--search gerber` 等均返回真实方法 + example | [实测] |
| 坑 | PowerShell **捕获不到该程序 stdout**（`$x = & lceda-pro --help` 为空、`> out.txt` 空文件）；必须 `\| Out-String` 或 `Start-Process -Wait -RedirectStandardOutput` | 官方帮助 [实测] |

> ⚠️ **别动用户窗口**：`session list` 里 origin=user 的窗口（示例工程_3D外壳设计）是用户自己的工程，`session close --destroy` 会**关闭用户窗口**。agent 只操作自己 `open` 出来的 session，收尾只关自己的。

---

## 2. 三条官方自动化通道

### 2.1 CLI `invoke`（首选：最快、零依赖）

```powershell
$exe = 'E:\jlc\lceda-pro\lceda-pro.exe'
# 1) 打开工程（.eprj3 是文件夹式工程：磁盘改动自动重载，编辑器保存自动落盘）
& $exe open --path 'E:/6_harness/car-edc/hw/edc-v1.eprj3' --headless false | Out-String
# 2) 执行一段 JS（async 函数体，用 return 返回结果）
& $exe invoke --session <sessionId> --ext-uuid eda --code "return await eda.dmt_Project.getCurrentProjectInfo();" | Out-String
# 3) 代码长了用文件（Windows 命令行上限 ~32KB）
& $exe invoke --session <sessionId> --ext-uuid eda --code-file "$env:TEMP\eda_step1.js" --timeout 180000 | Out-String
# 4) 查签名（写代码前必做）
& $exe doc api --class-name SCH_PrimitiveComponent --method-name create | Out-String
```

硬性规则（官方 `cli-for-ai.md`，[官方文档]）：
- **必须带 `--ext-uuid eda`**：内置扩展身份，才有完整外部交互 + 文件权限；不带会缺能力。
- 代码是 **async 函数体**，`return` 返回值；入参从 `__CLI__.args` 取（`--args '<json>'`）。
- `ok:true` 只代表"代码跑完了"，**不代表业务成功**——必须自己读返回值/做二次校验。
- 路径用正斜杠；只写 `APP_PROJECT_DIR`（默认 `%USERPROFILE%\Documents\EasyEDA-Pro`，由 `config.json` 定义）。

### 2.2 MCP（agent 原生接入）

```powershell
& $exe --mcp stdio                                  # 本地 Claude Code / Cursor / DSH 直接接
& $exe --mcp http --host 127.0.0.1 --port 3030 --token <t> --cors http://127.0.0.1:8920
```
- 官方 CLI 本身就是 MCP server，**不用装第三方**。工具集随版本演进，接之前用 `functions` 看当前暴露清单。
- 适合"对话式设计"；批量化、可复现的流程仍建议 `invoke` 脚本（可存进 repo、可回归）。

### 2.3 扩展 API（在 EDA 进程内跑）

- 写扩展 = 独立 JS/TS 脚本，`@jlceda/pro-api-types`，Node ≥ 20.17；`easyeda-api-sdk` 脚手架 → `npm run build` → `build/dist/<name>_v<ver>.eext` → **GUI 导入**（高级→扩展管理器→导入，人工步骤）。
- 官方生态三件套（都可直接给 AI 用）：
  - `easyeda/easyeda-api-skill`：结构化 API 文档 + `.eprj3` 格式 + WebSocket Bridge（端口 49620-49629，`POST /execute` 执行 `eda.*` 代码）。
  - `easyeda/easyeda-eprj3-skill`：AI 显式布局/布线 → 生成/编辑/校验 `.eprj3`（**不做项目级自动布局**，布局由 AI 决策）。
  - `easyeda/easyeda-format-skill`：`.eprj3` 文件 schema 校验（ajv，必须 `valid:true`），生成前先过校验。
- 联机链路（官方 how-to-start-for-ai.md）：AI 工具 → easyeda-api Skill → Bridge Server → **Run API Gateway 扩展** → EDA。扩展广场：<https://jlc-ext.com/item/oshwhub/run-api-gateway>（源码 <https://github.com/easyeda/eext-run-api-gateway>），需在扩展管理器勾选 **Allow External Interaction**。

---

## 3. 从零到 Gerber：官方推荐 Workflow A（API 逐对象建）

> 下面每一行的 API/类名都经 `doc api` [实测] 存在；**参数签名请先 `doc api --method-name` 核对**再执行（版本间有差异）。

```js
// step1: 建工程 + 拿 uuid
const proj = await eda.dmt_Project.createProject('edc-v1', 'edc-v1', undefined, undefined,
                'EDC 汽车仪表 v1', undefined, eda.EDMT_ProjectFileFormat.EPRJ3);
await eda.dmt_Project.openProject(proj);            // 等 3s 再查
const info = await eda.dmt_Project.getCurrentProjectInfo();
// info → { board, schematic, pcb, page... uuid }

// step2: 搜库（返回 name/uuid/supplierId/LCSC 号），必须用系统库
const libUuid = await eda.lib_LibrariesList.getSystemLibraryUuid();
const hits = await eda.lib_Device.search('0603WAF1001T5E');   // 10k 0603

// step3: 原理图——摆器件 + 连线（不要自己算引脚坐标！）
await eda.dmt_EditorControl.openDocument(info.page);
const comp = await eda.sch_PrimitiveComponent.create(/* device */);
const props = await comp.getState?.(...);            // 立刻读属性快照
await comp.modify({ designator: 'R1', ... });        // 一次写回（分批 20~25 个）
const pins = await comp.getAllPinsByPrimitiveId();   // 读回真实引脚端点
await eda.sch_PrimitiveWire.create(/* 用 pins 的坐标 */);
await eda.sch_Document.save();
const erc = await eda.sch_Drc.check();

// step4: 出网表/BOM/截图
const netlist = await eda.sch_Netlist.getNetlistFile();
const bom     = await eda.sch_ManufactureData.getBomFile();
const png     = await eda.sch_ManufactureData.getPngFile();

// step5: PCB——板框 → 导入变更 → 布局 → 布线 → DRC → 制造文件
await eda.dmt_EditorControl.openDocument(info.pcb);
const poly = await eda.pcb_MathPolygon.createPolygon([...]);          // 圆角矩形坐标
await eda.pcb_PrimitivePolyline.create('', 11, ...);                  // layerId 11 = 板框
await eda.pcb_Document.importChanges();
await eda.pcb_Document.autoLayout();
await eda.pcb_Document.autoRouting();
const drc = await eda.pcb_Drc.check();
await eda.pcb_Document.save();
const gerber = await eda.pcb_ManufactureData.getGerberFile();
const step   = await eda.pcb_ManufactureData.get3DFile('step');
```

关键约定（官方内嵌文档，[官方文档]）：
- **不要自己算引脚坐标**：`getAllPinsByPrimitiveId()` 读回的真实端点才是唯一真相；社区 MCP 的踩坑记录也印证（导线偏一点就分配不到网络）。
- 原理图优先**导线连接**而非网络标签；未接引脚显式 `No-Connect`；孤立器件视为问题。
- 改完等 **5~10s** 再查 DRC/网表/渲染；元件**分批 20~25 个**；每步存 JSON 证据（可回归）。
- Source 系列 API（`SCH_Source*`）直接改工程源数据、不必打开页面、比画布 API 快，但**异步落盘**：返回 ≠ 已落盘，紧接着读可能读旧值。
- 导出（截图/BOM/STEP/网表）是 File/Blob：需 **Base64 回传**，或走 `sys_FileSystem.saveFileToFileSystem` 落盘。

### 3.1 Workflow B：直接写 `.eprj3` 文件（适合 AI 批量生成）

记录行格式（官方 `cli-for-ai.md` / `easyeda-format.md`）：
```
{"type":"COMPONENT","ticket":1,"id":"0a1b2c3d4e5f6071"}||{JSON payload}|
```
- 行尾必须是 `|` + LF；`type` ∈ DOCHEAD/META/COMPONENT/ATTR/WIRE/LINE/TEXT/NET/PAD_NET/POLY/LAYER/RULE；文档顺序 SYMBOL→FOOTPRINT→DEVICE→BLOB→SCH_PAGE。
- 原理图单位 **10mil**、原点左下 Y 向上、A4=1170×825；PCB 单位 **mil**、layerId 1=顶层、11=板框；原理图 rotation=`(360−API角度)%360`。
- `id` 16 位小写 hex、文档内唯一；`ticket` 文档内唯一且**元件 ticket 必须小于其属性 ticket**；`partId` 形如 `0603WAF1001T5E.1`。
- 写完等 **10~15s**，再校验对象数 / DRC / 截图。
- 官方建议：**两种方式混用**——API 建骨架 + 收库文件，脚本写业务记录。

---

## 4. 生态对比（靠谱度评级）

| 方案 | 依赖/架构 | 能力 | 成熟度 | 风险 | 本项目建议 |
|---|---|---|---|---|---|
| **官方 CLI `invoke`** | 仅客户端本体 | 全（API 能做的都能做） | 高，官方维护 | 版本演进、PowerShell 捕获坑、需人开工程 | ⭐ **主链路** |
| **官方 `--mcp`** | 客户端本体 | 官方暴露的工具集 | 中高 | 工具集随版本变 | 对话式调试用 |
| **easyeda-api-skill + Run API Gateway** | Node Bridge(49620-49629) + EDA 扩展（GUI 装） | 常驻 WS 桥、可在编辑器执行 `eda.*` | 高（官方仓库） | 需人工装扩展/勾权限；多一个常驻进程 | 需要"常驻服务"时选用 |
| **hyl64/jlcmcp**（59 工具，MIT） | 官方 Bridge + Run API Gateway | 状态/元件/走线/铺铜/约束/丝印/原理图/自动布局布线/DRC 自修复/BOM/健康报告 | 中（有 75 项 mock 协议测试） | 扩展需手动装；作者自述 LCSC API 受保护无法自动查价 | 可参考工具设计；需要现成工具时试用 |
| **i1619khz/jlceda**（72 工具，MIT） | 自建 relay(18800) + `jlc-bridge.eext` | 原理图 14 / PCB 状态 9 / 元件 8 / 布线 / 铺铜 / 差分等长 / 导出 Gerber/BOM/坐标 / 层网络 / `pcb_eval` | 中高（文档最细，含已知限制） | relay 要常驻；扩展热替换要杀 EDA；铺铜 GND 偶发连接报错 | 想省事可先试；**它的已知限制清单很有价值** |
| **lceda-connect**（npm 0.2.0，GPL-3.0） | CDP 9222 / 自带 bridge / 离线解析 | MCP+CLI、离线 `.epro2/.eprj3` 解析、格式校验、ngspice | 中（发布 5 天，下载量小） | **CDP 启动器会杀客户端/丢未保存工程**；与官方单实例冲突 | ⚠️ 不用于生产；可借离线校验思路 |
| **easyeda-eprj3-skill / format-skill** | Node 脚本 | 文件级生成 + schema 校验 | 官方仓库，较新 | 需 Node，API 细节靠文档 | 走 Workflow B 时必备 |
| 扩展广场「AI 指令引擎」等 | GUI 扩展 | 对话式生成/操作 | 未知（页面 JS 渲染，抓不到内容） | 需登录/未知数据流向 | 只做了解，不依赖 |

---

## 5. 哪些能自动、哪些必须人（给 hw-eda 的分工）

| 环节 | 自动化程度 | 做法 | 人工介入点 |
|---|---|---|---|
| 器件选型/查库 | 🟡 半自动 | `lib_Device.search` 带回 LCSC 号；agent 出候选表 | 人确认封装/库存/价格/替代料 |
| 原理图绘制 | 🟢 可全自动 | API 逐对象 create + wire；或 Workflow B 写文件 | **人审**：电源树、复位、晶振、USB-C CC、屏背光限流 |
| 布局 | 🟡 半自动 | `autoLayout()` + agent 按"连接器/屏/按键"位置约束 | 人定机械边界（板框/安装孔/屏窗/旋钮位） |
| 布线 | 🟡 半自动 | `autoRouting()` 先跑；差分/等长用高级约束 | 人核 USB 差分、电源载流、地平面完整性 |
| ERC/DRC/DFM | 🟢 自动 | `sch_Drc.check` / `pcb_Drc.check` / `PCB_Dfm` | 人判"可接受警告" |
| 铺铜/丝印 | 🟡 半自动 | API 生成 + 人调 | 丝印可读性、极性标识 |
| 网表/BOM/坐标 | 🟢 自动导出 | `getNetlistFile` / `getBomFile` / `getGerberFile` / `get3DFile('step')` | 人核 BOM 与实物 |
| 打样/下单 | 🔴 人 | 官网下单页实时报价 | 全部 |
| GUI 登录 / 扩展导入 / 库权限 | 🔴 人 | 一次性配置 | 全部 |

---

## 6. 风险与不确定性（按影响排序）

1. **自动布线质量未知（最大不确定性）**：`autoRouting()` 对 2 层小板的实际效果没跑过；预期"能通但有 DRC/美感问题"，需要人调。**验证办法**：先画一个 5 器件最小板（F411+屏座+EC11+USB-C），全自动跑一遍看 DRC 与 Gerber 是否可用。
2. **headless 与 GUI-only 步骤混用**：`--headless true` 只隐藏渲染；登录、库授权、扩展导入仍是 GUI。无人值守流程必须假设"有人在旁边点一下"。
3. **版本漂移**：CLI/API 随版本变（`cli-for-ai.md` 写 4.1.60、仓库 README 写 4.1.70，实测 4.1.105 可用）。**一切以本机 `--help` / `doc api` 为准**，不要照抄网上示例。
4. **单实例/session 冲突**：多个 agent 同时开编辑器会互相抢窗口（实测已有 origin=user 与 cli 两个 session）。约定：hw-eda 独占一个 session，其他 agent 不 `open` 同一工程。
5. **导出体积**：Gerber/STEP/截图走 Base64 回传，大板会撑爆上下文 → 写文件而不是塞回对话。
6. **`.eprj3` 格式细节**：ticket/id 规则、行尾 `|`、rotation 取反——错一处就是"工程打不开"。用 format-skill 先校验。

---

## 7. 建议的 agent 工作流（本项目落地版）

```
[人] 确认 v1 器件清单 + 封装 + 机械边界（板框尺寸/孔位/屏窗）
  ↓
[agent] 写 design.json（器件 + 连接关系，人可读的中间产物）
  ↓
[agent] CLI invoke：建工程 → 搜库 → 摆符号 → 用引脚端点连线 → 保存 → ERC
  ↓
[人] 看原理图 PNG + ERC 报告，改错（10 分钟量级）
  ↓
[agent] 板框 → importChanges → autoLayout → autoRouting → DRC → 导出 Gerber/BOM/STEP/PNG
  ↓
[人] 看 PCB 截图 + DRC，调整连接器/屏/按键位置，必要时手改几条线
  ↓
[agent] 重导出制造文件 + 生成采购清单（BOM 文档：docs/research-bom-v1.md）
  ↓
[人] 嘉立创下单（2 层 / 5 片 / 打样 + 可选 SMT）
```

**最小验证实验（建议 hw-eda 下次会话来跑，1~2 小时）**：
1. `open` 一个空 `.eprj3`（headless true）→ `getCurrentProjectInfo` 拿到 page/pcb uuid ✔ 先证明链路通
2. 放 2 个器件 + 1 根导线 + 存盘 + `sch_Drc.check` → 出 PNG 看画面 ✔ 证明"能画"
3. 每步把返回值 JSON 落盘（`_tmp/eda_evidence/*.json`）✔ 可回归
4. 再上真 v1 原理图

---

## 8. 参考链接

**官方**
- 嘉立创EDA专业版 API 文档（markdown 原文，最好抓）：<https://prodocs.lceda.cn/storage/texts/api/guide/cli-for-ai.md> ｜ `how-to-start-for-ai.md`
- 官方仓库：<https://github.com/easyeda/easyeda-client-cli>（CLI 说明，Apache-2.0）· <https://github.com/easyeda/easyeda-api-skill> · <https://github.com/easyeda/easyeda-eprj3-skill> · <https://github.com/easyeda/easyeda-format-skill> · <https://github.com/easyeda/easyeda-api-sdk> · <https://github.com/easyeda/eext-run-api-gateway>
- 扩展广场：<https://jlc-ext.com/>（Run API Gateway：<https://jlc-ext.com/item/oshwhub/run-api-gateway>）
- 客户端本体 API 查询（最权威）：`lceda-pro.exe doc api [--class-name X] [--method-name M] [--search kw]`、`doc format`、`functions`

**社区（参考，不依赖）**
- hyl64/jlcmcp（59 工具，官方栈迁移版）：<https://github.com/hyl64/jlcmcp>
- i1619khz/jlceda（72 工具 + relay）：<https://github.com/i1619khz/jlceda>
- lceda-connect（CDP/bridge/离线解析，谨慎）：<https://github.com/LeonhardtHUST/lceda-connect>
- keiller9/AI-EDA：<https://github.com/keiller9/AI-EDA>

**本机资料**
- `E:\jlc\lceda-pro\docs\cli-for-ai.md` / `easyeda-cli.md` / `easyeda-format.md`
- CLI 快速自检：`lceda-pro.exe doctor`（返回 ok 即可用）；`session list` 看当前窗口
