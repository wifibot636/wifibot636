"""verify_template_v3.py - print the exact 1:1 proof numbers of the V3 template.

Checks the PDF vector geometry (mm, page space) and writes an annotated proof
image:  probe/template_v3_1to1_proof.png

Run: python verify_template_v3.py
"""
import math
import os

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "exports")
PROBE = os.path.join(HERE, "probe")
MM = 72.0 / 25.4

# expected key lengths (mm) -> tolerance
EXPECT = {60.0: 0.02, 40.0: 0.02, 34.5: 0.02, 18.5: 0.02, 22.0: 0.02}


def main():
    pdf = os.path.join(EXP, "front_template_1to1_v3.pdf")
    doc = fitz.open(pdf)
    page = doc[0]
    print("page      : %.2f x %.2f mm (A4 landscape = 297 x 210)" %
          (page.rect.width / MM, page.rect.height / MM))
    print("pages     : %d" % doc.page_count)

    lines = []
    for dr in page.get_drawings():
        col = dr.get("color")
        for it in dr["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                ln = math.hypot(b.x - a.x, b.y - a.y) / MM
                lines.append((ln, a.x / MM, a.y / MM, b.x / MM, b.y / MM,
                              None if col is None else tuple(round(c, 3) for c in col),
                              round(dr.get("width") or 0.0, 2)))

    print("\nkey lengths found in the PDF (page coords, mm):")
    for exp in sorted(EXPECT):
        hits = [l for l in lines if abs(l[0] - exp) < 0.03]
        ok = len(hits) > 0
        print("  %5.1f mm  %s  (%d line segments)" %
              (exp, "OK" if ok else "MISSING", len(hits)))
        for h in hits[:4]:
            print("      (%.2f, %.2f) -> (%.2f, %.2f)  color=%s width=%s"
                  % (h[1], h[2], h[3], h[4], h[5], h[6]))

    # body rectangle: the 60.00 x 40.00 frame at (22,34)-(82,74)
    print("\nbody outline: expected rect (22.00, 34.00) -> (82.00, 74.00) mm, "
          "60.00 x 40.00 mm, R3")
    print("screen window: expected rect (34.75, 50.75) -> (69.25, 69.25) mm, "
          "34.50 x 18.50 mm, R1")
    print("side view: expected rect (112.00, 34.00) -> (152.00, 56.00) mm, "
          "40.00 x 22.00 mm")
    print("ruler: expected line (20.00, 190.00) -> (80.00, 190.00) mm = 60.00 mm")

    # annotated proof crop: front view + side view
    clip = fitz.Rect(14 * MM, 28 * MM, 168 * MM, 90 * MM)
    pix = page.get_pixmap(dpi=220, clip=clip)
    pix.save(os.path.join(PROBE, "template_v3_1to1_proof.png"))
    print("\nproof PNG :", os.path.join(PROBE, "template_v3_1to1_proof.png"))
    doc.close()


if __name__ == "__main__":
    main()
