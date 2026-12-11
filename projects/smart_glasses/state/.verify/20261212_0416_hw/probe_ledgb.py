import pcbnew
b = pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
def mm(v): return round(pcbnew.ToMM(v),4)
for net in ("LED_G","LED_B","LED_G_D"):
    pads=[]
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()==net:
                pads.append((fp.GetReference(), p.GetNumber(), mm(p.GetPosition().x), mm(p.GetPosition().y), mm(p.GetSize().x), mm(p.GetSize().y)))
    print("=== net", net, "pads:", pads)
print("=== tracks on LED_G / LED_B ===")
for t in b.GetTracks():
    if t.GetNetname() in ("LED_G","LED_B"):
        print(t.GetNetname(), t.GetClass(), "w=",mm(t.GetWidth()), "from", (mm(t.GetStart().x),mm(t.GetStart().y)), "to", (mm(t.GetEnd().x),mm(t.GetEnd().y)))
print("=== vias on LED_G / LED_B ===")
for t in b.GetTracks():
    if t.GetNetname() in ("LED_G","LED_B") and t.Type()==pcbnew.PCB_VIA_T:
        print(t.GetNetname(), "via at", (mm(t.GetPosition().x),mm(t.GetPosition().y)), "d=",mm(t.GetWidth()))
