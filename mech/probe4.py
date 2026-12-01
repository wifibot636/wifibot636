"""probe4: isolate the FeatureExtrusion2 failure and find a working STL export path.

Pure ASCII.  Attaches to the running SolidWorks instance (single-instance COM
server), creates a fresh part, tries several sketch/extrude call patterns and
several STL export call patterns, and logs every result to probe/probe4.log.
"""
import os
import sys
import time
import traceback
import threading

import pythoncom
import win32com.client
import win32gui
import win32process

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(HERE, "probe")
os.makedirs(PROBE, exist_ok=True)
LOG = os.path.join(PROBE, "probe4.log")

_t0 = time.time()
_lock = threading.Lock()


def log(msg):
    line = "[%7.2fs] %s" % (time.time() - _t0, msg)
    with _lock:
        print(line, flush=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def reset_log():
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("probe4 log\n")


def win_titles():
    """Visible top-level window titles that belong to SLDWORKS.exe."""
    try:
        import subprocess
        out = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq SLDWORKS.exe", "/FO", "CSV", "/NH"],
            capture_output=True, text=True, timeout=20).stdout
        pids = set()
        for line in out.splitlines():
            parts = [p.strip('"') for p in line.split('","')]
            if len(parts) >= 2 and parts[1].isdigit():
                pids.add(int(parts[1]))
    except Exception:
        pids = set()
    titles = []

    def cb(hwnd, _):
        try:
            if not win32gui.IsWindowVisible(hwnd):
                return
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            if pids and pid not in pids:
                return
            t = win32gui.GetWindowText(hwnd)
            if t:
                titles.append(t)
        except Exception:
            pass

    win32gui.EnumWindows(cb, None)
    return titles


def snap(tag):
    try:
        t = win_titles()
    except Exception as e:
        t = ["<titles failed: %s>" % e]
    if t:
        log("  windows after %s: %r" % (tag, t))
    else:
        log("  windows after %s: (none visible)")


def nothing():
    return win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)


def try_call(tag, fn, *a, **kw):
    t = time.time()
    try:
        r = fn(*a, **kw)
        log("  OK   %-46s -> %r  (%.2fs)" % (tag, r, time.time() - t))
        return r
    except Exception as e:
        log("  FAIL %-46s -> %s: %s (%.2fs)" % (tag, type(e).__name__, e, time.time() - t))
        return None


