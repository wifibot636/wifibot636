# -*- coding: utf-8 -*-
import io
P = r'E:\6_harness\car-edc\f4-preview\_sim_race_preview.py'
s = io.open(P, encoding='utf-8').read()
old = "    ai_a = [{'dist': 13.0, 'lane': -0.32, 'kind': 0}, {'dist': 22.0, 'lane': 0.52, 'kind': 1}, {'dist': 36.0, 'lane': 0.06, 'kind': 0}]\n    ai_b = [{'dist': 7.0, 'lane': 0.24, 'kind': 0}, {'dist': 15.0, 'lane': -0.55, 'kind': 0}, {'dist': 28.0, 'lane': 0.58, 'kind': 1}]\n    ai_c = [{'dist': 3.4, 'lane': 0.16, 'kind': 1}, {'dist': 8.0, 'lane': -0.38, 'kind': 0}, {'dist': 16.0, 'lane': 0.55, 'kind': 0}]"
new = "    ai_a = [{'dist': 13.0, 'lane': -0.58, 'kind': 0}, {'dist': 22.0, 'lane': 0.58, 'kind': 1}, {'dist': 36.0, 'lane': 0.06, 'kind': 0}]\n    ai_b = [{'dist': 7.0, 'lane': 0.58, 'kind': 0}, {'dist': 15.0, 'lane': -0.60, 'kind': 0}, {'dist': 28.0, 'lane': 0.06, 'kind': 1}]\n    ai_c = [{'dist': 3.4, 'lane': 0.52, 'kind': 1}, {'dist': 8.0, 'lane': -0.58, 'kind': 0}, {'dist': 16.0, 'lane': 0.08, 'kind': 0}]"
assert s.count(old) == 1
s = s.replace(old, new)
io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('lanes separated')
