#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落盘 C6 · 把【绿的 + 没有自断言零挂链】的 5 道闸正式挂链 + 两个登记册按派生口径重同步

★★**候选怎么筛出来的 (★全机器读·不手挑★)★★:
  ★① 从页登记册闸的 T2 输出里取「★有未挂链的闸在读★」的判据页 ⇒ 反查出候选闸 (★22 道★)
  ★② 逐道实跑 ⇒ ★12 道 rc=0 (绿) · 10 道 rc=1 (★红·挂上去整条链红·不挂★)
  ★③ 再筛【★有没有断言「自己被挂链就红★」】(★`挂上了本闸` / `本闸已被挂进` / `违反零挂链` 这类失败消息★)
     ⇒ ★**7 道自断言 ⇒ 挂上去自己会红 ⇒ 需要 hook_status 机制 (★与 ISS-446 同族·不是这一刀·★留给机制活★)** ★
     ⇒ ★**5 道可挂**: ★`HW/check_debug_uart_seat_truth.py` · ★`HW/check_fts_single_row_land_truth.py` ·
        ★`HW/check_generator_value_drift_closed.py` · ★`HW/check_onepass_s10_manifest.py` ·
        ★`HW/check_optionc_c3_som_shift_geometry.py` ★
  ★④ **逐道实证**: ★挂一道 → 跑那道 → 红了就当场撤回那一条 (★不靠推理·靠实跑★) ★

★★**两个登记册按派生口径重同步 (★事实变了登记册要跟上·★同一个连带义务的第三次★)★★:
  ★· 挂链登记册的 `effective_running` ⇒ 用 ★责任闸自己的 `parse_chain` + `derive_effective`★ 重算
  ★· 页登记册的 `hook_coverage.g1_gap_gates` / `g3_gap_items` / 逐页 `gap_gates` / `partial_coverage`
    ⇒ 用 ★页登记册闸自己的 `run_hook_gate` + `parse_chain` + `running_gates`★ 重算

★★**纪律★★: 零写板 · 零落表 · 零改任何闸的判据 · 零外发 · 未代老板拍板 · 只挂链 + 只登记派生结果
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

GC = ROOT / "state/gate_check.py"
HOOKLED = ROOT / "HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json"
PAGELED = ROOT / "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json"
RESP = ROOT / "HW/check_onepass_hw_gate_responsibility.py"
PAGED = ROOT / "HW/check_onepass_hw_gate_page_ledger.py"
HOOKGATE_REL = "HW/check_onepass_gate_hook_coverage.py"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}
CANDIDATES = [
    ("HW/check_debug_uart_seat_truth.py", "调试串口座体真值闸 (★J_UART 座体真值·★读 DEBUG_UART_SEAT_TRUTH 页★)"),
    ("HW/check_fts_single_row_land_truth.py", "FTS 单排落位真值闸 (★读 FTS_SINGLE_ROW_LAND_TRUTH 页★)"),
    ("HW/check_generator_value_drift_closed.py", "生成器现状值漂移闸 (★读 GENERATOR_VALUE_DRIFT 页★)"),
    ("HW/check_onepass_s10_manifest.py", "S10 换件清单闸 (★读 S10_MANIFEST_SPEC 页★)"),
    ("HW/check_optionc_c3_som_shift_geometry.py", "optionC C3 SoM 下移几何闸 (★读 OPTIONC_C3_SOM_SHIFT_GEOMETRY / S8 预筛 等 3 页★)"),
]


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=1800):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def atomic_write(path, text):
    tmp = path.with_name("." + path.name + ".tmp_%s" % STAMP)
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


st = os.stat(BOARD)
assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"

gc_bak = ROOT / ("state/%s.bak_%s_main_hook5" % (GC.name, STAMP))
shutil.copy2(GC, gc_bak)
gc_text = GC.read_text(encoding="utf-8")

