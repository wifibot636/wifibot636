const MM=39.3701;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const res={};
for(let i=0;i<40;i++){ const s=await eda.dmt_Project.getReadyState(); if(s==='ready'){res.readyAt=i;break;} await sleep(1000); }
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);
const tabId=(tab&&tab.tabId)?tab.tabId:tab;
try{ await eda.dmt_EditorControl.activateDocument(tabId); }catch(e){ res.actErr=String(e); }
try{ res.waitReady=await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);}catch(e){ res.waitErr=String(e);}
const dump=async()=>{const a=await eda.pcb_PrimitiveComponent.getAll(); if(!a) return null; return a.map(c=>({r:c.getState_Designator(),x:+(c.getState_X()/MM).toFixed(3),y:+(c.getState_Y()/MM).toFixed(3),rot:c.getState_Rotation()||0,layer:c.getState_Layer(),fp:(c.getState_Footprint()||{}).name})).sort((p,q)=>p.r<q.r?-1:p.r>q.r?1:0);};
let before=null;
for(let i=0;i<25;i++){ await sleep(3000); try{before=await dump();}catch(e){before=null;} if(before&&before.length) break; }
res.beforeN = before?before.length:null;
res.beforeDes = before?before.map(o=>o.r).join(','):null;
res.beforeRows = before? before.filter(o=>['J3','J1','SW9','U1','FPC1','C11','C14','C19','C21','Q1','U3'].includes(o.r)) : null;
if(!before){ res.fail='no components'; return res; }
try{ res.import=JSON.stringify(await eda.pcb_Document.importChanges('12ed5522a3996984', true)).slice(0,1500);}catch(e){res.importErr=String(e);}
await sleep(8000);
let after=null;
for(let i=0;i<10;i++){ try{ after=await dump(); if(after&&after.length) break; }catch(e){res.dumpErr=String(e);} await sleep(3000); }
res.afterN=after?after.length:null;
res.after=after;
try{ const rat=await eda.pcb_Document.getRatlines({}); res.rat=rat&&rat.total;}catch(e){res.ratErr=String(e);}
return res;
