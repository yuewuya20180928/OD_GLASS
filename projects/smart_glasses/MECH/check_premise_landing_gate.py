#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ISS-415 · MECH · 「板那一趟」4 格【落表后果闸】(★让「到底落了没有」变成机器可判★)

★**判据骨架 (★比上游 `check_premise_0data_closure.py` 更严·★一条都不许放松★)** ★
  T1  4 格逐格【真落地】(fail-closed) —— 依赖图注册表 (ISS-407 `premise_quantities`) 里
      `PQ13`/`PQ14`/`PQ15`/`PQ16` 每一格都必须:
        T1a 标量值 —— `current_value` 是【数字】(★不许 dict/map·★实测: 落成 map 上游 T1a 不转绿★)
                   + `read_status` != 「无真源」+ `read_error` 为空
                   + `evidence` 在五级白名单里 + `read_point.kind` != 「missing」
                   ⇒ ★**只挂 `degradation` 不落值 ⇒ 判红 (★上游闸在这件事上是假绿的★)** ★
        T1b 值一致 —— 落下的标量必须与真相页 `landing_cells` 里登记的期望值逐字相同
                   (PQ13 5.08 / PQ14 2.16 / PQ15 0.86)
        T1c 板厚档已登记 —— `PQ16` 的标量必须落在真相页 `thickness_tiers` 的 5 档之一
                   (0.41 / 0.8 / 1.0 / 1.22 / 1.6) ⇒ ★**板厚档【没拍/没落】 ⇒ 判红** ★
  T2  fail-closed —— 真相页 / 依赖图注册表 / `service_port_check.py` 读不到 · 机器块解析不出来 ⇒ 判红
  T3  真相页机器块自洽 —— 必须有 10 格矩阵 + 4 格 `landing_cells` + 5 档 `thickness_tiers`
  T4  口径已登记 —— 依赖页 `seven_numbers_current` 的两个必须清空区 X 必须落在
      {6.6100, 6.8800} × {4.0700, 4.3400} 且**两套口径不得混用**
      ⇒ ★**口径没统一进依赖页 ⇒ 判红** ★
  T5  板厚档物理一致 —— 依赖页 `PQ16` 落的板厚必须与 `MECH/service_port_check.py`
      `BASE['pcb_thk']` 一致 ⇒ 不一致 ⇒ 净空/盖板内腔/H 链全对不上 ⇒ 判红
  T6  不代拍 —— 真相页机器块 `decision_taken_here` 必须 = `not_decided_here`
      (★本闸不许替 main 拍板厚/口径/落表批次★)
  T7  零挂链 + 板三证 + 零外发 + 既有闸零改动 —— `grep -c` 本闸名在 `state/gate_check.py` = 0;
      跑完板 md5/mtime/size 必须与基线逐字相同; `state/outbox/` 未动;
      两道既有闸 (`check_debug_seat_3d_fit.py` / `check_debug_seat_rework_spec.py`) md5 未变

★**跑法** ★
  python3 MECH/check_premise_landing_gate.py              → rc=1 (★红的是现状, 不是闸故障★)
  python3 MECH/check_premise_landing_gate.py --selftest   → rc=0 · 末行逐字 ALL TESTS PASS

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

PAGE_REL = "MECH/BOARD_ONEPASS_THICKNESS_CALIBER_MATRIX.md"
DEP_REL = "MECH/BOARD_ONEPASS_VERDICT_PREMISE_DEPENDENCY.md"
SPC_REL = "MECH/service_port_check.py"
BOARD_REL = "HW/PCB/demo_mainboard.kicad_pcb"
GATE_HOOK_FILE = "state/gate_check.py"
GATE_NAME = "check_premise_landing_gate"

# ★两道既有闸 (本单不许改它们 ⇒ T7 要证明它们没被动过) ★
FROZEN_GATES = {
    "MECH/check_debug_seat_3d_fit.py": "667e6006280cc8c0533d8ce8fa39f8be",
    "MECH/check_debug_seat_rework_spec.py": "babadd6b073d691374051ea7409a6a1f",
}

