# 嘉立创 EDA 专业版 CLI / MCP 使用手册（car-edc 实测版）

> 适用版本：**JLCEDA Pro 4.1.105.0339a6cd**（`E:\jlc\lceda-pro\lceda-pro.exe`，`version` 文件为 `v41.2.1-jlc-sa-win-x64.6`）
> 客户端模式：`config.json` 里 `"type": "HALF_OFFLINE"`（半离线）。**eprj3 文件格式只有半离线/全离线模式下才生效**，在线模式会忽略。
> 本文所有命令都在本机实跑过，输出为原样摘录（时间 2026-11-25，Windows + PowerShell 7）。
> 官方在线文档：<https://prodocs.lceda.cn/cn/api/guide/>；本地离线文档：`E:\jlc\lceda-pro\docs\`（`cli-for-ai.md`、`easyeda-cli.md`、`easyeda-format.md`）。

---

## 0. 三句话结论

1. **CLI 是"桥"不是"编辑器"**：`lceda-pro open --headless` 起一个隐藏渲染会话拿 `sessionId`，之后所有操作都是 `lceda-pro invoke --session <id> --code '<async JS body>'`，代码里用 `eda.*` 同步/异步调编辑器 API。
2. **导出/画布类 API 必须先 openDocument + waitForDocumentReady**，否则调用会**静默挂起**直到 invoke 超时（实测 180s），且挂起的代码会一直占住渲染进程——只能 `session close` 强杀会话。
3. **eprj3 可以直接写文件**（索引 JSON + 每行 `{"type"...}||{payload}|` 文本），实测手写索引能打开、手写追加导线记录能被读回；但记录之间有"成组生命周期"，手改务必先备份并用 API 读回校验。

---

## 1. 前置与基本坑

### 1.1 可执行文件

```powershell
$exe = 'E:\jlc\lceda-pro\lceda-pro.exe'
```

CLI 自称 `lceda-pro`，实际是客户端 exe 的 CLI 入口；**不需要**单独的 CLI 安装。

### 1.2 ★ PowerShell 抓不到 stdout 的坑（必读）

直接管道赋值 **拿不到输出**（空字符串），必须显式转字符串或用 `Start-Process -RedirectStandardOutput`：

```powershell
# ❌ 错误：$out 为空
$out = & $exe doctor

# ✅ 正确
$out = (& $exe doctor 2>&1 | Out-String)

# ✅ 大输出/后台时
Start-Process -FilePath $exe -ArgumentList 'doctor' -NoNewWindow -Wait `
  -RedirectStandardOutput 'out.json' -RedirectStandardError 'err.txt'
```

另外：

- 所有命令**返回单行/多行 JSON 信封** `{"ok":true,"value":...,"logs":[],"durationMs":N}`，先判 `ok`。
- 路径参数一律用**正斜杠** `E:/6_harness/...`（反斜杠在 JS 字符串/JSON 里容易转义）。
- 参数含空格时**逐个变量传参**，不要 `.Split(' ')`。
- 退出码 0 只代表"进程跑了"，不代表业务成功，**必须看 `ok`**；`invoke` 的 `ok:true` 也不代表业务成功，业务结果要在代码里自己判。

### 1.3 探活

```powershell
(& $exe doctor 2>&1 | Out-String)
```

```json
{"ok":true,"value":{"endpoint":"JLCEDAProe2c34d68","connected":true,
 "bridgeVersion":"4.1.105.0339a6cd","versionMatch":true,"resultChannel":true},
 "logs":[],"durationMs":35}
```

`connected:true` + `versionMatch:true` 才能继续。

---

## 2. 命令速查（`--help` 实测）

```text
lceda-pro <command> [subcommand] [options]

activate        把服务器窗口拉到前台（--new-window 开新窗口）
open            打开工程并返回 sessionId（--path / --headless）
stop            优雅关闭服务（★ 会结束客户端主进程，别在用户开着工程时用）
doctor          探活 + 版本一致性
session list | close | abort
invoke          在会话里执行 JS（--code / --code-file / --args / --ext-uuid / --timeout）
functions       列出会话已加载扩展
doc api | external | format   查询 API / 扩展 API / eprj3 文件格式
--help --search <query>
--mcp stdio | http
```

### 2.1 `open`

```text
Usage: lceda-pro open [--path <undefined>] [--headless <boolean>]
--path      支持 .eprj / .eprj2 / .eprj3 / .elib；省略则开裸编辑器
--headless  默认 false
```

实测：

```powershell
$open = (& $exe open --path 'E:/6_harness/car-edc/hw/car-edc-v1/car-edc-v1.eprj3' --headless 2>&1 | Out-String)
$sid  = ($open | ConvertFrom-Json).value.sessionId
```

```json
{"ok":true,"value":{"sessionId":"2a42f16d-be2b-4426-8451-9afee23a2900",
 "renderId":6,"path":"E:/6_harness/car-edc/hw/car-edc-v1/car-edc-v1.eprj3","headless":true},
 "logs":[],"durationMs":417}
