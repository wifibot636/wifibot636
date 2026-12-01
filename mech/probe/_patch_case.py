import io

P = r"E:\6_harness\car-edc\mech\build_case_v031.py"
s = io.open(P, encoding="utf-8").read()
n0 = s.count("SCREW_X=55.0")
s = s.replace("SCREW_X=55.0", "SCREW_X=54.6")
n1 = s.count('P["SPK_CX"], P["SPK_CY"], 8.5')
s = s.replace('P["SPK_CX"], P["SPK_CY"], 8.5', 'P["SPK_CX"], P["SPK_CY"], 8.3')
old = '("back grille open", back, (P["SPK_CX"] + P["GRILLE_R1"], P["SPK_CY"], 0.3), False)'
new = '("back grille open", back, (P["SPK_CX"], P["SPK_CY"] + P["GRILLE_R1"], 0.3), False)'
n2 = s.count(old)
s = s.replace(old, new)
io.open(P, "w", encoding="utf-8").write(s)
print("screw", n0, "ring", n1, "grille", n2)
