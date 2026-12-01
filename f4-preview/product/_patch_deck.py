# -*- coding: utf-8 -*-
p = r"E:\6_harness\car-edc\f4-preview\product\render_open_deck_pedal.py"
s = open(p, encoding="utf-8").read()
s = s.replace("def deck(d, x0, y0, sc, pedal=True, keys=None, w_mm=53.5, h_mm=15.5, label=True):",
              "def deck(d, x0, y0, sc, pedal=True, keys=None, w_mm=53.5, h_mm=15.5, label=True, pedal_cx=47.5):")
s = s.replace("        pedal_top(d, x0 + int(47.5 * sc), y0 + int(ky * sc), sc)",
              "        pedal_top(d, x0 + int(pedal_cx * sc), y0 + int(ky * sc), sc)")
s = s.replace("    deck(d, dx, dy, S, pedal=True, w_mm=53.5, h_mm=15.5)",
              "    deck(d, dx, dy, S, pedal=True, w_mm=53.5, h_mm=15.5, pedal_cx=46.5)")
s = s.replace("    deck(d, x0 + 20, y0 + 72, sc, pedal=True, keys=[7.5, 17.5, 27.5, 37.5], w_mm=50, h_mm=13.5)",
              "    deck(d, x0 + 20, y0 + 72, sc, pedal=True, keys=[6.5, 15.5, 24.5, 33.5], w_mm=50, h_mm=13.5, pedal_cx=44.0)")
s = s.replace('    d.text((x0 + 24, y0 + 72 + int(13.5 * sc) + 4), "转向左 / 刹车 / 转向右 / 点火 + 踏板"',
              '    d.text((x0 + 24, y0 + 72 + int(13.5 * sc) + 4), "转向左 / 刹车 / 转向右 / 点火 + 踏板"')
open(p, "w", encoding="utf-8").write(s)
print("patched")
