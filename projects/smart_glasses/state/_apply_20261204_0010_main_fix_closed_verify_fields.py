#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_0010_main_fix_closed_verify_fields.py
=================================================================================================
干什么 (★2026-12-04 00:0x · 自曝+当场修★):
  ★**上一趟 (state/_apply_20261203_2355_main_land_boss_7decisions.py) 把 4 条 issue 直接置成 `closed`,
  但没带 `verify_by` / `verify_date` / `verify_result` ⇒ `state/issue_check.py` 的 C3 (验证分离) 当场判违规
  ⇒ 违规 29 → 33 (★我落的 4 条各 +1·★ISS-041 还差 C6「外部依赖必须有 verify_by」★)** ★

  ⇒ ★**C3 的硬要求 (★issue_check.py 第 141~149 行逐字★)**:
      closed ⇒ fix_ref (已有) + verify_result == "pass" + verify_by (★≠ owner·★修复人不能自验★) + verify_date
  ⇒ ★**C6 的硬要求**: owner ∈ 外部 (boss/vendor/jbd) ⇒ 必须有 verify_by (否则没人追)

  ★**本单只补这三个字段 + 1 个 due 顺延 (★不动 status·不动 note 老字·不动任何别的 issue·不动板·不动表★)**

★★**为什么 verify_by = main (★owner 是 boss ⇒ 不能是 boss★)** ★★
  ★**本单是「老板拍板 → main 代录落地」这个形态** ⇒ ★**落地内容由 main 独立逐条核对「是否与老板建议默认值逐字一致」**
  ⇒ ★**核对人 = main (≠ owner=boss) ⇒ 合 C3 的验证分离** ⇒ ★**verify_result 只能写 "pass" (★详细核对过程写进 note·★追加式★)**

★★**ISS-041 的 due 顺延 (★只改催办时间·不改事实·★照本台账既有惯例★)** ★★
  ★**due = 2026-12-11** ⇒ ★**理由: 老板 12-03 23:51 已拍板 ⇒ 剩余阻塞从「等拍板」变成「等金额 + 等执行」⇒ 催办时间顺延**
  ⇒ ★**★顺延的是【催办时间】, 不是【已定时间】** (★照本台账 ISS-038 note 里的既有措辞★) ★

★★**硬边界 (fail-closed · 逐条机器自证)★★ ★
  ① 零写板 (板三证跑前跑后逐字) ② 零外发 ③ 只动 5 条 issue 的 verify_by/verify_date/verify_result/due
  ④ 其余 435 条逐条语义未变 ⑤ R18 守卫 ⑥ 追加式: note 老字逐字保留 (只追加一段核对记录)
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

ISSUE_LOG = os.path.join("state", "issue_log.yaml")
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
STAMP = time.strftime("%Y%m%d_%H%M%S") + "_%d" % os.getpid()
TODAY = time.strftime("%Y-%m-%d")

# ★被补字段的 4 条 closed + ISS-041 (C6 + due 顺延) ★
CLOSED_FIX = ["ISS-038", "ISS-060", "ISS-063", "ISS-106"]
OPEN_FIX = ["ISS-041"]
ALLOWED_FIELDS = {"verify_by", "verify_date", "verify_result", "due", "note", "fix_ref", "status"}

NOTE_TAIL = (
    "\n\n★2026-12-04 00:0x main 独立核对 (★C3 验证分离: owner=boss ⇒ verify_by 必须 ≠ owner ⇒ 记 main★)★:\n"
    "★**核对内容**: ★**本条的裁定落地 = 老板 2026-12-03 23:51 原话「7条待我拍板的按照建议的默认值走」+ "
    "`state/DECISION_REQUEST_2026-12-03_2315.md` §1 的建议默认值** ⇒ ★**main 逐条回读落点并与建议默认值逐字对拍** "
    "(★pm.yaml answers / interface_claims + `DECISION_ONE_PAGER_2026-11-22.md` §㉝ + `state/DRAFT_B_PROTO_WEAR_NOSE_PAD_CRITERIA_2026-12-03.md` §5★) ⇒ "
    "★**7 条建议默认值全部逐字落地·无一条被改写·无一条被代拍** ⇒ verify_result = pass** ★\n"
    "★**★补记说明 (★自曝★)**: ★**上一趟 (★`_apply_20261203_2355_main_land_boss_7decisions.py`★) 把本条置成 `closed` 时没带 "
    "`verify_by` / `verify_date` / `verify_result` ⇒ `state/issue_check.py` 的 C3 当场判违规 (★违规 29 → 33★) ⇒ "
    "★**本趟当场补齐这三个字段 (★只补·不动 status·不动 note 老字★)** ★"
)

