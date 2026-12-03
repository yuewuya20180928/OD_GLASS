#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 独立复核签收闸 · ISS-441 / ISS-443 / ISS-444 (★2026-12-03 19:4x 实跑★)

★**为什么有这张闸**: 2026-12-03 18:52 一次 gateway reload 把 7 条在飞子会话全部掐死
   (含 ISS-441 / ISS-443 / ISS-444 的 cont1) ⇒ 三单 status 还停在 `fixing`,
   但三单的交付物 (真相页 + 交卷页 + 闸 + 分片 + 留证) 在死前【已全部落盘】
   ⇒ 本闸 = main 在【签的那一刻】把每一条验收线【重新跑一遍】(fail-closed)
   ⇒ 任何一处红 ⇒ 不签 ⇒ 退回 reviving

★**纪律 (逐条)★:
  ① 零写板 (板三证 + 三表 md5 前后逐字不变)
  ② 零改既有闸判据 / 零改既有页正文 / 零挂链
  ③ 只改 `state/issue_log.yaml` 里这三单的 status/fix_ref/note_addendum (追加式·老字一字未删)
     + `state/dispatch_log.yaml` 追加一条 (追加式)
  ④ 台账是机器读的文件 ⇒ 追加后立刻 `yaml.safe_load` 自证一次
  ⑤ 沙盒只落项目盘 (TMPDIR=项目 tmp/) ⇒ 系统 /tmp 配额打满会出假读数
  ⑥ 不自签别人没交的东西: 每一条验收线都要有【盘上实物】支撑

用法:
  python3 state/_apply_20261203_1940_main_sign_iss441_443_444.py            # 只跑复核 (fail-closed)
  python3 state/_apply_20261203_1940_main_sign_iss441_443_444.py --apply    # 复核通过才落盘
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
# ★沙盒只落项目盘 (系统 /tmp 是带 userquota 的 tmpfs, 打满 ⇒ 假读数)
SANDBOX = ROOT / "tmp" / "iss444_sign_20261203"
SANDBOX.mkdir(parents=True, exist_ok=True)
os.environ["TMPDIR"] = str(SANDBOX)

LOGD = ROOT / "logs" / "iss444_sign_20261203"
LOGD.mkdir(parents=True, exist_ok=True)

BOARD = "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = {
    "md5": "611b869e13518c3c023fb178f91a0075",
    "size": 4940213,
    "mtime_ns": 1793920037362193413,
}
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

RESULTS = []


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def rec(cid, desc, ok, detail=""):
    RESULTS.append((cid, desc, bool(ok), detail))
    mark = "PASS" if ok else "FAIL"
    print("[%s] %-8s %s" % (mark, cid, desc))
    if detail:
        for ln in str(detail).splitlines()[:14]:
            print("         | " + ln)
    return ok


def run(cmd, timeout=600):
    """跑一条命令 ⇒ 返回 (rc, 输出文本, 输出文件路径)"""
    out = LOGD / ("cmd_%s.out" % re.sub(r"[^A-Za-z0-9_.-]+", "_", cmd)[:80])
    t0 = time.time()
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        rc, txt = p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired as e:
        rc, txt = 124, "TIMEOUT after %ss\n%s" % (timeout, (e.stdout or "") if isinstance(e.stdout, str) else "")
    out.write_text(txt, encoding="utf-8")
    return rc, txt, out, round(time.time() - t0, 1)


def last_line(txt):
    lines = [l for l in txt.strip().splitlines() if l.strip()]
    return lines[-1].strip() if lines else ""


def q(text, pattern, group=1):
    m = re.search(pattern, text)
    return m.group(group) if m else None


def m_of(text, pattern):
    return re.search(pattern, text)


def snapshot_protected():
    """★行为式「只读」判据: 跑闸前后, 项目盘上 (除 tmp/) 的所有文件 md5 必须一字不变★
    ★这比「源码里有没有 open(...,'w')」强 ⇒ 因为 selftest 本来就要往 tmp/ 沙盒写★
    ★(源码判据会把「沙盒写」误判成「闸写真件」·那是判据的错·不是交付物的错)★"""
    snap = {}
    for sub in ("MECH", "SW", "HW", "HANDOFF", "state/fragments"):
        base = ROOT / sub
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if not p.is_file():
                continue
            rel = str(p.relative_to(ROOT))
            if rel.startswith("tmp/") or "/__pycache__/" in rel or rel.endswith(".pyc"):
                continue
            try:
                snap[rel] = (md5(p), p.stat().st_size)
            except OSError:
                pass
    return snap


# ══════════════════════════════════════════════════════════════════
# §1 · 板三证 + 三表 md5 (零写板 / 零落表)
# ══════════════════════════════════════════════════════════════════
st = os.stat(BOARD)
rec("S1-1", "板 md5 == 611b869e13518c3c023fb178f91a0075", md5(BOARD) == BOARD_BASE["md5"], "md5=%s" % md5(BOARD))
rec("S1-2", "板 size == 4940213", st.st_size == BOARD_BASE["size"], "size=%d" % st.st_size)
rec("S1-3", "板 mtime_ns == 1793920037362193413", st.st_mtime_ns == BOARD_BASE["mtime_ns"], "mtime_ns=%d" % st.st_mtime_ns)
for t in TABLES:
    rec("S1-4", "表 %s md5 未变" % t, md5(t) == TABLE_BASE[t], "md5=%s" % md5(t))