EVIDENCE_LEVELS = ["官网", "实测", "媒体", "推算", "0数据"]
PQ_IDS = ["PQ13", "PQ14", "PQ15", "PQ16"]

# ★两套口径的「必须清空区 X」登记值 (★口径只有两套 ⇒ 机器可判「口径混用」★) ★
CALIBER_X_PAIRS = {(6.61, 4.07): "A", (6.88, 4.34): "B"}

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


def read_pcb_thk(root: str = None):
    """★从 `MECH/service_port_check.py` 源码现读 `BASE['pcb_thk']` (★不 import·★不抄常量★) ★"""
    root = root or ROOT
    src = _read_text(os.path.join(root, SPC_REL))
    m = re.search(r"\"pcb_thk\"\s*:\s*([0-9]*\.?[0-9]+)", src)
    if not m:
        raise ReadError("service_port_check.py 里找不到 BASE['pcb_thk']")
    return float(m.group(1))


# ══════════════════════════════════════════════════════════════════════
# 判据 T1 ~ T7 (纯函数 · 便于 selftest 注入合成世界)
# ══════════════════════════════════════════════════════════════════════
def _is_scalar_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_t1a(registry_cells: dict) -> list:
    """T1a: 四格逐格必须【真落地】(标量 + 有真源 + 证据级 + read_point)。"""
    reds = []
    for pid in PQ_IDS:
        reg = registry_cells.get(pid)
        if reg is None:
            reds.append("T1a %s 在依赖图注册表里根本没有这一格" % pid)
            continue
        val = reg.get("current_value")
        if not _is_scalar_number(val):
            reds.append("T1a %s current_value = %r ⇒ 不是【标量数字】(★不许 dict/map; "
                        "实测: 落成 map 上游 T1a 不转绿★)" % (pid, val))
        if reg.get("read_status") == "无真源":
            reds.append("T1a %s read_status 仍是「无真源」 ⇒ 未闭合" % pid)
        if (reg.get("read_error") or "").strip():
            reds.append("T1a %s read_error 非空 = %r ⇒ 未闭合" % (pid, reg.get("read_error")))
        if reg.get("evidence") not in EVIDENCE_LEVELS:
            reds.append("T1a %s evidence = %r 不在五级白名单 %r 里"
                        % (pid, reg.get("evidence"), EVIDENCE_LEVELS))
        rp = reg.get("read_point")
        if not isinstance(rp, dict) or not rp.get("kind") or rp.get("kind") == "missing":
            reds.append("T1a %s read_point = %r ⇒ 没有【真值读取点】(kind=missing)" % (pid, rp))
        if isinstance(reg.get("degradation"), (list, dict)) and reg.get("degradation") \
                and not _is_scalar_number(val):
            reds.append("T1a %s 只挂了 degradation 没有落值 ⇒ 【降级方案不等于落地】" % pid)
    return reds


def check_t1b(registry_cells: dict, landing_cells: list) -> list:
    """T1b: 落下的标量必须与真相页 landing_cells 登记的期望值逐字相同。"""
    reds = []
    cmap = {}
    for c in (landing_cells or []):
        if isinstance(c, dict) and c.get("id"):
            cmap[c["id"]] = c
    for pid in ("PQ13", "PQ14", "PQ15"):
        want = (cmap.get(pid) or {}).get("expected_value")
        if want is None:
            reds.append("T1b 真相页 landing_cells 里没有 %s 的期望值 ⇒ 本闸无从对拍" % pid)
            continue
        got = (registry_cells.get(pid) or {}).get("current_value")
        if not _is_scalar_number(got):
            continue          # T1a 已报
        if abs(float(got) - float(want)) > 1e-9:
            reds.append("T1b %s 落下的值 %r ≠ 真相页期望值 %r ⇒ 落错值" % (pid, got, want))
    return reds


