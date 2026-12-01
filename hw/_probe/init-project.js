const out = { info: null, boards: null, schs: null, pcbs: null, pages: null, err: null };
try {
  let cur = null;
  for (let i = 0; i < 20; i++) {
    cur = await eda.dmt_Project.getCurrentProjectInfo();
    if (cur && cur.uuid) break;
    await new Promise(r => setTimeout(r, 500));
  }
  out.info = cur;
  out.boards = await eda.dmt_Board.getAllBoardsInfo();
  out.schs = await eda.dmt_Schematic.getAllSchematicsInfo();
  out.pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  if (out.schs && out.schs.length) {
    out.pages = [];
    for (const s of out.schs) {
      const p = await eda.dmt_Schematic.getAllSchematicPagesInfo(s.uuid);
      out.pages.push({ sch: s.name, uuid: s.uuid, pages: p });
    }
  }
} catch (e) { out.err = (e && e.stack) || String(e); }
return out;
