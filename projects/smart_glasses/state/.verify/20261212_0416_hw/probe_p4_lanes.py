import pcbnew, math, csv
def mm(v): return round(pcbnew.ToMM(v),4)
b = pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
fp=b.FindFootprintByReference("J_SOM_P4")
pads={}
for p in fp.Pads():
    pads[int(p.GetNumber())]=dict(net=p.GetNetname(), x=mm(p.GetPosition().x), y=mm(p.GetPosition().y),
                                 w=mm(p.GetSize().x), h=mm(p.GetSize().y))
segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
def seg_dist(pt, a, c):
    # distance point to segment
    ax,ay=a; cx,cy=c; px,py=pt
    dx,dy=cx-ax,cy-ay
    if dx==0 and dy==0: return math.hypot(px-ax,py-ay)
    t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy))
print("=== per-pin: nearest OTHER-NET copper (min dist) and lane occupancy (N=+y / S=-y, 1.5mm) ===")
rows=[]
for n in sorted(pads):
    pd=pads[n]
    best=99; who=None
    for t in segs:
        if t.GetNetname()==pd['net']: continue
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        d=seg_dist((pd['x'],pd['y']),a,c)
        if d<best: best=d; who=(t.GetNetname(),mm(t.GetWidth()))
    # lane: any other-net copper within 1.5mm of the straight stub (x=pd.x, y from pd.y to pd.y+-1.5)
    laneN=set(); laneS=set()
    for t in segs:
        if t.GetNetname()==pd['net']: continue
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        for sign,acc in ((1,laneN),(-1,laneS)):
            for q in (a,c):
                if abs(q[0]-pd['x'])<0.8 and min(pd['y'],pd['y']+sign*1.5) <= q[1] <= max(pd['y'],pd['y']+sign*1.5):
                    acc.add(t.GetNetname())
    rows.append((n,pd['net'],pd['x'],pd['y'],round(best,3),who,sorted(laneN),sorted(laneS)))
for r in rows:
    if r[0] in (1,3,19,21,23,25,65,67,71,73,77,79,83,85,89,91) or r[1]:
        print("  pin%-3d net=%-16s x=%-6.2f y=%.2f nearest_other=%.3f %s  N-lane=%s S-lane=%s" % r)
