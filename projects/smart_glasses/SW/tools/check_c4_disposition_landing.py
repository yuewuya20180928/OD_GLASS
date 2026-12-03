#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_c4_disposition_landing.py — C4 45 行 `c4_disposition` 落地层闸 (★2026-12-03 新建★)

═══════════════════════════════════════════════════════════════════════════════
★**本闸判什么** (★逐条可复算·零抄报告★):
  T1 ★**盖章一致**: ★**表 `logs/iss428/c4_bucket_table_45.json` 的 45 行 `c4_disposition`
      / `bucket_c4` / `fw_verdict` 必须逐行等于落地文件 `logs/iss428/c4_disposition_landing_45.json`**
      ⇒ ★**有人手改表 ⇒ 红** ★
  T2 ★**落地层漂移**: 落地文件记的【现算层】必须与【今天的现算】逐字相同
      ⇒ ★**真源 (ISS-424/ISS-427 已签收页 + 已落表状态) 变了 ⇒ 落地层失效 ⇒ 红** ★
  T3 ★**处置口径**: 处置词逐条在 §4-1 的 per-bucket 处置列口径内 + 桶↔处置匹配
      + 「不可布 ⇒ 必须有固件侧后果」(R2) + 「不可判 ⇒ 既不许当可布也不许进遗留清单」
  T4 ★**无据不盖章**: 落地文件引用的 4 条老板裁决原文必须在 `state/fragments/*.yaml` 里核得到
  T5 ★**遗留清单一致**: `logs/iss428/c4_legacy_list_45.json` 的行集必须 == 表里 legacy 行集
      (★老板 C4 的代价: ★**必须在 Gerber 评审页显式登记, 不许默默带过**★)
  T6 ★**边界自证**: 板三证跑前跑后逐字未动 + 三张真源表 md5 未变 + 零挂链 + 零外发

★**本闸不判什么**:
  · ★**不判桶值对不对** (★桶值 = ISS-428 的落桶真源·那是老板那一层★)
  · ★**不判 Gerber 评审页挂没挂** (★Gerber 评审页还不存在 ⇒ 挂载位置 = main 的地界★)
  · ★**不改任何真文件** (★只读 + 沙盒只落项目盘★)

用法:
    python3 SW/tools/check_c4_disposition_landing.py            # 裸跑 (rc=0 才算过)
    python3 SW/tools/check_c4_disposition_landing.py --selftest  # 反向用例 (必须末行 ALL TESTS PASS)
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import build_c4_bucket_table as G          # noqa: E402  ★同仓生成器·只读调用★
import yaml                                  # noqa: E402

TABLE_REL = "logs/iss428/c4_bucket_table_45.json"
LANDING_REL = "logs/iss428/c4_disposition_landing_45.json"
LEGACY_REL = "logs/iss428/c4_legacy_list_45.json"
BOARD_REL = "HW/PCB/demo_mainboard.kicad_pcb"
TABLES_REL = ("HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv")
FRAG_DIR = "state/fragments"
# ★**ISS-433 真相页 (★已签收★) · 逐行表里的「臂里已连通」列 ★**
PREMISE_REL = "SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md"
# ★★2026-12-03 (ISS-446 · hw-lead) · 挂链状态由台账登记 ★★
#   ★**为什么改**: 本闸 T6 原写死「零挂链 (gate_check.py 命中 0 次)」⇒
#   ★**main 一旦把它挂进链, 这句话当场变假 (★且以后谁挂谁把它说成假话★)** ★
#   ★**改法 (★照 HW/check_onepass_hw_gate_page_ledger.py 的 chain.self.hook_status 范式★)**:
#   ★**挂链状态由【挂链状态登记册】声明** ⇒ 登记「待 main 挂链」⇒ 期望命中 0 次;
#   ★**登记「已挂链」⇒ 期望命中 ≥1 次** ⇒ 挂了不红 · 被人偷删挂链 ⇒ 立刻红 ★★
HOOK_LEDGER_REL = "HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json"
GATE_REL = "SW/tools/check_c4_disposition_landing.py"
HOOK_PENDING = "待 main 挂链"
HOOK_HOOKED = "已挂链"

