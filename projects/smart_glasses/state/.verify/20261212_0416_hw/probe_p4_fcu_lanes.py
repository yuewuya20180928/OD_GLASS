import pcbnew, math, csv
def mm(v): return round(pcbnew.ToMM(v),4)
b=pcbnew.LoadBoard("HW/PCB/demo_mainboard.kicad_pcb")
segs=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T]
fp=b.FindFootprintByReference("J_SOM_P4")
P={int(p.GetNumber()):(p.GetNetname(),mm(p.GetPosition().x),mm(p.GetPosition().y),[b.GetLayerName(l) for l in p.GetLayerSet().Seq()]) for p in fp.Pads()}
tbl={r['num']:r for r in csv.DictReader(open('HW/PCB/FET3572C_PIN_TABLE.csv',encoding='utf-8')) if r['conn']=='P4'}
def fcu_lanes(x, ylo, yhi, skipnet):
    out=[]
    for t in segs:
        if b.GetLayerName(t.GetLayer())!="F.Cu": continue
        if t.GetNetname()==skipnet: continue
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if abs(a[1]-c[1])>0.01: continue
        y=a[1]
        if not (ylo<=y<=yhi): continue
        lo,hi=min(a[0],c[0]),max(a[0],c[0])
        if lo-0.13<=x<=hi+0.13: out.append((t.GetNetname(),round(y,3),round(lo,2),round(hi,2)))
    return out
print()
print("### F.Cu-ONLY lanes crossing each P4 column (band edges counted w/ 0.13 half-width)")
print("### row1 (odd, y=50.96): NORTH corridor 51.31..53.69   SOUTH corridor 48.00..50.61")
for n in sorted(P):
    if n%2==0: continue
    net,x,y,_=P[n]
    r=tbl.get(str(n),{})
    nb=[(m, P[m][0] or '(pad only)') for m in (n-2,n+2) if m in P]
    N=fcu_lanes(x,51.31,53.69,net)
    S=fcu_lanes(x,48.00,50.61,net)
    print("pin%-3d x=%-5.2f %-11s ball=%-6s gpio=%-11s def=%-22s" % (n,x,net or '(free)',r.get('ball','—') or '——',r.get('gpio','—') or '——',(r.get('default_function','—') or '—')[:22]))
    print("        N:", N if N else "★CLEAR★")
    print("        S:", S if S else "★CLEAR★")
    print("        nbrs:", nb)
