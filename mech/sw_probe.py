# -*- coding: utf-8 -*-
"""SolidWorks 2024 COM automation probe (pywin32).

Goal: verify that Python can drive SW2024 unattended on this machine,
create a minimal 100x60x20 mm box part, save it as .SLDPRT and export
STEP + STL, and record timings / any license or activation popup.

Safety:
  * every step is logged and flushed, so if a COM call blocks on a
    license/activation dialog the log shows exactly where it stopped;
  * a watcher thread dumps all visible top-level window titles to
    probe/windows.log every 2 s (popup evidence);
  * a watchdog thread force-exits the process after HARD_TIMEOUT_S
    (default 150 s) after writing probe-result.json.

Outputs (all under mech/probe/):
  box.SLDPRT, box.STEP, box.STL, box.bmp
  probe.log, probe-result.json, windows.log, sw-processes.json
"""
import os
import sys
import json
import time
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE_DIR = os.path.join(HERE, "probe")
os.makedirs(PROBE_DIR, exist_ok=True)
LOG_PATH = os.path.join(PROBE_DIR, "probe.log")
WINLOG_PATH = os.path.join(PROBE_DIR, "windows.log")
JSON_PATH = os.path.join(PROBE_DIR, "probe-result.json")
HARD_TIMEOUT_S = float(os.environ.get("SW_PROBE_TIMEOUT", "150"))
T0 = time.time()

PART_TEMPLATE_CANDIDATES = [
    r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2024\templates\gb_part.prtdot",
]

_lock = threading.Lock()
_steps = []
_state = {"current": "startup", "result": None, "hard_timeout": False}
stop_flag = threading.Event()


