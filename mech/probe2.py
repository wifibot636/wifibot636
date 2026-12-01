# -*- coding: utf-8 -*-
"""SW COM capability probe #2 (ASCII only, late binding).

Learns the exact API calls needed by build_case*.py:
  1. NewDocument from template path
  2. sketch on Front Plane + FeatureExtrusion2 (solid box)
  3. sketch on an existing FACE (top face) + FeatureCut4 blind pocket
  4. ModelDoc2.InsertRefPlane offset plane + blind cut from it
  5. FeatureCut4 through-all hole
  6. rounded rectangle sketch (lines + arcs) extrusion
  7. SaveAs3 SLDPRT / STEP, STL export, SaveBMP
  8. STL geometry re-inspection via meshutil (point membership) to verify
     that each feature landed where intended.

Every test is independent: failures are logged and the next test runs.
Result: probe/probe2-result.json + probe/probe2.log
"""
import os
import sys
import json
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PROBE_DIR = os.path.join(HERE, "probe")
TMP_DIR = os.path.join(PROBE_DIR, "tmp")
os.makedirs(TMP_DIR, exist_ok=True)
LOG_PATH = os.path.join(PROBE_DIR, "probe2.log")
RESULT_PATH = os.path.join(PROBE_DIR, "probe2-result.json")
TEMPLATE = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot"
T0 = time.time()
results = []


def log(msg):
    line = "[%7.2fs] %s" % (time.time() - T0, msg)
    print(line, flush=True)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def err_info(e):
    import pywintypes
    if isinstance(e, pywintypes.com_error):
        hr = e.hresult
        return "com_error hresult=0x%08X args=%r" % (hr & 0xFFFFFFFF, [str(a)[:200] for a in e.args])
    return "%s: %s" % (type(e).__name__, str(e)[:500])


def sprop(obj, name, *args):
    v = getattr(obj, name)
    if callable(v):
        return v(*args) if args else v()
    return v


def run(name, fn, optional=False):
    log("--> %s" % name)
    t = time.perf_counter()
    try:
        val = fn()
        dt = time.perf_counter() - t
        log("OK   %s (%.2fs) %s" % (name, dt, json.dumps(val, default=str)[:900] if val is not None else ""))
        results.append({"name": name, "ok": True, "secs": round(dt, 3), "value": val})
        return True, val
    except Exception as e:
        dt = time.perf_counter() - t
        log("FAIL %s (%.2fs): %s" % (name, dt, err_info(e)))
        log("     traceback: " + traceback.format_exc().replace("\n", " | ")[:800])
        results.append({"name": name, "ok": False, "secs": round(dt, 3),
                        "error": err_info(e), "optional": optional})
        return False, None


# ----------------------------------------------------------------- geometry
def plane_name(model, kind):
    pats = {"front": ("front plane", "\u524d\u89c6"), "top": ("top plane", "\u4e0a\u89c6"),
            "right": ("right plane", "\u53f3\u89c6")}[kind]
    feat = model.FirstFeature()
    while feat is not None:
        nm = sprop(feat, "Name")
        try:
            tn = feat.GetTypeName2()
        except Exception:
            tn = sprop(feat, "GetTypeName2")
        if tn == "RefPlane" and any(p in nm.lower() for p in pats):
            return nm
        feat = feat.GetNextFeature()
    raise RuntimeError("plane %s not found" % kind)


def sketch_on(model, target, target_type):
    if not model.Extension.SelectByID2(target, target_type, 0, 0, 0, False, 0, None, 0):
        raise RuntimeError("SelectByID2(%r,%r) failed" % (target, target_type))
    sm = model.SketchManager
    sm.InsertSketch(True)
    return sm


def extrude(model, depth_mm, flip=False):
    d = depth_mm / 1000.0
    return model.FeatureManager.FeatureExtrusion2(
        False, flip, False, 0, 0, d, 0.0,
        False, False, False, False, 0.0, 0.0,
        False, False, False, False,
        True, True, True, 0, 0.0, False)


def cut4(model, depth_mm, through_all=False, flip=False):
    d = depth_mm / 1000.0
    t1 = 1 if through_all else 0      # 0 blind, 1 through all
    return model.FeatureManager.FeatureCut4(
        False, flip, False, t1, 0, d, 0.0,
        False, False, False, False, 0.0, 0.0,
        False, False, False, False,
        True, True, True,
        False, False, False)


def mesh_probe(model, point_tests, tag):
    """Export current model to STL, report bbox/volume and point tests."""
    import meshutil
    stl = os.path.join(TMP_DIR, "p2_%s.stl" % tag)
    ok = export(model, stl)
    if not ok:
        return {"export": False, "stl": stl}
    tris = meshutil.read_stl(stl)
    lo, hi = meshutil.bbox(tris)
    out = {
        "export": True,
        "bbox_min": [round(float(v), 2) for v in lo],
        "bbox_max": [round(float(v), 2) for v in hi],
        "volume_cm3": round(meshutil.volume(tris) / 1000.0, 3),
        "watertight": meshutil.watertight_stats(tris)["watertight"],
        "points": {},
    }
    for label, p in point_tests.items():
        out["points"][label] = {"p": list(p), "inside": meshutil.inside_point(tris, p)}
    return out


