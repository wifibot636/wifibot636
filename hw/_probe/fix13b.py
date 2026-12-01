import io
p = r"E:\6_harness\car-edc\hw\_probe\build13b.js"
s = io.open(p, encoding="utf-8").read()
print("BLOCKS decl count:", s.count("const BLOCKS = ["))
i1 = s.index("const BLOCKS = [")
i2 = s.index("const BLOCKS = [", i1+1)
end = s.index("const blockOf = {};", i2)
end = s.index("blockOf[r] = b[0];", end) + len("blockOf[r] = b[0];")
s = s[:i2] + s[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("now count:", s.count("const BLOCKS = ["), "bytes:", len(s))