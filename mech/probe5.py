"""probe5: find the FeatureExtrusion2 argument combo that actually builds a solid,
then test STL export on a real body.

Pure ASCII source.  Logs to probe/probe5.log.
"""
import os
import sys
import time
import traceback

import pythoncom
import win32com.client

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(HERE, "probe")
os.makedirs(PROBE, exist_ok=True)
LOG = os.path.join(PROBE, "probe5.log")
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


def main():
    open(LOG, "w", encoding="utf-8").write("probe5 log\n")
    app = win32com.client.Dispatch("SldWorks.Application")
    app.Visible = True
    try:
        app.CloseAllDocuments(True)
    except Exception as e:
        log("CloseAllDocuments: %s" % e)
    tpl = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot"
    model = app.NewDocument(tpl, 0, 0, 0)
    log("new doc ok")

    FRONT = "\u524d\u89c6\u57fa\u51c6\u9762"

    def start_rect_sketch():
        model.ClearSelection2(True)
        ok = model.Extension.SelectByID2(FRONT, "PLANE", 0.0, 0.0, 0.0, False, 0, nothing(), 0)
        if not ok:
            log("  select front plane FAILED")
            return False
        model.SketchManager.InsertSketch(True)
        r = model.SketchManager.CreateCenterRectangle(0.0, 0.0, 0.0, 0.05, 0.03, 0.0)
        sk = model.SketchManager.ActiveSketch
        log("  sketch segments=%r lines=%r regions=%r" % (len(r or ()), sk.GetLineCount,
                                                          sk.GetSketchRegionCount))
        return True

    def feature_count():
        try:
            return model.GetFeatureCount
        except Exception:
            return None

    def try_extrude(tag, args):
        fc0 = feature_count()
        t = time.time()
        try:
            res = model.FeatureManager.FeatureExtrusion2(*args)
            err = None
        except Exception as e:
            res, err = None, "%s: %s" % (type(e).__name__, e)
        fc1 = feature_count()
        log("  %-40s res=%r fc %r->%r err=%r (%.2fs)" % (tag, res, fc0, fc1, err,
                                                         time.time() - t))
        return res, fc1

    # base arg order from tlb:
    # Sd, Flip, Dir, T1, T2, D1, D2, Dchk1, Dchk2, Ddir1, Ddir2, Dang1, Dang2,
    # OffsetReverse1, OffsetReverse2, TranslateSurface1, TranslateSurface2,
    # Merge, UseFeatScope, UseAutoSelect, T0, StartOffset, FlipStartOffset
    def mk(sd=True, t1=0, t2=0, d1=0.02, d2=0.0, merge=True, scope=False, autosel=False,
           t0=0, startoff=0.0, flipstart=False, flip=False):
        return (sd, flip, False, t1, t2, d1, d2, False, False, False, False,
                0.0, 0.0, False, False, False, False, merge, scope, autosel,
                t0, startoff, flipstart)

    start_rect_sketch()
    ok = False
    for tag, args in [
        ("A sd=True merge=True", mk()),
        ("B sd=True scope/autosel=True", mk(scope=True, autosel=True)),
        ("C sd=True t1=0 t2=1", mk(t1=0, t2=1)),
        ("D sd=True d2 unset startoff", mk()),
    ]:
        res, fc1 = try_extrude(tag, args)
        if res is not None or (fc1 is not None and fc1 > 19):
            ok = True
            log("  *** extrusion succeeded with %s ***" % tag)
            break

    if not ok:
        # close the sketch, select it in the tree via SelectByID2 by name, retry
        try:
            model.SketchManager.InsertSketch(True)
        except Exception as e:
            log("close sketch: %s" % e)
        FEATNAME = "\u56fe\u83491"  # Sketch1 in the Chinese template feature tree
        ok2 = model.Extension.SelectByID2(FEATNAME, "SKETCH", 0.0, 0.0, 0.0, False, 0,
                                          nothing(), 0)
        log("  select sketch feature %r -> %r" % (FEATNAME, ok2))
        res, fc1 = try_extrude("E selected sketch", mk())
        if res is not None or (fc1 is not None and fc1 > 19):
            ok = True
            log("  *** extrusion succeeded via selected sketch ***")

    log("extrusion ok=%s" % ok)
    if ok:
        try:
            feat = model.FeatureByPositionReverse(0)
            log("last feature=%r type=%r" % (feat.Name, feat.GetTypeName2))
        except Exception as e:
            log("feature read: %s" % e)
        try:
            model.EditRebuild3()
        except Exception as e:
            log("rebuild: %s" % e)

        out = os.path.join(PROBE, "probe5_box")
        stl, step, prt = out + ".STL", out + ".STEP", out + ".SLDPRT"
        for p in (stl, step, prt):
            if os.path.exists(p):
                os.remove(p)
        try:
            r = model.SaveAs3(prt, 0, 1)
            log("SaveAs3(SLDPRT)=%r size=%d" % (r, fsz(prt)))
        except Exception as e:
            log("SaveAs3 SLDPRT err: %s" % e)
        try:
            r = model.SaveAs3(step, 0, 1)
            log("SaveAs3(STEP)=%r size=%d" % (r, fsz(step)))
        except Exception as e:
            log("SaveAs3 STEP err: %s" % e)
        for opts in (1, 2, 0):
            try:
                r = model.SaveAs3(stl, 0, opts)
                log("SaveAs3(STL,opt=%d)=%r size=%d" % (opts, r, fsz(stl)))
            except Exception as e:
                log("SaveAs3 STL opt=%d err: %s" % (opts, e))
            if fsz(stl) > 0:
                break
        if fsz(stl) <= 0:
            ed = app.GetExportFileData(1)
            try:
                log("export data obj=%r" % ed)
            except Exception:
                pass
            e1 = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            e2 = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            try:
                r = model.Extension.SaveAs(stl, 0, 1, ed, e1, e2)
                log("Ext.SaveAs(edata)=%r size=%d errors=%r warn=%r"
                    % (r, fsz(stl), e1.value, e2.value))
            except Exception as e:
                log("Ext.SaveAs(edata) err: %s" % e)
        if fsz(stl) <= 0:
            e1 = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            e2 = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            try:
                r = model.Extension.SaveAs(stl, 0, 1, nothing(), e1, e2)
                log("Ext.SaveAs(Nothing)=%r size=%d errors=%r warn=%r"
                    % (r, fsz(stl), e1.value, e2.value))
            except Exception as e:
                log("Ext.SaveAs(Nothing) err: %s" % e)
        # tessellate as an extra probe
        try:
            bmp = os.path.join(PROBE, "probe5_box.bmp")
            model.SaveBMP(bmp, 800, 600)
            log("bmp size=%d" % fsz(bmp))
        except Exception as e:
            log("SaveBMP err: %s" % e)
    log("DONE")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        log("UNCAUGHT:\n" + traceback.format_exc())
        sys.exit(1)