```

要点：

- **`--path` 要指向文件夹内的 `.eprj3` 索引文件**，不是工程文件夹（给文件夹会打不开）。
- **★ 路径不存在也返回 `ok:true`**！实测 `--path .../does-not-exist.eprj3` 照样 `ok:true` 并回显 path，只是会后端开出一个空会话。打开后必须自己校验：`invoke` 里调 `eda.dmt_Project.getCurrentProjectInfo()` 或看 `session list` 的 `title`。
- **打开工程后约 2–4 秒工程树才就绪**（实测第 3 次轮询才拿到 `friendlyName`），更早读 API 会得到 `null` / `[]`。轮询写法见 §4.2。
- 会话不占屏幕，但每个 headless 会话是一个独立渲染进程，用完**必须 close**。

### 2.2 `session`

```text
list    列出所有会话（含用户自己开的）
close   关闭会话；★ 用户自己开的窗口会被直接销毁；--destroy 连窗口一起关
abort   强杀会话（最后手段，未保存内容丢失），连用户窗口也能杀
```

```powershell
(& $exe session list 2>&1 | Out-String)
```

```json
{"ok":true,"value":[
 {"sessionId":"4993236b-f06a-4416-90a4-9f5938a48c35","renderId":2,"status":"alive",
  "headless":false,"origin":"user","path":null,
  "title":"示例工程_3D外壳设计 | 嘉立创EDA(专业版) - V4.1.105"},
 {"sessionId":"2a42f16d-be2b-4426-8451-9afee23a2900","renderId":6,"status":"alive",
  "headless":true,"origin":"cli","path":"E:/6_harness/car-edc/hw/car-edc-v1/car-edc-v1.eprj3",
  "title":"E:/6_harness/car-edc/hw/car-edc-v1/car-edc-v1 | 嘉立创EDA(专业版) - V4.1.105"}],
 "logs":[],"durationMs":0}
```

> ★★ **绝对不要对 `origin:"user"` 的会话执行 close / abort**——`close` 会把用户正开着的窗口直接销毁（帮助原文：*windows the user opened are destroyed*）。本项目当前用户会话是 `4993236b-f06a-4416-90a4-9f5938a48c35`（标题「示例工程_3D外壳设计」），只能 `session list` 读它，**不要**在它上面跑会弹框/改文件的操作。

关闭自己的会话：

```powershell
(& $exe session close --session '2a42f16d-be2b-4426-8451-9afee23a2900' 2>&1 | Out-String)
# {"ok":true,"value":{"sessionId":"...","status":"closed","headless":true},"logs":[],"durationMs":6}
```

### 2.3 `activate` / `stop`

- `activate [--new-window]`：把客户端窗口拉前台。**会打断用户操作，脚本里不要用。**
- `stop`：优雅停掉整个客户端。**用户开着工程时禁用。**

---

## 3. `invoke`：真正干活的地方

```text
Usage: lceda-pro invoke --session <sid> [--code] [--fn] [--args] [--ext-uuid] [--timeout] [--code-file]

--code      async function body（可以 await，直接 return 结果）
--args      JSON object，代码里通过 __CLI__.args 读
--fn        函数名，默认 run
--ext-uuid  扩展 uuid，默认 eda（内置 EDA 扩展，无需自己注册）
--timeout   1–86400000 ms，默认 60000
--code-file 代码放文件里（Windows 命令行 ~32KB 限制，超了会 ENAMETOOLONG 且没有 JSON 返回）
```

### 3.1 最小例子

```powershell
$code = 'return {sum: 1 + 1}'
(& $exe invoke --session $sid --code $code --ext-uuid eda --timeout 60000 2>&1 | Out-String)
# {"ok":true,"value":{"sum":2,"now":1795615888233},"logs":[],"durationMs":N}
```

`--code` 里**不需要**写 `async`/`function` 外壳，直接写函数体；`return` 的值原样进 `value`。

带参数：

```powershell
$code = 'const {a, b} = __CLI__.args; return a + b'
(& $exe invoke --session $sid --code $code --args '{"a":1,"b":2}' 2>&1 | Out-String)
```

### 3.2 函数注册与扩展

- `functions --session <sid>` 列出会话已加载的扩展。本机实测**只有 1 个**：
  `uuid=builtin64cb04221b36f19b0d39f468a`、`config.name=eext-common`（Common Extension v0.1.28，官方私有扩展）。
- **不需要注册自己的函数**：`--ext-uuid eda`（默认值）就能执行任意 JS。只有要复用 `--fn <名字>` 的注册函数、或写正式扩展时才需要 `easyeda-cli.md` 里的扩展规范。
- `doc external --session <sid>` 查扩展注入 API（`external.*`），先列 group，再 `--class-name <group>`，再 `--class-name <group> --method-name <interface>`。

### 3.3 权限与超时

- headless 会话里调 `eda.sys_FileSystem.saveFileToFileSystem` 等**外部交互 API，必须显式带 `--ext-uuid eda`**，否则过不了外部交互权限校验。
- 超时返回 `REQUEST_TIMEOUT`，且 **`cause.executionState` 可能是 `UNKNOWN_OR_STILL_RUNNING`**：代码没被打断，还在渲染进程里跑，结果被丢弃。此时 `session close` 该会话即可强杀。
- `ok:true` 只表示"代码跑了"。业务失败请 `throw new Error(...)`，或自己返回 `{ok:false, reason}` 并在外层判。

---

## 4. headless 完整工作流（可直接复制）

### 4.1 模板

```powershell
$exe = 'E:\jlc\lceda-pro\lceda-pro.exe'
$proj = 'E:/6_harness/car-edc/hw/car-edc-v1/car-edc-v1.eprj3'

