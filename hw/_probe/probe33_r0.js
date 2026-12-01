const out={};
const LIB='0819f05c4eef4c71ace90d822a990e87';
for (const q of ['0402WGF0000','0402 0R','0Ω 0402','0402WGF0R00']) {
  try { const r = await eda.lib_Device.search(q, LIB, [], undefined, 1, 8); const l=(r&&r.value!==undefined)?r.value:r; out[q]=(l||[]).map(d=>[d.name,d.supplierId,d.uuid]); } catch(e){ out[q]=String(e); }
}
return out;
