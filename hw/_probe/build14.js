const LIB = '0819f05c4eef4c71ace90d822a990e87';
let P = '';
const EXP = 'E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const D = {
  MCU: 'STM32F411CEU6', TPC: 'TP4056_C382139', MAX: 'MAX98357AETE+T', LDO: 'AP2112K-3.3TRG1', USBC: 'TYPE-C16PIN母座 板上四脚三次molding',
  SIQ: 'SIQ-02FVS3', TACT: 'TS-1187A-B-A-B', SLIDE: 'MSK12C02', PMOS: 'AO3401A_P', MICRO: 'HX DM1-3P 1A', TOGGLE: 'MT-0-123-L001-D000-RS',
  JST2: 'WT125AL_1.25MMX2PIN', HDR8: 'TH2.54_8P_0.6', HDR2: 'XH2.54-2P 直插', POGO5: '5P-2.54PH', XTAL: 'NX5032GA-25MHZ-STD-CSK-4',
  DW01: 'DW01A_C18164398', FET: 'FS8205A', LM66: 'LM66100DCKR', SS14: 'SS14_C53058726',
  FPC: 'HC-FPC-0.5-8P-FH20', PNP: 'SS8550H', R10R: 'QR0603J10R0P05Z',
  R10K: '0402WGF1002TCE', R100K: '0402WGF1003TCE', R1K: '0402WGF1001TCE', R330: '0402WGF3300TCE', R51K: '0402WGF5101TCE',
  R24K: 'RMC04022.4K1%N', R100: '0402WGF1000TCE', R2K: '0402WGF2001TCE',
  C100N: 'CL05B104KO5NNNC', C1U: 'CL05A105KA5NQNC', C10U: 'CL10A106KP8NNNC', C47U: 'CL10A475KO8NNNC', C20P: 'C1005NPO200JGTS',
  C100U: 'CL31A107MPHNNNE',
  LEDR: 'KT-0603R', LEDG: 'KT-0805G', LEDB: 'KT-0603B'
};
const REF_DEV = {
  J1: D.USBC, J2: D.JST2, FPC1: D.FPC, J4: D.JST2, J5: D.POGO5, R22: D.R10K, R23: D.R10K,
  U1: D.MCU, U2: D.TPC, U3: D.LDO, U4: D.MAX, U5: D.DW01, U6: D.LM66, Q1: D.FET, Q2: D.PMOS, Q3: D.PNP,
  Y1: D.XTAL, SW1: D.SLIDE, SW8: D.SIQ,
  SW6: D.TACT, SW7: D.TACT, SW9: D.MICRO, SW10: D.MICRO,
  D1: D.LEDR, D2: D.LEDG, D3: D.LEDR, D4: D.LEDG, D5: D.LEDB, D6: D.SS14,
  R1: D.R100K, R2: D.R100K, R3: D.R24K, R4: D.R1K, R5: D.R1K, R6: D.R10K, R7: D.R10K, R8: D.R330, R9: D.R330, R10: D.R330,
  R11: D.R51K, R12: D.R51K, R13: D.R100, R14: D.R2K, R15: D.R100K, R16: D.R1K, R17: D.R100K, R18: D.R100K, R19: D.R100K, R20: D.R100K, R21: D.R10R,
  C1: D.C10U, C2: D.C10U, C3: D.C100U, C4: D.C10U, C5: D.C1U, C6: D.C100N, C7: D.C100N, C8: D.C47U,
  C9: D.C100N, C10: D.C100N, C11: D.C100N, C12: D.C100N, C13: D.C100N, C14: D.C100N, C15: D.C20P, C16: D.C20P,
  C17: D.C1U, C18: D.C100N, C19: D.C1U, C20: D.C100N, C21: D.C100N, C22: D.C100N, C23: D.C100N, C24: D.C100N,
  C25: D.C100N, C26: D.C100N, C27: D.C100N, C28: D.C10U, C29: D.C1U, C30: D.C100N, C31: D.C100N
};
const DNP = { R22: 1, R23: 1 };
const FIXED = { U1: [430, 400], J1: [60, 380], FPC1: [1040, 470], Q3: [930, 500], R21: [930, 560], C29: [1080, 400], C30: [1110, 400], C31: [980, 400], U4: [880, 380], U2: [60, 680], U3: [250, 700], SW8: [60, 200], J5: [200, 200], JP1: [320, 200], JP2: [420, 210], J2: [300, 80], U5: [560, 240], U6: [660, 240], Q1: [760, 240] };
const NETS = {
  VBUS_5V: ['J1:A4', 'J1:A9', 'J1:B4', 'J1:B9', 'U2:4', 'U2:8', 'C1:1', 'R4:1', 'R5:1', 'D6:A', 'R17:1', 'R15:1'],
  BAT_RAW: ['J2:1', 'U2:5', 'C2:1', 'R1:1', 'R13:1', 'U6:1'],
  VSYS: ['D6:1', 'U6:6', 'Q2:2', 'R20:2', 'C3:1', 'C8:1', 'U4:7', 'U4:8', 'C21:1', 'C22:1', 'C28:1'],
  SYS: ['Q2:3', 'U3:1', 'U3:3', 'C19:1', 'C20:1'],
  GATE: ['SW1:2', 'Q2:1', 'R20:1'],
  B_MINUS: ['J2:2', 'Q1:1', 'U5:6', 'C26:2'],
  '3V3': ['U1:1', 'U1:9', 'U1:24', 'U1:36', 'U1:48', 'U3:5', 'C4:1', 'C5:1', 'C17:1', 'C18:1', 'C9:1', 'C10:1', 'C11:1',
    'C12:1', 'C13:1', 'C14:1', 'R6:1', 'R22:2', 'J5:1', 'U4:4', 'D3:A', 'D4:A', 'D5:A',
    'FPC1:7', 'C29:1', 'C30:1', 'Q3:2'],
  CE_N: ['U6:3', 'R15:2', 'R19:1'],
  PROT_VDD: ['U5:5', 'R13:2', 'C26:1'],
  PROT_VM: ['U5:2', 'R14:1'],
  PROT_DOUT: ['U5:1', 'Q1:6'],
  PROT_COUT: ['U5:3', 'Q1:4'],
  PROT_D: ['Q1:2', 'Q1:5'],
  VBUS_DET: ['R17:2', 'R18:1', 'C27:1', 'U1:30'],
  PROG_2K4: ['U2:2', 'R3:1'], CHRG_A: ['D1:A', 'R4:2'], STDBY_A: ['D2:A', 'R5:2'],
  CHRG_N: ['U2:7', 'D1:K'], STDBY_N: ['U2:6', 'D2:K'],
  NRST: ['U1:7', 'R6:2', 'C7:1', 'J5:4'], BOOT0: ['U1:44', 'R7:1', 'R22:1'], VCAP: ['U1:22', 'C8:1'],
  OSC_IN: ['U1:5', 'Y1:1', 'C15:1'], OSC_OUT: ['U1:6', 'Y1:2', 'C16:1'],
  USB_DP: ['J1:A6', 'J1:B6', 'U1:33'], USB_DM: ['J1:A7', 'J1:B7', 'U1:32'],
  SWDIO: ['U1:34', 'J5:2'], SWCLK: ['U1:37', 'J5:3'],
  CC1: ['J1:A5', 'R11:1'], CC2: ['J1:B5', 'R12:1'],
  BAT_SENSE: ['U1:13', 'R1:2', 'R2:1', 'C6:1'],
  I2S_BCLK: ['U1:26', 'U4:16'], I2S_LRCK: ['U1:25', 'U4:14'], I2S_DIN: ['U1:28', 'U4:1'], GAIN: ['U4:2', 'R23:1'],
  SPK_P: ['U4:9', 'J4:1'], SPK_N: ['U4:10', 'J4:2'],
  LCD_SCK: ['U1:39', 'FPC1:6'], LCD_MOSI: ['U1:41', 'FPC1:5'], LCD_RST: ['U1:42', 'FPC1:3', 'C31:1'], LCD_DC: ['U1:40', 'FPC1:4'],
  LCD_CS: ['U1:38', 'FPC1:8'], LCD_PWR: ['U1:43', 'R16:1'], LCD_BSW: ['R16:2', 'Q3:1'],
  LCD_LEDA: ['Q3:3', 'R21:1'], LCD_LEDP: ['R21:2', 'FPC1:1'],
  LED_R: ['U1:10', 'R8:2'], LED_G: ['U1:11', 'R9:2'], LED_B: ['U1:12', 'R10:2'],
  LEDR_K: ['D3:K', 'R8:1'], LEDG_K: ['D4:K', 'R9:1'], LEDB_K: ['D5:K', 'R10:1'],
  BTN_THROTTLE: ['U1:21', 'SW9:2', 'C23:1'], BTN_BRAKE: ['U1:27', 'SW10:2', 'C24:1'],
  BTN_START: ['U1:2', 'SW6:1', 'C25:1'], BTN_MODE: ['U1:29', 'SW7:1'],
  ENC_A: ['U1:16', 'SW8:A'], ENC_B: ['U1:17', 'SW8:B'], ENC_SW: ['U1:18', 'SW8:S'],
};
const GNDPINS = ['R23:2', 'J1:A1', 'J1:A12', 'J1:B1', 'J1:B12', 'J1:17', 'J1:18', 'J1:19', 'J1:20',
  'U2:1', 'U2:3', 'U2:9', 'C1:2', 'C2:2', 'U3:2', 'C3:2', 'C4:2', 'C5:2', 'C6:2', 'C7:2', 'R2:2', 'R3:2', 'R7:2',
  'U1:8', 'U1:23', 'U1:35', 'U1:47', 'U1:49', 'C8:2', 'C9:2', 'C10:2', 'C11:2', 'C12:2', 'C13:2', 'C14:2',
  'C15:2', 'C16:2', 'C17:2', 'C18:2', 'C19:2', 'C20:2', 'C21:2', 'C22:2', 'C23:2', 'C24:2', 'C25:2', 'C27:2', 'C28:2',
  'U4:3', 'U4:11', 'U4:15', 'U4:17', 'J5:5', 'U6:2', 'Q1:3', 'R11:2', 'R12:2', 'R14:2', 'R18:2', 'R19:2',
  'SW6:3', 'SW7:3', 'SW9:1', 'SW10:1', 'SW8:C', 'SW1:1', 'SW1:4',
  'FPC1:2', 'FPC1:9', 'FPC1:10', 'C29:2', 'C30:2', 'C31:2'];
