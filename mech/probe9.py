"""probe9: arcs direction, long polylines, ring extrude, right-plane through cut.
Pure ASCII."""
import math
import os
import time
import traceback

import pythoncom
import win32com.client

import meshutil

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "probe", "probe9.log")
TPL = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot"
FRONT = "\u524d\u89c6\u57fa\u51c6\u9762"
RIGHT = "\u53f3\u89c6\u57fa\u51c6\u9762"
_t0 = time.time()


def log(m):
    line = "[%5.2fs] %s" % (time.time() - _t0, m)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def nothing():
    return win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


def rr_pts(cx, cy, w, h, r, seg=8):
    r = min(r, w / 2.0 - 0.01, h / 2.0 - 0.01)
    x0, y0, x1, y1 = cx - w / 2.0, cy - h / 2.0, cx + w / 2.0, cy + h / 2.0
    pts = []
    for (ccx, ccy), a0, a1 in [((x1 - r, y0 + r), -90.0, 0.0),
                               ((x1 - r, y1 - r), 0.0, 90.0),
                               ((x0 + r, y1 - r), 90.0, 180.0),
                               ((x0 + r, y0 + r), 180.0, 270.0)]:
        for i in range(seg + 1):
            a = math.radians(a0 + (a1 - a0) * i / seg)
            pts.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
    return pts


def main():
    open(LOG, "w", encoding="utf-8").write("probe9\n")
    app = win32com.client.Dispatch("SldWorks.Application")
    app.Visible = True
    try:
        app.CloseAllDocuments(True)
    except Exception:
        pass
    model = app.NewDocument(TPL, 0, 0, 0)
    sm = model.SketchManager

    def sketch_on(plane):
        model.ClearSelection2(True)
        ok = model.Extension.SelectByID2(plane, "PLANE", 0.0, 0.0, 0.0, False, 0,
                                         nothing(), 0)
        sm.InsertSketch(True)
        return ok

    def line(p1, p2):
        return sm.CreateLine(p1[0] * 1e-3, p1[1] * 1e-3, 0.0,
                             p2[0] * 1e-3, p2[1] * 1e-3, 0.0)

    def poly(pts):
        n = len(pts)
        ok = 0
        for i in range(n):
            if line(pts[i], pts[(i + 1) % n]) is not None:
                ok += 1
        return ok

    def extrude(depth, start=0.0, merge=True):
        return model.FeatureManager.FeatureExtrusion2(
            True, False, False, 0, 0, depth * 1e-3, 0.0, False, False, False, False,
            0.0, 0.0, False, False, False, False, merge, False, False,
            3, start * 1e-3, False)

    def cut_all():
        return model.FeatureManager.FeatureCut4(
            True, False, False, 1, 1, 0.020, 0.0, False, False, False, False,
            0.0, 0.0, False, False, False, False, False, False, False,
            False, False, False, 0, 0.0, False, False)

    def stl(tag):
        p = os.path.join(HERE, "probe", "probe9_%s.STL" % tag)
        if os.path.exists(p):
            os.remove(p)
        model.SaveAs3(p, 0, 1)
        if not os.path.exists(p):
            log("  STL %s missing" % tag)
            return None
        tris = meshutil.read_stl(p)
        lo, hi = meshutil.bbox(tris)
        log("  %s bbox x[%.2f..%.2f] y[%.2f..%.2f] z[%.2f..%.2f] vol=%.1f comps=%d wt=%s"
            % (tag, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], meshutil.volume(tris),
               len(meshutil.components(tris)), meshutil.watertight_stats(tris)["watertight"]))
        return tris

    try:
        # E) rounded rect with arcs, direction -1
        log("== E arcs dir=-1 ==")
        sketch_on(FRONT)
        cx, cy, w, h, r = -20.0, -10.0, 24.0, 16.0, 3.0
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        line((x0 + r, y0), (x1 - r, y0))
        line((x1, y0 + r), (x1, y1 - r))
        line((x1 - r, y1), (x0 + r, y1))
        line((x0, y1 - r), (x0, y0 + r))
        for c, p1, p2 in [((x1 - r, y0 + r), (x1 - r, y0), (x1, y0 + r)),
                          ((x1 - r, y1 - r), (x1, y1 - r), (x1 - r, y1)),
                          ((x0 + r, y1 - r), (x0 + r, y1), (x0, y1 - r)),
                          ((x0 + r, y0 + r), (x0, y0 + r), (x0 + r, y0))]:
            sm.CreateArc(c[0] * 1e-3, c[1] * 1e-3, 0.0, p1[0] * 1e-3, p1[1] * 1e-3, 0.0,
                         p2[0] * 1e-3, p2[1] * 1e-3, 0.0, -1)
        sk = sm.ActiveSketch
        log("  lines=%r arcs=%r regions=%r" % (sk.GetLineCount, sk.GetArcCount,
                                              sk.GetSketchRegionCount))
        res = extrude(3.0)
        log("  extrude=%r fc=%r" % (res, model.GetFeatureCount))

        # F) long polyline rounded rect, negative coords
        log("== F polyline rr seg=8 ==")
        sketch_on(FRONT)
        n_ok = poly(rr_pts(20.0, 10.0, 24.0, 16.0, 3.0, seg=8))
        sk = sm.ActiveSketch
        log("  lines_ok=%d lines=%r regions=%r" % (n_ok, sk.GetLineCount,
                                                   sk.GetSketchRegionCount))
        res = extrude(3.0)
        log("  extrude=%r fc=%r" % (res, model.GetFeatureCount))

        # G) ring (two contours) polyline + start offset
        log("== G ring polyline start=2 depth=6 ==")
        sketch_on(FRONT)
        a = poly(rr_pts(0.0, 0.0, 40.0, 26.0, 2.0, seg=8))
        b = poly(rr_pts(0.0, 0.0, 36.0, 22.0, 2.0, seg=8))
        sk = sm.ActiveSketch
        log("  lines ok=%d/%d lines=%r regions=%r" % (a, b, sk.GetLineCount,
                                                      sk.GetSketchRegionCount))
        res = extrude(6.0, start=2.0)
        log("  extrude=%r fc=%r" % (res, model.GetFeatureCount))
        tri = stl("g")

        # H) right plane through all both cut into the ring walls
        log("== H right plane through-all-both cut ==")
        sketch_on(RIGHT)
        poly([(-4.5, -1.75), (4.5, -1.75), (4.5, 1.75), (-4.5, 1.75)])
        res = cut_all()
        log("  cut=%r fc=%r" % (res, model.GetFeatureCount))
        tri2 = stl("h")
        if tri2 is not None:
            for p in [(19.9, 0, 5), (-19.9, 0, 5), (19.9, 0, 10.5), (0, 12.9, 5),
                      (19.9, 0, 12.9), (19.9, 6, 3)]:
                log("    inside %r -> %s" % (p, meshutil.inside_point(tri2, list(p))))
            log("  vol delta = %.1f" % (meshutil.volume(tri2) - meshutil.volume(tri)))
        log("DONE")
    except Exception:
        log("EXC\n" + traceback.format_exc())


if __name__ == "__main__":
    main()
