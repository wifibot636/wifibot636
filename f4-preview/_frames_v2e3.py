# -*- coding: utf-8 -*-
"""v2e3 验收帧：接近 / 让道 / 超越 + 近场 5m/10m 尺寸证据（复用 _sim_race_preview.py）"""
import importlib.util, os

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
spec = importlib.util.spec_from_file_location('prev', P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

out = r'E:\6_harness\car-edc\f4-preview\race_preview'

def car(d, lane, kind=0):
    return {'dist': d, 'lane': lane, 'kind': kind}

# 接近：玩家 40m/s，AI 22m 中道（相对接近 ~11m/s）
m.render(120.0, 40.0, [car(22, 0.06), car(45, -0.58, 1), car(70, 0.58)],
         out + '_near_approach.png', scale=2, track_w=1.0, hill_off=54, cloud_off=96)
# 让道：AI 14m 正在向右让（lane_tgt 外移），左道有车
m.render(120.0, 40.0, [car(14.5, 0.42), car(42, -0.58), car(66, 0.06, 1)],
         out + '_near_yield.png', scale=2, track_w=1.0, hill_off=58, cloud_off=96)
# 超越：玩家在右道，AI 卡车 4.6m 左侧，前方还有车
m.render(120.0, 40.0, [car(4.6, -0.58, 1), car(13, 0.52), car(32, 0.06)],
         out + '_near_pass.png', scale=2, track_w=1.0, hill_off=62, cloud_off=96, car_x=0.35)
# 近场尺寸证据：5m / 10m 单车
m.render(120.0, 30.0, [car(5.0, 0.06)], out + '_near_5m.png', scale=2, track_w=1.0)
m.render(120.0, 30.0, [car(10.0, 0.06)], out + '_near_10m.png', scale=2, track_w=1.0)
print('v2e3 frames written')
