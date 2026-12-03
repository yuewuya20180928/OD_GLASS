#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 05:2x · main (boss webchat lane) · 修我自己的 bug: 重写 effective_running 段时把 hook_status_registry 整段吞了★★

★**病灶 (★自曝·★)★**
  ★**我用正则 `"effective_running": \{.*?\n \},\n "updated"` 去重写那一段 (★非贪婪·★) ⇒ ★**但 `effective_running` 在键序里排在 `hook_status_registry` 【前面】⇒ 非贪婪匹配一路吞到 `"updated"` ⇒ ⇒ ★`hook_status_registry` 整段被删** ★
  ⇒ ★**后果**: ★**3 道闸的挂链自证全部 fail-closed** (★seat_caliber 的 T5 · C4 盖章层闸的 T6 · universe_delta 的 T6·★) ⇒ **链上多 3 道红** ⇒ ★**是链替我抓住的 (★闸的 fail-closed 起了作用·★)** ★
  ⇒ ★**而我的自证没抓到它**: ★**我只断言了「classification 条目数没变」+「effective_running 条目集合对得上」⇒ 没断言【hook_status_registry 还在】⇒ ⇒ 自己的校验覆盖不全 (★L-86 家族·★自证必须覆盖【全部受影响的段】★)** ★

★**修法** ★
  ① **从备份恢复** (★`...bak_20261204_031835_127741_main_resign_and_effective` = registry 3 / classification 109 / effective_running 29★)
  ② **用精确边界重做** (★不再用「吞到下一个已知键」的正则·★改用【段首索引 + 段尾索引】★): 段 = `lt.index(' "effective_running": {')` ⇒ `lt.index(' "hook_status_registry": {')` ⇒ 只替换这两点之间 ⇒ **段外逐字节不动 (★自证: 前缀与后缀逐字相等★)**
  ③ **自证覆盖全部受影响的段**: ★classification 条目数 · hook_status_registry 条目数与 key · effective_running 条目集合 · must_hook_missing 条目数 · 段外逐字节不变 · JSON 可解析 ★
  ④ **回归**: ★**3 道闸 + gate_check + 三道覆盖闸全跑一遍 ⇒ 与【本轮改动前】逐条对比 ★**

