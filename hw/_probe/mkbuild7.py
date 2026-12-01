# -*- coding: utf-8 -*-
import os
os.chdir(r'E:\6_harness\car-edc\hw\_probe')
src = open('build6.js', encoding='utf-8').read()

# 1) net fixes
src = src.replace("USB_DP: ['J1:A6', 'J1:B6', 'U1:32'], USB_DM: ['J1:A7', 'J1:B7', 'U1:33'],",
                  "USB_DP: ['J1:A6', 'J1:B6', 'U1:33'], USB_DM: ['J1:A7', 'J1:B7', 'U1:32'],\n  SWDIO: ['U1:34', 'J5:2'], SWCLK: ['U1:37', 'J5:3'],")
src = src.replace("'3V3': ['U3:5',", "'3V3': ['U1:1', 'U3:5',")
src = src.replace("'J4:2', 'J5:5',", "'J5:5',")

# 2) replace acquisition block
start = src.index("try {\n  let iv = null, pageUuid = null;")
end = src.index("  for (const name of Object.values(D)) { try { await measure(name);")
new_block = '''try {
  let iv = null, pageUuid = null, pageName = null, oldPages = [];
  const cur = await eda.dmt_Project.getCurrentProjectInfo();
  const curV = cur.value !== undefined ? cur.value : cur;
  P = (curV && curV.uuid) || '';
  out.projectUuid = P;
  const sl = await eda.dmt_Schematic.getAllSchematicsInfo();
  const slv = sl.value !== undefined ? sl.value : sl;
  const sla = Array.isArray(slv) ? slv : (slv && slv.items) || [];
  if (!sla.length) throw new Error('no schematic');
  const schUuid = sla[0].uuid;
  const info0 = await eda.dmt_Schematic.getSchematicInfo(schUuid);
  const iv0 = info0.value !== undefined ? info0.value : info0;
  oldPages = (iv0.page || []).map(p => p.uuid);
  out.oldPages = oldPages;
  out.schName = iv0.name;
  const np = await eda.dmt_Schematic.createSchematicPage(schUuid);
  const newUuid = typeof np === 'string' ? np : (np && (np.value !== undefined ? np.value : np));
  out.newPageUuid = newUuid;
  await sleep(2500);
  const pl = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const plv = pl.value !== undefined ? pl.value : pl;
  const pla = Array.isArray(plv) ? plv : (plv && plv.items) || [];
  out.pagesNow = pla.map(x => [x.uuid, x.name]);
  const mine = pla.find(x => x.uuid === newUuid) || pla[pla.length - 1];
  pageUuid = mine.uuid; pageName = mine.name;
  base = { projectId: P, schematicName: iv0.name, pageName };
  out.base = base;
'''
src = src[:start] + new_block + src[end:]

# 3) delete old pages before export
old_pre = "  await sleep(3000);\n  const tab = await eda.dmt_EditorControl.openDocument(pageUuid);"
new_pre = """  await sleep(3000);
  for (const op of oldPages) { try { await eda.dmt_Schematic.deleteSchematicPage(op); out.deleted = (out.deleted || 0) + 1; } catch (e) { out.err.push('delpage:' + ((e && e.message) || e)); } }
  await sleep(2000);
  const tab = await eda.dmt_EditorControl.openDocument(pageUuid);"""
assert old_pre in src, 'pre-export anchor missing'
src = src.replace(old_pre, new_pre)
open('build7.js', 'w', encoding='utf-8', newline='\n').write(src)
print('build7 written', len(src))
