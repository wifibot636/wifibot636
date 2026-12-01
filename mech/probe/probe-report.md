# SolidWorks 2024 COM 自动化验证报告（task-2 探针部分）

> 结论（一句话）：**SW 2024 的 COM（晚绑定 pywin32）在本机可用**，建文档 / 草图 / 拉伸 / 切除 / 保存 SLDPRT / 导出 STEP / 导出 STL / SaveBMP 截图全链路都已实测通过；唯一未解决的是「圆角矩形折线轮廓拉伸静默失败」，见第 5 节。许可证/激活窗口未出现。

- 日期：2026-11-25 晚
- 环境：Windows + Python 3.14.5 + pywin32；SOLIDWORKS Premium 2024 SP0.1（`ProductVersion 32.0.1.0004`）
- 可执行文件：`D:\sw\SOILDWORKS Crop\SOLIDWORKS\SLDWORKS.exe`
- 注册表 ProgID：`SldWorks.Application`、`SldWorks.Application.32`（CLSID `{afbec3b2-b1a6-4908-b608-d97d2aab5498}`，另有 `SldWorks.Simulation`）
- 零件模板：`C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot`（GB 模板，基准面名是**中文**：前视基准面 / 上视基准面 / 右视基准面）

## 1. 可用性证据

| 项 | 结果 |
|---|---|
| `win32com.client.Dispatch("SldWorks.Application")` | 成功。冷启动 5.36s（同进程二次调用 0.01–0.05s） |
| `app.RevisionNumber` | `'32.0.1'` |
| 许可证/激活/试用弹窗 | **无**。窗口监视线程 90s 内 0 个关键词命中（license / activation / 试用 / 无法 / 警告） |
| `app.Visible = True` 后主窗口 | 出现，标题 `SOLIDWORKS Premium 2024 SP0.1 - [零件N]` |
| `app.NewDocument(tpl,0,0,0)` | 成功（返回对象在晚绑定下显示为 `<COMObject <unknown>>`，属正常） |
| 基准面选取 `Extension.SelectByID2("前视基准面","PLANE",0,0,0,False,0,Nothing,0)` | True（中文名可直接用，无需英文） |
| 草图 `SketchManager.InsertSketch(True)` + `CreateCenterRectangle` / `CreateLine` / `CreateCircle` | 成功，`GetLineCount/GetSketchRegionCount` 可自检 |
| 拉伸 `FeatureManager.FeatureExtrusion2(...)` 23 参 | 成功（`fc` 19→20，`last feature='凸台-拉伸1' type='Extrusion'`） |
| 切除 `FeatureManager.FeatureCut4(...)` **27 参** | 成功（fc 20→23，见 probe6） |
| `model.SaveAs3(path, 0, 1)` SLDPRT | 成功，66652 B |
| `model.SaveAs3("*.STEP", 0, 1)` | 成功，15766 B（文件头 `ISO-10303-21; ... STEP AP203`） |
| `model.SaveAs3("*.STL", 0, 1)` | 成功，684 B（有实体时；无实体时 0 字节） |
| `model.SaveBMP(path, 800, 600)` | 成功，1440054 B（24 位 BMP，可后续转 PNG） |

耗时参考：建文档 ~1.2s，单个草图（36 段线）~9–10s（含 SW 求解），单次拉伸 ~1s，STEP 导出 ~0.3s，STL 导出 ~0.5s，SaveBMP ~0.5s。

## 2. 晚绑定（pywin32）专属坑（全部实测踩过）

1. **属性 vs 方法**：这些是**属性**（不能加括号，加了报 `TypeError: 'int' object is not callable` / `'str' object is not callable`）：
   `IModelDoc2.GetFeatureCount`、`GetTitle`、`GetPathName`、`GetType`、`GetActiveSketch2`、`SelectionManager.GetSelectedObjectCount`。
   这些是**方法**（必须加括号）：`EditRebuild3()`、`SaveAs3(...)`、`SaveBMP(...)`、`ClearSelection2(True)`、`ShowNamedView2(...)`、`ViewZoomtofit2()`。
