const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const d=await eda.pcb_Drc.check(true,false,true)||[];
const flat=[];
function walk(x,cat){ if(Array.isArray(x)){x.forEach(y=>walk(y,cat));return;} if(x&&typeof x==='object'){ if(x.rule||x.sub||x.children){ const name=x.name||x.rule||''; if(Array.isArray(x.children)) {x.children.forEach(ch=>walk(ch,name));return;} if(Array.isArray(x.sub)){x.sub.forEach(ch=>walk(ch,name));return;} } if(x.a!==undefined||x.b!==undefined||x.p1){flat.push(x);} } }
out.topType = d.length;
out.top = d.map(x=>({name:x.name, n:(x.children&&x.children.length)||(x.sub&&x.sub.length)||0}));
const s = d.filter(x=>/SMD Pad to SMD Pad/.test(x.name||''))[0];
if(s){ const kids = s.children||s.sub||[]; out.mdPadPairCount=kids.length; out.sample=kids.slice(0,8).map(k=>JSON.stringify(k).slice(0,300)); }
return out;