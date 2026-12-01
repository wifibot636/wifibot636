# -*- coding: utf-8 -*-
"""SW COM capability probe #3 - targeted at the calls build_case needs.

Questions answered here:
  Q1  SelectByID2 for the default planes: Chinese template names vs English?
  Q2  FeatureExtrusion2: which way is +Z, and does Merge/completion work?
  Q3  FeatureExtrusion2 with start condition offset (T0) -> free-floating layer?
  Q4  FeatureCut4 through-all from the Front plane (Z direction) -> hole?
  Q5  FeatureCut4 blind from Right plane (X direction) -> side wall hole?
  Q6  FeatureCut4 blind from Top plane (Y direction) -> bottom edge slot?
  Q7  Extension.SaveAs with VARIANT(VT_DISPATCH, None) exportData -> STEP/STL?
  Q8  polygon sketch made of many CreateLine calls -> extrude?

Outputs: probe/probe3.log, probe/probe3-result.json, probe/tmp/p3_*.stl
"""
import os
import sys
import json
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import meshutil

PROBE_DIR = os.path.join(HERE, "probe")
TMP = os.path.join(PROBE_DIR, "tmp")
os.makedirs(TMP, exist_ok=True)
LOG = os.path.join(PROBE_DIR, "probe3.log")
RES = os.path.join(PROBE_DIR, "probe3-result.json")
TEMPLATE = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot"
T0 = time.time()
results = []


def log(msg):
    line = "[%7.2fs] %s" % (time.time() - T0, msg)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def err_info(e):
    import pywintypes
    if isinstance(e, pywintypes.com_error):
        return "com_error 0x%08X args=%r" % (e.hresult & 0xFFFFFFFF,
                                             [str(a)[:160] for a in e.args])
    return "%s: %s" % (type(e).__name__, str(e)[:400])


def run(name, fn):
    log("--> %s" % name)
    t = time.perf_counter()
    try:
        val = fn()
        dt = time.perf_counter() - t
        log("OK   %s (%.2fs) %s" % (name, dt, json.dumps(val, default=str)[:600] if val is not None else ""))
        results.append({"name": name, "ok": True, "secs": round(dt, 3), "value": val})
        return True, val
    except Exception as e:
        dt = time.perf_counter() - t
        log("FAIL %s (%.2fs): %s" % (name, dt, err_info(e)))
        log("     " + traceback.format_exc().replace("\n", " | ")[:700])
        results.append({"name": name, "ok": False, "secs": round(dt, 3), "error": err_info(e)})
        return False, None