# ★**处置词 → 桶 → 是否进遗留清单 (★逐条抄真相页 §4-1 的 per-bucket 处置列·零自创★)**
DISP_SPEC = {
    "必须布通": ("可布", False),
    "接受不布通·进遗留清单": ("不可布", True),
    "不许默默带过·须先拍板": ("不可判", False),
}


def p(rel):
    return os.path.join(PROJ, rel)


def md5(rel):
    with open(p(rel), "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()


def board_fp():
    st = os.stat(p(BOARD_REL))
    return dict(md5=md5(BOARD_REL), size=st.st_size, mtime_ns=st.st_mtime_ns)


def frag_blob(key):
    """★全分片找这条裁决的原文 (★只读★)"""
    fdir = p(FRAG_DIR)
    for fn in sorted(os.listdir(fdir)):
        if not fn.endswith(".yaml"):
            continue
        with open(os.path.join(fdir, fn), encoding="utf-8") as fh:
            d = yaml.safe_load(fh) or {}
        for bucket in ("needs_from", "answers"):
            for rec in d.get(bucket) or []:
                if (rec.get("key") or "") == key:
                    return " ".join(str(v) for v in rec.values() if isinstance(v, str))
    return ""


def load_json(rel):
    with open(p(rel), encoding="utf-8") as fh:
        return json.load(fh)


def arm_routable_set():
    """★**从 ISS-433 真相页逐行表读「臂里已连通 = 是」的网名** (★机器读·零手抄★)"""
    import re as _re
    out = set()
    with open(p(PREMISE_REL), encoding="utf-8") as fh:
        for line in fh:
            m = _re.match(r"^\|\s*(\d+)\s*\|\s*`([A-Za-z0-9_]+)`\s*\|\s*\*\*(\S+?)\*\*\s*\|", line)
            if not m:
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) > 5 and cells[5].strip("* ") == "是":
                out.add(m.group(2))
    return out


