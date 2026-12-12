"""ESD 区几何全量转储: pads + tracks + vias + DRC 违规清单 (只读, 不写盘)"""
import json, sys, pcbnew

B = "tmp/iss449/iss449f1g_trip020z/clrfix_final/final_clrfix_iss449f1g_trip020z.kicad_pcb"
UM = 1e6


def mm(v):
    return round(v / UM, 4)


def near_pt(t, a, b, tol=0.003):
    for pt in (t.GetStart(), t.GetEnd()):
        if abs(mm(pt.x) - a) < tol and abs(mm(pt.y) - b) < tol:
            return True
    return False


bd = pcbnew.LoadBoard(B)

print("=== 1. D_ESD_USB_D 的焊盘 ===")
for f in bd.GetFootprints():
    if "ESD_USB" not in f.GetReference():
        continue
    print("footprint:", f.GetReference(), "value:", f.GetValue(), "pos:", mm(f.GetPosition().x), mm(f.GetPosition().y))
    for p in f.Pads():
        sz = p.GetSize()
        print("  pad%s net=%-18s pos=(%.4f,%.4f) size=(%.3f,%.3f) layers=%s" % (
            p.GetNumber(), p.GetNetname(), mm(p.GetPosition().x), mm(p.GetPosition().y),
            mm(sz.x), mm(sz.y), p.GetLayerSet().FmtHex()[:28]))

print()
print("=== 2. USB-C 附近铜 (窗口 x 138.8~140.4, y 6.3~8.3) ===")
nets = ("NET_USB_D_P_TYPEC", "NET_USB_D_N_TYPEC")
for t in bd.GetTracks():
    s, e = t.GetStart(), t.GetEnd()
    if not (138.8 <= mm(s.x) <= 140.4 and 6.3 <= mm(s.y) <= 8.3):
        continue
    if not (138.8 <= mm(e.x) <= 140.4 and 6.3 <= mm(e.y) <= 8.3):
        continue
    kind = {pcbnew.PCB_VIA_T: "VIA", pcbnew.PCB_TRACE_T: "TRK"}.get(t.Type(), str(t.Type()))
    try:
        w = mm(t.GetWidth())
    except Exception:
        w = -1
    print("%s %-18s w=%-6s (%s,%s) -> (%s,%s) layer=%s" % (
        kind, t.GetNetname(), w, mm(s.x), mm(s.y), mm(e.x), mm(e.y),
        bd.GetLayerName(t.GetLayer())))

print()
print("=== 3. DRC 违规清单 (json) ===")
drc = json.load(open("/tmp/esd_expA.drc.json"))
for v in drc.get("violations", []):
    if v.get("type") != "clearance":
        continue
    items = v.get("items", [])
    desc = []
    for it in items:
        pos = it.get("pos")
        desc.append("%s @(%s,%s)" % (it.get("description", "?")[:60],
                                     mm(pos["x"]) if pos else "-", mm(pos["y"]) if pos else "-"))
    print("  severity=%s  %s" % (v.get("severity"), " || ".join(desc)))
print("violations total:", len(drc.get("violations", [])),
      " unconnected:", len(drc.get("unconnected_items", [])))
