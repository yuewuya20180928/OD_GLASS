import pcbnew, math, csv
def mm(v): return round(pcbnew.ToMM(v),4)
def seg_pt_d(pt,a,c):
    ax,ay=a; cx,cy=c; px,py=pt; dx,dy=cx-ax,cy-ay
    if dx==0 and dy==0: return math.hypot(px-ax,py-ay)
    t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
def table(path,tag):
    b=pcbnew.LoadBoard(path)
    segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
    vias=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
    pads=[]
    for f in b.GetFootprints():
        for p in f.Pads():
            pos=p.GetPosition(); sz=p.GetSize()
            pads.append((f.GetReference()+"."+p.GetNumber(),p.GetNetname(),mm(pos.x),mm(pos.y),mm(sz.x),mm(sz.y)))
    fp=b.FindFootprintByReference("J_SOM_P4")
    P={int(p.GetNumber()):(p.GetNetname(),mm(p.GetPosition().x),mm(p.GetPosition().y)) for p in fp.Pads()}
    tbl={r['num']:r for r in csv.DictReader(open('HW/PCB/FET3572C_PIN_TABLE.csv',encoding='utf-8')) if r['conn']=='P4'}
    print("="*22,tag)
    print("pin row  x     our_net      ball    gpio          vol   def                    escape_lane  best_clr@stub  blockers")
    for n in sorted(P):
        net,x,y=P[n]
        r=tbl.get(str(n),{})
        row = 1 if n%2==1 else 2
        if row==1: tip=(x, y+1.20)   # +y into corridor
        else:      tip=(x, y-1.20)   # -y into corridor
        best=99; blockers=[]
        for t in segs:
            if t.GetNetname()==net: continue
            a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
            d=seg_pt_d(tip,a,c)-mm(t.GetWidth())/2.0
            if d<best: best=d; blockers=[t.GetNetname()+"("+b.GetLayerName(t.GetLayer())+")"]
        for v in vias:
            q=(mm(v.GetPosition().x),mm(v.GetPosition().y))
            d=math.hypot(tip[0]-q[0],tip[1]-q[1])-0.30
            if d<best: best=d; blockers=[v.GetNetname()+"/VIA"]
        for ref,nnet,px,py,pw,ph in pads:
            if nnet==net: continue
            dx=max(abs(tip[0]-px)-pw/2.0,0.0); dy=max(abs(tip[1]-py)-ph/2.0,0.0)
            d=math.hypot(dx,dy)
            if d<best: best=d; blockers=[ref+"/"+nnet]
        print("pin%-3d r%d %-5.2f %-11s %-7s %-12s %-5s %-22s %s %8.3f  %s" % (
            n,row,x,net or "(free)", r.get('ball','—') or '——', r.get('gpio','—') or '——', r.get('vol','—'),
            (r.get('default_function','—') or '—')[:22], "+y" if row==1 else "-y", best, ",".join(blockers)))
table("HW/PCB/demo_mainboard.kicad_pcb","OFFICIAL")
table("tmp/iss449/iss449f1g_trip020z/iss449f1g_trip020z.kicad_pcb","ARMZ")
