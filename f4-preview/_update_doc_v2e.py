# -*- coding: utf-8 -*-
import io

P = r'E:\6_harness\car-edc\docs\research-racing-ai-v3.md'
s = io.open(P, encoding='utf-8').read()

old5 = '> 现状代码：`E:\\6_harness\\car-edc\\f4_vcp_dash\\Src\\race_demo.c`（v2d，3,239 行）。本文所有"现状"结论都标了行号，可直接核对。'
new5 = ('> 现状代码：`E:\\6_harness\\car-edc\\f4_vcp_dash\\Src\\race_demo.c`'
        '（v2d 3,239 行 → v2e2 约 3,5xx 行）。**注意：§1 的行号/诊断基于 v2c/v2d 快照，'
        'v2e2 已修复其中多数问题，见 §1.0（2026-11-30 更新）**。')
assert s.count(old5) == 1, 'old5 count=%d' % s.count(old5)
s = s.replace(old5, new5)

anchor = '## 1. 现状诊断：到底哪里不自然（含行号）\n'
assert s.count(anchor) == 1
block = """
> **⚠️ 2026-11-30 更新（v2e2 落地，本节旧诊断作废）**：下面 1.1/1.2 的表格是 v2c 快照（3,140 行）的分析，其中"全局正弦曲率""lane 直接赋值瞬移""dist 伪相对模型 1.5~9m 循环""1/z 条纹"等**已被 v2d/v2e2 改掉**。请以本节 1.0 为准，旧表仅留作历史。

### 1.0 当前实现与实测结论（v2d + v2e2，2026-11-30）

**AI 车（v2e/v2e2）**
- 世界里程模型：`s_cars[i].world += speed*dt; dist = world - s_dist_m`；**前方 250~400m 生成、-40m 回收**，生成前检查同车道 ≥30m 空位（`race_cars_place()`）；不再有 1.5~9m 循环刷车。
- 可见距离 **100m**（`RACE_AI_CULL_M`），40m 起向 `P_FOG` 雾色混合（fade 0→235），因此远处车是"从雾里逐渐显形"，不会 45m 处凭空出现。
- 横向：`lane_tgt` + `lane_v` 速度/加速度限幅（VMAX 0.42、ACC 1.10），变道约 1.5~2.5s，不再一帧跳变；碰撞让位也走 `lane_tgt`。
- 速度：分车道基础带 内 28~38 / 中 22~30 / 外 18~24 m/s，弱橡皮筋 ±12%，卡车 ×0.88；<25m 接近打转向灯并择道，<10m 被挡 -4m/s²，跟车 9m。
- 车型：sedan / truck（宽 ×1.25、高 ×1.35、双联尾灯）；`race_cars_overlay` 用 `P_*` RGB565 常量做雾混。
- 遥测：1Hz 日志新增 `[RACE] ai rel=%d/%d/%d lane=%d/%d/%d kind=%u/%u/%u`（rel 单位 0.1m），可直接核对距离连续变化、变道 `lane` 每秒变化 ≤42。

**赛道（v2e2）**
- 曲率脚本 `curve_tab[2048]`（每米 int8，单位 0.01）：直道 80~160m，弯道 = 缓入 40m + 保持 80~120m + 缓出 40m，幅值 3 档 0.30/0.55/0.85，正负交替且反 S 之间必有直道 → 无突然紧 S。
- 逐行积分：`s_curve_off_tab[]` 按 1m 双重积分 ×0.023 px，行世界距离 `drow=(1/t-0.90)/0.60`，`center=160+off+抖动衰减-car_x*hw`；不再用"全局 sin 项"。
- 条纹：按世界距离取带——路肩 5m 周期、中央虚线 4m 周期 2m 划，近远都不闪。
- 路宽：`s_track_w` 0.92~1.06，每 250~500m 换目标、0.5/s 缓变。
- 抖动：振幅 ≤3px，按距离 `(1-t)²` 衰减，地平线不横移；山丘/云视差偏移低通后量化。

**仍待 v3（不在本轮范围）**：路面上下坡/山丘遮挡（需先挪 HUD）、路面纹理/接缝信息量、近场投影压缩（4m 处车只到屏幕 y≈80，近场偏"远"）、弯道标志链预告曲率。

**本轮验证**：RACE 构建 RAM 69576 B / ROM 71116 B，0 warning；dev EDC 默认构建保持 175995 B / sha16 `1DB1C3640F13AE06`；预览 `f4-preview/race_preview_ai_1/2/3.png`（同车 92→46→23m 连续接近 + 卡车/变道）、`race_preview_curve_left/right.png`（逐行曲率连续）；日志样例 `f4-preview/serial_log_v2e_sample.txt`。

"""
s = s.replace(anchor, anchor + block)
io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('doc updated, lines=', len(s.split('\n')))
