import sys,json
sys.stdout.reconfigure(encoding='utf-8')
d={r['d']:r for r in json.load(open(r'E:\6_harness\car-edc\hw\_probe\r6\plan_final.json',encoding='utf-8'))}
for k in ['SW8','SW9','SW10','J1','J2','J4','J5']:
    print(k, d[k]['rot'], d[k]['layer'], d[k]['x'], d[k]['y'])
