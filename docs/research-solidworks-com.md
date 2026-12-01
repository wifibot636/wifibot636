# 调研：SolidWorks 2024 Python COM 自动化（task-4 · 报告 2/3）

> 调研日期：**2026-11-25** ｜ 调研 agent（research）｜ 目标读者：lead / mech-sw
> 本机基线：SOLIDWORKS **2024（32.0.1.0004）**，`D:\sw\SOILDWORKS Crop\SOLIDWORKS\SLDWORKS.exe`；Python 3.14.5 + pywin32
> 证据等级：[实测] 本机跑过 · [typelib] 从 `sldworks.tlb` 生成的接口定义 · [推断] 未验证

---

## 0. 一页结论（TL;DR）

1. **能连上，但"早绑定"是断的**：`SldWorks.Application` 可以 `Dispatch` 连上（[实测] RevisionNumber=`32.0.1`、NewDocument 成功、CloseDoc 成功），但 **ProgID 没有注册 TypeInfo** → `gencache.EnsureDispatch` / `CastTo` 全部失败（`-2147319765 找不到元素`、`GetTypeInfo 无效索引 -2147352565`）。**别用 gencache 自动绑定，也别信网上"EnsureDispatch 即可"的写法。**
2. **Python 里属性/方法语义不一致，是最大落地坑**：同一个脚本里，顶层 `sw` 是动态对象、`sw.RevisionNumber` 是**属性**（无括号），`sw.GetDocumentCount` 也是**属性**（`sw.GetDocumentCount()` → `'int' object is not callable`）；`doc.GetTitle` 是属性、`doc.FirstFeature` 也是属性；`sw.NewDocument(...)` / `sw.CloseDoc(title)` 才是**方法**。用统一的 `getattr→callable→call` helper 会翻车（[实测] 报 `找不到成员`）。**经验法则：VBA 录制出来的属性（VBA 无括号）→ Python 也无括号；VBA 方法（有括号）→ Python 也带括号。**
3. **建模/导出未跑通不等于不通**：草图（`InsertSketch`/`CreateCornerRectangle`）、拉伸（`FeatureExtrusion3`）、`SaveAs3` 导出 STEP/STL 在我 7 轮脚本里全在建模早期中断，**没有拿到成功证据**；签名已从 typelib 取到（见 §4），但**参数/静默选项需再实测**。
4. **无人值守坑集中在"依赖交互桌面 + 弹窗 + 单实例"**：SW 无官方 headless；必须在**已登录的交互式会话**里跑；`NewDocument` 首次冷启动约 **11.7s**（之后 ~2.3s）；异常中断会残留"零件N"文档；中文标题需 `PYTHONIOENCODING=utf-8`。**推荐：SW 只当"人机评审/装配干涉"工具，参数化几何用 CadQuery/FreeCAD 生成 STEP，再进 SW。**
5. **若必须全 SW 流程**：先手录一个 VBA 宏（SW 里工具→宏→录制），确认动作正确后，再决定是 (a) 把 VBA 翻译成 Python（按 §2 的括号法则），还是 (b) Python 只做 `RunMacro2` 调宏（**`RunMacro2` 是否存在未验证**，见 §6）。

---

## 1. 本机实测环境