def check_t1c(registry_cells: dict, tiers: list) -> list:
    """T1c: 板厚档已登记 —— PQ16 的标量必须落在 5 档之一。"""
    reds = []
    vals = [t.get("thickness_mm") for t in (tiers or []) if isinstance(t, dict)]
    vals = [float(v) for v in vals if _is_scalar_number(v)]
    if not vals:
        reds.append("T1c 真相页没有 thickness_tiers ⇒ 本闸无从判「板厚档已登记」")
        return reds
    got = (registry_cells.get("PQ16") or {}).get("current_value")
    if not _is_scalar_number(got):
        return reds         # T1a 已报
    if not any(abs(float(got) - v) <= 1e-9 for v in vals):
        reds.append("T1c PQ16 落下的板厚 %r 不在五档 %r 里 ⇒ 板厚档没登记/登记错了"
                    % (got, sorted(vals)))
    return reds


def check_t2(read_errors: list) -> list:
    """T2: fail-closed —— 读不到就不许判绿。"""
    return ["T2 fail-closed: %s" % e for e in (read_errors or [])]


def check_t3(block: dict) -> list:
    """T3: 真相页机器块自洽 —— 必须有 10 格矩阵 + 4 格 landing_cells + 5 档 thickness_tiers。"""
    reds = []
    combo = block.get("combination_matrix") or []
    if len(combo) != 10:
        reds.append("T3 真相页 combination_matrix 有 %d 行 (期望 10 = 5 档 × 2 口径)" % len(combo))
    else:
        seen = set()
        for r in combo:
            if not isinstance(r, dict):
                reds.append("T3 combination_matrix 里有非 dict 行: %r" % (r,))
                continue
            seen.add((r.get("tier"), r.get("caliber")))
            for e in ("E01", "E02", "E03", "E04", "E05", "E13", "E15"):
                v = (r.get("edges") or {}).get(e)
                if not isinstance(v, dict) or "metric" not in v or "threshold" not in v \
                        or "verdict" not in v:
                    reds.append("T3 combination_matrix %s/%s 缺边 %s 的 数字/阈值/判定"
                                % (r.get("tier"), r.get("caliber"), e))
        if len(seen) != 10:
            reds.append("T3 combination_matrix 的 (档位, 口径) 组合只有 %d 种 (期望 10)" % len(seen))
    lc = block.get("landing_cells") or []
    ids = [c.get("id") for c in lc if isinstance(c, dict)]
    for pid in PQ_IDS:
        if pid not in ids:
            reds.append("T3 真相页 landing_cells 里没有 %s" % pid)
    tiers = block.get("thickness_tiers") or []
    if len(tiers) != 5:
        reds.append("T3 真相页 thickness_tiers 有 %d 档 (期望 5)" % len(tiers))
    return reds


def check_t4(seven: dict) -> list:
    """T4: 口径已登记 —— 两个必须清空区 X 必须落在同一套口径里 (不许混用)。"""
    reds = []
    if not isinstance(seven, dict):
        return ["T4 依赖页 seven_numbers_current 读不到 / 不是 dict"]
    jd = seven.get("j_debug_required_clear_x")
    ju = seven.get("j_uart_required_clear_x")
    if not _is_scalar_number(jd) or not _is_scalar_number(ju):
        reds.append("T4 seven_numbers_current 的 j_debug_required_clear_x=%r / "
                    "j_uart_required_clear_x=%r ⇒ 必须清空区 X 没登记成数字" % (jd, ju))
        return reds
    key = (round(float(jd), 4), round(float(ju), 4))
    if key not in CALIBER_X_PAIRS:
        reds.append("T4 必须清空区 X = (%s, %s) 不在任何一套口径里 (A=%s / B=%s) ⇒ "
                    "口径没统一进依赖页"
                    % (key[0], key[1], list(CALIBER_X_PAIRS)[0], list(CALIBER_X_PAIRS)[1]))
    return reds


