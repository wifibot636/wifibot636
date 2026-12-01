const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { steps: [] };
const log = (k, v) => out.steps.push([k, v]);
try {
  const pi = await eda.dmt_Project.getCurrentProjectInfo();
  out.project = pi.uuid;
  const pcb = (await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
  await eda.dmt_EditorControl.activateDocument(tab.tabId || tab);
  await eda.dmt_EditorControl.waitForDocumentReady(tab.tabId || tab, 60000);
  log('ready', true);

  const lib = await eda.lib_Device.getByLcscIds(['C25744'], LIB);
  const dev = Array.isArray(lib) ? lib[0] : lib;
  out.dev = { name: dev && dev.name, uuid: dev && dev.uuid };
  let comp = null;
  try {
    comp = await eda.pcb_PrimitiveComponent.create({ libraryUuid: LIB, uuid: dev.uuid }, 1, 300, 200);
    log('createComponent', comp ? { id: comp.getState_PrimitiveId ? comp.getState_PrimitiveId() : String(comp) } : null);
  } catch (e) { log('createComponentErr', String(e)); }
  await new Promise(r => setTimeout(r, 2000));
  let all = [];
  try { all = await eda.pcb_PrimitiveComponent.getAll() || []; } catch (e) { log('getAllErr', String(e)); }
  log('countAfterCreate', all.length);
  try { log('saveAfterCreate', await eda.pcb_Document.save()); } catch (e) { log('saveErr', String(e)); }

  let line = null;
  try { line = await eda.pcb_PrimitiveLine.create('', 11, 0, 0, 1000, 0, 10, false); log('line', line ? 'ok' : null); } catch (e) { log('lineErr', String(e)); }
  try { log('save2', await eda.pcb_Document.save()); } catch (e) { log('save2Err', String(e)); }

  // gerber export test
  try {
    const f = await eda.pcb_ManufactureData.getGerberFile('vis_test');
    log('gerber', f ? { name: f.name, size: f.size, type: f.type } : null);
    if (f) {
      const ok = await eda.sys_FileSystem.saveFileToFileSystem('E:/6_harness/car-edc/hw/_probe/exports_vis/', f, 'vis_test.zip');
      log('gerberSaved', ok);
    }
  } catch (e) { log('gerberErr', String(e)); }
  out.done = true;
} catch (e) { out.fatal = String(e); }
return out;
