import json, io, os
from tidy_lib import PILOT

def L(name):
    p = os.path.join(PILOT, name)
    raw = open(p, 'rb').read()
    if raw[:2] in (b'\xff\xfe', b'\xfe\xff'):
        txt = raw.decode('utf-16')
    elif raw[:3] == b'\xef\xbb\xbf':
        txt = raw[3:].decode('utf-8', 'replace')
    else:
        try:
            txt = raw.decode('utf-8')
        except Exception:
            txt = raw.decode('utf-16')
    i = txt.find('{')
    d = json.loads(txt[i:])
    return d.get('result', d)
