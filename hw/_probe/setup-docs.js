const out = { steps: [], err: null };
const log = (k, v) => out.steps.push({ k, v });
try {
  let cur = null;
  for (let i = 0; i < 20; i++) {
    cur = await eda.dmt_Project.getCurrentProjectInfo();
    if (cur && cur.uuid) break;
    await new Promise(r => setTimeout(r, 500));
  }
  log('project', cur);
  log('before', { boards: await eda.dmt_Board.getAllBoardsInfo(), schs: await eda.dmt_Schematic.getAllSchematicsInfo(), pcbs: await eda.dmt_Pcb.getAllPcbsInfo() });
  const cb = await eda.dmt_Board.createBoard();
  log('createBoard', cb);
  await new Promise(r => setTimeout(r, 1200));
  const b = await eda.dmt_Board.getAllBoardsInfo();
  const s = await eda.dmt_Schematic.getAllSchematicsInfo();
  const p = await eda.dmt_Pcb.getAllPcbsInfo();
  log('after', { boards: b, schs: s, pcbs: p });
  if (b && b.length) {
    for (const x of b) {
      if (x.name !== 'EDC-Dash-Main') { log('renameBoard ' + x.name, await eda.dmt_Board.modifyBoardName(x.uuid, 'EDC-Dash-Main')); break; }
    }
  }
  if (s && s.length) log('renameSch', await eda.dmt_Schematic.modifySchematicName(s[0].uuid, 'SCH-Main'));
  if (p && p.length) log('renamePcb', await eda.dmt_Pcb.modifyPcbName(p[0].uuid, 'PCB-Main'));
  await new Promise(r => setTimeout(r, 1000));
  log('final', { boards: await eda.dmt_Board.getAllBoardsInfo(), schs: await eda.dmt_Schematic.getAllSchematicsInfo(), pcbs: await eda.dmt_Pcb.getAllPcbsInfo() });
} catch (e) { out.err = (e && e.stack) || String(e); }
return out;
