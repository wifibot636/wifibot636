const out={};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const polys=await eda.pcb_PrimitivePolyline.getAll()||[];
out.n=polys.length;
out.items=polys.map(p=>{
  const o={id:p.getState_PrimitiveId?p.getState_PrimitiveId():'',layer:p.getState_Layer?p.getState_Layer():null};
  try{const pl=p.getState_Polygon?p.getState_Polygon():null;o.poly=pl?JSON.stringify(pl).slice(0,300):'';}catch(e){o.poly='err:'+e.message;}
  return o;
});
return out;