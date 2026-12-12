#!/usr/bin/env python3
"""从 DRC json 里挑出 ESD 区 (x 138.4~140.9, y 6.2~8.4) 的违规, 读实际间距"""
import json
import re
import sys

path = sys.argv[1]
d = json.load(open(path))
viol = [v for v in d.get("violations", []) if v.get("type") == "clearance"]


def gap_of(v):
    m = re.search(r"actual ([-\d.]+) mm", v.get("description", ""))
    return float(m.group(1)) if m else None


def in_esd(v):
    for it in v.get("items", []):
        p = it.get("pos") or {}
        x, y = p.get("x", -1), p.get("y", -1)
        if 138.4 <= x <= 140.9 and 6.2 <= y <= 8.4:
            return True
    return False


esd = [v for v in viol if in_esd(v)]
print("  全板 clearance=%d   ESD 区=%d   unconnected=%d" % (
    len(viol), len(esd), len(d.get("unconnected_items", []))))
for v in esd:
    it = v["items"]
    print("    ✗ actual=%s  %s @(%s,%s) || %s @(%s,%s)" % (
        gap_of(v),
        it[0]["description"][:46], it[0]["pos"]["x"], it[0]["pos"]["y"],
        it[1]["description"][:46] if len(it) > 1 else "", 
        it[1]["pos"]["x"] if len(it) > 1 else "", it[1]["pos"]["y"] if len(it) > 1 else ""))
if esd:
    print("    ESD 区最紧 actual = %.4f mm" % min(g for g in (gap_of(v) for v in esd) if g is not None))
