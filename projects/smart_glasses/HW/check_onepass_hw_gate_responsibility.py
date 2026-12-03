#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-446 · 「板那一趟」HW 侧【闸 · 页 · 人工签核台账】三方责任闭环机器闸 (T1~T5)
=================================================================================================
派活: state/dispatch_briefs/ISS-446_hw_gate_responsibility_closure.md (项目总工 main / moli · 2026-12-03)
执笔: 硬件总工 (hw-lead) · 2026-12-03

★★**本闸守的是什么**★★
  「板那一趟」当天, HW 侧的判据闸/判据页【到底有没有人在跑】—— ★**三套口径至今互不咬合**★:
    ① 链上清单 (`state/gate_check.py`)            ⇒ ★机器真正会跑的★
    ② 页面点名的名单 (三份作业面页)                ⇒ ★「板那一趟」当天该跑的★
    ③ 人工签核台账 (`HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md`) ⇒ ★没人跑但人签字认领的★
  ⇒ ★**今天 ② 里 14 道闸既不在 ①、也不在 ③ ⇒ 漏跑时没有任何机器会响**★
  ⇒ ★**而 ① 的真实覆盖面比「链上清单」大: 链上闸会以进程方式调起别的闸 (subprocess 闭包)**★
  ⇒ ★**本闸把三套口径摆成【一张机器可判的表】, 并且把「有效在跑清单」定义成【机器可算】的** ★

★★**本闸的判据 (T1~T5)** ★★
  T1 有效在跑清单必须完整 : ★**派生** (链上清单 ∪ subprocess 传递闭包) 必须与【登记册里的有效在跑清单】
                             逐字相同 ⇒ 漏登一条判红 · 登记了但实际不在跑也判红 (★台账不许过期★)
  T2 页面点名的闸必须有人负责 : 页面点名的每一道闸, 必须 ∈【有效在跑清单】∪【人工签核台账】
                             ⇒ 两个都没有 ⇒ 判红 (★逐条点名★)
  T3 人工签核台账存在性 + 一致性 : ★**台账文件不存在 ⇒ 判红 (★不许「文件没有就当没人要签」★)**
                             存在 ⇒ 每条签核的【页名 / 闸名 / 页 md5】必须能在盘上核到 ⇒ 核不到判红
  T4 三套口径的差集必须为空 : 分类台账的【真漏挂名单】必须与【派生的真缺口】逐字相同
                             (★真缺口 = 页面点名 ∧ 不在有效在跑 ∧ 不在人工签核★)
  T5 fail-closed + 零写板 + 零落表 + 零挂链自证 : ★**扫不到任何 HW 闸 ⇒ 判红** ★板三证 + 三表 md5 逐字未变★
                             ★**本闸自己在 `state/gate_check.py` 里出现 0 次** (★零挂链★)

★★**为什么「有效在跑清单」必须机器可算 (★本闸的设计核心★)** ★★
  ★**ISS-443 实测**: 已签收闸 `HW/check_onepass_gate_hook_coverage.py` 的 G1 判「页面点名的 14 道闸没人跑」,
  ★**但其中 4 道其实被链上闸以进程方式调起来跑** (★`check_netlist_contradiction_r3` / `check_netlist_selfconsistency`
  / `state/check_pcb_drc` / `state/check_pcb_nets`★) ⇒ ★**元闸的红里混着【真缺口 10 条】+【口径假红 4 条】** ★
  ⇒ ★**所以「唯一真源」必须是【机器可算的派生口径】, 不是任何一份手写名单** ★
  ⇒ ★**本闸的派生口径 = `state/gate_check.py` (AST 读·不执行) + 链上闸源码里的 subprocess 调用闭包 (AST 读)** ★
  ⇒ ★**三套口径全部从它派生 ⇒ 口径差就不可能再发生** ★

退出码: 0 = 全过 · 1 = 有不通过项 (★红的是现状, 不是闸故障★) · 2 = 用法错

用法:
  python3 HW/check_onepass_hw_gate_responsibility.py              # 主模式 (★今天必然 rc=1★)
  python3 HW/check_onepass_hw_gate_responsibility.py --selftest   # 反向用例 (★末行 ALL TESTS PASS★)

★**自检用 env 覆盖** (★只在【沙盒根 ≠ 项目根】时生效 ⇒ 改不了真盘的判据★):
  RESP_ROOT · RESP_HOOK_LEDGER · RESP_PAGE_LEDGER · RESP_MANUAL · RESP_GATE_CHECK ·
  RESP_PAGES · RESP_BOARD_MD5 · RESP_TABLES
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

SELF_GATE = "HW/check_onepass_hw_gate_responsibility.py"

# ★★板 md5 基线 (★写死·与 HW/check_onepass_preflight_coverage.py 同一条口径★) ★★
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_REL = "HW/PCB/demo_mainboard.kicad_pcb"
TABLE_RELS = ("HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv")
TABLE_MD5 = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

