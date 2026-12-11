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
def lanes_crossing(x, ylo, yhi):
    out=[]
    for t in segs:
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if abs(a[1]-c[1])>0.01: continue
        y=a[1]
        if not (ylo<=y<=yhi): continue
        lo,hi=min(a[0],c[0]),max(a[0],c[0])
        if lo<=x<=hi: out.append((t.GetNetname(),round(y,3),b.GetLayerName(t.GetLayer())))
    return out
print("### P4 row1 (odd pins, y=50.96) escape lane analysis, corridor y 51.31..53.69")
print("### 'lanes crossing x' = other-net horizontal copper crossing that column inside the corridor")
print("pin   x     net          ball     gpio          vol    def                    lanes_crossing(x)          | stub_clear_F.Cu@L=1.20")
for n in sorted(P):
    net,x,y=P[n]
    row1 = (n%2==1)
    if not row1: continue
    r=tbl.get(str(n),{})
    lanes=[l for l in lanes_crossing(x,51.31,53.69) if l[0]!=net and l[0]!='GND']
    # F.Cu clearance at stub tip
    best=99;who=None
    for t in segs:
        if t.GetNetname()==net: continue
        if b.GetLayerName(t.GetLayer())!="F.Cu": continue
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        d=seg_pt_d((x,y+1.20),a,c)-mm(t.GetWidth())/2.0
        if d<best: best=d;who=t.GetNetname()
    for v in vias:
        q=(mm(v.GetPosition().x),mm(v.GetPosition().y))
        d=math.hypot(x-q[0],y+1.20-q[1])-0.30
        if d<best: best=d;who=v.GetNetname()+"/VIA"
    for ref,nnet,px,py,pw,ph in pads:
        if nnet==net: continue
        dx=max(abs(x-px)-pw/2.0,0.0); dy=max(abs((y+1.20)-py)-ph/2.0,0.0)
        d=math.hypot(dx,dy)
        if d<best: best=d;who=ref+"/"+nnet
    print("pin%-3d %-5.2f %-11s %-7s %-12s %-6s %-23s %-26s %.3f %s" % (
        n,x,net or "(free)", r.get('ball','—') or '——', r.get('gpio','—') or '——', r.get('vol','—'),
        (r.get('default_function','—') or '—')[:23], str(lanes)[:26], best, who))
