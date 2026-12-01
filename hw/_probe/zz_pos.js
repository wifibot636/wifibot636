const MM=39.3701;const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const all=await eda.pcb_PrimitiveComponent.getAll()||[];
const inMM=c=>[c.getState_X()/MM,c.getState_Y()/MM];
const pos={};all.forEach(c=>{pos[c.getState_Designator()]=inMM(c).map(v=>Math.round(v*100)/100)});
out.C4=pos.C4; out.C10=pos.C10; out.R1=pos.R1; out.U2=pos.U2; out.U6=pos.U6; out.count=all.length;
// how many comps are outside board rect
out.outside=all.filter(c=>{const [x,y]=inMM(c);return Math.abs(x)>27.5||Math.abs(y)>17.5}).map(c=>[c.getState_Designator(),inMM(c)]);
return out;