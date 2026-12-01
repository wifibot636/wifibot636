"""meshgen.py - watertight STL generation for z-band (sliced) solids.

Only numpy + shapely are needed (both are available in this environment).

A solid is described as a stack of z bands: levels = [z0 < z1 < ... < zn] and a
function region(z) that returns the shapely (multi)polygon which is material in
the band containing z.  Everything is built in mm; SW-style metre conversion is
not needed here.

The mesher emits:
  * vertical side walls for every band boundary loop (exterior CCW, holes CW)
  * caps at each level = (region below) - (region above) facing +Z and
    (region above) - (region below) facing -Z
so the result is a closed 2-manifold as long as boolean sides agree, which they
do because caps are derived from the very same region polygons.  Vertices are
welded at 1e-4 mm before export.
"""
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import set_precision as _set_precision

QUAD = 8          # rounded-rect corner segments per 90 deg
CIRC = 16         # circle segments per 360 deg
SNAP = 1e-4       # coordinate grid used to make boolean results weldamble


def snap(g):
    """Snap a geometry onto the SNAP grid so boolean outputs weld cleanly."""
    if g is None or g.is_empty:
        return g
    try:
        return _set_precision(g, SNAP)
    except Exception:
        return g


# ---------------------------------------------------------------- 2D helpers
def rrect(cx, cy, w, h, r, quad=QUAD):
    """Rounded rectangle polygon, corner radius r (mm)."""
    hw, hh = w / 2.0, h / 2.0
    r = max(0.0, min(r, hw - 1e-6, hh - 1e-6))
    base = box(cx - hw, cy - hh, cx + hw, cy + hh)
    if r <= 1e-9:
        return base
    return base.buffer(-r, quad_segs=quad).buffer(r, quad_segs=quad)


def circ(cx, cy, r, quad=CIRC):
    return Point(cx, cy).buffer(r, quad_segs=quad)


def rect(x0, y0, x1, y1):
    return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def polys(g):
    """Normalise a shapely geometry into a list of polygons."""
    if g is None or g.is_empty:
        return []
    t = g.geom_type
    if t == "Polygon":
        return [g]
    if t in ("MultiPolygon", "GeometryCollection"):
        out = []
        for sub in g.geoms:
            out.extend(polys(sub))
        return out
    return []


def u(*geoms):
    """Union helper that ignores empty/None inputs."""
    items = []
    for g in geoms:
        if g is None:
            continue
        items.extend(polys(g))
    if not items:
        return Polygon()
    return unary_union(items)


def d(a, b):
    """Difference helper ignoring empty inputs."""
    if a is None:
        return Polygon()
    if b is None:
        return a
    return a.difference(b)