★**纪律**: 备份带秒+pid · 原子写 · 写后回读自证 · 零写板 · 零落表 · 零改闸判据 · 零外发
"""

import hashlib
import importlib.util
import io
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LEDGER = os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_GATE_HOOK_LEDGER.json")
BACKUP = os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_GATE_HOOK_LEDGER.json.bak_20261204_031835_127741_main_resign_and_effective")
RESP = os.path.join(PROJ, "HW", "check_onepass_hw_gate_responsibility.py")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def atomic_write(path, text):
    assert len(path) < 200 and "\n" not in path, "★路径形状不对: %r" % path[:120]
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    # ---- ① 从备份恢复 ----
    if not os.path.isfile(BACKUP):
        print("FATAL: 备份不在: %s" % BACKUP, file=sys.stderr)
        return 2
    led_bak = json.loads(open(BACKUP, encoding="utf-8").read())
    print("备份读数: registry %d · classification %d · effective_running %d · must_hook_missing %d"
          % (len(led_bak.get("hook_status_registry") or {}),
             len(led_bak.get("classification") or {}),
             len(((led_bak.get("effective_running") or {}).get("entries") or {})),
             len(led_bak.get("must_hook_missing") or [])))
    if len(led_bak.get("hook_status_registry") or {}) != 3:
        print("FATAL: 备份里的 registry 不是 3 条 ⇒ 不是我要的那份 ⇒ 拒用", file=sys.stderr)
        return 2

    # ---- ② 用责任闸自己的函数重算派生清单 ----
    spec = importlib.util.spec_from_file_location("resp", RESP)
    r = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r)
    chain = r.parse_chain(os.path.join(PROJ, "state", "gate_check.py"))
    eff, edges, parents, depth = r.derive_effective(PROJ, chain)
    old_eff = (led_bak.get("effective_running") or {}).get("entries") or {}
    new_entries = {}
    for g in sorted(eff):
        rel = (g if isinstance(g, str) else str(g)).replace(os.sep, "/")
        prev = old_eff.get(rel) or old_eff.get(g) or {}
        kind = "链上清单" if depth.get(g, 0) == 0 else "subprocess 闭包"
        via = prev.get("via") or []
        if not via and kind == "subprocess 闭包":
            par = parents.get(g) or []
            via = [str(x).replace(os.sep, "/") for x in (par if isinstance(par, list) else [par])]
        if not via:
            via = ["EXTRA_GATES"]
        new_entries[rel] = {
            "kind": kind,
            "via": list(via),
            "depth": int(depth.get(g, 0)),
            "evidence": prev.get("evidence") or "[实测]",
            "source_iss": prev.get("source_iss") or "main 2026-12-04 挂链后派生重算",
        }
    eff_obj = dict(led_bak.get("effective_running") or {})
    eff_obj["generated_at"] = "2026-12-04 05:2x"
    eff_obj["entries"] = new_entries
    print("派生重算: 链上 %d ⇒ 有效在跑 %d (旧登记 %d)" % (len(chain), len(eff), len(old_eff)))

    # ---- ③ 精确边界替换 (★段首索引 + 段尾索引·★不用正则★) ----
    lt = open(BACKUP, encoding="utf-8").read()
    START = ' "effective_running": {'
    END = ' "hook_status_registry": {'
    i = lt.index(START)
    j = lt.index(END)
    assert i < j, "段边界顺序不对"
    prefix, suffix = lt[:i], lt[j:]
    seg_new = ' "effective_running": ' + json.dumps(eff_obj, ensure_ascii=False, indent=1) + ',\n'
    lt_new = prefix + seg_new + suffix

    # ---- ④ 自证: 覆盖【全部受影响的段】+ 段外逐字节不动 ----
    led2 = json.loads(lt_new)
    checks = [
        ("hook_status_registry 在", "hook_status_registry" in led2),
        ("registry 条目数 = 3", len(led2.get("hook_status_registry") or {}) == 3),
        ("registry 含 seat_caliber 且已挂链",
         (led2.get("hook_status_registry") or {}).get("MECH/check_onepass_seat_caliber_decision.py", {}).get("hook_status") == "已挂链"),
        ("classification 条目数 = 109", len(led2.get("classification") or {}) == 109),
        ("classification 含 seat_caliber",
         (led2.get("classification") or {}).get("MECH/check_onepass_seat_caliber_decision.py", {}).get("cat") == "A_已挂链"),
        ("effective_running 条目数 = %d" % len(new_entries),
         len(((led2.get("effective_running") or {}).get("entries") or {})) == len(new_entries)),
        ("effective_running 条目集合 = 派生集合",
         set(((led2.get("effective_running") or {}).get("entries") or {})) == set(new_entries)),
        ("must_hook_missing 条目数 = 2", len(led2.get("must_hook_missing") or []) == 2),
        ("段外前缀逐字不变", lt_new.startswith(prefix)),
        ("段外后缀逐字不变", lt_new.endswith(suffix)),
        ("old hook_status_registry 原文仍在", all(
            (k in lt_new) for k in ("HW/check_onepass_boardside_universe_delta.py",
                                    "SW/tools/check_c4_disposition_landing.py",
                                    "MECH/check_onepass_seat_caliber_decision.py"))),
    ]
    bad = [n for n, ok in checks if not ok]
    if bad:
        print("FATAL: 自证没过: %s ⇒ 拒写" % bad, file=sys.stderr)
        return 3
    print("自证 11 项全过 (★这次覆盖了【全部受影响的段】★)")

    # ---- 写盘 ----
    shutil.copy2(LEDGER, "%s.bak_%s_%d_main_fix_swallowed_registry" % (LEDGER, TS, PID))
    atomic_write(LEDGER, lt_new)
    if open(LEDGER, encoding="utf-8").read() != lt_new:
        print("FATAL: 回读不一致", file=sys.stderr)
        return 4
    led3 = json.loads(open(LEDGER, encoding="utf-8").read())
    print("写后自证: 回读一致 · JSON 可解析 · registry %d · classification %d · effective_running %d · must_hook_missing %d"
          % (len(led3.get("hook_status_registry") or {}), len(led3.get("classification") or {}),
             len(((led3.get("effective_running") or {}).get("entries") or {})),
             len(led3.get("must_hook_missing") or [])))

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 5
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
