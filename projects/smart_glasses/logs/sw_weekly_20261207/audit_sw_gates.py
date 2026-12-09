#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sw-lead 2026-12-07 周窗口 · SW 域闸体检 (只读)"""
import os, subprocess, sys, json, time, hashlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
os.chdir(ROOT)
TOOLS = sorted(os.path.join("SW","tools",f) for f in os.listdir(os.path.join(ROOT,"SW","tools")) if f.startswith("check_") and f.endswith(".py") and ".bak" not in f)
TMP1 = os.path.join(ROOT,"tmp","sw_weekly_20261207","t1")
TMP2 = os.path.join(ROOT,"tmp","sw_weekly_20261207","deep","nested","t2")
for d in (TMP1,TMP2): os.makedirs(d, exist_ok=True)
env = dict(os.environ); env["TMPDIR"]=TMP1
results=[]
for p in TOOLS:
    t0=time.time()
    try:
        r = subprocess.run([sys.executable, p], capture_output=True, text=True, timeout=300, env=env)
        rc=r.returncode; out=(r.stdout or "")+(r.stderr or "")
    except subprocess.TimeoutExpired:
        rc=-9; out="TIMEOUT"
    dt=time.time()-t0
    last=[l for l in out.strip().splitlines() if l.strip()]
    results.append({"gate":p,"rc":rc,"last":(last[-1][:200] if last else ""),"secs":round(dt,2)})
    print(f"{rc}\t{dt:6.2f}s\t{p}\t{(last[-1][:140] if last else '')}", flush=True)
json.dump(results, open("logs/sw_weekly_20261207/sw_gate_audit.json","w"), ensure_ascii=False, indent=1)
red=[r for r in results if r["rc"]!=0]
print("\n=== TOTAL %d / RED %d ===" % (len(results), len(red)))
for r in red: print("RED", r["gate"], r["rc"], r["last"])
