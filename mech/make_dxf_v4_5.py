# -*- coding: utf-8 -*-
"""make_dxf_v4_4.py - R12 ASCII DXF of the v4.4 screen-bay layout (case frame, mm)."""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "exports", "_draft_v4_5")
os.makedirs(OUT, exist_ok=True)

W, H = 60.0, 40.0
CX, CY = 30.0, 27.25
WIN_W, WIN_H, WIN_R = 34.6, 18.6, 1.0
PAN_W, PAN_H = 36.28, 19.36
CAR_W, CAR_H = 36.6, 19.7
CAR_Z0, CAR_Z1 = 18.2, 19.10
FOAM_Z0, FOAM_Z1 = 19.10, 19.40
CO_W, CO_H = 33.0, 16.0
SLOT = (46.5, 22.4, 48.2, 32.4)
TABS = [(8.0, 34.0, 12.4, 37.0), (47.6, 34.0, 52.0, 37.0)]
POSTS = [(10.2, 35.5, 2.3), (49.8, 35.5, 2.3)]
SCREW_R = 1.1
CONN = (49.9, 22.4, 56.4, 31.9)


def rrect_pts(cx, cy, w, h, r, seg=12):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    pts = []
    for ox, oy, a0 in ((x1 - r, y1 - r, 0.0), (x0 + r, y1 - r, 90.0),
                       (x0 + r, y0 + r, 180.0), (x1 - r, y0 + r, 270.0)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90.0 * k / seg)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return pts


class Dxf:
    def __init__(self):
        self.e = []

    def poly(self, pts, layer="OUTLINE"):
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            self.e.append("0\nLINE\n8\n%s\n10\n%.4f\n20\n%.4f\n" % (layer, a[0], a[1])
                          + "11\n%.4f\n21\n%.4f\n" % (b[0], b[1]))

    def rect(self, x0, y0, x1, y1, layer="REF"):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer)

    def circle(self, cx, cy, r, layer="HOLES"):
        self.e.append("0\nCIRCLE\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n%.4f\n" % (layer, cx, cy, r))

    def text(self, x, y, s, h=1.2, layer="TEXT"):
        self.e.append("0\nTEXT\n8\n%s\n10\n%.4f\n20\n%.4f\n40\n%.3f\n1\n%s\n" % (layer, x, y, h, s))

    def save(self, path):
        head = ("0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n9\n$INSUNITS\n70\n4\n"
                "0\nENDSEC\n0\nSECTION\n2\nENTITIES\n")
        tail = "0\nENDSEC\n0\nEOF\n"
        with open(path, "w", encoding="ascii", newline="\r\n") as f:
            f.write(head + "".join(self.e) + tail)


def main():
    d = Dxf()
    d.poly(rrect_pts(W / 2, H / 2, W, H, 3.0, 20), "OUTLINE")
    d.poly(rrect_pts(CX, CY, WIN_W, WIN_H, WIN_R), "WINDOW")
    d.poly(rrect_pts(CX, CY, CAR_W, CAR_H, 1.2), "CARRIER")
    d.poly(rrect_pts(CX, CY, CO_W, CO_H, 1.2), "CARRIER_OPEN")
    d.poly(rrect_pts(CX, CY, PAN_W, PAN_H, 1.2, 16), "PANEL")
    d.poly(rrect_pts(CX, CY, WIN_W + 3.0, WIN_H + 3.0, 1.0), "FOAM_GROOVE")
    d.rect(*SLOT, layer="FPC_SLOT")
    for t in TABS:
        d.rect(*t, layer="CARRIER_TAB")
    for (x, y, r) in POSTS:
        d.circle(x, y, r, "POSTS")
        d.circle(x, y, SCREW_R, "SCREWS")
    d.rect(*CONN, layer="CONNECTOR")
    d.text(3.0, -3.0, "car-edc v4.4 screen bay (case frame, mm), draft - not for production", 1.6, "TEXT")
    d.text(3.0, -5.2, "window 34.6x18.6 R1 / panel 36.28x19.36 / carrier 36.6x19.7 x0.9 / 0.3 foam ring 19.10-19.40 / slot 1.7x10", 1.2, "TEXT")
    out = os.path.join(OUT, "draft_v4_5_screen_bay_1to1.dxf")
    d.save(out)
    print("DXF:", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