# 1) 开隐藏会话
$open = (& $exe open --path $proj --headless 2>&1 | Out-String)
$j = $open | ConvertFrom-Json
if (-not $j.ok) { throw "open failed: $open" }
$sid = $j.value.sessionId

try {
  # 2) 等工程就绪（关键：2~4s）+ 取信息
  $code = @'
const out = {};
for (let i = 0; i < 15; i++) {
  await new Promise(r => setTimeout(r, 1000));
  const p = await eda.dmt_Project.getCurrentProjectInfo();
  if (p) { out.project = {uuid: p.uuid, friendlyName: p.friendlyName}; break; }
}
const b = await eda.dmt_Board.getAllBoardsInfo();
const s = await eda.dmt_Schematic.getAllSchematicsInfo();
const p2 = await eda.dmt_Pcb.getAllPcbsInfo();
out.boards = (b || []).map(x => x.name);
out.schematics = (s || []).map(x => ({name: x.name, pages: (x.page || []).map(p => p.name)}));
out.pcbs = (p2 || []).map(x => x.name);
return out;
'@
  (& $exe invoke --session $sid --code $code --ext-uuid eda --timeout 120000 2>&1 | Out-String)
}
finally {
  # 3) 一定要关自己的会话
  (& $exe session close --session $sid 2>&1 | Out-String) | Out-Null
}
```

### 4.2 就绪判定

```js
// 工程级：getCurrentProjectInfo() 有值才说明工程树加载完
let p = null;
for (let i = 0; i < 15 && !p; i++) { await new Promise(r => setTimeout(r, 1000)); p = await eda.dmt_Project.getCurrentProjectInfo(); }