# ------------------------------------------------------------------ logging
def log(msg):
    line = "[%7.2fs] %s" % (time.time() - T0, msg)
    with _lock:
        print(line, flush=True)
        try:
            with open(LOG_PATH, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass


def _short(v, n=400):
    try:
        s = repr(v)
    except Exception:
        return "<unreprable>"
    return s.replace("\n", " ").replace("\r", " ")[:n]


def fmt_err(e):
    out = {"exc_type": type(e).__name__, "str": str(e)[:2000]}
    try:
        import pywintypes
        if isinstance(e, pywintypes.com_error):
            hs = e.hresult
            out["kind"] = "com_error"
            out["hresult"] = "%s (0x%08X)" % (hs, hs & 0xFFFFFFFF) if isinstance(hs, int) else str(hs)
            a = list(e.args)
            if len(a) >= 2:
                out["strerror"] = str(a[1])
            if len(a) >= 3 and a[2] is not None:
                out["excepinfo"] = repr(a[2])[:1500]
            if len(a) >= 4:
                out["argerror"] = repr(a[3])[:500]
            return out
    except Exception:
        pass
    out["kind"] = "exception"
    return out


def add_step(name, fn, record_result=True):
    """Run one probe step; record time/result/error. Returns (ok, value)."""
    _state["current"] = name
    log("--> %s" % name)
    t = time.perf_counter()
    try:
        value = fn()
        dt = time.perf_counter() - t
        entry = {"name": name, "ok": True, "secs": round(dt, 3)}
        if record_result:
            entry["result"] = _short(value)
        log("OK   %s (%.2fs)%s" % (name, dt, (" => " + _short(value, 300)) if record_result else ""))
    except BaseException as e:  # noqa: BLE001 - keep probe running, record everything
        dt = time.perf_counter() - t
        err = fmt_err(e)
        entry = {"name": name, "ok": False, "secs": round(dt, 3), "error": err}
        log("FAIL %s (%.2fs): %s" % (name, dt, json.dumps(err, ensure_ascii=False)[:1200]))
        value = e
    with _lock:
        _steps.append(entry)
    return entry["ok"], value


# ----------------------------------------------------------------- finalize
def finalize(reason="done"):
    with _lock:
        if _state["result"] is not None:
            return
        payload = {
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "elapsed_s": round(time.time() - T0, 2),
            "reason": reason,
            "hard_timeout": _state["hard_timeout"],
            "last_step": _state["current"],
            "steps": list(_steps),
            "probe_dir": PROBE_DIR,
        }
        _state["result"] = payload
    try:
        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        log("result written: %s" % JSON_PATH)
    except Exception as e:
        log("write result FAILED: %s" % e)


def _watchdog():
    if stop_flag.wait(HARD_TIMEOUT_S):
        return
    _state["hard_timeout"] = True
    log("!! WATCHDOG TIMEOUT after %.0fs, last step=%r -> force exit"
        % (HARD_TIMEOUT_S, _state["current"]))
    finalize("hard_timeout")
    sys.stdout.flush()
    os._exit(3)


def _window_watcher():
    try:
        import win32gui
        import win32process
    except Exception as e:
        log("[watcher] win32gui unavailable: %s" % e)
        return
    log("[watcher] window watcher started")
    seen = set()
    keywords = ["license", "activation", "trial", "registration", "solidnetwork",
                "snl", "\u8bb8\u53ef", "\u6fc0\u6d3b", "\u8bd5\u7528", "\u6ce8\u518c",
                "\u65e0\u6cd5", "\u9519\u8bef", "\u8b66\u544a"]
    while not stop_flag.is_set():
        rows = []

        def cb(hwnd, _dummy):
            try:
                if win32gui.IsWindowVisible(hwnd):
                    t = win32gui.GetWindowText(hwnd)
                    if t.strip():
                        _, pid = win32process.GetWindowThreadProcessId(hwnd)
                        rows.append((pid, t.strip()))
            except Exception:
                pass

        try:
            win32gui.EnumWindows(cb, None)
            for pid, title in rows:
                key = (pid, title)
                if key in seen:
                    continue
                seen.add(key)
                low = title.lower()
                hit = [k for k in keywords if k.lower() in low]
                try:
                    with open(WINLOG_PATH, "a", encoding="utf-8") as f:
                        f.write("%8.2fs pid=%-6s %s %s\n"
                                % (time.time() - T0, pid, title, ("<== KW:" + ",".join(hit)) if hit else ""))
                except Exception:
                    pass
                if hit:
                    log("[WINDOW-KW] pid=%s title=%r keywords=%s" % (pid, title, hit))
        except Exception:
            pass
        stop_flag.wait(2.0)


# ------------------------------------------------------------------ helpers
def sw():
    """Lazy import so the module still imports outside a COM environment."""
    import win32com.client as client
    return client


def com_initialize():
    import pythoncom
    pythoncom.CoInitialize()
    return True


def list_sw_processes():
    """Query SLDWORKS process ids through PowerShell (avoids psutil dep)."""
    import subprocess
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-Process SLDWORKS -ErrorAction SilentlyContinue | "
             "Select-Object -ExpandProperty Id | ConvertTo-Json -Compress"],
            capture_output=True, text=True, timeout=30)
        txt = (out.stdout or "").strip()
        if not txt:
            return []
        val = json.loads(txt)
        return val if isinstance(val, list) else [val]
    except Exception:
        return []


def find_plane(model, kind):
    """Find a default plane in the feature tree; tolerates Chinese plane names."""
    pats = {
        "front": ("front plane", "\u524d\u89c6"),
        "top": ("top plane", "\u4e0a\u89c6"),
        "right": ("right plane", "\u53f3\u89c6"),
    }[kind]
    feat = model.FirstFeature()
    names = []
    while feat is not None:
        try:
            nm = feat.Name
            tn = ""
            try:
                tn = feat.GetTypeName2()
            except Exception:
                pass
            names.append((nm, tn))
            if tn == "RefPlane" and any(p in nm.lower() for p in pats):
                return nm
        except Exception:
            pass
        try:
            feat = feat.GetNextFeature()
        except Exception:
            break
    log("   feature tree: %r" % (names[:20],))
    raise RuntimeError("no plane matching %r in feature tree" % (kind,))


