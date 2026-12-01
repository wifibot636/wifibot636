import json, re, collections

s = open(r'E:\6_harness\car-edc\hw\_pilot\geom-now.json', encoding='utf-8').read()
m = re.search(r'\{.*\}', s, re.S)
d = json.loads(m.group(0))
r = d.get('result', d)
print('top keys', list(r.keys()))
for k, v in r.items():
    if isinstance(v, list):
        print(' list', k, len(v), json.dumps(v[0], ensure_ascii=False)[:400] if v else '')
