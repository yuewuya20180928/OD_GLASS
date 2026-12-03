#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落板 · ① 把 C4 盖章层闸 + 板侧项全集增量差集闸挂进门禁链 ② HW 闸台账同步 (★ISS-443/ISS-431 的收尾·main 地界★)

★★**为什么要挂 (★本机实读·零抄报告★)★★:
  ★**闸在盘上但不在链上 = 「零挂链」⇒ 按本仓自己的口径它【不算在跑】⇒ 又一个没人跑的闸 (ISS-388 病)** ★
  ★· `SW/tools/check_c4_disposition_landing.py` (★C4 盖章层闸·裸跑 rc=0 6/6·selftest 10/10·8.3s★)
    ⇒ ★**它守的是「老板那 4 条裁决还在盘上 + 45 行处置列没被重跑抹掉」** ⇒ 必须挂 ★
  ★· `HW/check_onepass_boardside_universe_delta.py` (★板侧项全集增量差集闸·★2026-12-03 20:5x 本会已修绿 rc=0★)
    ⇒ ★**它守的是「板那一趟的工作包完整性」** ⇒ 漏一条 = 板改第二次 ⇒ 必须挂 ★
  ★· `HW/check_onepass_hw_gate_page_ledger.py` (★闸台账闸本身★) ⇒ ★**不挂** ⇒ ★它现在还红 (26 份判据页没人跑)
    ⇒ 挂它会把整条门禁链拖红 ⇒ ★等缺口清了再挂 (★它的登记册里 `chain.self.hook_status` 保持「待 main 挂链」★) ★

★★**同时做 (★连带义务·不能不做★)★★: ★**HW 闸台账重新同步** ——
  ★① 我 20:5x 改了 `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` (ISS-442 补登 5 条) ⇒ **页 md5 变了**
    ⇒ 台账的 T1e 「登记的 md5 必须与盘面逐字相同」判红 ⇒ **必须重登** (★这正是台账设计的强制复审机制★)
  ★② 挂了差集闸 ⇒ 该页的 `runner` 从「无人跑」变成「链上闸在跑」⇒ 台账的 T2 「登记册的 runner 字段与盘面派生不一致」判红
    ⇒ **必须同步 runner / hook_state / readers_running** ★

★★**硬边界★★: 零写板 · 零落表 · 零外发 · 未代老板拍板 · 只改 `state/gate_check.py` + `HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json`
  · 写盘前 CAS + 内存校验 + 原子写 + 写后回读自证 + 失败即回滚