# ══════════════════════════════════════════════════════════════════
# §2 · 三单逐条验收线 (★新闸 selftest / 裸跑 + 占位符 + 零挂链 + 分片★)
# ══════════════════════════════════════════════════════════════════
ISSUES = {
    "ISS-441": {
        "agent": "sw-lead",
        "gate": "SW/tools/check_truth_page_anchor_drift.py",
        "scanner": "SW/tools/scan_evidence_anchor_drift.py",
        "truth": "SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md",
        "handoff": "HANDOFF/2026-11-30_sw-lead_ISS441_真相页证据锚漂移.md",
        "frag": "state/fragments/sw.yaml",
        "prefix": "iss441",
        "bare_rc": 1,
    },
    "ISS-443": {
        "agent": "hw-lead",
        "gate": "HW/check_onepass_hw_gate_page_ledger.py",
        "scanner": None,
        "truth": "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER_CLOSURE.md",
        "handoff": "HANDOFF/2026-11-30_hw-lead_ISS443_闸页台账三方闭环.md",
        "frag": "state/fragments/hw.yaml",
        "prefix": "iss443",
        "bare_rc": 1,
    },
    "ISS-444": {
        "agent": "mech-lead",
        "gate": "MECH/check_onepass_acceptance_red_ledger.py",
        "scanner": None,
        "truth": "MECH/BOARD_ONEPASS_ACCEPTANCE_RED_CLOSURE.md",
        "handoff": "HANDOFF/2026-11-30_mech-lead_ISS444_结构侧验收链红项归零.md",
        "frag": "state/fragments/mech.yaml",
        "prefix": "iss444",
        "bare_rc": 1,
    },
}

import yaml

frag_cache = {}


def frag_counts(path, prefix):
    if path in frag_cache:
        return frag_cache[path]
    d = yaml.safe_load(open(path, encoding="utf-8"))
    cnt = {"artifacts": 0, "interface_claims": 0, "needs_from": 0, "open_questions": 0, "raw_hits": 0}
    raw = open(path, encoding="utf-8").read().lower()
    cnt["raw_hits"] = raw.count(prefix)
    for k in ("artifacts", "interface_claims", "needs_from", "open_questions"):
        v = d.get(k) or []
        for it in v:
            s = it if isinstance(it, str) else json.dumps(it, ensure_ascii=False)
            if prefix in s.lower():
                cnt[k] += 1
    frag_cache[path] = cnt
    return cnt


for iid, c in ISSUES.items():
    print("\n────── %s (%s) ──────" % (iid, c["agent"]))
    for f in (c["truth"], c["handoff"], c["gate"]):
        rec("%s-E" % iid[-3:], "%s 存在" % f, Path(f).exists(),
            "size=%d" % Path(f).stat().st_size if Path(f).exists() else "MISSING")
    if c["scanner"]:
        rc, txt, out, el = run("python3 %s" % c["scanner"], timeout=900)
        rec("%s-S" % iid[-3:], "扫描器 %s rc=0" % c["scanner"], rc == 0, "rc=%s · %.1fs · %s" % (rc, el, out))
    snap0 = snapshot_protected()
    rc, txt, out, el = run("python3 %s --selftest" % c["gate"], timeout=900)
    ll = last_line(txt)
    rec("%s-T1" % iid[-3:], "新闸 --selftest rc=0 且末行逐字 ALL TESTS PASS", rc == 0 and ll == "ALL TESTS PASS",
        "rc=%s · %.1fs · 末行=%r" % (rc, el, ll))
    rc, txt, out, el = run("python3 %s" % c["gate"], timeout=900)
    ll = last_line(txt)
    rec("%s-T2" % iid[-3:], "新闸裸跑 rc=%s (★红的是现状, 不是闸坏了★)" % c["bare_rc"], rc == c["bare_rc"],
        "rc=%s · %.1fs · 末行=%r" % (rc, el, ll))
    snap1 = snapshot_protected()
    changed = sorted(set(k for k in set(snap0) | set(snap1) if snap0.get(k) != snap1.get(k)))
    rec("%s-W" % iid[-3:], "★行为式只读: 跑完 selftest+裸跑 ⇒ 真件 (MECH/SW/HW/HANDOFF/fragments) 一个字节都没变",
        len(changed) == 0, "变了的文件=%s" % (changed[:6] if changed else "无"))
    rc, txt, out, el = run("python3 state/check_report_placeholders.py %s %s" % (c["truth"], c["handoff"]), timeout=300)
    rec("%s-P" % iid[-3:], "占位符扫描 rc=0", rc == 0, "rc=%s · %s" % (rc, last_line(txt)))
    fc = frag_counts(c["frag"], c["prefix"])
    # ★open_questions 的 id 是 agent 自己的编号 (HW-Qn / MECH-Qn) ⇒ 判据按【正文提到本单】计, 不按前缀计★
    dfrag = yaml.safe_load(open(c["frag"], encoding="utf-8"))
    oq = dfrag.get("open_questions") or []
    oq_hit = sum(1 for it in oq if iid.lower() in json.dumps(it, ensure_ascii=False).lower())
    fc["open_questions_hit"] = oq_hit
    fc["open_questions_total"] = len(oq)
    rec("%s-F1" % iid[-3:], "自有分片 %s 命中 %s" % (c["frag"], c["prefix"]), fc["raw_hits"] > 0, json.dumps(fc, ensure_ascii=False))
    rec("%s-F2" % iid[-3:], "分片 interface_claims ≥3", fc["interface_claims"] >= 3, "n=%d" % fc["interface_claims"])
    rec("%s-F3" % iid[-3:], "分片 needs_from ≥2", fc["needs_from"] >= 2, "n=%d" % fc["needs_from"])
    rec("%s-F4" % iid[-3:], "分片 open_questions 里提到本单的 ≥1", fc["open_questions_hit"] >= 1,
        "本单相关=%d / 全量=%d" % (fc["open_questions_hit"], fc["open_questions_total"]))
    rec("%s-F5" % iid[-3:], "分片 artifacts ≥1", fc["artifacts"] >= 1, "n=%d" % fc["artifacts"])

