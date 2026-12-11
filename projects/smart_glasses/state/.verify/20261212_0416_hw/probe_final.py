import pcbnew, math
def mm(v): return round(pcbnew.ToMM(v),4)
b = pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
print("=== LED_G net copper on OFFICIAL board (all segs) ===")
n=0
for t in segs:
    if t.GetNetname()=="LED_G":
        n+=1
        print("   ", mm(t.GetWidth()), (mm(t.GetStart().x),mm(t.GetStart().y)),"->",(mm(t.GetEnd().x),mm(t.GetEnd().y)), "layer=",b.GetLayerName(t.GetLayer()))
print("   total LED_G segs =", n)
print("=== does any track touch pad19 (31.2,50.96)? ===")
for t in segs:
    a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
    for q in (a,c):
        if abs(q[0]-31.2)<0.13 and abs(q[1]-50.96)<0.36:
            print("   ",t.GetNetname(),"w=",mm(t.GetWidth()),q,"layer=",b.GetLayerName(t.GetLayer()))
print("=== corridor lanes at x in [29,38] with LAYER (y 51.0..54.2) ===")
seen=set()
for t in segs:
    a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
    if min(a[1],c[1])>=50.9 and max(a[1],c[1])<=54.2 and max(a[0],c[0])>=29.0 and min(a[0],c[0])<=38.0:
        k=(round(a[1],3),t.GetNetname(),b.GetLayerName(t.GetLayer()))
        if k in seen: continue
        seen.add(k); print("   ",k)
