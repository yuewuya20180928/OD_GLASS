import pcbnew, math
def mm(v): return round(pcbnew.ToMM(v),4)
def seg_pt_d(pt,a,c):
    ax,ay=a; cx,cy=c; px,py=pt; dx,dy=cx-ax,cy-ay
    if dx==0 and dy==0: return math.hypot(px-ax,py-ay)
    t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
b = pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
LAYERS=[b.GetLayerName(l) for l in (pcbnew.F_Cu,pcbnew.In2_Cu,pcbnew.In4_Cu,pcbnew.In6_Cu)]
segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
vias=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
fp=b.FindFootprintByReference("J_SOM_P4")
pads={int(p.GetNumber()):(p.GetNetname(),mm(p.GetPosition().x),mm(p.GetPosition().y),mm(p.GetSize().x),mm(p.GetSize().y)) for p in fp.Pads()}
# collect copper items as (net, layer, a, c, halfwidth)
items=[]
for t in segs:
    items.append((t.GetNetname(), b.GetLayerName(t.GetLayer()),
                  (mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y)), mm(t.GetWidth())/2.0))
for v in vias:
    q=(mm(v.GetPosition().x),mm(v.GetPosition().y))
    items.append((v.GetNetname(),"VIA",q,q,mm(v.GetWidth())/2.0))
def clearance(net, layer, x, y):
    best=99.0; who=None
    for n,ly,a,c,hw in items:
        if n==net: continue
        if ly!="VIA" and ly!=layer: continue
        d=seg_pt_d((x,y),a,c)-hw
        if d<best: best=d; who=(n,ly)
    return best,who
print("### P4 row-1 (odd) escape feasibility: min copper clearance for a 0.2mm stub going +y (north) of each candidate pin")
print("### (official board copper; escape tip at y = 50.96 + L, L in ESC_LENS 1.20/0.90/0.60/0.40)")
print("pin  x      L=1.20            L=0.90            L=0.60            L=0.40")
for n in sorted(pads):
    if n%2==0: continue
    net,x,y=pads[n][0],pads[n][1],pads[n][2]
    row=[]
    for L in (1.20,0.90,0.60,0.40):
        c,w=clearance(net,"F.Cu",x,y+L)
        row.append("%.3f %-14s" % (c, (w[0][:12] if w else "")))
    print("pin%-3d %-6.2f %s" % (n,x," | ".join(row)))
