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
def items(layer):
    out=[]
    for t in segs:
        if b.GetLayerName(t.GetLayer())!=layer: continue
        out.append((t.GetNetname(),(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y)),mm(t.GetWidth())/2.0))
    for v in vias:
        out.append((v.GetNetname(),(mm(v.GetPosition().x),mm(v.GetPosition().y)),(mm(v.GetPosition().x),mm(v.GetPosition().y)),0.30))
    return out
LAY={b.GetLayerName(l):items(b.GetLayerName(l)) for l in (pcbnew.F_Cu,pcbnew.In2_Cu,pcbnew.In4_Cu)}
def minclr(net,layer,x,y):
    best=99.0;who=None
    for n,a,c,hw in LAY[layer]:
        if n==net: continue
        d=seg_pt_d((x,y),a,c)-hw
        if d<best: best=d;who=n
    return best,who
fp=b.FindFootprintByReference("J_SOM_P4")
pads={int(p.GetNumber()):(p.GetNetname(),mm(p.GetPosition().x),mm(p.GetPosition().y)) for p in fp.Pads()}
tbl={r['num']:r for r in csv.DictReader(open('HW/PCB/FET3572C_PIN_TABLE.csv',encoding='utf-8')) if r['conn']=='P4'}
print("P4 row structure: pin=odd->row1(y=50.96), even->row2(y=54.04); x=34.80-0.40*((num-1)//2)")
print("pad size 0.20 x 0.70 ; pitch 0.40 ; row pitch 3.08 ; CLEAR rule 0.20 ; W_MIN 0.20")
print()
print("=== LED_G current pin19 vs LED_B pin21: neighbor squeeze arithmetic ===")
for n in (19,21):
    net,x,y=pads[n]
    cN,wN=minclr(net,"F.Cu",x,y+0.60)
    cS,wS=minclr(net,"F.Cu",x,y-0.60)
    print(" pin%-3d net=%-8s x=%.2f y=%.2f  +y0.6 clr=%.3f(%s)  -y0.6 clr=%.3f(%s)" % (n,net,x,y,cN,wN,cS,wS))
print("  pad-edge gap pin19/pad21 = 0.40(pitch) - 0.20(pad) = 0.2000 mm  => == DRC 0.20 rule => 0 margin")
print("  two parallel 0.20-wide escapes at 0.40 spacing => edge gap = 0.40-0.10-0.10 = 0.2000 mm => 0 margin")
print("  one 0.25-wide escape + one 0.20-wide => 0.40-0.125-0.10 = 0.1750 mm => < 0.20 => VIOLATION")
print()
print("=== P4 pin table: every pin with a 3.3V SoM ball, and whether OUR netlist uses it ===")
used={n for n,(net,x,y) in pads.items() if net}
for n in sorted(tbl, key=lambda k:int(k)):
    r=tbl[n]
    if r['vol']!='3.3V': continue
    if int(n) not in pads: continue
    net,x,y=pads[int(n)]
    gpio=r['gpio'] or '(none)'
    # escape clearance for a 0.2-wide perpendicular stub at +/-1.2mm
    cN,wN=minclr(net,"F.Cu",x,y+1.20)
    cS,wS=minclr(net,"F.Cu",x,y-1.20)
    print(" pin%-3s ball=%-8s gpio=%-12s def=%-24s row=%s our_net=%-16s  +y1.2 clr=%.3f(%s)  -y1.2 clr=%.3f(%s)" % (
        n, r['ball'] or '——', gpio, (r['default_function'] or '')[:24], 'row1' if int(n)%2 else 'row2',
        net or '(free)', cN,wN,cS,wS))
