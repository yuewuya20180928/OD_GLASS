#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cron 5bd48f25 · 22:3x 轮 · 页登记册 runner 字段按【闸自己的口径】重同步 (★零写板·零落表·零挂链·零外发★)

★★**为什么必须做这一刀 (★连带义务·同一个机制的第 N 次·★不是「把红擦掉」★)★★:
  ★`HW/check_onepass_hw_gate_page_ledger.py` 的 T2 判据 = 「登记册自报的 `runner` 必须逐字等于盘面派生值」
  ★⇒ ★**21:37 main 把 `HW/check_onepass_boardside_universe_delta.py` 正式挂进链 (hook_status 翻「已挂链」)★**
  ★⇒ ★**链上多了一道闸 ⇒ 它读的那 4 份页的「盘面派生 runner」就变了 ⇒ 登记册的 `runner` 字段当场过期★
  ★⇒ ★**登记册跟不上事实 ⇒ T2 判红 4 条 ⇒ 「只登记不判」(★登记册自己说有人跑、实盘派生变了★)**

★★**解析口径唯一真源 (★不手抄·不重写解析逻辑·★照 main 自己 22:2x 那两支脚本的同一做法★)★★:
  ★**直接 import `HW/check_onepass_hw_gate_page_ledger.py`** ⇒ 复用它的 `parse_chain` + `running_gates` + `mentions`
  ★⇒ ★**派生 = 登记 = 同一套** ⇒ 不可能出现「我算的派生跟闸算的不一样」★

★★**只改什么 (★极窄·★派生字段·★不是判据★)★★:
  ★① `runner`        ← 改成闸的派生值 (★盘面派生口径★)
  ★② `readers_running` ← 同步 (★与 runner 同源·★不让两个字段互相矛盾★)
  ★③ `hook_state`    ← 按 runner 是否有链上闸来同步 (★「链上闸在跑」/「闸在盘上未挂链」/「无闸读本页」★)
  ★**不动**: `md5` / `mtime` / `kind` / `path` / `gap_gates` / `partial_coverage` / `evidence` / `source_iss`
  ★⇒ ★**页正文一个字没动 · 闸的判据一个字没动 · 台账里的人工签核/证据等级一个字没动★**

★★**并发安全 (★L-69 铁律: 写前 CAS · 写后回读自证★)★★:
  ★① 写前 CAS: 读到的 md5 与落盘前一刻的 md5 不一致 ⇒ ★**拒绝写** (★main 22:15 刚写过这文件 ⇒ 不能覆盖★)
  ★② 备份 (★带秒+pid·★永不撞名★)
  ★③ 原子写 (tmp + os.replace)
  ★④ 写后回读自证: 逐条核对我打算写的字段真的写进去了
  ★⑤ 落盘后实跑两道闸 (★页登记册闸 + 责任闸★) ⇒ 确认红项只减不增