const PAGE = { x0: 25, y0: 25, x1: 1165, y1: 800 };
const BLOCK = { x0: 360, y0: 0, x1: 1175, y1: 175 };
const MARGIN = 20, STUB = 16;
const out = { err: [], placed: 0, wires: 0, labels: 0, rects: {} };
let base = null, rel = {}, geo = {}, placedRefs = {};
const rects = [];
function rectOf(pins, margin) {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const p of pins) {
    if (p.bodyBBox) { x0 = Math.min(x0, p.bodyBBox.minX); y0 = Math.min(y0, p.bodyBBox.minY); x1 = Math.max(x1, p.bodyBBox.maxX); y1 = Math.max(y1, p.bodyBBox.maxY); }
    x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x); y1 = Math.max(y1, p.y);
  }
  return { x0: x0 - margin, y0: y0 - margin, x1: x1 + margin, y1: y1 + margin };
}
function hit(a, b) { return a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1; }
function okRect(r) {
  if (r.x0 < PAGE.x0 || r.x1 > PAGE.x1 || r.y0 < PAGE.y0 || r.y1 > PAGE.y1) return false;
  if (r.x0 < BLOCK.x1 && r.x1 > BLOCK.x0 && r.y0 < BLOCK.y1) return false;
  return !rects.some(o => hit(o, r));
}
async function measure(name) {
  if (rel[name]) return rel[name];
  const t = await eda.sch_SourcePrimitiveComponent.add(Object.assign({}, base, { libraryUuid: LIB, name, x: 700, y: 700 }));
  const v = t.value || t; if (!v || !v.primitiveId) throw new Error('measure add fail ' + name);
  const g = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: v.primitiveId }));
  const pins = (g.value !== undefined ? g.value : g) || [];
  const r = rectOf(pins, MARGIN);
  await eda.sch_SourcePrimitiveComponent.remove(Object.assign({}, base, { primitiveId: v.primitiveId }));
  rel[name] = { x0: r.x0 - 700, y0: r.y0 - 700, x1: r.x1 - 700, y1: r.y1 - 700, w: r.x1 - r.x0, h: r.y1 - r.y0 };
  return rel[name];
}
async function place(ref, x, y) {
  const opts = Object.assign({}, base, { libraryUuid: LIB, name: REF_DEV[ref], x, y, designator: ref });
  if (DNP[ref]) opts.properties = { 'Add into BOM': 'no' };
  const add = await eda.sch_SourcePrimitiveComponent.add(opts);
  const v = add.value || add;
  if (!v || !v.primitiveId) { out.err.push('add-fail ' + ref); return false; }
  placedRefs[ref] = v.primitiveId; out.placed++; return true;
}
const dirOf = s => s === 'left' ? [-1, 0] : s === 'right' ? [1, 0] : s === 'top' ? [0, 1] : [0, -1];
async function stub(ref, sel, net, withLabel) {
  const pins = geo[ref]; if (!pins) { out.err.push('no-geo ' + ref); return; }
  const p = pins.find(q => String(q.pinNumber) === sel) || pins.find(q => String(q.pinName) === sel);
  if (!p) { out.err.push('pin-miss ' + ref + ':' + sel); return; }
  const d = dirOf(p.side);
  const x2 = p.x + d[0] * STUB, y2 = p.y + d[1] * STUB;
  try {
    await eda.sch_SourcePrimitiveWire.add(Object.assign({}, base, { line: [p.x, p.y, x2, y2], net }));
    out.wires++;
    if (withLabel) { await eda.sch_SourcePrimitiveAttribute.addNetLabel(Object.assign({}, base, { net, x: x2, y: y2 })); out.labels++; }
  } catch (e) { out.err.push('wire ' + ref + ':' + sel + ' ' + ((e && e.message) || e)); }
}
async function saveFile(name, file) {
  try {
    const f = file && file.value !== undefined ? file.value : file;
    const r = await eda.sys_FileSystem.saveFileToFileSystem(EXP, f, name);
    out.steps = out.steps || []; out.steps.push(name + '=' + (r && (r.value !== undefined ? r.value : r)));
  } catch (e) { out.err.push('save ' + name + ':' + ((e && e.message) || e)); }
}
try {
  let iv = null, pageUuid = null, pageName = null, oldPages = [];
  const cur = await eda.dmt_Project.getCurrentProjectInfo();
  const curV = cur.value !== undefined ? cur.value : cur;
  P = (curV && curV.uuid) || '';
  out.projectUuid = P;
  const sl = await eda.dmt_Schematic.getAllSchematicsInfo();
  const slv = sl.value !== undefined ? sl.value : sl;
  const sla = Array.isArray(slv) ? slv : (slv && slv.items) || [];
  if (!sla.length) throw new Error('no schematic');
  const schUuid = sla[0].uuid;
  const info0 = await eda.dmt_Schematic.getSchematicInfo(schUuid);
  const iv0 = info0.value !== undefined ? info0.value : info0;
  oldPages = (iv0.page || []).map(p => p.uuid);
  out.oldPages = oldPages;
  out.schName = iv0.name;
  const np = await eda.dmt_Schematic.createSchematicPage(schUuid);
  const newUuid = typeof np === 'string' ? np : (np && (np.value !== undefined ? np.value : np));
  out.newPageUuid = newUuid;
  await sleep(2500);
  const pl = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const plv = pl.value !== undefined ? pl.value : pl;
  const pla = Array.isArray(plv) ? plv : (plv && plv.items) || [];
  out.pagesNow = pla.map(x => [x.uuid, x.name]);
  const mine = pla.find(x => x.uuid === newUuid) || pla[pla.length - 1];
  pageUuid = mine.uuid; pageName = mine.name;
  base = { projectId: P, schematicName: iv0.name, pageName };
  out.base = base;
  for (const name of Object.values(D)) { try { await measure(name); } catch (e) { out.err.push('measure ' + name + ':' + ((e && e.message) || e)); } }
  // fixed
  const refs = Object.keys(REF_DEV);
  const rest = [];
  for (const ref of refs) {
    const f = FIXED[ref]; const R = rel[REF_DEV[ref]];
    if (!R) { out.err.push('no-size ' + ref); continue; }
    if (!f) { rest.push(ref); continue; }
    const r = { x0: f[0], y0: f[1], x1: f[0] + R.w, y1: f[1] + R.h };
    if (!okRect(r)) { rest.push(ref); continue; }
    const ax = f[0] - R.x0, ay = f[1] - R.y0;
    if (await place(ref, ax, ay)) { rects.push(r); out.rects[ref] = [Math.round(r.x0), Math.round(r.y0), Math.round(r.x1), Math.round(r.y1)]; }
  }
  rest.sort((a, b) => (rel[REF_DEV[b]].w * rel[REF_DEV[b]].h) - (rel[REF_DEV[a]].w * rel[REF_DEV[a]].h));
  for (const ref of rest) {
    const R = rel[REF_DEV[ref]];
    let spot = null;
    for (let y = PAGE.y0; y <= PAGE.y1 - R.h && !spot; y += 10) {
      for (let x = PAGE.x0; x <= PAGE.x1 - R.w; x += 10) {
        const r = { x0: x, y0: y, x1: x + R.w, y1: y + R.h };
        if (okRect(r)) { spot = { x, y, r }; break; }
      }
    }
    if (!spot) { out.err.push('no-room ' + ref); continue; }
    const ax = spot.x - R.x0, ay = spot.y - R.y0;
    if (await place(ref, ax, ay)) { rects.push(spot.r); out.rects[ref] = [Math.round(spot.r.x0), Math.round(spot.r.y0), Math.round(spot.r.x1), Math.round(spot.r.y1)]; }
  }
  await sleep(2000);
  geo = {};
  for (const ref of refs) {
    if (!placedRefs[ref]) continue;
    try {
      const g = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: placedRefs[ref] }));
      geo[ref] = (g.value !== undefined ? g.value : g) || [];
    } catch (e) { out.err.push('pins ' + ref + ':' + ((e && e.message) || e)); }
  }
  for (const net of Object.keys(NETS)) for (const e of NETS[net]) { const i = e.indexOf(':'); await stub(e.slice(0, i), e.slice(i + 1), net, true); }
  for (const e of GNDPINS) { const i = e.indexOf(':'); await stub(e.slice(0, i), e.slice(i + 1), 'GND', false); }
  const BLOCKS = [
    ['LCD + 背光 BACKLIGHT', ['FPC1', 'Q3', 'R21', 'R16', 'C29', 'C30', 'C31']],
    ['MCU STM32F411CEU6', ['U1', 'Y1', 'C4', 'C5', 'C6', 'C7', 'C8', 'C9', 'C10', 'C11', 'C12', 'C13', 'C14', 'C15', 'C16', 'R6', 'R7']],
    ['电源与充电 POWER & CHARGE', ['U2', 'U3', 'U6', 'Q2', 'SW1', 'R3', 'R4', 'R5', 'R13', 'R15', 'R17', 'R18', 'R19', 'C1', 'C2', 'C3', 'C19', 'C20', 'C21', 'C22', 'C27', 'C28', 'D1', 'D2']],
    ['电池保护 BATTERY PROTECT', ['U5', 'Q1', 'J2', 'R14', 'C26', 'R1', 'R2']],
    ['USB / TYPE-C', ['J1', 'R11', 'R12']],
    ['音频 AUDIO', ['U4', 'J4', 'R23', 'C17', 'C18']],
    ['按键 KEY / INPUT', ['SW6', 'SW7', 'SW9', 'SW10', 'SW8', 'C23', 'C24', 'C25']],
    ['调试 DEBUG', ['J5', 'R22']]
  ];
  out.blockRects = [];
  for (const bt of BLOCKS) {
    const title = bt[0], refs = bt[1];
    let box = null;
    for (const r of refs) { const q = out.rects[r]; if (!q) continue; box = box ? [Math.min(box[0], q[0]), Math.min(box[1], q[1]), Math.max(box[2], q[2]), Math.max(box[3], q[3])] : q.slice(); }
    if (!box) continue;
    const x0 = Math.max(22, box[0] - 14), y0 = Math.max(22, box[1] - 26), x1 = Math.min(1150, box[2] + 14), y1 = Math.min(800, box[3] + 14);
    try { await eda.sch_SourcePrimitiveRectangle.add(Object.assign({}, base, { x: x0, y: y0, width: x1 - x0, height: y1 - y0 })); } catch (e) { out.err.push('rect:' + title + ':' + ((e && e.message) || e)); }
    try { await eda.sch_SourcePrimitiveText.add(Object.assign({}, base, { text: title, x: x0 + 8, y: y1 - 16 })); } catch (e) { out.err.push('text:' + title + ':' + ((e && e.message) || e)); }
    out.blockRects.push([title, x0, y0, x1, y1]);
  }
  await sleep(1500);
  await sleep(3000);
  if (out.placed >= 60 && out.wires >= 150) {
  for (const op of oldPages) { try { await eda.dmt_Schematic.deleteSchematicPage(op); out.deleted = (out.deleted || 0) + 1; } catch (e) { out.err.push('delpage:' + ((e && e.message) || e)); } }
  }
  await sleep(2000);
  try {
    await eda.dmt_EditorControl.openDocument(pageUuid);
    await sleep(1200);
    await eda.dmt_Schematic.modifySchematicPageName(pageUuid, 'P14');
    await sleep(1200);
    base.pageName = 'P14';
  } catch (e) { out.err.push('rename:' + ((e && e.message) || e)); }
  const tab = await eda.dmt_EditorControl.openDocument(pageUuid);
  const tabId = tab.value !== undefined ? tab.value : tab;
  await eda.dmt_EditorControl.activateDocument(tabId);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  await sleep(1500);
  try {
    const d = await eda.sch_Drc.check(true, false, true);
    const arr = Array.isArray(d) ? d : (d && d.value !== undefined ? d.value : []);
    const byType = {}, byRule = {};
    for (const v of arr) {
      if (!v || typeof v === 'string') continue;
      byType[v.type] = (byType[v.type] || 0) + 1;
      byRule[v.rule] = (byRule[v.rule] || 0) + 1;
    }
    out.drcTotal = arr.length; out.drcByType = byType; out.drcByRule = byRule;
    out.drcSample = arr.slice(0, 12).map(v => (typeof v === 'string' ? v : [v.type, v.rule, v.net || '', (v.primitives || []).length].join('|')));
  } catch (e) { out.err.push('drc:' + ((e && e.message) || e)); }
  try { const png = await eda.sch_ManufactureData.getPngFile('car-edc-hw-v1_sch_rev6', { width: 2600 }); await saveFile('car-edc-hw-v1_sch_rev6.png', png); } catch (e) { out.err.push('png:' + ((e && e.message) || e)); }
  try { const pdf = await eda.sch_ManufactureData.getExportDocumentFile('car-edc-hw-v1_sch_rev6', 'PDF', undefined, 'Current Schematic Page'); await saveFile('car-edc-hw-v1_sch_rev6.pdf', pdf); } catch (e) { out.err.push('pdf:' + ((e && e.message) || e)); }
  try { const nl = await eda.sch_ManufactureData.getNetlistFile('car-edc-hw-v1_netlist_rev6'); await saveFile('car-edc-hw-v1_netlist_rev6.txt', nl); } catch (e) { out.err.push('nl:' + ((e && e.message) || e)); }
  try { const bom = await eda.sch_ManufactureData.getBomFile('car-edc-hw-v1_BOM_rev6', 'xlsx'); await saveFile('car-edc-hw-v1_BOM_rev6.xlsx', bom); } catch (e) { out.err.push('bom:' + ((e && e.message) || e)); }
} catch (e) { out.err.push('main:' + ((e && e.message) || e)); }
out.rects = undefined;
out.err = out.err.slice(0, 25);
return out;
