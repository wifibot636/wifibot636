import io
src = r"E:\6_harness\car-edc\hw\_probe\build11.js"
dst = r"E:\6_harness\car-edc\hw\_probe\build12.js"
s = io.open(src, encoding="utf-8").read()
old = "USBC: 'USB-TYPE_C16P沉',"
new = "USBC: 'TYPE-C16PIN母座 板上四脚三次molding',"
if old not in s:
    raise SystemExit("MISS USBC")
s = s.replace(old, new)
s = s.replace("_sch_v0.3", "_sch_v0.3")  # exports keep v0.3 naming per Lead
io.open(dst, "w", encoding="utf-8", newline="\n").write(s)
print("written", len(s))
