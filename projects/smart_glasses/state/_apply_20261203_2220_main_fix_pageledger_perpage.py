#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落盘 C5 · 页登记册逐页 gap_gates + partial_coverage 按闸自己的口径对齐 (★前两支我只做对了一半★)

★★**C4 的教训 (★我自己写的判据, 自己审★)★★:
  ★① 派生集里页名是【basename】(★`BOARD_ONEPASS_PREFLIGHT.md`★) ⇒ 我按【全路径】反查 ⇒ 匹配不上 ⇒ gap_gates 全空 ★
  ② `partial_coverage` 不只是 gap_gates ⇒ 它 = 「★有人跑★」AND「★闸不全★」⇒ 后半段我算了 ⇒ 前半段(= 该页被链上闸/传递闭包读到)我没算 ★
  ⇒ ★**本支把闸自己的两段逻辑都用它的函数算出来 (★`parse_chain` + `running_gates` ⇒ 复用·不重写★)★ ★

★★**纪律★★: 零写板 · 零落表 · 零改任何闸的判据 · 零外发 · 未代老板拍板 · 只改登记册的派生结果字段
"""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
TS = time.strftime("%Y-%m-%d %H:%M")
DATE = time.strftime("%Y-%m-%d")
STAMP = time.strftime("%Y%m%d_%H%M%S") + "_%d" % os.getpid()

PAGELED = ROOT / "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json"
GATE = ROOT / "HW/check_onepass_hw_gate_page_ledger.py"
GATE_CHECK = ROOT / "state/gate_check.py"
HOOKGATE_REL = "HW/check_onepass_gate_hook_coverage.py"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=1800):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


st = os.stat(BOARD)
assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"

# ── 用闸自己的函数取派生集 + 传递闭包 (★复用·不重写★) ──
spec = importlib.util.spec_from_file_location("pageled_gate_mod2", str(GATE))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
hook = mod.run_hook_gate(str(ROOT), HOOKGATE_REL)
derived_g1 = hook.get("g1") or {}

chain_map = {}
gates, cs, chain, reach, depth, mentions = mod.running_gates(str(ROOT), chain_map)
try:
    chain_map = mod.parse_chain(str(GATE_CHECK))
    gates, cs, chain, reach, depth, mentions = mod.running_gates(str(ROOT), chain_map)
except Exception as e:
    print("★parse_chain 异常 (%s) ⇒ 用空链 (★partial_coverage 会算保守值★)" % e)
    mentions = lambda g, n: False


def readers_of(page_rel):
    """★与闸的 readers_of 同口径 (★base 与 stem 都匹配★)"""
    base = os.path.basename(page_rel)
    stem = base[:-3]
    running = sorted(g for g in reach if mentions(g, base) or mentions(g, stem))
    return running


gap_by_page = {}
for g, named in derived_g1.items():
    for pg in named:
        gap_by_page.setdefault(pg, []).append(g)
print("★派生: G1 缺口 %d 道 · 链上闭包 %d 道" % (len(derived_g1), len(reach)))

pl = json.loads(PAGELED.read_text(encoding="utf-8"))
pre = md5(PAGELED)
by_path = {e.get("path"): e for e in pl.get("entries", []) if isinstance(e, dict)}
n_gap = n_part = 0
for p, e in by_path.items():
    if not p:
        continue
    base = os.path.basename(p)
    want_gap = sorted(gap_by_page.get(base, []))
    if e.get("gap_gates") != want_gap:
        e["gap_gates"] = want_gap
        n_gap += 1
    running = readers_of(p)
    want_partial = bool(running) and bool(want_gap)
    if bool(e.get("partial_coverage")) != want_partial:
        e["partial_coverage"] = want_partial
        n_part += 1
hc = pl.get("hook_coverage") or {}
hc["g1_gap_gates"] = [{"gate": g, "named_by": pgs} for g, pgs in sorted(derived_g1.items())]
hc["g3_gap_items"] = list(hook.get("g3") or [])
if "g3_counts" in hc:
    hc["g3_counts"] = hook.get("g3_counts") or {}
hc["read_at"] = TS
hc["hook_rc"] = hook.get("rc")
pl["hook_coverage"] = hc
pl["updated"] = DATE
pl["main_sync_note"] = (pl.get("main_sync_note", "") +
                         " ★**2026-12-03 22:2x 补齐逐页口径**: ★① 派生集的页名是【basename】⇒ 逐页 `gap_gates` 按 basename 反查 "
                         "(★前一支我按全路径反查 ⇒ 匹配不上 ⇒ 全空·★自己抓到的★) ② `partial_coverage` = 「有人跑」AND「闸不全」"
                         "(★前一支只算了后半段★) ⇒ 前半段用闸自己的 `parse_chain`+`running_gates` 算 (★复用·不重写★) ★")
out = json.dumps(pl, ensure_ascii=False, indent=1) + "\n"
json.loads(out)
if md5(PAGELED) != pre:
    print("❌ CAS 失败 ⇒ 拒绝写")
    sys.exit(1)
bak = ROOT / ("state/%s.bak_%s_main_fix_pageledger_perpage" % (PAGELED.name, STAMP))
shutil.copy2(PAGELED, bak)
tmp = PAGELED.with_name("." + PAGELED.name + ".tmp_%s" % STAMP)
tmp.write_text(out, encoding="utf-8")
os.replace(tmp, PAGELED)
print("★逐页 gap_gates 改了 %d 页 · partial_coverage 改了 %d 页" % (n_gap, n_part))

res = {}
for label, cmd in (("pageled", "python3 HW/check_onepass_hw_gate_page_ledger.py"),
                   ("resp", "python3 HW/check_onepass_hw_gate_responsibility.py"),
                   ("gate_check", "python3 state/gate_check.py"),
                   ("merge", "python3 state/merge.py")):
    rc, o = run(cmd)
    res[label] = (rc, o)
    print("★%-9s rc=%s" % (label, rc))
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
for k, (rc, o) in res.items():
    (outdir / ("pageled_c5_%s.out" % k)).write_text(o, encoding="utf-8")
st = os.stat(BOARD)
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", res["gate_check"][1])
pl_out = res["pageled"][1]
checks = [
    ("★页登记册: T1/T3/T4/T5 全绿 (★只留 T2 的诚实缺口★)",
     "登记册登记了盘面已不存在的 G1 缺口闸" not in pl_out and "G3 子项计数对不上" not in pl_out
     and "逐页对账不一致" not in pl_out and "口径不一致" not in pl_out
     and "登记册登记的 md5 与盘面不一致" not in pl_out),
    ("★页登记册: T2 仍红 (★诚实缺口·不擦★)", "份判据页" in pl_out),
    ("★责任闸 T1/T3/T4 仍绿", "有效在跑清单 = 派生" in res["resp"][1] and "全部可在盘上核到" in res["resp"][1]
     and "口径假红" not in res["resp"][1]),
    ("gate_check rc=0 且 Q1 18/18", res["gate_check"][0] == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("merge rc=0", res["merge"][0] == 0),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
print("\n★页登记册闸 T1~T5:")
for l in pl_out.splitlines():
    if re.search(r"^\s+(OK|FAIL)\s+T[0-9]|判据页 \d+ 份|ℹ️ 盘面", l):
        print("   " + l[:170])
if not ok_all:
    print("\n❌ 验收未全绿")
    sys.exit(1)
print("\n★落盘完成: 逐页 gap_gates + partial_coverage 已按闸自己的口径对齐")
print("★备份: %s" % bak.name)