def export(model, path, *args):
    for attempt in (("Extension.SaveAs", lambda: model.Extension.SaveAs(path, 0, 1, None, 0, 0)),
                    ("Extension.SaveAs4", lambda: model.Extension.SaveAs4(path, 0, 1, None, 0, 0)),
                    ("SaveAs3", lambda: model.SaveAs3(path, 0, 1)),
                    ("SaveAs2", lambda: model.SaveAs2(path, 0, 1)),
                    ("SaveAs", lambda: model.SaveAs(path))):
        name, fn = attempt
        try:
            r = fn()
            ok = os.path.isfile(path) and os.path.getsize(path) > 200
            log("   export via %s -> %r file_ok=%s size=%s" % (
                name, r, ok, os.path.getsize(path) if os.path.isfile(path) else 0))
            if ok:
                return True
        except Exception as e:
            log("   export via %s raised %s" % (name, err_info(e)[:300]))
    return False


# --------------------------------------------------------------------- main
def main():
    if os.path.exists(LOG_PATH):
        os.remove(LOG_PATH)
    log("SW capability probe #2")
    import win32com.client as win32
    import pythoncom
    pythoncom.CoInitialize()
    app = win32.Dispatch("SldWorks.Application")
    app.Visible = True
    time.sleep(3)
    log("app rev=%r" % sprop(app, "RevisionNumber"))
    app.CloseAllDocuments(True)
    app.NewDocument(TEMPLATE, 0, 0, 0)
    model = app.ActiveDoc
    log("active doc title=%r" % sprop(model, "GetTitle"))

    def tree():
        feat = model.FirstFeature()
        names = []
        while feat is not None:
            try:
                tn = feat.GetTypeName2()
            except Exception:
                tn = "?"
            names.append("%s[%s]" % (sprop(feat, "Name"), tn))
            feat = feat.GetNextFeature()
        return names
    run("dump feature tree", tree)

    # ---- T1: box 100x60x20 from Front Plane
    def t1():
        sm = sketch_on(model, plane_name(model, "front"), "PLANE")
        sm.CreateCenterRectangle(0, 0, 0, 0.050, 0.030, 0)
        feat = extrude(model, 20)
        if feat is None:
            raise RuntimeError("FeatureExtrusion2 returned None")
        return {"feature": sprop(feat, "Name")}
    ok_t1, _ = run("T1 box 100x60x20 sketch+extrude", t1)
    if ok_t1:
        run("T1 mesh check", lambda: mesh_probe(
            model, {"center": (0, 0, 10), "corner": (48, 28, 1), "outside": (60, 0, 10)}, "t1_box"))

    # ---- T2: pocket on top face: circle r=5 blind 5
    def t2():
        model.ClearSelection2(True)
        if not model.Extension.SelectByID2("", "FACE", 0.0, 0.0, 0.020, False, 0, None, 0):
            raise RuntimeError("face select at (0,0,20) failed")
        sm = model.SketchManager
        sm.InsertSketch(True)
        sm.CreateCircle(0, 0, 0, 0.005, 0, 0)
        feat = cut4(model, 5)
        if feat is None:
            raise RuntimeError("FeatureCut4 returned None")
        return {"feature": sprop(feat, "Name")}
    ok_t2, _ = run("T2 top-face pocket circle r5 depth5", t2)
    if ok_t2:
        run("T2 mesh check", lambda: mesh_probe(
            model, {"pocket_mid": (0, 0, 17.5), "pocket_low": (0, 0, 13),
                    "solid_below": (0, 0, 10), "solid_side": (20, 0, 19)}, "t2_pocket"))

    # ---- T3: offset reference plane then blind cut from it
    def t3():
        model.ClearSelection2(True)
        pn = plane_name(model, "front")
        if not model.Extension.SelectByID2(pn, "PLANE", 0, 0, 0, False, 0, None, 0):
            raise RuntimeError("select front plane failed")
        attempts = [
            ("InsertRefPlane(8,10,0,0,0,0)", lambda: model.InsertRefPlane(8, 0.010, 0, 0, 0, 0)),
            ("InsertRefPlane(8,10,0,0)", lambda: model.InsertRefPlane(8, 0.010, 0, 0)),
        ]
        newp = None
        for nm, fn in attempts:
            try:
                r = fn()
                log("   %s -> %r" % (nm, r))
                if r is not None:
                    newp = r
                    break
            except Exception as e:
                log("   %s raised %s" % (nm, err_info(e)[:250]))
        if newp is None:
            raise RuntimeError("InsertRefPlane variants all failed")
        name = sprop(newp, "Name")
        # sketch a 20x10 rectangle centered at origin on the new plane, cut 5
        model.ClearSelection2(True)
        model.Extension.SelectByID2(name, "PLANE", 0, 0, 0, False, 0, None, 0)
        sm = model.SketchManager
        sm.InsertSketch(True)
        sm.CreateCenterRectangle(0, 0, 0, 0.010, 0.005, 0)
        feat = cut4(model, 5)
        if feat is None:
            raise RuntimeError("FeatureCut4 from ref plane returned None")
        return {"plane": name, "feature": sprop(feat, "Name")}
    ok_t3, _ = run("T3 ref plane offset 10 + cut", t3)
    if ok_t3:
        run("T3 mesh check", lambda: mesh_probe(
            model, {"cut_low": (0, 0, 8), "cut_high": (0, 0, 14), "far_side": (30, 20, 14)}, "t3_refplane"))

    # ---- T4: through-all hole from Front plane
    def t4():
        model.ClearSelection2(True)
        model.Extension.SelectByID2(plane_name(model, "front"), "PLANE", 0, 0, 0, False, 0, None, 0)
        sm = model.SketchManager
        sm.InsertSketch(True)
        sm.CreateCircle(0.040, 0.020, 0, 0.045, 0.020, 0)
        feat = cut4(model, 0, through_all=True)
        if feat is None:
            raise RuntimeError("FeatureCut4 through-all returned None")
        return {"feature": sprop(feat, "Name")}
    ok_t4, _ = run("T4 through-all hole r5 at (40,20)", t4)
    if ok_t4:
        run("T4 mesh check", lambda: mesh_probe(
            model, {"hole_mid": (40, 20, 10), "near_hole": (40, 20, 20.5)}, "t4_thru"))

    # ---- T5: rounded rectangle sketch (lines + arcs) extrude 4mm
    def t5():
        model.ClearSelection2(True)
        model.Extension.SelectByID2(plane_name(model, "right"), "PLANE", 0, 0, 0, False, 0, None, 0)
        sm = model.SketchManager
        sm.InsertSketch(True)
        w, h, r = 0.020, 0.020, 0.004
        x0, x1 = -w / 2, w / 2
        y0, y1 = -h / 2, h / 2
        # straight edges
        for a, b in (((x0 + r, y0), (x1 - r, y0)), ((x1, y0 + r), (x1, y1 - r)),
                     ((x1 - r, y1), (x0 + r, y1)), ((x0, y1 - r), (x0, y0 + r))):
            sm.CreateLine(a[0], a[1], 0, b[0], b[1], 0)
        # corner arcs: 3-point arc through tangent midpoints
        k = r * 0.70710678
        arcs = [((x1 - r + k, y0 + r - k), (x1 - r, y0), (x1, y0 + r)),
                ((x1 - r + k, y1 - r + k), (x1, y1 - r), (x1 - r, y1)),
                ((x0 + r - k, y1 - r + k), (x0, y1 - r), (x0 + r, y1)),
                ((x0 + r - k, y0 + r - k), (x0 + r, y0), (x0, y0 + r))]
        for mid, p1, p2 in arcs:
            sm.Create3PointArc(p1[0], p1[1], 0, p2[0], p2[1], 0, mid[0], mid[1], 0)
        feat = extrude(model, 4)
        if feat is None:
            raise RuntimeError("FeatureExtrusion2 returned None")
        return {"feature": sprop(feat, "Name")}
    ok_t5, _ = run("T5 rounded-rect sketch extrude 4", t5)
    if ok_t5:
        run("T5 mesh check", lambda: mesh_probe(
            model, {"center": (0, 0, -20), "outside_r": (0, 0, -30)}, "t5_roundrect"))

    # ---- T6: save + exports
    native = os.path.join(TMP_DIR, "p2_model.SLDPRT")
    run("T6 save SLDPRT", lambda: export(model, native))
    run("T6 STEP export", lambda: export(model, os.path.join(TMP_DIR, "p2_model.STEP")))
    run("T6 STL export", lambda: export(model, os.path.join(TMP_DIR, "p2_model.STL")))
    run("T6 SaveBMP", lambda: model.SaveBMP(os.path.join(TMP_DIR, "p2_model.bmp"), 800, 600))

    def t7():
        sizes = {}
        for fn in os.listdir(TMP_DIR):
            p = os.path.join(TMP_DIR, fn)
            sizes[fn] = os.path.getsize(p)
        step = os.path.join(TMP_DIR, "p2_model.STEP")
        if os.path.isfile(step):
            with open(step, "rb") as f:
                sizes["step_head"] = f.read(120).decode("latin-1", "replace").split("\n")[0][:100]
        stl = os.path.join(TMP_DIR, "p2_model.STL")
        if os.path.isfile(stl):
            with open(stl, "rb") as f:
                sizes["stl_head"] = f.read(40).decode("latin-1", "replace")
        return sizes
    run("T7 file inventory", t7)
    run("T7 final feature tree", tree)

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump({"generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                   "elapsed_s": round(time.time() - T0, 2), "results": results}, f,
                  ensure_ascii=False, indent=2)
    log("done; result -> %s" % RESULT_PATH)
    # leave SW running so the caller can inspect / reuse it


if __name__ == "__main__":
    main()
