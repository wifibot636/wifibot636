const sleep = ms => new Promise(r => setTimeout(r, ms));
const P = '2fc1c6785916c6f09f950030cb43e2d32f10aa84dce87cbbc43f648c21fd461c';
const out = { steps: [] };
try {
  const t0 = Date.now();
  const lst = await eda.dmt_Schematic.getAllSchematicsInfo();
  out.steps.push(['schList', Date.now() - t0, lst && (lst.value !== undefined ? lst.value : lst)]);
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  out.steps.push(['pages', Date.now() - t0, pages && (pages.value !== undefined ? pages.value : pages)]);
  const boards = await eda.dmt_Board.getAllBoardsInfo();
  out.steps.push(['boards', Date.now() - t0, boards && (boards.value !== undefined ? boards.value : boards)]);
} catch (e) { out.err = (e && e.message) || String(e); }
return out;