def run_checks(table=None, landing=None, legacy=None, computed=None):
    """★核心判据 (★可注入沙盒件·反向用例复用同一段逻辑★)★"""
    out = []
    errs = []

    # ---------- T1 盖章一致 ----------
    if landing is None:
        out.append(("T1", False, "★**落地文件不在盘上** (%s) ⇒ 老板 2026-12-01 09:19「A组3选择C4」已拍 ⇒ 必须有落地层" % LANDING_REL))
    else:
        lrows = {r["idx"]: r for r in landing.get("rows") or []}
        trows = {r["idx"]: r for r in (table or [])}
        bad = []
        for idx, t in sorted(trows.items()):
            l = lrows.get(idx)
            if not l:
                bad.append("#%s 落地文件缺这一行" % idx)
                continue
            for k in ("c4_disposition", "bucket_c4", "fw_verdict"):
                if (t.get(k) or "") != (l.get(k) or ""):
                    bad.append("#%s %s 表=%r ≠ 落地=%r" % (idx, k, t.get(k), l.get(k)))
        if len(lrows) != 45:
            bad.append("落地文件 %d 行 ≠ 45" % len(lrows))
        out.append(("T1", not bad,
                    "★**45 行盖章逐行一致** (处置 %d/45 已落 · 表 == 落地文件)%s"
                    % (sum(1 for t in trows.values() if t.get("c4_disposition")),
                       "" if not bad else " ⇒ ❌ " + "; ".join(bad[:6]))))

    # ---------- T2 落地层漂移 ----------
    if landing is None:
        out.append(("T2", False, "★**落地文件不在盘上** ⇒ 漂移检测无从跑 ⇒ 必须红"))
    elif computed is not None:
        cmap = {r["idx"]: r for r in computed}
        bad = []
        for l in landing.get("rows") or []:
            c = cmap.get(l["idx"])
            if not c:
                bad.append("#%s 今天现算缺这一行" % l["idx"])
                continue
            if l.get("bucket_c4_computed") != c.get("bucket_c4") or \
                    l.get("fw_verdict_computed") != c.get("fw_verdict"):
                bad.append("#%s 落地层现算层 (%r/%r) ≠ 今天现算 (%r/%r)" % (
                    l["idx"], l.get("bucket_c4_computed"), l.get("fw_verdict_computed"),
                    c.get("bucket_c4"), c.get("fw_verdict")))
        out.append(("T2", not bad,
                    "★**落地层的现算层 == 今天的现算** (★真源没变 ⇒ 落地层仍有效★)%s"
                    % ("" if not bad else " ⇒ ❌ " + "; ".join(bad[:6]))))
    else:
        out.append(("T2", False, "★**今天的现算层取不到** ⇒ 漂移检测没跑成 ⇒ 必须红"))

    # ---------- T3 处置口径 ----------
    bad = []
    if landing is None:
        bad.append("★**落地文件不在盘上** ⇒ 处置口径无从判 ⇒ 必须红")
    else:
        for l in landing.get("rows") or []:
            net = l.get("net") or ("#%s" % l.get("idx"))
            disp = l.get("c4_disposition") or ""
            if disp not in DISP_SPEC:
                bad.append("%s 处置 %r 不在 §4-1 的口径内" % (net, disp))
                continue
            bucket, legacy_flag = DISP_SPEC[disp]
            if l.get("bucket_c4") != bucket:
                bad.append("%s 桶=%r 与处置 %r 的桶 (%s) 不匹配" % (net, l.get("bucket_c4"), disp, bucket))
            if bool(l.get("legacy")) != legacy_flag:
                bad.append("%s 的 legacy 标记与处置 %r 不匹配" % (net, disp))
            if l.get("bucket_c4") == "不可布" and not (l.get("fw_impact") or "").strip():
                bad.append("%s 落「不可布」却没有固件侧后果 (★R2★)" % net)
            if l.get("bucket_c4") == "不可判" and legacy_flag:
                bad.append("%s 「不可判」不许进遗留清单" % net)
        n_unj = sum(1 for l in (landing.get("rows") or []) if l.get("bucket_c4") == "不可判")
        if n_unj:
            bad.append("落完还有 %d 条「不可判」⇒ 必须先拍板 / 先补数据" % n_unj)
        # ★**T3b: 「臂里已连通」标记必须逐条等于 ISS-433 真相页的「臂里已连通」列** ★
        #   ★**为什么**: 那 24 条不可布里有一部分臂实测连得上 ⇒ 清单必须逐条带着这个冲突投板 ★
        #   ⇒ ★**标记与真相页对不上 ⇒ 有人在手改标记 ⇒ 红** ★
        arm = arm_routable_set()
        n_flag = 0
        for l in landing.get("rows") or []:
            net = l.get("net") or ("#%s" % l.get("idx"))
            want = bool(l.get("bucket_c4") == "不可布" and l.get("net") in arm)
            got = bool(l.get("arm_routable_conflict"))
            if want != got:
                bad.append("%s 的 arm_routable_conflict=%r ≠ 真相页算出的 %r" % (net, got, want))
            if got:
                n_flag += 1
                if not (l.get("arm_conflict_ref") or "").strip():
                    bad.append("%s 标了臂里已连通但没有出处" % net)
        if landing is not None and n_flag != len([n for n in arm if n in
                                                 set(l.get("net") for l in (landing.get("rows") or []))]):
            bad.append("臂里已连通的条数 (%d) 与真相页对不上" % n_flag)
    out.append(("T3", not bad,
                "★**处置逐条在 §4-1 口径内 + 不可布必有后果 + 不可判 = 0 条 + 「臂里已连通」标记逐条等于 ISS-433 真相页**%s"
                % ("" if not bad else " ⇒ ❌ " + "; ".join(bad[:6]))))

    # ---------- T4 无据不盖章 ----------
    bad = []
    if landing is not None:
        for gd in landing.get("governing_decisions") or []:
            key = gd.get("key") or ""
            phrase = gd.get("must_contain") or ""
            if not key:
                bad.append("governing_decisions 有条缺 key")
                continue
            blob = frag_blob(key)
            if not blob:
                bad.append("裁决 %s 在盘上找不到" % key)
            elif phrase not in blob:
                bad.append("裁决 %s 的原文不含 %r" % (key, phrase))
    out.append(("T4", not bad,
                "★**4 条老板裁决原文逐条在盘上核得到** (★无据不盖章★)%s"
                % ("" if not bad else " ⇒ ❌ " + "; ".join(bad[:6]))))

    # ---------- T5 遗留清单一致 ----------
    bad = []
    if landing is None or legacy is None:
        bad.append("落地文件或遗留清单不在盘上")
    else:
        lset = sorted((r["idx"], r["net"]) for r in landing.get("rows") or [] if r.get("legacy"))
        gset = sorted((r.get("idx"), r.get("net")) for r in legacy.get("rows") or [])
        if lset != gset:
            bad.append("遗留清单行集 ≠ 落地层 legacy 行集 (差 %d 条)" % len(set(lset) ^ set(gset)))
        for r in legacy.get("rows") or []:
            if not (r.get("fw_impact") or "").strip():
                bad.append("遗留清单 #%s %s 没有固件侧后果" % (r.get("idx"), r.get("net")))
            if r.get("c4_disposition") != "接受不布通·进遗留清单":
                bad.append("遗留清单 #%s %s 的处置不是「接受不布通·进遗留清单」" % (r.get("idx"), r.get("net")))
        if legacy.get("count") != len(legacy.get("rows") or []):
            bad.append("遗留清单 count 字段与行数不符")
    out.append(("T5", not bad,
                "★**遗留清单 == 落地层的 legacy 行集 (★每条带固件侧后果·不许默默带过★)**%s"
                % ("" if not bad else " ⇒ ❌ " + "; ".join(bad[:6]))))

    return out


