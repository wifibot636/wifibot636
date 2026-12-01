# 空板导出（仅演示导出通路，不是有效制造文件）

本目录的 Gerber / 贴片坐标 / PCB BOM / PCB PDF 是在 **headless CLI 会话**里导出的。
headless 下 `pcb_Document.importChanges()` 虽然返回 true，但 `pcb_PrimitiveComponent.getAll()` 始终为 0，
`pcb_Document.save()` 也不写盘，因此这些文件基于 **空白 PCB1**，**不能用于打样/贴片**。

有效的 PCB 交付物在上一级目录：
- `car-edc-hw-v1_board_outline.dxf`（自绘板框 55×35 R3 + 4×Ø2.2 孔）
- `car-edc-hw-v1_layout-v0.3.csv`（77 器件布局坐标，Top/Bottom/旋转）
- `car-edc-hw-v1_pcb-layout-v0.3.png`（布局预览）

真实 Gerber/贴片文件需要在 GUI 会话中导入变更并导出，步骤见 `..\CHANGELOG-v0.3.md` §PCB。
