#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-442 · mech-lead · 「板那一趟」板侧动作清单 ⇄ 结构侧判据的【跨域差集】机器闸

★★★**它守的是什么**★★★
  ★**板侧动作清单 (今天 42 条) 里, 有哪一条结构侧【一条判据都没覆盖】** ★★
  ⇒ ★**板侧加一条动作 ⇒ 结构侧必须显式认领 (claimed) 或显式豁免 (exempt)★ ⇒ 否则判红** ★

★★★**为什么必须建这道闸 (★它填的是谁都没填的那个洞★)**★★★
  ★**HW 侧已经有**: `HW/check_onepass_boardside_universe_delta.py` (板侧项全集的【双向】差集闸)
  + `HW/check_onepass_veto_to_boardside_gap.py` (否决项 → 板侧动作) + `HW/check_onepass_patch_landing_gate.py` (落地闸)
  ⇒ ★**HW 侧自己那 42 条之间】的差集已经有机闸 ⇒ 缺的是【跨到 MECH 侧】的那一刀** ★
  ★**2026-11-30 11:42 的实测**: 板侧清单从 33 条长到 42 条 (B34~B42) ⇒ ★**这 9 条在 MECH/ 目录里命中数 = 0/0/0/0/0/0/0/0/0** ★
  ⇒ ★**结构侧一条都不知道 ⇒ 其中 7 条直接动结构侧的量 ⇒ 而当天没有任何一侧的判据覆盖它们** ★

