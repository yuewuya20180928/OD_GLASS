import pcbnew
b = pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
def mm(v): return round(pcbnew.ToMM(v),4)
fp = b.FindFootprintByReference("J_SOM_P4")
pads = {}
for p in fp.Pads():
    pads[int(p.GetNumber())] = (p.GetNetname(), mm(p.GetPosition().x), mm(p.GetPosition().y), mm(p.GetSize().x), mm(p.GetSize().y))
print("=== row/column structure ===")
for n in (1,2,3,4,19,20,21,22,23,24):
    print(n, pads.get(n))
print("=== used pins (net != GND) + same-row neighbours ===")
for n in sorted(pads):
    net = pads[n][0]
    if net and net != "GND":
        nb = [pads.get(n-2), pads.get(n+2)]
        print("pin%-3d net=%-16s at x=%.2f y=%.2f  same-row nbrs: %s" % (n, net, pads[n][1], pads[n][2], nb))
print("=== GND pads count / empty count ===")
print("total pads", len(pads), "gnd", sum(1 for v in pads.values() if v[0]=="GND"), "empty", sum(1 for v in pads.values() if not v[0]))
