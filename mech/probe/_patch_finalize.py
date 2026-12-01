import io

P = r"E:\6_harness\car-edc\mech\meshgen.py"
s = io.open(P, encoding="utf-8").read()

NEW = '''def _edge_map(tri, q=1e4):
    from collections import defaultdict
    qs = np.round(np.asarray(tri, dtype=np.float64).reshape(-1, 3) * q).astype(np.int64)
    v = qs.reshape(-1, 3, 3)
    und = defaultdict(list)
    for ti in range(len(v)):
        for k in range(3):
            a = tuple(int(x) for x in v[ti][k])
            b = tuple(int(x) for x in v[ti][(k + 1) % 3])
            und[(a, b) if a <= b else (b, a)].append((ti, a, b))
    return und


def dedupe_faces(tri):
    """Drop repeated faces that share the very same vertex set."""
    from collections import Counter
    tri = np.asarray(tri, dtype=np.float64)
    q = np.round(tri.reshape(-1, 3) * 1e4).astype(np.int64).reshape(-1, 3, 3)
    seen = set()
    keep = []
    for ti in range(len(tri)):
        keys = tuple(sorted(tuple(int(x) for x in q[ti][k]) for k in range(3)))
        if keys in seen:
            continue
        seen.add(keys)
        keep.append(ti)
    return tri[keep]


def fill_holes(tri):
    """Close small boundary loops (left over by weld/heal) with triangle fans."""
    tri = np.asarray(tri, dtype=np.float64)
    und = _edge_map(tri)
    boundary = [v[0] for v in und.values() if len(v) == 1]
    if not boundary:
        return tri
    nxt = {}
    for _ti, a, b in boundary:
        nxt[a] = b
    loops = []
    used = set()
    for start in list(nxt.keys()):
        if start in used:
            continue
        loop = [start]
        used.add(start)
        cur = nxt.get(start)
        while cur is not None and cur not in used and cur != start:
            loop.append(cur)
            used.add(cur)
            cur = nxt.get(cur)
        if len(loop) >= 3 and cur == start:
            loops.append(loop)
    if not loops:
        return tri
    extra = []
    scale = 1e-4
    for loop in loops:
        pts = np.array(loop, dtype=np.float64) * scale
        cen = pts.mean(axis=0)
        n = len(pts)
        for i in range(n):
            a = pts[i]
            b = pts[(i + 1) % n]
            extra.append((cen, b, a))
    if not extra:
        return tri
    out = np.concatenate([tri, np.asarray(extra, dtype=np.float64)], axis=0)
    return out


def finalize(tris):
    """Weld -> heal -> dedupe -> heal -> fill holes -> dedupe."""
    tri = weld_tris(np.asarray(tris, dtype=np.float64), 1e-4)
    tri = heal_mesh(tri, tol=3e-4, max_pass=24)
    tri = dedupe_faces(tri)
    tri = heal_mesh(tri, tol=1e-6, max_pass=16)
    tri = fill_holes(tri)
    tri = dedupe_faces(tri)
    tri = weld_tris(tri, 1e-4)
    return tri


'''

anchor = "# ------------------------------------------------------------------- reports"
i = s.index(anchor)
s = s[:i] + NEW + s[i:]
s = s.replace("    welded = weld_tris(arr, weld)\n    return heal_mesh(welded)",
              "    welded = weld_tris(arr, weld)\n    return finalize(welded)")
s = s.replace('"heal_mesh", "snap"]', '"heal_mesh", "snap", "finalize", "fill_holes",\n           "dedupe_faces"]')
io.open(P, "w", encoding="utf-8").write(s)
print("patched", len(s))