DEFAULT_HOOK_LEDGER = "HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json"
DEFAULT_PAGE_LEDGER = "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json"
DEFAULT_MANUAL = "HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md"
DEFAULT_GATE_CHECK = "state/gate_check.py"
DEFAULT_PAGES = ("HW/PCB/BOARD_ONEPASS_PREFLIGHT.md",
                 "HW/PCB/BOARD_ONEPASS_WORKPACKET.md",
                 "HW/PCB/BOARD_ONEPASS_COMMIT_ORDER.md")
SCAN_DIRS = ("HW", "MECH", "SW")
GATE_TOKEN_RE = re.compile(r"[A-Za-z0-9_./-]*check_[A-Za-z0-9_]*\.py")
EXCL_DIRS = {"__pycache__", ".git", "fixtures", "tmp", ".trash"}


# ==============================================================================
# 基础工具
# ==============================================================================
def read_text(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except Exception:  # noqa: BLE001
        return None


def md5(p):
    h = hashlib.md5()
    try:
        with open(p, "rb") as f:
            for c in iter(lambda: f.read(1 << 20), b""):
                h.update(c)
    except Exception:  # noqa: BLE001
        return ""
    return h.hexdigest()


def _rel_of(node):
    """AST: os.path.join(PROJ, "HW", "x.py") ⇒ 'HW/x.py' ★只认字面量★"""
    if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "join":
        parts = []
        for a in node.args:
            if isinstance(a, ast.Constant) and isinstance(a.value, str):
                parts.append(a.value)
            elif isinstance(a, ast.Name) and a.id in ("PROJ", "HERE"):
                continue
            else:
                return None
        return "/".join(parts) or None
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def parse_chain(gate_check_path):
    """★读门禁链 ⇒ {相对路径: [{table,label}]} (★AST 读·不执行·不 import★) ★"""
    src = read_text(gate_check_path)
    if src is None:
        return None
    try:
        tree = ast.parse(src)
    except Exception:  # noqa: BLE001
        return None
    chain = {}
    for node in tree.body:
        if not (isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)):
            continue
        name = node.targets[0].id
        if name in ("EXTRA_GATES", "PINNED_MD5_GATES"):
            for el in getattr(node.value, "elts", []):
                r = _rel_of(el.elts[0])
                if not r:
                    continue
                try:
                    label = ast.literal_eval(el.elts[1])
                except Exception:  # noqa: BLE001
                    label = "?"
                chain.setdefault(r, []).append({"table": name, "label": label})
        elif name == "HW_PINOUT_GATE":
            r = _rel_of(node.value)
            if r:
                chain.setdefault(r, []).append({"table": "HW_PINOUT_GATE",
                                               "label": "HW pinout 真源闸"})
    return chain


def scan_gates(root, dirs=SCAN_DIRS):
    out = []
    for d in dirs:
        base = os.path.join(root, d)
        if not os.path.isdir(base):
            continue
        for r, ds, fs in os.walk(base):
            ds[:] = [x for x in ds if x not in EXCL_DIRS]
            for fn in fs:
                if fn.startswith("check_") and fn.endswith(".py"):
                    out.append(os.path.relpath(os.path.join(r, fn), root))
    return sorted(out)


def resolve_gate_token(root, tok):
    tok = tok.strip().lstrip("`").rstrip("`")
    if tok.startswith("./"):
        tok = tok[2:]
    for cand in (tok, "HW/" + tok, "MECH/" + tok, "SW/" + tok, "state/" + tok,
                 "SW/tools/" + tok, "MECH/tools/" + tok, "HW/tools/" + tok):
        if os.path.exists(os.path.join(root, cand)):
            return cand
    return None


def page_named_gates(root, page_rel):
    """★一份作业面页点名了哪些闸 ⇒ (解析得到的, 解析不到的) ★"""
    p = os.path.join(root, page_rel)
    if not os.path.exists(p):
        return [], []
    found, missing = set(), set()
    for tok in set(GATE_TOKEN_RE.findall(read_text(p) or "")):
        r = resolve_gate_token(root, tok)
        if r:
            found.add(r)
        else:
            missing.add(tok)
    return sorted(found), sorted(missing)


def parse_manual_ledger(root, manual_rel):
    """★人工签核台账 ⇒ (闸集合, 逐行明细) ★

    ★**只认表格行** (★防正文误命中★) · 表格列口径:
      | 页名 | 闸名 | 页 md5 | 判据读数 | 签字人 | 签字时间 | 备注 |
    """
    p = os.path.join(root, manual_rel)
    if not os.path.exists(p):
        return set(), []
    gates, rows = set(), []
    for line in (read_text(p) or "").split("\n"):
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        page_cell, gate_cell = cells[0], cells[1]
        if set(page_cell) <= set("-: "):
            continue
        if page_cell in ("页名", "页面", "Page", "page") or \
                gate_cell in ("闸名", "闸", "Gate", "gate"):
            continue                     # ★表头行·不算签核★
        rg = resolve_gate_token(root, gate_cell)
        rp = None
        if page_cell.endswith(".md"):
            for cand in (page_cell, "HW/" + page_cell, "HW/PCB/" + page_cell):
                if os.path.exists(os.path.join(root, cand)):
                    rp = cand
                    break
        if rg:
            gates.add(rg)
        rows.append({"cells": cells, "page": rp, "gate": rg,
                     "page_raw": page_cell, "gate_raw": gate_cell})
    return gates, rows


