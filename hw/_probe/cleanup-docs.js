const out = { steps: [], final: null, err: null };
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const log = (k, v) => out.steps.push({ k, v });
try {
  let cur = null;
  for (let i = 0; i < 20; i++) { cur = await eda.dmt_Project.getCurrentProjectInfo(); if (cur && cur.uuid) break; await sleep(500); }
  log('project', cur && cur.uuid);
  // 1) delete all boards
  for (let i = 0; i < 5; i++) {
    const bs = await eda.dmt_Board.getAllBoardsInfo();
    if (!bs || !bs.length) break;
    log('delBoard', { name: bs[0].name, res: await eda.dmt_Board.deleteBoard(bs[0].name) });
    await sleep(1200);
  }
  // 2) delete orphan schematics / pcbs
  for (let i = 0; i < 5; i++) {
    const schs = await eda.dmt_Schematic.getAllSchematicsInfo();
    if (!schs || !schs.length) break;
    log('delSch', { name: schs[0].name, res: await eda.dmt_Schematic.deleteSchematic(schs[0].uuid) });
    await sleep(800);
  }
  for (let i = 0; i < 5; i++) {
    const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
    if (!pcbs || !pcbs.length) break;
    log('delPcb', { name: pcbs[0].name, res: await eda.dmt_Pcb.deletePcb(pcbs[0].uuid) });
    await sleep(800);
  }
  log('clean', { boards: await eda.dmt_Board.getAllBoardsInfo(), schs: await eda.dmt_Schematic.getAllSchematicsInfo(), pcbs: await eda.dmt_Pcb.getAllPcbsInfo() });
  // 3) create one clean board
  const bn = await eda.dmt_Board.createBoard();
  log('createBoard', bn);
  await sleep(1500);
  log('renameBoard', await eda.dmt_Board.modifyBoardName(bn, 'EDC-Dash-Main'));
  await sleep(1200);
  let schs = await eda.dmt_Schematic.getAllSchematicsInfo();
  for (const s of schs) { if (s.name !== 'SCH-Main') { log('renameSch ' + s.name, await eda.dmt_Schematic.modifySchematicName(s.uuid, 'SCH-Main')); await sleep(800); } }
  let pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  for (const p of pcbs) { if (p.name !== 'PCB-Main') { log('renamePcb ' + p.name, await eda.dmt_Pcb.modifyPcbName(p.uuid, 'PCB-Main')); await sleep(800); } }
  await sleep(1000);
  const finB = await eda.dmt_Board.getAllBoardsInfo();
  const finS = await eda.dmt_Schematic.getAllSchematicsInfo();
  const finP = await eda.dmt_Pcb.getAllPcbsInfo();
  const pages = [];
  for (const s of finS) pages.push({ sch: s.name, uuid: s.uuid, pages: (await eda.dmt_Schematic.getAllSchematicPagesInfo(s.uuid) || []).map(p => ({ name: p.name, uuid: p.uuid })) });
  out.final = { boards: finB.map(b => ({ name: b.name, uuid: b.uuid, sch: b.schematic && b.schematic.name, pcb: b.pcb && b.pcb.name })), schs: finS.map(s => s.name), pcbs: finP.map(p => p.name), pages };
} catch (e) { out.err = (e && e.stack) || String(e); }
return out;
