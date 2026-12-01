import io
p = r"E:\6_harness\car-edc\hw\_probe\cleanup_pages.js"
s = io.open(p, encoding="utf-8").read().replace("await sleep(1500);", "await new Promise(r => setTimeout(r, 1500));")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")