| 项 | 事实 | 证据 |
|---|---|---|
| SW 版本 | SOLIDWORKS 2024，`sw.RevisionNumber` = **"32.0.1"**（主版本 32）；项目总览记录 32.0.1.0004 | [实测] |
| 运行实例 | 用户已开 `SLDWORKS.exe`（本次探测时 PID 30592，22:13 启动） | [实测] |
| 安装目录 | `D:\sw\SOILDWORKS Crop\SOLIDWORKS\` | [实测] |
| typelib | `sldworks.tlb` 1,975,372 B；`swconst.tlb` 749,852 B | [实测] |
| 本地 API 文档 | 安装目录 `api\`：`sldworksapi.chm`(32 MB)、`sldworksapiprogguide.chm`(5.5 MB)、`swconst.chm`(6 MB，**枚举常量在这里**)、`sldworksapivb6.chm`、`obsoleteapi.chm` | [实测] |
| 模板 | `C:\ProgramData\SolidWorks\SOLIDWORKS 2024\templates\`：`gb_part.prtdot`、`gb_assembly.asmdot`、`gb_a0~a4.drwdot` | [实测] |
| Python | 3.14.5；pywin32 在 `C:\Users\zhuziheng\AppData\Roaming\Python\Python314\site-packages\win32com` | [实测] |
| 在线文档 | **help.solidworks.com 全部 403 Akamai Access Denied**（含 2024/english/api/sldworksapi 具体页）；Bing 也搜不到有效片段 | [实测] → 签名只能查本机 CHM/typelib |

> ⚠️ **绝对不要对用户已开的 SW 调 `ExitApp`**；本次全程只 attach、只建/关自己创建的文档。SW 是单实例应用，多个 agent 同时驱动必须串行。

---

## 2. 两种连接方式与实测结果

### 2.1 晚绑定（可用，推荐）

```python
import win32com.client as wc
sw = wc.Dispatch("SldWorks.Application")     # [实测] 成功
print(sw.RevisionNumber)                     # 属性，无括号 → '32.0.1'
print(sw.GetDocumentCount)                   # 属性，无括号 → int（写 () 会 TypeError）
sw.Visible = True
```

### 2.2 手工 gencache 类型库（顶层可用，文档对象仍无类型）

```python
import pythoncom, win32com.client as wc
GUID = "{83A33D31-27C5-11CE-BFD4-00400513BB57}"     # [实测] LIB=SldWorks, VER 32.0
pythoncom.LoadTypeLib(r"D:\sw\SOILDWORKS Crop\SOLIDWORKS\sldworks.tlb")
m  = wc.gencache.EnsureModule(GUID, 0, 32, 0)       # [实测] 成功，生成 gen_py 模块
sw = m.SldWorks()                                   # typed app wrapper
print(sw.RevisionNumber())                          # ⚠️ typed wrapper 上是“方法”，要括号
print(sw.GetDocumentCount(), sw.GetDocuments())     # 无文档时 GetDocuments() → None
```
- 生成物：`C:\Users\<user>\AppData\Local\Temp\gen_py\3.14\83A33D31-27C5-11CE-BFD4-00400513BB57x0x32x0.py`（100,962 行；**不含枚举常量**——`swDocumentTypes_e` 等全部 MISSING，枚举值查 `api\swconst.chm` 或硬编码）。
- 但 `NewDocument` 返回的文档是 **`win32com.client.CDispatch` 动态对象**，无法 `CastTo(raw,"ModelDoc2")`（[实测] `TypeError: This COM object can not automate the makepy process`，内层 `GetTypeInfo -2147352565 无效索引`）→ **typed wrapper 只能用于 ISldWorks 顶层**。

### 2.3 属性 vs 方法：实测对照表（照抄即可）

| 调用 | 正确写法 | 实测结果 |
|---|---|---|
| `sw.RevisionNumber` | 属性（无括号） | ✅ '32.0.1' |
| `sw.GetDocumentCount` | 属性（无括号） | ✅ int；`()` → `'int' object is not callable` |
| `sw.NewDocument(tpl, 0, 0, 0)` | 方法（括号） | ✅ 返回文档；冷启动 ~11.7s |
| `sw.CloseDoc(title)` | 方法（括号） | ✅ |
| `doc.GetTitle` | 属性（无括号） | ✅ '零件1'；`()` → `'str' object is not callable` |
| `doc.FirstFeature` | 属性（无括号） | ✅；`doc.FirstFeature()` → `com_error(-2147352573, '找不到成员。')` |
| `feat.GetTypeName2` | 属性（无括号） | ✅ 'RefPlane'；`()` → `'str' object is not callable` |
| `feat.GetNextFeature` / `feat.Name` | 属性（无括号） | ✅ |
| `doc.SketchManager` / `doc.FeatureManager` / `doc.Extension` | 属性（无括号） | [推断] 同上模式，未跑通 |
| `sm.InsertSketch(True)` / `sm.CreateCornerRectangle(...)` / `fm.FeatureExtrusion3(...)` | 方法（括号） | [推断] typelib 有签名，未实测成功 |
| `doc.SaveAs3(name, ver, opt)` | 方法（括号） | [推断] 未实测 |
| 顶层 typed `sw` 上的 `RevisionNumber()` / `GetDocumentCount()` / `GetDocuments()` / `CloseDoc()` | 方法（括号） | ✅，**与动态对象相反** |

> **调试建议**：不确定时先 `print(type(x))`。返回 `str/int/CDispatch` 大概率是属性值/对象；但 `CDispatch` 既可能是对象也可能是"属性返回的对象"，**不要再对属性做 `callable()` 判断后调用**——这就是我踩的 `找不到成员` 坑。

---

## 3. 从 typelib 取到的真实签名（[typelib]，参数以 CHM 说明为准）

```text
ISldWorks.NewDocument(TemplateName, PaperSize, Width, Height)
ISldWorks.GetDocuments()                       # 无文档时返回 None
ISldWorks.CloseDoc(Name)                       # Name 用 doc.GetTitle 拿
ISldWorks.OpenDoc6(FileName, Type, Options, Configuration, ...)
ISldWorks.LoadFile4(FileName, ArgString, ImportData, Errors)
ISldWorks.CloseAllDocuments(IncludeUnsaved)
ISldWorks.GetExportFileData(FileType)          # 返回 IExportFileData，用于 SaveAs 静默导出
ISldWorks.SetUserPreferenceToggle(UserPreferenceValue, OnFlag)
ISldWorks.GetUserPreferenceStringValue(UserPreference)

