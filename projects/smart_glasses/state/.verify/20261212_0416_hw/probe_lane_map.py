import pcbnew, math
def mm(v): return round(pcbnew.ToMM(v),4)
def seg_pt_d(pt,a,c):
    ax,ay=a; cx,cy=c; px,py=pt; dx,dy=cx-ax,cy-ay
    if dx==0 and dy==0: return math.hypot(px-ax,py-ay)
    t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
for tag,path in (("ARMZ","tmp/iss449/iss449f1g_trip020z/iss449f1g_trip020z.kicad_pcb"),
                  ("OFFICIAL","HW/PCB/demo_mainboard.kicad_pcb")):
    b=pcbnew.LoadBoard(path)
    segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
    vias=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
    print("="*18,tag)
    for lay,ln in ((pcbnew.F_Cu,"F.Cu"),(pcbnew.In2_Cu,"In2.Cu"),(pcbnew.In4_Cu,"In4.Cu")):
        items=[]
        for t in segs:
            if b.GetLayerName(t.GetLayer())!=ln: continue
            items.append((t.GetNetname(),(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y)),mm(t.GetWidth())/2.0))
        # scan westward from x=31.2 at each y lane: find first blocking copper
        print(" -- layer",ln,": westward block scan from x=31.20 (LED_G pad19 column)")
        for y in [51.5,52.0,52.2,52.45,52.7,52.95,53.2,53.45,53.7,53.95,54.2,55.0]:
            # walk west in 0.05 steps; check clearance 0.2 to any item
            x=31.20; blocked=None
            while x>14.0:
                ok=True
                for n,a,c,hw in items:
                    d=seg_pt_d((x,y),a,c)-hw
                    if d<0.20: ok=False; break
                if not ok:
                    blocked=(round(x,2),n); break
                x-=0.05
            print("    y=%-6.2f free-west-until x=%-7s %s" % (y, round(x,2) if blocked is None else blocked[0], "" if blocked is None else blocked[1]))
