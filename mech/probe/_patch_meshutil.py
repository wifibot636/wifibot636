import io

P = r"E:\6_harness\car-edc\mech\meshutil.py"
s = io.open(P, encoding="utf-8").read()
start = s.index("def _edge_keys(tris):")
end = s.index("def watertight_stats(")
NEW = '''def _edge_keys(tris):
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


'''
s = s[:start] + NEW + s[end:]
io.open(P, "w", encoding="utf-8").write(s)
print("patched", len(s))
