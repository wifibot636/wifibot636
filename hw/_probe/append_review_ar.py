import io
p = r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\_pcb-layout-review.md"
add = """

## 布线尝试记录（2026-11-30，rev5 暂停）
- `startAutoRouting` 在可见会话里报「自动布线作业启动失败（引擎拒绝或画布未就绪）」，即使先 openDocument+activate+waitForDocumentReady 仍失败（原因待查：可能与零间距规则/画布状态有关）。
- 改用阻塞 `autoRouting({layers:[1,2], cornerStyle:45°, optimization:COMPLETION})`：**在把 Safe Spacing 全量恢复为 0.2mm 后引擎开始工作**（此前把间距改 0/0.05 时引擎 instant fail，duration=0）；本次跑约 9 分钟，生成了部分走线（882 段 / 110 过孔，GND 10mil 等），但 CLI invoke 560s 超时、结果未取回，且规则回退后出现 3 条 Board-Outline 与 4 条 Slot 类报错。
- 处理：`pcb_Document.clearRouting()` 清空全部走线/过孔并 save，恢复到 **clean rev5 置位态**（DRC 仅剩未布线连接错误），等待 rev6 屏幕改版后再布线。
- 结论（供 rev6 布线用）：①布线前必须把规则恢复为正常值（0.2mm 等），不能带 0 间距例外跑 autoroute；②用 `startAutoRouting` 作业模型 + 轮询 `getAutoJobStatus(jobId)`，不要用阻塞 `autoRouting`（CLI 会超时丢结果）；③长任务分网络分批跑。
"""
io.open(p, "a", encoding="utf-8").write(add)
print("ok")