def subprocess_closure(root, chain):
    """★链上闸自己会调起来跑的闸 ⇒ (edges, parents) ★★AST 读·不执行★ ★

    edges   = {父闸: [子闸]}         ★父子边★
    parents = {子闸: [{via, line, token}]}  ★证据★
    """
    edges, parents = {}, {}
    for g in chain:
        src = read_text(os.path.join(root, g))
        if not src or "subprocess" not in src:
            continue
        try:
            tree = ast.parse(src)
        except Exception:  # noqa: BLE001
            continue
        lits = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func
            is_sp = (isinstance(fn, ast.Attribute)
                     and fn.attr in ("run", "Popen", "call", "check_output", "check_call")
                     and isinstance(fn.value, ast.Name) and fn.value.id == "subprocess")
            if not is_sp:
                continue
            for sub in ast.walk(node):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                    lits.append((sub.value, getattr(sub, "lineno", 0)))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Assign):
                continue
            if not isinstance(node.value, (ast.List, ast.Dict)):
                continue
            vname = node.targets[0].id if isinstance(node.targets[0], ast.Name) else ""
            if not any(k in vname.upper() for k in ("CMD", "PROBE", "GATE", "SCRIPT",
                                                    "RUN", "LIST", "CMD_LIST")):
                continue
            for sub in ast.walk(node.value):
                if isinstance(sub, ast.List):
                    for el in sub.elts:
                        if isinstance(el, ast.Constant) and isinstance(el.value, str):
                            lits.append((el.value, getattr(el, "lineno", 0)))
        for tok, ln in lits:
            if not tok.endswith(".py") or "check" not in os.path.basename(tok):
                continue
            r = resolve_gate_token(root, tok)
            if not r or r == g:
                continue
            edges.setdefault(g, [])
            if r not in edges[g]:
                edges[g].append(r)
            parents.setdefault(r, []).append({"via": g, "line": ln,
                                              "token": os.path.basename(r)})
    return edges, parents


def derive_effective(root, chain):
    """★有效在跑清单 = 链上清单 ∪ subprocess 传递闭包 ⇒ (集合, edges, parents, depth) ★"""
    edges, parents = subprocess_closure(root, chain)
    eff = set(chain)
    depth = {g: 0 for g in chain}
    frontier = list(chain)
    while frontier:
        nxt = []
        for g in frontier:
            for t in edges.get(g, []):
                if t not in eff:
                    eff.add(t)
                    depth[t] = depth.get(g, 0) + 1
                    nxt.append(t)
        frontier = nxt
    return eff, edges, parents, depth


