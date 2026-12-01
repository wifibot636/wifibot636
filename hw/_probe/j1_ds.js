const LIB='0819f05c4eef4c71ace90d822a990e87';
const dev=await eda.lib_Device.getByLcscIds(['C9900001620'],LIB);
const d=Array.isArray(dev)?dev[0]:dev;
return {name:d.name, op:d.otherProperty, desc:d.description, sup:d.supplierId};