const out={steps:[]};
const pcb=(await eda.dmt_Pcb.getAllPcbsInfo())[0];
const all=await eda.pcb_PrimitiveComponent.getAll()||[];
const byLayer={};let outside=[];
all.forEach(c=>{const L=c.getState_Layer();byLayer[L]=(byLayer[L]||0)+1;const x=c.getState_X(),y=c.getState_Y();if(Math.abs(x)>1083.7||Math.abs(y)>689.9)outside.push(c.getState_Designator());});
out.placement={count:all.length,byLayer,outside};
const rl=await eda.pcb_Document.getRatlines({});
out.ratlines={total:rl?rl.total:null};
const drc=await eda.pcb_Drc.check(true,false,true);
const summary=[];function walk(n,d){if(!n||typeof n!=='object')return;if(Array.isArray(n)){n.forEach(x=>walk(x,d));return;}const name=n.name||n.errorType||n.ruleName||'';const kids=n.list;if(Array.isArray(kids)){summary.push({d,name,count:kids.length});if(d<2)kids.forEach(k=>walk(k,d+1));}}
walk(drc,0);out.drcTop=summary.filter(s=>s.d===1);out.drcL2=summary.filter(s=>s.d===2);
return out;