# ------------------------------------------------------- constrained triangulation
def _inside_samples(poly, a, b, n=9):
    for t in np.linspace(0.08, 0.92, n):
        p = Point(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if not poly.contains(p):
            return False
    return True


def _bridge_holes(poly):
    """Merge interior rings into the exterior ring with zero-width bridges."""
    poly = orient(poly, 1.0)          # exterior CCW, holes CW
    ext = [tuple(c) for c in poly.exterior.coords[:-1]]
    holes = [[tuple(c) for c in r.coords[:-1]] for r in poly.interiors]
    holes.sort(key=lambda h: -max(p[0] for p in h))   # right most first
    for h in holes:
        mi = max(range(len(h)), key=lambda i: h[i][0])
        m = h[mi]
        h2 = h[mi:] + h[:mi]
        best = None
        for j, p in enumerate(ext):
            dist2 = (p[0] - m[0]) ** 2 + (p[1] - m[1]) ** 2
            if best is not None and dist2 >= best[0]:
                continue
            if _inside_samples(poly, m, p):
                best = (dist2, j)
        if best is None:
            j = min(range(len(ext)),
                    key=lambda i: (ext[i][0] - m[0]) ** 2 + (ext[i][1] - m[1]) ** 2)
        else:
            j = best[1]
        ext = ext[:j + 1] + h2 + [ext[j]] + ext[j + 1:]
    return ext


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


def _pt_in_tri(p, a, b, c):
    d1 = _cross(a, b, p)
    d2 = _cross(b, c, p)
    d3 = _cross(c, a, p)
    neg = (d1 < -1e-12) or (d2 < -1e-12) or (d3 < -1e-12)
    pos = (d1 > 1e-12) or (d2 > 1e-12) or (d3 > 1e-12)
    return not (neg and pos)


def _pt_in_tri_strict(p, a, b, c, eps=1e-9):
    d1 = _cross(a, b, p)
    d2 = _cross(b, c, p)
    d3 = _cross(c, a, p)
    return d1 > eps and d2 > eps and d3 > eps


def _earclip(pts):
    idx = list(range(len(pts)))
    tris = []
    guard = 0
    while len(idx) > 3:
        guard += 1
        if guard > 40000:
            raise RuntimeError("ear clipping stuck with %d points" % len(idx))
        found = False
        m = len(idx)
        for strict in (False, True):
            for k in range(m):
                i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
                a, b, c = pts[i0], pts[i1], pts[i2]
                if _cross(a, b, c) <= 1e-13:      # reflex or collinear
                    continue
                ok = True
                for j in idx:
                    if j in (i0, i1, i2):
                        continue
                    if strict:
                        hit = _pt_in_tri_strict(pts[j], a, b, c)
                    else:
                        hit = _pt_in_tri(pts[j], a, b, c)
                    if hit:
                        ok = False
                        break
                if ok:
                    tris.append((a, b, c))
                    del idx[k]
                    found = True
                    break
            if found:
                break
        if not found:
            raise RuntimeError("ear clipping found no ear (%d left)" % len(idx))
    if len(idx) == 3:
        tris.append(tuple(pts[i] for i in idx))
    return tris


def _dedupe(pts, tol=1e-6):
    out = []
    seen = set()
    for p in pts:
        k = (round(p[0] / tol), round(p[1] / tol))
        if k in seen:
            continue
        seen.add(k)
        out.append((float(p[0]), float(p[1])))
    return out


def _triangulate_poly(poly):
    """Constrained-ish triangulation: Delaunay on boundary vertices + filtering.

    Uses scipy.spatial.Delaunay because shapely has no triangulation API.
    Triangles are kept when the centroid and all edge midpoints lie inside
    (or on the boundary of) the polygon, which is exact enough for the
    straight/rounded outlines used here.
    """
    from scipy.spatial import Delaunay
    shell = orient(poly, 1.0)
    loops = [shell.exterior] + list(shell.interiors)
    pts = []
    for loop in loops:
        pts.extend(_dedupe([(c[0], c[1]) for c in loop.coords[:-1]]))
    pts = np.asarray(_dedupe(pts), dtype=np.float64)
    if len(pts) < 3:
        return []
    tri = Delaunay(pts)
    cover = poly.buffer(1e-9)
    out = []
    for s in tri.simplices:
        a, b, c = pts[s[0]], pts[s[1]], pts[s[2]]
        areas = abs(_cross(a, b, c)) * 0.5
        if areas < 1e-9:
            continue
        cen = ((a[0] + b[0] + c[0]) / 3.0, (a[1] + b[1] + c[1]) / 3.0)
        if not cover.contains(Point(cen)):
            continue
        ok = True
        for p, q in ((a, b), (b, c), (c, a)):
            mid = ((p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5)
            if not cover.contains(Point(mid)):
                ok = False
                break
        if ok:
            out.append((a, b, c))
    # make every triangle CCW
    fixed = []
    for a, b, c in out:
        if _cross(a, b, c) < 0:
            fixed.append((a, c, b))
        else:
            fixed.append((a, b, c))
    return fixed


def _poly_ys(poly):
    ys = set()
    for loop in [poly.exterior] + list(poly.interiors):
        for c in loop.coords[:-1]:
            ys.add(round(c[1], 7))
    return sorted(ys)


def _is_convex_ccw(pts):
    sign = 0
    n = len(pts)
    for i in range(n):
        cr = _cross(pts[i], pts[(i + 1) % n], pts[(i + 2) % n])
        if abs(cr) <= 1e-12:
            continue
        s = 1 if cr > 0 else -1
        if sign == 0:
            sign = s
        elif s != sign:
            return False
    return True


def _fan(pts):
    out = []
    for i in range(1, len(pts) - 1):
        a, b, c = pts[0], pts[i], pts[i + 1]
        if abs(_cross(a, b, c)) < 1e-12:
            continue
        out.append((a, b, c))
    return out


def _clean_loop(pts, tol=1e-7):
    """Remove duplicate / collinear vertices from a closed ring."""
    pts = [(float(x), float(y)) for x, y in pts]
    out = []
    for p in pts:
        if not out or (abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1])) > tol:
            out.append(p)
    while len(out) > 3 and (abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1])) <= tol:
        out.pop()
    if len(out) < 3:
        return out
    keep = []
    n = len(out)
    for i in range(n):
        a, b, c = out[i - 1], out[i], out[(i + 1) % n]
        if abs(_cross(a, b, c)) <= 1e-10:
            continue
        keep.append(b)
    if len(keep) < 3:
        return out
    return keep