IModelDoc2.SaveAs3(NewName, SaveAsVersion, Options)         # 3 参
IModelDoc2.SaveAs2(NewName, SaveAsVersion, SaveAsCopy, Silent)
IModelDocExtension.SaveAs3(Name, Version, Options, ExportData,
                           AdvancedSaveAsOptions, Errors, Warnings)   # 7 参
IModelDocExtension.SaveAs(Name, Version, Options, ExportData, Errors, Warnings)

ISketchManager.InsertSketch(UpdateEditRebuild)
IModelDoc2.InsertSketch()
ISketchManager.CreateCornerRectangle(X1,Y1,Z1,X2,Y2,Z2)      # 单位：米
ISketchManager.CreateCenterRectangle(...)
IModelDoc2.SelectByID2(Name, Type, X, Y, Z, Append, Mark, Callout, SelectOption)
IFeature.Select2(Append, Mark)
IFeatureManager.FeatureExtrusion3(Sd, Flip, Dir, T1, T2, D1, D2, Dchk1, Dchk2,
    Ddir1, Ddir2, Dang1, Dang2, OffsetReverse1, OffsetReverse2,
    TranslateSurface1, TranslateSurface2, Merge, UseFeatScope, UseAutoSelect,
    T0, StartOffset, FlipStartOffset)                        # 23 参
```
`FeatureExtrusion2` 与 `FeatureExtrusion3` 签名相同（后者 ID 更高）。常用值：`Sd=True, Flip=False, Dir=False, T1=0(Blind), T2=0, D1=深度(米), Merge=True, UseFeatScope=True, UseAutoSelect=True, T0=0`。

**枚举**（`swconst.chm`）：`swDocumentTypes_e`（part=1 等）、`swSaveAsVersion_e`、`swSaveAsOptions_e`、`swExportDataFileType_e`。gen_py 里查不到，脚本里**直接写字面量**最省事（例如 `NewDocument(tpl, 0, 0, 0)` 的 PaperSize/宽高传 0 表示用模板默认，已实测可行）。

---

## 4. 一版"最小可跑"骨架（属性无括号 / 方法括号，照这个规则写）

```python
# -*- coding: utf-8 -*-
import time, os, win32com.client as wc

sw = wc.Dispatch("SldWorks.Application")
TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2024\templates\gb_part.prtdot"

doc = sw.NewDocument(TPL, 0, 0, 0)      # 约 2~12s
try:
    title = doc.GetTitle               # 属性
    feat  = doc.FirstFeature           # 属性
    plane = None
    while feat is not None:
        if feat.GetTypeName2 == "RefPlane":   # 属性
            plane = feat; break
        feat = feat.GetNextFeature             # 属性

    # 未实测成功的建模段（按 CHM 示例翻译后逐行验证）：
    plane.Select2(False, 0)                    # 方法
    sm = doc.SketchManager                     # 属性
    sm.InsertSketch(True)
    sm.CreateCornerRectangle(0.0, 0.0, 0.0, 0.020, 0.010, 0.0)
    sm.InsertSketch(True)
    fm = doc.FeatureManager
    fm.FeatureExtrusion3(True, False, False, 0, 0, 0.005, 0.0,
        False, False, False, False, 0.0, 0.0, False, False, False, False,
        True, True, True, 0, 0.0, False)

    out = os.path.join(os.environ["TEMP"], "sw_auto_test"); os.makedirs(out, exist_ok=True)
    for fn in ("p.SLDPRT", "p.STEP", "p.STL"):
        doc.SaveAs3(os.path.join(out, fn), 0, 1)   # ver=0 当前版本, opt=1 推测 silent
