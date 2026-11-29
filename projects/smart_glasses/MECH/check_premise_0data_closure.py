#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ISS-413 · MECH · 「板那一趟」4 个 `[0数据]` 前提格 (`PQ13`/`PQ14`/`PQ15`/`PQ16`) 收口机器闸

★**判据骨架 (来自任务书 §2.1 · 一条都不许放松)** ★
  T1 四格覆盖 (fail-closed) —— `PQ13`/`PQ14`/`PQ15`/`PQ16` 四格逐格都要有【值 or 显式降级登记】
     ⇒ 缺一格 ⇒ 判红 (★不许「没查到就算过」★)
       T1a 登记层: 依赖图注册表 (ISS-407 `premise_quantities`) 里该格必须已闭合
                    (值 = 数字 + `read_status` != 无真源) 或带显式降级登记 ⇒ ★**现状红** ★
       T1b 本单层: 本真相页 `premise_closure` 里该格必须有【值 or 显式降级登记】(★本单已备好★)
  T2 fail-closed —— 真相页 / 依赖图注册表读不到 · 机器块解析不出来 ⇒ 判红, 不许判绿
     (★不许「查不到就算过」★)
  T3 证据分级齐全 —— 每格必须有 `[官网]`/`[实测]`/`[媒体]`/`[推算]`/`[0数据]` 之一
     + 本地快照路径 或 取数命令
  T4 降级方案必填 —— 每格若仍是 `[0数据]` ⇒ 必须有降级方案
     (★实测样件 / 选官网参数直接满足的替代型号 / 改设计路径绕开它★) ⇒ 缺降级 ⇒ 判红
  T5 影响面已重算 —— `E01`~`E05` 五条【有闸消费】的边 × 新值下要重算什么
     + `E13`/`E15` 两条【无闸直接消费】的边要新落什么数 ⇒ 逐条登记 ⇒ 缺 ⇒ 判红
  T6 板厚档不代拍 —— 真相页只给代价表, 不给「选定值」
     ⇒ 机器块 `decision_taken_here` 必须 = `not_decided_here` ⇒ 出现选定值 ⇒ 判红
  T7 零挂链 + 板指纹自证 —— `grep -c` 本闸名在 `state/gate_check.py` = 0;
     跑完板 md5/mtime/size 必须与基线逐字相同; `state/outbox/` 未动

★**跑法** ★
  python3 MECH/check_premise_0data_closure.py              → rc=1 (★红的是现状, 不是闸故障★)
  python3 MECH/check_premise_0data_closure.py --selftest   → rc=0 · 末行逐字 ALL TESTS PASS

★**本闸零挂链** ★: `state/gate_check.py` 里【没有】本闸 ⇒ 挂链是 main 的地界 (★本闸不代拍★)
★**本闸不改任何既有闸判据/阈值, 不改任何既有页正文, 不写板, 不写 HW/, 不写 state/issue_log.yaml** ★
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PAGE_REL = "MECH/BOARD_ONEPASS_PREMISE_0DATA_CLOSURE.md"
DEP_REL = "MECH/BOARD_ONEPASS_VERDICT_PREMISE_DEPENDENCY.md"
BOARD_REL = "HW/PCB/demo_mainboard.kicad_pcb"
GATE_HOOK_FILE = "state/gate_check.py"
GATE_NAME = "check_premise_0data_closure"

EVIDENCE_LEVELS = ["官网", "实测", "媒体", "推算", "0数据"]
PQ_IDS = ["PQ13", "PQ14", "PQ15", "PQ16"]

# ★E01~E05 = 五条【有闸消费】的边 (必须有闸 + 重算内容); E13/E15 = 两条【无闸直接消费】的边 ★
GATED_EDGES = ["E01", "E02", "E03", "E04", "E05"]
UNGATED_EDGES = ["E13", "E15"]
ALL_EDGES = GATED_EDGES + UNGATED_EDGES

# ★降级方案三类 (T4 判据: 至少覆盖其中一类, 且不许是「等外部确认」★)
DEGRADE_KINDS = ["实测样件", "选官网参数直接满足的替代型号", "改设计路径绕开它"]
BLOCKING_WORDS = ["等收样", "等原厂", "等外部确认", "等回复", "待外部", "等待确认"]

