#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落盘 C4 · 页登记册按【派生口径】重同步 g1_gap_gates / g3_gap_items / 逐页 gap_gates

★★**为什么必须再同步一次 (★连带义务·第 N 次·同一个机制★)★★:
  ★`HW/check_onepass_gate_hook_coverage.py` 的 G1 判据 = 「页面点名的闸必须在【挂链表】**或【人工签核台账】**里」
  ★⇒ ★**我 21:5x 把 9 道闸签进人工签核台账 ⇒ 这 9 道就不再是 G1 缺口 ⇒ 派生集变了**
  ★⇒ ★**页登记册里还登记着这 9 条 ⇒ T3 判「登记册登记了盘面已不存在的 G1 缺口闸 9 条 ⇒ 台账过期」** ⇒ ★**必须重同步** ★
  ★⇒ ★**这不是「把红擦掉」, 是「事实变了·登记册要跟上」** ★

★★**解析口径唯一真源 (★不手抄·不重写解析逻辑★)★★: ★**直接 import `HW/check_onepass_hw_gate_page_ledger.py` 的
  `run_hook_gate(root, hook_rel)`** ⇒ ★**它实跑 ISS-404 那道闸并按它自己的口径解析 G1/G3** ⇒ ★**派生 = 登记 = 同一套★ ★

★★**纪律★★: 零写板 · 零落表 · 零改任何闸的判据 · 零外发 · 未代老板拍板 · 只改登记册的【派生结果字段】+ 逐页 gap_gates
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

# ── 用台账闸自己的解析函数取派生集 (★唯一真源★) ──
spec = importlib.util.spec_from_file_location("pageled_gate_mod", str(GATE))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
hook = mod.run_hook_gate(str(ROOT), HOOKGATE_REL)
derived_g1 = hook.get("g1") or {}
derived_g3 = hook.get("g3") or []
print("★派生: G1 缺口 %d 道 · G3 红项 %d 条 · 闸 rc=%s" % (len(derived_g1), len(derived_g3), hook.get("rc")))
for g, pgs in sorted(derived_g1.items()):
    print("   · %-46s 点名页 %s" % (g, ",".join(pgs)))

# ── 重同步登记册 ──
pl = json.loads(PAGELED.read_text(encoding="utf-8"))
pre = md5(PAGELED)
hc = pl.get("hook_coverage") or {}
old_g1 = list(hc.get("g1_gap_gates") or [])
hc["g1_gap_gates"] = [{"gate": g, "named_by": pgs} for g, pgs in sorted(derived_g1.items())]
hc["g3_gap_items"] = list(derived_g3)
if "g3_counts" in hc:
    hc["g3_counts"] = hook.get("g3_counts") or {}
hc["read_at"] = TS
hc["hook_rc"] = hook.get("rc")
hc["hook_gate"] = HOOKGATE_REL
pl["hook_coverage"] = hc

# ── 逐页 gap_gates = 派生集反查 (★T3b 逐页对账★) ──
changed_pages = 0
for e in pl.get("entries", []):
    p = e.get("path")
    if not p:
        continue
    want = sorted(g for g, pgs in derived_g1.items() if p in pgs)
    if e.get("gap_gates") != want:
        e["gap_gates"] = want
        changed_pages += 1
pl["updated"] = DATE
pl["main_sync_note"] = ("★2026-12-03 22:0x main 重同步 (★派生口径·★第 N 次连带义务★): ★① 人工签核台账建起后, "
                         "9 道闸已被【人工签核】认领 ⇒ ISS-404 挂链覆盖率闸的 G1 派生缺口集变了 (★%d 道 ⇒ %d 道★) "
                         "⇒ 页登记册的 `hook_coverage.g1_gap_gates` / `g3_gap_items` / 逐页 `gap_gates` 全部按派生口径重同步 "
                         "(★解析直接 import 台账闸自己的 `run_hook_gate` ⇒ 不手抄·不重写解析★) ⇒ ★**这不是擦红, 是事实变了登记册跟上** ★"
                         % (len(old_g1), len(derived_g1)))
out = json.dumps(pl, ensure_ascii=False, indent=1) + "\n"
json.loads(out)
if md5(PAGELED) != pre:
    print("❌ CAS 失败 ⇒ 拒绝写")
    sys.exit(1)
bak = ROOT / ("state/%s.bak_%s_main_resync_derived_gaps" % (PAGELED.name, STAMP))
shutil.copy2(PAGELED, bak)
tmp = PAGELED.with_name("." + PAGELED.name + ".tmp_%s" % STAMP)
tmp.write_text(out, encoding="utf-8")
os.replace(tmp, PAGELED)
print("★页登记册已重同步: g1_gap_gates %d → %d 条 · g3_gap_items %d 条 · 逐页 gap_gates 改了 %d 页"
      % (len(old_g1), len(derived_g1), len(derived_g3), changed_pages))

# ── 验收 ──
res = {}
for label, cmd in (("pageled", "python3 HW/check_onepass_hw_gate_page_ledger.py"),
                   ("resp", "python3 HW/check_onepass_hw_gate_responsibility.py"),
                   ("hookcov", "python3 HW/check_onepass_gate_hook_coverage.py"),
                   ("gate_check", "python3 state/gate_check.py"),
                   ("merge", "python3 state/merge.py")):
    rc, o = run(cmd)
    res[label] = (rc, o)
    print("★%-9s rc=%s" % (label, rc))
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
for k, (rc, o) in res.items():
    (outdir / ("pageled_resync_%s.out" % k)).write_text(o, encoding="utf-8")
st = os.stat(BOARD)
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", res["gate_check"][1])
pl_out = res["pageled"][1]
checks = [
    ("★页登记册: T1/T3/T4/T5 不再红 (★只留 T2 的诚实缺口★)",
     "登记册登记了盘面已不存在的 G1 缺口闸" not in pl_out and "G3 子项计数对不上" not in pl_out
     and "逐页对账不一致" not in pl_out and "登记册登记的 md5 与盘面不一致" not in pl_out),
    ("★页登记册: 判据页缺口仍在 (★诚实红·不擦★)", "份判据页" in pl_out),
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
print("\n★页登记册闸 T1~T5 摘录:")
for l in pl_out.splitlines():
    if re.search(r"(T1|T2|T3|T4|T5)\b|判据页|缺口", l):
        print("   " + l[:180])
if not ok_all:
    print("\n❌ 验收未全绿")
    sys.exit(1)
print("\n★落盘完成: 页登记册按派生口径重同步 (★G1 缺口 %d → %d 道★)" % (len(old_g1), len(derived_g1)))
print("★备份: %s" % bak.name)