def main():
    if os.path.exists(LOG):
        os.remove(LOG)
    import pythoncom
    import win32com.client as win32
    from win32com.client import VARIANT
    nothing = VARIANT(pythoncom.VT_DISPATCH, None)
    pythoncom.CoInitialize()
    app = win32.Dispatch("SldWorks.Application")
    app.Visible = True
    log("rev=%r docs=%r" % (app.RevisionNumber, app.GetDocumentCount if hasattr(app, "GetDocumentCount") else "?"))
    app.CloseAllDocuments(True)
    app.NewDocument(TEMPLATE, 0, 0, 0)
    model = app.ActiveDoc
    log("doc title=%r" % model.GetTitle)

    def select(target, ttype, x=0.0, y=0.0, z=0.0, append=False):
        return model.Extension.SelectByID2(target, ttype, x, y, z, append, 0, nothing, 0)

    def plane(kind):
        cands = {
            "front": ["\u524d\u89c6\u57fa\u51c6\u9762", "Front Plane", "前视基准面"],
            "top": ["\u4e0a\u89c6\u57fa\u51c6\u9762", "Top Plane", "上视基准面"],
            "right": ["\u53f3\u89c6\u57fa\u51c6\u9762", "Right Plane", "右视基准面"],
        }[kind]
        for c in cands:
            try:
                if select(c, "PLANE"):
                    return c
            except Exception as e:
                log("   select %r raised %s" % (c, err_info(e)[:160]))
        raise RuntimeError("no plane name worked for %s" % kind)

    def sketch_start():
        model.SketchManager.InsertSketch(True)
        return model.SketchManager

    def extrude(depth_mm, flip=False, start_cond=0, start_off_mm=0.0, merge=True):
        return model.FeatureManager.FeatureExtrusion2(
            False, flip, False, 0, 0, depth_mm / 1000.0, 0.0,
            False, False, False, False, 0.0, 0.0,
            False, False, False, False,
            merge, True, True,
            start_cond, start_off_mm / 1000.0, False)

    def cut(depth_mm, through_all=False, flip=False):
        return model.FeatureManager.FeatureCut4(
            False, flip, False, 1 if through_all else 0, 0, depth_mm / 1000.0, 0.0,
            False, False, False, False, 0.0, 0.0,
            False, False, False, False,
            True, True, True, False, False, False)

    def export(path, opts=1):
        tries = [
            ("Extension.SaveAs(6x)", lambda: model.Extension.SaveAs(path, 0, opts, nothing, 0, 0)),
            ("Extension.SaveAs(4x)", lambda: model.Extension.SaveAs(path, 0, opts, nothing)),
            ("SaveAs3", lambda: model.SaveAs3(path, 0, opts)),
        ]
        for nm, fn in tries:
            try:
                r = fn()
                ok = os.path.isfile(path) and os.path.getsize(path) > 200
                log("   %s -> %r ok=%s size=%s" % (nm, r, ok, os.path.getsize(path) if os.path.isfile(path) else 0))
                if ok:
                    return nm
            except Exception as e:
                log("   %s raised %s" % (nm, err_info(e)[:220]))
        raise RuntimeError("all export variants failed for %s" % os.path.basename(path))

    def mesh(tag, tests=None):
        stl = os.path.join(TMP, "p3_%s.stl" % tag)
        method = export(stl)
        tris = meshutil.read_stl(stl)
        lo, hi = meshutil.bbox(tris)
        out = {"method": method, "bbox_min": [round(float(v), 2) for v in lo],
               "bbox_max": [round(float(v), 2) for v in hi],
               "volume_cm3": round(meshutil.volume(tris) / 1000.0, 3),
               "watertight": meshutil.watertight_stats(tris)["watertight"],
               "pts": {}}
        for lbl, p in (tests or {}).items():
            out["pts"][lbl] = bool(meshutil.inside_point(tris, p))
        return out

    # ---------------- Q1 plane names
    def q1():
        found = {}
        for k in ("front", "top", "right"):
            found[k] = plane(k)
        model.ClearSelection2(True)
        return found
    ok1, planes = run("Q1 locate default planes by name", q1)
    if not ok1:
        planes = {"front": "\u524d\u89c6\u57fa\u51c6\u9762", "top": "\u4e0a\u89c6\u57fa\u51c6\u9762",
                  "right": "\u53f3\u89c6\u57fa\u51c6\u9762"}

    # ---------------- Q2/Q8 box + polygon sketch, Z direction
    def q2():
        model.ClearSelection2(True)
        plane("front")
        sm = sketch_start()
        sm.CreateCenterRectangle(0, 0, 0, 0.050, 0.030, 0)
        f = extrude(20)
        if f is None:
            raise RuntimeError("FeatureExtrusion2 returned None")
        return {"feature": f.Name}
    ok2, _ = run("Q2 box 100x60x20 (Z direction test)", q2)
    if ok2:
        run("Q2 mesh", lambda: mesh("box", {"z5": (0, 0, 5), "z_neg5": (0, 0, -5)}))

    # ---------------- Q3 start-offset extrusion (free layer)
    def q3():
        model.ClearSelection2(True)
        plane("front")
        sm = sketch_start()
        sm.CreateCenterRectangle(0.030, 0.015, 0, 0.040, 0.025, 0)
        f = extrude(5, start_cond=3, start_off_mm=10, merge=False)
        if f is None:
            raise RuntimeError("start-offset extrusion returned None")
        return {"feature": f.Name}
    ok3, _ = run("Q3 start-offset extrusion T0=3 off=10 depth=5", q3)
    if ok3:
        run("Q3 mesh", lambda: mesh("offset", {"z12": (30, 15, 12), "z22": (30, 15, 22),
                                              "z3": (30, 15, 3)}))

    # ---------------- Q4 through-all cut in Z
    def q4():
        model.ClearSelection2(True)
        plane("front")
        sm = sketch_start()
        sm.CreateCircle(40 / 1000.0, 20 / 1000.0, 0, 45 / 1000.0, 20 / 1000.0, 0)
        f = cut(0, through_all=True)
        if f is None:
            raise RuntimeError("FeatureCut4 through-all returned None")
        return {"feature": f.Name}
    ok4, _ = run("Q4 through-all circle r5 at (40,20)", q4)
    if ok4:
        run("Q4 mesh", lambda: mesh("thru", {"hole": (40, 20, 2), "near": (41, 20, 2)}))

    # ---------------- Q5 blind cut along X from Right plane
    def q5():
        model.ClearSelection2(True)
        plane("right")
        sm = sketch_start()
        # square 4x4 at sketch (0,0): unknown mapping on purpose
        sm.CreateCenterRectangle(0, 0, 0, 0.002, 0.002, 0)
        f = cut(48.2)
        if f is None:
            raise RuntimeError("FeatureCut4 blind returned None")
        return {"feature": f.Name}
    ok5, _ = run("Q5 blind cut 4x4 from Right plane depth 48.2", q5)
    if ok5:
        run("Q5 mesh", lambda: mesh("xcut", {
            "minus_x": (-47, 0, 0), "plus_x": (47, 0, 0),
            "plus_y": (0, 47, 0), "plus_z": (0, 0, 19)}))

    # ---------------- Q6 blind cut along Y from Top plane
    def q6():
        model.ClearSelection2(True)
        plane("top")
        sm = sketch_start()
        sm.CreateCenterRectangle(0, 0, 0, 0.002, 0.002, 0)
        f = cut(31.2)
        if f is None:
            raise RuntimeError("FeatureCut4 blind returned None")
        return {"feature": f.Name}
    ok6, _ = run("Q6 blind cut 4x4 from Top plane depth 31.2", q6)
    if ok6:
        run("Q6 mesh", lambda: mesh("ycut", {
            "minus_y": (0, -30, 0), "plus_y": (0, 30, 0), "plus_x": (49, 0, 0)}))

    # ---------------- Q7 STEP/STL export with VARIANT Nothing
    run("Q7 STEP export", lambda: export(os.path.join(TMP, "p3_model.step")))
    run("Q7 STL export", lambda: export(os.path.join(TMP, "p3_model.stl")))
    run("Q7 SaveBMP", lambda: model.SaveBMP(os.path.join(TMP, "p3_model.bmp"), 1000, 700))

    def q9():
        info = {}
        for fn in sorted(os.listdir(TMP)):
            p = os.path.join(TMP, fn)
            if os.path.isfile(p):
                info[fn] = os.path.getsize(p)
        for fn in ("p3_model.step", "p3_model.stl"):
            p = os.path.join(TMP, fn)
            if os.path.isfile(p):
                with open(p, "rb") as f:
                    info[fn + "_head"] = f.read(60).decode("latin-1", "replace").replace("\r", "|")[:60]
        return info
    run("Q9 inventory", q9)

    with open(RES, "w", encoding="utf-8") as f:
        json.dump({"generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                   "elapsed_s": round(time.time() - T0, 2), "planes": planes,
                   "results": results}, f, ensure_ascii=False, indent=2)
    log("done -> %s" % RES)


if __name__ == "__main__":
    main()
