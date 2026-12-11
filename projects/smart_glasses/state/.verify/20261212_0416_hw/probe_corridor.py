import pcbnew, collections
def mm(v): return round(pcbnew.ToMM(v),4)
b = pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
print("=== corridor lanes: all track segs with any endpoint y in [51.0,53.9], x in [28,37] ===")
rows=[]
for t in segs:
    a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
    if min(a[1],c[1])>=50.9 and max(a[1],c[1])<=54.1 and max(a[0],c[0])>=28.0 and min(a[0],c[0])<=37.0:
        rows.append((t.GetNetname(), mm(t.GetWidth()), a, c))
by=collections.defaultdict(set)
for n,w,a,c in rows:
    for y in (a[1],c[1]):
        by[round(y,3)].add(n)
for y in sorted(by):
    print("  y=%-7s nets=%s" % (y, sorted(by[y])))
print("=== P4 used pins per netlist (arm netlist) ===")
import csv
for r in csv.reader(open("tmp/iss449/boardtrip/netlist_batch/netlist_v1.csv",encoding='utf-8')):
    if len(r)>2 and 'J_SOM_P4' in r[2]:
        print("  ", r[1], "<-", r[2], "->", r[4])
