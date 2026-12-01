p=r"E:\6_harness\car-edc\hw\_probe\gen_layout03b.py"
s=open(p,encoding="utf-8").read()
i=s.find("# ------------------------------------------------------------ overlay PNG")
print(s[i-200:i+3000])