const MM=39.3701;const EXP='E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';
const fs=eda.sys_FileSystem;
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid);const tabId=tab.tabId||tab;
await eda.dmt_EditorControl.activateDocument(tabId);await eda.dmt_EditorControl.waitForDocumentReady(tabId,60000);
const comps=await eda.pcb_PrimitiveComponent.getAll()||[];
const rows=comps.map(c=>({ref:c.getState_Designator(),x:+(c.getState_X()/MM).toFixed(2),y:+(c.getState_Y()/MM).toFixed(2),layer:c.getState_Layer(),rot:c.getState_Rotation()}));
await fs.saveFileToFileSystem(EXP,new File([JSON.stringify(rows)],'pos_now.json'),'pos_now.json');
function flatten(l,out){for(const e of l||[]){if(Array.isArray(e))flatten(e,out);else if(e&&Array.isArray(e.list))flatten(e.list,out);else if(e&&e.errorObjType)out.push(e);}return out;}
const errs=flatten(await eda.pcb_Drc.check(true,false,true)||[],[]);
const drc={total:errs.length,byType:{},errors:[]};errs.forEach(e=>{drc.byType[e.errorObjType]=(drc.byType[e.errorObjType]||0)+1;});
drc.errors=errs.filter(e=>e.errorObjType.indexOf('Pad')>=0&&e.errorObjType.indexOf(' to ')>0||e.errorObjType==='Board Outline to SMD Pad').map(e=>({t:e.errorObjType,o1:(e.obj1||{}).suffix,o2:(e.obj2||{}).suffix}));
await fs.saveFileToFileSystem(EXP,new File([JSON.stringify(drc,null,1)],'drc_now.json'),'drc_now.json');
const pdf=await eda.pcb_ManufactureData.getPdfFile('pcb_placement_v03g_rev4',EPCB_PdfOutputMethod.MULTI_PAGE_PDF,{displayAttributesAsMenu:false,showOutlineOnly:false});
const p1=pdf?await fs.saveFileToFileSystem(EXP,pdf,'car-edc-hw-v1_pcb_v0.3g-rev4.pdf'):false;
const pnp=await eda.pcb_ManufactureData.getPickAndPlaceFile('pnp_v03g_rev4','xlsx','mm');
const p2=pnp?await fs.saveFileToFileSystem(EXP,pnp,'car-edc-hw-v1_CPL_v0.3g-rev4.xlsx'):false;
return {count:rows.length,pdf:p1,pnp:p2,drc:drc.byType,realErrors:drc.errors.length};