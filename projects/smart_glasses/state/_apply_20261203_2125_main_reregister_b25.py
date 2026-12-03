#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落盘 · B25 的登记重登 (★bound_sha1 过期 + 理由跟 C4 口径对齐★)

★★**这是「强制复审」机制按设计工作的一次实录 (★不是 bug★)★★:
  ★`MECH/check_onepass_boardside_mech_delta.py` 的 T6: ★`bound_sha1 = sha1(id|source_iss|title)` ⇒
  ★**板侧改了标题 ⇒ 那条登记自动过期 ⇒ 判红 ⇒ 强制复审** ★
  ★2026-12-03 21:5x main 把 B25 的标题从「unconnected 归零 (45 → 0)」改成 C4 口径 ⇒ ★**登记当场过期** ★
  ⇒ ★**本单 = 复审 + 重登** (★只动 B25 一条: bound_sha1 + 理由文本;★其余 41 条逐条未动★) ★

★★**边界★★: 零写板 · 零落表 · 零挂链 · 零外发 · 未代老板拍板 · 只动登记册里 B25 那一条的两个字段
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

REG = ROOT / "MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json"
PAGE = ROOT / "HW/PCB/BOARD_ONEPASS_PREFLIGHT.md"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

NEW_REASON = ("★unconnected 分级放行 (★C4 口径·老板 2026-12-01 09:19 A组3 = C4⇒ 不归零★) 只改走线 "
              "(★走线不是封装 ⇒ 不进 led_space 障碍集★) ⇒ 结构侧几何量不动 ⇒ 结构侧零判据过期 "
              "⇒ ★**复核要点**: ① 布通「必须布通」的 21 条 = 走线行为 ⇒ 结构侧无量变 ② 24 条进遗留清单 = "
              "走线未达 ⇒ 同样不进障碍集 ③ ★**遗留清单要挂 Gerber 评审页** (★`HW/PCB/BOARD_ONEPASS_GERBER_REVIEW.md`·"
              "2026-12-03 21:1x main 新建★) ⇒ 结构侧无载体义务★")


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

reg_text = REG.read_text(encoding="utf-8")
reg = json.loads(reg_text)
pre_md5 = md5(REG)
items = json.loads(re.search(r"```json\s*(\{.*?\})\s*```", PAGE.read_text(encoding="utf-8"), re.S).group(1))["items"]
board = {it["id"]: it for it in items if isinstance(it, dict) and it.get("id")}

stale = []
for bid, e in (reg.get("entries") or {}).items():
    it = board.get(bid)
    if not it or not isinstance(e, dict):
        continue
    want = hashlib.sha1(("%s|%s|%s" % (bid, it.get("source_iss") or "", it.get("title") or "")).encode("utf-8")).hexdigest()
    if e.get("bound_sha1") != want:
        stale.append((bid, e.get("bound_sha1"), want, it.get("title")))
print("★过期登记 %d 条: %s" % (len(stale), [s[0] for s in stale]))
if not stale:
    print("★无过期 ⇒ 幂等跳过")
    sys.exit(0)
if [s[0] for s in stale] != ["B25_UNCONNECTED"]:
    print("❌ 过期条目不止 B25 ⇒ 中止 (★不许顺手改别的条目★)")
    sys.exit(1)

bid, old, new, title = stale[0]
e = reg["entries"][bid]
keep = (e.get("status"), e.get("source_iss"), e.get("evidence"))
e["bound_sha1"] = new
e["reason"] = NEW_REASON
if (e.get("status"), e.get("source_iss"), e.get("evidence")) != keep:
    print("❌ status/source_iss/evidence 被动了 ⇒ 中止")
    sys.exit(1)
reg["updated"] = "2026-12-03"
reg["main_reregister_note"] = ("★2026-12-03 21:5x main 复审重登: B25_UNCONNECTED 的【板侧标题】在 21:5x 按 C4 改了 ⇒ "
                               "★bound_sha1 (★= sha1(id|source_iss|title)★) 自动过期 ⇒ T6 判红 ⇒ 强制复审机制按设计工作★ ⇒ "
                               "★本单重登该条 bound_sha1 + 把理由文本对齐 C4 口径·★status/source_iss/evidence 一字未动·★其余 41 条逐条未动★ ★")
out = json.dumps(reg, ensure_ascii=False, indent=1) + "\n"
json.loads(out)
if md5(REG) != pre_md5:
    print("❌ CAS 失败 ⇒ 拒绝写")
    sys.exit(1)
bak = ROOT / ("state/%s.bak_%s_main_reregister_b25" % (REG.name, STAMP))
shutil.copy2(REG, bak)
tmp = REG.with_name("." + REG.name + ".tmp_%s" % STAMP)
tmp.write_text(out, encoding="utf-8")
os.replace(tmp, REG)
print("★已重登: %s bound_sha1 %s → %s (★新标题: %s★)" % (bid, old[:12], new[:12], str(title)[:70]))

res = {}
for label, cmd in (("mechdelta", "python3 MECH/check_onepass_boardside_mech_delta.py"),
                   ("mechdelta_st", "python3 MECH/check_onepass_boardside_mech_delta.py --selftest"),
                   ("coverage", "python3 HW/check_onepass_preflight_coverage.py"),
                   ("delta", "python3 HW/check_onepass_boardside_universe_delta.py"),
                   ("merge", "python3 state/merge.py"),
                   ("gatecheck", "python3 state/gate_check.py")):
    rc, o = run(cmd)
    res[label] = (rc, o)
    print("★%-12s rc=%s" % (label, rc))
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
for k, (rc, o) in res.items():
    (outdir / ("b25_reregister_%s.out" % k)).write_text(o, encoding="utf-8")
st = os.stat(BOARD)
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", res["gatecheck"][1])
checks = [
    ("★结构侧差集闸 rc=0 (★重登后转绿★)", res["mechdelta"][0] == 0),
    ("★结构侧差集闸 --selftest ALL TESTS PASS",
     res["mechdelta_st"][0] == 0 and res["mechdelta_st"][1].strip().splitlines()[-1].strip() == "ALL TESTS PASS"),
    ("覆盖度闸 rc=0", res["coverage"][0] == 0),
    ("板侧项全集增量差集闸 rc=0", res["delta"][0] == 0),
    ("merge rc=0", res["merge"][0] == 0),
    ("gate_check rc=0 且 Q1 18/18", res["gatecheck"][0] == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
if not ok_all:
    shutil.copy2(bak, REG)
    print("\n❌ 验收未全绿 ⇒ 登记册已回滚")
    sys.exit(1)
print("\n★落盘完成: B25 登记重登 (★强制复审机制按设计走完一轮★)")
print("★备份: %s" % bak.name)
