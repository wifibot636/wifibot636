const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
await new Promise(r=>setTimeout(r,1500));
const tries=[];let job=null;
async function tryStart(label,args){
  try{
    if(args===null){ job=await eda.pcb_Document.startAutoRouting(); }
    else { job=await eda.pcb_Document.startAutoRouting(args); }
    tries.push(label+':ok');return true;
  }catch(e){tries.push(label+':ERR '+e.message);return false;}
}
if(!(await tryStart('noargs',null))){
  if(!(await tryStart('layersOnly',{layers:[1,2]}))){
    await tryStart('full',{RoutingNets:['GND','3V3','VSYS','SYS','VBUS_5V','BAT_RAW'], ignoreNets:['NC'], cornerStyle: EPCB_AutoRoutingCornerStyle.DEGREE_45, optimization: EPCB_AutoRoutingOptimization.COMPLETION, layers:[1,2]});
  }
}
return {tries,job:job?JSON.stringify(job).slice(0,400):null};