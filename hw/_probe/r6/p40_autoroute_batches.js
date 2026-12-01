// p40_autoroute_batches.js - autoroute in net batches (GND excluded -> copper pour later)
const out={ok:false,batches:[],errors:[]};
function sleep(ms){return new Promise(r=>setTimeout(r,ms));}
const BATCHES=[
  ['VSYS','SYS','3V3','VBUS_5V','BAT_RAW','VBUS_DET','BAT_SENSE','PROT_VDD','PROT_VM','PROT_D','PROT_COUT','PROT_DOUT'],
  ['LCD_RST','LCD_DC','LCD_MOSI','LCD_SCK','LCD_CS','LCD_BSW','LCD_LEDP','LCD_LEDA','LCD_PWR'],
  ['USB_DM','USB_DP','CC1','CC2','SWDIO','SWCLK','OSC_IN','OSC_OUT','NRST','BOOT0','VCAP'],
  ['SPK_N','SPK_P','I2S_LRCK','I2S_BCLK','I2S_DIN'],
  ['LED_R','LED_G','LED_B','LEDR_K','LEDG_K','LEDB_K'],
  ['BTN_THROTTLE','BTN_BRAKE','BTN_START','BTN_MODE','ENC_A','ENC_B','ENC_SW'],
  ['CE_N','CHRG_N','CHRG_A','STDBY_N','STDBY_A','GATE','B_MINUS','PROG_2K4','GAIN']
];
try{
  const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
  await sleep(3000);
  try{ out.ready=await eda.dmt_EditorControl.waitForDocumentReady(tab,60000); }catch(e){ out.errors.push('wait:'+e.message); }
  try{ await eda.dmt_EditorControl.activateDocument(tab); }catch(e){ out.errors.push('act:'+e.message); }
  await sleep(1500);
  for(let i=0;i<15;i++){ try{ const c=await eda.pcb_PrimitiveComponent.getAll(); if(c&&c.length) break; }catch(e){} await sleep(800); }
  const t0=Date.now();
  for(let bi=0;bi<BATCHES.length;bi++){
    const nets=BATCHES[bi];
    const rec={i:bi+1,nets:nets};
    try{
      const t=Date.now();
      const res=await eda.pcb_Document.autoRouting({RoutingNets:nets, ignoreNets:['GND'], cornerStyle:0, optimization:1, existingPrimitiveMode:'keep', layers:[1,2]});
      rec.ms=Date.now()-t;
      rec.res=JSON.parse(JSON.stringify(res||{}));
    }catch(e){ rec.error=e.message; out.errors.push('batch'+bi+':'+e.message); }
    try{ rec.save=await eda.pcb_Document.save(); }catch(e){ out.errors.push('save'+bi+':'+e.message); }
    try{ const rat=await eda.pcb_Document.getRatlines({}); rec.ratAfter=rat?rat.total:null; }catch(e){}
    out.batches.push(rec);
  }
  out.totalMs=Date.now()-t0;
  try{ const lines=await eda.pcb_PrimitiveLine.getAll(); out.nLines=lines?lines.length:null; }catch(e){}
  try{ const vias=await eda.pcb_PrimitiveVia.getAll(); out.nVias=vias?vias.length:null; }catch(e){}
  const rat=await eda.pcb_Document.getRatlines({}); out.ratTotal=rat?rat.total:null;
  out.ok=true;
}catch(e){ out.errors.push('FATAL:'+e.message+' | '+(e.stack||'')); }
return out;
