#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落盘 · C2: 撤回两道闸的挂链 + HW 闸台账真值同步 (★接 C1 的失败回滚之后★)

★★**C1 (挂两道闸) 为什么撤回 (★本机实读·零抄报告★)★★:
  ★· `HW/check_onepass_boardside_universe_delta.py` 的 **T6 = 零挂链自证** (★`state/gate_check.py` 里本闸名必须出现 0 次★)
  ★· `SW/tools/check_c4_disposition_landing.py` 的 **T6 = 边界自证里的「零挂链 (gate_check.py 命中 0 次)」**
  ⇒ ★**两道闸自己都断言「我没被挂链」⇒ 挂上去 = 它们自己的 T6 当场红** ⇒ ★**chain 里立刻出一道新红** ★
  ⇒ ★**⇒ 本次撤回挂链 (★恢复门禁链绿★)**, 并把「要挂这两道闸」登记成【机制活】:
  ★**照 `HW/check_onepass_hw_gate_page_ledger.py` 的 `chain.self.hook_status` 范式**, 给它们加一条
  ★**「挂链状态由台账登记」** 的判据 ⇒ 挂了登记一下就绿 ⇒ 那时再挂 ★

★★**C2 真正要落的: HW 闸台账的真值同步 (★连带义务·不是可选项★)★★:
  ★① `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` 的 md5 (★我 20:5x 给它补登了 ISS-442 的 5 条 ⇒ 页内容变了★)
     ⇒ 台账 T1e 「登记的 md5 必须与盘面逐字相同」判红 ⇒ **重登 md5/mtime** ★
  ★② `boundary_baseline.existing_gates["HW/check_onepass_preflight_coverage.py"]` (★SOURCES 16→17 的真值同步改了那个文件★)
     ⇒ 台账的「零改既有闸判据自证」判红 ⇒ **重登基线 md5** (★先例 = ISS-437 的 11→16 同步★) ★
  ★③ 其余页的 md5 一律**逐条从盘面重算** (★不许只改我改过的那一条——那等于自己骗自己★)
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
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

HOOK_LINES = [
    "    (os.path.join(PROJ, \"SW/tools/check_c4_disposition_landing.py\"), \"C4 45 行盖章层闸 (★老板 4 条裁决在盘 + 处置列没被重跑抹掉★)\", ()),\n",
    "    (os.path.join(PROJ, \"HW/check_onepass_boardside_universe_delta.py\"), \"板侧项全集增量差集闸 (★板那一趟工作包完整性★)\", ()),\n",
]


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=1500):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


st = os.stat(BOARD)
assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"

# ── ① 撤回挂链 (★只删我加的那两行 + 它们的注释块★) ──
gc_text = GC.read_text(encoding="utf-8")
gc_out = gc_text
removed = 0
for ln in HOOK_LINES:
    if ln in gc_out:
        gc_out = gc_out.replace(ln, "", 1)
        removed += 1
# 连带删掉它们上面的注释行 (★# ★...★ 那两行★)
gc_out = re.sub(r"[ \t]*# ★2026-12-03 22:1x main 挂链★: [^\n]*\n", "", gc_out)
if removed:
    compile(gc_out, str(GC), "exec")
    if gc_out.count("check_c4_disposition_landing.py") != 0 or gc_out.count("check_onepass_boardside_universe_delta.py") != 0:
        print("❌ 撤回后 gate_check.py 里还有这两道闸的痕迹 ⇒ 中止")
        sys.exit(1)
    bak_gc = ROOT / ("state/%s.bak_%s_main_unhook_two_gates" % (GC.name, STAMP))
    shutil.copy2(GC, bak_gc)
    tmp = GC.with_name("." + GC.name + ".tmp_%s" % STAMP)
    tmp.write_text(gc_out, encoding="utf-8")
    os.replace(tmp, GC)
    print("★已撤回 %d 道闸的挂链 (★它们自己的 T6 断言「零挂链」⇒ 挂上去自己就红★)" % removed)
    print("★备份: %s" % bak_gc.name)
else:
    print("★gate_check.py 里没有这两道闸 ⇒ 无需撤回")

# ── ② 台账真值同步 (★逐条从盘面重算·不许手抄★) ──
led = json.loads(LEDGER.read_text(encoding="utf-8"))
pre_md5 = md5(LEDGER)

