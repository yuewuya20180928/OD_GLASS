import pcbnew, math, csv
def mm(v): return round(pcbnew.ToMM(v),4)
b = pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
def sd(pt,a,c):
    ax,ay=a; cx,cy=c; px,py=pt; dx,dy=cx-ax,cy-ay
    if dx==0 and dy==0: return math.hypot(px-ax,py-ay)
    t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
fp=b.FindFootprintByReference("J_SOM_P4")
pads={int(p.GetNumber()):(p.GetNetname(),mm(p.GetPosition().x),mm(p.GetPosition().y)) for p in fp.Pads()}
pin2x={}
for n,(net,x,y) in pads.items():
    pin2x.setdefault(x,[]).append((n,y,net))
print("=== candidate row-1 (odd) free 3.3V pins: corridor occupancy ===")
tbl={r['num']:r for r in csv.DictReader(open('HW/PCB/FET3572C_PIN_TABLE.csv',encoding='utf-8')) if r['conn']=='P4'}
cand=[5,7,9,23,25,29,31,33,35,37,39]
for n in cand:
    if n not in pads: continue
    net,x,y=pads[n]
    # row-1 neighbours at x+-0.4
    nb=[(m,pads[m][2],pads[m][1]) for m in (n-2,n+2) if m in pads]
    # nearest other-net copper (excluding own net)
    best=(99,None)
    for t in segs:
        if t.GetNetname()==net: continue
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        d=sd((x,y),a,c)
        if d<best[0]: best=(round(d,3),(t.GetNetname(),b.GetLayerName(t.GetLayer()),mm(t.GetWidth())))
    # north lane: copper of other nets crossing x in [x-0.15,x+0.15] for y in (y, y+1.6]
    north=set(); south=set()
    for t in segs:
        if t.GetNetname()==net: continue
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        for q in (a,c):
            if abs(q[0]-x)<0.16:
                if y<q[1]<=y+1.6: north.add((t.GetNetname(),q[1],b.GetLayerName(t.GetLayer())))
                if y-1.6<=q[1]<y: south.add((t.GetNetname(),q[1],b.GetLayerName(t.GetLayer())))
    r=tbl.get(str(n),{})
    print(" pin%-3d ball=%-6s gpio=%-12s vol=%-5s def=%-22s x=%.2f net=%r" % (n, r.get('ball','?'), r.get('gpio','?'), r.get('vol','?'), r.get('default_function','?')[:22], x, net or '(free)'))
    print("      nbrs:", nb, " nearest_other_copper:", best)
    print("      N-lane:", sorted(north)[:6], " S-lane:", sorted(south)[:6])