★★★**真源判定 (★本闸自己拍的, 理由在下面★)**★★★
  ★**上游真源 = `state/_iss277_build_preflight.py` 的 `ITEMS_RAW`** (★生成器★ ⇒ 板侧动作的【定义】在那里★)
  ★**盘面载体 = `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的 items JSON** (★生成器的产物 ⇒ 板那一趟【真正会照着做】的清单在那里★)
  ⇒ ★**本闸两个都读**: ① 载体页 (判差集用) ② 生成器 (只读 AST 取 id 集合, 与载体页逐条对拍)
  ⇒ ★**两者 id 集合不一致 ⇒ 判红** (★页被手改过 / 生成器被改过 ⇒ 本闸的读数不可信★)

★★★**结构侧登记册 (★豁免的口子·但不许是空壳★)**★★★
  ★**`MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json`** ★
  ★**每条板侧动作一条登记**, status ∈ {claimed, exempt, pending}:
    · claimed = 结构侧已有判据/前提覆盖 (理由栏给判据载体 file:line)
    · exempt  = 结构侧已审过, 不动结构侧任何几何量 (★理由栏非空 + 证据指针非空★)
    · pending = ★结构侧尚未裁定 ⇒ 本闸判红并逐条点名★
  ★**每条登记绑定 `bound_sha1 = sha1(id|source_iss|title)` ⇒ 板侧改了标题/来源单 ⇒ 那条登记自动过期 ⇒ 判红 (强制复审)★**
  ★**T6 防空壳**: exempt 条目必须【理由非空 + 来源单号非空 + 证据指针非空】, 且【不许把全部板侧动作都豁免】⇒ 否则判红★

★**用法** ★
  `python3 MECH/check_onepass_boardside_mech_delta.py --selftest`   # rc=0 · 末行 `ALL TESTS PASS`
  `python3 MECH/check_onepass_boardside_mech_delta.py`                # ★**裸跑 rc=1 = 现状有差集 (红的是现状, 不是闸坏了)**★
★★**env 覆盖 (★给反向用例用★)**: `MECHBM_PREFLIGHT` / `MECHBM_REGISTRY` / `MECHBM_GENERATOR` / `MECHBM_PCB` / `MECHBM_GATECHECK` ★

★**硬边界**: ★只读 (绝不 open(path,"w") 到盘面件) · 零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · 零挂链 · 零外发 ★
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

GATE_NAME = "check_onepass_boardside_mech_delta"

PREFLIGHT = os.environ.get("MECHBM_PREFLIGHT") or os.path.join(
    PROJ, "HW", "PCB", "BOARD_ONEPASS_PREFLIGHT.md")
REGISTRY = os.environ.get("MECHBM_REGISTRY") or os.path.join(
    PROJ, "MECH", "BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json")
GENERATOR = os.environ.get("MECHBM_GENERATOR") or os.path.join(
    PROJ, "state", "_iss277_build_preflight.py")
PCB = os.environ.get("MECHBM_PCB") or os.path.join(
    PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
GATECHECK = os.environ.get("MECHBM_GATECHECK") or os.path.join(
    PROJ, "state", "gate_check.py")

TABLES = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME_NS = 1793920037362193413

REG_SCHEMA = "iss442.mech_boardside_claim_registry.v1"
STATUSES = ("claimed", "exempt", "pending")
OK_STATUSES = ("claimed", "exempt")

FAILS = []
NOTES = []
QUIET = False


def fail(msg):
    FAILS.append(msg)
    if not QUIET:
        print("[FAIL] " + msg)


def note(msg):
    NOTES.append(msg)
    if not QUIET:
        print("  · " + msg)


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except Exception:
        return None


def md5_of(path):
    try:
        h = hashlib.md5()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None


def parse_preflight_items(text):
    """★从板侧清单页取 items (★与既有覆盖度闸同法★) ⇒ 读不到 ⇒ None (fail-closed)★"""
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


def parse_generator_ids(path):
    """★只读 AST 取生成器 ITEMS_RAW 的 id 集合 (★绝不 import/执行生成器★) ⇒ 读不到 ⇒ None★"""
    text = read_text(path)
    if not text:
        return None
    try:
        tree = ast.parse(text)
    except Exception:
        return None
    ids = []
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for tgt in node.targets:
            if not (isinstance(tgt, ast.Name) and tgt.id == "ITEMS_RAW"):
                continue
            try:
                elts = ast.literal_eval(node.value)
            except Exception:
                # ★有元素是运行期算出来的 (例: B33 用 PL[...]) ⇒ 退化成逐元素取 id★
                elts = []
                for e in getattr(node.value, "elts", []):
                    if isinstance(e, ast.Tuple) and e.elts and isinstance(e.elts[0], ast.Constant):
                        elts.append((e.elts[0].value,))
                    else:
                        elts.append(None)
            for e in elts:
                if e and isinstance(e[0], str):
                    ids.append(e[0])
    return ids or None


def bound_sha1(item):
    raw = "%s|%s|%s" % (item.get("id"), item.get("source_iss") or "", item.get("title") or "")
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()


# ==============================================================================
# T1 · 跨域差集判据 (★核心★)
# ==============================================================================
def judge(preflight_text, registry, generator_ids, reg_path_ok=True):
    """返回 (red_set: list[str], n_board, n_claimed, n_exempt, n_pending)"""
    items = parse_preflight_items(preflight_text)
    if items is None:
        fail("T1 ★板侧动作清单读不到 (items JSON 解析失败 / 清单页不可读) ⇒ fail-closed 判红★")
        return [], 0, 0, 0, 0
    board = {}
    for it in items:
        if isinstance(it, dict) and it.get("id"):
            board[it["id"]] = it
    if not board:
        fail("T1 ★板侧动作清单 items 为空 ⇒ 判红★")
        return [], 0, 0, 0, 0

    # ---- 载体页 ⇄ 生成器 逐条对拍 (★页被手改 / 生成器被改 ⇒ 判红★) ----
    if generator_ids is None:
        fail("T1 ★生成器读不到 (state/_iss277_build_preflight.py) ⇒ fail-closed 判红★")
        gen = None
    else:
        gen = set(generator_ids)
        diff = sorted(set(board) ^ gen)
        if diff:
            fail("T1 ★板侧清单页 ⇄ 生成器 ITEMS_RAW 的 id 集合不一致 ⇒ 判红★ · 差异: %s" % (diff,))
    if not reg_path_ok or not isinstance(registry, dict):
        fail("T1 ★结构侧登记册读不到 / 格式不对 ⇒ fail-closed 判红★")
        return sorted(board), len(board), 0, 0, 0
    if registry.get("schema") != REG_SCHEMA:
        fail("T1 ★登记册 schema 不对: %r (期望 %r) ⇒ 判红★" % (registry.get("schema"), REG_SCHEMA))
    entries = registry.get("entries")
    if not isinstance(entries, dict) or not entries:
        fail("T1 ★登记册 entries 为空 ⇒ 判红★")
        return sorted(board), len(board), 0, 0, 0

    red = []
    n_claimed = n_exempt = n_pending = 0
    for bid in sorted(board):
        e = entries.get(bid)
        if not isinstance(e, dict):
            fail("T1 ★板侧动作 `%s` 结构侧【一条登记都没有】⇒ 跨域差集命中 ⇒ 判红★" % bid)
            red.append(bid)
            continue
        st = e.get("status")
        if st not in STATUSES:
            fail("T1 ★`%s` 的登记 status 非法: %r (期望 %s) ⇒ 判红★" % (bid, st, list(STATUSES)))
            red.append(bid)
            continue
        if st == "claimed":
            n_claimed += 1
        elif st == "exempt":
            n_exempt += 1
        else:
            n_pending += 1
            red.append(bid)
            fail("T1 ★板侧动作 `%s` 结构侧【尚未裁定】(登记 status=pending) ⇒ 跨域差集命中 ⇒ 判红★" % bid)
    # ---- 登记册里有、板侧清单里没有的 (★过期登记 ⇒ 判红★) ----
    for bid in sorted(set(entries) - set(board)):
        fail("T1 ★登记册里的 `%s` 板侧清单里已经没有了 (过期登记) ⇒ 判红★" % bid)
        red.append(bid)
    return red, len(board), n_claimed, n_exempt, n_pending


# ==============================================================================
# T6 · 登记册自守 (★豁免不许是空壳★)
# ==============================================================================
def judge_registry_selfguard(registry, board):
    if not isinstance(registry, dict):
        fail("T6 ★登记册读不到 ⇒ 判红★")
        return
    entries = registry.get("entries") or {}
    if not isinstance(entries, dict):
        fail("T6 ★登记册 entries 格式不对 ⇒ 判红★")
        return
    n_exempt = 0
    for bid, e in sorted(entries.items()):
        if not isinstance(e, dict):
            fail("T6 ★`%s` 登记条目格式不对 ⇒ 判红★" % bid)
            continue
        if e.get("status") not in STATUSES:
            fail("T6 ★`%s` status 非法 ⇒ 判红★" % bid)
        reason = (e.get("reason") or "").strip()
        if not reason:
            fail("T6 ★`%s` 的登记【没有理由】⇒ 豁免/认领是空壳 ⇒ 判红★" % bid)
        if not (e.get("source_iss") or "").strip():
            fail("T6 ★`%s` 的登记【没有来源单号】⇒ 判红★" % bid)
        ev = e.get("evidence")
        if not (isinstance(ev, list) and ev):
            fail("T6 ★`%s` 的登记【没有证据指针】⇒ 判红★" % bid)
        if e.get("status") == "exempt":
            n_exempt += 1
        # ---- 绑定哈希: 板侧改了标题/来源单 ⇒ 这条登记过期 ⇒ 判红 ----
        item = board.get(bid)
        if item is not None:
            want = bound_sha1(item)
            if e.get("bound_sha1") != want:
                fail("T6 ★`%s` 的登记【已过期】(板侧这条的 id/来源单/标题变了 ⇒ bound_sha1 不匹配) ⇒ 判红★ "
                     "· 页 %r vs 登记 %r" % (bid, want, e.get("bound_sha1")))
    # ---- 防「全都豁免」空壳 ----
    if board and n_exempt >= len(board):
        fail("T6 ★登记册把【全部 %d 条】板侧动作都豁免了 ⇒ 空壳豁免 ⇒ 判红★" % len(board))


# ==============================================================================
# T3/T4/T5 · fail-closed · 零写板自证 · 零挂链自证
# ==============================================================================
def judge_failclosed():
    for label, path in (("板侧动作清单页", PREFLIGHT), ("结构侧登记册", REGISTRY),
                        ("板侧动作生成器", GENERATOR), ("板文件", PCB),
                        ("门禁链", GATECHECK)):
        if not os.path.isfile(path):
            fail("T3 ★%s 读不到 (%s) ⇒ fail-closed 判红 (不许『没读到就当过』)★" % (label, path))


def judge_zero_write():
    st = os.stat(PCB)
    md5 = md5_of(PCB)
    if md5 != BOARD_MD5:
        fail("T4 ★板 md5 ≠ 基线 (%s vs %s) ⇒ 板被写过 ⇒ 判红★" % (md5, BOARD_MD5))
    if st.st_size != BOARD_SIZE:
        fail("T4 ★板 size ≠ 基线 (%d vs %d) ⇒ 判红★" % (st.st_size, BOARD_SIZE))
    if st.st_mtime_ns != BOARD_MTIME_NS:
        fail("T4 ★板 mtime_ns ≠ 基线 (%d vs %d) ⇒ 判红★" % (st.st_mtime_ns, BOARD_MTIME_NS))
    for rel, want in sorted(TABLES.items()):
        got = md5_of(os.path.join(PROJ, rel))
        if got != want:
            fail("T4 ★真源表 %s md5 ≠ 基线 (%s vs %s) ⇒ 落表了 ⇒ 判红★" % (rel, got, want))


def judge_zero_hook():
    text = read_text(GATECHECK)
    if text is None:
        fail("T5 ★门禁链 state/gate_check.py 读不到 ⇒ 判红★")
        return
    n = text.count(GATE_NAME)
    if n:
        fail("T5 ★本闸已被挂进 state/gate_check.py (grep 命中 %d 处) ⇒ 零挂链纪律被破坏 ⇒ 判红★" % n)
    else:
        note("T5 零挂链自证: grep '%s' state/gate_check.py = 0 ✔" % GATE_NAME)


# ==============================================================================
# 主流程
# ==============================================================================
def run_live():
    print("=" * 92)
    print("ISS-442 · 跨域差集闸 (板侧动作清单 ⇄ 结构侧判据) — mech-lead 2026-11-30")
    print("=" * 92)
    print("  板侧动作清单页 : %s" % PREFLIGHT)
    print("  上游真源(生成器): %s" % GENERATOR)
    print("  结构侧登记册    : %s" % REGISTRY)
    print("")
    judge_failclosed()
    preflight_text = read_text(PREFLIGHT)
    reg_text = read_text(REGISTRY)
    registry = None
    if reg_text:
        try:
            registry = json.loads(reg_text)
        except Exception as exc:
            fail("T1 ★登记册 JSON 解析失败: %s ⇒ fail-closed 判红★" % exc)
    gen_ids = parse_generator_ids(GENERATOR)
    red, n_board, n_claimed, n_exempt, n_pending = judge(preflight_text, registry, gen_ids,
                                                         reg_path_ok=registry is not None)
    board = {}
    items = parse_preflight_items(preflight_text) or []
    for it in items:
        if isinstance(it, dict) and it.get("id"):
            board[it["id"]] = it
    judge_registry_selfguard(registry, board)
    judge_zero_write()
    judge_zero_hook()

    print("")
    print("  板侧动作条数 = %d · 结构侧 claimed %d / exempt %d / pending %d" % (n_board, n_claimed, n_exempt, n_pending))
    if red:
        print("")
        print("  ★★跨域差集 (结构侧一条判据都没覆盖的板侧动作) = %d 条★★" % len(red))
        for bid in red:
            it = board.get(bid) or {}
            e = ((registry or {}).get("entries") or {}).get(bid) or {}
            print("    · %-24s source_iss=%-8s title=%s" % (bid, it.get("source_iss") or "?", (it.get("title") or "")[:70]))
            if e.get("reason"):
                print("        登记理由: %s" % e["reason"][:200])
        print("")
        print("  ★★红的是【现状】, 不是闸坏了 ★★ — 结构侧把 pending 条裁成 claimed/exempt ⇒ 本闸自己转绿★★")
    else:
        print("")
        print("  ✅ 跨域差集 = 0 条 (板侧 %d 条动作全部被结构侧认领或显式豁免)" % n_board)
    return 1 if FAILS else 0


# ==============================================================================
# --selftest (★反向用例: 证明它真在读盘面, 不是写死的清单★)
# ==============================================================================
def selftest():
    global FAILS, QUIET
    print("=" * 92)
    print("ISS-442 · 跨域差集闸 --selftest (★反向用例★)")
    print("=" * 92)
    preflight_text = read_text(PREFLIGHT)
    reg_text = read_text(REGISTRY)
    registry = json.loads(reg_text) if reg_text else None
    gen_ids = parse_generator_ids(GENERATOR)
    base_items = parse_preflight_items(preflight_text) or []
    base_board = {it["id"]: it for it in base_items if isinstance(it, dict) and it.get("id")}

    def fresh():
        global FAILS, QUIET
        FAILS = []
        QUIET = True          # ★反向用例期间不刷 [FAIL] 行 (只收不刷)★

    ok = 0

    # ---- R1 · 基准: ★★闸的读数必须与登记册现状三方一致 (★2026-12-03 20:5x main·真值同步·不是放宽判据★)★★
    # ★**为什么改 (★写清楚·免得以后当放宽判据★)★**: 闸自己的文档写着「★结构侧把 pending 条裁成 claimed/exempt
    #   ⇒ 本闸自己转绿★」⇒ ★**「转绿」才是本闸的正常终态** ⇒ ⇒ 硬断言「基准必须红」= 断言「必须永远没裁完」
    #   = ★**过期断言** ⇒ ⇒ 改成 ★**三方一致断言** (★红项集合 = 登记册 pending 集合 · 桶数 claimed/exempt/pending 相等
    #   · 板侧条数 = 清单页条数★) ⇒ ★**判据 T1~T6 一个字没动** ★
    fresh()
    red, n, c, e, p = judge(preflight_text, registry, gen_ids)
    reg_cnt = {"claimed": 0, "exempt": 0, "pending": 0}
    for _v in (registry.get("entries") or {}).values():
        if isinstance(_v, dict) and _v.get("status") in reg_cnt:
            reg_cnt[_v["status"]] += 1
    pend_now = sorted(k for k, v in (registry.get("entries") or {}).items()
                       if isinstance(v, dict) and v.get("status") == "pending")
    if sorted(red) != pend_now:
        print("  ❌ R1 失败: 闸点名的红项 %s ≠ 登记册 pending %s" % (sorted(red), pend_now)); return 1
    if (c, e, p) != (reg_cnt["claimed"], reg_cnt["exempt"], reg_cnt["pending"]):
        print("  ❌ R1 失败: 闸的桶数 claimed/exempt/pending = %s ≠ 登记册 %s"
              % ((c, e, p), (reg_cnt["claimed"], reg_cnt["exempt"], reg_cnt["pending"]))); return 1
    if n != len(base_board):
        print("  ❌ R1 失败: 板侧条数读到了 %d, 期望 %d" % (n, len(base_board))); return 1
    print("  ✅ R1: 闸读数与登记册现状一致 (判红 %d 条 = 登记册 pending %d 条 · 桶数 claimed/exempt/pending = %d/%d/%d) 且板侧条数 = %d ✔"
          % (len(red), len(pend_now), c, e, p, n)); ok += 1

    # ---- R2 · 反向用例: 在板侧清单里加一条动作 ⇒ 必须判红并点名 ----
    fresh()
    new_id = "B99_SYNTH_DELTA_PROBE"
    synth = {"id": new_id, "source_iss": "ISS-999", "title": "★合成探针: 板侧加了一条, 结构侧没认领★",
             "current_state": "-", "action": "-", "criterion": "-", "step": "S6",
             "blocked_by": "-", "evidence": "[实测]"}
    items2 = list(base_items) + [synth]
    blob = json.dumps({"schema": "board-onepass-preflight/v1", "frame": "B160x100", "items": items2},
                      ensure_ascii=False, indent=1)
    text2 = re.sub(r"```json\s*\{.*?\}\s*```", "```json\n%s\n```" % blob, preflight_text, count=1, flags=re.S)
    red2, n2, _, _, _ = judge(text2, registry, gen_ids)
    if new_id not in red2:
        print("  ❌ R2 失败: 板侧加了一条动作, 闸没点名它 (red=%s)" % red2); return 1
    if n2 != len(base_board) + 1:
        print("  ❌ R2 失败: 加了一条后板侧条数 = %d, 期望 %d" % (n2, len(base_board) + 1)); return 1
    print("  ✅ R2: 板侧加一条 ⇒ 闸当场判红并点名 %s (★证明它真在读盘面★) ✔" % new_id); ok += 1

    # ---- R3 · 反向用例: 板侧清单页读不到 ⇒ fail-closed 判红 ----
    fresh()
    judge("", registry, gen_ids)
    if not FAILS:
        print("  ❌ R3 失败: 清单页读不到竟然没判红"); return 1
    print("  ✅ R3: 清单页读不到 ⇒ fail-closed 判红 ✔"); ok += 1

    # ---- R4 · 反向用例: 登记册读不到 ⇒ fail-closed 判红 ----
    fresh()
    judge(preflight_text, None, gen_ids, reg_path_ok=False)
    if not FAILS:
        print("  ❌ R4 失败: 登记册读不到竟然没判红"); return 1
    print("  ✅ R4: 登记册读不到 ⇒ fail-closed 判红 ✔"); ok += 1

    # ---- R5 · 反向用例: 生成器 id 集合与页不一致 ⇒ 判红 ----
    fresh()
    judge(preflight_text, registry, ["B01_REF_SUFFIX"] + ["GHOST_%d" % i for i in range(3)])
    if not any("生成器" in f for f in FAILS):
        print("  ❌ R5 失败: 页 ⇄ 生成器 id 不一致竟然没判红"); return 1
    print("  ✅ R5: 页 ⇄ 生成器 id 集合不一致 ⇒ 判红 ✔"); ok += 1

    # ---- R6 · 反向用例: 登记册里把一条 claimed 改成无理由 ⇒ T6 判红 ----
    fresh()
    bad = json.loads(json.dumps(registry))
    first = sorted(bad["entries"])[0]
    bad["entries"][first]["reason"] = ""
    judge_registry_selfguard(bad, base_board)
    if not FAILS:
        print("  ❌ R6 失败: 无理由的登记竟然没判红"); return 1
    print("  ✅ R6: 登记无理由 ⇒ T6 判红 ✔"); ok += 1

    # ---- R7 · 反向用例: 全部豁免的空壳登记 ⇒ 判红 ----
    fresh()
    shell = json.loads(json.dumps(registry))
    for k in shell["entries"]:
        shell["entries"][k]["status"] = "exempt"
        shell["entries"][k]["reason"] = "x"
        shell["entries"][k]["source_iss"] = "ISS-000"
        shell["entries"][k]["evidence"] = ["x"]
    judge_registry_selfguard(shell, base_board)
    if not any("空壳" in f for f in FAILS):
        print("  ❌ R7 失败: 全豁免的空壳登记竟然没判红"); return 1
    print("  ✅ R7: 「全都豁免」的空壳登记 ⇒ 判红 ✔"); ok += 1

    # ---- R8 · 反向用例: 板侧改了标题 ⇒ 登记的 bound_sha1 过期 ⇒ 判红 ----
    fresh()
    items3 = json.loads(json.dumps(base_items))
    for it in items3:
        if it.get("id") == first:
            it["title"] = (it.get("title") or "") + " (★板侧改了标题★)"
    board3 = {it["id"]: it for it in items3 if isinstance(it, dict) and it.get("id")}
    judge_registry_selfguard(registry, board3)
    if not any("已过期" in f for f in FAILS):
        print("  ❌ R8 失败: 板侧改标题竟然没让登记过期"); return 1
    print("  ✅ R8: 板侧改标题 ⇒ 登记 bound_sha1 过期 ⇒ 判红 ✔"); ok += 1

    # ---- R9 · 登记册必须覆盖板侧全部条目 ----
    fresh()
    short = json.loads(json.dumps(registry))
    short["entries"].pop(sorted(short["entries"])[0], None)
    judge(preflight_text, short, gen_ids)
    if not any("一条登记都没有" in f for f in FAILS):
        print("  ❌ R9 失败: 登记册缺一条竟然没判红"); return 1
    print("  ✅ R9: 登记册漏登一条 ⇒ 判红 ✔"); ok += 1

    fresh()
    QUIET = False
    print("")
    print("─" * 92)
    if FAILS:
        print("★ selftest 失败 (%d 条) ★" % len(FAILS))
        for f in FAILS:
            print("   " + f)
        return 1
    print("★ selftest: %d/%d 条反向用例全抓到 ✔" % (ok, ok))
    print("ALL TESTS PASS")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    return run_live()


if __name__ == "__main__":
    sys.exit(main())
