import json
from tidy_lib import *

d = load('destagger-dry.json')
r = res(d)
print(json.dumps(r, ensure_ascii=False, indent=1)[:4000])
