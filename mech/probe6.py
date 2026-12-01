"""probe6: figure out how to extrude/cut from an OFFSET Z plane.

Two candidate techniques
  A) FeatureExtrusion2 with start-condition T0 + StartOffset (no extra plane)
  B) FeatureManager.InsertRefPlane(8, dist) -> sketch on it -> blind extrude

Both are measured by exporting an STL and reading its bbox (meshutil).
Pure ASCII.
"""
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
LOG = os.path.join(PROBE, "probe6.log")
_t0 = time.time()


def log(msg):
    line = "[%6.2fs] %s" % (time.time() - _t0, msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def nothing():
    return win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


def fsz(p):
    try:
        return os.path.getsize(p)
    except OSError:
        return -1


TPL = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot"
FRONT = "\u524d\u89c6\u57fa\u51c6\u9762"


def main():
    open(LOG, "w", encoding="utf-8").write("probe6 log\n")
    app = win32com.client.Dispatch("SldWorks.Application")
    app.Visible = True
    try:
        app.CloseAllDocuments(True)
    except Exception:
        pass

    def new_part():
        m = app.NewDocument(TPL, 0, 0, 0)
        time.sleep(0.2)
        return m

    def rect_sketch(model, cx, cy, w, h):
        model.ClearSelection2(True)
        ok = model.Extension.SelectByID2(FRONT, "PLANE", 0.0, 0.0, 0.0, False, 0,
                                         nothing(), 0)
        if not ok:
            return None
        model.SketchManager.InsertSketch(True)
        model.SketchManager.CreateCenterRectangle(cx, cy, 0.0, cx + w / 2.0, cy + h / 2.0, 0.0)
        return model.SketchManager.ActiveSketch

    def rect_sketch_on_plane(model, plane_name, cx, cy, w, h):
        model.ClearSelection2(True)
        ok = model.Extension.SelectByID2(plane_name, "PLANE", 0.0, 0.0, 0.0, False, 0,
                                         nothing(), 0)
        if not ok:
            log("    select plane %r FAILED" % plane_name)
            return None
        model.SketchManager.InsertSketch(True)
        model.SketchManager.CreateCenterRectangle(cx, cy, 0.0, cx + w / 2.0, cy + h / 2.0, 0.0)
        return model.SketchManager.ActiveSketch

    def extrude(model, depth, start_offset=0.0, t0=0, flip=False,
                sd=True, merge=True):
        args = (sd, flip, False, 0, 0, depth, 0.0, False, False, False, False,
                0.0, 0.0, False, False, False, False, merge, False, False,
                t0, start_offset, False)
        t = time.time()
        try:
            res = model.FeatureManager.FeatureExtrusion2(*args)
            err = None
        except Exception as e:
            res, err = None, "%s: %s" % (type(e).__name__, e)
        log("    extrude(depth=%.3f, t0=%d, off=%.3f) res=%r err=%r (%.2fs) fc=%r"
            % (depth, t0, start_offset, res, err, time.time() - t, model.GetFeatureCount))
        return res

    def export_stl_bbox(model, tag):
        out = os.path.join(PROBE, "probe6_%s.STL" % tag)
        if os.path.exists(out):
            os.remove(out)
        try:
            model.SaveAs3(out, 0, 1)
        except Exception as e:
            log("    SaveAs3 stl err %s" % e)
        sz = fsz(out)
        log("    stl size=%d" % sz)
        if sz <= 0:
            return None
        tris = meshutil.read_stl(out)
        lo, hi = meshutil.bbox(tris)
        log("    bbox x[%.3f..%.3f] y[%.3f..%.3f] z[%.3f..%.3f]"
            % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
        return (lo, hi)

    # ---------------- A: start condition offset ----------------
    log("== A: FeatureExtrusion2 start-condition offset ==")
    for t0 in (3, 4, 1):
        try:
            m = new_part()
            rect_sketch(m, 0.0, 0.0, 0.04, 0.02)
            extrude(m, 0.005, start_offset=0.005, t0=t0)
            bb = export_stl_bbox(m, "A_t0_%d" % t0)
            log("  A t0=%d -> %s" % (t0, "OK" if bb else "no solid"))
        except Exception as e:
            log("  A t0=%d EXC %s" % (t0, e))

    # ---------------- B: reference plane + blind extrude ----------------
    log("== B: InsertRefPlane offset + blind extrude ==")
    try:
        m = new_part()
        m.Extension.SelectByID2(FRONT, "PLANE", 0.0, 0.0, 0.0, False, 0, nothing(), 0)
        t = time.time()
        rp = m.FeatureManager.InsertRefPlane(8, 0.005, 0, 0, 0, 0)
        log("  InsertRefPlane -> %r (%.2fs)" % (rp, time.time() - t))
        name = None
        try:
            name = rp.Name
            log("  new plane name=%r" % name)
        except Exception as e:
            log("  plane name read err %s" % e)
        # the new plane is usually already selected; reselect by name
        sk = rect_sketch_on_plane(m, name, 0.0, 0.0, 0.04, 0.02) if name else None
        if sk is None:
            log("  could not sketch on new plane")
        else:
            extrude(m, 0.006)
            bb = export_stl_bbox(m, "B_plane")
            log("  B -> %s" % ("OK" if bb else "no solid"))
    except Exception as e:
        log("  B EXC %s\n%s" % (e, traceback.format_exc()))

    # ---------------- C: cut from an offset plane ----------------
    log("== C: cut blind from offset plane ==")
    try:
        m = new_part()
        rect_sketch(m, 0.0, 0.0, 0.04, 0.02)
        extrude(m, 0.016)                     # 16 mm tall block, z 0..16
        m.Extension.SelectByID2(FRONT, "PLANE", 0.0, 0.0, 0.0, False, 0, nothing(), 0)
        rp = m.FeatureManager.InsertRefPlane(8, 0.010, 0, 0, 0, 0)
        name = rp.Name
        log("  plane %r" % name)
        m.ClearSelection2(True)
        m.Extension.SelectByID2(name, "PLANE", 0.0, 0.0, 0.0, False, 0, nothing(), 0)
        m.SketchManager.InsertSketch(True)
        m.SketchManager.CreateCenterRectangle(0.0, 0.0, 0.0, 0.008, 0.004, 0.0)
        cutargs = (True, False, False, 1, 0, 0.003, 0.0, False, False, False, False,
                   0.0, 0.0, False, False, False, False, False, False, False,
                   False, False, False, 0, 0.0, False, False)
        try:
            res = m.FeatureManager.FeatureCut4(*cutargs)
            log("  FeatureCut4 res=%r fc=%r" % (res, m.GetFeatureCount))
        except Exception as e:
            log("  FeatureCut4 EXC %s" % e)
        bb = export_stl_bbox(m, "C_cut")
        if bb:
            vol = meshutil.volume(meshutil.read_stl(os.path.join(PROBE, "probe6_C_cut.STL")))
            log("  volume=%.2f mm3 (expect 6400-192=6208)" % vol)
    except Exception as e:
        log("  C EXC %s\n%s" % (e, traceback.format_exc()))

    log("DONE")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        log("UNCAUGHT:\n" + traceback.format_exc())
        sys.exit(1)
