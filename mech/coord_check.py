"""coord_check.py - independent 0-error check: mech map CSV vs hw-eda v0.3b CSV."""
import csv
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MINE = os.path.join(HERE, "exports", "v3_case_board_map.csv")
THEIRS = os.path.join(HERE, "..", "hw", "car-edc-hw-v1", "exports",
                      "car-edc-hw-v1_layout-v0.3b.csv")


def norm(name):
    s = name.strip().lower()
    s = re.sub(r"\(.*?\)", "", s)
    s = s.replace("dial", "").replace("screw hole", "screw").replace("  ", " ")
    s = re.sub(r"[^a-z0-9+\-./ ]", "", s)
    return " ".join(s.split())


def read_mech(path):
    rows = {}
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        rdr = csv.DictReader(f)
        print("mech columns:", rdr.fieldnames)
        for r in rdr:
            key = norm(r.get("device", ""))
            try:
                rows[key] = (float(r["case_x"]), float(r["case_y"]))
            except (KeyError, ValueError):
                continue
    return rows


def read_eda(path):
    rows = {}
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        rdr = csv.DictReader(f)
        print("eda columns:", rdr.fieldnames)
        for r in rdr:
            if r.get("Ref") in ("--", "", None):
                continue
            key = norm(r.get("Device", ""))
            try:
                rows[key] = (float(r["Case_X"]), float(r["Case_Y"]))
            except (KeyError, ValueError):
                continue
    return rows


def main():
    m = read_mech(MINE)
    e = read_eda(THEIRS)
    print("mech rows: %d   eda rows(components): %d" % (len(m), len(e)))
    worst = 0.0
    worst_name = ""
    matched = 0
    missing = []
    for key, (ex, ey) in e.items():
        if key in m:
            dx = abs(m[key][0] - ex)
            dy = abs(m[key][1] - ey)
            matched += 1
            d = max(dx, dy)
            if d > worst:
                worst, worst_name = d, key
        else:
            # try a loose containment match
            hit = [k for k in m if k and (k in key or key in k)]
            if hit:
                k = hit[0]
                dx = abs(m[k][0] - ex)
                dy = abs(m[k][1] - ey)
                matched += 1
                d = max(dx, dy)
                if d > worst:
                    worst, worst_name = d, "%s~%s" % (key, k)
            else:
                missing.append(key)
    print("matched %d / %d" % (matched, len(e)))
    print("max |case delta| = %.4f mm  (%s)" % (worst, worst_name))
    if missing:
        print("unmatched in eda csv:")
        for k in sorted(missing):
            print("  ", k)


if __name__ == "__main__":
    main()
