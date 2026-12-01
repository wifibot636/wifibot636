# -*- coding: utf-8 -*-
"""Minimal STL geometry utilities (numpy only).

Used to verify what SolidWorks actually produced: bounding box, signed
volume, watertightness (every edge shared by exactly two triangles),
connected components and point-membership tests.  All units are mm.
"""
import struct
import numpy as np


def read_stl(path):
    """Return triangles as float64 array (n, 3, 3)."""
    with open(path, "rb") as f:
        head = f.read(84)
        if len(head) < 84:
            raise ValueError("file too short: %s" % path)
        if head[:5].lower() == b"solid" and b"facet" in head[:400].lower():
            # ascii
            txt = open(path, "r", errors="replace").read()
            verts = []
            for line in txt.splitlines():
                s = line.strip()
                if s.startswith("vertex"):
                    p = s.split()
                    verts.append((float(p[1]), float(p[2]), float(p[3])))
            n = len(verts) // 3
            return np.array(verts[: n * 3], dtype=np.float64).reshape(n, 3, 3)
        ntri = struct.unpack("<I", head[80:84])[0]
        raw = f.read(ntri * 50)
        if len(raw) < ntri * 50:
            raise ValueError("truncated STL: %s" % path)
        data = np.frombuffer(raw, dtype=np.uint8).reshape(ntri, 50)
        tri = data[:, 12:48].copy().view("<f4").astype(np.float64).reshape(ntri, 3, 3)
        return tri


def bbox(tris):
    pts = tris.reshape(-1, 3)
    return pts.min(axis=0), pts.max(axis=0)


def volume(tris):
    """Signed volume via divergence theorem (positive for outward normals)."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0)


def _edge_keys(tris):
    """Return canonical vertex-pair keys per triangle edge (quantized)."""
    q = np.round(np.asarray(tris, dtype=np.float64).reshape(-1, 3) * 1e4).astype(np.int64)
    v = q.reshape(-1, 3, 3)
    a = v[:, [0, 1, 2], :]
    b = v[:, [1, 2, 0], :]
    order = (a[:, :, 0] < b[:, :, 0]) | (
        (a[:, :, 0] == b[:, :, 0]) & (
            (a[:, :, 1] < b[:, :, 1]) | (
                (a[:, :, 1] == b[:, :, 1]) & (a[:, :, 2] <= b[:, :, 2]))))
    lo = np.where(order[:, :, None], a, b)
    hi = np.where(order[:, :, None], b, a)
    return np.concatenate([lo.reshape(-1, 3), hi.reshape(-1, 3)], axis=1)


def watertight_stats(tris, tol=1e-4):
    """Count edges used once (boundary) and more than twice (non-manifold)."""
    keys = _edge_keys(tris)
    uniq, counts = np.unique(keys, axis=0, return_counts=True)
    return {
        "n_tri": int(len(tris)),
        "n_edges": int(len(uniq)),
        "open_edges": int((counts == 1).sum()),
        "nonmanifold_edges": int((counts > 2).sum()),
        "watertight": bool((counts == 1).sum() == 0 and (counts > 2).sum() == 0),
    }


def components(tris, tol=1e-4):
    """Split triangles into vertex-connected components; return list of arrays."""
    q = np.round(tris.reshape(-1, 3) * (1.0 / tol)).astype(np.int64)
    uniq, inv = np.unique(q, axis=0, return_inverse=True)
    vid = inv.reshape(len(tris), 3)
    parent = np.arange(len(uniq))

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    for tri in vid:
        for k in (1, 2):
            ra, rb = find(int(tri[0])), find(int(tri[k]))
            if ra != rb:
                parent[rb] = ra
    comp = np.array([find(i) for i in range(len(uniq))])
    tri_comp = comp[vid[:, 0]]
    out = []
    for c in np.unique(tri_comp):
        out.append(tris[tri_comp == c])
    out.sort(key=lambda t: -len(t))
    return out


def inside_point(tris, p):
    """Ray-cast along +X: odd number of crossings means inside."""
    p = np.asarray(p, dtype=np.float64)
    d = np.array([1.0, 0.0013, 0.0007])
    d /= np.linalg.norm(d)
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    e1, e2 = v1 - v0, v2 - v0
    h = np.cross(d, e2)
    a = np.einsum("ij,ij->i", e1, h)
    ok = np.abs(a) > 1e-12
    f = np.where(ok, 1.0 / np.where(ok, a, 1.0), 0.0)
    s = p - v0
    u = f * np.einsum("ij,ij->i", s, h)
    q = np.cross(s, e1)
    v = f * np.einsum("j,ij->i", d, q)
    t = f * np.einsum("ij,ij->i", e2, q)
    hit = ok & (u >= 0) & (u <= 1) & (v >= 0) & (u + v <= 1) & (t > 1e-7)
    return bool(hit.sum() % 2)


def write_stl(tris, path, header="dsh"):
    tris = np.asarray(tris, dtype=np.float32)
    n = len(tris)
    with open(path, "wb") as f:
        h = (header.encode("ascii", "replace") + b" " * 80)[:80]
        f.write(h)
        f.write(struct.pack("<I", n))
        rec = np.zeros(n, dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        rec["v"] = tris
        f.write(rec.tobytes())


def report(path):
    tris = read_stl(path)
    lo, hi = bbox(tris)
    return {
        "path": path,
        "n_tri": int(len(tris)),
        "bbox_min_mm": [round(float(v), 3) for v in lo],
        "bbox_max_mm": [round(float(v), 3) for v in hi],
        "size_mm": [round(float(v), 3) for v in (hi - lo)],
        "volume_cm3": round(volume(tris) / 1000.0, 3),
        "watertight": watertight_stats(tris),
        "n_components": len(components(tris)),
    }


if __name__ == "__main__":
    import sys
    import json
    for p in sys.argv[1:]:
        print(json.dumps(report(p), indent=2))