def read_hook_status(ledger_rel=GATE_REL, ledger_path=None):
    """★挂链状态由台账登记 ⇒ (status, note) ★★status=None ⇒ 未登记/读不到 ⇒ fail-closed★★"""
    lp = ledger_path or p(HOOK_LEDGER_REL)
    if not os.path.exists(lp):
        return None, ("★挂链状态登记册不存在: %s ⇒ fail-closed" % HOOK_LEDGER_REL)
    try:
        with open(lp, encoding="utf-8") as fh:
            led = json.load(fh)
    except Exception as e:  # noqa: BLE001
        return None, "★挂链状态登记册解析失败: %s ⇒ fail-closed" % e
    reg = led.get("hook_status_registry") or {}
    ent = reg.get(ledger_rel)
    if not isinstance(ent, dict) or not str(ent.get("hook_status") or "").strip():
        return None, ("★本闸未在登记册 hook_status_registry 里登记 ⇒ 无法自证挂链状态 ⇒ fail-closed")
    return str(ent.get("hook_status")).strip(), "登记册 hook_status=%s" % ent.get("hook_status")


def hook_consistency(gate_check_text, ledger_rel=GATE_REL, ledger_path=None):
    """★挂链状态 vs 实际命中 ⇒ (ok, 说明) ★★照 chain.self.hook_status 范式★★"""
    n = (gate_check_text or "").count("check_c4_disposition_landing")
    status, note = read_hook_status(ledger_rel, ledger_path)
    if status is None:
        return False, note
    if status == HOOK_PENDING:
        ok = (n == 0)
        return ok, ("零挂链: 登记册状态=「待 main 挂链」⇒ 期望 gate_check.py 命中 0 次 ★实 %d 次★%s"
                    % (n, " ✔" if ok else " ❌"))
    if status == HOOK_HOOKED:
        ok = (n >= 1)
        return ok, ("已挂链: 登记册状态=「已挂链」⇒ 期望 gate_check.py 命中 ≥1 次 ★实 %d 次★%s"
                    % (n, " ✔" if ok else " ❌"))
    return False, "★登记册 hook_status=%r 非法 (★合法值只有「待 main 挂链」/「已挂链」★)" % status


