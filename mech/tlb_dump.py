# -*- coding: utf-8 -*-
"""Dump exact method signatures from the SolidWorks type library.

Late-bound Python COM cannot guess SW call signatures (optional/out params
raise "wrong number of arguments"), so read them from sldworks.tlb.

Usage:
  python tlb_dump.py                 # list interface names containing feature/sketch
  python tlb_dump.py IFeatureManager ISldWorks Extension
"""
import sys

TLB = r"D:\sw\SOILDWORKS Crop\SOLIDWORKS\sldworks.tlb"

VT = {0: "void", 1: "null", 2: "i2", 3: "int", 4: "single", 5: "double", 6: "currency",
      7: "date", 8: "BSTR", 9: "IDispatch", 10: "error", 11: "bool", 12: "VARIANT",
      13: "IUnknown", 14: "decimal", 16: "i1", 17: "ui1", 18: "ui2", 19: "ui4",
      20: "i8", 21: "ui8", 22: "int_ptr", 23: "uint_ptr", 24: "void", 25: "hresult",
      26: "ptr", 27: "safearray", 28: "carray", 29: "userdef"}


def tdesc_str(td):
    if td is None:
        return "?"
    try:
        vt = td.vt
    except Exception:
        return "?"
    base = VT.get(vt, "vt%d" % vt)
    if vt == 26:
        return tdesc_str(getattr(td, "desc", None)) + "*"
    if vt == 29:
        try:
            return "userdef(%r)" % (td.desc,)[:60]
        except Exception:
            return "userdef"
    return base


def main():
    import pythoncom
    tlb = pythoncom.LoadTypeLib(TLB)
    n = tlb.GetTypeInfoCount()
    print("type count:", n)
    if len(sys.argv) < 2:
        for i in range(n):
            try:
                nm = tlb.GetDocumentation(i)[0]
            except Exception:
                continue
            low = nm.lower()
            if "feature" in low or "sketch" in low or low in ("extension", "sldworks", "modeldoc2"):
                print(i, nm)
        return
    wanted = set(w.lower() for w in sys.argv[1:])
    for i in range(n):
        try:
            name = tlb.GetDocumentation(i)[0]
        except Exception:
            continue
        if name.lower() not in wanted:
            continue
        ti = tlb.GetTypeInfo(i)
        if not ti:
            continue
        ta = ti.GetTypeAttr()
        print("=" * 78)
        print("interface %s  (cFuncs=%d)" % (name, ta.cFuncs))
        for f in range(ta.cFuncs):
            try:
                fd = ti.GetFuncDesc(f)
            except Exception as e:
                print("  cannot read func", f, e)
                continue
            try:
                names = ti.GetNames(fd.memid)
            except Exception:
                names = []
            mname = names[0] if names else "?[%d]" % f
            pnames = names[1:]
            argtypes = []
            try:
                for ad in fd.args:
                    argtypes.append(tdesc_str(ad[0] if isinstance(ad, tuple) else ad))
            except Exception:
                argtypes = ["?"] * fd.cParams
            flags = ""
            try:
                pp = [int(x) for x in fd.args[0]] if False else None
            except Exception:
                pass
            # param flags: FUNCDESC.args is a tuple of (ELEMDESC, PARAMFLAG int)
            pflags = []
            try:
                for ad in fd.args:
                    if isinstance(ad, tuple) and len(ad) > 1:
                        pflags.append(int(ad[1]))
                    else:
                        pflags.append(0)
            except Exception:
                pflags = [0] * fd.cParams
            params = []
            for k in range(fd.cParams):
                nm = pnames[k] if k < len(pnames) else "p%d" % k
                ty = argtypes[k] if k < len(argtypes) else "?"
                pf = pflags[k] if k < len(pflags) else 0
                tag = ""
                if pf & 0x02:
                    tag += "out"
                if pf & 0x04:
                    tag += "|in"
                if pf & 0x08:
                    tag += "|opt"
                if pf & 0x10:
                    tag += "|ret"
                params.append("%s:%s%s" % (nm, ty, ("[%s]" % tag) if tag else ""))
            print("  %-34s (%d params, %d optional) -> %s" % (
                mname, fd.cParams, getattr(fd, "cParamsOpt", -1), tdesc_str(getattr(fd, "elemdescFunc", None))))
            print("      " + ", ".join(params))


if __name__ == "__main__":
    main()
