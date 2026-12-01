"""probe7: validate the primitives needed for the v0.3 shell build.

 1) polyline rounded-rect RING (outer + inner closed contours) extruded with
    start-condition offset (T0=3 + StartOffset) -- geometry checked by volume;
 2) cutting a side-wall opening from the RIGHT plane through everything
    (T1=1, T2=1 -- through all both directions) and the sketch(x,y)->model(y,z)
    mapping, inferred with inside_point tests;
 3) a ring of 4 screw bosses as a second island in one feature (does it merge?).
Pure ASCII.  Results: probe/probe7.log
"""
import math
import os
import sys
import time
import traceback

import pythoncom
import win32com.client

import meshutil

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(HERE, "probe")
os.makedirs(PROBE, exist_ok=True)
LOG = os.path.join(PROBE, "probe7.log")
_t0 = time.time()
TPL = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot"
FRONT = "\u524d\u89c6\u57fa\u51c6\u9762"
TOP = "\u4e0a\u89c6\u57fa\u51c6\u9762"
RIGHT = "\u53f3\u89c6\u57fa\u51c6\u9762"


def log(msg):
    line = "[%6.2fs] %s" % (time.time() - _t0, msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def nothing():
    return win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


def rounded_rect_pts(cx, cy, w, h, r, seg=10):
    """closed polyline (mm) approximating a rounded rect, CCW."""
    r = min(r, w / 2.0 - 0.01, h / 2.0 - 0.01)
    x0, y0, x1, y1 = cx - w / 2.0, cy - h / 2.0, cx + w / 2.0, cy + h / 2.0
    pts = []
    corners = [((x1 - r, y0 + r), -90.0, 0.0), ((x1 - r, y1 - r), 0.0, 90.0),
               ((x0 + r, y1 - r), 90.0, 180.0), ((x0 + r, y0 + r), 180.0, 270.0)]
    for (ccx, ccy), a0, a1 in corners:
        for i in range(seg + 1):
            a = math.radians(a0 + (a1 - a0) * i / seg)
            pts.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
    return pts


def main():
    open(LOG, "w", encoding="utf-8").write("probe7 log\n")
    app = win32com.client.Dispatch("SldWorks.Application")
    app.Visible = True
    try:
        app.CloseAllDocuments(True)
    except Exception:
        pass
    model = app.NewDocument(TPL, 0, 0, 0)
    time.sleep(0.2)

    def sketch_on(plane):
        model.ClearSelection2(True)
        ok = model.Extension.SelectByID2(plane, "PLANE", 0.0, 0.0, 0.0, False, 0,
                                         nothing(), 0)
        if not ok:
            log("  select plane %r FAILED" % plane)
            return False
        model.SketchManager.InsertSketch(True)
        return True

    def polyline(pts):
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            model.SketchManager.CreateLine(x1 * 1e-3, y1 * 1e-3, 0.0,
                                           x2 * 1e-3, y2 * 1e-3, 0.0)

    def circle(cx, cy, d):
        model.SketchManager.CreateCircle(cx * 1e-3, cy * 1e-3, 0.0,
                                         (cx + d / 2.0) * 1e-3, cy * 1e-3, 0.0)

    def extrude(depth, start=0.0, t0=3, merge=True):
        args = (True, False, False, 0, 0, depth * 1e-3, 0.0, False, False, False, False,
                0.0, 0.0, False, False, False, False, merge, False, False,
                t0, start * 1e-3, False)
        return model.FeatureManager.FeatureExtrusion2(*args)

    def cut_through(depth=0.020):
        args = (True, False, False, 1, 1, depth, 0.0, False, False, False, False,
                0.0, 0.0, False, False, False, False, False, False, False,
                False, False, False, 0, 0.0, False, False)
        return model.FeatureManager.FeatureCut4(*args)

    def stl(tag):
        path = os.path.join(PROBE, "probe7_%s.STL" % tag)
        if os.path.exists(path):
            os.remove(path)
        model.SaveAs3(path, 0, 1)
        if not os.path.exists(path):
            log("  stl %s missing" % tag)
            return None
        tris = meshutil.read_stl(path)
        lo, hi = meshutil.bbox(tris)
        vol = meshutil.volume(tris)
        wt = meshutil.watertight_stats(tris)
        ncomp = len(meshutil.components(tris))
        log("  %s bbox x[%.2f..%.2f] y[%.2f..%.2f] z[%.2f..%.2f] vol=%.1f ntri=%d "
            "wt=%s comps=%d" % (tag, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], vol,
                                len(tris), wt["watertight"], ncomp))
        return tris

    try:
        # ---- 1) ring extrude with start offset
        log("== 1) rounded-rect ring, extrude T0=3 start=1.2 depth=12.3 ==")
        sketch_on(FRONT)
        polyline(rounded_rect_pts(0, 0, 60, 40, 3))
        polyline(rounded_rect_pts(0, 0, 57, 37, 2))
        sk = model.SketchManager.ActiveSketch
        log("  sketch lines=%r regions=%r" % (sk.GetLineCount, sk.GetSketchRegionCount))
        res = extrude(12.3, start=1.2)
        log("  ring extrude res=%r fc=%r" % (res, model.GetFeatureCount))
        tris = stl("ring")

        # ---- 2) side-wall opening cut from the RIGHT plane
        log("== 2) right plane through-all-both cut ==")
        sketch_on(RIGHT)
        # rect 9 wide (sketch x) x 3.5 (sketch y) centred
        polyline([(-4.5, -1.75), (4.5, -1.75), (4.5, 1.75), (-4.5, 1.75)])
        res = cut_through()
        log("  cut res=%r fc=%r" % (res, model.GetFeatureCount))
        tris2 = stl("cut")
        if tris2 is not None:
            tests = []
            for y in (0.0, 5.0, -5.0):
                for z in (0.0, 5.0, 10.0):
                    p = (29.9, y, z)
                    tests.append((p, meshutil.inside_point(tris2, p)))
            for p, ins in tests:
                log("    inside x=29.9 y=%5.1f z=%5.1f -> %s" % (p[1], p[2], ins))
            for p in [(29.9, 0.0, 0.0), (-29.9, 0.0, 0.0)]:
                log("    inside %r -> %s" % (p, meshutil.inside_point(tris2, list(p))))
            vol_changed = None
            if tris is not None:
                vol_changed = meshutil.volume(tris2) - meshutil.volume(tris)
            log("  volume delta after cut = %r (expect about -9*3.5*3 = -94.5)"
                % vol_changed)

        # ---- 3) multi-island feature: 4 boss rings
        log("== 3) 4 boss rings in one sketch, extrude ==")
        sketch_on(FRONT)
        for bx, by in ((-24.5, -14.5), (24.5, -14.5), (-24.5, 14.5), (24.5, 14.5)):
            polyline(rounded_rect_pts(bx, by, 5.0, 5.0, 2.5, seg=12))
            circle(bx, by, 1.6)
        res = extrude(6.0, start=1.2)
        log("  bosses res=%r fc=%r" % (res, model.GetFeatureCount))
        log("  body count=%r" % (model.GetBodies2(0, False).Count if False else "n/a"))
        stl("bosses")
    except Exception:
        log("EXC\n" + traceback.format_exc())

    log("DONE")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        log("UNCAUGHT:\n" + traceback.format_exc())
        sys.exit(1)