# ==============================================================================
# 主判定
# ==============================================================================
def evaluate(root, hook_ledger_rel, page_ledger_rel, manual_rel, gate_check_rel,
             pages, board_md5_want, table_base=None):
    blocks = []
    table_base = table_base or dict(TABLE_MD5)

    def blk(cid, title, ok, lines):
        blocks.append((cid, title, ok, lines))

    # ---------- 读盘 ----------
    gate_check_path = os.path.join(root, gate_check_rel)
    chain = parse_chain(gate_check_path)
    if chain is None:
        print("=" * 78)
        print("  ISS-446 「板那一趟」HW 侧闸责任三方闭环闸 (★2026-12-03·新建·零挂链★)")
        print("=" * 78)
        print("  FAIL T0   fail-closed")
        print("     ❌ 门禁链读不到/解析失败: %s ⇒ fail-closed" % gate_check_rel)
        print("★判决: ★红★ ⇒ 红的项: T0")
        return 1

    gates = scan_gates(root)
    eff, edges, parents, depth = derive_effective(root, chain)
    named_by_page, named_missing = {}, {}
    named_all = set()
    for pg in pages:
        f, m = page_named_gates(root, pg)
        named_by_page[pg] = f
        named_missing[pg] = m
        named_all |= set(f)
    manual_gates, manual_rows = parse_manual_ledger(root, manual_rel)
    manual_exists = os.path.exists(os.path.join(root, manual_rel))

    # ---------- 分类台账 ----------
    led = {}
    led_path = os.path.join(root, hook_ledger_rel)
    if not os.path.exists(led_path):
        led = None
        led_error = "分类台账不存在"
    else:
        try:
            led = json.load(open(led_path, encoding="utf-8"))
            led_error = None
        except Exception as e:  # noqa: BLE001
            led = None
            led_error = str(e)

    reg_eff = {}
    if led:
        raw = led.get("effective_running") or {}
        if isinstance(raw, dict):
            reg_eff = raw.get("entries") if isinstance(raw.get("entries"), dict) else raw
        elif isinstance(raw, list):
            reg_eff = {str(x): {} for x in raw}

    # ============== T1 · 有效在跑清单必须完整 ==============
    t1_lines, t1_ok = [], True
    if not gates:
        t1_ok = False
        t1_lines.append("     ❌ ★扫不到任何仓内闸 (★fail-closed·不许「扫不到就当没有缺口」★)")
    derived_set = set(eff)
    reg_set = set(reg_eff)
    missing = sorted(derived_set - reg_set)
    extra = sorted(reg_set - derived_set)
    if missing:
        t1_ok = False
        t1_lines.append("     ❌ ★派生口径有 %d 道【没登记进有效在跑清单】⇒ 漏登一条就判红★:" % len(missing))
        for g in missing:
            via = parents.get(g) or []
            t1_lines.append("        ❌ %s (★被 %s 以进程方式调起★)"
                            % (g, "/".join(sorted({x["via"] for x in via})) or "?"))
    if extra:
        t1_ok = False
        t1_lines.append("     ❌ ★登记册里有 %d 道【派生口径说它不在跑】⇒ 台账过期⇒判红★:" % len(extra))
        for g in extra:
            t1_lines.append("        ❌ %s" % g)
    if t1_ok:
        t1_lines.append("     ✔ 有效在跑清单 = 派生 %d 道 ∩ 登记 %d 道 ⇒ 逐字相同"
                        % (len(derived_set), len(reg_set)))
        t1_lines.append("     ℹ️ 链上清单 %d 道 · subprocess 闭包新带出 %d 道"
                        % (len(chain), len(derived_set) - len(chain)))
    blk("T1", "有效在跑清单必须完整 (★派生 = 链上清单 ∪ subprocess 闭包★)",
        t1_ok, t1_lines)

    # ============== T2 · 页面点名的闸必须有人负责 ==============
    t2_lines, t2_ok = [], True
    orphan = [g for g in sorted(named_all) if g not in eff and g not in manual_gates]
    for g in orphan:
        t2_ok = False
        pgs = [p for p in pages if g in named_by_page.get(p, [])]
        t2_lines.append("     ❌ ★%s 点名页 %s · 既不在有效在跑清单、也不在人工签核台账 ⇒ "
                        "★漏跑时没有任何机器会响★"
                        % (g, ",".join(os.path.basename(x) for x in pgs)))
    for tok in sorted({t for v in named_missing.values() for t in v}):
        t2_ok = False
        t2_lines.append("     ❌ ★页面点名的闸脚本在本机找不到: %s ⇒ fail-closed" % tok)
    if t2_ok:
        t2_lines.append("     ✔ 页面点名的 %d 道闸全部有人在跑或有人签核" % len(named_all))
    else:
        t2_lines.append("     ❌ ★%d 道页面点名的闸【既没人跑、也没人签核】★" % len(orphan))
        t2_lines.append("     ℹ️ 页面点名 %d 道 · 其中 %d 道其实被链上闸以进程方式调起 (★口径假红·不是真缺口★)"
                        % (len(named_all),
                           len([g for g in named_all if g in parents and g not in chain])))
    blk("T2", "页面点名的闸必须有人负责 (★有效在跑 ∪ 人工签核台账★)",
        t2_ok, t2_lines)

    # ============== T3 · 人工签核台账存在性 + 一致性 ==============
    t3_lines, t3_ok = [], True
    if not manual_exists:
        t3_ok = False
        t3_lines.append("     ❌ ★人工签核台账不存在: %s ⇒ 判红 "
                        "(★不许因为「文件没有就当没人要签」而判绿★)" % manual_rel)
        t3_lines.append("     ℹ️ ⇒ 「板那一趟」当天, 页面点名但没人在跑的闸 ⇒ 【连人工签核这条路都没有】")
    else:
        if not manual_rows:
            t3_ok = False
            t3_lines.append("     ❌ ★人工签核台账存在但一条表格行都没有 ⇒ 空壳台账 ⇒ 判红")
        for r in manual_rows:
            if not r["page"]:
                t3_ok = False
                t3_lines.append("     ❌ ★签核行的页名在盘上核不到: %r ⇒ 判红" % r["page_raw"])
            if not r["gate"]:
                t3_ok = False
                t3_lines.append("     ❌ ★签核行的闸名在盘上核不到: %r ⇒ 判红" % r["gate_raw"])
            want = r["cells"][2] if len(r["cells"]) > 2 else ""
            if r["page"]:
                cur = md5(os.path.join(root, r["page"]))
                if want and want.lower() != cur:
                    t3_ok = False
                    t3_lines.append("     ❌ ★签核行的页 md5 与盘面不一致 (★页一改·签核即失效★): "
                                    "%s 登记=%s 盘面=%s" % (r["page"], want, cur))
        if t3_ok:
            t3_lines.append("     ✔ 人工签核台账 %d 条签核全部可在盘上核到 (页名/闸名/md5)"
                            % len(manual_rows))
    blk("T3", "人工签核台账存在性 + 一致性 (★文件不存在 ⇒ 判红·fail-closed★)",
        t3_ok, t3_lines)

    # ============== T4 · 三套口径的差集必须为空 ==============
    t4_lines, t4_ok = [], True
    derived_gap = set(g for g in named_all if g not in eff and g not in manual_gates)
    if led is None:
        t4_ok = False
        t4_lines.append("     ❌ ★分类台账读不到 (%s) ⇒ fail-closed" % (led_error or "解析失败"))
    else:
        rows = led.get("must_hook_missing") or []
        ledger_gap = set((r or {}).get("gate") for r in rows if (r or {}).get("gate"))
        only_ledger = sorted(ledger_gap - derived_gap)
        only_derived = sorted(derived_gap - ledger_gap)
        if only_ledger:
            t4_ok = False
            t4_lines.append("     ❌ ★分类台账的「真漏挂名单」里有 %d 道【其实有人在跑】⇒ 口径假红★:"
                            % len(only_ledger))
            for g in only_ledger:
                why = parents.get(g) or []
                t4_lines.append("        ❌ %s (★被 %s 以进程方式调起 ⇒ 不是漏挂★)"
                                % (g, "/".join(sorted({x["via"] for x in why})) or "?"))
        if only_derived:
            t4_ok = False
            t4_lines.append("     ❌ ★真缺口里有 %d 道【分类台账没登记】⇒ 台账过期★:"
                            % len(only_derived))
            for g in only_derived:
                t4_lines.append("        ❌ %s" % g)
        if t4_ok:
            t4_lines.append("     ✔ 分类台账真漏挂名单 %d 条与派生真缺口逐字相同" % len(ledger_gap))
    blk("T4", "三套口径的差集必须为空 (★分类台账真漏挂名单 Δ 派生真缺口★)",
        t4_ok, t4_lines)

    # ============== T5 · fail-closed + 零写板 + 零落表 + 零挂链 ==============
    t5_lines, t5_ok = [], True
    if not gates:
        t5_ok = False
        t5_lines.append("     ❌ ★仓内闸扫描结果为空 ⇒ fail-closed★")
    bp = os.path.join(root, BOARD_REL)
    cur_b = md5(bp)
    if cur_b != board_md5_want:
        t5_ok = False
        t5_lines.append("     ❌ ★板 md5 = %s, 基线 = %s ⇒ 板被写过了 ⇒ 判红"
                        % (cur_b, board_md5_want))
    else:
        t5_lines.append("     ✔ 板 md5 未变 (%s)" % cur_b)
    for rel in TABLE_RELS:
        cur_t = md5(os.path.join(root, rel))
        want_t = table_base.get(rel, TABLE_MD5.get(rel, ""))
        if cur_t != want_t:
            t5_ok = False
            t5_lines.append("     ❌ ★%s md5 %s ≠ 基线 %s ⇒ 落表被改 ⇒ 判红"
                            % (rel, cur_t, want_t))
        else:
            t5_lines.append("     ✔ %s md5 未变" % rel)
    gc_src = read_text(gate_check_path) or ""
    n_lines = sum(1 for ln in gc_src.split("\n") if SELF_GATE.split("/")[-1] in ln)
    if n_lines != 0:
        t5_ok = False
        t5_lines.append("     ❌ ★本闸名在 %s 里出现 %d 次 ⇒ 零挂链被打破 ⇒ 判红"
                        % (gate_check_rel, n_lines))
    else:
        t5_lines.append("     ✔ 本闸名在 %s 里出现 0 次 (★零挂链·挂不挂是 main 的地界★)"
                        % gate_check_rel)
    blk("T5", "fail-closed + 零写板 + 零落表 + 零挂链自证", t5_ok, t5_lines)

    # ---------- 打印 ----------
    print("=" * 78)
    print("  ISS-446 「板那一趟」HW 侧闸责任三方闭环闸 (★2026-12-03·新建·零挂链★)")
    print("=" * 78)
    for cid, title, ok, lines in blocks:
        print("  %s %-3s %s" % ("OK  " if ok else "FAIL", cid, title))
        for ln in lines:
            print("     " + ln)
    print("-" * 78)
    print("  读数: 链上清单 %d 道 | 仓内闸 %d 道 | 有效在跑 %d 道 | 页面点名 %d 道 | "
          "真缺口 %d 道 | 人工签核台账 %s"
          % (len(chain), len(gates), len(eff), len(named_all), len(derived_gap),
             "存在" if manual_exists else "不存在"))
    fails = [cid for cid, _, ok, _ in blocks if not ok]
    if fails:
        print("★判决: ★红★ ⇒ 红的项: %s" % ", ".join(fails))
        print("★**红的是现状, 不是闸坏了** ★")
        return 1
    print("★判决: ★绿★ ⇒ 三套口径咬合 ⇒ 页面点名的闸都有人负责")
    return 0


