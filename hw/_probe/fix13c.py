import io, re
p = r"E:\6_harness\car-edc\hw\_probe\build13c.js"
s = io.open(p, encoding="utf-8").read()
s = s.replace("const MARGIN = 12, STUB = 16;", "const MARGIN = 8, STUB = 16;", 1)
# replace zones block
i = s.index("const ZONES = [")
j = s.index("];", i) + 2
newz = """const ZONES = [
  ['MCU STM32F411CEU6', ['U1','Y1','C4','C5','C6','C7','C8','C9','C10','C11','C12','C13','C14','C15','C16','R6','R7','R1','R2'], [25,380,370,800]],
  ['POWER & CHARGE', ['U2','U3','U6','Q2','SW1','R3','R4','R5','R15','R17','R18','R19','C1','C2','C3','C19','C20','C21','C22','C27','C28','D1','D2'], [390,380,720,800]],
  ['LCD + BACKLIGHT', ['FPC1','Q3','R21','R16','C29','C30','C31'], [740,620,1145,800]],
  ['USB / TYPE-C', ['J1','R11','R12','D3','D4','D5','R8','R9','R10'], [740,380,1145,600]],
  ['KEY / INPUT', ['SW6','SW7','SW9','SW10','SW8','C23','C24','C25'], [25,200,830,360]],
  ['AUDIO', ['U4','J4','JP2','C17','C18'], [25,25,430,180]],
  ['BATTERY PROTECT', ['U5','Q1','J2','R13','R14','C26'], [450,25,690,180]],
  ['DEBUG', ['J5','JP1'], [700,25,850,180]]
];"""
s = s[:i] + newz + s[j:]
# fix refs
s = s.replace("  geo = {};\n  for (const ref of refs) {", "  geo = {};\n  const refs = Object.keys(REF_DEV);\n  for (const ref of refs) {", 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched", len(s))