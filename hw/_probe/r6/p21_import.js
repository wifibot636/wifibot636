const MM=39.3701;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const res={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
res.pcbUuid=pcb.uuid;
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId=(tab&&tab.tabId)?tab.tabId:tab; res.tabId=tabId;
try{await eda.dmt_EditorControl.activateDocument(tabId);}catch(e){res.actErr=String(e);}
try{res.wait=await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);}catch(e){res.waitErr=String(e);}
await sleep(5000);
const dump=async()=>{const a=await eda.pcb_PrimitiveComponent.getAll(); if(!a) return null; return a.map(c=>({r:c.getState_Designator(),x:+(c.getState_X()/MM).toFixed(3),y:+(c.getState_Y()/MM).toFixed(3),rot:c.getState_Rotation()||0,layer:c.getState_Layer(),fp:(c.getState_Footprint()||{}).name})).sort((p,q)=>p.r<q.r?-1:p.r>q.r?1:0);};
res.before=await dump();
const pl=await eda.pcb_PrimitivePolyline.getAll(); res.nPoly=pl?pl.length:null;
const pads=await eda.pcb_PrimitivePad.getAll(); res.nPads=pads?pads.length:null;
try{const rat=await eda.pcb_Document.getRatlines({}); res.rat0=rat&&rat.total;}catch(e){res.ratErr=String(e);}
try{res.import=JSON.stringify(await eda.pcb_Document.importChanges('12ed5522a3996984', true)).slice(0,2000);}catch(e){res.importErr=String(e);}
await sleep(6000);
res.after=await dump();
try{const rat=await eda.pcb_Document.getRatlines({}); res.rat1=rat&&rat.total;}catch(e){res.rat1Err=String(e);}
res.nPadsAfter=((await eda.pcb_PrimitivePad.getAll())||[]).length;
return res;
