#!/usr/bin/env python3
"""造 /tmp 用的 .kicad_pro: 把 Default netclass 的 clearance 抬到指定值 (只读原件, 写 /tmp)"""
import json
import shutil
import sys

src = "HW/PCB/demo_mainboard.kicad_pro"
out = sys.argv[1]
clr = float(sys.argv[2])
shutil.copyfile(src, out)
d = json.load(open(out))
for c in d["net_settings"]["classes"]:
    if c.get("name") == "Default":
        c["clearance"] = clr
json.dump(d, open(out, "w"), indent=2)
print("写出 %s  Default.clearance=%.4f" % (out, clr))
