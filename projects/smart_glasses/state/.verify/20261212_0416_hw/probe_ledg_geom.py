import pcbnew, math
def mm(v): return round(pcbnew.ToMM(v),4)
for tag, path in (("OFFICIAL","HW/PCB/demo_mainboard.kicad_pcb"),
                  ("ARMZ_FINAL","tmp/iss449/iss449f1g_trip020z/final_clrfix_iss449f1g_trip020z.kicad_pcb")):
    b = pcbnew.LoadBoard(path)
    print("="*20, tag, path)
    segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
    vias=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
    fp=b.FindFootprintByReference("J_SOM_P4")
    for pn in ("19","21","17","18","20"):
        p=fp.FindPadByNumber(pn)
        if p is None: continue
        pos=(mm(p.GetPosition().x),mm(p.GetPosition().y))
        print(" pad%s net=%-8s at %s size %.2fx%.2f" % (pn,p.GetNetname(),pos,mm(p.GetSize().x),mm(p.GetSize().y)))
        near=[]
        for t in segs:
            a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
            for q in (a,c):
                d=math.hypot(q[0]-pos[0],q[1]-pos[1])
                if d<2.0:
                    near.append((round(d,3),t.GetNetname(),t.GetClass(),mm(t.GetWidth()),q))
        for v in vias:
            q=(mm(v.GetPosition().x),mm(v.GetPosition().y))
            d=math.hypot(q[0]-pos[0],q[1]-pos[1])
            if d<2.0: near.append((round(d,3),v.GetNetname(),'VIA',mm(v.GetWidth()),q))
        for n in sorted(near)[:14]:
            print("    d=%.3f net=%-16s %s w=%.2f at %s" % n)
    # what is in the channel band y 51.4..53.6 for x 29..36
    print(" -- channel copper x in [29,36], y in [51.4,53.6] --")
    rows=[]
    for t in segs:
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if min(a[1],c[1])>=51.3 and max(a[1],c[1])<=53.7 and max(a[0],c[0])>=28.0 and min(a[0],c[0])<=37.0:
            rows.append((t.GetNetname(), mm(t.GetWidth()), a, c))
    for r in sorted(set(rows))[:40]: print("   ",r)