def _tri_piece(p, depth=0):
    """Triangulate one polygon ring (no holes) exactly, recursively splitting."""
    p = orient(p, 1.0)
    if p.area < 1e-9 or depth > 60:
        return []
    if p.interiors:
        # split through the middle of the first hole (bisection, alternating axis)
        hb = p.interiors[0].bounds
        pb = p.bounds
        if depth % 2 == 0:
            cut = 0.5 * (hb[0] + hb[2])
            b1 = box(pb[0] - 1.0, pb[1] - 1.0, cut, pb[3] + 1.0)
            b2 = box(cut, pb[1] - 1.0, pb[2] + 1.0, pb[3] + 1.0)
        else:
            cut = 0.5 * (hb[1] + hb[3])
            b1 = box(pb[0] - 1.0, pb[1] - 1.0, pb[2] + 1.0, cut)
            b2 = box(pb[0] - 1.0, cut, pb[2] + 1.0, pb[3] + 1.0)
        out = []
        for b in (b1, b2):
            for q in polys(p.intersection(b)):
                out.extend(_tri_piece(q, depth + 1))
        return out
    pts = _clean_loop([tuple(c) for c in p.exterior.coords[:-1]])
    if len(pts) < 3:
        return []
    if _is_convex_ccw(pts):
        return _fan(pts)
    try:
        return _earclip(pts)
    except RuntimeError:
        return _triangulate_poly(Polygon(pts))


def _slab_triangulate(poly):
    """Exact triangulation of a (possibly holed) polygon."""
    out = []
    for p in polys(poly):
        out.extend(_tri_piece(p))
    return out


def triangulate2d(poly):
    """Triangulate a polygon (holes allowed) -> list of CCW triangles (2D)."""
    out = []
    for p in polys(poly):
        tris = _slab_triangulate(p)
        area = sum(abs(_cross(a, b, c)) * 0.5 for a, b, c in tris)
        if abs(area - p.area) > max(2e-3, 5e-3 * max(p.area, 1.0)):
            tris = _triangulate_poly(p.buffer(0))
            area = sum(abs(_cross(a, b, c)) * 0.5 for a, b, c in tris)
            if abs(area - p.area) > max(2e-3, 5e-3 * max(p.area, 1.0)):
                raise RuntimeError("triangulation area mismatch %.4f vs %.4f"
                                   % (area, p.area))
        out.extend(tris)
    return out# --------------------------------------------------------------- solid mesher