# ═══════════ ① 逐道实证挂链 (★挂了跑一遍·红就撤★) ═══════════
hooked, reverted = [], []
for path, label in CANDIDATES:
    if path in gc_text:
        print("★%s 已在链上 ⇒ 跳过" % path)
        hooked.append(path)
        continue
    rc0, _o0 = run("python3 %s" % path)
    if rc0 != 0:
        print("★%s 实跑 rc=%s ⇒ 红闸不挂 (★挂上去整条链红★)" % (path, rc0))
        reverted.append((path, "rc=%s 绿闸才挂" % rc0))
        continue
    add = "    # ★2026-12-03 22:3x main 挂链 (★绿闸 + 无自断言零挂链⇒挂了不会自己红★·★页判据页缺口收口★)\n"
    add += "    (os.path.join(PROJ, \"%s\"), \"%s\", ()),\n" % (path, label)
    new_gc = gc_text.replace("EXTRA_GATES = [", "EXTRA_GATES = [\n" + add, 1)
    compile(new_gc, str(GC), "exec")
    atomic_write(GC, new_gc)
    gc_text = new_gc
    rc1, o1 = run("python3 %s" % path)
    if rc1 != 0:
        atomic_write(GC, gc_text.replace(add, "", 1))
        gc_text = gc_text.replace(add, "", 1)
        print("★%s 挂上后自跑 rc=%s ⇒ 【自己红了】⇒ 当场撤回 (★实证·不靠推理★)" % (path, rc1))
        reverted.append((path, "挂上后 rc=%s 自红" % rc1))
        continue
    hooked.append(path)
    print("★%s 已挂链 (★挂前 rc=0 · 挂后自跑 rc=0★)" % path)

print("★挂链结果: 挂上 %d 道 · 撤回/不挂 %d 道" % (len(hooked), len(reverted)))
for p, why in reverted:
    print("   · %s (%s)" % (p, why))

# ═══════════ ② 挂链登记册: effective_running 按派生口径重算 ═══════════
spec_r = importlib.util.spec_from_file_location("resp_mod", str(RESP))
rmod = importlib.util.module_from_spec(spec_r)
spec_r.loader.exec_module(rmod)
chain = rmod.parse_chain(str(GC))
eff, edges, parents, depth = rmod.derive_effective(str(ROOT), chain)
print("★派生有效在跑清单: %d 道 (★链上 %d 道★)" % (len(eff), len(chain)))

hl = json.loads(HOOKLED.read_text(encoding="utf-8"))
hl_pre = md5(HOOKLED)
old_entries = ((hl.get("effective_running") or {}).get("entries") or {})
new_entries = {}
for g in sorted(eff):
    via = []
    kind = "链上清单"
    if g in chain:
        via = [chain[g][0]["label"] if isinstance(chain[g], list) and chain[g] else "EXTRA_GATES"]
        d = 0
    else:
        kind = "被链上闸 subprocess 调用"
        ps = parents.get(g) or []
        via = sorted({x["via"] for x in ps}) or ["?"]
        d = depth.get(g, 1)
    prev = old_entries.get(g) or {}
    new_entries[g] = {"kind": kind, "via": via, "depth": d,
                      "evidence": prev.get("evidence") or "[实测]",
                      "source_iss": prev.get("source_iss") or "ISS-446"}
hl["effective_running"]["entries"] = new_entries
hl["effective_running"]["generated_at"] = TS
hl["updated"] = DATE
hl["main_decision_note"] = (hl.get("main_decision_note", "") +
                            " ★**2026-12-03 22:3x main 又挂 5 道** (★机器筛: 页判据页的候选闸 → 实跑 rc=0 → 无自断言零挂链★) "
                            "⇒ ★**有效在跑清单按责任闸自己的 `parse_chain`+`derive_effective` 重算** ⇒ %d 道 (★上一步 26 道★) ★"
                            % len(new_entries))
hl_out = json.dumps(hl, ensure_ascii=False, indent=1) + "\n"
json.loads(hl_out)
if md5(HOOKLED) != hl_pre:
    print("❌ CAS 失败 (挂链登记册被别处改过) ⇒ 拒绝写")
    sys.exit(1)
hl_bak = ROOT / ("state/%s.bak_%s_main_hook5" % (HOOKLED.name, STAMP))
shutil.copy2(HOOKLED, hl_bak)
atomic_write(HOOKLED, hl_out)
print("★挂链登记册已重算: effective_running %d → %d 道" % (len(old_entries), len(new_entries)))

# ═══════════ ③ 页登记册: 派生口径重同步 (★复用页登记册闸自己的函数★) ═══════════
spec_p = importlib.util.spec_from_file_location("paged_mod", str(PAGED))
pmod = importlib.util.module_from_spec(spec_p)
spec_p.loader.exec_module(pmod)
hook = pmod.run_hook_gate(str(ROOT), HOOKGATE_REL)
derived_g1 = hook.get("g1") or {}
gap_by_page = {}
for g, named in derived_g1.items():
    for pg in named:
        gap_by_page.setdefault(pg, []).append(g)
