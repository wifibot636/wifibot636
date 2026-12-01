import io,re
p=r"pcb_deoverlap.js"
s=io.open(p,encoding="utf-8").read()
s=s.replace("""  const s = (e.obj1Suffix || '') + ' | ' + (e.obj2Suffix || '');""",
"""  const s = (e.obj1 && e.obj1.suffix || '') + ' | ' + (e.obj2 && e.obj2.suffix || '') + ' | ' +
    (e.errData && (e.errData.obj1Suffix || '') + ' | ' + (e.errData.obj2Suffix || ''));""")
io.open(p,"w",encoding="utf-8").write(s)
print("patched")