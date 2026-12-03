#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_0040_main_iss447_verify_fields.py
=================================================================================================
干什么 (★2026-12-04 00:4x·★自曝修★):
  ★**ISS-447 签收时把 status 置成 `verified`, 但没带 `verify_by` / `verify_date` / `verify_result`**
  ⇒ ★**`state/issue_check.py` 当场判违规: 「verified 但没有 verify_date (闭环时间不可查)」⇒ 违规 24 → 25** ★
  ⇒ ★**★同族第 2 次 (★第 1 次 = 12-04 00:0x 那 4 条 closed 缺 verify 字段★) ⇒ 落表器必须一次带齐** ★

  ★**修法**: ★**只给 ISS-447 补三个字段** (★verify_by=main·★owner=hw-lead ⇒ 不是自验★·verify_date=今天·verify_result=pass★)
  ⇒ ★**不动 status / fix_ref / note_addendum / 任何别的 issue / 板 / 表** ★

★★**硬边界 (fail-closed·逐条机器自证)★★ ★
  ① 零写板 (板三证跑前跑后逐字) ② R18 守卫 (60 秒内被改过 ⇒ 停手) ③ 只动 ISS-447 的三个 verify 字段
  ④ 其余 439 条逐条语义未变 ⑤ 原子写 + 写后回读自证
"""
from __future__ import annotations

import copy
import hashlib
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

ISSUE_LOG = os.path.join("state", "issue_log.yaml")
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    import yaml
    print("=" * 90)
    print("★ main 自曝修 · ISS-447 签收时漏带 verify_by/verify_date/verify_result ⇒ C4 判违规 (24→25)")
    print("=" * 90)
    fp_before = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    print("[0] 板三证 (前) = md5 " + fp_before[0] + " · size " + str(fp_before[1]))

    age = time.time() - os.stat(ISSUE_LOG).st_mtime
    if age < 60:
        raise SystemExit("★R18 守卫命中: issue_log.yaml " + str(int(age)) + " 秒前被改过 ⇒ 停手")
    print("[1] R18 守卫通过 (issue_log " + str(int(age)) + " 秒前未被改)")

    STAMP = time.strftime("%Y%m%d_%H%M%S") + "_" + str(os.getpid())
    shutil.copy2(ISSUE_LOG, ISSUE_LOG + ".bak_" + STAMP + "_main_iss447_verify_fields")
    print("[2] 备份 issue_log.yaml")

    il = yaml.safe_load(open(ISSUE_LOG, encoding="utf-8"))
    items = il["issues"]
    orig = copy.deepcopy(items)
    md5_snapshot = md5(ISSUE_LOG)   # ★CAS 基准 (★写盘前再对一次·★防并发写者覆盖★)
    it = next((x for x in items if x.get("id") == "ISS-447"), None)
    if it is None:
        raise SystemExit("★台账里找不到 ISS-447 ⇒ 中止")
    if it.get("status") != "verified":
        raise SystemExit("★ISS-447 现在不是 verified ⇒ 中止")
    if it.get("owner") == "main":
        raise SystemExit("★owner 是 main ⇒ verify_by 不能是 main (验证分离) ⇒ 中止")
    # ★**幂等判据 = 三个字段【都】在才算落过** (★只判 verify_by ⇒ 缺另两个时会被误跳·★我自己踩过★) ★
    if it.get("verify_by") and it.get("verify_date") and it.get("verify_result"):
        print("★verify 三字段齐全 ⇒ 幂等跳过 (不重复写)")
        return 0
    missing = [k for k in ("verify_by", "verify_date", "verify_result") if not it.get(k)]
    print("[3] 缺的 verify 字段 = " + str(missing) + " ⇒ 补齐 (★只补缺的·不动已存在的★)")
    it["verify_by"] = "main"
    it["verify_date"] = time.strftime("%Y-%m-%d")
    it["verify_result"] = "pass"

    out = yaml.safe_dump(il, allow_unicode=True, sort_keys=False, width=100000)
    chk = yaml.safe_load(out)
    new = chk["issues"]
    if len(new) != len(orig):
        raise SystemExit("★条数变了 ⇒ 中止")
    changed = []
    for o_, n_ in zip(orig, new):
        if o_ != n_:
            changed.append(o_.get("id"))
            diff = {k for k in set(list(o_.keys()) + list(n_.keys())) if o_.get(k) != n_.get(k)}
            if not diff <= {"verify_by", "verify_date", "verify_result"}:
                raise SystemExit("★" + str(o_.get("id")) + " 多了不该改的字段 " + str(diff) + " ⇒ 中止")
    if changed != ["ISS-447"]:
        raise SystemExit("★变的条目集合不符: " + str(changed) + " ⇒ 中止")
    print("[4] 自证: 只有 ISS-447 变了 (且只动三个 verify 字段·其余 439 条逐条未变)")

    tmp = ISSUE_LOG + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(out)
    # ★**CAS: 写盘前一刻再对一次 md5 (★有别的主动写者 ⇒ 拒绝覆盖·★L-79 同族★)** ★
    if md5(ISSUE_LOG) != md5_snapshot:
        raise SystemExit("★CAS 失败 (issue_log 在本趟中途被别处改过) ⇒ 拒绝写 ⇒ 请重跑")
    os.replace(tmp, ISSUE_LOG)
    print("[5] 原子落盘 (tmp + os.replace·★CAS 通过★)")

    rb = yaml.safe_load(open(ISSUE_LOG, encoding="utf-8"))
    g = next(x for x in rb["issues"] if x.get("id") == "ISS-447")
    if g.get("verify_by") != "main" or not g.get("verify_date") or g.get("verify_result") != "pass":
        raise SystemExit("★写后回读不符 ⇒ 中止")
    print("[6] 写后回读自证全过")

    fp_after = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    if fp_after != fp_before:
        raise SystemExit("★板三证变了 ⇒ 中止")
    print("[7] 板三证逐字未变 (" + fp_after[0] + ")")

    import subprocess
    import re as _re
    p = subprocess.run("python3 state/issue_check.py", shell=True, capture_output=True, text=True, cwd=ROOT)
    tail = [x for x in p.stdout.strip().splitlines() if x.strip()]
    viol = [x for x in tail if "违规" in x]
    print("[8] issue_check.py rc=" + str(p.returncode) + " · " + (viol[-1].strip() if viol else "?"))
    for ln in tail:
        if "ISS-447" in ln:
            print("      " + ln.strip()[:120])
    p = subprocess.run("python3 state/merge.py", shell=True, capture_output=True, text=True, cwd=ROOT)
    print("[9] merge.py rc=" + str(p.returncode))
    if p.returncode != 0:
        raise SystemExit("★merge 红 ⇒ 复盘")
    p = subprocess.run("python3 state/gate_check.py", shell=True, capture_output=True, text=True, cwd=ROOT)
    m = _re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", p.stdout)
    print("[10] gate_check.py rc=" + str(p.returncode) + " " + (m.group(0) if m else ""))
    if p.returncode != 0:
        raise SystemExit("★gate_check 红 ⇒ 复盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
