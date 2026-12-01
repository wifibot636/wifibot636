"""probe8: why did the polyline sketch fail?  Check CreateLine return values,
line counts, region counts for a plain rectangle drawn with CreateLine.
Pure ASCII."""
import math
import os
import time
import traceback

import pythoncom
import win32com.client

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "probe", "probe8.log")
TPL = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot"
FRONT = "\u524d\u89c6\u57fa\u51c6\u9762"


def log(m):
    line = "[%5.2fs] %s" % (time.time() - _t0, m)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def nothing():
    return win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


_t0 = time.time()


def main():
    open(LOG, "w", encoding="utf-8").write("probe8\n")
    app = win32com.client.Dispatch("SldWorks.Application")
    app.Visible = True
    try:
        app.CloseAllDocuments(True)
    except Exception:
        pass
    model = app.NewDocument(TPL, 0, 0, 0)
    time.sleep(0.2)
    sm = model.SketchManager

    def sketch_on(plane):
        model.ClearSelection2(True)
        ok = model.Extension.SelectByID2(plane, "PLANE", 0.0, 0.0, 0.0, False, 0,
                                         nothing(), 0)
        log("  select %r -> %r" % (plane, ok))
        sm.InsertSketch(True)

    def try_extrude(tag, depth, start=0.0):
        args = (True, False, False, 0, 0, depth * 1e-3, 0.0, False, False, False, False,
                0.0, 0.0, False, False, False, False, True, False, False,
                3, start * 1e-3, False)
        res = model.FeatureManager.FeatureExtrusion2(*args)
        fc = model.GetFeatureCount
        sk = model.SketchManager.ActiveSketch
        log("  %s: extrude=%r fc=%r activesk=%r" % (tag, res, fc, sk))
        return res

    # A) a plain rectangle 4 lines via CreateLine
    log("== A plain rectangle via CreateLine ==")
    sketch_on(FRONT)
    pts = [(-10.0, -5.0), (10.0, -5.0), (10.0, 5.0), (-10.0, 5.0)]
    rets = []
    for i in range(4):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % 4]
        r = sm.CreateLine(x1 * 1e-3, y1 * 1e-3, 0.0, x2 * 1e-3, y2 * 1e-3, 0.0)
        rets.append(r is not None)
    sk = sm.ActiveSketch
    log("  created=%r lines=%r regions=%r" % (rets, sk.GetLineCount, sk.GetSketchRegionCount))
    try_extrude("rect4", 3.0, start=0.0)

    # B) same rectangle via CreateCenterRectangle for comparison
    log("== B centered rectangle ==")
    sketch_on(FRONT)
    sm.CreateCenterRectangle(-0.020, -0.008, 0.0, 0.020, 0.008, 0.0)
    sk = sm.ActiveSketch
    log("  lines=%r regions=%r" % (sk.GetLineCount, sk.GetSketchRegionCount))
    try_extrude("centerrect", 3.0, start=0.0)

    # C) 12-segment polygon (no negative coords) via CreateLine
    log("== C 12-gon via CreateLine, positive coords ==")
    sketch_on(FRONT)
    n = 12
    cp = [(20.0 + 6.0 * math.cos(2 * math.pi * i / n),
           1.0 + 6.0 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    rets = []
    for i in range(n):
        x1, y1 = cp[i]
        x2, y2 = cp[(i + 1) % n]
        rets.append(sm.CreateLine(x1 * 1e-3, y1 * 1e-3, 0.0, x2 * 1e-3, y2 * 1e-3, 0.0) is not None)
    sk = sm.ActiveSketch
    log("  created=%r lines=%r regions=%r" % (rets, sk.GetLineCount, sk.GetSketchRegionCount))
    try_extrude("12gon", 3.0, start=0.0)

    # D) rounded rect: arcs + lines, standard textbook order
    log("== D rounded rect with CreateArc ==")
    sketch_on(FRONT)
    cx, cy, w, h, r = -20.0, -10.0, 24.0, 16.0, 3.0
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    seg = dict()
    seg["l_bottom"] = sm.CreateLine((x0 + r) * 1e-3, y0 * 1e-3, 0, (x1 - r) * 1e-3, y0 * 1e-3, 0)
    seg["l_right"] = sm.CreateLine(x1 * 1e-3, (y0 + r) * 1e-3, 0, x1 * 1e-3, (y1 - r) * 1e-3, 0)
    seg["l_top"] = sm.CreateLine((x1 - r) * 1e-3, y1 * 1e-3, 0, (x0 + r) * 1e-3, y1 * 1e-3, 0)
    seg["l_left"] = sm.CreateLine(x0 * 1e-3, (y1 - r) * 1e-3, 0, x0 * 1e-3, (y0 + r) * 1e-3, 0)
    # arcs: (center, start, end)
    arcs = [
        ("a_br", (x1 - r, y0 + r), (x1 - r, y0), (x1, y0 + r)),
        ("a_tr", (x1 - r, y1 - r), (x1, y1 - r), (x1 - r, y1)),
        ("a_tl", (x0 + r, y1 - r), (x0 + r, y1), (x0, y1 - r)),
        ("a_bl", (x0 + r, y0 + r), (x0, y0 + r), (x0 + r, y0)),
    ]
    for name, c, p1, p2 in arcs:
        for direction in (1, -1):
            try:
                a = sm.CreateArc(c[0] * 1e-3, c[1] * 1e-3, 0.0,
                                 p1[0] * 1e-3, p1[1] * 1e-3, 0.0,
                                 p2[0] * 1e-3, p2[1] * 1e-3, 0.0, direction)
            except Exception as e:
                a = "EXC %s" % e
            if a is not None and a != "None":
                log("  arc %s dir=%d ok" % (name, direction))
                break
        else:
            log("  arc %s FAILED both directions" % name)
    sk = sm.ActiveSketch
    log("  lines=%r arcs=%r regions=%r" % (sk.GetLineCount, sk.GetArcCount,
                                          sk.GetSketchRegionCount))
    try_extrude("roundrect", 4.0, start=0.0)
    log("DONE")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log("UNCAUGHT\n" + traceback.format_exc())
