#!/usr/bin/env python3
"""读 DRC json: 统计 clearance 违规 / unconnected / 实际间距 / ESD 区专项"""
import json
import re
import sys

path = sys.argv[1]
d = json.load(open(path))
viol = d.get("violations", [])
unconn = d.get("unconnected_items", [])
clr = [v for v in viol if v.get("type") == "clearance"]
print("文件: %s" % path)
print("  violations=%d  其中 clearance=%d  其他类型=%d  unconnected=%d" % (
    len(viol), len(clr), len(viol) - len(clr), len(unconn)))

ESD = re.compile(r"13[89]\.\d|14[01]\.\d")  # 仅用于分类说明, 不做过滤依据


def gap_of(v):
    m = re.search(r"actual ([-\d.]+) mm", v.get("description", ""))
    return float(m.group(1)) if m else None


for v in clr:
    it = v.get("items", [])
    d1 = it[0].get("description", "?")[:48] if it else "?"
    d2 = it[1].get("description", "?")[:48] if len(it) > 1 else "?"
    p1 = it[0].get("pos", {}) if it else {}
    p2 = it[1].get("pos", {}) if len(it) > 1 else {}
    print("   ✗ actual=%s  @(%s,%s)  %s  ||  %s" % (
        gap_of(v), p1.get("x"), p1.get("y"), d1, d2))

gaps = [g for g in (gap_of(v) for v in clr) if g is not None]
if gaps:
    print("  最紧 actual = %.4f mm" % min(gaps))

# unconnected 里是否出现 ESD 的两个网
nets = set()
for u in unconn:
    for it in u.get("items", []):
        nets.add(it.get("description", "")[:40])
esd_hits = [n for n in nets if "USB_D" in n or "ESD" in n]
print("  unconnected 涉及 USB_D/ESD 的项: %d" % len(esd_hits))
for n in sorted(esd_hits)[:8]:
    print("     -", n)
