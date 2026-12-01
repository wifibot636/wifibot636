# -*- coding: utf-8 -*-
"""v2e5 预览：3.2/4.4/6/8/12m 五帧近场尺寸证据"""
import importlib.util

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
spec = importlib.util.spec_from_file_location('prev', P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

out = r'E:\6_harness\car-edc\f4-preview\race_preview_near_'
common = dict(scale=2, track_w=1.0, hill_off=54, cloud_off=96,
              lap=1, lap_ms=38200, best_ms=37500, lap_dist=980.0)
for d, tag in ((3.2, '3p2'), (4.4, '4p4'), (6.0, '6'), (8.0, '8'), (12.0, '12')):
    m.render(120.0, 40.0, [{'dist': d, 'lane': 0.02, 'kind': 0}],
             out + tag + '.png', **common)
    print('near', d)
