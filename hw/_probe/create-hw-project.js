const out = { created: null, ready: null, info: null, boards: null, schs: null, pcbs: null, err: null };
try {
  out.created = await eda.dmt_Project.createProject('car-edc-hw-v1', 'car-edc-hw-v1', undefined, undefined, 'EDC car dashboard custom PCB V1 - STM32F411CEU6 96x58mm 2-layer', undefined, 'eprj3');
  await new Promise(r => setTimeout(r, 3000));
  try { out.ready = await eda.dmt_Project.waitForReady(out.created, 30000); } catch (e) { out.ready = 'ERR ' + (e && e.message || e); }
  out.info = await eda.dmt_Project.getProjectInfo(out.created);
  out.boards = await eda.dmt_Board.getAllBoardsInfo();
  out.schs = await eda.dmt_Schematic.getAllSchematicsInfo();
  out.pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
} catch (e) { out.err = (e && e.stack) || String(e); }
return out;
