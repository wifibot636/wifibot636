const MM=39.3701;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const res={stages:[]};
const st=(k,v)=>{res.stages.push(k+':'+JSON.stringify(v));};
for(let i=0;i<30;i++){ const s=await eda.dmt_Project.getReadyState(); st('ready',s); if(s==='ready') break; await sleep(1000); }
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0]; res.pcbUuid=pcb.uuid;
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid); const tabId=(tab&&tab.tabId)?tab.tabId:tab; res.tabId=tabId; st('tab',tab);
try{ st('act',await eda.dmt_EditorControl.activateDocument(tabId)); }catch(e){ st('actErr',String(e)); }
try{ st('waitReady',await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000)); }catch(e){ st('waitErr',String(e)); }
let comps=null;
for(let i=0;i<20;i++){ await sleep(3000); try{ comps=await eda.pcb_PrimitiveComponent.getAll(); }catch(e){ res.lastErr=String(e); comps=null; } st('try'+i, comps?comps.length:null); if(comps&&comps.length) break; }
res.n=comps?comps.length:null;
try{ const tr=await eda.dmt_EditorControl.getSplitScreenTree(); res.tree=JSON.stringify(tr).slice(0,3000);}catch(e){res.treeErr=String(e);}
if(comps) res.des=comps.map(c=>c.getState_Designator()).sort();
return res;
