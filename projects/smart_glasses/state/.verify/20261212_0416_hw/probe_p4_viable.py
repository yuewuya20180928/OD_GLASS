import pcbnew, math, csv
def mm(v): return round(pcbnew.ToMM(v),4)
def seg_pt_d(pt,a,c):
    ax,ay=a; cx,cy=c; px,py=pt; dx,dy=cx-ax,cy-ay
    if dx==0 and dy==0: return math.hypot(px-ax,py-ay)
    t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
b=pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
vias=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
pads=[]
for f in b.GetFootprints():
    for p in f.Pads():
        pos=p.GetPosition(); sz=p.GetSize()
        pads.append((f.GetReference()+"."+p.GetNumber(), p.GetNetname(), mm(pos.x),mm(pos.y),mm(sz.x),mm(sz.y)))
fp=b.FindFootprintByReference("J_SOM_P4")
P={int(p.GetNumber()):(p.GetNetname(),mm(p.GetPosition().x),mm(p.GetPosition().y)) for p in fp.Pads()}
tbl={r['num']:r for r in csv.DictReader(open('HW/PCB/FET3572C_PIN_TABLE.csv',encoding='utf-8')) if r['conn']=='P4'}
def lane_info(x, ylo, yhi):
    """horizontal copper of other nets crossing column x within [ylo,yhi]"""
    out=[]
    for t in segs:
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if abs(a[1]-c[1])>0.01: continue
        y=a[1]
        if not (ylo<=y<=yhi): continue
        lo,hi=min(a[0],c[0]),max(a[0],c[0])
        if lo<=x<=hi: out.append((t.GetNetname(),round(y,3),b.GetLayerName(t.GetLayer()),round(lo,2),round(hi,2)))
    return out
def vert_near(x, ylo, yhi, net):
    """vertical copper of other nets near column x within band"""
    out=[]
    for t in segs:
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if abs(a[0]-c[0])>0.01: continue
        xx=a[0]
        if abs(xx-x)>0.5: continue
        if max(a[1],c[1])<ylo or min(a[1],c[1])>yhi: continue
        out.append((t.GetNetname(),round(xx,3),b.GetLayerName(t.GetLayer())))
    return out
print("### P4 ROW-1 (odd, y=50.96) per-column escape feasibility, official board copper")
print("### +y lane = corridor y 51.31..53.69 ; -y lane = y 48.00..50.61 (under SoM edge)")
print("pin   x     our_net      ball   gpio          def                   | +y crossing lanes                     | -y crossing lanes                     | nb pad(x±0.4)")
for n in sorted(P):
    if n%2==0: continue
    net,x,y=P[n]
    r=tbl.get(str(n),{})
    plus=[l for l in lane_info(x,51.31,53.69) if l[0]!=net]
    minus=[l for l in lane_info(x,48.00,50.61) if l[0]!=net]
    nb=[(m,P[m][0] if m in P else '?') for m in (n-2,n+2)]
    print("pin%-3d %-5.2f %-11s %-6s %-12s %-22s | %-34s | %-34s | %s" % (
        n,x,net or "(free)", r.get('ball','—') or '——', r.get('gpio','—') or '——',
        (r.get('default_function','—') or '—')[:22],
        str(plus)[:34], str(minus)[:34], nb))
