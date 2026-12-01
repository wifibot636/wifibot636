const LIB = '0819f05c4eef4c71ace90d822a990e87';
const P = '6f44b8a0c5c01aa4795d13c89015254aac0ae050e0c9a1df917e1ee7976796c7';
const SCH = '663dc2865143a1e5';
const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const D = {
  MCU: 'STM32F411CEU6', TPC: 'TP4056', MAX: 'MAX98357AETE+T', LDO: 'AP2112K-3.3TRG1', USBC: 'USB-TYPE_C16P沉',
  EC11: 'EC11J 5DM20P1ZD15F7', TACT: 'TS-1187A-B-A-B', SLIDE: 'SS12D00G3_C50377147', JST2: 'WT125AL_1.25MMX2PIN',
  HDR8: 'TH2.54_8P_0.6', HDR2: 'XH2.54-2P 直插', POGO5: '5P-2.54PH', XTAL: 'NX5032GA-25MHZ-STD-CSK-4',
  R10K: '0402WGF1002TCE', R100K: '0402WGF1003TCE', R1K: '0402WGF1001TCE', R330: '0402WGF3300TCE', R51K: '0402WGF5101TCE', R24K: 'RMC040232.4K1%N',
  C100N: 'CL05B104KO5NNNC', C1U: 'CL05A105KA5NQNC', C10U: 'CL10A106KP8NNNC', C47U: 'CL10A475KO8NNNC', C20P: 'C1005NPO200JGTS',
  LEDR: 'KT-0603R', LEDG: 'KT-0805G', LEDB: 'KT-0603B'
};
// ref, device, planned anchor [x,y], dnp
const PARTS = [
  ['J1', D.USBC, 80, 770], ['R11', D.R51K, 60, 700], ['R12', D.R51K, 100, 700], ['C1', D.C10U, 140, 700],
  ['U2', D.TPC, 170, 620], ['R3', D.R24K, 70, 640], ['D1', D.LEDR, 60, 560], ['R4', D.R1K, 100, 560],
  ['D2', D.LEDG, 60, 520], ['R5', D.R1K, 100, 520], ['J2', D.JST2, 60, 450], ['SW1', D.SLIDE, 130, 450],
  ['C2', D.C10U, 200, 450], ['U3', D.LDO, 170, 360], ['C3', D.C47U, 70, 320], ['C4', D.C10U, 120, 320],
  ['C5', D.C1U, 170, 320], ['R1', D.R100K, 230, 380], ['R2', D.R100K, 270, 380], ['C6', D.C100N, 310, 380],
  ['D3', D.LEDR, 60, 250], ['D4', D.LEDG, 100, 250], ['D5', D.LEDB, 140, 250],
  ['R8', D.R330, 60, 210], ['R9', D.R330, 100, 210], ['R10', D.R330, 140, 210],
  ['U1', D.MCU, 440, 520], ['R6', D.R10K, 330, 660], ['C7', D.C100N, 370, 660], ['R7', D.R10K, 330, 610],
  ['JP1', D.HDR2, 330, 555], ['Y1', D.XTAL, 400, 700], ['C15', D.C20P, 360, 700], ['C16', D.C20P, 440, 700],
  ['C8', D.C47U, 540, 690], ['C9', D.C100N, 580, 690], ['C10', D.C100N, 620, 690], ['C11', D.C100N, 540, 650],
  ['C12', D.C100N, 580, 650], ['C13', D.C1U, 620, 650], ['C14', D.C100N, 660, 650],
  ['SW2', D.TACT, 250, 250], ['SW3', D.TACT, 350, 250], ['SW4', D.TACT, 450, 250], ['SW5', D.TACT, 550, 250],
  ['SW6', D.TACT, 650, 250], ['SW7', D.TACT, 750, 250, true], ['SW8', D.EC11, 700, 140, true],
  ['C21', D.C100N, 250, 170], ['C22', D.C100N, 350, 170], ['C23', D.C100N, 450, 170], ['C24', D.C100N, 550, 170], ['C25', D.C100N, 650, 170],
  ['J3', D.HDR8, 930, 700], ['C17', D.C1U, 800, 590], ['C18', D.C100N, 850, 590],
  ['U4', D.MAX, 960, 430], ['C19', D.C1U, 870, 350], ['C20', D.C100N, 910, 350], ['JP2', D.HDR2, 1000, 300],
  ['J4', D.JST2, 1080, 430], ['J5', D.POGO5, 930, 180]
];
const NETS = {
  VBUS_5V: ['J1:A4', 'J1:A9', 'J1:B4', 'J1:B9', 'U2:4', 'U2:8', 'C1:1', 'R4:1', 'R5:1'],
  BAT_RAW: ['J2:1', 'U2:5', 'SW1:3', 'C2:1'],
  VBAT: ['SW1:1', 'U3:1', 'U3:3', 'C3:1', 'U4:7', 'U4:8', 'C19:1', 'C20:1', 'R1:1'],
  '3V3': ['U3:5', 'C4:1', 'C5:1', 'C17:1', 'C18:1', 'R6:1', 'JP1:1', 'U4:4', 'J3:2', 'J5:1', 'U1:24', 'U1:36', 'U1:48', 'U1:9', 'C9:1', 'C10:1', 'C11:1', 'C12:1', 'C13:1', 'C14:1', 'D3:A', 'D4:A', 'D5:A'],
  PROG_2K4: ['U2:2', 'R3:1'], CHRG_A: ['D1:A', 'R4:2'], STDBY_A: ['D2:A', 'R5:2'],
  CHRG_N: ['U2:7', 'D1:K'], STDBY_N: ['U2:6', 'D2:K'],
  NRST: ['U1:7', 'R6:2', 'C7:1', 'J5:4'], BOOT0: ['U1:44', 'R7:1', 'JP1:2'], VCAP: ['U1:22', 'C8:1'],
  OSC_IN: ['U1:5', 'Y1:1', 'C15:1'], OSC_OUT: ['U1:6', 'Y1:2', 'C16:1'],
  USB_DP: ['J1:A6', 'J1:B6', 'U1:32'], USB_DM: ['J1:A7', 'J1:B7', 'U1:33'],
  CC1: ['J1:A5', 'R11:1'], CC2: ['J1:B5', 'R12:1'],
  BAT_SENSE: ['U1:13', 'R1:2', 'R2:1', 'C6:1'],
  I2S_BCLK: ['U1:26', 'U4:16'], I2S_LRCK: ['U1:25', 'U4:14'], I2S_DIN: ['U1:28', 'U4:1'], GAIN: ['U4:2', 'JP2:1'],
  SPK_P: ['U4:9', 'J4:1'], SPK_N: ['U4:10', 'J4:2'],
  LCD_SCK: ['U1:39', 'J3:3'], LCD_MOSI: ['U1:41', 'J3:4'], LCD_RST: ['U1:42', 'J3:5'], LCD_DC: ['U1:40', 'J3:6'],
  LCD_CS: ['U1:38', 'J3:7'], LCD_BL: ['U1:43', 'J3:8'],
  LED_R: ['U1:10', 'R8:2'], LED_G: ['U1:11', 'R9:2'], LED_B: ['U1:12', 'R10:2'],
  LEDR_K: ['D3:K', 'R8:1'], LEDG_K: ['D4:K', 'R9:1'], LEDB_K: ['D5:K', 'R10:1'],
  BTN_TURN_L: ['U1:20', 'SW2:1', 'C21:1'], BTN_TURN_R: ['U1:19', 'SW3:1', 'C22:1'],
  BTN_THROTTLE: ['U1:21', 'SW4:1', 'C23:1'], BTN_BRAKE: ['U1:27', 'SW5:1', 'C24:1'],
  BTN_START: ['U1:2', 'SW6:1', 'C25:1'], BTN_MODE: ['U1:29', 'SW7:1'],
  ENC_A: ['U1:16', 'SW8:A'], ENC_B: ['U1:17', 'SW8:B'], ENC_SW: ['U1:18', 'SW8:6']
};
const GNDPINS = ['J1:A1', 'J1:A12', 'J1:B1', 'J1:B12', 'J1:17', 'J1:18', 'J1:19', 'J1:20', 'U2:3', 'U2:9', 'C1:2', 'J2:2',
  'C2:2', 'U3:2', 'C3:2', 'C4:2', 'C5:2', 'R2:2', 'C6:2', 'C7:2', 'R7:2', 'U1:23', 'U1:35', 'U1:47', 'U1:8', 'U1:49',
  'C8:2', 'C9:2', 'C10:2', 'C11:2', 'C12:2', 'C13:2', 'C14:2', 'C15:2', 'C16:2', 'C17:2', 'C18:2',
  'U4:3', 'U4:11', 'U4:15', 'U4:17', 'C19:2', 'C20:2', 'J4:2', 'J5:5',
  'SW2:3', 'SW3:3', 'SW4:3', 'SW5:3', 'SW6:3', 'SW7:3', 'C21:2', 'C22:2', 'C23:2', 'C24:2', 'C25:2',
  'JP2:2', 'SW8:C', 'SW8:D', 'SW8:E', 'SW8:7', 'R3:2', 'R11:2', 'R12:2', 'J3:1'];