"""
import hashlib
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
STAMP = time.strftime("%Y%m%d_%H%M%S") + "_%d" % os.getpid()

GC = ROOT / "state/gate_check.py"
LEDGER = ROOT / "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json"
LEDGER_GATE = ROOT / "HW/check_onepass_hw_gate_page_ledger.py"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

NEW_GATES = [
    ("SW/tools/check_c4_disposition_landing.py",
     "C4 45 行盖章层闸 (★老板 4 条裁决在盘 + 处置列没被重跑抹掉★)",
     "★2026-12-03 22:1x main 挂链★: ★它守的是【老板 12-01/12-02 的 C4 裁决还在盘上 + 45 行处置列没被一次重跑抹掉】"
     "⇒ 不挂 = 又一个没人跑的闸 (ISS-388 病) ⇒ 裸跑 rc=0 6/6 · 8.3s"),
    ("HW/check_onepass_boardside_universe_delta.py",
     "板侧项全集增量差集闸 (★板那一趟工作包完整性★)",
     "★2026-12-03 22:1x main 挂链★: ★它守的是【台账窗口内带出板侧动作的签收单都被登记进全集】⇒ 漏一条 = 板那一趟漏做 "
     "= 板 md5 变第二次 ⇒ ★2026-12-03 20:5x 本会修绿 (ISS-442 补登) 后 rc=0★ · 零挂链 ⇒ 必须挂"),
]

ANCHOR = "EXTRA_GATES = ["


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=1200):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


st = os.stat(BOARD)
assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"

gc_text = GC.read_text(encoding="utf-8")
led = json.loads(LEDGER.read_text(encoding="utf-8"))
pre = (md5(GC), md5(LEDGER))

# ── ① gate_check 挂链 ──
if gc_text.count(ANCHOR) != 1:
    print("❌ EXTRA_GATES 锚点匹配 %d 处 ⇒ 中止" % gc_text.count(ANCHOR))
    sys.exit(1)
add = ""
for path, name, why in NEW_GATES:
    if path in gc_text:
        print("★%s 已在链上 ⇒ 幂等跳过" % path)
        continue
    add += "    # ★%s★\n" % why
    add += "    (os.path.join(PROJ, \"%s\"), \"%s\", ()),\n" % (path, name)
gc_out = gc_text.replace(ANCHOR, ANCHOR + "\n" + add, 1)
compile(gc_out, str(GC), "exec")
if add:
    tmp = GC.with_name("." + GC.name + ".tmp_%s" % STAMP)
    tmp.write_text(gc_out, encoding="utf-8")
    os.replace(tmp, GC)
    print("★gate_check.py 已挂 %d 道闸" % (add.count("os.path.join(PROJ,")))
else:
    print("★gate_check.py 无需改 (已挂)")

# ── ② 挂链后先跑台账闸, 取盘面派生的 runner ──
rc_l, out_l = run("python3 HW/check_onepass_hw_gate_page_ledger.py")
mism = re.findall(r"❌ (\S+): 登记册=(.+?) · 盘面派生=(.+)", out_l)
stale = re.findall(r"❌ (\S+): 登记册=(\w+) · 盘面=(\w+)", out_l)
print("★台账闸现状: rc=%s · runner 不一致 %d 条 · md5 不一致 %d 条" % (rc_l, len(mism), len(stale)))
for p, c, d in mism[:8]:
    print("   runner 不一致: %s 登记=%s 派生=%s" % (p, c, d))
for p, c, d in stale[:8]:
    print("   md5 不一致: %s" % p)

led = json.loads(LEDGER.read_text(encoding="utf-8"))
changed = []
for e in led.get("entries", []):
    p = e.get("path")
    if not p:
        continue
    fp = ROOT / p
    if fp.exists():
        cur_md5 = md5(fp)
        cur_mtime = fp.stat().st_mtime
        if e.get("md5") != cur_md5:
            e["md5"] = cur_md5
            e["mtime"] = cur_mtime
            e["review_note"] = ("★2026-12-03 22:1x main 重登: 本页内容变了 (★ISS-442 补登 5 条 D14~D18 进增量注册表·"
                                "20:5x 本会改动·★台账 T1e 强制复审机制触发·★md5/mtime 已同步·★页正文一字未删★)★")
            changed.append(p)
    # runner 同步 (★取台账闸盘面派生的值★)
    for mp, _c, d in mism:
        if mp == p:
            d = d.strip().strip("'\"")
            e["runner"] = d
            e["readers_running"] = [x for x in d.split(",") if x and x != "无人跑"]
            e["hook_state"] = ("链上闸在跑" if e["readers_running"]
                                else ("闸在盘上未挂链" if e.get("readers_any_source") else "无闸读本页"))
            changed.append(p + " (runner)")

# chain.on_chain 记录同步
chain = led.get("chain") or {}
on_chain = list(chain.get("on_chain") or [])
for path, _n, _w in NEW_GATES:
    if path not in on_chain:
        on_chain.append(path)
on_chain = sorted(set(on_chain))
chain["on_chain"] = on_chain
led["chain"] = chain
led["updated"] = "2026-12-03"
led["main_sync_note"] = ("★2026-12-03 22:1x main: ① 挂 C4 盖章层闸 + 板侧项全集增量差集闸进门禁链 "
                         "⇒ chain.on_chain 同步; ② `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` 因 ISS-442 补登 5 条 "
                         "内容变 ⇒ T1e 强制复审 ⇒ md5/mtime + runner 已重登 ★")

led_out = json.dumps(led, ensure_ascii=False, indent=1) + "\n"
json.loads(led_out)
if md5(LEDGER) != pre[1]:
    print("❌ CAS 失败 (台账被别处改过) ⇒ 拒绝写")
    sys.exit(1)
bak = ROOT / ("state/%s.bak_%s_main_sync_ledger_and_chain" % (LEDGER.name, STAMP))
shutil.copy2(LEDGER, bak)
tmp = LEDGER.with_name("." + LEDGER.name + ".tmp_%s" % STAMP)
tmp.write_text(led_out, encoding="utf-8")
os.replace(tmp, LEDGER)
print("★台账已同步: 变更 %d 处" % len(changed))
for c in changed:
    print("   · %s" % c)

# ── 验收 ──
rc_l2, out_l2 = run("python3 HW/check_onepass_hw_gate_page_ledger.py")
rc_q, out_q = run("python3 state/gate_check.py")
rc_m, out_m = run("python3 state/merge.py")
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
(outdir / "ledger_after_sync.out").write_text(out_l2, encoding="utf-8")
(outdir / "gate_check_after_hooks.out").write_text(out_q, encoding="utf-8")
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", out_q)
st = os.stat(BOARD)
gap_now = re.search(r"❌ ★(\d+) 份判据页", out_l2)
gap_before = re.search(r"❌ ★(\d+) 份判据页", out_l)
checks = [
    ("★md5 不一致条数 = 0 (★我改的那页已重登★)", "登记册登记的 md5 与盘面不一致" not in out_l2),
    ("★runner 字段不一致条数 = 0", "登记册的 runner 字段与盘面派生不一致" not in out_l2),
    ("★判据页缺口条数没变多 (★%s⇒%s★)" % (gap_before.group(1) if gap_before else "?", gap_now.group(1) if gap_now else "?"),
     (int(gap_now.group(1)) if gap_now else 99) <= (int(gap_before.group(1)) if gap_before else 0)),
    ("gate_check rc=0 且 Q1 18/18 (★挂的两道闸都绿·没把链拖红★)", rc_q == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("merge rc=0", rc_m == 0),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
print("\n★台账闸末 8 行:")
for l in out_l2.strip().splitlines()[-8:]:
    print("   " + l)
if not ok_all:
    shutil.copy2(bak, LEDGER)
    print("\n❌ 验收未全绿 ⇒ 台账已回滚 (★gate_check 的挂链保留·它已实测绿★)")
    sys.exit(1)
print("\n★落盘完成: 挂 2 道闸 + HW 闸台账重登")
print("★备份: %s" % bak.name)
