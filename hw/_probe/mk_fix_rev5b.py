import io

src = io.open(r"E:\6_harness\car-edc\hw\_probe\autofix.js", encoding="utf-8-sig").read()
js = src.replace("const FREE=/^(C|R|D|L)\\d+$/;",
                 "const FREE=/^(C|R|D|L)\\d+$|^(U5|J5|J4|Q2|D5|C13)$/;")
js = js.replace(">3.2*MM", ">2.4*MM")
js = js.replace("for(let it=0;it<25;it++)", "for(let it=0;it<14;it++)")
# export pdf at end
js = js.replace("o.log=log;o.movedTotal=movedTotal;await eda.pcb_Document.save();",
                "o.log=log;o.movedTotal=movedTotal;await eda.pcb_Document.save();"
                "const EXP='E:/6_harness/car-edc/hw/car-edc-hw-v1/exports/';"
                "const pdf=await eda.pcb_ManufactureData.getPdfFile('car-edc-hw-v1_pcb_v0.3g-rev5', EPCB_PdfOutputMethod.MULTI_PAGE_PDF, {displayAttributesAsMenu:false, showOutlineOnly:false});"
                "o.pdfSaved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pdf, 'car-edc-hw-v1_pcb_v0.3g-rev5.pdf');"
                "const pnp=await eda.pcb_ManufactureData.getPickAndPlaceFile('car-edc-hw-v1_CPL_v0.3g-rev5','xlsx','mm');"
                "o.pnpSaved=await eda.sys_FileSystem.saveFileToFileSystem(EXP, pnp, 'car-edc-hw-v1_CPL_v0.3g-rev5.xlsx');"
                "const rat=await eda.pcb_Document.getRatlines({});o.ratlines=rat&&rat.total;")
io.open(r"E:\6_harness\car-edc\hw\_probe\fix_rev5b.js", "w", encoding="utf-8").write(js)
print("wrote fix_rev5b.js")
