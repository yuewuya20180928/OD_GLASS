import pcbnew, math
def mm(v): return round(pcbnew.ToMM(v),4)
b = pcbnew.LoadBoard("tmp/iss449/iss449f1g_trip020z/iss449f1g_trip020z.kicad_pcb")
segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
print("=== armZ board: copper in P4 row1 region (x 29..33, y 49.8..54.5) ===")
seen=set()
for t in segs:
    a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
    if min(a[1],c[1])>=49.7 and max(a[1],c[1])<=54.6 and max(a[0],c[0])>=29.0 and min(a[0],c[0])<=33.0:
        k=(t.GetNetname(),b.GetLayerName(t.GetLayer()))
        if k in seen: continue
        seen.add(k)
        ys=sorted(set([a[1],c[1]]))
        print("   %-22s %-8s ys=%s" % (k[0],k[1],ys))
print("=== armZ: nearest copper to LED_G stub tip (31.2, 51.83) and to (30.82,51.83) ===")
for tgt in ((31.2,51.83),(30.82,51.83)):
    out=[]
    for t in segs:
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        def sd(pt,a,c):
            ax,ay=a; cx,cy=c; px,py=pt; dx,dy=cx-ax,cy-ay
            if dx==0 and dy==0: return math.hypot(px-ax,py-ay)
            tt=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
            return math.hypot(px-(ax+tt*dx),py-(ay+tt*dy))
        d=sd(tgt,a,c)
        if d<1.2: out.append((round(d,3),t.GetNetname(),b.GetLayerName(t.GetLayer()),mm(t.GetWidth()),a,c))
    print("  target",tgt)
    for o in sorted(out)[:8]: print("     ",o)