const SAFE = { x0: 40, x1: 1120, y0: 40, y1: 790 };
const BLOCK = { x0: 850, y0: 0, x1: 1170, y1: 150 }; // title block keep-out
const out = { err: [], placed: 0, nudges: 0, pageUuid: null, overlaps: [] };
let base = null, geo = {}; const rects = [];
function rectOf(pins, margin) {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const p of pins) {
    if (p.bodyBBox) { x0 = Math.min(x0, p.bodyBBox.minX); y0 = Math.min(y0, p.bodyBBox.minY); x1 = Math.max(x1, p.bodyBBox.maxX); y1 = Math.max(y1, p.bodyBBox.maxY); }
    x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x); y1 = Math.max(y1, p.y);
  }
  return { x0: x0 - margin, y0: y0 - margin, x1: x1 + margin, y1: y1 + margin };
}
function hit(a, b) { return a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1; }
function inSafe(r) { return r.x0 >= SAFE.x0 && r.x1 <= SAFE.x1 && r.y0 >= SAFE.y0 && r.y1 <= SAFE.y1; }
function overBlock(r) { return r.x0 < BLOCK.x1 && r.x1 > BLOCK.x0 && r.y0 < BLOCK.y1; }
async function tryPlace(ref, name, x, y, dnp) {
  const opts = Object.assign({}, base, { libraryUuid: LIB, name, x, y, designator: ref });
  if (dnp) opts.properties = { 'Add into BOM': 'no' };
  const add = await eda.sch_SourcePrimitiveComponent.add(opts);
  const v = add.value || add;
  if (!v || !v.primitiveId) return null;
  const g = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: v.primitiveId }));
  const pins = (g.value !== undefined ? g.value : g) || [];
  return { pid: v.primitiveId, pins, rect: rectOf(pins, 6) };
}
try {
  const np = await eda.dmt_Schematic.createSchematicPage(SCH);
  const pageUuid = typeof np === 'string' ? np : (np && (np.value !== undefined ? np.value : np));
  out.pageUuid = pageUuid;
  await sleep(1500);
  let pageName = 'P2';
  try {
    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    const pv = pages.value !== undefined ? pages.value : pages;
    const arr = Array.isArray(pv) ? pv : (pv && pv.items) || [];
    out.pages = arr.map(x => [x.uuid, x.name]);
    const mine = arr.find(x => x.uuid === pageUuid);
    if (mine && mine.name) pageName = mine.name;
  } catch (e) { out.err.push('pages:' + ((e && e.message) || e)); }
  out.pageName = pageName;
  base = { projectId: P, schematicName: 'SCH-Main', pageName };
  for (const [ref, name, px, py, dnp] of PARTS) {
    let placed = null, x = px, y = py;
    const cands = [];
    for (let k = 0; k < 45; k++) cands.push([px, py - k * 16]);
    for (let k = 1; k < 45; k++) cands.push([px + k * 16, py]);
    for (const [cx, cy] of cands) {
      const t = await tryPlace(ref, name, cx, cy, dnp);
      if (!t) continue;
      if (!inSafe(t.rect) || overBlock(t.rect) || rects.some(r => hit(r, t.rect))) {
        await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: t.pid }));
        continue;
      }
      placed = t; x = cx; y = cy; out.nudges += (cx !== px || cy !== py) ? 1 : 0; break;
    }
    if (!placed) { placed = await tryPlace(ref, name, px, py, dnp); out.err.push('place-fallback ' + ref); }
    if (!placed) { out.err.push('place-fail ' + ref); continue; }
    geo[ref] = placed.pins; rects.push(placed.rect); out.placed++;
  }
  // wires + net labels
  const STUB = 16;
  let wires = 0, labels = 0;
  const dirOf = s => s === 'left' ? [-1, 0] : s === 'right' ? [1, 0] : s === 'top' ? [0, 1] : [0, -1];
  async function stub(ref, sel, net, withLabel) {
    const pins = geo[ref]; if (!pins) return;
    let p = pins.find(q => String(q.pinNumber) === sel) || pins.find(q => String(q.pinName) === sel);
    if (!p) { out.err.push('pin-miss ' + ref + ':' + sel); return; }
    const d = dirOf(p.side);
    const x2 = p.x + d[0] * STUB, y2 = p.y + d[1] * STUB;
    try {
      await eda.sch_SourcePrimitiveWire.add(Object.assign({}, base, { line: [p.x, p.y, x2, y2], net }));
      wires++;
      if (withLabel) { await eda.sch_SourcePrimitiveAttribute.addNetLabel(Object.assign({}, base, { net, x: x2, y: y2 })); labels++; }
    } catch (e) { out.err.push('wire ' + ref + ':' + sel + ' ' + ((e && e.message) || e)); }
  }
  for (const net of Object.keys(NETS)) for (const e of NETS[net]) { const i = e.indexOf(':'); await stub(e.slice(0, i), e.slice(i + 1), net, true); }
  for (const e of GNDPINS) { const i = e.indexOf(':'); await stub(e.slice(0, i), e.slice(i + 1), 'GND', false); }
  out.wires = wires; out.labels = labels;
  await sleep(2500);
  // delete old page P1
  try { const d = await eda.dmt_Schematic.deleteSchematicPage('ab10761d22d2fc46'); out.steps = ['delP1=' + JSON.stringify(d && (d.value !== undefined ? d.value : d))]; } catch (e) { out.err.push('delP1:' + ((e && e.message) || e)); }
  await sleep(1500);
  // open new page, export png + pdf
  const tab = await eda.dmt_EditorControl.openDocument(pageUuid);
  const tabId = tab.value !== undefined ? tab.value : tab;
  await eda.dmt_EditorControl.activateDocument(tabId);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  await sleep(1500);
  async function saveFile(name, file) {
    try { const r = await eda.sys_FileSystem.saveFileToFileSystem(EXP, file, name); out.steps.push(name + '=' + (r && (r.value !== undefined ? r.value : r))); }
    catch (e) { out.err.push('save ' + name + ':' + ((e && e.message) || e)); }
  }
  try { const png = await eda.sch_ManufactureData.getPngFile('car-edc-hw-v1_sch', { width: 2400 }); await saveFile('car-edc-hw-v1_sch.png', png.value !== undefined ? png.value : png); } catch (e) { out.err.push('png:' + ((e && e.message) || e)); }
  try {
    const pdf = await eda.sch_ManufactureData.getExportDocumentFile('car-edc-hw-v1_sch', 'PDF', undefined, 'Current Schematic Page');
    await saveFile('car-edc-hw-v1_sch.pdf', pdf.value !== undefined ? pdf.value : pdf);
  } catch (e) { out.err.push('pdf:' + ((e && e.message) || e)); }
  try { const nl = await eda.sch_ManufactureData.getNetlistFile('car-edc-hw-v1_netlist'); await saveFile('car-edc-hw-v1_netlist.txt', nl.value !== undefined ? nl.value : nl); } catch (e) { out.err.push('nl:' + ((e && e.message) || e)); }
} catch (e) { out.err.push('main:' + ((e && e.message) || e)); }
out.err = out.err.slice(0, 25);
return out;
