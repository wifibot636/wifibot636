"""Self test for meshgen.py: cube, plate with holes, ring band, rounded rect."""
import numpy as np
import meshgen as m

fails = []


def check(name, tris, expect_bbox, expect_vol, tol=0.05):
    lo, hi = m.bbox(tris)
    oe, nm, ne = m.edge_stats(tris)
    vol = m.volume(tris)
    sz = hi - lo
    ok = abs(sz[0] - expect_bbox[0]) < tol and abs(sz[1] - expect_bbox[1]) < tol
    ok = ok and abs(sz[2] - expect_bbox[2]) < tol
    ok = ok and abs(vol - expect_vol) < max(0.5, 0.02 * expect_vol)
    ok = ok and oe == 0 and nm == 0
    print("%-28s tris=%5d bbox=%.3f/%.3f/%.3f vol=%9.2f open=%d nonman=%d %s"
          % (name, len(tris), sz[0], sz[1], sz[2], vol, oe, nm, "OK" if ok else "FAIL"))
    if not ok:
        fails.append(name)


# 1. cube 10x10x10
def cube_reg(z):
    return m.rect(0, 0, 10, 10)


t = m.mesh_solid([0, 10], cube_reg)
check("cube 10^3", t, (10, 10, 10), 1000.0)

# 2. plate 20x20x2 with 1 hole r=2 and one big rect slot 6x8
def plate_reg(z):
    g = m.rect(-10, -10, 10, 10)
    g = m.d(g, m.circ(0, 0, 2))
    g = m.d(g, m.rect(5, -4, 11, 4))
    return g


t = m.mesh_solid([0, 2], plate_reg)
hole_area = np.pi * 4 + 6 * 8 - 0.25 * np.pi * 4   # slot clips hole? no, just rect part
exp = (400 - np.pi * 4 - 5 * 8) * 2
check("plate 20x20x2 2 holes", t, (20, 20, 2), exp, tol=0.02)

# 3. tube: ring r 10..14, h 5
def ring_reg(z):
    return m.d(m.circ(0, 0, 14), m.circ(0, 0, 10))


t = m.mesh_solid([0, 5], ring_reg)
check("tube r10-14 h5", t, (28, 28, 5), np.pi * (196 - 100) * 5, tol=0.05)

# 4. two band solid with different regions: 20x20 rect then 10x20 rect on top
def band_reg(z):
    if z < 3:
        return m.rect(0, 0, 20, 20)
    return m.rect(0, 0, 10, 20)


t = m.mesh_solid([0, 3, 6], band_reg)
check("two band 20x20+10x20", t, (20, 20, 6), 20 * 20 * 3 + 10 * 20 * 3, tol=0.02)

# 5. rounded rect slab R3 (discretised -> volume ~ area*h)
def rr_reg(z):
    return m.rrect(0, 0, 20, 10, 3)


t = m.mesh_solid([0, 4], rr_reg)
poly = m.rrect(0, 0, 20, 10, 3)
check("rounded rect slab", t, (20, 10, 4), poly.area * 4, tol=0.05)

# 6. three bands where middle band has an internal hole (through)
def thru_reg(z):
    if 2 <= z < 4:
        return m.d(m.rect(0, 0, 12, 12), m.circ(6, 6, 3))
    return m.rect(0, 0, 12, 12)


t = m.mesh_solid([0, 2, 4, 6], thru_reg)
exp = 12 * 12 * 6 - np.pi * 9 * 2
check("through hole in middle", t, (12, 12, 6), exp, tol=0.03)

# 7. write a real STL and read it back with meshutil
m_tris = m.mesh_solid([0, 5], ring_reg)
np.save("probe/_selftest_ring.npy", m_tris)
print("\nfails:", fails if fails else "none")