def make_box(model, w_mm, h_mm, d_mm):
    """Sketch a centered rectangle on Front Plane and blind-extrude it (+Z)."""
    w, h, d = w_mm / 1000.0, h_mm / 1000.0, d_mm / 1000.0
    plane = find_plane(model, "front")
    ok = model.Extension.SelectByID2(plane, "PLANE", 0, 0, 0, False, 0, None, 0)
    if not ok:
        raise RuntimeError("SelectByID2(%r) returned False" % plane)
    sm = model.SketchManager
    sm.InsertSketch(True)
    sm.CreateCenterRectangle(0, 0, 0, w / 2.0, h / 2.0, 0)
    sm.InsertSketch(True)  # close sketch
    model.ClearSelection2(True)
    # IFeatureManager::FeatureExtrusion2
    feat = model.FeatureManager.FeatureExtrusion2(
        True, False, False,
        0, 0, d, 0.0,
        False, False, False, False,
        0.0, 0.0,
        False, False, False, False,
        True, True, True,
        0, False, False)
    if feat is None:
        raise RuntimeError("FeatureExtrusion2 returned None")
    return feat


def file_ok(path, min_size=100):
    try:
        if os.path.isfile(path):
            sz = os.path.getsize(path)
            return sz >= min_size, sz
    except Exception:
        pass
    return False, 0


def save_native(model, path):
    for mname, args in (("SaveAs3", (path, 0, 0)), ("SaveAs2", (path, 0, 0)), ("SaveAs", (path,))):
        try:
            fn = getattr(model, mname)
        except Exception as e:
            log("   %s not available: %s" % (mname, e))
            continue
        try:
            r = fn(*args)
            good, sz = file_ok(path)
            log("   %s(%r) -> %r, file_ok=%s size=%s"
                % (mname, os.path.basename(path), r, good, sz))
            if good:
                return mname
        except Exception as e:
            log("   %s raised %s: %s" % (mname, type(e).__name__, str(e)[:300]))
    return None


def export_foreign(model, path):
    attempts = [("SaveAs", (path,)), ("SaveAs3", (path, 0, 0)), ("SaveAs4", (path, 0, 0, 0, 0))]
    for opts in (0, 1, 2):
        attempts.append(("Extension.SaveAs", (path, 0, opts, None, 0, 0)))
    for mname, args in attempts:
        try:
            fn = model.Extension.SaveAs if mname == "Extension.SaveAs" else getattr(model, mname)
        except Exception:
            continue
        try:
            r = fn(*args)
            good, sz = file_ok(path)
            log("   %s(%r, ...) -> %r, file_ok=%s size=%s"
                % (mname, os.path.basename(path), r, good, sz))
            if good:
                return mname
        except Exception as e:
            log("   %s(%r) raised %s: %s"
                % (mname, os.path.basename(path), type(e).__name__, str(e)[:300]))
    return None


def sprop(obj, name, *args):
    """Read a SolidWorks member whose kind is ambiguous under late binding.

    With pure late-bound dispatch SW 2024 exposes some API members as plain
    properties (GetTitle, GetPathName, RevisionNumber, GetProcessID...) while
    others stay methods; so try property first, call it when callable.
    """
    v = getattr(obj, name)
    if callable(v):
        return v(*args) if args else v()
    return v


def wait_for_sw_ready(timeout=90, quiet=4.0, required=True):
    """Wait until the SOLIDWORKS main window is visible, then let it settle.

    Notes from the field:
      * the Application COM object arrives before the UI is usable;
      * SW started by COM is invisible until app.Visible = True, so the main
        window only appears afterwards;
      * GetDocumentTemplate(1, "", 0, 0, 0) blocked >150 s during boot ->
        never use it, take the template path from user preferences instead.
    """
    t0 = time.time()
    try:
        import win32gui
    except Exception as e:
        log("   win32gui unavailable (%s), skip ready wait" % e)
        time.sleep(quiet)
        return {"skipped": True}
    found_at = None
    titles = []
    while time.time() - t0 < timeout:
        titles = []

        def cb(hwnd, _d):
            try:
                if win32gui.IsWindowVisible(hwnd):
                    t = win32gui.GetWindowText(hwnd)
                    if t and "solidworks" in t.lower():
                        titles.append(t)
            except Exception:
                pass

        win32gui.EnumWindows(cb, None)
        if titles and found_at is None:
            found_at = time.time()
            log("   SW main window appeared after %.1fs: %r" % (found_at - t0, titles[0]))
        if found_at is not None and time.time() - found_at >= quiet:
            return {"appeared_after_s": round(found_at - t0, 2), "titles": titles[:5]}
        time.sleep(0.5)
    if found_at is None:
        msg = "SOLIDWORKS main window did not appear within %.0fs" % timeout
        if required:
            raise RuntimeError(msg)
        log("   WARNING: " + msg + " (continuing)")
        return {"appeared": False, "titles": titles[:5]}
    return {"appeared_after_s": round(found_at - t0, 2), "titles": titles[:5], "settled": False}