# ==============================================================================
# --selftest (★沙盒在 tmp/iss446/ 下·真件一个字节都不碰★)
# ==============================================================================
SANDBOX_GATE_SRC = '''#!/usr/bin/env python3
import json, os, sys
def load(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return {}
led = load(os.environ["RESP_HOOK_LEDGER"])
eff = (led.get("effective_running") or {}).get("entries") or {}
print("EFF " + ",".join(sorted(eff)))
print("LEDGER_OK %d" % len(led))
'''


def _w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def build_sandbox(base, *, hook_entries=None, must_hook=None, manual=None,
                  chain_extra=(), drop_manual=False, board_md5=BOARD_MD5):
    """★建一个沙盒项目根 ★"""
    sb = os.path.join(base, "sb")
    if os.path.isdir(sb):
        shutil.rmtree(sb)
    os.makedirs(sb, exist_ok=True)
    # 门禁链
    gc = ["# 沙盒门禁链",
          "import os", "PROJ = %r" % sb,
          "EXTRA_GATES = [",
          "    (os.path.join(PROJ, \"HW\", \"check_alpha.py\"), \"沙盒闸α\", ()),",
          "    (os.path.join(PROJ, \"HW\", \"check_runner.py\"), \"沙盒闸·会调 β\", ()),",
          "    (os.path.join(PROJ, \"HW\", \"check_gamma.py\"), \"沙盒闸γ\", ()),"]
    for extra in chain_extra:
        gc.append("    (os.path.join(PROJ, %r), %r, ())," % extra)
    gc.append("]")
    gc.append("PINNED_MD5_GATES = []")
    _w(os.path.join(sb, "state/gate_check.py"), "\n".join(gc) + "\n")
    # 闸脚本 (★check_runner 会以进程方式调 check_beta★)
    _w(os.path.join(sb, "HW/check_alpha.py"), "# alpha\n")
    _w(os.path.join(sb, "HW/check_runner.py"),
       "import subprocess\n"
       "CMD = ['python3', 'HW/check_beta.py']\n"
       "def main():\n"
       "    return subprocess.run(CMD).returncode\n")
    _w(os.path.join(sb, "HW/check_beta.py"), "# beta\n")
    _w(os.path.join(sb, "HW/check_gamma.py"), "# gamma\n")
    # 作业面页 (★点名 alpha/beta/gamma★)
    for i, pg in enumerate(DEFAULT_PAGES):
        _w(os.path.join(sb, pg), "# 沙盒作业面页\n"
           "闸: HW/check_alpha.py HW/check_beta.py HW/check_gamma.py\n")
    # 分类台账
    led = {
        "ledger_id": "SANDBOX · 分类台账",
        "classification": {
            "HW/check_alpha.py": {"cat": "A_已挂链"},
            "HW/check_beta.py": {"cat": "A_已挂链"},
            "HW/check_gamma.py": {"cat": "A_已挂链"},
            "HW/check_runner.py": {"cat": "A_已挂链"},
        },
        "must_hook_missing": [{"gate": g, "cat": "B_必挂但漏挂"} for g in (must_hook or [])],
        "effective_running": {"entries": dict(hook_entries or {})},
        "self": {"gate": "HW/check_onepass_gate_hook_coverage.py", "cat": "本闸自身",
                 "hook_status": "待 main 挂链"},
    }
    _w(os.path.join(sb, DEFAULT_HOOK_LEDGER), json.dumps(led, ensure_ascii=False, indent=1))
    # 人工签核台账 (★默认给一条【真签核行】·页 md5 现算★)
    mp = os.path.join(sb, DEFAULT_MANUAL)
    if manual is None and not drop_manual:
        pg_rel = DEFAULT_PAGES[0]
        manual = ("# 人工签核台账 (沙盒)\n"
                  "| 页名 | 闸名 | 页 md5 | 判据读数 | 签字人 | 签字时间 | 备注 |\n"
                  "| %s | HW/check_alpha.py | %s | rc=0 | 沙盒 | 2026-12-03 | 沙盒签核行 |\n"
                  % (pg_rel, md5(os.path.join(sb, pg_rel))))
    if manual is not None and not drop_manual:
        _w(mp, manual)
    # 板 + 三表
    _w(os.path.join(sb, BOARD_REL), "SANDBOX BOARD\n")
    for rel in TABLE_RELS:
        _w(os.path.join(sb, rel), "SANDBOX %s\n" % rel)
    # 沙盒自己的基线 (★板/三表在沙盒里内容不同 ⇒ 基线必须现算★)
    bl = {"board": md5(os.path.join(sb, BOARD_REL)),
          "tables": {rel: md5(os.path.join(sb, rel)) for rel in TABLE_RELS}}
    _w(os.path.join(sb, ".sbx_baseline.json"), json.dumps(bl, ensure_ascii=False))
    return sb