def check_t5(registry_cells: dict, pcb_thk) -> list:
    """T5: 板厚档物理一致 —— PQ16 落的板厚必须与 service_port_check.py BASE['pcb_thk'] 一致。"""
    reds = []
    got = (registry_cells.get("PQ16") or {}).get("current_value")
    if not _is_scalar_number(got):
        return reds         # T1a 已报
    if pcb_thk is None:
        reds.append("T5 service_port_check.py 的 BASE['pcb_thk'] 读不到")
        return reds
    if abs(float(got) - float(pcb_thk)) > 1e-9:
        reds.append("T5 PQ16 落的板厚 %r ≠ service_port_check.py BASE['pcb_thk'] = %r ⇒ "
                    "净空/盖板内腔/H 链全对不上 (★同批改★)" % (got, pcb_thk))
    return reds


def check_t6(block: dict, page_text: str = "") -> list:
    """T6: 不代拍 —— 机器块 decision_taken_here 必须 = not_decided_here。"""
    reds = []
    d = (block or {}).get("decision_taken_here")
    if d != "not_decided_here":
        reds.append("T6 机器块 decision_taken_here = %r ⇒ 必须是 'not_decided_here' (不许代拍)" % d)
    for k in ("thickness_decision", "caliber_decision", "landing_decision"):
        v = (block or {}).get(k)
        if v is not None and v != "not_decided_here":
            reds.append("T6 机器块 %s = %r ⇒ 出现选定值 (不许代拍)" % (k, v))
    for k in ("selected_thickness", "chosen_thickness", "decided_thickness", "selected_caliber"):
        v = (block or {}).get(k)
        if v is not None and v != "not_decided_here":
            reds.append("T6 机器块出现选定字段 %s = %r ⇒ 不许代拍" % (k, v))
    if page_text:
        for w in ("选定板厚", "选定档位", "决定采用", "拍板结果", "已拍板"):
            if w in page_text:
                reds.append("T6 真相页正文出现「%s」⇒ 不许代拍" % w)
    return reds


def check_t7(hook_count: int, board_now: dict, outbox_now: tuple, frozen_now: dict) -> list:
    """T7: 零挂链 + 板三证 + 零外发 + 既有闸零改动。"""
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
                    % (outbox_now, outbox_now[0]))
    elif outbox_now[1] != OUTBOX_BASELINE["files"]:
        reds.append("T7 零外发自证失败: state/outbox/ 件数 %r ≠ 基线 %r"
                    % (outbox_now[1], OUTBOX_BASELINE["files"]))
    for rel, want_md5 in FROZEN_GATES.items():
        got = (frozen_now or {}).get(rel)
        if got is None:
            reds.append("T7 既有闸 %s 读不到" % rel)
        elif got != want_md5:
            reds.append("T7 既有闸 %s md5 = %r ≠ 基线 %r ⇒ 本单不许改既有闸" % (rel, got, want_md5))
    return reds