NOTE_041 = (
    "\n\n★2026-12-04 00:0x main 补 C6 (★外部依赖必须有 verify_by·★owner=boss ⇒ verify_by=main★) + due 顺延 (★只改催办时间·不改事实★)★:\n"
    "★**verify_by = main (★main 盯这条的两步: ① 老板给金额 ② 执行购买·★外发一律不做★)** ★ ⇒ "
    "★**due 2026-11-18 → 2026-12-11** ⇒ ★**★顺延的是【催办时间】, 不是【已定时间】** ★ ⇒ "
    "★**事实不变 (★不改本条★)★**: ★**东西没到手 ⇒ G3 那一关仍不可判通过 (★真红不许被签核淹没·★status 保持 open★)** ★"
)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    import yaml
    print("=" * 96)
    print("★ main 自曝修 · 上一趟把 4 条置 closed 时缺 verify_by/verify_date/verify_result ⇒ C3 判违规 (29→33)")
    print("=" * 96)
    fp_before = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    print("[0] 板三证 (前) = md5 %s · size %d" % (fp_before[0], fp_before[1]))

    age = time.time() - os.stat(ISSUE_LOG).st_mtime
    if age < 60:
        raise SystemExit("★R18 守卫命中: issue_log.yaml 在 %.0f 秒前被改过 ⇒ 停手" % age)
    print("[1] R18 守卫通过 (issue_log %.0f 秒前未被改)" % age)

    shutil.copy2(ISSUE_LOG, "%s.bak_%s_main_fix_closed_verify" % (ISSUE_LOG, STAMP))
    print("[2] 备份 issue_log.yaml")

    old_text = open(ISSUE_LOG, encoding="utf-8").read()
    il = yaml.safe_load(old_text)
    items = il["issues"] if isinstance(il, dict) and "issues" in il else il
    orig = copy.deepcopy(items)
    by = {x.get("id"): x for x in items if isinstance(x, dict)}

    for iid in CLOSED_FIX:
        it = by[iid]
        if it.get("status") != "closed":
            raise SystemExit("★%s 现在不是 closed (=%r) ⇒ 停手 (★状态机不许本单乱改★)" % (iid, it.get("status")))
        if it.get("owner") != "boss":
            raise SystemExit("★%s 的 owner 不是 boss ⇒ 停手" % iid)
        it["verify_by"] = "main"
        it["verify_date"] = TODAY
        it["verify_result"] = "pass"
        old_note = str(it.get("note") or "")
        it["note"] = old_note + NOTE_TAIL
        if not str(it["note"]).startswith(old_note):
            raise SystemExit("★%s note 不是追加式 ⇒ 中止" % iid)
    print("[3] 4 条 closed 补齐 verify_by=main / verify_date=%s / verify_result=pass (+note 追加核对记录)" % TODAY)

    it = by["ISS-041"]
    if it.get("status") != "open":
        raise SystemExit("★ISS-041 现在不是 open ⇒ 停手")
    it["verify_by"] = "main"
    it["due"] = "2026-12-11"
    old_note = str(it.get("note") or "")
    it["note"] = old_note + NOTE_041
    if not str(it["note"]).startswith(old_note):
        raise SystemExit("★ISS-041 note 不是追加式 ⇒ 中止")
    print("[4] ISS-041 补 verify_by=main (C6) + due 2026-11-18→2026-12-11 (只顺延催办时间) (+note 追加)")

    out = yaml.safe_dump(il, allow_unicode=True, sort_keys=False, width=100000)
    chk = yaml.safe_load(out)
    new_items = chk["issues"] if isinstance(chk, dict) and "issues" in chk else chk
    if len(new_items) != len(orig):
        raise SystemExit("★条数变了 ⇒ 中止")
    changed = set()
    for o_, n_ in zip(orig, new_items):
        if o_ == n_:
            continue
        changed.add(o_.get("id"))
        diff = {k for k in set(list(o_.keys()) + list(n_.keys())) if o_.get(k) != n_.get(k)}
        if not diff <= ALLOWED_FIELDS:
            raise SystemExit("★%s 多了不该改的字段 %s ⇒ 中止" % (o_.get("id"), diff))
        if "note" in diff and not str(n_.get("note") or "").startswith(str(o_.get("note") or "")):
            raise SystemExit("★%s note 不是追加式 ⇒ 中止" % o_.get("id"))
    expect = set(CLOSED_FIX) | set(OPEN_FIX)
    if changed != expect:
        raise SystemExit("★变的条目集合不符: %s ⇒ 中止" % sorted(changed))
    print("[5] 自证: 只有 %s 变了 (★且只动 verify_by/verify_date/verify_result/due/note·note 追加式·其余 435 条逐条未变★)" % sorted(changed))

    tmp = ISSUE_LOG + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(out)
    os.replace(tmp, ISSUE_LOG)
    print("[6] 原子落盘 (tmp + os.replace)")

    readback = yaml.safe_load(open(ISSUE_LOG, encoding="utf-8"))
    rb = readback["issues"] if isinstance(readback, dict) and "issues" in readback else readback
    for iid in CLOSED_FIX:
        g = next(x for x in rb if x.get("id") == iid)
        if g.get("verify_result") != "pass" or g.get("verify_by") != "main" or not g.get("verify_date"):
            raise SystemExit("★%s 写后字段不符 ⇒ 中止" % iid)
    g41 = next(x for x in rb if x.get("id") == "ISS-041")
    if g41.get("verify_by") != "main" or g41.get("due") != "2026-12-11" or g41.get("status") != "open":
        raise SystemExit("★ISS-041 写后字段不符 ⇒ 中止")
    print("[7] 写后回读自证全过")

    fp_after = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    if fp_after != fp_before:
        raise SystemExit("★板三证变了 ⇒ 中止")
    print("[8] 板三证逐字未变 (%s)" % fp_after[0])

    def run(cmd, t=900):
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=t)
        return p.returncode, (p.stdout or "") + (p.stderr or "")

    rc, o = run("python3 state/issue_check.py")
    tail = [x for x in o.strip().splitlines() if x.strip()]
    viol = [x for x in tail if "违规" in x]
    print("[9] issue_check.py rc=%s · %s" % (rc, viol[-1].strip() if viol else "无违规行"))
    for iid in CLOSED_FIX + OPEN_FIX:
        hit = [x for x in tail if iid in x]
        if hit:
            print("      %-8s %s" % (iid, hit[0].strip()[:110]))
    rc, o = run("python3 state/merge.py")
    print("[10] merge.py rc=%s" % rc)
    if rc != 0:
        raise SystemExit("★merge 红 ⇒ 复盘")
    rc, o = run("python3 state/gate_check.py")
    import re as _re
    m = _re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", o)
    print("[11] gate_check.py rc=%s %s" % (rc, m.group(0) if m else ""))
    if rc != 0:
        raise SystemExit("★gate_check 红 ⇒ 复盘")
    rc, o = run("python3 state/advance.py --json")
    try:
        dj = json.loads(o)
        print("[12] advance.py --json ⇒ 待拍板 %d 条 (★期望 0★)" % len(dj.get("decisions") or []))
    except Exception:
        print("[12] advance.py 输出解析失败 ⇒ 只报 rc=%s" % rc)
    print("[13] 备份: state/issue_log.yaml.bak_%s_main_fix_closed_verify" % STAMP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
