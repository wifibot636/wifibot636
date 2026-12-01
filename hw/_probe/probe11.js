const out = { steps: [] };
const sleep = ms => new Promise(r => setTimeout(r, ms));
try {
  const info = await eda.dmt_Project.getCurrentProjectInfo();
  out.info = info && { uuid: info.uuid, name: info.friendlyName };
  out.ready = await eda.dmt_Project.waitForReady(info.uuid, 20000);
  await sleep(1000);
  out.boards = await eda.dmt_Board.getAllBoardsInfo();
  out.schematics = await eda.dmt_Schematic.getAllSchematicsInfo();
  out.pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  out.pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  out.allProjects = await eda.dmt_Project.getAllProjectsUuid();
  try { out.schInfo = await eda.dmt_Schematic.getSchematicInfo('12ed5522a3996984'); } catch (e) { out.schInfoErr = String(e); }
  // 尝试直接打开该图页 uuid
  try { out.docTab = await eda.dmt_EditorControl.openDocument('8586342ebc7c6672'); } catch (e) { out.openErr = String(e); }
  try { out.tabList = await eda.dmt_EditorControl.getAllTabs ? await eda.dmt_EditorControl.getAllTabs() : 'no getAllTabs'; } catch (e) { out.tabErr = String(e); }
} catch (e) { out.error = String(e); }
return out;
