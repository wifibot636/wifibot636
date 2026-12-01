# -*- coding: utf-8 -*-
"""v2e4 预览：超车横幅 4 帧（滑入/停留/滑出/被超红）"""
import importlib.util

P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
spec = importlib.util.spec_from_file_location('prev', P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

out = r'E:\6_harness\car-edc\f4-preview\race_preview'
cars = [{'dist': 22.0, 'lane': 0.06, 'kind': 0},
        {'dist': 45.0, 'lane': -0.58, 'kind': 1},
        {'dist': 70.0, 'lane': 0.58, 'kind': 0}]
common = dict(scale=2, track_w=1.0, hill_off=54, cloud_off=96,
              lap=1, lap_ms=38200, best_ms=37500, lap_dist=980.0)


def go(name, **kw):
    m.render(120.0, 40.0, cars, out + name, **dict(common, **kw))


go('_banner_in.png', pos=2, banner_kind=1, banner_pos=2, banner_el=80)
go('_banner_hold.png', pos=2, banner_kind=1, banner_pos=2, banner_el=600)
go('_banner_out.png', pos=2, banner_kind=1, banner_pos=2, banner_el=1180)
go('_banner_passed.png', pos=4, banner_kind=2, banner_pos=4, banner_el=600)
print('v2e4 banner frames written')
