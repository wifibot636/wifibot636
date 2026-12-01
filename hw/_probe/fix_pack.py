import io
p=r"pcb_pack.js"
s=io.open(p,encoding="utf-8").read()
# replace occupancy bookkeeping: map ref -> rect index
s=s.replace("const occupied = [];","const occupied = [];\nconst rectIdx = {};")
s=s.replace("""  if (BIG[d]) {
    const [hx, hy] = BIG[d];
    occupied.push({ x0: x - hx - 0.45, x1: x + hx + 0.45, y0: y - hy - 0.45, y1: y + hy + 0.45 });
  } else {
    const [hx, hy] = halfOf(d);
    occupied.push({ x0: x - hx - 0.35, x1: x + hx + 0.35, y0: y - hy - 0.35, y1: y + hy + 0.35 });
  }""",
"""  const [hx, hy] = BIG[d] || halfOf(d);
  const pad = BIG[d] ? 0.45 : 0.35;
  rectIdx[d] = occupied.length;
  occupied.push({ x0: x - hx - pad, x1: x + hx + pad, y0: y - hy - pad, y1: y + hy + pad });""")
s=s.replace("""  const selfIdx = occupied.findIndex(o => Math.abs((o.x0 + o.x1) / 2 - cx) < 0.05 && Math.abs((o.y0 + o.y1) / 2 - cy) < 0.05);
  let self = null;
  if (selfIdx >= 0) { self = occupied[selfIdx]; occupied.splice(selfIdx, 1); }""",
"""  const selfIdx = rectIdx[d];
  let self = null;
  if (selfIdx !== undefined) { self = occupied[selfIdx]; occupied[selfIdx] = { x0: 1e9, x1: 1e9, y0: 1e9, y1: 1e9 }; }""")
s=s.replace("""  if (!best) {
    out.skipped.push(d);
    if (self) occupied.push(self);
    continue;
  }
  occupied.push({ x0: best[0] - hx - 0.3, x1: best[0] + hx + 0.3, y0: best[1] - hy - 0.3, y1: best[1] + hy + 0.3 });""",
"""  if (!best) {
    out.skipped.push(d);
    if (self) occupied[rectIdx[d]] = self;
    continue;
  }
  occupied[rectIdx[d]] = { x0: best[0] - hx - 0.3, x1: best[0] + hx + 0.3, y0: best[1] - hy - 0.3, y1: best[1] + hy + 0.3 };""")
io.open(p,"w",encoding="utf-8").write(s)
print("patched pack script")