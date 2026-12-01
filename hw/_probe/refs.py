import json
p=r"E:\6_harness\car-edc\hw\car-edc-hw-v1\exports\car-edc-hw-v1_netlist_v0.3.txt"
j=json.load(open(p,encoding="utf-8"))
refs=[]
for k,c in j["components"].items():
    refs.append(c["props"].get("Designator"))
print(len(refs))
print(sorted(refs))