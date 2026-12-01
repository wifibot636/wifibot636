import io

P = r"E:\6_harness\car-edc\mech\meshgen.py"
s = io.open(P, encoding="utf-8").read()

start = s.index("def fix_tjunctions(")
end = s.index("# ------------------------------------------------------------------- reports")

NEW = '''def heal_mesh(tris, tol=1e-6, max_pass=16):
    """Make a banded mesh conforming by splitting open edges at interior vertices.

    A T-junction is an edge used by only one triangle while the neighbouring
    band uses two shorter edges through a vertex that lies on it.  Every such
    open edge is split at the vertices sitting on it; because the split table is
    keyed by the undirected edge, all incident triangles split identically and
    the mesh becomes closed after a few passes.
    """
    from scipy.spatial import cKDTree
    from collections import defaultdict

    tri = weld_tris(np.asarray(tris, dtype=np.float64), 1e-4)
    for _pass in range(max_pass):
        if len(tri) == 0:
            break
        verts = np.unique(tri.reshape(-1, 3), axis=0)
        tree = cKDTree(verts[:, :2])
        e2t = defaultdict(list)
        for ti, t in enumerate(tri):
            for k in range(3):
                a = (float(t[k][0]), float(t[k][1]), float(t[k][2]))
                b = (float(t[(k + 1) % 3][0]), float(t[(k + 1) % 3][1]),
                     float(t[(k + 1) % 3][2]))
                e2t[(a, b) if a <= b else (b, a)].append(ti)
        open_edges = [e for e, tl in e2t.items() if len(tl) != 2]
        if not open_edges:
            break
        split = {}
        for a, b in open_edges:
            A = np.array(a, dtype=np.float64)
            B = np.array(b, dtype=np.float64)
            d = B - A
            L2 = float(d[0] * d[0] + d[1] * d[1])
            if L2 < 1e-12:
                continue
            cand = []
            for i in tree.query_ball_point(((A[0] + B[0]) * 0.5, (A[1] + B[1]) * 0.5),
                                           float(np.sqrt(L2)) * 0.5 + tol):
                v = verts[i]
                tt = ((v[0] - A[0]) * d[0] + (v[1] - A[1]) * d[1]) / L2
                if tt <= 1e-7 or tt >= 1.0 - 1e-7:
                    continue
                if abs(A[0] + d[0] * tt - v[0]) > tol or abs(A[1] + d[1] * tt - v[1]) > tol:
                    continue
                if abs(A[2] + (B[2] - A[2]) * tt - v[2]) > tol:
                    continue
                cand.append((tt, (float(v[0]), float(v[1]), float(v[2]))))
            if cand:
                split[(a, b) if a <= b else (b, a)] = sorted(cand)
        if not split:
            break
        out = []
        for t in tri:
            hit = None
            for k in range(3):
                a = (float(t[k][0]), float(t[k][1]), float(t[k][2]))
                b = (float(t[(k + 1) % 3][0]), float(t[(k + 1) % 3][1]),
                     float(t[(k + 1) % 3][2]))
                key = (a, b) if a <= b else (b, a)
                if key in split:
                    hit = (k, split[key])
                    break
            if hit is None:
                out.append(t)
                continue
            k, cand = hit
            p = t[k]
            q = t[(k + 1) % 3]
            r = t[(k + 2) % 3]
            prev = np.array(p, dtype=np.float64)
            for _tt, v in cand:
                out.append(np.array([prev, np.array(v), r], dtype=np.float64))
                prev = np.array(v, dtype=np.float64)
            out.append(np.array([prev, q, r], dtype=np.float64))
        tri = weld_tris(np.asarray(out, dtype=np.float64), 1e-4)
    return tri


'''

s = s[:start] + NEW + s[end:]
s = s.replace("return fix_tjunctions(welded)", "return heal_mesh(welded)")
s = s.replace('"weld_tris", "bbox", "volume", "edge_stats", "triangulate2d"]',
              '"weld_tris", "bbox", "volume", "edge_stats", "triangulate2d",\n           "heal_mesh", "snap"]')
io.open(P, "w", encoding="utf-8").write(s)
print("patched", len(s))
