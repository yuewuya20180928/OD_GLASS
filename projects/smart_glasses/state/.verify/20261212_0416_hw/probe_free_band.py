import pcbnew, math
def mm(v): return round(pcbnew.ToMM(v),4)
b=pcbnew.LoadBoard("tmp/iss449/iss449f1g_trip020z/iss449f1g_trip020z.kicad_pcb")
fp=b.FindFootprintByReference("J_SOM_P4")
print("=== J_SOM_P4 footprint bbox + pad rows ===")
bb=fp.GetBoundingBox()
print("  bbox mm: x %.2f..%.2f  y %.2f..%.2f" % (mm(bb.GetLeft()),mm(bb.GetRight()),mm(bb.GetTop()),mm(bb.GetBottom())))
ys=sorted(set(round(mm(p.GetPosition().y),3) for p in fp.Pads()))
print("  pad y rows:",ys)
xs=sorted(set(round(mm(p.GetPosition().x),3) for p in fp.Pads()))
print("  pad x count=%d range %.2f..%.2f" % (len(xs),xs[0],xs[-1]))
print("  pad1 x=%.2f pad99 x=%.2f" % (mm(fp.FindPadByNumber('1').GetPosition().x), mm(fp.FindPadByNumber('99').GetPosition().x)))
print()
print("=== occupied footprints in band y 55..68 (arm z board) ===")
for f in b.GetFootprints():
    p=f.GetPosition(); s=f.GetBoundingBox()
    x,y=mm(p.x),mm(p.y)
    if 55<=y<=68 or (55<=mm(s.GetTop())<=68) or (55<=mm(s.GetBottom())<=68):
        print("   %-14s ref=(%.2f,%.2f) bbox y %.2f..%.2f x %.2f..%.2f" % (f.GetReference(),x,y,mm(s.GetTop()),mm(s.GetBottom()),mm(s.GetLeft()),mm(s.GetRight())))
