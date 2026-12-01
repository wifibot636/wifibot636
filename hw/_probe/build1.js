const LIB = '0819f05c4eef4c71ace90d822a990e87';
const P = '6f44b8a0c5c01aa4795d13c89015254aac0ae050e0c9a1df917e1ee7976796c7';
const base = { projectId: P, schematicName: 'SCH-Main', pageName: 'P1' };
// device name => library device name
const D = {
  MCU: 'STM32F411CEU6',
  TPC: 'TP4056',
  MAX: 'MAX98357AETE+T',
  LDO: 'AP2112K-3.3TRG1',
  USBC: 'USB-TYPE_C16P沉',
  EC11: 'EC11J 5DM20P1ZD15F7',
  TACT: 'TS-1187A-B-A-B',
  SLIDE: 'SS12D00G3_C50377147',
  JST2: 'WT125AL_1.25MMX2PIN',
  HDR8: 'TH2.54_8P_0.6',
  HDR2: 'XH2.54-2P 直插',
  POGO5: '5P-2.54PH',
  XTAL: 'NX5032GA-25MHZ-STD-CSK-4',
  R10K: '0402WGF1002TCE',
  R100K: '0402WGF1003TCE',
  R1K: '0402WGF1001TCE',
  R330: '0402WGF3300TCE',
  R51K: '0402WGF5101TCE',
  R24K: 'RMC040232.4K1%N',
  C100N: 'CL05B104KO5NNNC',
  C1U: 'CL05A105KA5NQNC',
  C10U: 'CL10A106KP8NNNC',
  C47U: 'CL10A475KO8NNNC',
  C20P: 'C1005NPO200JGTS',
  LEDR: 'KT-0603R',
  LEDG: 'KT-0805G',
  LEDB: 'KT-0603B'
};
// ref, device, x, y, extra
const PARTS = [
  ['U1', D.MCU, 5600, 5300],
  ['J1', D.USBC, 1000, 7000],
  ['J2', D.JST2, 900, 6100],
  ['J3', D.HDR8, 8300, 7300],
  ['J4', D.JST2, 9600, 4500],
  ['J5', D.POGO5, 8600, 2400],
  ['JP1', D.HDR2, 4900, 5350],
  ['JP2', D.HDR2, 8600, 3800],
  ['U2', D.TPC, 2600, 6900],
  ['U3', D.LDO, 3600, 6900],
  ['U4', D.MAX, 8300, 4500],
  ['SW1', D.SLIDE, 1200, 6200],
  ['SW2', D.TACT, 900, 2600],
  ['SW3', D.TACT, 1700, 2600],
  ['SW4', D.TACT, 2500, 2600],
  ['SW5', D.TACT, 3300, 2600],
  ['SW6', D.TACT, 4100, 2600],
  ['SW7', D.TACT, 4900, 2600, { dnp: true }],
  ['SW8', D.EC11, 3300, 1500, { dnp: true }],
  ['Y1', D.XTAL, 6200, 6100],
  ['D1', D.LEDR, 3200, 7400],
  ['D2', D.LEDG, 3200, 7100],
  ['D3', D.LEDR, 1000, 3800],
  ['D4', D.LEDG, 1600, 3800],
  ['D5', D.LEDB, 2200, 3800],
  ['R1', D.R100K, 3400, 6000],
  ['R2', D.R100K, 3700, 6000],
  ['R3', D.R24K, 2600, 6400],
  ['R4', D.R1K, 3000, 7400],
  ['R5', D.R1K, 3000, 7100],
  ['R6', D.R10K, 4900, 6100],
  ['R7', D.R10K, 4900, 5600],
  ['R8', D.R330, 1000, 3500],
  ['R9', D.R330, 1600, 3500],
  ['R10', D.R330, 2200, 3500],
  ['R11', D.R51K, 1000, 6500],
  ['R12', D.R51K, 1300, 6500],
  ['C1', D.C10U, 1700, 7000],
  ['C2', D.C10U, 1700, 6100],
  ['C3', D.C47U, 3600, 6500],
  ['C4', D.C10U, 3900, 6500],
  ['C5', D.C1U, 4200, 6500],
  ['C6', D.C100N, 4000, 6000],
  ['C7', D.C100N, 4900, 5850],
  ['C8', D.C47U, 6100, 4900],
  ['C9', D.C100N, 6200, 5600],
  ['C10', D.C100N, 6500, 5600],
  ['C11', D.C100N, 6800, 5600],
  ['C12', D.C100N, 7100, 5600],
  ['C13', D.C1U, 6200, 5300],
  ['C14', D.C100N, 6500, 5300],
  ['C15', D.C20P, 5950, 6100],
  ['C16', D.C20P, 6450, 6100],
  ['C17', D.C1U, 9300, 6800],
  ['C18', D.C100N, 9600, 6800],
  ['C19', D.C1U, 7900, 4000],
  ['C20', D.C100N, 8200, 4000],
  ['C21', D.C100N, 900, 2100],
  ['C22', D.C100N, 1700, 2100],
  ['C23', D.C100N, 2500, 2100],
  ['C24', D.C100N, 3300, 2100],
  ['C25', D.C100N, 4100, 2100]
];
const out = { placed: [], fail: [], dnpTest: null, err: null };
for (const [ref, name, x, y, extra] of PARTS) {
  try {
    const opts = Object.assign({}, base, { libraryUuid: LIB, name, x, y, designator: ref });
    if (extra && extra.dnp) opts.properties = { 'Add into BOM': 'no' };
    const add = await eda.sch_SourcePrimitiveComponent.add(opts);
    const v = add.value || add;
    if (!v || !v.primitiveId) { out.fail.push({ ref, res: add }); continue; }
    out.placed.push({ ref, pid: v.primitiveId, desig: v.designator });
    if (ref === 'SW8') {
      const det = await eda.sch_SourcePrimitiveComponent.get(Object.assign({}, base, { primitiveId: v.primitiveId }));
      const dv = det.value || det;
      out.dnpTest = { keyCount: Object.keys(dv.properties || {}).length, props: dv.properties };
    }
  } catch (e) { out.fail.push({ ref, err: (e && e.message) || String(e) }); }
}
out.count = out.placed.length;
return out;
