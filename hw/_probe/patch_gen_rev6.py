import re
p = r"E:\6_harness\car-edc\hw\_probe\gen_rev6.py"
s = open(p, encoding="utf-8").read()
s = s.replace('rows.append([ref, float(r["Board_X(mm)"]), float(r["Board_Y(mm)"]), int(float(r["Rot"] or 0))])',
              'side = (r.get("Side") or "F").strip()\n        rows.append([ref, float(r["Board_X(mm)"]), float(r["Board_Y(mm)"]), int(float(r["Rot"] or 0)), 2 if side == "B" else 1])')
s = s.replace('for ref, x, y, rot in rows:\n    lines.append("  [\'%s\', %.4f, %.4f, %d]," % (ref, x * MM, y * MM, rot))',
              'for ref, x, y, rot, lay in rows:\n    lines.append("  [\'%s\', %.4f, %.4f, %d, %d]," % (ref, x * MM, y * MM, rot, lay))')
s = s.replace('for (const [ref, x, y, rot] of POS) {', 'for (const [ref, x, y, rot, lay] of POS) {')
s = s.replace('await eda.pcb_PrimitiveComponent.modify(id, { x: x, y: y, rotation: rot });',
              'await eda.pcb_PrimitiveComponent.modify(id, { x: x, y: y, rotation: rot, layer: lay });')
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