# ══════════════════════════════════════════════════════════════════════
# 真跑
# ══════════════════════════════════════════════════════════════════════
def run_real(root: str = None) -> int:
    root = root or ROOT
    out = []
    out.append("=" * 78)
    out.append("ISS-415 · MECH 「板那一趟」4 格【落表后果闸】")
    out.append("真相页: %s" % PAGE_REL)
    out.append("依赖页: %s" % DEP_REL)
    out.append("=" * 78)
    reds = []

    # ---- 读入 (fail-closed) ----
    read_errors = []
    blk = {}
    dep = {}
    pcb_thk = None
    try:
        blk = load_page_machine_block(os.path.join(root, PAGE_REL))
    except Exception as e:  # noqa: BLE001
        read_errors.append("真相页机器块读不到/解析失败: %s" % e)
    try:
        dep = load_page_machine_block(os.path.join(root, DEP_REL))
    except Exception as e:  # noqa: BLE001
        read_errors.append("依赖图注册表读不到/解析失败: %s" % e)
    try:
        pcb_thk = read_pcb_thk(root)
    except Exception as e:  # noqa: BLE001
        read_errors.append("service_port_check.py 的 BASE['pcb_thk'] 读不到: %s" % e)

    registry_cells = {}
    for p in (dep.get("premise_quantities") or []):
        if isinstance(p, dict) and p.get("id"):
            registry_cells[p["id"]] = p
    seven = dep.get("seven_numbers_current") or {}

    # ---- T2 ----
    t2 = check_t2(read_errors)
    out.append("\n--- T2 fail-closed (真相页 / 依赖页 / pcb_thk 读得到吗) ---")
    if t2:
        for r in t2:
            out.append("  [RED] %s" % r)
    else:
        out.append("  [OK ] 三个真源都读得到并解析成功")
    reds += t2
    if t2:
        out.append("\nRESULT: FAIL (fail-closed: 读不到就不许判绿)")
        out.append("=" * 78)
        print("\n".join(out))
        return 1

    # ---- T1 ----
    out.append("\n--- T1 四格逐格真落地 (标量 + 有真源 + 证据级 + read_point) ---")
    for pid in PQ_IDS:
        reg = registry_cells.get(pid) or {}
        out.append("  %-6s current_value=%-12s read_status=%-8s evidence=%-6s read_point=%s" % (
            pid, reg.get("current_value"), reg.get("read_status"),
            reg.get("evidence"), (reg.get("read_point") or {}).get("kind", "—")))
    t1a = check_t1a(registry_cells)
    t1b = check_t1b(registry_cells, blk.get("landing_cells") or [])
    t1c = check_t1c(registry_cells, blk.get("thickness_tiers") or [])
    for r in t1a + t1b + t1c:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T1 红项 %d 条 (T1a %d / T1b %d / T1c %d)"
               % (len(t1a + t1b + t1c), len(t1a), len(t1b), len(t1c)))
    reds += t1a + t1b + t1c

    # ---- T3 ----
    t3 = check_t3(blk)
    out.append("\n--- T3 真相页机器块自洽 (10 格矩阵 + 4 格 landing_cells + 5 档) ---")
    out.append("  combination_matrix %d 行 · landing_cells %d 条 · thickness_tiers %d 档" % (
        len(blk.get("combination_matrix") or []),
        len(blk.get("landing_cells") or []),
        len(blk.get("thickness_tiers") or [])))
    for r in t3:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T3 红项 %d 条" % len(t3))
    reds += t3

    # ---- T4 ----
    t4 = check_t4(seven)
    out.append("\n--- T4 口径已登记 (两个必须清空区 X 必须同一套口径) ---")
    out.append("  j_debug_required_clear_x=%s · j_uart_required_clear_x=%s"
               % (seven.get("j_debug_required_clear_x"), seven.get("j_uart_required_clear_x")))
    for r in t4:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T4 红项 %d 条" % len(t4))
    reds += t4

    # ---- T5 ----
    t5 = check_t5(registry_cells, pcb_thk)
    out.append("\n--- T5 板厚档物理一致 (PQ16 vs service_port_check.py) ---")
    out.append("  PQ16=%s · BASE['pcb_thk']=%s"
               % ((registry_cells.get("PQ16") or {}).get("current_value"), pcb_thk))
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
    out.append("\n--- T6 不代拍 ---")
    out.append("  decision_taken_here = %r · thickness_decision = %r · caliber_decision = %r"
               % (blk.get("decision_taken_here"), blk.get("thickness_decision"),
                  blk.get("caliber_decision")))
    for r in t6:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T6 红项 %d 条" % len(t6))
    reds += t6

    # ---- T7 ----
    hook = grep_count(GATE_HOOK_FILE, GATE_NAME, root=root)
    bstat = board_stat(root=root)
    ob = outbox_tree_digest(root=root)
    frozen = {}
    for rel in FROZEN_GATES:
        p = os.path.join(root, rel)
        frozen[rel] = md5_file(p) if os.path.isfile(p) else None
    t7 = check_t7(hook, bstat, ob, frozen)
    out.append("\n--- T7 零挂链 + 板三证 + 零外发 + 既有闸零改动 ---")
    out.append("  挂链命中 %d (必须 0)" % hook)
    out.append("  板 md5=%s size=%s mtime=%s" % (bstat["md5"], bstat["size"], bstat["mtime"]))
    out.append("  outbox 摘要=%s (%d 件)" % ob)
    for rel, v in frozen.items():
        out.append("  既有闸 %-42s md5=%s" % (rel, v))
    for r in t7:
        out.append("  [RED] %s" % r)
    out.append("  ⇒ T7 红项 %d 条" % len(t7))
    reds += t7

    out.append("\n" + "-" * 78)
    out.append("红项合计 %d 条" % len(reds))
    if reds:
        out.append("★**红的根因 = 依赖图注册表那 4 格还没【真落地】(标量 + 有真源 + read_point)★")
        out.append("★ ⇒ 【本单已备好真相页 + 10 格矩阵 + 落表清单 (精确到格)】, 但 **落表是 main 的地界**")
        out.append("★ ⇒ 本闸比上游 `check_premise_0data_closure.py` 更严: **只挂降级方案不落值 ⇒ 照样打红**")
        out.append("★**本闸不改任何既有页正文 ⇒ 落表后本闸自动转绿**")
        out.append("RESULT: FAIL (%d 条红项 · ★红的是现状, 不是闸故障★)" % len(reds))
        out.append("=" * 78)
        print("\n".join(out))
        return 1
    out.append("RESULT: PASS (7 条判据全绿 · 4 格已真落地 + 板厚档已登记 + 口径已统一)")
    out.append("=" * 78)
    print("\n".join(out))
    return 0