def fsz(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return -1


def main():
    reset_log()
    log("probe4 start, python %s" % sys.version.split()[0])

    app = None
    for prog in ("SldWorks.Application", "SldWorks.Application.32"):
        try:
            t = time.time()
            app = win32com.client.Dispatch(prog)
            log("attached via %s in %.2fs" % (prog, time.time() - t))
            break
        except Exception as e:
            log("Dispatch(%s) failed: %s" % (prog, e))
    if app is None:
        log("NO SW INSTANCE; abort")
        return 2

    try:
        app.Visible = True
    except Exception as e:
        log("Visible failed: %s" % e)

    log("RevisionNumber=%r" % (lambda: app.RevisionNumber)() if False else "")
    try:
        log("RevisionNumber=%r" % app.RevisionNumber)
    except Exception as e:
        log("RevisionNumber failed: %s" % e)

    # clean slate
    try:
        app.CloseAllDocuments(True)
        log("CloseAllDocuments done")
    except Exception as e:
        log("CloseAllDocuments failed: %s" % e)
    snap("close-all")

    tpl = None
    try:
        tpl = app.GetUserPreferenceStringValue(8)
    except Exception as e:
        log("GetUserPreferenceStringValue(8) failed: %s" % e)
    log("template(8) = %r" % tpl)
    if not tpl or not os.path.isfile(tpl):
        cand = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot"
        log("fallback template %r exists=%s" % (cand, os.path.isfile(cand)))
        tpl = cand if os.path.isfile(cand) else tpl

    model = try_call("NewDocument(tpl)", app.NewDocument, tpl, 0, 0, 0)
    if model is None:
        log("no model; abort")
        return 3
    time.sleep(1.0)
    snap("new-doc")
    try:
        log("doc title=%r path=%r type=%r" % (model.GetTitle, model.GetPathName, model.GetType))
    except Exception as e:
        log("doc prop read failed: %s" % e)
    try:
        log("baseline FeatureCount=%r" % model.GetFeatureCount)
    except Exception as e:
        log("baseline FeatureCount failed: %s" % e)

    # --- select front plane ------------------------------------------------
    sel = try_call(
        "SelectByID2(front plane)",
        model.Extension.SelectByID2,
        "\u524d\u89c6\u57fa\u51c6\u9762",  # front plane, escaped to keep file ASCII
        "PLANE", 0.0, 0.0, 0.0, False, 0, nothing(), 0)
    snap("select-plane")
    try:
        log("selection count=%r" % model.SelectionManager.GetSelectedObjectCount)
    except Exception as e:
        log("selection count failed: %s" % e)

    # --- open sketch and draw a rectangle ---------------------------------
    try_call("InsertSketch(open)", model.SketchManager.InsertSketch, True)
    snap("insert-sketch")
    sk = None
    try:
        sk = model.SketchManager.ActiveSketch
        log("ActiveSketch=%r" % sk)
    except Exception as e:
        log("ActiveSketch read failed: %s" % e)
    try:
        log("GetActiveSketch2=%r" % model.GetActiveSketch2)
    except Exception as e:
        log("GetActiveSketch2 failed: %s" % e)
    r = try_call("CreateCenterRectangle", model.SketchManager.CreateCenterRectangle,
                 0.0, 0.0, 0.0, 0.05, 0.03, 0.0)
    log("  rect object type=%r len=%r" % (type(r).__name__ if r is not None else None,
                                          len(r) if r is not None else None))
    try:
        log("sketch line count=%r arcs=%r regions=%r" % (
            sk.GetLineCount, sk.GetArcCount, sk.GetSketchRegionCount))
    except Exception as e:
        log("sketch counts failed: %s" % e)
    try:
        log("sketch segment count=%r" % len(sk.GetSketchSegments))
    except Exception as e:
        log("GetSketchSegments failed: %s" % e)

    # --- extrusion variants -------------------------------------------------
    def extrude(tag, close_first):
        if close_first:
            try_call(tag + "/InsertSketch(close)", model.SketchManager.InsertSketch, True)
        fc0 = None
        try:
            fc0 = model.GetFeatureCount
        except Exception:
            pass
        args = (False, False, False, 0, 0, 0.02, 0.0, False, False, False, False,
                0.0, 0.0, False, False, False, False, True, False, False, 0, 0.0, False)
        res = try_call(tag, model.FeatureManager.FeatureExtrusion2, *args)
        snap(tag)
        fc1 = None
        try:
            fc1 = model.GetFeatureCount
        except Exception:
            pass
        log("  featureCount %r -> %r (res=%r)" % (fc0, fc1, res))
        return res, fc1

    res, fc = extrude("Extrusion2(23 args, sketch open)", False)
    if res is None:
        try_call("InsertSketch(close) retry", model.SketchManager.InsertSketch, True)
        res, fc = extrude("Extrusion2(23 args, closed, no reopen)", False)

    if res is None:
        # try the plain FeatureExtrusion (20 args, older API)
        args20 = (False, False, False, 0, 0, 0.02, 0.0, False, False, False, False,
                  0.0, 0.0, False, False, False, False, True, False, False)
        try_call("FeatureExtrusion(20 args)", model.FeatureManager.FeatureExtrusion, *args20)
        snap("extrusion-20")
        try:
            log("featureCount after 20-arg=%r" % model.GetFeatureCount)
        except Exception as e:
            log("fc failed: %s" % e)

    # --- export variants ----------------------------------------------------
    out = os.path.join(PROBE, "probe4_box")
    stl = out + ".STL"
    step = out + ".STEP"
    prt = out + ".SLDPRT"
    for p in (stl, step, prt):
        if os.path.exists(p):
            os.remove(p)

    try_call("SaveAs3(SLDPRT)", model.SaveAs3, prt, 0, 1)
    log("  prt size=%d" % fsz(prt))
    try_call("SaveAs3(STEP)", model.SaveAs3, step, 0, 1)
    log("  step size=%d" % fsz(step))
    try_call("SaveAs3(STL)", model.SaveAs3, stl, 0, 1)
    log("  stl size=%d" % fsz(stl))
    if fsz(stl) <= 0:
        if os.path.exists(stl):
            os.remove(stl)
        try_call("SaveAs2(STL)", model.SaveAs2, stl, 0, 1, False)
        log("  stl size=%d" % fsz(stl))
    if fsz(stl) <= 0:
        if os.path.exists(stl):
            os.remove(stl)
        ed = try_call("GetExportFileData(1)", app.GetExportFileData, 1)
        if ed is not None:
            try_call("Extension.SaveAs(STL, edata, None,None)",
                     model.Extension.SaveAs, stl, 0, 1, ed, None, None)
            log("  stl size=%d" % fsz(stl))
        if fsz(stl) <= 0:
            if os.path.exists(stl):
                os.remove(stl)
            e1 = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            e2 = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            try_call("Extension.SaveAs(STL, None, bref, bref)",
                     model.Extension.SaveAs, stl, 0, 1, nothing(), e1, e2)
            log("  stl size=%d errors=%r warnings=%r" % (fsz(stl), e1.value, e2.value))

    bmp = os.path.join(PROBE, "probe4_box.bmp")
    try_call("SaveBMP", model.SaveBMP, bmp, 800, 600)
    log("  bmp size=%d" % fsz(bmp))

    snap("end")
    log("DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