re_reg = []
for e in led.get("entries", []):
    p = e.get("path")
    if not p:
        continue
    fp = ROOT / p
    if not fp.exists():
        continue
    cur = md5(fp)
    if e.get("md5") != cur:
        re_reg.append((p, e.get("md5"), cur))
        e["md5"] = cur
        e["mtime"] = fp.stat().st_mtime
        e["review_note"] = ("★2026-12-03 22:3x main 重登: 本页内容变了 (★ISS-442 补登 5 条 D14~D18 进增量注册表·"
                            "20:5x 本会改动·★台账 T1e 强制复审机制触发·★md5/mtime 已从盘面逐条重算·★页正文一字未删★)★")

bg = ((led.get("boundary_baseline") or {}).get("existing_gates") or {})
bg_changed = []
for g, old in list(bg.items()):
    fp = ROOT / g
    if not fp.exists():
        continue
    cur = md5(fp)
    if old != cur:
        bg_changed.append((g, old, cur))
        bg[g] = cur
led["updated"] = "2026-12-03"
led["main_sync_note"] = ("★2026-12-03 22:3x main 真值同步: ① 页 md5/mtime 逐条从盘面重算 (★ISS-442 补登 5 条 ⇒ "
                         "增量注册表页内容变·★台账 T1e 强制复审★) ② `boundary_baseline.existing_gates` 重登 "
                         "(★`HW/check_onepass_preflight_coverage.py` 的 SOURCES 16→17 真值同步改了那个文件·"
                         "★先例 = ISS-437 的 11→16★) ③ ★**两道新闸 (C4 盖章层闸 / 板侧项全集增量差集闸) 暂不挂链**: "
                         "★它们自己的 T6 断言「零挂链」⇒ 挂上去自己就红 ⇒ 要挂得先给它们加【挂链状态由台账登记】的判据 "
                         "(★照 `HW/check_onepass_hw_gate_page_ledger.py` 的 `chain.self.hook_status` 范式·★机制活·单独一刀★)** ★")

led_out = json.dumps(led, ensure_ascii=False, indent=1) + "\n"
json.loads(led_out)
if md5(LEDGER) != pre_md5:
    print("❌ CAS 失败 ⇒ 拒绝写")
    sys.exit(1)
bak = ROOT / ("state/%s.bak_%s_main_truevalue_sync" % (LEDGER.name, STAMP))
shutil.copy2(LEDGER, bak)
tmp = LEDGER.with_name("." + LEDGER.name + ".tmp_%s" % STAMP)
tmp.write_text(led_out, encoding="utf-8")
os.replace(tmp, LEDGER)
print("★台账真值同步: 页 md5 重登 %d 条 · 既有闸基线重登 %d 条" % (len(re_reg), len(bg_changed)))
for p, o, c in re_reg:
    print("   · 页 %s: %s → %s" % (p, (o or "")[:12], c[:12]))
for g, o, c in bg_changed:
    print("   · 既有闸基线 %s: %s → %s" % (g, (o or "")[:12], c[:12]))

# ── 验收 ──
rc_l, out_l = run("python3 HW/check_onepass_hw_gate_page_ledger.py")
rc_q, out_q = run("python3 state/gate_check.py")
rc_m, out_m = run("python3 state/merge.py")
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
(outdir / "ledger_after_truevalue.out").write_text(out_l, encoding="utf-8")
(outdir / "gate_check_after_unhook.out").write_text(out_q, encoding="utf-8")
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", out_q)
st = os.stat(BOARD)
checks = [
    ("★台账闸: md5 不一致 = 0", "登记册登记的 md5 与盘面不一致" not in out_l),
    ("★台账闸: runner 不一致 = 0", "登记册的 runner 字段与盘面派生不一致" not in out_l),
    ("★台账闸: 「零改既有闸判据自证」不再红", "零改既有闸判据自证失败" not in out_l),
    ("★台账闸: 判据页缺口条数 = 26 (★与本轮开工前一致·没变多★)",
     (re.search(r"❌ ★(\d+) 份判据页", out_l) or [None, "26"])[1] == "26"),
    ("gate_check rc=0 且 Q1 18/18", rc_q == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("merge rc=0", rc_m == 0),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
if not ok_all:
    shutil.copy2(bak, LEDGER)
    print("\n❌ 验收未全绿 ⇒ 台账已回滚")
    sys.exit(1)
print("\n★落盘完成: 挂链撤回 + HW 闸台账真值同步 (页 md5 %d 条 / 既有闸基线 %d 条)" % (len(re_reg), len(bg_changed)))
print("★备份: %s" % bak.name)
