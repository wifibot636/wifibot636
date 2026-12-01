const P = '6f44b8a0c5c01aa4795d13c89015254aac0ae050e0c9a1df917e1ee7976796c7';
const base = { projectId: P, schematicName: 'SCH-Main', pageName: 'P1' };
const STUB = 40;
const NETS = {
  VBUS_5V: ['J1:A4', 'J1:A9', 'J1:B4', 'J1:B9', 'U2:4', 'U2:8', 'C1:1', 'R4:1', 'R5:1'],
  BAT_RAW: ['J2:1', 'U2:5', 'SW1:3', 'C2:1'],
  VBAT: ['SW1:1', 'U3:1', 'U3:3', 'C3:1', 'U4:7', 'U4:8', 'C19:1', 'C20:1', 'R1:1'],
  '3V3': ['U3:5', 'C4:1', 'C5:1', 'C17:1', 'C18:1', 'R6:1', 'JP1:1', 'U4:4', 'J3:2', 'J5:1', 'U1:24', 'U1:36', 'U1:48', 'U1:9', 'C9:1', 'C10:1', 'C11:1', 'C12:1', 'C13:1', 'C14:1', 'D3:A', 'D4:A', 'D5:A'],
  PROG_2K4: ['U2:2', 'R3:1'],
  CHRG_A: ['D1:A', 'R4:2'],
  STDBY_A: ['D2:A', 'R5:2'],
  CHRG_N: ['U2:7', 'D1:K'],
  STDBY_N: ['U2:6', 'D2:K'],
  NRST: ['U1:7', 'R6:2', 'C7:1', 'J5:4'],
  BOOT0: ['U1:44', 'R7:1', 'JP1:2'],
  VCAP: ['U1:22', 'C8:1'],
  OSC_IN: ['U1:5', 'Y1:1', 'C15:1'],
  OSC_OUT: ['U1:6', 'Y1:2', 'C16:1'],
  USB_DP: ['J1:A6', 'J1:B6', 'U1:32'],
  USB_DM: ['J1:A7', 'J1:B7', 'U1:33'],
  CC1: ['J1:A5', 'R11:1'],
  CC2: ['J1:B5', 'R12:1'],
  BAT_SENSE: ['U1:13', 'R1:2', 'R2:1', 'C6:1'],
  I2S_BCLK: ['U1:26', 'U4:16'],
  I2S_LRCK: ['U1:25', 'U4:14'],
  I2S_DIN: ['U1:28', 'U4:1'],
  GAIN: ['U4:2', 'JP2:1'],
  SPK_P: ['U4:9', 'J4:1'],
  SPK_N: ['U4:10', 'J4:2'],
  LCD_SCK: ['U1:39', 'J3:3'],
  LCD_MOSI: ['U1:41', 'J3:4'],
  LCD_RST: ['U1:42', 'J3:5'],
  LCD_DC: ['U1:40', 'J3:6'],
  LCD_CS: ['U1:38', 'J3:7'],
  LCD_BL: ['U1:43', 'J3:8'],
  LED_R: ['U1:10', 'R8:2'],
  LED_G: ['U1:11', 'R9:2'],
  LED_B: ['U1:12', 'R10:2'],
  LEDR_K: ['D3:K', 'R8:1'],
  LEDG_K: ['D4:K', 'R9:1'],
  LEDB_K: ['D5:K', 'R10:1'],
  BTN_TURN_L: ['U1:20', 'SW2:1', 'C21:1'],
  BTN_TURN_R: ['U1:19', 'SW3:1', 'C22:1'],
  BTN_THROTTLE: ['U1:21', 'SW4:1', 'C23:1'],
  BTN_BRAKE: ['U1:27', 'SW5:1', 'C24:1'],
  BTN_START: ['U1:2', 'SW6:1', 'C25:1'],
  BTN_MODE: ['U1:29', 'SW7:1'],
  ENC_A: ['U1:16', 'SW8:A'],
  ENC_B: ['U1:17', 'SW8:B'],
  ENC_SW: ['U1:18', 'SW8:6']
};
const GNDPINS = ['J1:A1', 'J1:A12', 'J1:B1', 'J1:B12', 'J1:17', 'J1:18', 'J1:19', 'J1:20',
  'U2:3', 'U2:9', 'C1:2', 'J2:2', 'C2:2', 'U3:2', 'C3:2', 'C4:2', 'C5:2', 'R2:2', 'C6:2',
  'C7:2', 'R7:2', 'U1:23', 'U1:35', 'U1:47', 'U1:8', 'U1:49',
  'C8:2', 'C9:2', 'C10:2', 'C11:2', 'C12:2', 'C13:2', 'C14:2', 'C15:2', 'C16:2',
  'C17:2', 'C18:2', 'U4:3', 'U4:11', 'U4:15', 'U4:17', 'C19:2', 'C20:2', 'J4:2', 'J5:5',
  'SW2:3', 'SW3:3', 'SW4:3', 'SW5:3', 'SW6:3', 'SW7:3', 'C21:2', 'C22:2', 'C23:2', 'C24:2', 'C25:2',
  'JP2:2', 'SW8:C', 'SW8:D', 'SW8:E', 'SW8:7', 'R3:2', 'R11:2', 'R12:2', 'J3:1'];
