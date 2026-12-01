// v0.3 起点状态检查：工程信息 / 图页 / 器件 / 关键网络
const out = { steps: [] };
function log(k, v) { out.steps.push({ k, v }); }
try {
  // 等工程树加载
  let info = null;
  for (let i = 0; i < 10; i++) {
    info = await eda.dmt_Project.getCurrentProjectInfo();
    if (info && info.uuid) break;
    await new Promise(r => setTimeout(r, 600));
  }
  log('project', info);
  const projectId = info && info.uuid;
  out.projectId = projectId;

  const boards = await eda.dmt_Board.getAllBoardsInfo();
  log('boards', boards);
  const schematics = await eda.dmt_Schematic.getAllSchematicsInfo();
  log('schematics', schematics);
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  log('pages', pages);
  const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  log('pcbs', pcbs);

  // 当前页器件列表
  const page = pages && pages[0];
  if (page) {
    const base = { projectId, schematicName: (schematics[0] || {}).name, pageName: page.name };
    out.base = base;
    try {
      const geos = await eda.sch_SourcePin.getAllPinGeometry ? null : null;
    } catch (e) { }
    // 列出全部器件（用 getAllPrimitiveId? 用组件 get 按 designator 试）
    const desigs = ['U1', 'U2', 'U3', 'U4', 'R3', 'D6', 'D7', 'J6'];
    out.comps = {};
    for (const d of desigs) {
      try {
        const r = await eda.sch_SourcePrimitiveComponent.get({ ...base, designator: d });
        if (r && r.ok && r.value) {
          out.comps[d] = { primitiveId: r.value.primitiveId, x: r.value.x, y: r.value.y, ready: true };
        } else {
          out.comps[d] = { missing: true, r };
        }
      } catch (e) { out.comps[d] = { err: String(e) }; }
    }
  }
} catch (e) {
  out.error = String(e);
}
return out;