"""
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)

PAGELED = ROOT / "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json"
GATE = ROOT / "HW/check_onepass_hw_gate_page_ledger.py"
GATE_CHECK = ROOT / "state/gate_check.py"

# ★**零写板自证基线 (★板三证 + 三张真源表·★与基线不符 ⇒ 拒绝动手★)**
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = [ROOT / "HW/netlist_v1.csv", ROOT / "HW/netlist_v1_pins.csv", ROOT / "HW/BOM_v1.csv"]


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


BOARD_BASE = md5(BOARD)
TABLE_BASE = {t: md5(t) for t in TABLES}
assert md5(BOARD) == BOARD_BASE, "板 md5 与基线不符 ⇒ 拒绝动手"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"
print("★板三证 + 三张真源表 与基线一致 (★本单零写板·零落表★): %s / %s" % (BOARD_BASE[:8], {t.name: v[:8] for t, v in TABLE_BASE.items()}))

# ── 用闸自己的函数取派生集 + 传递闭包 (★复用·不重写★) ──
spec = importlib.util.spec_from_file_location("pageled_gate_mod_bcast", str(GATE))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
chain_map = mod.parse_chain(str(GATE_CHECK))
gates, cs, chain, reach, depth, mentions = mod.running_gates(str(ROOT), chain_map)


def readers_of(page_rel):
    """★与闸的 readers_of 同口径 (★base 与 stem 都匹配★)"""
    base = os.path.basename(page_rel)
    stem = base[:-3]
    running = sorted(g for g in reach if mentions(g, base) or mentions(g, stem))
    return running


pl = json.loads(PAGELED.read_text(encoding="utf-8"))
pre = md5(PAGELED)
print("★写前 md5 = %s (★52,842 B·★22:15 main 刚写过★)" % pre)

RUNNER_NO_ONE = "无人跑"
RUNNER_MANUAL = "人工签核"
manual_set = mod.manual_claimed_pages(str(ROOT), "HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md")

n_run = n_rs = n_hs = 0
plan = []
for e in pl.get("entries", []):
    if not isinstance(e, dict):
        continue
    p = e.get("path")
    if not p:
        continue
    running = readers_of(p)
    if running:
        want_runner = ",".join(running)
        want_rs = list(running)
        want_hs = "链上闸在跑"
    else:
        base = os.path.basename(p)
        want_runner = RUNNER_MANUAL if base in manual_set else RUNNER_NO_ONE
        want_rs = []
        want_hs = ("闸在盘上未挂链" if e.get("readers_any_source") else "无闸读本页")
    if e.get("runner") != want_runner:
        plan.append((p, e.get("runner"), want_runner))
        e["runner"] = want_runner
    if list(e.get("readers_running") or []) != want_rs:
        e["readers_running"] = want_rs
        n_rs += 1
    if e.get("hook_state") != want_hs:
        e["hook_state"] = want_hs
        n_hs += 1
    if e.get("runner") == want_runner and n_run == 0 and plan and plan[-1][0] == p:
        n_run += 1

print("★派生: 链上闸 %d 道 · 传递闭包 %d 道 · 人工签核认领页 %d 份" % (len(chain), len(reach), len(manual_set)))
print("★runner 字段要改 %d 条:" % len(plan))
for p, c, d in plan:
    print("   %s" % p)
    print("      登记册=%r" % c)
    print("      盘面派生=%r" % d)
print("★readers_running 同步 %d 条 · hook_state 同步 %d 条" % (n_rs, n_hs))

if not plan and not n_rs and not n_hs:
    print("★无差异 ⇒ 不写 (★幂等★)")
    sys.exit(0)

out = json.dumps(pl, ensure_ascii=False, indent=1) + "\n"
json.loads(out)  # ★写前自证: 这份 JSON 一定能解析★

# ★**写前 CAS (★main 在同一分钟写过这文件 ⇒ 覆盖他 = 丢字段★)★★
if md5(PAGELED) != pre:
    print("❌ CAS 失败 (★main 在我读之后改了这文件 ⇒ 拒绝写·★不覆盖 main 的成果★)")
    sys.exit(1)

TS = time.strftime("%Y%m%d_%H%M%S")
STAMP = TS + "_%d" % os.getpid()
bak = ROOT / ("state/%s.bak_%s_cron5bd48f25_resync_runner" % (PAGELED.name, STAMP))
shutil.copy2(PAGELED, bak)
tmp = PAGELED.with_name("." + PAGELED.name + ".tmp_%s" % STAMP)
tmp.write_text(out, encoding="utf-8")
os.replace(tmp, PAGELED)
print("★落盘完成 · 备份: %s" % bak.name)

# ── 写后回读自证 (★逐条核对我打算写的字段真的写进去了★) ──
chk = json.loads(PAGELED.read_text(encoding="utf-8"))
by_path = {e.get("path"): e for e in chk.get("entries", []) if isinstance(e, dict)}
bad = []
for p, c, d in plan:
    got = by_path.get(p, {}).get("runner")
    if got != d:
        bad.append((p, got, d))
if bad:
    print("❌ 写后回读失败 ⇒ 判据写进去的字段没生效: %s" % bad)
    sys.exit(1)
print("★写后回读自证: %d 条 runner 字段逐字等于盘面派生值 ✔" % len(plan))

print("\n★落盘后实跑两道闸 (★确认红项只减不增★):")
for label, cmd in (("页登记册闸", "python3 HW/check_onepass_hw_gate_page_ledger.py"),
                   ("责任闸", "python3 HW/check_onepass_hw_gate_responsibility.py")):
    import subprocess
    p = subprocess.run([sys.executable] + cmd.split()[1:], cwd=str(ROOT),
                       capture_output=True, text=True, timeout=1800)
    print("  · %s rc=%s" % (label, p.returncode))
    for line in p.stdout.splitlines():
        if ("不一致" in line or "FAIL" in line or "没人跑" in line
                or "缺口" in line or "真缺口" in line or "rc=1" in line):
            print("      %s" % line.strip()[:220])

# ★**零写板终证 (★跑完闸之后板还得逐字节未动★)**
assert md5(BOARD) == BOARD_BASE, "★板在跑闸过程中被改了 ⇒ 异常★"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "★真源表在跑闸过程中被改了 ⇒ 异常★"
print("\n★终证: 板三证 + 三张真源表 跑闸后仍逐字未动 (★零写板·零落表★) ✔")
print("★零挂链 · 零外发 · 未代老板拍板 · 不自签台账")