# ══════════════════════════════════════════════════════════════════════
# selftest (正向 ≥1 + 反向 ≥8)
# ══════════════════════════════════════════════════════════════════════
def _fake_world():
    """构造一个【全绿】的合成世界 (只给判据函数用, 不碰真仓库)。"""
    rp = {"kind": "pdf_callout", "path": "tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf", "pattern": "x"}
    registry = {
        "PQ13": {"id": "PQ13", "current_value": 5.08, "evidence": "官网", "read_status": "有真源",
                 "read_error": "", "read_point": rp},
        "PQ14": {"id": "PQ14", "current_value": 2.16, "evidence": "官网", "read_status": "有真源",
                 "read_error": "", "read_point": rp},
        "PQ15": {"id": "PQ15", "current_value": 0.86, "evidence": "官网", "read_status": "有真源",
                 "read_error": "", "read_point": rp},
        "PQ16": {"id": "PQ16", "current_value": 1.0, "evidence": "实测", "read_status": "有真源",
                 "read_error": "", "read_point": rp},
    }
    landing = [
        {"id": "PQ13", "expected_value": 5.08},
        {"id": "PQ14", "expected_value": 2.16},
        {"id": "PQ15", "expected_value": 0.86},
        {"id": "PQ16", "expected_value": None},
    ]
    tiers = [{"tier": t, "thickness_mm": v} for t, v in
             (("T041", 0.41), ("T080", 0.8), ("T100", 1.0), ("T122", 1.22), ("T160", 1.6))]
    combo = []
    for t in tiers:
        for c in ("A", "B"):
            combo.append({"tier": t["tier"], "caliber": c,
                          "edges": {e: {"metric": 0.0, "threshold": 0.0, "verdict": "过阈"}
                                    for e in ("E01", "E02", "E03", "E04", "E05", "E13", "E15")}})
    block = {"decision_taken_here": "not_decided_here", "thickness_decision": "not_decided_here",
             "caliber_decision": "not_decided_here", "landing_decision": "not_decided_here",
             "landing_cells": landing, "thickness_tiers": tiers, "combination_matrix": combo}
    seven = {"j_debug_required_clear_x": 6.88, "j_uart_required_clear_x": 4.34}
    board = {k: BOARD_BASELINE[k] for k in ("md5", "size", "mtime")}
    outbox = (OUTBOX_BASELINE["tree_md5"], OUTBOX_BASELINE["files"])
    frozen = dict(FROZEN_GATES)
    return registry, landing, tiers, combo, block, seven, board, outbox, frozen