finally:
    try: sw.CloseDoc(doc.GetTitle)
    except Exception: pass
```
- 跑前设 `$env:PYTHONIOENCODING='utf-8'`，否则中文标题乱码。
- 每步 try/except + 打印，别一口气写完再跑（本次 7 轮全因一个属性括号写法死在中途）。
- 导出 STEP/STL 优先试 `doc.Extension.SaveAs3(path, 0, 1, exportData, None, err, warn)`，`exportData = sw.GetExportFileData(type)`；扩展名必须对（`.STEP`/`.STL`），否则 SW 会给"文件类型不支持"。

---

## 5. 无人值守坑清单（都是真坑）

| # | 坑 | 现象/证据 | 对策 |
|---|---|---|---|
| 1 | 无官方 headless | SW 是 GUI 应用，COM 调用会开可见窗口 | 接受"有窗口"，用 `--` 后台桌面或用户已开实例；不要指望纯 headless |
| 2 | 依赖交互式桌面会话 | 计划任务/服务（session 0）里 COM 起不来 | 在**已登录用户会话**里跑（本机就是用户登录态） |
| 3 | 许可/激活弹窗 | 本机当前已激活（[实测] NewDocument 成功、无弹窗）；破解版重装/更新可能弹一次 | 首次人工确认激活；脚本超时设 >120s |
| 4 | ProgID 无 TypeInfo | `EnsureDispatch`/`CastTo` 全失败（-2147319765 / -2147352565） | 只用晚绑定 + 手工 gencache（若需要顶层类型） |
| 5 | 属性/方法括号混乱 | `'int'/'str' object is not callable`、`找不到成员` | 按 §2.3 对照表 + VBA 录制法则 |
| 6 | 冷启动慢 | 首次 `NewDocument` ~11.7s，后续 ~2.3s | 先 warm-up（打开一次空文档再关），超时给足 |
| 7 | 异常残留文档 | 崩溃/关闭失败会留"零件1"，下次 docs>0 | finally 必关；启动时清理 `title.startswith("零件")` 的文档 |
| 8 | 单实例 | 同时起两个 SW 会复用同一进程，互相抢文档 | 多 agent 串行 + 文件锁 |
| 9 | 弹窗阻塞 | 重建提示、字体缺失、引用丢失、恢复文件提示 | `SetUserPreferenceToggle` 关提示（枚举查 swconst.chm）；关键步骤前截图/日志 |
| 10 | 编码 | 中文标题/路径乱码 | `PYTHONIOENCODING=utf-8`；路径避开中文/空格更稳 |
| 11 | 32/64 位匹配 | pywin32 位数必须与 Python 一致 | 本机 3.14 64 位 + 64 位 pywin32（已 OK） |
| 12 | 线程模型 | 多线程调用 COM 需初始化 | `pythoncom.CoInitialize()` per thread；简单起见单线程 |

---

## 6. 替代方案对比（按"本项目该不该用"排序）

| 方案 | 能力 | 优点 | 缺点 | 结论 |
|---|---|---|---|---|
| **CadQuery（Python）** | 参数化实体建模 → STEP/STL/DXF | 无 GUI 依赖、AI 写代码天然、可版本控制、可 CI | 学习曲线；曲面/复杂圆角弱；渲染差 | ⭐ **外壳首选**：壳体/屏窗/电池仓/孔位参数化生成 STEP |
| **FreeCAD（Python/宏）** | 通用 CAD、可导入 STEP 修改 | 免费、可脚本、有 GUI 可人工调 | API 版本多变；性能一般 | 备选，用于 CadQuery 难表达的曲面 |
| **SW 手工 + VBA 宏** | 全 SW 能力 | 结果最准、可直接评审/装配/工程图 | 宏录制→Python 翻译有坑；无人值守难 | ⭐ **SW 侧推荐**：人做评审，宏做重复动作 |
| **Python COM 全自动** | 全 SW 能力 | 理论上可端到端 | 本次实测未跑通建模/导出；属性语义坑多 | 仅用于"打开/测量/导出/装配检查"这类简单操作 |
| SW 命令行 | 渲染/转换 | 无 | SW 无公开 headless 命令行文档；`sldworks.exe /?` 未验证 | 不考虑（未验证） |
| 现成 STL 转换工具 | 格式转换 | 简单 | 无参数化能力 | 不适用 |

**CadQuery 参考骨架**（可直接起步）：
```python
import cadquery as cq
W, H, D, R = 68, 38, 18, 3     # 外壳外形（mm，待实测屏/电池/编码器尺寸后定）
body = (cq.Workplane("XY").box(W, H, D)
        .edges("|Z").fillet(R))