def run_boundary():
    """★**T6 边界自证** (★板三证跑前跑后逐字未动 + 三张真源表未变 + 挂链状态与台账登记一致★)"""
    fp1 = board_fp()
    t1 = dict((rel, md5(rel)) for rel in TABLES_REL)
    gcp = p("state/gate_check.py")
    gtxt = ""
    if os.path.exists(gcp):
        with open(gcp, encoding="utf-8") as fh:
            gtxt = fh.read()
    hook = gtxt.count("check_c4_disposition_landing")
    hook_ok, hook_msg = hook_consistency(gtxt)
    fp2 = board_fp()
    t2 = dict((rel, md5(rel)) for rel in TABLES_REL)
    ok = (fp1 == fp2) and (t1 == t2) and hook_ok
    return ("T6", ok,
            "★**边界自证** — 板三证跑前跑后逐字未动 (md5 %s / %s B / mtime %s) · 三张真源表 md5 未变 · "
            "挂链状态与台账登记一致 (gate_check.py 命中 %d 次 · %s) · 沙盒只落项目盘"
            % (fp2["md5"], fp2["size"], fp2["mtime_ns"], hook, hook_msg))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--selftest" in argv:
        return selftest()

    board_before = board_fp()
    table = load_json(TABLE_REL)["table"]
    landing = load_json(LANDING_REL) if os.path.exists(p(LANDING_REL)) else None
    legacy = load_json(LEGACY_REL) if os.path.exists(p(LEGACY_REL)) else None
    src = G.load_sources()
    computed, probs, _ = G.build_table(src, None)
    if probs:
        print("★[现算层自检不过] %d 条 ⇒ 漂移检测的基线不可信 ⇒ 判红" % len(probs))
        for x in probs[:5]:
            print("   -", x)
        return 1

    out = run_checks(table=table, landing=landing, legacy=legacy, computed=computed)
    out.append(run_boundary())

    print("=" * 78)
    print("  C4 45 行 `c4_disposition` 落地层闸 (★2026-12-03 · 新建·零挂链·main 决定挂不挂★)")
    print("=" * 78)
    for name, ok, msg in out:
        print("  %s %-4s %s" % ("✅" if ok else "❌", name, msg))
    fails = [n for n, ok, _ in out if not ok]
    print("-" * 78)
    board_after = board_fp()
    if board_after != board_before:
        print("❌ 板指纹变了 ⇒ 违反零写板")
        return 1
    if fails:
        print("❌ 不通过 %d 项: %s" % (len(fails), ", ".join(fails)))
        return 1
    print("判据结果: %d/%d 通过, rc=0" % (len(out), len(out)))
    print("★**零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发 · 未代老板拍板** ★")
    return 0