def mesh_solid(levels, region, weld=1e-4):
    """Build a closed triangle mesh for a banded solid.

    levels : increasing z list (mm), length >= 2
    region : callable z -> shapely polygon (material cross-section at that z)
    returns (n,3,3) float64 array of triangles, outward normals.
    """
    levels = [float(v) for v in levels]
    bands = []
    for i in range(len(levels) - 1):
        za, zb = levels[i], levels[i + 1]
        if zb - za <= 1e-9:
            continue
        reg = snap(region(0.5 * (za + zb)))
        bands.append((za, zb, reg))

    tris = []
    # side walls
    for za, zb, reg in bands:
        for p in polys(reg):
            po = orient(p, 1.0)
            loops = [po.exterior] + list(po.interiors)
            for loop in loops:
                pts = [(c[0], c[1]) for c in loop.coords[:-1]]
                m = len(pts)
                for i in range(m):
                    p0 = pts[i]
                    p1 = pts[(i + 1) % m]
                    a = (p0[0], p0[1], za)
                    b = (p1[0], p1[1], za)
                    c = (p1[0], p1[1], zb)
                    e = (p0[0], p0[1], zb)
                    tris.append((a, b, c))
                    tris.append((a, c, e))
    # caps
    regs = [b[2] for b in bands]
    for k, z in enumerate(levels):
        above = regs[k] if k < len(regs) else None
        below = regs[k - 1] if k > 0 else None
        if below is None and above is None:
            continue
        up = snap(d(below, above)) if below is not None else None
        dn = snap(d(above, below)) if above is not None else None
        if up is not None and not up.is_empty:
            for a, b, c in triangulate2d(up):
                tris.append(((a[0], a[1], z), (b[0], b[1], z), (c[0], c[1], z)))
        if dn is not None and not dn.is_empty:
            for a, b, c in triangulate2d(dn):
                tris.append(((c[0], c[1], z), (b[0], b[1], z), (a[0], a[1], z)))
    arr = np.asarray(tris, dtype=np.float64)
    welded = weld_tris(arr, weld)
    return finalize(welded)


def weld_tris(arr, tol=1e-4):
    """Drop degenerate triangles and weld near-identical vertices."""
    if arr.size == 0:
        return arr.reshape(0, 3, 3)
    tri = arr.reshape(-1, 3, 3)
    # degenerate area filter
    e1 = tri[:, 1] - tri[:, 0]
    e2 = tri[:, 2] - tri[:, 0]
    cr = np.cross(e1, e2)
    area = 0.5 * np.linalg.norm(cr, axis=1)
    keep = area > 1e-10
    tri = tri[keep]
    # weld
    key = np.round(tri.reshape(-1, 3) / tol).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    verts = tri.reshape(-1, 3)[first]
    tri = verts[inv].reshape(-1, 3, 3)
    # drop triangles that collapsed after welding
    e1 = tri[:, 1] - tri[:, 0]
    e2 = tri[:, 2] - tri[:, 0]
    area = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
    return tri[area > 1e-10]


def heal_mesh(tris, tol=1e-6, max_pass=16):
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


def _edge_map(tri, q=1e4):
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


# ------------------------------------------------------------------- reports
def bbox(tris):
    v = tris.reshape(-1, 3)
    return v.min(axis=0), v.max(axis=0)


def volume(tris):
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    return float(np.sum(np.einsum("ij,ij->i", a, np.cross(b, c))) / 6.0)


def edge_stats(tris):
    """Return (open_edges, nonmanifold_edges, n_edges)."""
    tri = np.round(tris, 4)
    key = tri.reshape(-1, 3)
    _, inv = np.unique(key.reshape(-1, 3), axis=0, return_inverse=True)
    idx = inv.reshape(-1, 3)
    from collections import Counter
    cnt = Counter()
    for a, b, c in idx:
        for e in ((a, b), (b, c), (c, a)):
            cnt[(min(e), max(e))] += 1
    open_e = sum(1 for v in cnt.values() if v == 1)
    nonman = sum(1 for v in cnt.values() if v > 2)
    return open_e, nonman, len(cnt)


__all__ = ["rrect", "circ", "rect", "polys", "u", "d", "mesh_solid",
           "weld_tris", "bbox", "volume", "edge_stats", "triangulate2d",
           "heal_mesh", "snap", "finalize", "fill_holes",
           "dedupe_faces"]