def run_gate(sb, extra_env=None):
    env = dict(os.environ)
    env["RESP_ROOT"] = sb
    env["RESP_HOOK_LEDGER"] = DEFAULT_HOOK_LEDGER
    env["RESP_PAGE_LEDGER"] = DEFAULT_PAGE_LEDGER
    env["RESP_MANUAL"] = DEFAULT_MANUAL
    env["RESP_GATE_CHECK"] = DEFAULT_GATE_CHECK
    env["RESP_PAGES"] = ",".join(DEFAULT_PAGES)
    bl = {}
    bp = os.path.join(sb, ".sbx_baseline.json")
    if os.path.exists(bp):
        try:
            bl = json.load(open(bp, encoding="utf-8"))
        except Exception:  # noqa: BLE001
            bl = {}
    env["RESP_BOARD_MD5"] = (bl or {}).get("board") or BOARD_MD5
    env["RESP_TABLE_MD5"] = json.dumps((bl or {}).get("tables") or TABLE_MD5)
    env["TMPDIR"] = os.path.join(sb, "tmp")
    os.makedirs(env["TMPDIR"], exist_ok=True)
    if extra_env:
        env.update(extra_env)
    p = subprocess.run([sys.executable, os.path.abspath(__file__)],
                       env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       cwd=sb, timeout=300)
    return p.returncode, (p.stdout or b"").decode("utf-8", "replace")


