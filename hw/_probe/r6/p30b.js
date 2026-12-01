async () => JSON.stringify({ready: await eda.dmt_Project.getReadyState(), list: await eda.dmt_Pcb.getAllPcbsInfo()})