const out = { geoFail: [], wireFail: [], labelFail: [], wires: 0, labels: 0 };
const cache = {};
function dirOf(side) { return side === 'left' ? [-1, 0] : side === 'right' ? [1, 0] : side === 'top' ? [0, 1] : [0, -1]; }
async function pinsOf(ref) {
  if (cache[ref]) return cache[ref];
  try {
    const res = await eda.sch_SourcePrimitiveComponent.get(Object.assign({}, base, { designator: ref }));
    const v = res.value || res;
    if (!v || !v.primitiveId) { out.geoFail.push(ref + ':no-pid ' + JSON.stringify(res).slice(0, 200)); return null; }
    const g = await eda.sch_SourcePin.getGeometry(Object.assign({}, base, { primitiveId: v.primitiveId }));
    const arr = (g.value || g) || [];
    cache[ref] = arr.map(p => ({ num: String(p.pinNumber), name: String(p.pinName), x: p.x, y: p.y, side: p.side }));
    return cache[ref];
  } catch (e) { out.geoFail.push(ref + ':' + ((e && e.message) || e)); return null; }
}
function pick(pins, sel) {
  let p = pins.find(q => q.num === sel);
  if (!p) p = pins.find(q => q.name === sel);
  return p;
}
async function stub(ref, sel, net, withLabel) {
  const pins = await pinsOf(ref);
  if (!pins) return;
  const p = pick(pins, sel);
  if (!p) { out.wireFail.push(ref + ':' + sel + ' pin-not-found'); return; }
  const d = dirOf(p.side);
  const x2 = p.x + d[0] * STUB, y2 = p.y + d[1] * STUB;
  try {
    const w = await eda.sch_SourcePrimitiveWire.add(Object.assign({}, base, { line: [p.x, p.y, x2, y2], net }));
    out.wires++;
    if (withLabel) {
      await eda.sch_SourcePrimitiveAttribute.addNetLabel(Object.assign({}, base, { net, x: x2, y: y2 }));
      out.labels++;
    }
  } catch (e) { out.wireFail.push(ref + ':' + sel + ':' + ((e && e.message) || e)); }
}
for (const net of Object.keys(NETS)) {
  for (const e of NETS[net]) {
    const i = e.indexOf(':');
    await stub(e.slice(0, i), e.slice(i + 1), net, true);
  }
}
for (const e of GNDPINS) {
  const i = e.indexOf(':');
  await stub(e.slice(0, i), e.slice(i + 1), 'GND', false);
}
out.wireFailCount = out.wireFail.length;
out.wireFail = out.wireFail.slice(0, 20);
out.labelFailCount = out.labelFail.length;
return out;
