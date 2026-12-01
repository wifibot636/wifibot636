import io, math, os

MIL = 39.3701
W, H, R = 55.0, 35.0, 2.0
hw, hh, rr = W / 2 * MIL, H / 2 * MIL, R * MIL
SEG = 10
pts = []

def arc(cx, cy, a0, a1):
    for i in range(SEG + 1):
        a = math.radians(a0 + (a1 - a0) * i / SEG)
        pts.append((round(cx + rr * math.cos(a), 3), round(cy + rr * math.sin(a), 3)))

pts.append((round(-hw + rr, 3), round(-hh, 3)))
pts.append((round(hw - rr, 3), round(-hh, 3)))
arc(hw - rr, -hh + rr, -90, 0)
pts.append((round(hw, 3), round(hh - rr, 3)))
arc(hw - rr, hh - rr, 0, 90)
pts.append((round(-hw + rr, 3), round(hh, 3)))
arc(-hw + rr, hh - rr, 90, 180)
pts.append((round(-hw, 3), round(-hh + rr, 3)))
arc(-hw + rr, -hh + rr, 180, 270)

src = []
src += [pts[0][0], pts[0][1]]
for p in pts[1:]:
    src += ['L', p[0], p[1]]
src += ['L', pts[0][0], pts[0][1]]

js = """const SRC = %s;
const out = { steps: [], errs: [] };
try {
  const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
  const tabId = tab.tabId || tab;
  await eda.dmt_EditorControl.activateDocument(tabId);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  const poly = eda.pcb_MathPolygon.createPolygon(SRC);
  out.steps.push(['polygon', poly ? 'ok' : 'undefined', poly ? poly.getSource().length : 0]);
  if (poly) {
    try {
      const pl = await eda.pcb_PrimitivePolyline.create('', 11, poly, 6, false);
      out.steps.push(['polyline', pl ? pl.getState_PrimitiveId() : null]);
    } catch (e) { out.errs.push('polyline:' + e); }
  }
  out.save = await eda.pcb_Document.save();
  const all = await eda.pcb_PrimitiveComponent.getAll() || [];
  out.componentCount = all.length;
} catch (e) { out.fatal = String(e); }
return out;
""" % (__import__('json').dumps(src))

dst = r'E:\6_harness\car-edc\hw\_probe\build_outline.js'
io.open(dst, 'w', encoding='utf-8', newline='').write(js)
print('points', len(pts), 'srcTokens', len(src), 'wrote', dst)