// 文档级：打开 + 等待就绪（导出、画布、网表、DRC 的前置条件）
const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
const tab  = await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); // 返回 tabId
const ready = await eda.dmt_EditorControl.waitForDocumentReady(tab, 30000); // 实测 2429ms
```

`DMT_EditorControl`（public）：`openDocument` / `activateDocument` / `waitForDocumentReady` / `closeDocument` / `getTabsBySplitScreenId` / `getCurrentRenderedAreaImage` / `zoomTo*`。官方 remarks 明确：**"网表、DRC、图元遍历、区域查询等接口仅对已打开并激活的文档有效"**，`waitForDocumentReady` 支持"图页 UUID / 库文档 UUID / tabId"。

### 4.3 新建工程 / 建文档

```js
const uuid = await eda.dmt_Project.createProject(
  'car-edc-v1',            // friendlyName *
  'car-edc-v1',            // projectName
  undefined, undefined,    // teamUuid, folderUuid
  '说明文字',               // description
  undefined,               // collaborationMode
  'eprj3'                  // EDMT_ProjectFileFormat.EPRJ3（半离线才生效）
);
// → 返回工程 uuid；落盘在 <%USERPROFILE%>\Documents\LCEDA-Pro\projects\<名>\<名>.eprj3
```

```js
await eda.dmt_Board.createBoard();      // 返回板名（实测 "Board2"）
await eda.dmt_Board.modifyBoardName('Board2', 'EDC-Dash-Main');  // 返回 boolean
await eda.dmt_Board.deleteBoard('Board1');                       // 按板名删
await eda.dmt_Schematic.deleteSchematic('<schematicUuid>');       // 按 uuid 删
await eda.dmt_Pcb.deletePcb('<pcbUuid>');                         // 按 uuid 删
```

★ 三个必踩的坑：

1. **新建工程默认"空"**：`createProject` 不初始化任何文档（`boards/schematics/pcbs` 都是空）。
2. **一打开工程，客户端会自动建一套默认 Board1 / Schematic1 / PCB1**（含 A4 图框），而且是**异步**的：刚 open 时读 `[]`，等 2s 后再读就有了。所以"第一次 `createBoard()` 之后看到 2 块板"是正常的——你自己那块 + 自动默认那块。
3. **删板子不会删原理图/PCB**：`deleteBoard('Board1')` 之后 `boards` 只剩自己的，但 `Schematic1` / `PCB1` 会变成游离文档留在树里，要再用 `deleteSchematic/deletePcb` 按 **uuid** 删一次（按名字传 `false`）。所有"创建/改名/删除"之后都要 `await eda.dmt_Project.waitForReady(undefined, 15000)` 再回读，否则读到旧列表。

### 4.4 画图元（以原理图导线为例）

```js
// 先在原理图页上画一条 L 形导线（坐标单位：10mil，即 0.01 inch）
const schs = await eda.dmt_Schematic.getAllSchematicsInfo();
const page = schs[0].page[0];
const tab  = await eda.dmt_EditorControl.openDocument(page.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(tab, 30000);

const wire = await eda.sch_PrimitiveWire.create(
  [[4000, 3000, 4400, 3000], [4400, 3000, 4400, 3300]], // 折线：每段 [x1,y1,x2,y2]，段与段必须首尾相接、水平或垂直
  'PROBE_NET',   // 网络名（自由字符串）
  '#FF0000',     // 颜色 #RRGGBB，null=默认
  6,             // 线宽 1–10
  1              // 线型 1=DASHED（实测存盘 strokeStyle:"SHORT_DASH"）
);
wire.getState_PrimitiveId(); // "340151dbecbee6f4"
wire.getState_Net();         // "PROBE_NET"
wire.getState_Line();        // 读回是规范化后的坐标，端点顺序可能与传入相反
```

回读：`eda.sch_PrimitiveWire.getAllPrimitiveId()` / `getAll()`。
去重/检查：先用 `getAllPrimitiveId()` 数数量，再决定是否需要 `delete`。

PCB 侧对应类：`eda.pcb_PrimitiveLine`、`pcb_PrimitivePad`、`pcb_PrimitiveVia`、`pcb_PrimitiveFill`、`pcb_PrimitivePour` …（类名用 `doc api --search <词>` 查，属性名 = 类名首字母小写）。

---

## 5. 导出实战（BOM / Gerber / PNG）

### 5.1 铁律：先开文档再导出

```js
// ❌ 不打开文档直接导出：实测静默挂起 → invoke 180s 超时，exports 目录空
// ✅ 先 openDocument + waitForDocumentReady
const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
const tab = await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
await eda.dmt_EditorControl.waitForDocumentReady(tab, 30000);
```

### 5.2 BOM（xlsx）

```js
const bom = await eda.pcb_ManufactureData.getBomFile('car-edc-v1_BOM', 'xlsx');
// File {name:'car-edc-v1_BOM.xlsx', size:6618, type:'application/vnd...spreadsheetml.sheet;charset=utf-8'}  实测 262ms
await eda.sys_FileSystem.saveFileToFileSystem('E:/6_harness/car-edc/hw/car-edc-v1/exports/', bom, 'car-edc-v1_BOM.xlsx'); // true，实测 282ms
```

### 5.3 Gerber（zip）

```js
const gerber = await eda.pcb_ManufactureData.getGerberFile('car-edc-v1_Gerber'); // 默认参数即可，实测 376ms
await eda.sys_FileSystem.saveFileToFileSystem('E:/6_harness/car-edc/hw/car-edc-v1/exports/', gerber, 'car-edc-v1_Gerber.zip');
```

zip 实测 9 项：`Gerber_TopLayer.GTL`、`Gerber_BottomLayer.GBL`、`Gerber_TopSilkscreenLayer.GTO`、`Gerber_BottomSilkscreenLayer.GBO`、`Gerber_TopSolderMaskLayer.GTS`、`Gerber_BottomSolderMaskLayer.GBS`、`Gerber_BoardOutlineLayer.GKO`、`FlyingProbeTesting.json`、`PCB下单必读.txt`。

`getGerberFile` 完整签名（需要指定层/对象时才用）：
`getGerberFile(fileName, colorSilkscreen, unit:'mm'|'inch', digitalFormat:{integerNumber,decimalNumber}, other:{metallicDrillingInformation,nonMetallicDrillingInformation,drillTable,flyingProbeTestingFile}, layers:Array<{layerId,isMirror}>, objects:Array<'Pad'|'Via'|'Track'|'Text'|'Image'|'Dimension'|'BoardOutline'|'Cutout'|'CopperFilled'|'SolidRegion'|...>)`

### 5.4 原理图 PNG

```js
const png = await eda.sch_ManufactureData.getPngFile('car-edc-v1_sch', { width: 1600 }); // 最大 4096
await eda.sys_FileSystem.saveFileToFileSystem('E:/6_harness/car-edc/hw/car-edc-v1/exports/', png, 'car-edc-v1_sch_P1.png');
// 实测 1,824,615 字节
```

注意：原理图侧**没有** `getPdfFile`（`SCH_ManufactureData` 只有 getBomFile/getNetlistFile/getPngFile/getSvgFile/getAltiumDesignerFile/…）；PDF 在 `PCB_ManufactureData.getPdfFile`。多图页时 SVG/PNG 返回同名 `schematic.zip`，保存要自己改名。

### 5.5 `SYS_FileSystem` 要点

- `saveFileToFileSystem(uri, fileData, fileName?)` → boolean；**CLI 写入不受 `APP_PROJECT_DIR` 限制**，任意本地路径可写（仍需 `--ext-uuid eda` 过权限）。
- `uri` 以 `/` 或 `\` 结尾视为目录；`fileName` 可覆盖。
- `saveFile` 是**弹 GUI 保存框**的，headless 里不要用。
- 其它：`readFileFromFileSystem` / `listFilesOfFileSystem` / `existsPathInFileSystem` / `createDirectoryInFileSystem` / `deleteFileInFileSystem` / `getProjectsPaths` / `getEdaPath`。

---

## 6. MCP 模式

### 6.1 启动

```text
Usage:
  lceda-pro --mcp stdio                                  # 本地客户端（Claude Code / Cursor）
  lceda-pro --mcp http [--host 127.0.0.1] [--port 3030] [--token <token>] [--cors <origin>]

Examples:
  lceda-pro --mcp stdio
  lceda-pro --mcp http --port 3030 --token <token> --cors <origin>
```

`--mcp http` 是**stateless HTTP**（每请求独立，无需 session 头）。服务本身是前台进程，脚本里用后台任务起、用完 kill。

### 6.2 实测（HTTP）

```powershell
# 后台起服务
Start-Process -FilePath 'E:\jlc\lceda-pro\lceda-pro.exe' -ArgumentList '--mcp','http','--port','3030' -NoNewWindow

# initialize
Invoke-WebRequest -Uri 'http://127.0.0.1:3030/mcp' -Method Post `
  -ContentType 'application/json' -Headers @{ Accept='application/json, text/event-stream' } `
  -Body '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"probe","version":"0.1"}}}' `
  -UseBasicParsing
```

```json
{"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-06-18","capabilities":{"tools":{}},
 "serverInfo":{"name":"JLCEDA Pro","version":"4.1.105.0339a6cd"}}}
```

### 6.3 工具面（只有 3 个元工具）

```json
tools/list → [
 {"name":"lceda-pro.help","description":"ALWAYS call this FIRST ... Returns available subcommands",
  "inputSchema":{"path":"string 可选，如 'open' 或 'session.list'"}},
 {"name":"lceda-pro.discover","description":"Search for commands by keyword",
  "inputSchema":{"query":"string 必填","limit":"number"}},
 {"name":"lceda-pro.call","description":"Execute a registered command. Returns real data",
  "inputSchema":{"path":"string 必填，如 'doctor' / 'session.list' / 'invoke'","input":"object"}}
]
```

调用示例：

```powershell
$body = '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"lceda-pro.call",
  "arguments":{"path":"session.list","input":{}}}}'
```

```json
{"jsonrpc":"2.0","id":5,"result":{"isError":false,"content":[{"type":"text",
 "text":"{\n  \"ok\": true,\n  \"path\": \"session.list\",\n  \"data\": [ ... ]\n}"}]}}
```

**invoke 也能走 MCP**（等价于 CLI invoke，`input` 里传 `session` / `code` / `fn` / `args`）：

```json
{"jsonrpc":"2.0","id":8,"method":"tools/call","params":{"name":"lceda-pro.call",
 "arguments":{"path":"invoke","input":{"session":"<sid>",
   "code":"const p = await eda.dmt_Project.getCurrentProjectInfo(); return {sum:40+2, project:p.friendlyName};"}}}}
→ {"ok":true,"path":"invoke","data":{"sum":42,"project":"car-edc-v1"}}
```

### 6.4 stdio 模式

Node 实测（`node mcp-stdio-test.mjs`，逐行 JSON-RPC over stdin/stdout）：

```
initialize -> {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-06-18",...,"serverInfo":{"name":"JLCEDA Pro","version":"4.1.105.0339a6cd"}}}
tools/list -> lceda-pro.help, lceda-pro.discover, lceda-pro.call
doctor     -> {"ok": true, "path": "doctor", "data": {"endpoint":"JLCEDAProe2c34d68",...}}
```

### 6.5 客户端配置示例

```json
{
  "mcpServers": {
    "jlc-eda": {
      "command": "E:\\jlc\\lceda-pro\\lceda-pro.exe",
      "args": ["--mcp", "stdio"]
    }
  }
}
```

```json
{
  "mcpServers": {
    "jlc-eda-http": {
      "url": "http://127.0.0.1:3030/mcp",
      "headers": { "Authorization": "Bearer <token>" }
    }
  }
}
```

### 6.6 MCP 注意事项

- **MCP 返回的中文会乱码**（实测 `session.list` 里标题 `示例工程_3D外壳设计` 变成 `ç¤ºä¾å·¥ç¨...`）——CLI 直连没有这个问题。要中文就继续用 CLI invoke，或自己在客户端侧修编码。
- MCP 只是 CLI 的薄包装，**不提供额外能力**；复杂流程（多步 + 条件判断）建议直接 CLI invoke 一段 JS，比串多次 MCP call 稳。
- `--token` 只对 http 生效；本机自用可不加，但**不要 `--host 0.0.0.0` 裸奔**。

---

## 7. eprj3 直接写文件（可行性实测）

官方 `doc format` 的说明原文：**"查询嘉立创 EDA 客户端离线模式 eprj3 本地文件格式；可用于快速、直接生成工程文件"** —— 也就是说直接生成工程文件是**官方支持的用法**。类型查询：

```powershell
(& $exe doc format 2>&1 | Out-String)                                   # 列全部类型（很长）
(& $exe doc format --class-name 'TWire' 2>&1 | Out-String)              # 单类型详情
(& $exe doc format --search 'PAD_NET' 2>&1 | Out-String)                # 关键字搜
```

### 7.1 目录结构

```text
<工程目录>/
  <工程名>.eprj3              # 索引 JSON（UTF-8）
  eprj3-intro.md              # 客户端自动生成的格式说明
  sch/<原理图名>/<图页名>.esch2 # 原理图文档（每行一条记录）
  sch/<原理图名>/<原理图名>.ecfg # 原理图设计规则/配置
  sch/<原理图名>/<原理图名>.evar # 装配变量（可选）
  pcb/<PCB名>.epcb2           # PCB 文档
  panel/<面板名>.epan2        # 面板文档
```

### 7.2 索引 `<名>.eprj3` 关键字段（实测，GUI 建的工程）

```json
{
  "name": "car-edc-v1",
  "owner_uuid": "3342acaddc9b4501858ca5ae6e9a36c7",
  "creator_uuid": "3342acaddc9b4501858ca5ae6e9a36c7",
  "created_at": "2026-11-25 22:17:15", "updated_at": "2026-11-25 22:17:15",
  "modifier_uuid": "3342acaddc9b4501858ca5ae6e9a36c7",
  "content": "工程描述", "archive": false, "cbb_project": 0, "thumb": "",
  "ticket": 1, "g_ticket": 1, "boards": [], "block_symbol_attrs_groups": {},
  "default_sheet": "ffb9b592d1f325af", "branch_uuid": "", "pcb_count": 0,
  "format": "folder",
  "profile": { "boards": {...}, "schematics": {...}, "sheets": {...},
               "pcbs": {...}, "panels": {...}, "blockSymbols": {}, "owner": {...},
               "simSchematics": {}, "simulations": {} },
  "config": { "defaultSheet": "...", "settings": { "UNIVERSAL": {...} } }
}
```

- 刚 `createProject` 出来只有前 20 个字段（`profile`/`config` 都没有，`default_sheet:""`）。
- `profile` 是文档索引：每条记录 `{uuid, name/title, board, source, version, updateTime, zIndex}`。
- **手写最小索引实测可以打开**：只给 `name/owner_uuid/creator_uuid/created_at/updated_at/modifier_uuid/content/archive/cbb_project/thumb/ticket/g_ticket/boards/block_symbol_attrs_groups/default_sheet/branch_uuid/pcb_count/format` 也能 `open --path` 成功，客户端会自动补 `profile` 并生成默认 Board1/Schematic1/PCB1。

### 7.3 记录行格式

```text
{"type":"<ESchDataType/EPcbDataType>","ticket":<逻辑时钟>,"id":"<图元id>"}||{<payload>}|
```

- 行终止符是 **`|` + LF**（不是 CRLF）；`||` 是外壳/载荷分界。
- 外壳键序固定 **type → ticket → id**。
- `id` 形态：普通随机 16 位小写 hex；固定单例（`CANVAS` / `META` / `PART` / `PANELIZE`…）；键式（`["NET","GND"]`、`["PAD_NET",...]`）；复合（父 id + 局部 id）。
- 单位：**原理图 / 符号 / 面板 = 0.01 inch（10 mil）**；**PCB / 封装 = mil（内部像素 ×10）**；颜色 `#RRGGBB`（`""`=无颜色，`null`=主题默认）；角度=度、逆时针为正。
- ★ **Y 轴**：eprj3 本地文件一律按 **Y 向上（笛卡尔）** 写，并带 `"yAxisDirection":"up"`；客户端写盘时把 y 取反。**PCB / 封装 / DEVICE / BLOB 段不翻转**，只有原理图族翻转（`LINE.startY/endY`、`ATTR.y`、`POLY.points[].y`、`ARC.referY` 等，详见 `doc format --class-name TYAxisDirection`）。
- **成组生命周期**（手写时必须一起写/一起删）：`WIRE` ↔ 它的 `LINE` + `ATTR`（ATTR 靠 `parentId` 挂组，不用 lineGroup）；`COMPONENT` ↔ `ATTR` + `PAD_NET`；`POUR` ↔ `POURED`；`X_NET_GROUP` ↔ `X_NET`。

### 7.4 实测：手写追加一条导线，编辑器认

在工程副本的 `sch/Schematic2/P1.esch2` 末尾手写追加 4 行（WIRE + 2×LINE + ATTR(NET)），用 Python 拼 JSON 后追加：

```text
{"type":"WIRE","ticket":400,"id":"hwc0ffee00000011"}||{"zIndex":1}|
{"type":"LINE","ticket":401,"id":"hwc0ffee00000012"}||{"fillColor":null,...,"strokeColor":"#0000FF","strokeStyle":"SOLID","strokeWidth":8,"startX":5000,"startY":4000,"endX":5400,"endY":4000,"lineGroup":"hwc0ffee00000011","yAxisDirection":"up"}|
{"type":"LINE","ticket":402,"id":"hwc0ffee00000013"}||{...5000→5400/4000→4300...}|
{"type":"ATTR","ticket":403,"id":"hwc0ffee00000014"}||{..."value":"HAND_WIRE_TEST","key":"NET","parentId":"hwc0ffee00000011",...}|
```

重新 `open --path` 后：

```json
{"ready":true,"wireCount":2,"nets":["PROBE_NET",""],
 "lines":[[4400,3300,...,4000,3000],[5000,4000,5400,4000,5400,4000,5400,4300]]}
```

→ **几何被完整读回**（第二条导线正是手写的那条），说明"直接写 `.esch2` 记录"可行。
注意：手写的 `ATTR key:"NET"` 那一行**没有让网络名生效**（net 读回空串）——网络名的落名逻辑比一行 ATTR 复杂（见 `SCH_SourcePrimitiveWire.add` 的"网络名四个来源"），**建议：几何/图元可以手写，网络名、连通性、封装关联这类语义务必用 API 再做一遍或直接走 API 写**。

### 7.5 手写工程的实操建议

1. **先建工程壳**：`createProject` 或复制一个能打开的现有工程目录（改索引 `name` 与文件名即可；`profile` 里的 uuid 不用改也能打开）。
2. **再写文档记录**：每个文档先写 `DOCHEAD`（`{"type":"DOCHEAD"}||{"docType":"SCH_PAGE","client":"<16hex>","uuid":"<页uuid>","updateTime":<ms>,"version":"<ms>","editVersion":"4.1.105","user":{}}|`）+ `META`，再写图元；`ticket` 从 1 单调递增即可。
3. **留 `default_sheet` 指向真实图页 uuid**，否则工程树可能不显示图页。
4. **打开校验**：`open --path` → 轮询 `getCurrentProjectInfo()` → 数图元数量/坐标是否与写的一致；**不要只看 `ok:true`**。
5. **别和已打开的会话同时改同一个工程**：eprj3 是双向同步的（磁盘改→编辑器重载，编辑器保存→写磁盘），两边同时写会互相覆盖。改前 `session list` 确认没有 `path` 指向它的 alive 会话。
6. 改动前 `cp -r` 备份；出错就把工程目录换回备份。

---

## 8. 已知坑清单

| # | 现象 | 原因 / 处理 |
|---|---|---|
| 1 | `$x = & lceda-pro ...` 拿不到输出 | PowerShell 管道问题；用 `(& ... 2>&1 \| Out-String)` |
| 2 | `doc api surface` / `doc format surface` 报"不存在" | 真实子命令是 `doc api` / `doc external` / `doc format`，渐进参数是 `--class-name` / `--method-name` |
| 3 | `open --path` 指向不存在的文件仍 `ok:true` | CLI 不校验路径；打开后必须读 `getCurrentProjectInfo()` 确认 |
| 4 | 刚 open 就读工程，`boards` 为空 / `getCurrentProjectInfo()` 为 null | 工程树异步加载，**等 2–4s 轮询**，或用 `dmt_Project.waitForReady()` |
| 5 | `getGerberFile` / `getBomFile` 调了不返回，180s 超时 | 没先 `openDocument` + `waitForDocumentReady`；超时后代码仍在跑，`session close` 该会话 |
| 6 | `saveFileToFileSystem` 报权限 | headless 必须带 `--ext-uuid eda` |
| 7 | `invoke --code` 太长报 ENAMETOOLONG 且无 JSON | Windows 命令行 ~32KB；改用 `--code-file` |
| 8 | 新建工程后凭空多出 Board1/PCB1 | 打开工程时客户端自动建默认文档（异步），确认后按 uuid 删 |
| 9 | `deleteSchematic('Schematic1')` 返回 false | 传 uuid，不传名字；`deleteBoard` 才是传板名 |
| 10 | 创建/改名/删除后立刻回读读到旧值 | 工程树强制异步刷新；`waitForReady(undefined, 15000)` 后重读 |
| 11 | `invoke` 超时后同一会话后续调用异常/卡 | 挂起代码占着渲染；close 会话重开 |
| 12 | MCP 里中文乱码 | MCP 文本通道编码问题；中文场景用 CLI |
| 13 | `--mcp http` 端口占用 | 换 `--port`；`Get-NetTCPConnection -LocalPort 3030` 查占用 |
| 14 | 误对用户窗口 `session close` | 用户窗口会被**销毁**；只操作 `origin:"cli"` 的会话 |

---

## 9. 必须用户 GUI 操作的步骤（脚本不碰）

以下步骤脚本一律跳过，出现时在文档/汇报里写"**需用户操作**"：

1. **登录嘉立创账号**（半离线也要登录态才能拉在线库/下单）：客户端右上角登录。
2. **下载/更新立创商城库元件**（器件、封装、3D 模型）：编辑器"库"面板搜索并放置；CLI 的库检索能力有限，`lceda-std.elib`（`E:\jlc\lceda-pro\resources\app\assets\db\lceda-std.elib`，约 461MB）只是离线系统库，**不含立创商城全量器件**。
3. **某些导出对话框**（需要选模板/预览的导出、下单相关导出）：GUI 里走 `文件 → 导出`。
4. **PCB 下单 / 打样 / SMT 贴片下单**：必须人工确认价格与工艺。
5. **首次打开工程时的"信任/权限"弹窗**（若有）。

---

## 10. 参考：常用 `eda.*` 类速查

| 类名（doc api） | 属性名（代码里） | 用途 |
|---|---|---|
| `DMT_Project` | `eda.dmt_Project` | createProject/getCurrentProjectInfo/waitForReady/getAllProjectsUuid/openProject/deleteProject |
| `DMT_Board` | `eda.dmt_Board` | createBoard/modifyBoardName/deleteBoard/getAllBoardsInfo |
| `DMT_Schematic` | `eda.dmt_Schematic` | createSchematic/createSchematicPage/modify*/deleteSchematic/getAllSchematicsInfo/getAllSchematicPagesInfo |
| `DMT_Pcb` | `eda.dmt_Pcb` | createPcb/modifyPcbName/deletePcb/getAllPcbsInfo |
| `DMT_EditorControl` | `eda.dmt_EditorControl` | openDocument/waitForDocumentReady/activateDocument/closeDocument/zoomTo* |
| `SCH_PrimitiveWire` | `eda.sch_PrimitiveWire` | create/delete/modify/get/getAll/getAllPrimitiveId |
| `SCH_SourcePrimitiveWire` | `eda.sch_SourcePrimitiveWire` | add/remove/removePinWires（连通分量规范化，返回宿主导线组） |
| `PCB_ManufactureData` | `eda.pcb_ManufactureData` | getBomFile/getGerberFile/getPdfFile/getPickAndPlaceFile/getNetlistFile/getDxfFile/get3DFile… |
| `SCH_ManufactureData` | `eda.sch_ManufactureData` | getBomFile/getNetlistFile/getPngFile/getSvgFile/getAltiumDesignerFile… |
| `SYS_FileSystem` | `eda.sys_FileSystem` | saveFileToFileSystem/readFileFromFileSystem/listFilesOfFileSystem/getProjectsPaths |

更全的类表已落盘：`car-edc/hw/_probe/doc-api-all.json`（`doc api` 全量输出，46K+ 字符）。查具体方法：

```powershell
(& $exe doc api --search 'gerber' 2>&1 | Out-String)                       # 按关键词
(& $exe doc api --class-name 'PCB_ManufactureData' 2>&1 | Out-String)      # 类 → 方法表
(& $exe doc api --class-name 'DMT_Board' --method-name 'createBoard' 2>&1 | Out-String)  # 方法签名+示例
```

---

## 11. 本文对应验证工程

| 路径 | 说明 |
|---|---|
| `car-edc/hw/car-edc-v1/` | 最小验证工程（eprj3，索引 2520B）：1 块板 `EDC-Dash-Main`、1 张原理图 `Schematic2/P1`（含一条手绘 `PROBE_NET` 导线）、1 块 PCB `PCB2` |
| `car-edc/hw/car-edc-v1/exports/` | 实跑导出物：`car-edc-v1_BOM.xlsx`(6618B)、`car-edc-v1_Gerber.zip`(4335B)、`car-edc-v1_sch_P1.png`(1.82MB) |
| `car-edc/hw/_probe/` | 探针产物：`doc-api-all.json`、`mcp-stdio-test.mjs`、`make-eprj3.py`、`append-wire.py`、`patch-esch2.py`、各测试工程副本 |

复现整条链路（从零到导出物）：

```powershell
# 1. 开工程（或先 createProject 再移动工程目录到想放的位置）
# 2. invoke：等就绪 → 取 boards/schematics/pcbs
# 3. invoke：openDocument(PCB) + waitForDocumentReady
# 4. invoke：getBomFile/getGerberFile + saveFileToFileSystem（--ext-uuid eda）
# 5. session close
```

---

## 12. 程序化画原理图 / PCB（task-6 实测，2026-11-25）

### 12.1 能跑通的部分（原理图 v0.1）
- **器件放置**：`sch_SourcePrimitiveComponent.add({projectId, schematicName, pageName, libraryUuid, name, x, y, designator})` 从系统库 `0819f05c4eef4c71ace90d822a990e87` 按器件名放 62 个器件全部成功；DNP 用 `properties:{'Add into BOM':'no'}` 是**合并写入**（实测其余 19 个属性如 Supplier/Footprint/Device 全部保留，非整表覆盖）。
- **连线**：`sch_SourcePrimitiveWire.add({..., line:[x1,y1,x2,y2], net})` + `sch_SourcePrimitiveAttribute.addNetLabel({...})`；本工程实际写入 207 根导线、208 个网络标签（GND 只建导线不挂标签）。引脚坐标用 `sch_SourcePin.getGeometry` 读，按 `side`（left/right/top/bottom）决定引出方向，避免相邻引线重叠被并网。
- **验证**：`eda.sch_Netlist.getNetlist('Protel2')` 返回 61,841 字符纯文本网表（含 62 器件全部属性）；`sch_ManufactureData.getNetlistFile('名')` 导出 201,592B 文件；`getPngFile('名',{width:2400})` 导出 5.28MB PNG。
- **落盘**：Source API 强制异步写盘，`session close` 后文件仍在：`sch/SCH-Main/P1.esch2` = 1,637,569B，内含 `COMPONENT=63 / WIRE=207 / LINE=208 / NET 属性=208`。**原理图不需要调用 save()**。

### 12.2 两个还没解决的坑
1. **坐标单位算错了 10 倍（原理图画面不可用）**：A4 图页实际是 **1169×827 单位**（1 单位 = 0.01 inch = 0.254mm），不是 11700×8300。本次器件按最大 9600 放置，全部落在图框外，PNG/PDF 看过去只有图框左下角标题栏 + 零星符号。**修法**：坐标整体 ÷8（或按 0~1169 / 0~827 重新排布），再重放器件与导线。
2. **headless 下 PCB 编辑不落盘**：`pcb_Document.importChanges()` 返回 true，同会话 `pcb_PrimitiveComponent.getAll()` 能看到 62 个器件（前置：openDocument + `activateDocument(tabId)` + waitForDocumentReady，约 2~3s 后才可见）；但 `pcb_Document.save()` 返回 true 也不写盘——`pcb/PCB-Main.epcb2` 始终 31,455B（空 PCB），`session close` 后导入的器件全丢。同一会话里 `pcb_PrimitiveLine.create('', 11, ...)`（板框层）直接抛 `Cannot read properties of undefined (reading 'primitiveId')`，板框也画不出来。**结论：PCB 画布编辑类 API（pcb_Primitive*/pcb_Document）在 headless 会话不可靠，PCB 布局需在 GUI/可见窗口里做**；可行替代是只导出原理图 PDF/BOM/网表，用坐标表 + 外部绘图（Python/PIL）出布局示意图。
3. 原理图 PDF 用 `sch_ManufactureData.getExportDocumentFile(fileName,'PDF',undefined,'Current Schematic Page')`（v4.1 起 deprecated 但可用）；`getPdfFile` 只存在于 `PCB_ManufactureData`。PCB 的 `getDxfFile(fileName, layers, objects)` 三参数必填，本次传 `([{layerId:11,mirror:false}],['BoardOutline'])` 仍返回 undefined（未定位原因）。

---

*维护：结论变化时直接改本文件（AGENTS.md：以后还会用的结论必须落盘）。*
