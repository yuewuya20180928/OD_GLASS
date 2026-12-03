#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 01:3x · main (cron lane 5bd48f25) · ★★自曝修法: 我自己写进去的 7 个 `due` 把 YAML 裸标量解析成了 date 对象★★】★★

★**病灶** ★
  `state/fragments/pm.yaml` 里我新登记的 7 条 need 写了 `due: 2026-12-05` (★裸标量★)
  ⇒ `yaml.safe_load` 把它读成 **datetime.date 对象**
  ⇒ `state/advance.py` 的 `json.dumps({**plan, "applied": applied})` 遇到 date ⇒ **TypeError: Object of type date is not JSON serializable**
  ⇒ `state/advance.py --json` 崩 ⇒ ★**连带崩了两个闸**★:
      - `state/check_boss_decision_onepager_closure.py` (★它复刻 advance 的 decisions·advance 崩 ⇒ 它也崩★)
      - `state/gate_check.py` (★它解析 advance 的 JSON·advance 崩 ⇒ 闭环闸那格判不出 FAIL 行★)

★**修法** ★
  ★**只改我这 7 行: `due: 2026-12-05` → `due: '2026-12-05'` (★加引号 ⇒ 读成字符串★)★**
  ⇒ `advance.py` 的 `days_to()` 用的是 `dt.date.fromisoformat(str(due))` ⇒ **吃字符串** ⇒ 不改 advance.py
  ⇒ `merge.py` 的 `datetime.fromisoformat(str(due))` ⇒ 同理吃字符串

★**纪律** ★
  - ★**不碰 advance.py / 闭环闸 / gate_check / merge.py (★一个字节都不改★)·★那三处的报错是【下游受害者】不是病灶★**
  - CAS (写前 md5) · 备份带秒+pid · 原子写 · 写后回读自证 · YAML 解析自证 (★断言 7 个 due 都是 str★)
  - 板三证跑前跑后逐字比对 · 零写板 · 零落表 (三张真源表未动) · 零改闸判据
"""

import hashlib
import io
import os
import shutil
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
PM = os.path.join(PROJ, "state", "fragments", "pm.yaml")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")

TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()
OLD = "  due: 2026-12-05\n"
NEW = "  due: '2026-12-05'\n"
EXPECT_N = 7


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def atomic_write(path, text):
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))
    cas = md5(PM)
    text = open(PM, encoding="utf-8").read()

    n = text.count(OLD)
    if n != EXPECT_N:
        print("FATAL: 期望 %d 处未加引号的 due, 实读 %d 处 ⇒ 拒改" % (EXPECT_N, n), file=sys.stderr)
        return 2

    new_text = text.replace(OLD, NEW)

    # 内存校验: YAML 解析 + 7 个 due 都是 str
    try:
        parsed = yaml.safe_load(new_text)
    except Exception as e:  # noqa: BLE001
        print("FATAL: 新文本 YAML 解析失败, 未写盘: %s" % e, file=sys.stderr)
        return 3
    dups = []
    for n_ in (parsed.get("needs_from") or []):
        d = n_.get("due")
        if d is not None and not isinstance(d, str):
            dups.append((n_.get("key"), type(d).__name__))
    if dups:
        print("FATAL: 新文本里还有非字符串 due: %s ⇒ 拒写" % dups, file=sys.stderr)
        return 3
    # 老字保留自证: 除这 7 行外逐字相同
    if new_text.replace(NEW, OLD) != text:
        print("FATAL: 改的不止那 7 行 ⇒ 拒写", file=sys.stderr)
        return 3
    print("内存校验: 7 处 due 改为字符串 · 其余逐字未动 · needs_from %d 条"
          % len(parsed.get("needs_from") or []))

    if md5(PM) != cas:
        print("FATAL: CAS 失败(写前被改)", file=sys.stderr)
        return 4
    shutil.copy2(PM, "%s.bak_%s_%d_main_fix_due_quote" % (PM, TS, PID))
    atomic_write(PM, new_text)

    got = open(PM, encoding="utf-8").read()
    if got != new_text:
        print("FATAL: 回读不一致", file=sys.stderr)
        return 5
    parsed2 = yaml.safe_load(got)
    strd = [n_.get("key") for n_ in (parsed2.get("needs_from") or []) if n_.get("due")]
    print("写后自证: 回读一致 · YAML 可解析 · 带 due 的 need %d 条且全为字符串" % len(strd))

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 6
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
