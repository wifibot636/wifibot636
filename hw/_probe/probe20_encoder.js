const out = {};
const P = await eda.dmt_Project.getCurrentProjectInfo();
out.project = P && P.uuid;
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const FP = 'a6cb50c41e3346558a408351bf668a71'; // SW-SMD_SIQ-02FVS3_1
const g = await eda.lib_Footprint.getGeometry(FP, LIB);
out.fp = g;
// device info for SW8
const dev = await eda.lib_Device.getByLcscIds(['C2925423'], LIB);
out.device = dev;
out.keys = dev ? Object.keys(dev) : null;
return out;
