import pcbnew
b = pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
def mm(v): return round(pcbnew.ToMM(v),4)
fp = b.FindFootprintByReference("J_SOM_P4")
# map pad -> connected track endpoints
segs = [t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
def near(pt, q, tol=0.02):
    return abs(pt[0]-q[0])<tol and abs(pt[1]-q[1])<tol
print("=== J_SOM_P4 used pads: first attached track direction ===")
for p in fp.Pads():
    net = p.GetNetname()
    if not net or net=="GND": continue
    pos = (mm(p.GetPosition().x), mm(p.GetPosition().y))
    for t in segs:
        if t.GetNetname()!=net: continue
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if near(a,pos) or near(c,pos):
            other = c if near(a,pos) else a
            dx=other[0]-pos[0]; dy=other[1]-pos[1]
            dirn = ("+x" if dx>0 else "-x") if abs(dx)>abs(dy) else ("+y" if dy>0 else "-y")
            print("pad%-3s net=%-16s at %s -> first seg to %s dir=%s w=%.2f" % (p.GetNumber(), net, pos, other, dirn, mm(t.GetWidth())))
            break
