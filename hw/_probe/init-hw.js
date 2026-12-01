const out = { steps: [], final: null, err: null };
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const log = (k, v) => out.steps.push({ k, v });
const names = (a) => (a || []).map(x => x.name + (x.uuid ? ':' + x.uuid.slice(0, 6) : ''));
try {
  let cur = null;
  for (let i = 0; i < 20; i++) { cur = await eda.dmt_Project.getCurrentProjectInfo(); if (cur && cur.uuid) break; await sleep(500); }
  log('project', cur && cur.name);
  // wait for auto docs
  let boards = [];
  for (let i = 0; i < 24; i++) {
    boards = await eda.dmt_Board.getAllBoardsInfo();
    if (boards && boards.length) break;
    await sleep(500);
  }
  log('autoBoards', names(boards));
  if (!boards || !boards.length) {
    log('createBoard', await eda.dmt_Board.createBoard());
    await sleep(2500);
    boards = await eda.dmt_Board.getAllBoardsInfo();
    log('afterCreate', names(boards));
  }
  // delete extra boards until one remains
  for (let i = 0; i < 6 && (await eda.dmt_Board.getAllBoardsInfo()).length > 1; i++) {
    const bs = await eda.dmt_Board.getAllBoardsInfo();
    const extra = bs[bs.length - 1];
    log('delBoard', { n: extra.name, r: await eda.dmt_Board.deleteBoard(extra.name) });
    await sleep(1500);
  }
  await sleep(1000);
  boards = await eda.dmt_Board.getAllBoardsInfo();
  log('boardsNow', names(boards));
  let schs = await eda.dmt_Schematic.getAllSchematicsInfo();
  let pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  log('schs', names(schs));
  log('pcbs', names(pcbs));
  // delete orphan docs (not referenced by the kept board)
  const keep = boards[0];
  const keepSchUuid = keep && keep.schematic && keep.schematic.uuid;
  const keepPcbUuid = keep && keep.pcb && keep.pcb.uuid;
  for (const s of schs) { if (s.uuid !== keepSchUuid) { log('delSch', { n: s.name, r: await eda.dmt_Schematic.deleteSchematic(s.uuid) }); await sleep(1000); } }
  for (const p of pcbs) { if (p.uuid !== keepPcbUuid) { log('delPcb', { n: p.name, r: await eda.dmt_Pcb.deletePcb(p.uuid) }); await sleep(1000); } }
  schs = await eda.dmt_Schematic.getAllSchematicsInfo();
  pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  // rename schematic (needs its page open)
  if (schs[0] && schs[0].name !== 'SCH-Main') {
    const pi = await eda.dmt_Schematic.getAllSchematicPagesInfo(schs[0].uuid);
    const pageUuid = pi && pi[0] && pi[0].uuid;
    log('openSchPage', pageUuid ? await eda.dmt_EditorControl.openDocument(pageUuid) : 'nopage');
    await sleep(1500);
    log('renameSch', await eda.dmt_Schematic.modifySchematicName(schs[0].uuid, 'SCH-Main'));
    await sleep(1200);
  }
  if (pcbs[0] && pcbs[0].name !== 'PCB-Main') {
    log('openPcb', await eda.dmt_EditorControl.openDocument(pcbs[0].uuid));
    await sleep(1500);
    log('renamePcb', await eda.dmt_Pcb.modifyPcbName(pcbs[0].uuid, 'PCB-Main'));
    await sleep(1200);
  }
  if (keep && keep.name !== 'EDC-Dash-Main') {
    log('renameBoard', await eda.dmt_Board.modifyBoardName(keep.name, 'EDC-Dash-Main'));
    await sleep(1200);
  }
  const finB = await eda.dmt_Board.getAllBoardsInfo();
  const finS = await eda.dmt_Schematic.getAllSchematicsInfo();
  const finP = await eda.dmt_Pcb.getAllPcbsInfo();
  const pages = [];
  for (const s of finS) pages.push({ sch: s.name, pages: (await eda.dmt_Schematic.getAllSchematicPagesInfo(s.uuid) || []).map(p => p.name + ':' + p.uuid.slice(0, 6)) });
  out.final = { boards: names(finB), schs: names(finS), pcbs: names(finP), pages, projectUuid: cur && cur.uuid };
} catch (e) { out.err = (e && e.stack) || String(e); }
return out;
