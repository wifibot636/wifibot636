// 原型：在 car-edc-v1 的 Schematic2/P1 上放一个器件 → 读引脚几何 → 加短引线 + 网络标签 → 读回 → 删除
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = { steps: [] };
const LIB = await eda.lib_LibrariesList.getSystemLibraryUuid();
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const base = { projectId: proj.uuid, schematicName: 'Schematic2', pageName: 'P1' };
out.project = { uuid: proj.uuid, friendlyName: proj.friendlyName };

// 1) 放器件
const hit = await eda.lib_Device.search('STM32F411CEU6', undefined, undefined, undefined, 3, 1);
const dev = hit[0];
out.device = { name: dev.name, uuid: dev.uuid, footprint: dev.footprint && dev.footprint.displayTitle };
const addRes = await eda.sch_SourcePrimitiveComponent.add({
  ...base, libraryUuid: dev.libraryUuid, name: dev.name, x: 6000, y: 5000,
  designator: 'U1',
});
out.addRes = addRes;
await sleep(1200);

// 2) 读详情 + 引脚几何
const detail = await eda.sch_SourcePrimitiveComponent.get({ ...base, designator: 'U1' });
out.detailKeys = detail ? Object.keys(detail) : null;
out.pinsInDetail = detail && detail.pins ? detail.pins.slice(0, 4) : null;
out.pinCount = detail && detail.pins ? detail.pins.length : 0;
const pid = (addRes && addRes.value && addRes.value.primitiveId) || (detail && detail.primitiveId);
out.primitiveId = pid;

const geom = await eda.sch_SourcePin.getGeometry({ ...base, primitiveId: pid });
out.geomWrapped = geom;
const pins = geom && geom.value ? geom.value : geom;
out.pinGeomCount = (pins || []).length;
out.pinsSample = (pins || []).slice(0, 6);

// 3) 从某引脚拉一段短线 + 网络标签
let wireRes = null, labelRes = null;
const p0 = (pins || [])[0];
if (p0) {
  const dir = p0.side;
  // side 取值未知，先按坐标估计：从引脚点向外走 200
  const dx = (dir === 'RIGHT' || dir === 'R') ? 200 : (dir === 'LEFT' || dir === 'L') ? -200 : 0;
  const dy = (dir === 'TOP' || dir === 'T') ? 200 : (dir === 'BOTTOM' || dir === 'B') ? -200 : 0;
  wireRes = await eda.sch_SourcePrimitiveWire.add({
    ...base, line: [p0.x, p0.y, p0.x + dx, p0.y + dy], net: 'PROBE_SRC_NET',
  });
  out.wireRes = wireRes;
  labelRes = await eda.sch_SourcePrimitiveAttribute.addNetLabel({
    ...base, net: 'PROBE_SRC_NET', x: p0.x + dx, y: p0.y + dy, rotation: 0,
  });
  out.labelRes = labelRes;
}

await sleep(1500);
// 4) 读回
const detail2 = await eda.sch_SourcePrimitiveComponent.get({ ...base, designator: 'U1' });
out.after = { primitiveId: detail2 && detail2.primitiveId, designator: detail2 && detail2.designator, props: detail2 && detail2.properties };

return out;
