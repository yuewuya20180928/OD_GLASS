import pcbnew, math
def mm(v): return round(pcbnew.ToMM(v),4)
for tag,path in (("OFFICIAL","HW/PCB/demo_mainboard.kicad_pcb"),
                 ("ARMZ","tmp/iss449/iss449f1g_trip020z/iss449f1g_trip020z.kicad_pcb")):
    b=pcbnew.LoadBoard(path)
    segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
    print("="*16,tag)
    print("-- horizontal lanes (|dy|<0.01) in y 51.0..54.6 that cross x=31.20 (LED_G col) --")
    for t in segs:
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if abs(a[1]-c[1])>0.01: continue
        y=a[1]
        if not (51.0<=y<=54.6): continue
        lo,hi=min(a[0],c[0]),max(a[0],c[0])
        if lo<=31.20<=hi:
            print("   %-18s %-7s y=%.3f  x %.3f..%.3f  w=%.2f" % (t.GetNetname(), b.GetLayerName(t.GetLayer()), y, lo, hi, mm(t.GetWidth())))
    print("-- LED_B path segments (official style) --")
    for t in segs:
        if t.GetNetname()!="LED_B": continue
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if max(a[0],c[0])>40: continue
        print("   %-7s w=%.2f %s -> %s" % (b.GetLayerName(t.GetLayer()), mm(t.GetWidth()), a, c))
