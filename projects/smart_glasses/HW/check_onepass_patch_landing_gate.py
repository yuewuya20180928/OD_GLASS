#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-414 · hw-lead · 「板那一趟」补丁【落地闸】 —— §7.1 的 P1~P5 到底落了没有?
=================================================================================================
派活: state/dispatch_briefs/ISS-414_hw_patch_sandbox_preflight.md (项目总工 2026-11-25 06:3x)
真相页: HW/PCB/BOARD_ONEPASS_PATCH_SANDBOX_PREFLIGHT.md (★本闸的判据来源 + 沙盒预演矩阵★)
上游:   HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md §7.1 (★6 处补丁建议 P1~P6★)
        HW/check_onepass_veto_to_boardside_gap.py (★ISS-412 漏项审计闸★)

★**本闸守的是「§7.1 的补丁落地了没有」, 不是板** ⇒ ★**零写板 · 零落表 · 零改既有闸判据 ·
   零改既有页正文 · 零挂链 · 不代拍** ★

★**为什么需要它 (★本闸的命门判据★)**:
  ★ISS-412 的 §7.1 给了 6 处补丁, 但「落了没有」今天是【main 的一次性判断】⇒ 落一半没人知道 ★
  ★⇒ 本闸把「落没落」变成【机器可判】: main 落完补丁, 跑一次 ⇒ 本闸自己转绿 ★
  ★⇒ 并且: 没落 ⇒ 本闸红 + 逐条点名【哪一处还没落】★

五条判据 (★只判 §7.1 的 P1~P5, 不判别的事★):
  T1 §7.1-P1 落没落 : 覆盖度闸的 `SOURCES` 集合含 "ISS-354" 且成员数 = 12 (★现状 11★)
  T2 §7.1-P2 落没落 : 覆盖度闸的 `MARKERS` 列表含 "U_PWR_SW" 且成员数 = 27 (★现状 26★)
  T3 §7.1-P4 落没落 : 清单页 §2 逐条表里 5 条新条目在册 (★id 前缀 B34_/B35_/B36_/B37_/B38_★
                      ★各恰好 1 条 + source_iss=ISS-354★) 且 items 总数 = 38 (★现状 33★)
  T4 §7.1-P3+P5 落没落 : 作业包 §0.2③ 解析出 12 个子项 (★现状 7★) 且含 ⑧⑨⑩⑪⑫
                        + 覆盖度闸的 `WP02_BINDING` 认识这 5 个新 ordinal
                        + 覆盖度闸的 `WP02_ORDINALS` 已扩到 ⑫ (★不然它自己解析不出 12★)
  T5 零挂链 + 板三证 + outbox 不动 : ★照抄 ISS-412 新闸的做法★ —— 本闸名在 state/gate_check.py
                        里出现 0 次 + 板 md5/size/mtime 逐字相同 + state/outbox/ digest 不变

★**★现状必红 (★红的是现状: 补丁还没落★)**: T1~T4 今天都是红 ⇒ 裸跑 rc=1
★⇒ ★**本闸【零挂链】**: 它【不挂进】`state/gate_check.py` ⇒ 挂不挂由 main 拍 (★本单不代拍★)

★**★本闸【只读】(★从不写项目盘★)**: 本脚本【只 open(..., "r")】读项目文件; --selftest 的所有反向用例
   都在【临时副本】上做 (★临时副本写在项目沙盒 tmp/iss414/ 下, 不写系统 /tmp★)

退出码: 0 = 全过 (★P1~P5 都落了★) · 1 = 有不通过项 (★现状必红★) · 2 = 用法错
用法:
  python3 HW/check_onepass_patch_landing_gate.py            # 主模式 (★现状 rc=1★)
  python3 HW/check_onepass_patch_landing_gate.py --selftest  # 反向用例 (★正向 1 + 反向 10★)

★**自检用 env 覆盖 (★让 --selftest 能换到临时副本★)**:
  PATCHGATE_COVERAGE    覆盖度闸源码 (默认 = PROJ/HW/check_onepass_preflight_coverage.py)
  PATCHGATE_PREFLIGHT   清单页       (默认 = PROJ/HW/PCB/BOARD_ONEPASS_PREFLIGHT.md)
  PATCHGATE_WORKPACKET  作业包页     (默认 = PROJ/HW/PCB/BOARD_ONEPASS_WORKPACKET.md)
  PATCHGATE_REGISTRY    真相页注册表 (默认 = PROJ/HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md)
                        ★只读, 用来取 板三证 + outbox 基线 (★照抄 ISS-412 新闸的做法★)★
  PATCHGATE_GATECHECK   门禁链文件   (默认 = PROJ/state/gate_check.py)
  PATCHGATE_PCB         板文件       (默认 = PROJ/HW/PCB/demo_mainboard.kicad_pcb)
  PATCHGATE_OUTBOX      outbox 目录  (默认 = PROJ/state/outbox)