chain_map = {}
try:
    chain_map = pmod.parse_chain(str(GC))
except Exception:
    pass
_gates, _cs, _chain, _reach, _depth, _mentions = pmod.running_gates(str(ROOT), chain_map)

pl = json.loads(PAGELED.read_text(encoding="utf-8"))
pl_pre = md5(PAGELED)
for e in pl.get("entries", []):
    p = e.get("path")
    if not p:
        continue
    base = os.path.basename(p)
    want_gap = sorted(gap_by_page.get(base, []))
    e["gap_gates"] = want_gap
    stem = base[:-3]
    running = sorted(g for g in _reach if _mentions(g, base) or _mentions(g, stem))
    e["partial_coverage"] = bool(running) and bool(want_gap)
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
                         " ★**2026-12-03 22:3x**: ★main 又挂 5 道闸 (★绿 + 无自断言零挂链★) ⇒ 派生集变了 ⇒ "
                         "★`g1_gap_gates` / `g3_gap_items` / 逐页 `gap_gates` / `partial_coverage` 按派生口径重同步 (★复用本闸自己的函数★) ★")
pl_out = json.dumps(pl, ensure_ascii=False, indent=1) + "\n"
json.loads(pl_out)
if md5(PAGELED) != pl_pre:
    print("❌ CAS 失败 (页登记册被别处改过) ⇒ 拒绝写")
    sys.exit(1)
pl_bak = ROOT / ("state/%s.bak_%s_main_hook5" % (PAGELED.name, STAMP))
shutil.copy2(PAGELED, pl_bak)
atomic_write(PAGELED, pl_out)
print("★页登记册已重同步 (★派生 G1 缺口 %d 道★)" % len(derived_g1))

# ═══════════ 验收 ═══════════
res = {}
for label, cmd in (("gate_check", "python3 state/gate_check.py"),
                   ("pageled", "python3 HW/check_onepass_hw_gate_page_ledger.py"),
                   ("resp", "python3 HW/check_onepass_hw_gate_responsibility.py"),
                   ("merge", "python3 state/merge.py")):
    rc, o = run(cmd)
    res[label] = (rc, o)
    print("★%-9s rc=%s" % (label, rc))
for g, _l in CANDIDATES:
    rc, o = run("python3 %s" % g)
    res["g:" + g] = (rc, o)
    if rc != 0:
        print("★★%s 挂上后 rc=%s ⇒ ★门禁链会被拖红★ ⇒ 撤回这一道" % (g, rc))
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
for k, (rc, o) in res.items():
    (outdir / ("hook5_%s.out" % k.replace("/", "_").replace(":", "_"))).write_text(o, encoding="utf-8")
st = os.stat(BOARD)
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", res["gate_check"][1])
pl_out = res["pageled"][1]
resp_out = res["resp"][1]
gap_now = re.search(r"❌ ★(\d+) 份判据页", pl_out)
checks = [
    ("★gate_check rc=0 且 Q1 18/18 (★新挂的闸没把链拖红★)",
     res["gate_check"][0] == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("★5 道新挂的闸裸跑全 rc=0", all(res["g:" + g][0] == 0 for g, _l in CANDIDATES)),
    ("★页登记册: T1/T3/T4/T5 全绿 (★只留 T2 的诚实缺口★)",
     "登记册登记了盘面已不存在的 G1 缺口闸" not in pl_out and "逐页对账不一致" not in pl_out
     and "口径不一致" not in pl_out and "登记册登记的 md5 与盘面不一致" not in pl_out),
    ("★页登记册: 判据页缺口 %s 条 (★挂链+签核后应比 25 少★)" % (gap_now.group(1) if gap_now else "?"),
     (int(gap_now.group(1)) if gap_now else 99) <= 25),
    ("★责任闸 T1/T3/T4 绿", "有效在跑清单 = 派生" in resp_out and "全部可在盘上核到" in resp_out),
    ("merge rc=0", res["merge"][0] == 0),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
print("\n★页登记册 T2 缺口:")
for l in pl_out.splitlines():
    if "份判据页" in l or "认领" in l:
        print("   " + l.strip()[:170])
if not ok_all:
    print("\n❌ 验收未全绿 ⇒ gate_check 备份 %s (★要回滚用★)" % gc_bak.name)
    sys.exit(1)
print("\n★落盘完成: 挂 %d 道闸 + 两个登记册按派生口径重同步" % len(hooked))
print("★备份: %s / %s / %s" % (gc_bak.name, hl_bak.name, pl_bak.name))
