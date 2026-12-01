(async () => {
  const out={};
  try{ out.ready = await eda.dmt_Project.getReadyState(); }catch(e){ out.readyErr=String(e); }
  let pcbList=null;
  for(let i=0;i<40;i++){
    try{ pcbList = await eda.dmt_Pcb.getAllPcbsInfo(); }catch(e){ pcbList=null; }
    if(pcbList && pcbList.length) break;
    await new Promise(r=>setTimeout(r,2000));
  }
  out.pcbList = pcbList;
  return JSON.stringify(out);
})()
