const MM=39.3701;const LIB='0819f05c4eef4c71ace90d822a990e87';
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const sch=(await eda.dmt_Schematic.getAllSchematicsInfo())[0];
const imp=await eda.pcb_Document.importChanges(sch.uuid,true);
await new Promise(r=>setTimeout(r,1200));
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];const by={};comps.forEach(c=>by[c.getState_Designator()]=c);
const out={imp,comps:comps.length};
if(by['J1']){
  await eda.pcb_PrimitiveComponent.modify(by['J1'],{x:-23.88*MM,y:-12.3*MM,rotation:270,layer:1});
  out.j1=[by['J1'].getState_X()/MM,by['J1'].getState_Y()/MM,by['J1'].getState_Rotation(),by['J1'].getState_Layer()];
}
await new Promise(r=>setTimeout(r,600));await eda.pcb_Document.save();
function flatten(l,o){for(const e of l||[]){if(Array.isArray(e))flatten(e,o);else if(e&&Array.isArray(e.list))flatten(e.list,o);else if(e&&e.errorObjType)o.push(e);}return o;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const o={byType:{},left:[]};errs.forEach(e=>{o.byType[e.errorObjType]=(o.byType[e.errorObjType]||0)+1;});
o.left=errs.filter(e=>e.errorObjType.indexOf(' to ')>0||e.errorObjType==='Board Outline to SMD Pad'||e.errorObjType==='Netlist Error').map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix}));
o.imp=imp;o.comps=comps.length;o.j1=out.j1;
// independent pad-frame check for J1 using footprint geometry
const fpUuid='ee4827d437684f718e4ab04083cb1a4c';
const g=await eda.lib_Footprint.getGeometry(fpUuid,LIB);
if(g&&g.pads&&by['J1']){
  const ax=by['J1'].getState_X(),ay=by['J1'].getState_Y();
  const rad=by['J1'].getState_Rotation()*Math.PI/180;
  const cs=Math.cos(rad),sn=Math.sin(rad);
  const rows=[];
  for(const p of g.pads){
    const lx=p.x, ly=p.y;
    // rot270 EDA mapping CCW: (x,y)->(y,-x) for 270deg => x' = lx*cos - ly*sin, y' = lx*sin + ly*cos
    const bx=ax + lx*cs - ly*sn, byy=ay + lx*sn + ly*cs;
    const halfX=(Math.abs(cs)*p.width+Math.abs(sn)*p.height)/2;
    const halfY=(Math.abs(sn)*p.width+Math.abs(cs)*p.height)/2;
    const dLeft=(bx-halfX)-(-27.5*MM), dRight=(27.5*MM)-(bx+halfX), dBottom=(byy-halfY)-(-17.5*MM), dTop=(17.5*MM)-(byy+halfY);
    rows.push({n:p.padNumber,x:+(bx/MM).toFixed(2),y:+(byy/MM).toFixed(2),min:+(Math.min(dLeft,dRight,dBottom,dTop)/MM).toFixed(3)});
  }
  rows.sort((a,b)=>a.min-b.min);
  o.padFrame=rows;
}
return o;