def run_selftest() -> int:
    reg, landing, tiers, combo, block, seven, board, ob, frozen = _fake_world()
    passed, failed = [], []

    def ok(name, cond):
        (passed if cond else failed).append(name)

    # ---- 正向 ----
    ok("POS-01 合成世界全绿 (T1a/T1b/T1c/T2/T3/T4/T5/T6/T7)",
       check_t1a(reg) == [] and check_t1b(reg, landing) == [] and check_t1c(reg, tiers) == []
       and check_t2([]) == [] and check_t3(block) == []
       and check_t4(seven) == [] and check_t5(reg, 1.0) == [] and check_t6(block) == []
       and check_t7(0, board, ob, frozen) == [])

    # ---- 反向 (每条都要真能打红) ----
    ok("NEG-01 T1a 一格 current_value 仍是 [0数据] ⇒ 红",
       len([r for r in check_t1a(dict(reg, PQ13={"id": "PQ13", "current_value": "[0数据]",
                                                "evidence": "0数据", "read_status": "无真源",
                                                "read_error": "无真值读取点 (kind=missing)",
                                                "read_point": {"kind": "missing"}}))
            if r.startswith("T1a PQ13")]) >= 1)
    ok("NEG-02 T1a current_value 落成 dict/map ⇒ 红 (★上游闸会假绿的那一类★)",
       len([r for r in check_t1a(dict(reg, PQ13={"id": "PQ13",
                                                "current_value": {"FTS-104-01-F-S": 5.08},
                                                "evidence": "官网", "read_status": "有真源",
                                                "read_error": "",
                                                "read_point": {"kind": "pdf_callout"}}))
            if "标量" in r]) == 1)
    ok("NEG-03 T1a 只挂 degradation 不落值 ⇒ 红",
       len([r for r in check_t1a(dict(reg, PQ13={"id": "PQ13", "current_value": "[0数据]",
                                                "evidence": "0数据", "read_status": "无真源",
                                                "read_error": "",
                                                "read_point": {"kind": "pdf_callout"},
                                                "degradation": [{"kind": "改设计路径绕开它",
                                                                 "detail": "按厂件出件"}]}))
            if "降级方案不等于落地" in r]) == 1)
    ok("NEG-04 T1a read_status 留『无真源』⇒ 红",
       len([r for r in check_t1a(dict(reg, PQ16={"id": "PQ16", "current_value": 1.0,
                                                "evidence": "实测", "read_status": "无真源",
                                                "read_error": "",
                                                "read_point": {"kind": "pdf_callout"}}))
            if "无真源" in r]) == 1)
    ok("NEG-05 T1a 没有 read_point (kind=missing) ⇒ 红",
       len([r for r in check_t1a(dict(reg, PQ15={"id": "PQ15", "current_value": 0.86,
                                                "evidence": "官网", "read_status": "有真源",
                                                "read_error": "",
                                                "read_point": {"kind": "missing"}}))
            if "read_point" in r]) == 1)
    ok("NEG-06 T1a evidence 不在五级白名单 ⇒ 红",
       len([r for r in check_t1a(dict(reg, PQ14={"id": "PQ14", "current_value": 2.16,
                                                "evidence": "官方", "read_status": "有真源",
                                                "read_error": "",
                                                "read_point": {"kind": "pdf_callout"}}))
            if "白名单" in r]) == 1)
    ok("NEG-07 T1b 落错值 (PQ13 落了 5.08 的邻居) ⇒ 红",
       len([r for r in check_t1b(dict(reg, PQ13={"id": "PQ13", "current_value": 5.09,
                                                "evidence": "官网", "read_status": "有真源",
                                                "read_error": "",
                                                "read_point": {"kind": "pdf_callout"}}), landing)
            if r.startswith("T1b PQ13")]) == 1)
    ok("NEG-08 T1c 板厚落在五档之外 ⇒ 红",
       len([r for r in check_t1c(dict(reg, PQ16={"id": "PQ16", "current_value": 1.5,
                                                "evidence": "实测", "read_status": "有真源",
                                                "read_error": "",
                                                "read_point": {"kind": "pdf_callout"}}), tiers)
            if r.startswith("T1c")]) == 1)
    ok("NEG-09 T1c 真相页没有 thickness_tiers ⇒ 红",
       len([r for r in check_t1c(reg, []) if r.startswith("T1c")]) == 1)
    ok("NEG-10 T2 读不到 ⇒ 红 (fail-closed)",
       len(check_t2(["真相页机器块读不到"])) == 1)
    ok("NEG-11 T3 10 格矩阵少一行 ⇒ 红",
       len([r for r in check_t3(dict(block, combination_matrix=combo[:-1]))
            if "combination_matrix" in r]) == 1)
    ok("NEG-12 T3 缺一条边的数字 ⇒ 红",
       len([r for r in check_t3(dict(block, combination_matrix=[
           {**c, "edges": {k: v for k, v in c["edges"].items() if k != "E13"}}
           for c in combo])) if "E13" in r]) >= 1)
    ok("NEG-13 T3 landing_cells 少一格 ⇒ 红",
       len([r for r in check_t3(dict(block, landing_cells=landing[:3]))
            if "landing_cells" in r]) == 1)
    ok("NEG-14 T4 两套口径混用 (6.61 配 4.34) ⇒ 红",
       len([r for r in check_t4({"j_debug_required_clear_x": 6.61,
                                 "j_uart_required_clear_x": 4.34})]) == 1)
    ok("NEG-15 T4 必须清空区 X 没登记成数字 ⇒ 红",
       len(check_t4({"j_debug_required_clear_x": "[0数据]",
                     "j_uart_required_clear_x": "[0数据]"})) == 1)
    ok("NEG-16 T5 PQ16 与 service_port_check.py 的 pcb_thk 不一致 ⇒ 红",
       len([r for r in check_t5(dict(reg, PQ16={"id": "PQ16", "current_value": 1.22,
                                                "evidence": "实测", "read_status": "有真源",
                                                "read_error": "",
                                                "read_point": {"kind": "py_dict_value"}}), 1.0)
            if r.startswith("T5")]) == 1)
    ok("NEG-17 T6 代拍了板厚档 ⇒ 红",
       len(check_t6(dict(block, decision_taken_here="1.22"))) == 1)
    ok("NEG-18 T6 出现 selected_caliber ⇒ 红",
       len(check_t6(dict(block, selected_caliber="B"))) == 1)
    ok("NEG-19 T7 挂链数≠0 ⇒ 红",
       len([r for r in check_t7(1, board, ob, frozen) if "零挂链" in r]) == 1)
    ok("NEG-20 T7 板 md5 漂移 ⇒ 红",
       len([r for r in check_t7(0, dict(board, md5="deadbeef"), ob, frozen) if "md5" in r]) == 1)
    ok("NEG-21 T7 outbox 动了 ⇒ 红",
       len([r for r in check_t7(0, board, ("x", 22), frozen) if "outbox" in r]) == 1)
    ok("NEG-22 T7 既有闸被改了 ⇒ 红",
       len([r for r in check_t7(0, board, ob, dict(frozen, **{"MECH/check_debug_seat_3d_fit.py": "x"}))
            if "既有闸" in r]) == 1)

    print("=" * 78)
    print("ISS-415 · check_premise_landing_gate · selftest")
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