def selftest():
    print("  check_onepass_hw_gate_responsibility.py · --selftest (★反向用例★)")
    base = os.path.join(PROJ, "tmp", "iss446", "selftest")
    os.makedirs(base, exist_ok=True)
    cases = []

    def case(name, cond, detail=""):
        cases.append((name, bool(cond), detail))
        print("   %s %s%s" % ("✔" if cond else "❌", name, (" · " + detail) if detail else ""))

    # ---- 0 · 正向: 全绿沙盒 ----
    sb = build_sandbox(os.path.join(base, "c0"),
                       hook_entries={"HW/check_alpha.py": {}, "HW/check_runner.py": {},
                                     "HW/check_beta.py": {}, "HW/check_gamma.py": {}},
                       must_hook=[],
                       manual=None)
    rc, out = run_gate(sb)
    case("正向·全绿沙盒 rc=0", rc == 0, "rc=%d" % rc)

    # ---- 1 · T1 · 有效在跑清单漏登一条 ⇒ 红 ----
    sb = build_sandbox(os.path.join(base, "c1"),
                       hook_entries={"HW/check_alpha.py": {}, "HW/check_runner.py": {},
                                     "HW/check_gamma.py": {}},   # ★漏登 check_beta★
                       must_hook=[],
                       manual=None)
    rc, out = run_gate(sb)
    case("反向①·有效在跑清单漏登一条 ⇒ T1 红", rc == 1 and "T1" in out, "rc=%d" % rc)

    # ---- 2 · T1 · 登记了但实际不在跑 ⇒ 红 ----
    sb = build_sandbox(os.path.join(base, "c2"),
                       hook_entries={"HW/check_alpha.py": {}, "HW/check_runner.py": {},
                                     "HW/check_beta.py": {}, "HW/check_gamma.py": {},
                                     "HW/check_not_running.py": {}},
                       must_hook=[],
                       manual=None)
    rc, out = run_gate(sb)
    case("反向②·登记了但不在跑 ⇒ T1 红", rc == 1 and "T1" in out, "rc=%d" % rc)

    # ---- 3 · T2 · 页面点名的闸既不在跑也没人签核 ⇒ 红 ----
    sb = build_sandbox(os.path.join(base, "c3"),
                       hook_entries={"HW/check_alpha.py": {}, "HW/check_runner.py": {},
                                     "HW/check_beta.py": {}, "HW/check_gamma.py": {}},
                       must_hook=[],
                       manual=None)
    # 把 beta 从链上摘掉 (★它只被 runner 调 ⇒ 还在有效在跑★) ⇒ 再加一个只在页面上、盘上也没有的闸
    _w(os.path.join(sb, "HW/PCB/BOARD_ONEPASS_PREFLIGHT.md"),
       "# 沙盒作业面页\n闸: HW/check_alpha.py HW/check_ghost.py\n")
    rc, out = run_gate(sb)
    case("反向③·页面点名但盘上没有 ⇒ T2 红 (fail-closed)",
         rc == 1 and "T2" in out and "check_ghost" in out, "rc=%d" % rc)

    # ---- 4 · T3 · 人工签核台账不存在 ⇒ 红 ----
    sb = build_sandbox(os.path.join(base, "c4"),
                       hook_entries={"HW/check_alpha.py": {}, "HW/check_runner.py": {},
                                     "HW/check_beta.py": {}, "HW/check_gamma.py": {}},
                       must_hook=[],
                       manual=None, drop_manual=True)
    rc, out = run_gate(sb)
    case("反向④·人工签核台账不存在 ⇒ T3 红 (★不许当没人要签★)",
         rc == 1 and "T3" in out and "人工签核台账不存在" in out, "rc=%d" % rc)

    # ---- 5 · T3 · 签核行页 md5 与盘面不符 ⇒ 红 ----
    sb = build_sandbox(os.path.join(base, "c5"),
                       hook_entries={"HW/check_alpha.py": {}, "HW/check_runner.py": {},
                                     "HW/check_beta.py": {}, "HW/check_gamma.py": {}},
                       must_hook=[],
                       manual=("# 人工签核台账\n"
                               "| 页名 | 闸名 | 页 md5 | 读数 | 人 | 时间 | 备注 |\n"
                               "| HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | HW/check_alpha.py | "
                               "deadbeefdeadbeefdeadbeefdeadbeef | rc=0 | 测试 | 2026-12-03 | x |\n"))
    rc, out = run_gate(sb)
    case("反向⑤·签核行页 md5 与盘面不符 ⇒ T3 红",
         rc == 1 and "T3" in out and "md5" in out, "rc=%d" % rc)

    # ---- 6 · T4 · 分类台账真漏挂名单与派生真缺口不一致 ⇒ 红 ----
    sb = build_sandbox(os.path.join(base, "c6"),
                       hook_entries={"HW/check_alpha.py": {}, "HW/check_runner.py": {},
                                     "HW/check_beta.py": {}, "HW/check_gamma.py": {}},
                       must_hook=["HW/check_beta.py"],   # ★假红: beta 其实在跑★
                       manual=None)
    rc, out = run_gate(sb)
    case("反向⑥·真漏挂名单含【其实在跑】的闸 ⇒ T4 红",
         rc == 1 and "T4" in out and "check_beta" in out, "rc=%d" % rc)

    # ---- 7 · T5 · 板被写了 ⇒ 红 ----
    sb = build_sandbox(os.path.join(base, "c7"),
                       hook_entries={"HW/check_alpha.py": {}, "HW/check_runner.py": {},
                                     "HW/check_beta.py": {}, "HW/check_gamma.py": {}},
                       must_hook=[],
                       manual=None)
    _w(os.path.join(sb, BOARD_REL), "SANDBOX BOARD CHANGED\n")
    rc, out = run_gate(sb)
    case("反向⑦·板被写 ⇒ T5 红", rc == 1 and "T5" in out and "板 md5" in out, "rc=%d" % rc)

    # ---- 8 · T5 · 本闸被挂链 ⇒ 零挂链自证红 ----
    sb = build_sandbox(os.path.join(base, "c8"),
                       hook_entries={"HW/check_alpha.py": {}, "HW/check_runner.py": {},
                                     "HW/check_beta.py": {}, "HW/check_gamma.py": {}},
                       must_hook=[],
                       manual=None)
    gc_path = os.path.join(sb, "state/gate_check.py")
    _w(gc_path, (read_text(gc_path) or "") + "\n# check_onepass_hw_gate_responsibility.py\n")
    rc, out = run_gate(sb)
    case("反向⑧·本闸被挂链 ⇒ T5 零挂链自证红",
         rc == 1 and "T5" in out and "零挂链" in out, "rc=%d" % rc)

    # ---- 9 · fail-closed · 门禁链解析失败 ⇒ 红 ----
    sb = build_sandbox(os.path.join(base, "c9"),
                       hook_entries={"HW/check_alpha.py": {}, "HW/check_runner.py": {},
                                     "HW/check_beta.py": {}, "HW/check_gamma.py": {}},
                       must_hook=[],
                       manual=None)
    _w(os.path.join(sb, "state/gate_check.py"), "this is not python (((\n")
    rc, out = run_gate(sb)
    case("反向⑨·门禁链解析失败 ⇒ fail-closed 红", rc == 1, "rc=%d" % rc)

    ok = sum(1 for _, c, _ in cases if c)
    total = len(cases)
    print("-" * 70)
    if ok == total:
        print("反向用例: %d/%d 通过" % (ok, total))
        print("ALL TESTS PASS")
        return 0
    print("❌ selftest 失败 %d 项: %s"
          % (total - ok, ", ".join(n for n, c, _ in cases if not c)))
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="ISS-446 HW 侧闸责任三方闭环闸")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--root", default=None)
    ap.add_argument("--hook-ledger", default=None)
    ap.add_argument("--page-ledger", default=None)
    ap.add_argument("--manual", default=None)
    ap.add_argument("--gate-check", default=None)
    ap.add_argument("--pages", default=None)
    ap.add_argument("--board-md5", default=None)
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    root = os.path.abspath(args.root or os.environ.get("RESP_ROOT") or PROJ)
    sandbox = os.path.realpath(root) != os.path.realpath(PROJ)

    def pick(arg, env_name, default):
        if arg:
            return arg
        if sandbox:
            return os.environ.get(env_name) or default
        return default

    hook_ledger = pick(args.hook_ledger, "RESP_HOOK_LEDGER", DEFAULT_HOOK_LEDGER)
    page_ledger = pick(args.page_ledger, "RESP_PAGE_LEDGER", DEFAULT_PAGE_LEDGER)
    manual = pick(args.manual, "RESP_MANUAL", DEFAULT_MANUAL)
    gate_check = pick(args.gate_check, "RESP_GATE_CHECK", DEFAULT_GATE_CHECK)
    pages = DEFAULT_PAGES
    if sandbox:
        pe = os.environ.get("RESP_PAGES")
        if pe:
            pages = tuple(x.strip() for x in pe.split(",") if x.strip())
    if args.pages:
        pages = tuple(x.strip() for x in args.pages.split(",") if x.strip())
    board_md5 = pick(args.board_md5, "RESP_BOARD_MD5", BOARD_MD5)
    table_base = dict(TABLE_MD5)
    if sandbox:
        te = os.environ.get("RESP_TABLE_MD5")
        if te:
            try:
                table_base = json.loads(te)
            except Exception:  # noqa: BLE001
                table_base = dict(TABLE_MD5)

    rc = evaluate(root, hook_ledger, page_ledger, manual, gate_check, pages,
                  board_md5, table_base)
    return rc


if __name__ == "__main__":
    sys.exit(main())
