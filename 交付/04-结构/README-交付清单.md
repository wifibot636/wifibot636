# exports 交付清单（当前有效版：v3.3e，冻结）

> 生成时间：2026-11-30 14:52 · 维护：结构（mech）
> 规则：只有本清单列出的文件属于**正式交付**；`_draft_*` 目录内的文件均为草案，不用于评审/下单。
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

## 2. 草案（封存，不算交付）

- `_draft_v3_3fg\` —— v3.3f（J1 沉板垫台）与 v3.3g（J1 非沉板 USB-C 开口重切）的 STL / 模板（`draft_*`）。
- `_draft_v4_0\` —— v4.0 FPC 裸屏屏仓草案：1:1 顶视 PDF/DXF + iso/爆炸渲染（`draft_*`）。
- `..\probe\_draft\` —— 对应报告、组件、预览图。
- 恢复条件：屏幕实物 / FPC 引脚定义确认后，由 Lead 给三项输入再出 v4.1。

## 3. 历史归档

- `_superseded\` —— v0.2 / v0.3 / v3.x 早期版本的模板与 STL 归档，仅供追溯。
