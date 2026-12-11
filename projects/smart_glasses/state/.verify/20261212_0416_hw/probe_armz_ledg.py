import pcbnew, math
def mm(v): return round(pcbnew.ToMM(v),4)
path="tmp/iss449/iss449f1g_trip020z/final_clrfix_iss449f1g_trip020z.kicad_pcb"
b = pcbnew.LoadBoard(path)
segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
vias=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
fp=b.FindFootprintByReference("J_SOM_P4")
for pn in ("19","21"):
    p=fp.FindPadByNumber(pn)
    pos=(mm(p.GetPosition().x),mm(p.GetPosition().y))
    print("=== armZ pad%s net=%s at %s" % (pn,p.GetNetname(),pos))
    out=[]
    for t in segs:
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        for q in (a,c):
            d=math.hypot(q[0]-pos[0],q[1]-pos[1])
            if d<1.6: out.append((round(d,3),t.GetNetname(),mm(t.GetWidth()),q))
    for v in vias:
        q=(mm(v.GetPosition().x),mm(v.GetPosition().y))
        d=math.hypot(q[0]-pos[0],q[1]-pos[1])
        if d<1.6: out.append((round(d,3),v.GetNetname()+'/VIA',mm(v.GetWidth()),q))
    for o in sorted(set(out))[:25]: print("   ",o)
print("=== LED_G/LED_B tracks in armZ (near x<40) ===")
for t in segs:
    if t.GetNetname() in ("LED_G","LED_B","LED_G_D"):
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if max(a[0],c[0])<42: print("   ",t.GetNetname(),mm(t.GetWidth()),a,"->",c)
