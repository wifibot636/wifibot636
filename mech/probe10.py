"""probe10: isolate sketch/extrude behaviour per fresh document.
Pure ASCII."""
import math
import os
import time
import traceback

import pythoncom
import win32com.client

import meshutil

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "probe", "probe10.log")
TPL = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot"
FRONT = "\u524d\u89c6\u57fa\u51c6\u9762"
_t0 = time.time()


def log(m):
    line = "[%6.2fs] %s" % (time.time() - _t0, m)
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


def ngon(cx, cy, r, n, phase=0.0):
    return [(cx + r * math.cos(phase + 2 * math.pi * i / n),
             cy + r * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)]


def main():
    open(LOG, "w", encoding="utf-8").write("probe10\n")
    app = win32com.client.Dispatch("SldWorks.Application")
    app.Visible = True

    def new_doc():
        try:
            app.CloseAllDocuments(True)
        except Exception:
            pass
        m = app.NewDocument(TPL, 0, 0, 0)
        time.sleep(0.3)
        return m

    def run(tag, contours, depth=3.0, start=0.0, export=None):
        model = new_doc()
        sm = model.SketchManager
        model.ClearSelection2(True)
        ok = model.Extension.SelectByID2(FRONT, "PLANE", 0.0, 0.0, 0.0, False, 0,
                                         nothing(), 0)
        sm.InsertSketch(True)
        nlines = 0
        for pts in contours:
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                r = sm.CreateLine(x1 * 1e-3, y1 * 1e-3, 0.0,
                                  x2 * 1e-3, y2 * 1e-3, 0.0)
                if r is not None:
                    nlines += 1
        sk = sm.ActiveSketch
        info = "sketch=%r" % (sk,)
        if sk is not None:
            info += " lines=%r arcs=%r regions=%r" % (sk.GetLineCount, sk.GetArcCount,
                                                      sk.GetSketchRegionCount)
        log("  %s: sel=%r drawn=%d/%d %s" % (tag, ok, nlines,
                                             sum(len(c) for c in contours), info))
        res = model.FeatureManager.FeatureExtrusion2(
            True, False, False, 0, 0, depth * 1e-3, 0.0, False, False, False, False,
            0.0, 0.0, False, False, False, False, True, False, False,
            3, start * 1e-3, False)
        log("    extrude=%r fc=%r" % (res, model.GetFeatureCount))
        if export and res is not None:
            p = os.path.join(HERE, "probe", "probe10_%s.STL" % export)
            if os.path.exists(p):
                os.remove(p)
            model.SaveAs3(p, 0, 1)
            if os.path.exists(p):
                tris = meshutil.read_stl(p)
                lo, hi = meshutil.bbox(tris)
                log("    STL bbox x[%.2f..%.2f] y[%.2f..%.2f] z[%.2f..%.2f] vol=%.1f"
                    % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2],
                       meshutil.volume(tris)))
        return model

    try:
        log("== A: 20-gon ==")
        run("20gon", [ngon(0, 0, 20, 20)])

        log("== B: 36-gon ==")
        run("36gon", [ngon(0, 0, 20, 36)])

        log("== C: rounded rect 36pts (polyline) ==")
        run("rr36", [rr_pts(0, 0, 60, 40, 3, seg=8)])

        log("== D: ring: rr 60x40 R3 + rr 57x37 R2 ==")
        run("ring", [rr_pts(0, 0, 60, 40, 3, seg=8), rr_pts(0, 0, 57, 37, 2, seg=8)],
            start=1.2, export="ring")

        log("== E: plate with 3 circles ==")
        model = new_doc()
        sm = model.SketchManager
        model.ClearSelection2(True)
        model.Extension.SelectByID2(FRONT, "PLANE", 0.0, 0.0, 0.0, False, 0, nothing(), 0)
        sm.InsertSketch(True)
        pts = rr_pts(0, 0, 60, 40, 3, seg=8)
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            sm.CreateLine(x1 * 1e-3, y1 * 1e-3, 0.0, x2 * 1e-3, y2 * 1e-3, 0.0)
        for cx, cy, d in ((-20, 10, 8.5), (0, 10, 8.5), (20, 10, 8.5)):
            sm.CreateCircle(cx * 1e-3, cy * 1e-3, 0.0,
                            (cx + d / 2) * 1e-3, cy * 1e-3, 0.0)
        sk = sm.ActiveSketch
        log("  plate: lines=%r arcs=%r regions=%r" % (sk.GetLineCount, sk.GetArcCount,
                                                      sk.GetSketchRegionCount))
        res = model.FeatureManager.FeatureExtrusion2(
            True, False, False, 0, 0, 3e-3, 0.0, False, False, False, False,
            0.0, 0.0, False, False, False, False, True, False, False, 3, 0.0, False)
        log("  plate extrude=%r fc=%r" % (res, model.GetFeatureCount))
        if res is not None:
            p = os.path.join(HERE, "probe", "probe10_plate.STL")
            if os.path.exists(p):
                os.remove(p)
            model.SaveAs3(p, 0, 1)
            if os.path.exists(p):
                tris = meshutil.read_stl(p)
                lo, hi = meshutil.bbox(tris)
                log("  plate STL bbox x[%.2f..%.2f] y[%.2f..%.2f] z[%.2f..%.2f] vol=%.1f"
                    % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], meshutil.volume(tris)))
        log("DONE")
    except Exception:
        log("EXC\n" + traceback.format_exc())


if __name__ == "__main__":
    main()
