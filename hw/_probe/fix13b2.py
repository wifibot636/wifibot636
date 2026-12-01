import io
p = r"E:\6_harness\car-edc\hw\_probe\build13b.js"
lines = io.open(p, encoding="utf-8").read().split("\n")
# lines list 0-based: delete old inner const BLOCKS block lines 205..214 (1-based) and keep placement loop (177-202)
s = "\n".join(lines)
i2 = s.index("  const BLOCKS = [")
end = s.index("  ];", i2) + len("  ];")
seg = s[i2:end]
assert "blockOf" not in seg and "SW6" in seg
s = s[:i2] + s[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("removed inner decl bytes:", len(s), "count:", s.count("const BLOCKS = ["))