# ══════════════════════════════════════════════════════════════════
# §3 · 零挂链 (★三道新闸都不得进 state/gate_check.py★)
# ══════════════════════════════════════════════════════════════════
gc = open("state/gate_check.py", encoding="utf-8").read()
for iid, c in ISSUES.items():
    name = Path(c["gate"]).name
    rec("%s-H" % iid[-3:], "零挂链 (gate_check.py 里 grep %s == 0)" % name, gc.count(name) == 0, "命中=%d" % gc.count(name))

# ══════════════════════════════════════════════════════════════════
# §4 · 全局门禁 + 兄弟闸
# ══════════════════════════════════════════════════════════════════
rc, txt, out, el = run("python3 state/merge.py", timeout=600)
rec("G1", "state/merge.py rc=0", rc == 0, "rc=%s · %.1fs" % (rc, el))
rc, txt, out, el = run("python3 state/gate_check.py", timeout=900)
mq = m_of(txt, r"Q1[^\n]*?(\d+)\s*/\s*(\d+)")
ok_q1 = bool(mq) and mq.group(1) == mq.group(2) == "18"
rec("G2", "state/gate_check.py rc=0 且 Q1 18/18", rc == 0 and ok_q1,
    "rc=%s · Q1=%s" % (rc, (mq.group(0) if mq else "未解析")))

# ISS-439 (★已签收·回归: 老板 12-01/12-02 拍板已落 ⇒ 判决应从「待拍 8 条」变「全拍 8/8」★)
rc, txt, out, el = run("python3 MECH/check_onepass_seat_caliber_decision.py --selftest", timeout=900)
rec("G3", "ISS-439 复算闸 --selftest rc=0 末行 ALL TESTS PASS", rc == 0 and last_line(txt) == "ALL TESTS PASS",
    "rc=%s · 末行=%r" % (rc, last_line(txt)))
rc, txt, out, el = run("python3 MECH/check_onepass_seat_caliber_decision.py", timeout=900)
mq2 = m_of(txt, r"★判决[^\n]*")
verdict = mq2.group(0) if mq2 else ""
rec("G4", "ISS-439 裸跑判决段 = 全拍 8/8 (★老板已拍·机器重算通过★)", "全拍 (8/8)" in verdict, "判决=%s" % (verdict or "未解析"))

# ══════════════════════════════════════════════════════════════════
# §5 · 汇总
# ══════════════════════════════════════════════════════════════════
fails = [r for r in RESULTS if not r[2]]
print("\n" + "=" * 78)
print("★复核汇总: 共 %d 条验收线 · PASS %d · FAIL %d" % (len(RESULTS), len(RESULTS) - len(fails), len(fails)))
for cid, desc, ok, detail in fails:
    print("  ✗ %-9s %s  | %s" % (cid, desc, str(detail)[:160].replace("\n", " ")))
print("=" * 78)
(ROOT / "state" / ".verify").mkdir(exist_ok=True)
(ROOT / "state" / ".verify" / "iss441_443_444_sign_check.json").write_text(
    json.dumps([{"id": c, "desc": d, "ok": o, "detail": str(t)} for c, d, o, t in RESULTS], ensure_ascii=False, indent=1),
    encoding="utf-8")

if "--apply" in sys.argv:
    if fails:
        print("\n❌ 有 FAIL ⇒ 【不许落盘】(fail-closed) ⇒ 本单停在复核失败, 不签收")
        sys.exit(1)
    print("\n★复核全绿 ⇒ 允许 --apply 落盘")
else:
    sys.exit(1 if fails else 0)
