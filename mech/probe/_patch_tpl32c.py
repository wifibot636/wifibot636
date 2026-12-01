import io
import os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "make_template_v3_2.py")
s = io.open(p, encoding="utf-8").read()
s = s.replace('C_GRN, 0.4, "hash"', 'C_GRN, 0.4, "[0.9 0.9] 0"')
s = s.replace('C_GRN, 0.5, "[0.5 0.5] 0"', 'C_GRN, 0.5')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