2. **`SelectByID2` / `Extension.SaveAs` 的 Callout/ExportData 参数**不能传 Python `None`（报 `0x80020005 类型不匹配`），必须传 `win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)`。
3. **`model.FirstFeature()` 不可用**：报 `0x80020003 找不到成员`。取特征用 `FeatureByPositionReverse(1)` 或直接数 `GetFeatureCount`。
4. **`FeatureExtrusion2` 的第 1 个参数 `Sd` 必须传 `True`**：传 `False` 时**静默失败**——返回 `None`、`GetFeatureCount` 不变、无异常无弹窗（probe4 的坑，浪费了一轮）。
5. **`FeatureCut4` 是 27 个参数**，按老资料传 23 个会报 `0x8002000F 参数数目错误`。签名见第 3 节。
6. `GetUserPreferenceStringValue(8)`（模板路径）返回 GBK 乱码，直接用固定路径兜底。

## 3. 精确签名（用 sldworks.tlb 标定，不是猜的）

`mech\tlb_dump.py` 用 `pythoncom.LoadTypeLib(r"D:\sw\SOILDWORKS Crop\SOLIDWORKS\sldworks.tlb")`（1003 个类型）导出；PyFUNCDESC 的 `args` 元组长度 = 参数个数，`ti.GetNames(memid)` 给参数名。以后遇到"参数数目错误"都可用它一查即知。

```
FeatureExtrusion2(Sd,Flip,Dir,T1,T2,D1,D2,Dchk1,Dchk2,Ddir1,Ddir2,Dang1,Dang2,
                  OffsetReverse1,OffsetReverse2,TranslateSurface1,TranslateSurface2,
                  Merge,UseFeatScope,UseAutoSelect,T0,StartOffset,FlipStartOffset)   # 23 参
FeatureExtrusion3(...)   # 同 23 参
FeatureCut4(Sd,Flip,Dir,T1,T2,D1,D2,Dchk1,Dchk2,Ddir1,Ddir2,Dang1,Dang2,
            OffsetReverse1,OffsetReverse2,TranslateSurface1,TranslateSurface2,NormalCut,
            UseFeatScope,UseAutoSelect,AssemblyFeatureScope,AutoSelectComponents,
            PropagateFeatureToParts,T0,StartOffset,FlipStartOffset,OptimizeGeometry)   # 27 参
InsertRefPlane(FirstConstraint,FirstConstraintAngleOrDistance,
               SecondConstraint,SecondConstraintAngleOrDistance,
               ThirdConstraint,ThirdConstraintAngleOrDistance)                        # 6 参
ISketchManager::InsertSketch(UpdateEditRebuild)  /  CreateLine(x1,y1,z1,x2,y2,z2)
ISketchManager::CreateCircle(XC,YC,ZC,Xp,Yp,Zp)  /  CreateArc(XC,YC,ZC,x1,y1,z1,x2,y2,z2,Direction) # 10 参
ISketchManager::CreateCenterRectangle(x1,y1,z1,x2,y2,z2)   /  Create3PointArc(9 参)
ISketch::GetLineCount() / GetArcCount() / GetSketchRegionCount()   # 无参，诊断轮廓是否成形
IModelDoc2::SaveAs(NewName) / SaveAs2(4 参) / SaveAs3(NewName,SaveAsVersion,Options)
IModelDoc2::SaveBMP(FileNameIn,WidthIn,HeightIn) / ShowNamedView2(VName,ViewId) / ViewZoomtofit2()
IModelDocExtension::SelectByID2(Name,Type,X,Y,Z,Append,Mark,Callout,SelectOption)
IModelDocExtension::SaveAs(Name,Version,Options,ExportData,Errors,Warnings)   # 6 参
ISldWorks::GetExportFileData(FileType)
```