"""
from __future__ import annotations

import argparse
import ast
import datetime
import hashlib
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

GATE_NAME = "check_onepass_patch_landing_gate"

COVERAGE = os.environ.get("PATCHGATE_COVERAGE") or os.path.join(PROJ, "HW", "check_onepass_preflight_coverage.py")
PREFLIGHT = os.environ.get("PATCHGATE_PREFLIGHT") or os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_PREFLIGHT.md")
WORKPACKET = os.environ.get("PATCHGATE_WORKPACKET") or os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_WORKPACKET.md")
REGISTRY = os.environ.get("PATCHGATE_REGISTRY") or os.path.join(PROJ, "HW", "PCB", "BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md")
GATECHECK = os.environ.get("PATCHGATE_GATECHECK") or os.path.join(PROJ, "state", "gate_check.py")
PCB = os.environ.get("PATCHGATE_PCB") or os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
OUTBOX = os.environ.get("PATCHGATE_OUTBOX") or os.path.join(PROJ, "state", "outbox")

# ==============================================================================
# ★判据常量 (★目标值 = §7.1 明写的那几个数字; 改常量 = 改本文件, 由 main 拍★)
# ==============================================================================
# §7.1-P1: SOURCES 加 "ISS-354" (11 -> 12)
TARGET_SOURCE = "ISS-354"
# ★★ISS-437 · 2026-11-30 (hw-lead): 目标计数同步到【真值】★★
#   ★真值 = 16 (★不是 12★): 11 (既有) + ISS-354 + ISS-427 + ISS-430 + ISS-431 + ISS-435
#     ⇒ ★ISS-431 / ISS-435 也必须在 SOURCES 里: 增量差集闸的 T1 要求把它们登记进增量注册表,
#       而该闸的 T4b 又要求注册表的 source_iss ∈ SOURCES ⇒ **不加这两个, T4b 就判红** ★
#   ★**只许同步「目标计数」, 不许动任何一条判据的方向** ★★ (★没有 ⇒ 红 ⇒ 仍是红★) ★★
TARGET_SOURCES_COUNT = 17  # ★2026-12-03 20:5x main: 16 -> 17 (★ISS-442 补登·真值同步·不是放宽判据·★同款先例: ISS-437 同步到真值 11 -> 16★)
# §7.1-P2: MARKERS 加 "U_PWR_SW" (26 -> 27)
TARGET_MARKER = "U_PWR_SW"
# ★★ISS-437: 真值 = 87 (★不是 27★): 26 (既有) + 28 (9 条动作的【位号载体】去重后新增)
#   + 33 (9 条动作的【网名载体】) ⇒ 26 + 28 + 33 = 87 ★★ ★口径写在覆盖度闸 MARKERS 的注释里★
TARGET_MARKERS_COUNT = 87
# §7.1-P4: §2 逐条表加 9 条 (id 前缀 B34_~B42_)
#   ★★ISS-437: 5 -> 9 条 (★9 条的 source_iss 不是同一个★: ISS-427 ×3 / ISS-430 ×1 / ISS-354 ×5★)
#     ⇒ ★**必须按前缀各自记期望的来源单** ⇒ 不然【一条全局 NEW_ITEM_SOURCE_ISS="ISS-354"】会把
#       B34/B35/B36/B37 这 4 条【真源单是 ISS-427/ISS-430 的】判成「没落全」⇒ 假红 ★
#   ★**判据方向一字未动**: ★source_iss ≠ 该前缀的期望值 ⇒ 仍红 ★★
NEW_ITEM_PREFIXES = ("B34_", "B35_", "B36_", "B37_", "B38_",
                     "B39_", "B40_", "B41_", "B42_")
NEW_ITEM_SOURCE_BY_PREFIX = {
    "B34_": "ISS-427", "B35_": "ISS-427", "B36_": "ISS-427", "B37_": "ISS-430",
    "B38_": "ISS-354", "B39_": "ISS-354", "B40_": "ISS-354", "B41_": "ISS-354",
    "B42_": "ISS-354",
}
NEW_ITEM_SOURCE_ISS = "ISS-354"             # ★老口径的默认值 (★前缀表没登记时用它★)
TARGET_ITEM_COUNT = 42                       # ★现状 33 + 9★
# §7.1-P5: 作业包 §0.2③ 板侧改动清单 7 项 -> 12 项
TARGET_WP02_COUNT = 12
TARGET_WP02_ORDINALS = ("⑧", "⑨", "⑩", "⑪", "⑫")
# ★作业包 §0.2③ 的定位锚点 (★与既有覆盖度闸同口径·不靠行号★)
WP02_3_ANCHOR = "板侧改动清单"
# ★解析作业包子项用的序数全集 (★目标态 = ①..⑫; 覆盖度闸的 WP02_ORDINALS 今天只到 ⑩★)
ALL_ORDINALS = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫"


# ==============================================================================
# 工具
# ==============================================================================
def read_text(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def parse_items(text):
    """★从清单页 §7 的 JSON 块抽 items (★与既有覆盖度闸同法★)"""
    if not text:
        return None
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except Exception:
        return None
    items = data.get("items")
    return items if isinstance(items, list) else None


def parse_coverage_constants(text):
    """★从覆盖度闸【源码】里取 MARKERS / SOURCES / WP02_BINDING / WP02_ORDINALS (★AST 取字面量★)"""
    if not text:
        return None
    try:
        tree = ast.parse(text)
    except Exception:
        return None
    found = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for tgt in node.targets:
            if isinstance(tgt, ast.Name) and tgt.id in (
                    "MARKERS", "SOURCES", "WP02_BINDING", "WP02_ORDINALS"):
                try:
                    found[tgt.id] = ast.literal_eval(node.value)
                except Exception:
                    return None
    for k in ("MARKERS", "SOURCES", "WP02_BINDING", "WP02_ORDINALS"):
        if k not in found:
            return None
    found["SOURCES"] = set(found["SOURCES"])
    return found


def parse_wp02_subitems(text):
    """★从作业包 §0.2③ 那一行【现场解析】出子项 ordinal 集合 (★与既有覆盖度闸同法★)"""
    if not text:
        return []
    for line in text.split("\n"):
        if WP02_3_ANCHOR not in line or "①" not in line:
            continue
        cell = None
        for c in line.split("|"):
            if "①" in c:
                cell = c
                break
        if cell is None:
            continue
        parts = re.split(r"([%s])" % ALL_ORDINALS, cell)
        out, cur = [], None
        for p in parts:
            if len(p) == 1 and p in ALL_ORDINALS:
                cur = [p, []]
                out.append(cur)
            elif cur is not None:
                cur[1].append(p)
        res = [(k, "".join(v).strip()) for k, v in out]
        if res:
            return res
    return []


def parse_registry(text):
    """★从真相页抽机器块 (★只用来取 板三证 + outbox 基线★)"""
    if not text:
        return None
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except Exception:
        return None
    if data.get("schema") != "board-veto-to-boardside-gap/v1":
        return None
    return data


def board_fingerprint(path):
    if not os.path.exists(path):
        return None
    st = os.stat(path)
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return {"md5": h.hexdigest(), "size": st.st_size, "mtime_ns": st.st_mtime_ns}


def parse_mtime_ns(text):
    """★把 '2026-11-06 07:07:17.362193413' 解析成 epoch ns (★本机时区★)"""
    if not text:
        return None
    m = re.match(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\.(\d{1,9})$", str(text).strip())
    if not m:
        return None
    try:
        dt = datetime.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")
    except Exception:
        return None
    frac = m.group(2).ljust(9, "0")[:9]
    return int(dt.timestamp()) * 10 ** 9 + int(frac)


def outbox_digest(root):
    """★outbox 递归清单 digest (★口径与 ISS-412 新闸逐字一致★)"""
    if not os.path.isdir(root):
        return None, 0
    lines = []
    for dp, dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            try:
                with open(p, "rb") as fh:
                    h = hashlib.md5(fh.read()).hexdigest()
            except Exception:
                continue
            lines.append("%s  %s" % (h, os.path.relpath(p, root)))
    lines.sort(key=lambda s: s.split("  ", 1)[1])
    blob = "\n".join(lines) + "\n"
    return hashlib.md5(blob.encode("utf-8")).hexdigest(), len(lines)


# ==============================================================================
# 五条判据
# ==============================================================================
def check_T1(cov):
    """★§7.1-P1: SOURCES 加 ISS-354 (11 -> 12)★"""
    ok, bad, good = True, [], []
    if cov is None:
        return False, ["     ❌ 覆盖度闸源码读不出 MARKERS/SOURCES/WP02_BINDING/WP02_ORDINALS ⇒ 判红 (fail-closed)"]
    srcs = cov["SOURCES"]
    n = len(srcs)
    if TARGET_SOURCE not in srcs:
        ok = False
        bad.append("❌ 覆盖度闸 `SOURCES` 里没有 %r ⇒ §7.1-P1 没落 ⇒ "
                   "任何 source_iss=%s 的新条目都会被判「来源不明」⇒ 5 条差集落不进清单"
                   % (TARGET_SOURCE, TARGET_SOURCE))
    else:
        good.append("     ✔ 覆盖度闸 `SOURCES` 含 %r" % TARGET_SOURCE)
    if n != TARGET_SOURCES_COUNT:
        ok = False
        bad.append("❌ 覆盖度闸 `SOURCES` 成员数 = %d, 目标 = %d (★ISS-437 同步到真值 11 -> 16★)" % (n, TARGET_SOURCES_COUNT))
    else:
        good.append("     ✔ 覆盖度闸 `SOURCES` 成员数 = %d (★§7.1-P1 的目标值★)" % n)
    return ok, good + bad


def check_T2(cov):
    """★§7.1-P2: MARKERS 加 U_PWR_SW (26 -> 27)★"""
    ok, bad, good = True, [], []
    if cov is None:
        return False, ["     ❌ 覆盖度闸源码读不出 MARKERS ⇒ 判红 (fail-closed)"]
    marks = [str(m) for m in cov["MARKERS"]]
    n = len(marks)
    if TARGET_MARKER not in marks:
        ok = False
        bad.append("❌ 覆盖度闸 `MARKERS` 里没有 %r ⇒ §7.1-P2 没落 ⇒ "
                   "覆盖度闸块① 对这只必装件零敏感" % TARGET_MARKER)
    else:
        good.append("     ✔ 覆盖度闸 `MARKERS` 含 %r" % TARGET_MARKER)
    if n != TARGET_MARKERS_COUNT:
        ok = False
        bad.append("❌ 覆盖度闸 `MARKERS` 成员数 = %d, 目标 = %d (★ISS-437 同步到真值 26 -> 87★)" % (n, TARGET_MARKERS_COUNT))
    else:
        good.append("     ✔ 覆盖度闸 `MARKERS` 成员数 = %d (★§7.1-P2 的目标值★)" % n)
    return ok, good + bad


def check_T3(items):
    """★§7.1-P4: 清单页 §2 加 5 条 (前缀 B34_..B38_ + source_iss=ISS-354)★"""
    ok, bad, good = True, [], []
    if items is None:
        return False, ["     ❌ 清单页 §7 的 JSON 块读不出来 ⇒ 无从查 §2 ⇒ 判红 (fail-closed)"]
    n = len(items)
    by_prefix = {}
    for it in items:
        iid = str(it.get("id", ""))
        for p in NEW_ITEM_PREFIXES:
            if iid.startswith(p):
                by_prefix.setdefault(p, []).append(it)
    for p in NEW_ITEM_PREFIXES:
        got = by_prefix.get(p, [])
        if not got:
            ok = False
            bad.append("❌ 清单页 §2 没有 id 以 %s 开头的条目 ⇒ §7.1-P4 的 5 条新条目少了一条" % p)
            continue
        if len(got) > 1:
            ok = False
            bad.append("❌ 清单页 §2 里 id 以 %s 开头的条目有 %d 条 (ids = %s) ⇒ "
                       "★不许猜是哪一条★" % (p, len(got), [str(x.get("id")) for x in got]))
            continue
        it = got[0]
        src = str(it.get("source_iss", "")).strip()
        exp_src = NEW_ITEM_SOURCE_BY_PREFIX.get(p, NEW_ITEM_SOURCE_ISS)
        if src != exp_src:
            ok = False
            bad.append("❌ 清单页 §2 的 %s 的 source_iss=%r ≠ %r ⇒ §7.1-P4 没落全"
                       % (it.get("id"), src, exp_src))
            continue
        good.append("     ✔ 清单页 §2 的 %s 在册 (source_iss=%s)" % (it.get("id"), src))
    if n != TARGET_ITEM_COUNT:
        ok = False
        bad.append("❌ 清单页 §2 条目总数 = %d, 目标 = %d (★现状 33 + 9 = 42★)" % (n, TARGET_ITEM_COUNT))
    else:
        good.append("     ✔ 清单页 §2 条目总数 = %d (★现状 33 + 9★)" % n)
    return ok, good + bad


def check_T4(cov, wp_text):
    """★§7.1-P3 + P5: 作业包 §0.2③ 7 -> 12 项 + 覆盖度闸 WP02_BINDING 认识这 5 项★"""
    ok, bad, good = True, [], []
    parsed = parse_wp02_subitems(wp_text)
    if not parsed:
        return False, ["     ❌ 作业包 §0.2③「板侧改动清单」那一行解析不出来 ⇒ 判红 (fail-closed)"]
    got = [o for o, _ in parsed]
    if len(got) != TARGET_WP02_COUNT:
        ok = False
        bad.append("❌ 作业包 §0.2③ 解析出的子项数 = %d (%s), 目标 = %d (★§7.1-P5 明写 7 -> 12★)"
                   % (len(got), ",".join(got), TARGET_WP02_COUNT))
    else:
        good.append("     ✔ 作业包 §0.2③ 解析出 %d 个子项 (★§7.1-P5 的目标值★)" % len(got))
    miss = [o for o in TARGET_WP02_ORDINALS if o not in got]
    if miss:
        ok = False
        bad.append("❌ 作业包 §0.2③ 缺子项 %s ⇒ §7.1-P5 的 5 个新增子项没全在册" % ",".join(miss))
    else:
        good.append("     ✔ 作业包 §0.2③ 含 ⑧⑨⑩⑪⑫ (★5 个新增子项在册★)")
    if cov is None:
        return False, good + ["     ❌ 覆盖度闸源码读不出 WP02_BINDING ⇒ 判红 (fail-closed)"]
    bind = set(cov["WP02_BINDING"])
    miss_b = [o for o in TARGET_WP02_ORDINALS if o not in bind]
    if miss_b:
        ok = False
        bad.append("❌ 覆盖度闸 `WP02_BINDING` 不认 %s ⇒ §7.1-P3 没落全 "
                   "(★ISS-343 加严块只认绑定表里的 ordinal★)" % ",".join(miss_b))
    else:
        good.append("     ✔ 覆盖度闸 `WP02_BINDING` 认识 ⑧⑨⑩⑪⑫ (★§7.1-P3 的目标值★)")
    ords = str(cov.get("WP02_ORDINALS", ""))
    miss_o = [o for o in ("⑪", "⑫") if o not in ords]
    if miss_o:
        ok = False
        bad.append("❌ 覆盖度闸 `WP02_ORDINALS` = %r, 不含 %s ⇒ ★它自己解析作业包时认不出 ⑪⑫★ "
                   "⇒ 作业包就算写了 12 项, 加严块也只会数出 10 项 ⇒ §7.1-P3 还得顺带扩这一行"
                   % (ords, ",".join(miss_o)))
    else:
        good.append("     ✔ 覆盖度闸 `WP02_ORDINALS` 已扩到 ⑫ (★能解析出 12 项★)")
    return ok, good + bad


def check_T5(registry, gatecheck_text, fp, ob_digest, ob_count):
    """★零挂链 + 板三证 + outbox 未动 (★照抄 ISS-412 新闸的做法★)"""
    ok, bad, good = True, [], []
    if gatecheck_text is None:
        ok = False
        bad.append("state/gate_check.py 读不到 ⇒ 判红")
    else:
        n = gatecheck_text.count(GATE_NAME)
        if n != 0:
            ok = False
            bad.append("本闸名在 state/gate_check.py 里出现 %d 次 ⇒ 挂链了 ⇒ 本单纪律是【零挂链】" % n)
        else:
            good.append("     ✔ 零挂链: state/gate_check.py 里本闸名出现 0 次")
    if registry is None:
        return False, good + ["     ❌ 真相页注册表读不出来 ⇒ 拿不到基线 ⇒ 判红 (fail-closed)"]
    base = registry.get("baselines", {}) or {}
    if fp is None:
        ok = False
        bad.append("板文件读不到 ⇒ 判红")
    else:
        if fp["md5"] != base.get("board_md5"):
            ok = False
            bad.append("板 md5 变了: %s (基线 %s)" % (fp["md5"], base.get("board_md5")))
        else:
            good.append("     ✔ 板 md5 %s 未变" % fp["md5"])
        if fp["size"] != base.get("board_size"):
            ok = False
            bad.append("板 size 变了: %s (基线 %s)" % (fp["size"], base.get("board_size")))
        else:
            good.append("     ✔ 板 size %d 未变" % fp["size"])
        want_ns = parse_mtime_ns(base.get("board_mtime"))
        if want_ns is None:
            ok = False
            bad.append("基线里的板 mtime 读不出来: %r ⇒ 判红 (fail-closed)" % base.get("board_mtime"))
        elif abs(fp["mtime_ns"] - want_ns) > 1000:
            ok = False
            bad.append("板 mtime 变了: %d (基线 %d)" % (fp["mtime_ns"], want_ns))
        else:
            good.append("     ✔ 板 mtime %s 未变" % base.get("board_mtime"))
    if ob_digest is None:
        ok = False
        bad.append("state/outbox/ 读不到 ⇒ 判红")
    else:
        want = base.get("outbox_manifest") or {}
        if want.get("digest") and ob_digest != want.get("digest"):
            ok = False
            bad.append("state/outbox/ 被动了: digest=%s (基线 %s)" % (ob_digest, want.get("digest")))
        else:
            good.append("     ✔ state/outbox/ digest 未变 (%s)" % ob_digest)
        if want.get("file_count") and ob_count != want.get("file_count"):
            ok = False
            bad.append("state/outbox/ 文件数变了: %d (基线 %s)" % (ob_count, want.get("file_count")))
        else:
            good.append("     ✔ state/outbox/ 文件数未变 (%d)" % ob_count)
    return ok, good + bad


# ==============================================================================
# 主模式
# ==============================================================================
def run_main():
    cov_text = read_text(COVERAGE)
    pf_text = read_text(PREFLIGHT)
    wp_text = read_text(WORKPACKET)
    reg_text = read_text(REGISTRY)
    gc_text = read_text(GATECHECK)

    print("=" * 96)
    print("★ISS-414 · 「板那一趟」补丁【落地闸】 —— §7.1 的 P1~P5 落了没有? ★")
    print("★真相页: HW/PCB/BOARD_ONEPASS_PATCH_SANDBOX_PREFLIGHT.md · 上游 §7.1: BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md ★")
    print("★★红的是【现状】(补丁还没落), 不是闸故障 ★★")
    print("=" * 96)

    cov = parse_coverage_constants(cov_text)
    items = parse_items(pf_text)
    registry = parse_registry(reg_text)
    fp = board_fingerprint(PCB)
    ob_digest, ob_count = outbox_digest(OUTBOX)

    results = []
    ok_all = True

    for name, ok, lines in (
        ("T1 §7.1-P1 落没落 (SOURCES + ISS-354, 11 -> 12)", *check_T1(cov)),
        ("T2 §7.1-P2 落没落 (MARKERS + U_PWR_SW, 26 -> 27)", *check_T2(cov)),
        ("T3 §7.1-P4 落没落 (§2 逐条表 + 5 条新条目)", *check_T3(items)),
        ("T4 §7.1-P3+P5 落没落 (§0.2③ 7 -> 12 项 + WP02_BINDING 认识它们)", *check_T4(cov, wp_text)),
        ("T5 零挂链 + 板三证 + outbox 不动", *check_T5(registry, gc_text, fp, ob_digest, ob_count)),
    ):
        results.append((name, ok, lines))
        ok_all = ok_all and ok

    for name, ok, lines in results:
        print("\n【%s】 %s" % (name, "✔ 通过" if ok else "❌ 不通过"))
        for l in lines:
            print(l)

    print("\n" + "-" * 96)
    if ok_all:
        print("✅ 全部通过 —— ★§7.1 的 P1~P5 都已经落进盘上了★")
    else:
        print("❌ 不通过 —— ★★§7.1 的 P1~P5 还没落全 ⇒ 板那一趟按现状开工会漏做 ⇒ 板 md5 变第二次★★")
        print("   ⇒ 逐条缺什么见上面 T1~T5 的 ❌ 行 · 补丁怎么落见真相页 §3 (★精确到行的 diff 建议★)")
    print("-" * 96)
    print("★【提示·不参与 rc】: T1~T5 全绿 只等于【P1~P5 落了】, 不等于 ISS-412 闸会转绿 ——")
    print("   ISS-412 闸的 T2「§2 逐条表」登记通道在现码下打不中 (★`t in it` 里 it 是 dict ⇒ 判的是键名★)")
    print("   ⇒ 要让它转绿, 还需要二选一 (★见真相页 §4: 通道① / 通道②★):")
    print("     通道① 真相页 §5 注册表 5 条 action 的 `covered_by_item` 从 null 改成对应新 item id")
    print("     通道② 作业包 §0.2③ 那一行含 5 组 probe token 全文 (★16 个串★)")
    return 0 if ok_all else 1


# ==============================================================================
# 反向用例 (--selftest)
# ==============================================================================
def _sandbox():
    """★沙盒放项目 tmp/iss414/ 下 (★不写系统 /tmp★) ★"""
    d = os.path.join(PROJ, "tmp", "iss414", "_selftest")
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    return d


def _patched_coverage(dst, sources=True, markers=True, binding=True, ordinals=True):
    """★造一份【打了补丁的】覆盖度闸副本 (★只写沙盒副本·真件零动★) ★

    ★★ISS-437 · 2026-11-30 (hw-lead): 真实盘面【已经带补丁】⇒ 基准副本 = 真件副本 (★不做任何改写★)
      ★**反向用例另走 `_broken_coverage()`** (★把某一处补丁【摘掉】★) ⇒ ★两个职责不混在一起★
    """
    t = read_text(COVERAGE) or ""
    with open(dst, "w", encoding="utf-8") as f:
        f.write(t)
    return dst


def _broken_coverage(dst, what, token=None):
    """★★ISS-437: 造一份【被摘掉某一处补丁】的覆盖度闸副本 (★只写沙盒副本·真件零动★) ★
       ★ what ∈ {sources, markers, binding, ordinals} ★
       ★ sources ⇒ 从 SOURCES 里摘掉一个来源单 (★默认 ISS-354·可传 token 指定另一个★)
       ★ markers ⇒ 从 MARKERS 里摘掉一个标记 (★默认 U_PWR_SW·可传 token 指定另一个★)
       ★ binding ⇒ 从 WP02_BINDING 里摘掉 ⑧~⑫
       ★ ordinals ⇒ 把 WP02_ORDINALS 缩回 ⑩ ★
    """
    t = read_text(COVERAGE) or ""
    if what == "sources":
        tok = token or "ISS-354"
        t = t.replace('"%s", ' % tok, '', 1) if ('"%s", ' % tok) in t \
            else t.replace('"%s"' % tok, '', 1)
    elif what == "markers":
        tok = token or "U_PWR_SW"
        t = t.replace('"%s", ' % tok, '', 1) if ('"%s", ' % tok) in t \
            else t.replace('"%s"' % tok, '', 1)
    elif what == "binding":
        for _o in ("⑧", "⑨", "⑩", "⑪", "⑫"):
            t = re.sub(r'\n    "%s": \(\[[^\]]*\], \[[^\]]*\]\),' % _o, "", t)
    elif what == "ordinals":
        t = t.replace('WP02_ORDINALS = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫"',
                      'WP02_ORDINALS = "①②③④⑤⑥⑦⑧⑨⑩"')
    with open(dst, "w", encoding="utf-8") as f:
        f.write(t)
    return dst


# ★★ISS-437 · 2026-11-30 (hw-lead): 真实清单页【已经带 9 条 B34~B42】⇒ 基准副本不再【追加】★
#   ★**老写法的 NEW_ITEMS (5 条 B34_SOM_PIN1_SILK…) 已经【被真盘面取代】⇒ 基准 = 真页 (42 条) ★
NEW_ITEMS = []   # ★★ISS-437: 真清单页【已经带 B34~B42 那 9 条】⇒ 基准副本不再追加 ★★
#   ★老写法的 5 条 (B34_SOM_PIN1_SILK / B35_LOADSW_UQFN4_LAND / B36_FP_5REF_SWAP /
#     B37_FP_TPS7A20_FAMILY / B38_Q1Q2_PADNET) 是【ISS-412 建议的号】⇒ 已由 ISS-435 的
#     规格页重新编号成 B34_ID_DETECT_ENC / B35_LIGHT_5V_SOURCE / B36_LED_G_ESCAPE /
#     B37_TP_CSI_RELOC / B38_SOM_PIN1_SILK / B39_LOADSW_UQFN4_LAND / B40_FP_5REF_SWAP /
#     B41_FP_TPS7A20_FAMILY / B42_Q1Q2_PADNET (★真盘面就是这一套·本闸已同步到它★) ★★

WP02_NEW_SUBS = (
    "**⑧ 4 座 `J_SOM_P1` pin-1 极性丝印 (F.SilkS) (★ISS-354·V-1★)**"
    "**⑨ `U_PWR_SW` land 换 `TPS22991RAA land` (UQFN-4) (★ISS-354·V-3c★)**"
    "**⑩ `Q1`/`Q2`/`U_BATPROT`/`U_LDO_S28`/`U_SUPV` 5-ref 换封装 "
    "(`CSD16406Q3`/`BQ2970`/`TPS3808G01DBVR`/`TPS7A2028DQNR`) (★ISS-354·V-3★)**"
    "**⑪ 6 同族 `U_LDO_IO18`/`U_LDO_S18B` `TPS7A20 封装几何` (★ISS-354·V-3★)**"
    "**⑫ `Q1`/`Q2` pad->net 重排 + 拆 `BAT_GATE 共网` (★ISS-354·V-3b★)**"
)
# ★★ISS-437: 真实作业包【已经带 ⑧~⑫】⇒ 基准副本不再【追加】⇒ 只在反向用例里【摘掉 ⑪⑫】★★
WP02_DROP_TAIL = "**⑪ 6 同族 `U_LDO_IO18`/`U_LDO_S18B` `TPS7A20 封装几何` (★ISS-354·V-3★)**"


def _patched_preflight(dst, items=None, drop_prefix=None, bad_source=False, drop_one=False):
    """★造一份【打了补丁的】清单页副本 (★只写沙盒副本·真件零动★) ★"""
    txt = read_text(PREFLIGHT) or ""
    m = re.search(r"```json\s*(\{.*?\})\s*```", txt, re.S)
    data = json.loads(m.group(1))
    its = data["items"]
    if items is not None:
        its = its + [dict(x) for x in items]
    if drop_prefix:
        its = [x for x in its if not str(x.get("id", "")).startswith(drop_prefix)]
    if drop_one:
        its = its[:-1]
    if bad_source:
        for x in its:
            if str(x.get("id", "")).startswith("B37_"):
                x["source_iss"] = "ISS-999"
    data["items"] = its
    block = "```json\n%s\n```" % json.dumps(data, ensure_ascii=False, indent=2)
    txt2 = txt[:m.start()] + block + txt[m.end():]
    with open(dst, "w", encoding="utf-8") as f:
        f.write(txt2)
    return dst


def _patched_workpacket(dst, subs=True):
    """★造一份【打了补丁的】作业包副本 (★只写沙盒副本·真件零动★) ★

    ★★ISS-437: 真实作业包【已经带 ⑧~⑫】⇒ subs=True ⇒ 原样不动 (★基准=真页★)
      ⇒ subs=False ⇒ 【摘掉 ⑪⑫】(⇒ 只剩 10 项 ⇒ T4 判红) ★
    """
    txt = read_text(WORKPACKET) or ""
    lines = txt.split("\n")
    for i, l in enumerate(lines):
        if "板侧改动清单" in l and "①" in l:
            if not subs:
                lines[i] = l.replace(WP02_DROP_TAIL, "")
                lines[i] = lines[i].replace("**⑫", "**⑫x").split("**⑫x")[0]
            break
    with open(dst, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return dst


def run_selftest():
    sandbox = _sandbox()
    saved = {k: os.environ.get(k) for k in (
        "PATCHGATE_COVERAGE", "PATCHGATE_PREFLIGHT", "PATCHGATE_WORKPACKET",
        "PATCHGATE_REGISTRY", "PATCHGATE_GATECHECK", "PATCHGATE_PCB", "PATCHGATE_OUTBOX")}
    cases = []

    # ---- 基准副本: 全补丁已落 ----
    base_cov = _patched_coverage(os.path.join(sandbox, "base_coverage.py"))
    base_pf = _patched_preflight(os.path.join(sandbox, "base_preflight.md"), items=NEW_ITEMS)
    base_wp = _patched_workpacket(os.path.join(sandbox, "base_workpacket.md"))
    base_gc = os.path.join(sandbox, "base_gatecheck.py")
    with open(base_gc, "w", encoding="utf-8") as f:
        f.write("# no gate here\n")

    def judge(cov=None, pf=None, wp=None, gc=None, pcb=None, outbox=None, reg=None):
        env = {"PATCHGATE_COVERAGE": cov or base_cov, "PATCHGATE_PREFLIGHT": pf or base_pf,
               "PATCHGATE_WORKPACKET": wp or base_wp, "PATCHGATE_REGISTRY": reg or REGISTRY,
               "PATCHGATE_GATECHECK": gc or base_gc, "PATCHGATE_PCB": pcb or PCB,
               "PATCHGATE_OUTBOX": outbox or OUTBOX}
        for k, v in env.items():
            os.environ[k] = v
        try:
            covc = parse_coverage_constants(read_text(os.environ["PATCHGATE_COVERAGE"]))
            items = parse_items(read_text(os.environ["PATCHGATE_PREFLIGHT"]))
            wptext = read_text(os.environ["PATCHGATE_WORKPACKET"])
            reg = parse_registry(read_text(os.environ["PATCHGATE_REGISTRY"]))
            gct = read_text(os.environ["PATCHGATE_GATECHECK"])
            fpr = board_fingerprint(os.environ["PATCHGATE_PCB"])
            od, oc = outbox_digest(os.environ["PATCHGATE_OUTBOX"])
            t1 = check_T1(covc)[0]
            t2 = check_T2(covc)[0]
            t3 = check_T3(items)[0]
            t4 = check_T4(covc, wptext)[0]
            t5 = check_T5(reg, gct, fpr, od, oc)[0]
            return t1 and t2 and t3 and t4 and t5, [t1, t2, t3, t4, t5]
        finally:
            for k in saved:
                os.environ.pop(k, None)

    # ---------- 正向: 全部补丁已落 ⇒ 全绿 ----------
    ok, per = judge()
    cases.append(("P0 全补丁已落 (SOURCES+MARKERS+§2 五条+§0.2③ 十二项+WP02_BINDING) ⇒ 五条全绿", ok, per))

    # ---------- 反向 1: SOURCES 缺 ISS-354 ⇒ T1 红 ----------
    cov = _broken_coverage(os.path.join(sandbox, "r1_coverage.py"), "sources")
    ok, per = judge(cov=cov)
    cases.append(("R1 SOURCES 缺 ISS-354 ⇒ T1 判红", (not ok) and (not per[0]), per))

    # ---------- 反向 2: MARKERS 缺 U_PWR_SW ⇒ T2 红 ----------
    cov = _broken_coverage(os.path.join(sandbox, "r2_coverage.py"), "markers")
    ok, per = judge(cov=cov)
    cases.append(("R2 MARKERS 缺 U_PWR_SW ⇒ T2 判红", (not ok) and (not per[1]), per))

    # ---------- 反向 3: §2 少一条 (B37_) ⇒ T3 红 ----------
    pf = _patched_preflight(os.path.join(sandbox, "r3_preflight.md"), items=NEW_ITEMS,
                            drop_prefix="B37_")
    ok, per = judge(pf=pf)
    cases.append(("R3 清单页 §2 少 B37_ 那条 ⇒ T3 判红", (not ok) and (not per[2]), per))

    # ---------- 反向 4: §2 那条的 source_iss 不是 ISS-354 ⇒ T3 红 ----------
    pf = _patched_preflight(os.path.join(sandbox, "r4_preflight.md"), items=NEW_ITEMS, bad_source=True)
    ok, per = judge(pf=pf)
    cases.append(("R4 清单页 §2 新条目 source_iss=ISS-999 ⇒ T3 判红", (not ok) and (not per[2]), per))

    # ---------- 反向 5: §2 总数少 1 ⇒ T3 红 ----------
    pf = _patched_preflight(os.path.join(sandbox, "r5_preflight.md"), items=NEW_ITEMS, drop_one=True)
    ok, per = judge(pf=pf)
    cases.append(("R5 清单页 §2 总数 = 41 (不是 42) ⇒ T3 判红", (not ok) and (not per[2]), per))

    # ---------- 反向 6: 作业包 §0.2③ 只有 10 项 (缺 ⑪⑫) ⇒ T4 红 ----------
    wp = _patched_workpacket(os.path.join(sandbox, "r6_workpacket.md"), subs=False)
    ok, per = judge(wp=wp)
    cases.append(("R6 作业包 §0.2③ 只有 10 项 (缺 ⑪⑫) ⇒ T4 判红", (not ok) and (not per[3]), per))

    # ---------- 反向 7: 覆盖度闸 WP02_BINDING 不认新 ordinal ⇒ T4 红 ----------
    cov = _broken_coverage(os.path.join(sandbox, "r7_coverage.py"), "binding")
    ok, per = judge(cov=cov)
    cases.append(("R7 覆盖度闸 WP02_BINDING 不认 ⑧⑨⑩⑪⑫ ⇒ T4 判红", (not ok) and (not per[3]), per))

    # ---------- 反向 8: 覆盖度闸 WP02_ORDINALS 没扩到 ⑫ ⇒ T4 红 ----------
    cov = _broken_coverage(os.path.join(sandbox, "r8_coverage.py"), "ordinals")
    ok, per = judge(cov=cov)
    cases.append(("R8 覆盖度闸 WP02_ORDINALS 只到 ⑩ ⇒ T4 判红 (它自己解析不出 12 项)", (not ok) and (not per[3]), per))

    # ---------- 反向 9: 门禁链里出现本闸名 ⇒ T5 红 ----------
    gc = os.path.join(sandbox, "r9_gatecheck.py")
    with open(gc, "w", encoding="utf-8") as f:
        f.write("# " + GATE_NAME + "\n")
    ok, per = judge(gc=gc)
    cases.append(("R9 state/gate_check.py 里出现本闸名 ⇒ T5 判红 (挂链了)", (not ok) and (not per[4]), per))

    # ---------- 反向 10: 板文件被改一个字节 ⇒ T5 红 ----------
    pcb_bad = os.path.join(sandbox, "r10_board.kicad_pcb")
    with open(PCB, "rb") as f:
        data = f.read()
    with open(pcb_bad, "wb") as f:
        f.write(data + "\n; ★selftest 注入的一行 ★\n".encode("utf-8"))
    ok, per = judge(pcb=pcb_bad)
    cases.append(("R10 板文件被改一个字节 ⇒ T5 判红 (板指纹变了)", (not ok) and (not per[4]), per))

    # ---------- 反向 11: outbox 多一个文件 ⇒ T5 红 ----------
    ob_bad = os.path.join(sandbox, "r11_outbox")
    shutil.copytree(OUTBOX, ob_bad)
    with open(os.path.join(ob_bad, "new.md"), "w", encoding="utf-8") as f:
        f.write("x")
    ok, per = judge(outbox=ob_bad)
    cases.append(("R11 state/outbox/ 多了一个文件 ⇒ T5 判红 (outbox 被动过)", (not ok) and (not per[4]), per))

    # ---------- 反向 12: 真相页注册表读不出来 ⇒ T5 红 (fail-closed) ----------
    reg_bad = os.path.join(sandbox, "r12_registry.md")
    with open(reg_bad, "w", encoding="utf-8") as f:
        f.write("## §5\n没有 json 块\n")
    ok, per = judge(reg=reg_bad)
    cases.append(("R12 真相页注册表读不出来 ⇒ T5 判红 (拿不到基线·fail-closed)", (not ok) and (not per[4]), per))

    # ---------- ★★ISS-437 · 反向 13/14/15: 新增三条【本单自己改动】的反向用例 ★★
    #   ★① 从 SOURCES 删另一个新来源单 (ISS-427) ⇒ T1 红 (★证明 5 个新来源单一个都不能少★)
    cov = _broken_coverage(os.path.join(sandbox, "r13_coverage.py"), "sources", token="ISS-427")
    ok, per = judge(cov=cov)
    cases.append(("R13 ★ISS-437★ SOURCES 删掉另一个新来源单 ISS-427 ⇒ T1 判红 "
                  "(★证明 5 个新来源单一个都不能少★)", (not ok) and (not per[0]), per))

    #   ★② 从 MARKERS 删另一个专属 marker (TP_CSI_D0_N) ⇒ T2 红 (★证明 87 个标记不是摆设★)
    cov = _broken_coverage(os.path.join(sandbox, "r14_coverage.py"), "markers", token="TP_CSI_D0_N")
    ok, per = judge(cov=cov)
    cases.append(("R14 ★ISS-437★ MARKERS 删掉另一个专属 marker TP_CSI_D0_N ⇒ T2 判红 "
                  "(★证明 87 个标记不是摆设★)", (not ok) and (not per[1]), per))

    #   ★③ 从清单页删另一条新条目 (B42_) ⇒ T3 红 (★证明 9 条一条都不能少★)
    pf = _patched_preflight(os.path.join(sandbox, "r15_preflight.md"), items=NEW_ITEMS,
                            drop_prefix="B42_")
    ok, per = judge(pf=pf)
    cases.append(("R15 ★ISS-437★ 清单页 §2 少 B42_ 那条 ⇒ T3 判红 "
                  "(★证明 9 条一条都不能少★)", (not ok) and (not per[2]), per))

    print("=" * 96)
    print("★ISS-414 落地闸 --selftest (★临时副本全在 tmp/iss414/_selftest/ · 不写系统 /tmp★)")
    print("=" * 96)
    npass = nfail = 0
    for name, ok, per in cases:
        tag = "PASS" if ok else "FAIL"
        if ok:
            npass += 1
        else:
            nfail += 1
        print("[%s] %s" % (tag, name))
        print("        判据位 T1..T5 = %s" % per)
    print("-" * 96)
    print("用例: 共 %d 条 (正向 %d + 反向 %d) · 通过 %d · 失败 %d"
          % (len(cases), 1, len(cases) - 1, npass, nfail))
    shutil.rmtree(sandbox, ignore_errors=True)
    if npass == len(cases) and len(cases) >= 9:
        print("ALL TESTS PASS")
        return 0
    print("SOME TESTS FAILED")
    return 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return run_selftest()
    return run_main()


if __name__ == "__main__":
    sys.exit(main())
