const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = {};
try {
  const u = await eda.dmt_Project.createProject('car-edc-hw-v1', 'car-edc-hw-v1', undefined, undefined,
    'EDC car dashboard custom PCB V1 - STM32F411CEU6 55x35mm 2-layer (schematic v0.1)', undefined, 'eprj3');
  out.project = u && (u.value !== undefined ? u.value : u);
} catch (e) { out.err = (e && e.message) || String(e); }
return out;
