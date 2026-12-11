import pcbnew, math
def mm(v): return round(pcbnew.ToMM(v),4)
def seg_pt_d(pt,a,c):
    ax,ay=a; cx,cy=c; px,py=pt; dx,dy=cx-ax,cy-ay
    if dx==0 and dy==0: return math.hypot(px-ax,py-ay)
    t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
def analyse(path,label):
    b=pcbnew.LoadBoard(path)
    LAYERS={"F.Cu":pcbnew.F_Cu,"In2.Cu":pcbnew.In2_Cu,"In4.Cu":pcbnew.In4_Cu,"In6.Cu":pcbnew.In6_Cu}
    segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
    vias=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
    pads=[]
    for fp in b.GetFootprints():
        for p in fp.Pads():
            sz=p.GetSize(); pos=p.GetPosition()
            pads.append((fp.GetReference()+"."+p.GetNumber(), p.GetNetname(), mm(pos.x), mm(pos.y), mm(sz.x), mm(sz.y)))
    print("="*18,label)
    # candidate escape lanes for LED_G out of pad19 (x=31.20,y=50.96) going +y (south)
    print("  lane  layer   | clearance at stub top (y=50.96+L) and at each +0.05 step to y=53.6")
    for L in (0.40,0.60,0.90,1.20,1.45,1.80,2.16,2.40):
        y=50.96+L
        # nearest copper (track/via) on F.Cu, and nearest pad
        best=(99,None); padbest=(99,None)
        for t in segs:
            if b.GetLayerName(t.GetLayer())!="F.Cu": continue
            a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
            d=seg_pt_d((31.20,y),a,c)-mm(t.GetWidth())/2.0
            if d<best[0]: best=(round(d,3),t.GetNetname())
        for v in vias:
            q=(mm(v.GetPosition().x),mm(v.GetPosition().y))
            d=math.hypot(31.20-q[0],y-q[1])-0.30
            if d<padbest[0]: padbest=(round(d,3),v.GetNetname()+"/VIA")
        for ref,net,px,py,pw,ph in pads:
            if net=="LED_G": continue
            dx=max(abs(31.20-px)-pw/2.0,0.0); dy=max(abs(y-py)-ph/2.0,0.0)
            d=math.hypot(dx,dy)
            if d<padbest[0]: padbest=(round(d,3),ref+"/"+net)
        print("   L=%.2f y=%.2f  F.Cu track clr=%.3f(%s)  nearest PAD/VIA clr=%.3f(%s)" % (L,y,best[0],best[1],padbest[0],padbest[1]))
analyse("HW/PCB/demo_mainboard.kicad_pcb","OFFICIAL")
analyse("tmp/iss449/iss449f1g_trip020z/iss449f1g_trip020z.kicad_pcb","ARMZ")