# ═══════════════════════════════════════════════════════════════════════════
# 反向用例 (★每条都必须真能把它打红★)
# ═══════════════════════════════════════════════════════════════════════════
def selftest():
    print("=" * 78)
    print("  check_c4_disposition_landing.py · --selftest (★反向用例★)")
    print("=" * 78)
    fails = []

    def check(name, cond, detail=""):
        print("  %s %s — %s" % ("✅" if cond else "❌", name, detail))
        if not cond:
            fails.append(name)

    sb = os.path.join(PROJ, "tmp", "c4_landing_sbx")
    if os.path.isdir(sb):
        shutil.rmtree(sb)
    os.makedirs(sb, exist_ok=True)

    table = load_json(TABLE_REL)["table"]
    landing = load_json(LANDING_REL)
    legacy = load_json(LEGACY_REL)
    src = G.load_sources()
    computed, probs, _ = G.build_table(src, None)

    def red(inj):
        """注入篡改 ⇒ 必须打红 (★用同一段判据逻辑★)"""
        t = json.loads(json.dumps(table))
        l = json.loads(json.dumps(landing))
        g = json.loads(json.dumps(legacy))
        c = json.loads(json.dumps(computed))
        inj(t, l, g, c)
        return run_checks(table=t, landing=l, legacy=g, computed=c)

    base = run_checks(table=table, landing=landing, legacy=legacy, computed=computed)
    check("(0) 真盘基线 ⇒ 全绿", all(ok for _, ok, _ in base),
          "红项 %s" % [n for n, ok, _ in base if not ok])

    r = red(lambda t, l, g, c: t[0].__setitem__("c4_disposition", "★手改的词★"))
    check("(1) 手改表里的处置 ⇒ T1 必须红", not [ok for n, ok, _ in r if n == "T1"][0],
          [m for n, ok, m in r if n == "T1"][0][:110])

    r = red(lambda t, l, g, c: l["rows"][3].__setitem__("c4_disposition", "★落地层被手改★"))
    check("(2) 手改落地层 ⇒ T1 必须红", not [ok for n, ok, _ in r if n == "T1"][0],
          [m for n, ok, m in r if n == "T1"][0][:110])

    r = red(lambda t, l, g, c: l["rows"][2].__setitem__("bucket_c4_computed", "★假的现算层★"))
    check("(3) 落地层的现算层被改 ⇒ T2 必须红 (★漂移★)", not [ok for n, ok, _ in r if n == "T2"][0],
          [m for n, ok, m in r if n == "T2"][0][:110])

    r = red(lambda t, l, g, c: l["rows"][0].__setitem__("c4_disposition", "★自造词★"))
    check("(4) 处置写成自造词 ⇒ T3 必须红", not [ok for n, ok, _ in r if n == "T3"][0],
          [m for n, ok, m in r if n == "T3"][0][:110])

    r = red(lambda t, l, g, c: [x.__setitem__("fw_impact", "") for x in l["rows"]
                                if x["bucket_c4"] == "不可布"][:1])
    check("(5) 不可布行没有固件后果 ⇒ T3 必须红 (★R2★)", not [ok for n, ok, _ in r if n == "T3"][0],
          [m for n, ok, m in r if n == "T3"][0][:110])

    r = red(lambda t, l, g, c: l["governing_decisions"][0].__setitem__("must_contain", "★盘上没有的字★"))
    check("(6) 裁决字串改成盘上核不到的 ⇒ T4 必须红", not [ok for n, ok, _ in r if n == "T4"][0],
          [m for n, ok, m in r if n == "T4"][0][:110])

    r = red(lambda t, l, g, c: g["rows"].pop(0))
    check("(7) 遗留清单少一条 ⇒ T5 必须红", not [ok for n, ok, _ in r if n == "T5"][0],
          [m for n, ok, m in r if n == "T5"][0][:110])

    r = red(lambda t, l, g, c: g["rows"][0].__setitem__("fw_impact", ""))
    check("(8) 遗留清单某条没有后果 ⇒ T5 必须红", not [ok for n, ok, _ in r if n == "T5"][0],
          [m for n, ok, m in r if n == "T5"][0][:110])

    r = run_checks(table=table, landing=None, legacy=legacy, computed=computed)
    check("(9) 落地文件不在盘上 ⇒ T1/T3 必须红 (★老板已拍 ⇒ 必须有落地层★)",
          not [ok for n, ok, _ in r if n == "T1"][0] and not [ok for n, ok, _ in r if n == "T3"][0],
          "T1/T3 红项数 %d" % len([1 for n, ok, _ in r if not ok]))

    r = red(lambda t, l, g, c: [x.__setitem__("arm_routable_conflict", False) for x in l["rows"]
                                if x.get("arm_routable_conflict")][:1])
    check("(10) 手改「臂里已连通」标记 ⇒ T3 必须红 (★标记必须逐条等于 ISS-433 真相页★)",
          not [ok for n, ok, _ in r if n == "T3"][0],
          [m for n, ok, m in r if n == "T3"][0][:110])

    # ── (11)~(15) 挂链状态一致性 (★ISS-446 2026-12-03 新增·照 chain.self.hook_status 范式★)
    sbx = os.path.join(PROJ, "tmp", "c4_landing_sbx")
    os.makedirs(sbx, exist_ok=True)
    hl = os.path.join(sbx, "hook_ledger.json")

    def _ledger(status):
        d = {"hook_status_registry": {GATE_REL: {"hook_status": status}}}
        with open(hl, "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False)

    _ledger(HOOK_PENDING)
    ok11, msg11 = hook_consistency("irrelevant", ledger_path=hl)
    check("(11) 登记「待 main 挂链」+ 链上无本闸 ⇒ 必须绿", ok11, msg11[:110])
    ok12, msg12 = hook_consistency("check_c4_disposition_landing", ledger_path=hl)
    check("(12) 登记「待 main 挂链」+ 链上已有本闸 ⇒ 必须红 (★挂上去自己红★)", not ok12, msg12[:110])
    _ledger(HOOK_HOOKED)
    ok13, msg13 = hook_consistency("check_c4_disposition_landing", ledger_path=hl)
    check("(13) 登记「已挂链」+ 链上确有本闸 ⇒ 必须绿 (★挂了不红★)", ok13, msg13[:110])
    ok14, msg14 = hook_consistency("", ledger_path=hl)
    check("(14) 登记「已挂链」+ 链上被偷删 ⇒ 必须红 (★偷删挂链当场红★)", not ok14, msg14[:110])
    with open(hl, "w", encoding="utf-8") as fh:
        fh.write("{ broken json")
    ok15, msg15 = hook_consistency("", ledger_path=hl)
    check("(15) 登记册写坏 ⇒ 必须 fail-closed 判红 (★读不到 ≠ 算过★)", not ok15, msg15[:110])
    os.remove(hl)

    shutil.rmtree(sb, ignore_errors=True)
    print("-" * 78)
    if fails:
        print("❌ selftest 失败 %d 项: %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