body = body.faces(">Z").workplane().rect(52, 28).cutBlind(-1.5)   # 屏窗沉台
cq.exporters.export(body, "shell_v0.step")
cq.exporters.export(body, "shell_v0.stl")
```

---

## 7. "AI 驱动 SolidWorks 建模"的现实边界

- **AI 擅长的**：参数化脚本/宏生成、STEP/STL 批处理、装配体运动/干涉的自动化检查、BOM 与尺寸表整理、把"设计意图"变成 CadQuery 参数。
- **AI 不擅长的**：在 SW 里"看着屏幕逐步点选"（无 DOM/无稳定 UI 自动化）、复杂曲面/放样、草图约束的隐式求解、工程图标注美观度、渲染材质灯光。SW API 是**对象模型**，没有自然语言层——"让 AI 直接开 SW 画个壳"的可靠形态是 **AI 写脚本**，不是 AI 操作 GUI。
- **本项目现实路线**（建议写进 mech 计划）：
  1. **CadQuery 参数化**：外形/屏窗/按键孔/电池仓/喇叭腔/螺丝柱，参数集中在一个 dict（`W,H,D,screen_w,screen_h,batt_*`）；
  2. 导出 STEP/STL → SW **人工**导入做装配/干涉/渲染；PCB 的 STEP 由嘉立创 EDA 导出（`get3DFile('step')`）后一起进 SW；
  3. 参数改动 = 改 dict 重跑脚本（秒级），SW 只做最终评审与出图；
  4. 只有"装配干涉检查/截图"这类简单动作才用 Python COM，且按 §2.3 规则写。

---

## 8. 下一步验证清单（mech-sw 可直接接）

1. [ ] 用 §4 骨架跑通"草图→拉伸→`SaveAs3` 出 `.SLDPRT`"，每步打印返回值（目标：拿到 first 成功证据）。
2. [ ] 导出 STEP（`doc.Extension.SaveAs3` + `GetExportFileData`）和 STL，验证文件能被 FreeCAD/在线查看器正常打开。
3. [ ] 测 `sw.RunMacro2(FileName, ModuleName, ProcedureName, Options, Errors)` 是否存在（CHM 里搜 `RunMacro2`），存在则"宏路线"成立。
4. [ ] 用 CadQuery 生成 v0 外壳 STEP，导入 SW 与 PCB STEP 做装配（验证 §7 路线）。
5. [ ] 记录 SW 的 autosave/恢复提示行为（崩溃后是否弹恢复窗阻塞后续自动化）。
6. [ ] 若走 Python COM，给 mech 建 `sw_com.py` 薄封装：`attach()/new_part()/extrude()/save_as()`，内部遵守括号法则，供 agent 复用。

---

## 9. 参考链接

**本机（唯一可靠）**
- `D:\sw\SOILDWORKS Crop\SOLIDWORKS\api\sldworksapi.chm`（API 参考，32 MB）
- 同目录 `sldworksapiprogguide.chm`（用法指南）、`swconst.chm`（枚举）、`sldworksapivb6.chm`
- `D:\sw\SOILDWORKS Crop\SOLIDWORKS\sldworks.tlb`（GUID `{83A33D31-27C5-11CE-BFD4-00400513BB57}`，VER 32.0）
- 模板：`C:\ProgramData\SolidWorks\SOLIDWORKS 2024\templates\gb_part.prtdot`

**在线（注意 403）**
- SolidWorks API Help（本机访问 403）：<https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISldWorks_members.html>
- CadQuery 文档：<https://cadquery.readthedocs.io/>
- FreeCAD Python 脚本：<https://wiki.freecad.org/Python_scripting_tutorial>
- pywin32 COM：<https://github.com/mhammond/pywin32>
