import pcbnew, os
b = pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
def mm(v): return round(pcbnew.ToMM(v),4)
print("=== J_SOM_P4 pads (num, net, x, y, size) ===")
fp = b.FindFootprintByReference("J_SOM_P4")
rows=[]
for p in fp.Pads():
    net = p.GetNetname()
    sz = p.GetSize()
    rows.append((p.GetNumber(), net, mm(p.GetPosition().x), mm(p.GetPosition().y), mm(sz.x), mm(sz.y)))
for r in sorted(rows, key=lambda x: int(x[0]) if x[0].isdigit() else 999):
    if r[1] in ("LED_G","LED_B","GND") or (r[0].isdigit() and 15<=int(r[0])<=25):
        print(r)
print("=== all J_SOM_P4 pads with non-GND nets ===")
for r in sorted(rows, key=lambda x: int(x[0]) if x[0].isdigit() else 999):
    if r[1] not in ("GND","",):
        print(r)
