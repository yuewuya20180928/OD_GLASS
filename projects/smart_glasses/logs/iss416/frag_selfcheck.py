#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★ISS-416 · sw-lead · 分片四项自检 (条数只增 / 零丢 key / 零计划外 key / 老条目逐条 md5 未变)★"""
import hashlib
import json
import os
import sys

import yaml

PROJ = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
BEFORE = os.path.join(PROJ, "tmp", "iss416", "sw_before.yaml")
AFTER = os.path.join(PROJ, "state", "fragments", "sw.yaml")

# ★本单允许新增的 key / path (★清单之外的一律算「计划外」★) ★
ALLOWED_NEW = {
    "artifacts": {
        "SW/BOARD_ONEPASS_SW_SILENT_SKIP_GUARD.md",
        "SW/tools/check_sw_silent_skip_guard.py",
        "HANDOFF/2026-11-25_sw-lead_ISS416_静默跳过兜底闸.md",
    },
    "needs_from": {"iss416_silent_skip_guard_decision"},
    "answers": {"iss416_silent_skip_guard_decision"},
    "interface_claims": {
        "iss416_silent_skip_guard_verdict",
        "iss416_silent_skip_cross_tokens",
        "iss416_silent_skip_gate1_degenerate_probe",
    },
    "needs_open_ledger": {"iss416_silent_skip_guard_ledger"},
}


def canon(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def md5s(obj):
    return hashlib.md5(canon(obj).encode("utf-8")).hexdigest()


def ident(kind, e):
    if not isinstance(e, dict):
        return None
    if kind == "artifacts":
        return e.get("path")
    return e.get("key")


b = yaml.safe_load(open(BEFORE, encoding="utf-8"))
a = yaml.safe_load(open(AFTER, encoding="utf-8"))

print("=" * 78)
print("ISS-416 · 分片四项自检 (before=%s / after=%s)" % (BEFORE, AFTER))
print("=" * 78)
ok_all = True

# ---- ① 条数只增 ----
print("★① 条数只增")
for k in sorted(set(b) | set(a)):
    bv = b.get(k)
    av = a.get(k)
    bn = len(bv) if isinstance(bv, (list, dict)) else 0
    an = len(av) if isinstance(av, (list, dict)) else 0
    if isinstance(bv, dict) and isinstance(av, dict):
        same = (bv == av)
        print("   %-18s dict %d -> %d 键  %s" % (k, bn, an, "✔" if an >= bn else "✘ 变少"))
        if an < bn:
            ok_all = False
    else:
        grew = an >= bn
        ok_all = ok_all and grew
        print("   %-18s %d -> %d  %s" % (k, bn, an, "✔" if grew else "✘ 变少"))
        if not grew:
            ok_all = False

# ---- ② 零丢 key + ③ 零计划外 key + ④ 老条目逐条 md5 未变 ----
for kind in ("artifacts", "needs_from", "answers", "interface_claims", "needs_open_ledger"):
    bl = b.get(kind) or []
    al = a.get(kind) or []
    bmap = {}
    for e in bl:
        i = ident(kind, e)
        if i:
            bmap.setdefault(i, []).append(e)
    amap = {}
    for e in al:
        i = ident(kind, e)
        if i:
            amap.setdefault(i, []).append(e)
    lost = sorted(set(bmap) - set(amap))
    added = sorted(set(amap) - set(bmap))
    allowed = ALLOWED_NEW.get(kind, set())
    unplanned = [x for x in added if x not in allowed]
    changed = []
    for i, es in bmap.items():
        if i not in amap:
            continue
        if len(es) != len(amap[i]):
            changed.append("%s (条数 %d->%d)" % (i, len(es), len(amap[i])))
            continue
        for x, y in zip(es, amap[i]):
            if md5s(x) != md5s(y):
                changed.append(i)
                break
    print("★%s" % kind)
    print("   ② 零丢 key        : %s  %s" % ("✔" if not lost else "✘", lost or "无"))
    print("   ③ 零计划外 key    : %s  %s" % ("✔" if not unplanned else "✘", unplanned or "无 (新增 %d 条: %s)" % (len(added), added)))
    print("   ④ 老条目 md5 未变 : %s  %s" % ("✔" if not changed else "✘", changed or "全部逐条相同"))
    if lost or unplanned or changed:
        ok_all = False

# ---- 顶层非列表字段 (除 status 外) 不许变 ----
print("★顶层标量字段不变")
for k in sorted(set(b) | set(a)):
    if k in ("artifacts", "needs_from", "answers", "interface_claims",
             "needs_open_ledger", "status"):
        continue
    if b.get(k) != a.get(k):
        print("   ✘ %s 变了: %r -> %r" % (k, b.get(k), a.get(k)))
        ok_all = False
    else:
        print("   ✔ %s 未变" % k)

print("-" * 78)
print("四项自检: %s" % ("全部通过 ✔" if ok_all else "★有用例不通过 ✘★"))
sys.exit(0 if ok_all else 1)