def default_part_template(app):
    """swDefaultTemplatePart = 8"""
    try:
        tpl = app.GetUserPreferenceStringValue(8)
        log("   GetUserPreferenceStringValue(8) -> %r" % tpl)
        if tpl and os.path.isfile(str(tpl)):
            return str(tpl)
    except Exception as e:
        log("   GetUserPreferenceStringValue(8) failed: %s" % str(e)[:200])
    for cand in PART_TEMPLATE_CANDIDATES:
        if os.path.isfile(cand):
            return cand
    raise RuntimeError("no usable part template found")


def read_progids():
    import winreg
    out = {}
    try:
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "") as k:
            i = 0
            while True:
                try:
                    nm = winreg.EnumKey(k, i)
                except OSError:
                    break
                i += 1
                if nm.lower().startswith("sldworks"):
                    try:
                        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, nm + r"\CLSID") as k2:
                            out[nm] = winreg.QueryValueEx(k2, "")[0]
                    except Exception:
                        out[nm] = None
    except Exception as e:
        out["_error"] = str(e)
    return out


# --------------------------------------------------------------------- main
def main():
    for p in (LOG_PATH, WINLOG_PATH):
        try:
            if os.path.exists(p):
                os.remove(p)
        except Exception:
            pass
    log("=" * 78)
    log("SolidWorks 2024 COM probe; python=%s" % sys.version.replace("\n", " "))
    log("hard timeout %.0fs; probe dir %s" % (HARD_TIMEOUT_S, PROBE_DIR))
    pre_procs = list_sw_processes()
    with open(os.path.join(PROBE_DIR, "sw-processes.json"), "w", encoding="utf-8") as f:
        json.dump({"before_dispatch": pre_procs}, f, ensure_ascii=False, indent=2)

    threading.Thread(target=_watchdog, daemon=True, name="watchdog").start()
    threading.Thread(target=_window_watcher, daemon=True, name="winwatch").start()

    add_step("read SldWorks ProgIDs from registry", read_progids)
    add_step("list SLDWORKS processes (before)", list_sw_processes)
    add_step("pythoncom.CoInitialize", com_initialize)

    client = sw()
    ok, val = add_step("Dispatch('SldWorks.Application')",
                       lambda: client.Dispatch("SldWorks.Application"))
    app = val if ok else None
    if app is None:
        ok, val = add_step("Dispatch('SldWorks.Application.32')",
                           lambda: client.Dispatch("SldWorks.Application.32"))
        app = val if ok else None
    if app is None:
        # Fallback: launch the exe, wait, then attach through the ROT.
        def launch():
            import subprocess
            exe = r"D:\sw\SOILDWORKS Crop\SOLIDWORKS\SLDWORKS.exe"
            p = subprocess.Popen([exe])
            return {"pid": p.pid}
        add_step("launch SLDWORKS.exe manually", launch)
        time.sleep(30)
        add_step("list SLDWORKS processes (after launch)", list_sw_processes)
        ok, val = add_step("GetActiveObject('SldWorks.Application')",
                           lambda: client.GetActiveObject("SldWorks.Application"))
        app = val if ok else None
    post_procs = list_sw_processes()
    log("SLDWORKS pids: before=%r after=%r" % (pre_procs, post_procs))

    if app is None:
        log("!! no SW COM application object -> abort modeling probe")
        finalize("no_com_app")
        stop_flag.set()
        return

    def set_visible():
        app.Visible = True
        return app.Visible
    add_step("app.Visible = True", set_visible)

    # main window only exists once the app is visible (COM start is headless)
    add_step("wait for SW UI ready", lambda: wait_for_sw_ready(90, 4.0, required=False))

    for attr in ("RevisionNumber", "GetExecutablePath", "GetProcessID"):
        add_step("app.%s" % attr, lambda a=attr: sprop(app, a))
    add_step("app.GetBuildNumbers()", lambda: app.GetBuildNumbers(False, False))

    def close_docs():
        return app.CloseAllDocuments(True)
    add_step("CloseAllDocuments(discard existing)", close_docs)

    ok_tpl, tpl = add_step("resolve part template", lambda: default_part_template(app))
    if not ok_tpl:
        tpl = PART_TEMPLATE_CANDIDATES[0]
    log("   using template: %r" % tpl)

    def new_part():
        # NOTE: app.GetDocumentTemplate(1, "", 0, 0, 0) was tried first and
        # blocked for >150 s while SW was still booting -> deprecated.
        r = app.NewDocument(tpl, 0, 0, 0)
        log("   NewDocument -> %r" % (r,))
        doc = app.ActiveDoc
        if doc is None:
            raise RuntimeError("NewDocument returned but ActiveDoc is None")
        return "ActiveDoc title=%r" % (sprop(doc, "GetTitle"),)
    ok_nd, nd = add_step("NewDocument(part template)", new_part)
    if not ok_nd:
        finalize("new_document_failed")
        stop_flag.set()
        return

    model = app.ActiveDoc
    add_step("ActiveDoc.GetPathName()", lambda: sprop(model, "GetPathName"))

    ok_box, _box = add_step("sketch + extrude 100x60x20 mm box",
                            lambda: make_box(model, 100, 60, 20))
    add_step("ShowNamedView2(*Isometric)", lambda: model.ShowNamedView2("*Isometric", 7))
    add_step("ViewZoomtofit2", lambda: model.ViewZoomtofit2())

    if ok_box:
        add_step("save box.SLDPRT",
                 lambda: save_native(model, os.path.join(PROBE_DIR, "box.SLDPRT")))
        add_step("export box.STEP",
                 lambda: export_foreign(model, os.path.join(PROBE_DIR, "box.STEP")))
        add_step("export box.STL",
                 lambda: export_foreign(model, os.path.join(PROBE_DIR, "box.STL")))
        add_step("SaveBMP 800x600",
                 lambda: model.SaveBMP(os.path.join(PROBE_DIR, "box.bmp"), 800, 600))

    add_step("CloseAllDocuments(discard)", close_docs)
    add_step("ExitApp", lambda: app.ExitApp())
    time.sleep(3)
    remain = list_sw_processes()
    add_step("list SLDWORKS processes (after exit)", lambda: remain)
    if remain:
        def kill_leftover():
            import subprocess
            subprocess.run(["taskkill", "/F", "/IM", "SLDWORKS.exe"], capture_output=True)
            return list_sw_processes()
        add_step("taskkill leftover SLDWORKS", kill_leftover)

    files = {}
    for fn in ("box.SLDPRT", "box.STEP", "box.STL", "box.bmp"):
        p = os.path.join(PROBE_DIR, fn)
        good, sz = file_ok(p)
        files[fn] = {"exists": os.path.isfile(p), "size": sz}
    add_step("verify output files", lambda: files)

    def inspect_outputs():
        info = {}
        sp = os.path.join(PROBE_DIR, "box.STEP")
        if os.path.isfile(sp):
            with open(sp, "rb") as f:
                info["step_head"] = f.read(100).decode("latin-1", "replace").strip()
        st = os.path.join(PROBE_DIR, "box.STL")
        if os.path.isfile(st):
            with open(st, "rb") as f:
                head = f.read(200)
            info["stl_head"] = head[:80].decode("latin-1", "replace")
            info["stl_ascii"] = head[:5].lower() == b"solid"
        return info
    add_step("inspect STEP/STL headers", inspect_outputs)

    finalize("done")
    stop_flag.set()
    log("probe finished, total %.1fs" % (time.time() - T0))


if __name__ == "__main__":
    main()