BOARD_BASELINE = {
    "path": BOARD_REL,
    "md5": "611b869e13518c3c023fb178f91a0075",
    "size": 4940213,
    "mtime": "2026-11-06 07:07:17.362193413",
}
OUTBOX_BASELINE = {"tree_md5": "7c5f45e922447340349a224cf05a9807", "files": 22}


class ReadError(Exception):
    pass


# ══════════════════════════════════════════════════════════════════════
# 工具 (只读)
# ══════════════════════════════════════════════════════════════════════
def _read_text(path: str) -> str:
    if not os.path.exists(path):
        raise ReadError("文件不存在: %s" % path)
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def load_page_machine_block(page_path: str) -> dict:
    text = _read_text(page_path)
    fences = re.findall(r"```json\s*(.*?)```", text, re.S)
    if not fences:
        raise ReadError("页面里没有 ```json 机器块: %s" % page_path)
    try:
        blk = json.loads(fences[-1])
    except Exception as e:  # noqa: BLE001
        raise ReadError("机器块解析失败 (%s): %s" % (page_path, e))
    if not isinstance(blk, dict):
        raise ReadError("机器块不是 dict: %s" % page_path)
    return blk


def md5_file(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def board_stat(root: str = None) -> dict:
    root = root or ROOT
    p = os.path.join(root, BOARD_REL)
    st = os.stat(p)
    dt = datetime.datetime.fromtimestamp(st.st_mtime)
    frac = st.st_mtime_ns % 1000000000
    return {
        "md5": md5_file(p),
        "size": st.st_size,
        "mtime": dt.strftime("%Y-%m-%d %H:%M:%S") + ".%09d" % frac,
    }


def outbox_tree_digest(root: str = None) -> tuple:
    root = root or ROOT
    base = os.path.join(root, "state", "outbox")
    if not os.path.isdir(base):
        return None, 0
    files = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames.sort()
        for fn in sorted(filenames):
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            files.append((rel, md5_file(full)))
    files.sort(key=lambda t: t[0])
    blob = "".join("%s  %s\n" % (m, rel) for rel, m in files)
    return hashlib.md5(blob.encode("utf-8")).hexdigest(), len(files)


def grep_count(rel_path: str, needle: str, root: str = None) -> int:
    root = root or ROOT
    p = os.path.join(root, rel_path)
    if not os.path.exists(p):
        return -1
    with open(p, "r", encoding="utf-8", errors="replace") as f:
        return f.read().count(needle)


# ══════════════════════════════════════════════════════════════════════
# 判据 T1 ~ T7 (纯函数 · 便于 selftest 注入合成世界)
# ══════════════════════════════════════════════════════════════════════
def _cell_closed_in_registry(cell: dict) -> bool:
    """依赖图注册表里这一格是否【已闭合】: 值(数字 + 有真源) 或 显式降级登记。"""
    if not isinstance(cell, dict):
        return False
    val = cell.get("current_value")
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        if cell.get("read_status") != "无真源":
            return True
    deg = cell.get("degradation")
    if isinstance(deg, str) and deg.strip():
        return True
    if isinstance(deg, (list, dict)) and deg:
        return True
    return False


def _closure_cell_has_value_or_degradation(c: dict) -> bool:
    if not isinstance(c, dict):
        return False
    v = c.get("value")
    if isinstance(v, dict) and v:
        return True
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return True
    deg = c.get("degradation")
    if isinstance(deg, list) and deg:
        return True
    if isinstance(deg, str) and deg.strip():
        return True
    return False


def check_t1(registry_cells: dict, closure_cells: list) -> list:
    """T1: 四格逐格都要有【值 or 显式降级登记】(登记层 + 本单层, 缺一 ⇒ 红)。"""
    reds = []
    cmap = {}
    for c in (closure_cells or []):
        if isinstance(c, dict) and c.get("id"):
            cmap[c["id"]] = c
    for pid in PQ_IDS:
        reg = registry_cells.get(pid)
        if reg is None:
            reds.append("T1a %s 在依赖图注册表里根本没有这一格" % pid)
        elif not _cell_closed_in_registry(reg):
            reds.append("T1a %s 依赖图注册表里仍是 [%s] / %s ⇒ 未闭合 (值 or 显式降级登记都没有)"
                        % (pid, reg.get("current_value"), reg.get("read_status")))
        if pid not in cmap:
            reds.append("T1b %s 本真相页 premise_closure 里没有这一格" % pid)
        elif not _closure_cell_has_value_or_degradation(cmap[pid]):
            reds.append("T1b %s 本真相页这一格既没有值也没有显式降级登记" % pid)
    return reds


def check_t2(read_errors: list) -> list:
    """T2: 真相页 / 依赖图注册表读不到 · 机器块解析不出来 ⇒ 判红 (fail-closed)。"""
    return ["T2 fail-closed: %s" % e for e in (read_errors or [])]


def check_t3(closure_cells: list) -> list:
    """T3: 每格必须有证据等级 (五级白名单) + 本地快照路径 或 取数命令。"""
    reds = []
    for c in (closure_cells or []):
        if not isinstance(c, dict):
            reds.append("T3 前提格条目不是 dict: %r" % (c,))
            continue
        pid = c.get("id")
        ev = c.get("evidence")
        if ev not in EVIDENCE_LEVELS:
            reds.append("T3 %s 证据等级 %r 不在白名单 %r 里" % (pid, ev, EVIDENCE_LEVELS))
        if not (c.get("local_snapshot") or c.get("read_command")):
            reds.append("T3 %s 既没有本地快照路径也没有取数命令" % pid)
    return reds


def check_t4(registry_cells: dict, closure_cells: list) -> list:
    """T4: 每格若仍是 `[0数据]` ⇒ 必须有降级方案 (三类之一, 且不许挂成外部阻塞)。"""
    reds = []
    cmap = {c.get("id"): c for c in (closure_cells or []) if isinstance(c, dict)}
    for pid in PQ_IDS:
        reg = registry_cells.get(pid) or {}
        val = reg.get("current_value")
        still_zero = (not isinstance(val, (int, float))) or isinstance(val, bool)
        c = cmap.get(pid)
        if c is None:
            continue  # T1b 已报
        degs = c.get("degradation")
        if not isinstance(degs, list) or not degs:
            reds.append("T4 %s 仍是 [%s] ⇒ 必须有降级方案 (现在一条都没有)" % (pid, val))
            continue
        kinds = set()
        for d in degs:
            if isinstance(d, dict):
                kinds.add((d.get("kind") or "").strip())
                detail = str(d.get("detail") or "")
                for w in BLOCKING_WORDS:
                    if w in detail:
                        reds.append("T4 %s 降级方案里出现外部阻塞词 %r ⇒ 不许挂成「等外部确认」"
                                    % (pid, w))
            else:
                reds.append("T4 %s 降级方案条目不是 dict: %r" % (pid, d))
        if not (kinds & set(DEGRADE_KINDS)):
            reds.append("T4 %s 降级方案没有覆盖任何一类 (%r) ⇒ 缺降级" % (pid, DEGRADE_KINDS))
    return reds


def check_t5(impact_rows: list, dep_edges: list) -> list:
    """T5: E01~E05 五条边 × 重算内容 + E13/E15 两条边 × 新落数 ⇒ 逐条登记。"""
    reds = []
    rows = {}
    for r in (impact_rows or []):
        if isinstance(r, dict) and r.get("edge"):
            rows[r["edge"]] = r
    edge_ids = set()
    for e in (dep_edges or []):
        if isinstance(e, dict) and e.get("id"):
            edge_ids.add(e["id"])
    for eid in GATED_EDGES:
        if eid not in edge_ids:
            reds.append("T5 %s 在依赖图 dependency_graph 里不存在 ⇒ 真相页登记它没有依据" % eid)
        r = rows.get(eid)
        if r is None:
            reds.append("T5 %s (有闸消费) 没有登记" % eid)
            continue
        if not (r.get("gates") or []):
            reds.append("T5 %s (有闸消费) 没有登记消费闸" % eid)
        if not (r.get("recompute") or []):
            reds.append("T5 %s (有闸消费) 没有登记「新值下要重算什么」" % eid)
        if not (r.get("numbers") or []):
            reds.append("T5 %s (有闸消费) 没有登记受影响的数" % eid)
    for eid in UNGATED_EDGES:
        if eid not in edge_ids:
            reds.append("T5 %s 在依赖图 dependency_graph 里不存在 ⇒ 真相页登记它没有依据" % eid)
        r = rows.get(eid)
        if r is None:
            reds.append("T5 %s (无闸直接消费) 没有登记" % eid)
            continue
        if r.get("gates"):
            reds.append("T5 %s 是【无闸直接消费】的边 ⇒ 不许登记消费闸" % eid)
        if not (r.get("new_numbers") or []):
            reds.append("T5 %s (无闸直接消费) 没有登记「要新落什么数」" % eid)
        if not (r.get("recompute") or []):
            reds.append("T5 %s (无闸直接消费) 没有登记「要落什么」" % eid)
    return reds


def check_t6(block: dict, page_text: str = "") -> list:
    """T6: 板厚档不代拍 —— 机器块 decision_taken_here 必须 = not_decided_here。"""
    reds = []
    d = (block or {}).get("decision_taken_here")
    if d != "not_decided_here":
        reds.append("T6 机器块 decision_taken_here = %r ⇒ 必须是 'not_decided_here' (不许代拍)" % d)
    td = (block or {}).get("thickness_decision")
    if td is not None and td != "not_decided_here":
        reds.append("T6 机器块 thickness_decision = %r ⇒ 出现选定值 (不许代拍)" % td)
    for k in ("selected_thickness", "chosen_thickness", "decision", "decided_thickness"):
        v = (block or {}).get(k)
        if v is not None and v != "not_decided_here":
            reds.append("T6 机器块出现选定板厚字段 %s = %r ⇒ 不许代拍" % (k, v))
    tiers = (block or {}).get("thickness_cost_table") or []
    if not tiers:
        reds.append("T6 机器块没有板厚档位代价表 ⇒ 只给代价表是硬要求")
    for t in tiers:
        if isinstance(t, dict):
            for k in ("selected", "chosen", "decided", "picked"):
                if t.get(k):
                    reds.append("T6 板厚档 %s 出现选定标记 %s=%r ⇒ 不许代拍"
                                % (t.get("tier"), k, t.get(k)))
    if page_text:
        for w in ("选定板厚", "选定档位", "决定采用", "拍板结果"):
            if w in page_text:
                reds.append("T6 真相页正文出现「%s」⇒ 不许代拍" % w)
    return reds


def check_t7(hook_count: int, board_now: dict, outbox_now: tuple) -> list:
    """T7: 零挂链 + 板三证 + 零外发自证。"""
    reds = []
    if hook_count != 0:
        reds.append("T7 零挂链自证失败: %s 里有 %d 处本闸名 (必须 0)" % (GATE_HOOK_FILE, hook_count))
    for k in ("md5", "size", "mtime"):
        want = BOARD_BASELINE.get(k)
        got = (board_now or {}).get(k)
        if got is None:
            reds.append("T7 板三证实读不到 %s (文件缺失?)" % k)
        elif got != want:
            reds.append("T7 板三证 %s = %r ≠ 基线 %r" % (k, got, want))
    if outbox_now is None or outbox_now[0] != OUTBOX_BASELINE["tree_md5"]:
        reds.append("T7 零外发自证失败: state/outbox/ 树摘要 %r ≠ 基线 %r"
                    % (outbox_now, OUTBOX_BASELINE["tree_md5"]))
    elif outbox_now[1] != OUTBOX_BASELINE["files"]:
        reds.append("T7 零外发自证失败: state/outbox/ 件数 %r ≠ 基线 %r"
                    % (outbox_now[1], OUTBOX_BASELINE["files"]))
    return reds


# ══════════════════════════════════════════════════════════════════════
# 真跑
# ══════════════════════════════════════════════════════════════════════
def run_real(root: str = None) -> int:
    root = root or ROOT
    out = []
    out.append("=" * 78)
    out.append("ISS-413 · MECH 「板那一趟」4 个 [0数据] 前提格收口 · 机器闸")
    out.append("真相页: %s" % PAGE_REL)
    out.append("=" * 78)
    reds = []

    # ---- 读入 (fail-closed) ----
    read_errors = []
    blk = {}
    dep = {}
    try:
        blk = load_page_machine_block(os.path.join(root, PAGE_REL))
    except Exception as e:  # noqa: BLE001
        read_errors.append("真相页机器块读不到/解析失败: %s" % e)
    try:
        dep = load_page_machine_block(os.path.join(root, DEP_REL))
    except Exception as e:  # noqa: BLE001
        read_errors.append("依赖图注册表读不到/解析失败: %s" % e)

    closure_cells = blk.get("premise_closure") or []
    registry_cells = {}
    for p in (dep.get("premise_quantities") or []):
        if isinstance(p, dict) and p.get("id"):
            registry_cells[p["id"]] = p
    dep_edges = dep.get("dependency_graph") or []

    # ---- T2 ----
    t2 = check_t2(read_errors)
    out.append("\n--- T2 fail-closed (真相页 / 依赖图注册表读得到吗) ---")
    if t2:
        for r in t2:
            out.append("  [RED] %s" % r)
    else:
        out.append("  [OK ] 两个机器块都读得到并解析成功")
    reds += t2

    if t2:
        out.append("\nRESULT: FAIL (fail-closed: 读不到就不许判绿)")
        out.append("=" * 78)
        print("\n".join(out))
        return 1

    # ---- T1 ----
    t1 = check_t1(registry_cells, closure_cells)
    out.append("\n--- T1 四格覆盖 (值 or 显式降级登记 · fail-closed) ---")
    for pid in PQ_IDS:
        reg = registry_cells.get(pid) or {}
        c = next((x for x in closure_cells if isinstance(x, dict) and x.get("id") == pid), None)
        out.append("  %-6s 登记层: current_value=%-10s read_status=%-8s | 本单层: 值=%s 降级=%d 条" %
                   (pid, reg.get("current_value"), reg.get("read_status"),
                    "有" if (c and c.get("value")) else "无",
                    len(c.get("degradation") or []) if isinstance(c, dict) else 0))
    for r in t1:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T1 红项 %d 条" % len(t1))
    reds += t1

    # ---- T3 ----
    t3 = check_t3(closure_cells)
    out.append("\n--- T3 证据分级齐全 (五级白名单 + 本地快照路径/取数命令) ---")
    for c in closure_cells:
        if isinstance(c, dict):
            out.append("  %-6s evidence=%-6s snapshot=%-38s cmd=%s" %
                       (c.get("id"), c.get("evidence"), c.get("local_snapshot") or "—",
                        "有" if c.get("read_command") else "无"))
    for r in t3:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T3 红项 %d 条" % len(t3))
    reds += t3

    # ---- T4 ----
    t4 = check_t4(registry_cells, closure_cells)
    out.append("\n--- T4 降级方案必填 ([0数据] 的格必须有可执行降级) ---")
    for c in closure_cells:
        if isinstance(c, dict):
            kinds = [d.get("kind") for d in (c.get("degradation") or []) if isinstance(d, dict)]
            out.append("  %-6s 降级 %d 条: %s" % (c.get("id"), len(kinds), " / ".join(kinds) or "—"))
    for r in t4:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T4 红项 %d 条" % len(t4))
    reds += t4

    # ---- T5 ----
    t5 = check_t5(blk.get("impact_recompute") or [], dep_edges)
    out.append("\n--- T5 影响面已重算 (E01~E05 有闸 + E13/E15 无闸) ---")
    for r in (blk.get("impact_recompute") or []):
        if isinstance(r, dict):
            out.append("  %-5s 闸=%-38s 数=%s 新落=%s" %
                       (r.get("edge"), "·".join(r.get("gates") or []) or "★无闸★",
                        "·".join(r.get("numbers") or []) or "—",
                        "·".join(r.get("new_numbers") or []) or "—"))
    for r in t5:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T5 红项 %d 条" % len(t5))
    reds += t5

    # ---- T6 ----
    try:
        page_text = _read_text(os.path.join(root, PAGE_REL))
    except ReadError:
        page_text = ""
    t6 = check_t6(blk, page_text)
    out.append("\n--- T6 板厚档不代拍 ---")
    out.append("  decision_taken_here = %r · thickness_decision = %r · 代价表 %d 档" %
               (blk.get("decision_taken_here"), blk.get("thickness_decision"),
                len(blk.get("thickness_cost_table") or [])))
    for r in t6:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T6 红项 %d 条" % len(t6))
    reds += t6

    # ---- T7 ----
    hook = grep_count(GATE_HOOK_FILE, GATE_NAME, root=root)
    bstat = board_stat(root=root)
    ob = outbox_tree_digest(root=root)
    t7 = check_t7(hook, bstat, ob)
    out.append("\n--- T7 零挂链 + 板三证 + 零外发 ---")
    out.append("  挂链命中 %d (必须 0)" % hook)
    out.append("  板 md5=%s size=%s mtime=%s" % (bstat["md5"], bstat["size"], bstat["mtime"]))
    out.append("  outbox 摘要=%s (%d 件)" % ob)
    for r in t7:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T7 红项 %d 条" % len(t7))
    reds += t7

    out.append("\n" + "-" * 78)
    out.append("红项合计 %d 条" % len(reds))
    if reds:
        out.append("★**这 4 条红的根因 = 依赖图注册表里那 4 格还没闭合 (★`[0数据]` / `无真源`★)")
        out.append("★ ⇒ 【本单已备好真相页 + 值 + 出处 + 降级方案】, 但 **落表是 main 的地界**")
        out.append("★ ⇒ 板那一趟开工前须由 main 把四格落进 `MECH/BOARD_ONEPASS_VERDICT_PREMISE_DEPENDENCY.md`")
        out.append("★**本闸不改既有页正文 ⇒ 落表后本闸自动转绿 (★T1a 会变绿★)**")
        out.append("RESULT: FAIL (%d 条红项 · ★红的是现状, 不是闸故障★)" % len(reds))
        out.append("=" * 78)
        print("\n".join(out))
        return 1
    out.append("RESULT: PASS (7 条判据全绿)")
    out.append("=" * 78)
    print("\n".join(out))
    return 0


# ══════════════════════════════════════════════════════════════════════
# selftest (正向 ≥1 + 反向 ≥6)
# ══════════════════════════════════════════════════════════════════════
def _fake_world():
    """构造一个【全绿】的合成世界 (只给判据函数用, 不碰真仓库)。"""
    registry = {
        "PQ13": {"id": "PQ13", "current_value": 5.08, "read_status": "有真源"},
        "PQ14": {"id": "PQ14", "current_value": 2.16, "read_status": "有真源"},
        "PQ15": {"id": "PQ15", "current_value": 0.86, "read_status": "有真源"},
        "PQ16": {"id": "PQ16", "current_value": 1.0, "read_status": "有真源"},
    }
    closure = [
        {"id": "PQ13", "value": {"FTS-104-01-F-S": "5.0800"}, "evidence": "官网",
         "local_snapshot": "tmp/iss413/x.pdf", "read_command": "pdftotext ...",
         "degradation": [{"kind": "实测样件", "detail": "卡尺量"},
                         {"kind": "选官网参数直接满足的替代型号", "detail": "换位数"},
                         {"kind": "改设计路径绕开它", "detail": "按厂件本体出件"}]},
        {"id": "PQ14", "value": {"FTS-104-01-F-S": "2.1600"}, "evidence": "官网",
         "local_snapshot": "tmp/iss413/x.pdf", "read_command": "pdftotext ...",
         "degradation": [{"kind": "实测样件", "detail": "卡尺量"}]},
        {"id": "PQ15", "value": {"FTS-104-01-F-S": "0.8600"}, "evidence": "官网",
         "local_snapshot": "tmp/iss413/x.pdf", "read_command": "pdftotext ...",
         "degradation": [{"kind": "改设计路径绕开它", "detail": "按厂件图出件"}]},
        {"id": "PQ16", "value": {"台架板": "1.6000"}, "evidence": "实测",
         "local_snapshot": "HW/PCB/demo_mainboard.kicad_pcb", "read_command": "grep ...",
         "degradation": [{"kind": "选官网参数直接满足的替代型号", "detail": "从代价表里选"}]},
    ]
    impact = [
        {"edge": e, "gates": ["MECH/g_%s.py" % e], "numbers": ["n_%s" % e],
         "recompute": ["重算 %s" % e], "new_numbers": ["new_%s" % e]}
        for e in GATED_EDGES
    ] + [
        {"edge": e, "gates": [], "numbers": ["n_%s" % e],
         "recompute": ["落 %s" % e], "new_numbers": ["new_%s" % e]}
        for e in UNGATED_EDGES
    ]
    edges = [{"id": e, "premises": ["PQ13"], "numbers": ["n_%s" % e], "gates": ["MECH/g_%s.py" % e]}
             for e in GATED_EDGES] + \
            [{"id": e, "premises": ["PQ13"], "numbers": ["n_%s" % e], "gates": []} for e in UNGATED_EDGES]
    block = {"decision_taken_here": "not_decided_here", "thickness_decision": "not_decided_here",
             "thickness_cost_table": [{"tier": "T100", "thickness_mm": 1.0}]}
    board = dict(BOARD_BASELINE)
    board.pop("path", None)
    outbox = (OUTBOX_BASELINE["tree_md5"], OUTBOX_BASELINE["files"])
    return registry, closure, impact, edges, block, board, outbox


def run_selftest() -> int:
    reg, clo, imp, edg, blk, board, ob = _fake_world()
    passed, failed = [], []

    def ok(name, cond):
        (passed if cond else failed).append(name)

    # ---- 正向 ----
    ok("POS-01 合成世界全绿 (T1~T7)",
       check_t1(reg, clo) == [] and check_t2([]) == [] and check_t3(clo) == []
       and check_t4(reg, clo) == [] and check_t5(imp, edg) == [] and check_t6(blk) == []
       and check_t7(0, board, ob) == [])

    # ---- 反向 ----
    ok("NEG-01 T1a 登记层一格没闭合 ⇒ 红",
       len([r for r in check_t1(dict(reg, PQ13={"id": "PQ13", "current_value": "[0数据]",
                                                "read_status": "无真源"}), clo)
            if r.startswith("T1a PQ13")]) == 1)
    ok("NEG-02 T1a 注册表整格缺失 ⇒ 红",
       len([r for r in check_t1({k: v for k, v in reg.items() if k != "PQ15"}, clo)
            if r.startswith("T1a")]) == 1)
    ok("NEG-03 T1b 真相页少一格 ⇒ 红",
       len([r for r in check_t1(reg, clo[:-1]) if r.startswith("T1b")]) == 1)
    ok("NEG-04 T1b 该格既无值也无降级 ⇒ 红",
       len([r for r in check_t1(reg, [dict(c, value=None, degradation=[]) if c["id"] == "PQ13" else c
                                      for c in clo]) if r.startswith("T1b")]) == 1)
    ok("NEG-05 T2 读不到 ⇒ 红 (fail-closed)",
       len(check_t2(["真相页机器块读不到"])) == 1)
    ok("NEG-06 T3 证据等级不在白名单 ⇒ 红",
       len(check_t3([dict(c, evidence="官方") if c["id"] == "PQ13" else c for c in clo])) == 1)
    ok("NEG-07 T3 既无快照也无命令 ⇒ 红",
       len(check_t3([dict(c, local_snapshot=None, read_command=None) if c["id"] == "PQ14" else c
                     for c in clo])) == 1)
    ok("NEG-08 T4 [0数据] 的格没有降级方案 ⇒ 红",
       len([r for r in check_t4({"PQ13": {"current_value": "[0数据]", "read_status": "无真源"},
                                 "PQ14": {"current_value": 2.16, "read_status": "有真源"},
                                 "PQ15": {"current_value": 0.86, "read_status": "有真源"},
                                 "PQ16": {"current_value": 1.0, "read_status": "有真源"}},
                                [dict(c, degradation=[]) if c["id"] == "PQ13" else c for c in clo])
            if r.startswith("T4 PQ13")]) == 1)
    ok("NEG-09 T4 降级方案挂成外部阻塞 ⇒ 红",
       len([r for r in check_t4({"PQ13": {"current_value": "[0数据]", "read_status": "无真源"},
                                 "PQ14": {"current_value": 2.16, "read_status": "有真源"},
                                 "PQ15": {"current_value": 0.86, "read_status": "有真源"},
                                 "PQ16": {"current_value": 1.0, "read_status": "有真源"}},
                                [dict(c, degradation=[{"kind": "实测样件", "detail": "等收样"}])
                                 if c["id"] == "PQ13" else c for c in clo])]) == 1)
    ok("NEG-10 T4 降级方案三类都没覆盖 ⇒ 红",
       len([r for r in check_t4({"PQ13": {"current_value": "[0数据]", "read_status": "无真源"},
                                 "PQ14": {"current_value": 2.16, "read_status": "有真源"},
                                 "PQ15": {"current_value": 0.86, "read_status": "有真源"},
                                 "PQ16": {"current_value": 1.0, "read_status": "有真源"}},
                                [dict(c, degradation=[{"kind": "别的类别", "detail": "x"}])
                                 if c["id"] == "PQ13" else c for c in clo])]) == 1)
    ok("NEG-11 T5 少登记一条有闸边 ⇒ 红",
       len([r for r in check_t5([r for r in imp if r["edge"] != "E05"], edg)
            if r.startswith("T5 E05")]) == 1)
    ok("NEG-12 T5 有闸边没登记重算内容 ⇒ 红",
       len([r for r in check_t5([dict(r, recompute=[]) if r["edge"] == "E02" else r for r in imp], edg)
            if r.startswith("T5 E02")]) == 1)
    ok("NEG-13 T5 无闸边没登记新落数 ⇒ 红",
       len([r for r in check_t5([dict(r, new_numbers=[]) if r["edge"] == "E13" else r for r in imp], edg)
            if r.startswith("T5 E13")]) == 1)
    ok("NEG-14 T5 登记了依赖图里不存在的边 ⇒ 红",
       len([r for r in check_t5(imp, edg[:-1]) if "不存在" in r]) == 1)
    ok("NEG-15 T6 代拍了板厚档 ⇒ 红", len(check_t6(dict(blk, decision_taken_here="1.22"))) == 1)
    ok("NEG-16 T6 档位表里出现 selected 标记 ⇒ 红",
       len(check_t6(dict(blk, thickness_cost_table=[{"tier": "T122", "selected": True}]))) == 1)
    ok("NEG-17 T7 挂链数≠0 ⇒ 红",
       len([r for r in check_t7(1, board, ob) if "零挂链" in r]) == 1)
    ok("NEG-18 T7 板 md5 漂移 ⇒ 红",
       len([r for r in check_t7(0, dict(board, md5="deadbeef"), ob) if "md5" in r]) == 1)
    ok("NEG-19 T7 outbox 动了 ⇒ 红",
       len([r for r in check_t7(0, board, ("x", 22)) if "outbox" in r]) == 1)

    print("=" * 78)
    print("ISS-413 · check_premise_0data_closure · selftest")
    for n in passed:
        print("  [PASS] %s" % n)
    for n in failed:
        print("  [FAIL] %s" % n)
    print("-" * 78)
    print("正向 %d 条 · 反向 %d 条" % (sum(1 for n in passed if n.startswith("POS")),
                                       sum(1 for n in passed if n.startswith("NEG"))))
    if failed:
        print("RESULT: FAIL (%d 条自测不过)" % len(failed))
        return 1
    print("ALL TESTS PASS")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--root", default=None)
    args = ap.parse_args()
    if args.selftest:
        return run_selftest()
    return run_real(root=args.root)


if __name__ == "__main__":
    sys.exit(main())
