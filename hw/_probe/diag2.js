const sleep = ms => new Promise(r => setTimeout(r, ms));
const P = '2fc1c6785916c6f09f950030cb43e2d32f10aa84dce87cbbc43f648c21fd461c';
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { t: [] };
const base = { projectId: P, schematicName: 'Schematic1', pageName: 'P1' };
let t0 = Date.now();
const mark = (k) => out.t.push([k, Date.now() - t0]);
try {
  const add = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name: 'STM32F411CEU6', x: 700, y: 700 }));
  mark('addMCU'); out.add = add;
  const v = add.value || add;
  const g = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: v.primitiveId }));
  mark('geo'); out.pins = ((g.value !== undefined ? g.value : g) || []).length;
  const gv = (g.value !== undefined ? g.value : g) || [];
  out.bbox = gv.slice(0, 1).map(p => p.bodyBBox);
  const rm = await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: v.primitiveId }));
  mark('remove'); out.rm = rm;
  const add2 = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name: '0402WGF1002TCE', x: 300, y: 300, designator: 'R1' }));
  mark('addR'); out.add2 = add2;
  const add3 = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name: '0402WGF1002TCE', x: 400, y: 300, designator: 'R2' }));
  mark('addR2'); out.add3 = add3;
  await sleep(1500);
  mark('sleep');
} catch (e) { out.err = (e && e.message) || String(e); mark('err'); }
return out;
