# exports 交付清单（当前有效版：v3.3e，冻结）

> 维护：结构（mech） · 更新时间：2026-11-30 15:55
> 规则：只有 §1 列出的文件属于**正式交付**；`_draft_*` 目录内均为草案/候选，不用于下单。
> 所有交付仅用于评审，**不打印、不下单**。

## 1. v3.3e 正式交付（冻结）

| 文件 | 大小 | 内容 / 复核 |
|---|---|---|
| `case_v3_3e_back_shell.STL` | 451,384 B | 后壳 60.000×40.000×18.000 mm，9026 tris，11.571 cm³，watertight（open 0 / nonman 0） |
| `case_v3_3e_front_shell.STL` | 102,584 B | 前壳 60.000×40.000×4.000 mm，2050 tris，2.653 cm³，watertight |
| `case_v3_3e_slider_cap.STL` | 14,284 B | 电源滑块帽 3.0×5.0×2.5 mm，284 tris，0.031 cm³，watertight |
| `top_template_1to1_v3_3e.pdf` | 97,463 B | 1:1 A4 顶视模板（297.00×210.00 mm，机身 60×40），可打印比对 |
| `top_template_1to1_v3_3e.dxf` | 6,741 B | 同源 R12 ASCII 开孔/布局 DXF |
| `..\probe\build_v3_3e_report.json` | 42,891 B | version = v3.3e-msk12c02-opening-cut，点检查 0 失败，碰撞 0 违规 |

装配尺寸：60.000 × 40.000 × 22.000 mm。

## 2. 屏仓草案 / 候选（不算交付）

- `_draft_v4_0\` —— v4.0 FPC 裸屏屏仓草案（已作废，仅追溯）：1:1 顶视 PDF/DXF + iso/爆炸渲染。
- `_draft_v4_1\` —— v4.1 屏仓草案（已被 v4.2 取代）：PDF/DXF + 两张渲染。
- `_draft_v4_2\` —— v4.2 屏仓草案（审核未通过：面板过低 + FPC 走位）：STL / 模板 / 渲染 / FPC 放大图。
- `_draft_v4_3\` —— **v4.3 屏仓壳体候选（已冻结，仅评审）**：面板 19.40–20.96、屏下净高 1.40、
  窗框 20.96–22.0（1.04）、泡棉槽 0.5、加强带 0.8×1.0、FH20 让位槽 z18–21；
  含 A/B 前壳 STL、1:1 模板 PDF/DXF、iso/爆炸渲染、FPC 折法核算图。
  **FPC 方案待屏供应商确认**（预折 Z 折 / 短尾 10–12mm / 转接小板兜底）。
- `_draft_v3_3fg\` —— v3.3f（J1 沉板垫台）与 v3.3g（J1 非沉板 USB-C 开口重切）的 STL / 模板。
- `_draft_v4_4\` —— v4.4 屏仓草案（压框 1.2 厚；已被 v4.5 取代，仅追溯）：STL / 模板 / 渲染 / FPC 剖面。
- `_draft_v4_5\` —— **v4.5 屏仓候选（冻结，未打印、不转正式包）**：压框 0.9（z18.20–19.10）+
  0.3 压缩泡棉（19.10–19.40）；窗框背面 0.2 遮光让位；屏腔/压框外框 36.6×19.7；2×M2×3.0（盲孔
  19.4–21.9，0.1 顶皮，咬合 2.3；M2×2.5 为备选）。关键文件：
  - `_draft_v4_5\draft_carrier_v4_5.STL` —— 压框 44.0×19.7×0.9 mm，1844 tris，watertight（**打印验证件**）
  - `_draft_v4_5\draft_v4_5_screen_bay_1to1.pdf` —— 1:1 A4 模板（35,908 B，含压框/螺孔/开口/FPC 槽）
  - `_draft_v4_5\draft_v4_5_screen_bay_1to1.dxf` —— 同源 R12 DXF（28,253 B）
  - `_draft_v4_5\draft_v4_5_section_foam.png` —— 4:1 y-z 剖面 + z 层叠表（含 0.3 压缩泡棉/0.2 让位/FPC 折弯）
  - `_draft_v4_5\draft_case_v4_5_A_*_shell.STL` / `_B_front_shell.STL` —— 前/后壳（front A 6372 tris /
    front B 5568 tris / back 9026 tris，均 watertight）
  - `_draft_v4_5\draft_render_v4_5_iso.png` / `_explode.png` 爆炸示意
  - `..\probe\_draft\draft_build_v4_5_report.json` / `draft_build_v4_5_carrier_report.json`
  **定稿条件**：等 PCB 回来做 FIT 验证（屏/压框/泡棉/螺钉）；泡棉规格 0.5–0.6 mm 厚、压缩率 30–50%。
- `..\probe\_draft\` —— 上述草案对应的报告、组件与预览图。

## 3. 历史归档

- `_superseded\` —— v0.2 / v0.3 / v3.x 早期版本的模板与 STL 归档，仅供追溯。