单位：**SW API 一律用米**（mm × 1e-3），STL/STEP 导出按 mm。

## 4. 已跑通的建模模式（可复用）

1. **分层 Z 拉伸**：所有草图都画在「前视基准面」（XY 平面，Z 为拉伸方向），用 `T0=3 + StartOffset` 从任意 Z 高度开始拉伸（实测 start=5mm、depth=5mm → 实体 z[5..10] ✓），不需要建偏移基准面。`T0=4` 是另一种起始语义（z[0..5]），`T0=1` 无效。
2. **侧壁开孔**：草图放「右视基准面」→ `FeatureCut4` 用 `T1=1, T2=1`（through all both）切穿两侧，不依赖方向参数。
3. **环/管**：同一草图里画外轮廓 + 内轮廓两个闭合环，拉伸即成环形（螺柱、喇叭座、卡边都用这个做法，免去做切深方向判断）。
4. **偏移基准面**（备选）：`InsertRefPlane(8, 距离mm*1e-3, 0,0,0,0)` 在选中基准面上建面，再在该面草图+盲拉伸，实测也可用（多一个特征）。

## 5. 未解决（当前唯一卡点）

- **圆角矩形折线轮廓拉伸静默失败**：把 R3 圆角矩形离散成 36 段直线后用 `CreateLine` 逐段画（`GetLineCount=36`、`GetSketchRegionCount=1`，看起来正常），`FeatureExtrusion2` 仍返回 `None`、`fc` 不变；换成**正 36 边形**（同为 36 段，半径 20）则拉伸成功。圆角弧度用 `CreateArc` 画（direction=+1/−1 都试过，`GetArcCount=4`、`regions=1`）同样拉伸失败。普通矩形（4 段）、12 边形均正常。
- 影响：真实外壳的前盖/后壳外轮廓是 R3 圆角矩形，这一条不解决就只能用「无圆角的直角外形」或换路线出 STL。
- 下一步候选：① 检查圆角处相邻线段是否被 SW 自动加了关系/重合导致轮廓退化（可试 `SketchManager.InsertSketch(False)` 前先关捕捉、或用 `CreateCornerRectangle`+`SketchFillet`）；② 用 `CreateCenterRectangle` 拼矩形再倒角；③ 放弃 SW 出 STL，用纯 Python（numpy/shapely）直接生成水密 STL，SW 只保留 STEP 能力（`case_v01` 形态）。

## 6. 产物索引（`car-edc\mech\`）

| 文件 | 内容 |
|---|---|
| `sw_probe.py` | 第一版探针（Dispatch / 版本 / 建文档 / 方块 / 保存 / 导出 / BMP / 弹窗监视，带 150s 看门狗） |
| `probe2.py` … `probe10.py` | 逐步探针；日志在 `probe\probe*.log` |
| `tlb_dump.py` | 类型库签名标定工具 |
| `probe\probe5_box.*` | 验证成功的方块：SLDPRT 66652B / STEP 15766B / STL 684B / BMP |
| `probe\probe6_*.STL` | 起始条件偏移与切除验证网格 |
| `probe\windows.log` | 弹窗关键词监视记录（0 命中） |
| `probe\probe-result.json`、`probe*-result.json` | 各轮结构化结果 |

## 7. 给后续接手的建议

- 继续走 SW：先攻第 5 节的圆角轮廓；其次是给每个特征加自检（`GetFeatureCount` 前后、STL `volume/watertight_stats`），SW 静默失败太多，不验证等于白做。
- 走纯 Python：`mech\meshutil.py` 已有 numpy 的 STL 读写/体积/水密/连通分量/点在体内判定，可作为验收器；生成侧需要自己写「带孔多边形 → 三角化」。
- 无论哪条路，**打印件验收只看 STL**：水密、体积、外形包围盒（60×40×18）、孔位能对上 1:1 模板。
