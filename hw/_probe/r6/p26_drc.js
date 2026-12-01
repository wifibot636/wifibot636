const out={ok:false,errors:[]};
try{
  const drc=await eda.pcb_Drc.check(true,false,true);
  const items=[];
  function walk(node){
    if(!node) return;
    if(Array.isArray(node)){ for(const n of node) walk(n); return; }
    if(typeof node!=='object') return;
    if(node.count!==undefined && (node.list||node.errorType)){
      for(const v of (node.list||[])) items.push(v);
      return;
    }
    for(const k of Object.keys(node)) walk(node[k]);
  }
  walk(drc);
  out.total=items.length;
  out.items=items.map(v=>({
    type:v.errorType, objType:v.errorObjType, rule:v.ruleName,
    o1:(v.obj1||{}).suffix, o2:(v.obj2||{}).suffix, layer:v.layer,
    min:(v.explanation&&v.explanation.param)?v.explanation.param.minDistance:null,
    should:(v.explanation&&v.explanation.param)?v.explanation.param.shouldBe:null
  }));
  out.ok=true;
}catch(e){ out.errors.push('FATAL:'+e.message); }
return out;
