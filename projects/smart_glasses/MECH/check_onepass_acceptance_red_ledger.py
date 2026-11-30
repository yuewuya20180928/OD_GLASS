#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-444 · mech-lead · 「板那一趟」结构侧验收链【红项台账闸】

★★★**它守的是什么**★★★
  ★**结构侧验收链今天为什么是红的、每一条红什么时候能归零 —— 有没有被逐条钉住** ★★
  ⇒ ★**台账必须 100% 覆盖上游闸实跑读到的全部红项** (★不许用「归并成一条」的方式绕过★)
  ⇒ ★**每条红必须归到且只归到四分类之一** (★归不到类 ⇒ 判红★)
  ⇒ ★**每条红的归零条件必须机器可复核** (★只写「等实测」三个字 ⇒ 判红★)
  ⇒ ★**每条红必须写清什么时候过期 / 什么时候必须归零** (★对齐 42 条板侧动作 id + 18/25 件清单★)
  ⇒ ★**边界不许越** (零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 未代拍)

★★★**★本闸【不】做什么 (★硬边界★)**★★★
  ★**零写板** (★板三证 md5/size/mtime_ns 逐字未变★) · ★**零落表** (★三张真源表 md5 未变★) ★
  ★**零改既有闸的判据** (★10 个既有脚本 md5 逐字未变★) · ★**零改既有页正文** ★
  ★**零挂链** (★`state/gate_check.py` 里 grep 命中必须 0★) · ★**零外发** · ★**不代拍** · ★**不自签** ★

★★★**★rc 口径 (★裸跑时自己会打出来★)**★★★
  ★**rc = 0 ⇒ 绿** ⇒ ★台账合规 (T1/T2/T4/T5 全绿) ★且★ 台账里登记的红项【全部已归零】 ★
  ★**rc = 1 ⇒ 红** ⇒ ★两种红, stdout 逐条标明是哪一种: ★
  ★   · ★【现状】= 台账合规, 但那条红【还没归零】 (★归零条件未达成★) ⇒ ★**红的是现状, 不是闸坏了** ★
  ★   · ★【闸坏】= 台账本身有洞 (漏登记 / 归错类 / 归零条件不可机判 / 到期口径缺 / 越界 / 台账过期) ★
  ★**⇒ 本闸【开局就是红的】: 今天 21 条红一条都没归零 ⇒ ★红的是现状, 不是闸坏了。★★**

★★★**用法**★★★
  `python3 MECH/check_onepass_acceptance_red_ledger.py --selftest`   # rc=0 · 末行逐字 `ALL TESTS PASS`
  `python3 MECH/check_onepass_acceptance_red_ledger.py`                # ★裸跑 rc=1 (★红的是现状★)★

★★★**env 覆盖 (★给反向用例用★)**★★★
  `MECHAL_LEDGER` · `MECHAL_PREFLIGHT` · `MECHAL_FREEZE` · `MECHAL_DEP_PAGE` ★
  `MECHAL_CHECKLIST` · `MECHAL_MEASUREMENTS` · `MECHAL_SRC_TEETH_FIX` · `MECHAL_SRC_ZERO_DATA` ★
  `MECHAL_GATECHECK` · `MECHAL_PCB`

★★★**★台账数据来源 (★零抄任何 agent 报告★)**★★★
  ★本闸【自己实跑】上游闸 (`MECH/check_onepass_acceptance_teeth_fix.py` + `MECH/check_premise_0data_closure.py`) ★
  ★⇒ 从它们的 stdout 里【解析】出红项集合 ⇒ ⇒ 台账漏一条 ⇒ 当场判红 ★
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

GATE_NAME = "check_onepass_acceptance_red_ledger"

LEDGER = os.environ.get("MECHAL_LEDGER") or os.path.join(
    PROJ, "MECH", "BOARD_ONEPASS_ACCEPTANCE_RED_LEDGER.json")
PREFLIGHT = os.environ.get("MECHAL_PREFLIGHT") or os.path.join(
    PROJ, "HW", "PCB", "BOARD_ONEPASS_PREFLIGHT.md")
FREEZE = os.environ.get("MECHAL_FREEZE") or os.path.join(
    PROJ, "MECH", "BOARD_FRAME_FREEZE_DECISION_PACK.md")
DEP_PAGE = os.environ.get("MECHAL_DEP_PAGE") or os.path.join(
    PROJ, "MECH", "BOARD_ONEPASS_VERDICT_PREMISE_DEPENDENCY.md")
CHECKLIST = os.environ.get("MECHAL_CHECKLIST") or os.path.join(
    PROJ, "MECH", "print", "MEASURE_CHECKLIST.md")
MEASUREMENTS = os.environ.get("MECHAL_MEASUREMENTS") or os.path.join(
    PROJ, "state", "measurements.yaml")
SRC_TEETH_FIX = os.environ.get("MECHAL_SRC_TEETH_FIX") or os.path.join(
    PROJ, "MECH", "check_onepass_acceptance_teeth_fix.py")
SRC_ZERO_DATA = os.environ.get("MECHAL_SRC_ZERO_DATA") or os.path.join(
    PROJ, "MECH", "check_premise_0data_closure.py")
GATECHECK = os.environ.get("MECHAL_GATECHECK") or os.path.join(
    PROJ, "state", "gate_check.py")
PCB = os.environ.get("MECHAL_PCB") or os.path.join(
    PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")

# ★**板三证 (零写板)** ★
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME_NS = 1793920037362193413

# ★**三张真源表 (零落表)** ★
TABLES = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

# ★**既有闸 / 既有脚本 md5 基线 (零改既有闸判据)** ★
FROZEN = {
    "MECH/check_onepass_acceptance_teeth.py": "7bf339a1de14f606f2bd2fa77f81233c",
    "MECH/check_onepass_acceptance_teeth_fix.py": "a8ef4d54b4e6d38d772e03f0c0913450",
    "MECH/check_premise_0data_closure.py": "68a31bf4b8fca8dec87d9d09c1324963",
    "MECH/check_premise_landing_gate.py": "407e6931bbbd49ca48754a30cecc33e3",
    "MECH/check_premise_tier_decision.py": "061863a400a16295049c92b173a04324",
    "MECH/check_onepass_mech_release.py": "bd90741d38c6cd362d83e1f205cc21c5",
    "MECH/skeleton_section_check.py": "0c89cbb43b9709f3494bcb9b9672ed8e",
    "MECH/board_port_opening_s6_check.py": "f39943e6e53905e23ffa2ec10f907a9b",
    "MECH/jd_y0_feasibility.py": "95e2a80d972aaebb22d58b88e0960687",
    "MECH/print/verify_pack_revb.py": "bcb1683bc6860ade1685cabe2e4a0418",
}

# ★**25 件清单的真源 (M-01..M-24 + M-05b)** ★
ITEM_IDS = ["M-01", "M-02", "M-03", "M-04", "M-05", "M-05b", "M-06", "M-07", "M-08",
            "M-09", "M-10", "M-11", "M-12", "M-13", "M-14", "M-15", "M-16", "M-17",
            "M-18", "M-19", "M-20", "M-21", "M-22", "M-23", "M-24"]

# ★**四分类 (★归不到类 ⇒ 判红★)** ★
CLASSES = ("①", "②", "③", "④")

# ★**件号 → 唯一允许的归因类 (★由本台账自己的语义推出: 归错类 ⇒ 判红★) ★**
#   · 恒真四件 (M-03/M-04/M-09/M-15) ⇒ 只能归 ③ (恒真断言/假绿) ★
#   · M-16 ⇒ 只能归 ① (现状值过期) ★
#   · PQ13~PQ16 ⇒ 只能归 ② (MECH 域自己的注册表没落值) ★
#   · M-21 / M-23 ⇒ 只能归 ② (结构侧自身账没平) ★
#   · M-02 / M-18 / M-19 / M-20 / M-22 / M-24 ⇒ 只能归 ④ (实测或外部依赖) ★
EXPECTED_ITEM_CLASS = {
    "M-03": "③", "M-04": "③", "M-09": "③", "M-15": "③",
    "M-16": "①",
    "PQ13": "②", "PQ14": "②", "PQ15": "②", "PQ16": "②",
    "M-21": "②", "M-23": "②",
    "M-02": "④", "M-18": "④", "M-19": "④", "M-20": "④", "M-22": "④", "M-24": "④",
}

# ★**组 → (条数, 必须覆盖的件号集合)** ★
EXPECTED_GROUPS = {
    "T1c": (8, {"M-02", "M-18", "M-19", "M-20", "M-21", "M-22", "M-23", "M-24"}),
    "T1d": (4, {"M-02", "M-18", "M-19", "M-20", "M-21", "M-22", "M-23", "M-24"}),
    "T2": (4, {"M-03", "M-04", "M-09", "M-15"}),
    "T3": (1, {"M-16"}),
    "0data": (4, {"PQ13", "PQ14", "PQ15", "PQ16"}),
}

# ★**归零条件的合法类型 (★只写「等实测」三个字 ⇒ 不在白名单 ⇒ 判红★)** ★
COND_TYPES = ("all", "any", "file_line_contains", "file_regex", "cmd_stdout_regex",
              "cmd_value_in_file_line", "yaml_measurement_kind", "measurements_has",
              "md_table_cells_filled", "dependency_pq_closed")

# ★**机器锚点 (★zero_condition_text 必须命中其一, 否则「不可机判」⇒ 判红★)** ★
MACHINE_ANCHORS = ("rc=", ".py", ".md", ".yaml", ".json", "stdout", "机器判", "md5", "sha1", "grep")

EVIDENCE_LEVELS = ("官网", "实测", "媒体", "推算", "0数据")

FAILS = []      # ★【闸坏】★
STILL = []      # ★【现状】★
NOTES = []
QUIET = False


def fail(msg):
    FAILS.append(msg)
    if not QUIET:
        print("[闸坏] " + msg)


def still(msg):
    STILL.append(msg)
    if not QUIET:
        print("[现状] " + msg)


def note(msg):
    NOTES.append(msg)
    if not QUIET:
        print("  · " + msg)


# ==============================================================================
# 读数工具 (★只读★)
# ==============================================================================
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


def run_capture(cmd, cwd=None):
    try:
        p = subprocess.run(cmd, shell=True, cwd=cwd or PROJ,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           timeout=180)
        return p.returncode, p.stdout.decode("utf-8", "replace")
    except Exception as exc:            # pragma: no cover
        return -1, "RUN-FAIL: %r" % (exc,)


# ==============================================================================
# 上游红项的【实跑解析】(★零抄任何 agent 报告★)
# ==============================================================================
def parse_source_reds():
    """★自己实跑上游闸, 从 stdout 解析出红项集合 ⇒ 台账漏一条 ⇒ 当场判红★"""
    out = {"ok": True, "t1c": [], "t1d_groups": [], "t2": [], "t3": [], "zero_data": [],
           "teeth_fix_rc": None, "zero_data_rc": None, "err": []}

    rc, txt = run_capture("python3 MECH/check_onepass_acceptance_teeth_fix.py")
    out["teeth_fix_rc"] = rc
    if rc == -1 or not txt:
        out["ok"] = False
        out["err"].append("★上游闸 MECH/check_onepass_acceptance_teeth_fix.py 跑不起来 ⇒ fail-closed★")
        return out

    m = re.search(r"这\s*(\d+)\s*件在清单层面仍不可机判:\s*([^\n★]+)", txt)
    if m:
        out["t1c"] = [x.strip() for x in m.group(2).split(",") if x.strip()]
    else:
        out["ok"] = False
        out["err"].append("★上游闸 stdout 里找不到 T1c 那行 ⇒ fail-closed (不许静悄悄跳过)★")

    md = re.search(r"T1d 红:[^\n]*", txt)
    if md:
        seg = md.group(0).split("也补不上:", 1)[-1].strip().rstrip("★").strip()
        groups = {}
        for part in seg.split("|"):
            mm = re.search(r"(M-\d+b?)\s*\((.+?)\)\s*$", part.strip())
            if not mm:
                continue
            item, reason = mm.group(1), mm.group(2)
            if "现树没有回填槽" in reason:
                key = "no_slot"
            elif "实测还没发生" in reason:
                key = "not_measured"
            elif "没有机器标记" in reason:
                key = "no_machine_mark"
            elif "回填不全" in reason:
                key = "incomplete_backfill"
            else:
                key = "unknown"
            groups.setdefault(key, []).append(item)
        out["t1d_groups"] = sorted(groups.keys())
        out["t1d_items"] = sorted({i for v in groups.values() for i in v})
    else:
        out["ok"] = False
        out["err"].append("★上游闸 stdout 里找不到 T1d 那行 ⇒ fail-closed★")

    out["t2"] = sorted(set(re.findall(r"★(M-\d+b?): 恒真断言仍在", txt)))
    mt = re.search(r"(M-\d+b?)\s*的期望值过期", txt)
    out["t3"] = [mt.group(1)] if mt else []
    if not out["t2"]:
        out["ok"] = False
        out["err"].append("★上游闸 stdout 里找不到 T2 的恒真四件 ⇒ fail-closed★")
    if not out["t3"]:
        out["ok"] = False
        out["err"].append("★上游闸 stdout 里找不到 T3 的过期期望值那件 ⇒ fail-closed★")

    rc2, txt2 = run_capture("python3 MECH/check_premise_0data_closure.py")
    out["zero_data_rc"] = rc2
    out["zero_data"] = sorted(set(re.findall(r"\[RED\]\s*T1a\s+(PQ\d+)", txt2)))
    if not out["zero_data"]:
        out["ok"] = False
        out["err"].append("★0data 闸 stdout 里找不到 [RED] T1a PQxx ⇒ fail-closed★")
    return out


def parse_board_action_ids():
    txt = read_text(PREFLIGHT)
    if not txt:
        return None
    m = re.search(r"```json\s*(\{.*?\})\s*```", txt, re.S)
    if not m:
        return None
    try:
        blob = json.loads(m.group(1))
    except Exception:
        return None
    ids = [it.get("id") for it in blob.get("items", []) if isinstance(it, dict) and it.get("id")]
    return ids or None


def parse_freeze_item_ids():
    txt = read_text(FREEZE)
    if not txt:
        return None
    got = []
    for mid in ITEM_IDS:
        if re.search(r"^\|\s*★\*\*" + re.escape(mid) + r"\*\*", txt, re.M):
            got.append(mid)
    return got or None


# ==============================================================================
# 归零条件求值器 (★每一种都是机器可复核的★)
# ==============================================================================
def _yaml_load(path):
    try:
        import yaml
    except Exception:
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception:
        return None


def _proj(path):
    return path if os.path.isabs(path) else os.path.join(PROJ, path)


def _run(cmd):
    return run_capture(cmd)


def eval_cond(c):
    """★返回 (ok: bool, detail: str)★"""
    if not isinstance(c, dict):
        return False, "条件不是 dict"
    t = c.get("type")
    if t not in COND_TYPES:
        return False, "未知条件类型 %r" % (t,)

    if t == "all":
        subs = c.get("conditions")
        if not isinstance(subs, list) or not subs:
            return False, "all 条件缺 conditions"
        bad = []
        for s in subs:
            ok, d = eval_cond(s)
            if not ok:
                bad.append(d)
        return (not bad), ("all 全部满足" if not bad else "all 未满足: " + "; ".join(bad))

    if t == "any":
        subs = c.get("conditions")
        if not isinstance(subs, list) or not subs:
            return False, "any 条件缺 conditions"
        details = []
        for s in subs:
            ok, d = eval_cond(s)
            details.append(d)
            if ok:
                return True, "any 命中: " + d
        return False, "any 全不命中: " + "; ".join(details)

    if t == "file_line_contains":
        txt = read_text(_proj(c.get("path", "")))
        if txt is None:
            return False, "读不到文件 %s" % c.get("path")
        lines = [ln for ln in txt.split("\n") if re.search(c.get("line_regex", ""), ln)]
        if not lines:
            return False, "%s 里没有匹配 %r 的行" % (c.get("path"), c.get("line_regex"))
        needle = c.get("needle", "")
        if any(needle in ln for ln in lines):
            return True, "%s 的目标行含 %r" % (c.get("path"), needle)
        return False, "%s 的目标行不含 %r" % (c.get("path"), needle)

    if t == "file_regex":
        txt = read_text(_proj(c.get("path", "")))
        if txt is None:
            return False, "读不到文件 %s" % c.get("path")
        hit = re.search(c.get("pattern", ""), txt, re.M | re.S)
        want = not c.get("must_not_match", False)
        if hit and want:
            return True, "%s 命中 %r" % (c.get("path"), c.get("pattern"))
        if (not hit) and (not want):
            return True, "%s 不命中 %r" % (c.get("path"), c.get("pattern"))
        return False, "%s 与 %r 的匹配状态不对" % (c.get("path"), c.get("pattern"))

    if t == "cmd_stdout_regex":
        rc, out = _run(c.get("cmd", ""))
        if rc == -1:
            return False, "命令跑不起来: %s" % c.get("cmd")
        for sub in (c.get("conditions") or []):
            hit = re.search(sub.get("pattern", ""), out)
            if sub.get("must_not_match", False):
                if hit:
                    return False, "%s 的 stdout 命中了不该命中的 %r" % (c.get("cmd"), sub.get("pattern"))
            else:
                if not hit:
                    return False, "%s 的 stdout 没命中 %r" % (c.get("cmd"), sub.get("pattern"))
        return True, "%s 的 stdout 满足全部子条件" % c.get("cmd")

    if t == "cmd_value_in_file_line":
        rc, out = _run(c.get("cmd", ""))
        if rc == -1:
            return False, "命令跑不起来: %s" % c.get("cmd")
        m = re.search(c.get("cmd_regex", ""), out)
        if not m:
            return False, "%s 的 stdout 里取不到值 (%r)" % (c.get("cmd"), c.get("cmd_regex"))
        val = m.group(1)
        txt = read_text(_proj(c.get("path", "")))
        if txt is None:
            return False, "读不到文件 %s" % c.get("path")
        lines = [ln for ln in txt.split("\n") if re.search(c.get("line_regex", ""), ln)]
        if not lines:
            return False, "%s 里没有匹配 %r 的行" % (c.get("path"), c.get("line_regex"))
        if any(val in ln for ln in lines):
            return True, "清单期望值 %r 与现读值一致" % val
        return False, "清单期望值不含现读值 %r" % val

    if t == "yaml_measurement_kind":
        data = _yaml_load(_proj(c.get("path", "")))
        if not isinstance(data, dict):
            return False, "读不到/解析不了 yaml %s" % c.get("path")
        for mrow in (data.get("measurements") or []):
            if isinstance(mrow, dict) and mrow.get("id") == c.get("id"):
                if (mrow.get("kind") or "").strip() == c.get("kind"):
                    return True, "%s 的 %s 条目 kind=%s" % (c.get("path"), c.get("id"), c.get("kind"))
                return False, "%s 的 %s 条目 kind=%r (期望 %r)" % (
                    c.get("path"), c.get("id"), mrow.get("kind"), c.get("kind"))
        return False, "%s 的 measurements 段里没有 %s 条目" % (c.get("path"), c.get("id"))

    if t == "measurements_has":
        data = _yaml_load(_proj(c.get("path", "")))
        if not isinstance(data, dict):
            return False, "读不到/解析不了 yaml %s" % c.get("path")
        rows = [r for r in (data.get("measurements") or [])
                if isinstance(r, dict) and re.search(c.get("id_regex", ""), str(r.get("id") or ""))]
        if not rows:
            return False, "%s 的 measurements 段里没有 id 匹配 %r 的条目" % (c.get("path"), c.get("id_regex"))
        wrong = [r.get("id") for r in rows if (r.get("kind") or "").strip() != c.get("kind")]
        if wrong:
            return False, "%s 里 id 匹配 %r 的条目 kind 不是 %r (%s)" % (
                c.get("path"), c.get("id_regex"), c.get("kind"), wrong)
        return True, "%s 里有 id 匹配 %r 且 kind=%s 的条目" % (c.get("path"), c.get("id_regex"), c.get("kind"))

    if t == "md_table_cells_filled":
        txt = read_text(_proj(c.get("path", "")))
        if txt is None:
            return False, "读不到文件 %s" % c.get("path")
        lines = txt.split("\n")
        start = None
        for i, ln in enumerate(lines):
            if re.search(c.get("section_regex", ""), ln):
                start = i
                break
        if start is None:
            return False, "%s 里找不到段 %r" % (c.get("path"), c.get("section_regex"))
        rows = []
        for ln in lines[start + 1:]:
            if re.match(r"^#{1,4}\s", ln):
                break
            if re.search(c.get("row_regex", ""), ln):
                rows.append(ln)
        if not rows:
            return False, "%s 的目标段里没有匹配 %r 的行" % (c.get("path"), c.get("row_regex"))
        empties = []
        for ln in rows:
            cells = ln.split("|")
            for ci in c.get("col_indices", []):
                if ci >= len(cells) or not cells[ci].strip():
                    empties.append((ln.split("|")[1].strip() if len(ln.split("|")) > 1 else "?", ci))
        if empties:
            return False, "%s 的目标段里有空格子 %s" % (c.get("path"), empties)
        return True, "%s 的目标段所有指定列都填了" % c.get("path")

    if t == "dependency_pq_closed":
        txt = read_text(_proj(c.get("path", "")))
        if txt is None:
            return False, "读不到文件 %s" % c.get("path")
        blocks = re.findall(r"```json\s*(.*?)```", txt, re.S)
        if not blocks:
            return False, "%s 里没有 json 机器块" % c.get("path")
        try:
            blob = json.loads(blocks[-1])
        except Exception as exc:
            return False, "%s 的 json 机器块解析失败: %r" % (c.get("path"), exc)
        cell = None
        for row in (blob.get("premise_quantities") or []):
            if isinstance(row, dict) and row.get("id") == c.get("id"):
                cell = row
                break
        if cell is None:
            return False, "%s 的 premise_quantities 里没有 %s" % (c.get("path"), c.get("id"))
        val = cell.get("current_value")
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            return False, "%s 的 current_value=%r 不是标量数字" % (c.get("id"), val)
        if cell.get("read_status") == "无真源":
            return False, "%s 的 read_status 仍是「无真源」" % c.get("id")
        if (cell.get("read_error") or "").strip():
            return False, "%s 的 read_error 非空: %r" % (c.get("id"), cell.get("read_error"))
        if ((cell.get("read_point") or {}).get("kind")) == "missing":
            return False, "%s 的 read_point.kind 仍是 missing" % c.get("id")
        if (cell.get("evidence") or "") not in EVIDENCE_LEVELS:
            return False, "%s 的 evidence=%r 不在五级白名单" % (c.get("id"), cell.get("evidence"))
        return True, "%s 已真落地 (标量 %r + 有真源 + read_point 非 missing)" % (c.get("id"), val)

    return False, "条件类型 %r 没实现" % (t,)


def cond_is_machine_checkable(c):
    """★结构上【可机判】吗 (★不求它今天为真★)★"""
    if not isinstance(c, dict):
        return False, "zero_condition 不是 dict"
    t = c.get("type")
    if t not in COND_TYPES:
        return False, "zero_condition.type=%r 不在白名单" % (t,)
    if t in ("all", "any"):
        subs = c.get("conditions")
        if not isinstance(subs, list) or not subs:
            return False, "%s 条件缺 conditions" % t
        for s in subs:
            ok, d = cond_is_machine_checkable(s)
            if not ok:
                return False, d
        return True, "ok"
    return True, "ok"


# ==============================================================================
# T1 · 红项登记完整性 (★不许用「归并成一条」的方式绕过★)
# ==============================================================================
def judge_t1(ledger, src):
    if not isinstance(ledger, dict):
        fail("T1 ★台账读不到 / 格式不对 ⇒ fail-closed 判红★")
        return None
    entries = ledger.get("entries")
    if not isinstance(entries, list) or not entries:
        fail("T1 ★台账读不到 / entries 为空 ⇒ fail-closed 判红★")
        return None
    ids = [e.get("id") for e in entries if isinstance(e, dict)]
    if len(ids) != len(set(ids)):
        fail("T1 ★台账里有重复 id ⇒ 判红★")
    required = ledger.get("required_ids")
    if not isinstance(required, list) or sorted(required) != sorted(ids):
        fail("T1 ★台账的 required_ids 与 entries 对不上 ⇒ 判红★")

    # ---- 逐组: 条数 + 覆盖件号 ----
    groups = {}
    for e in entries:
        if isinstance(e, dict):
            groups.setdefault(e.get("group"), []).append(e)
    for gname, (n_exp, items_exp) in EXPECTED_GROUPS.items():
        got = groups.get(gname, [])
        if len(got) != n_exp:
            fail("T1 ★组 `%s` 的登记条数 = %d, 期望 %d ⇒ 【不许用「归并成一条」的方式绕过】⇒ 判红★" % (
                gname, len(got), n_exp))
        covered = set()
        for e in got:
            covered |= set(e.get("items") or [])
        missing = items_exp - covered
        extra = covered - items_exp
        if missing:
            fail("T1 ★组 `%s` 漏登记件号 %s ⇒ 判红★" % (gname, sorted(missing)))
        if extra:
            fail("T1 ★组 `%s` 登记了不该有的件号 %s ⇒ 判红★" % (gname, sorted(extra)))

    # ---- 与上游闸【实跑】出来的红项对拍 (★零抄任何 agent 报告★) ----
    if src.get("ok"):
        t1c_src = set(src.get("t1c") or [])
        t1c_led = set()
        for e in groups.get("T1c", []):
            t1c_led |= set(e.get("items") or [])
        if t1c_src != t1c_led:
            fail("T1 ★上游闸实跑的 T1c 红项 %s ≠ 台账登记的 %s ⇒ 漏登记/多登记 ⇒ 判红★" % (
                sorted(t1c_src), sorted(t1c_led)))
        else:
            note("T1 ✔ T1c 8 件与上游闸实跑逐件一致: %s" % (sorted(t1c_src),))

        t1d_src = set(src.get("t1d_items") or [])
        t1d_led = set()
        for e in groups.get("T1d", []):
            t1d_led |= set(e.get("items") or [])
        if t1d_src != t1d_led:
            fail("T1 ★上游闸实跑的 T1d 红项 %s ≠ 台账登记的 %s ⇒ 判红★" % (
                sorted(t1d_src), sorted(t1d_led)))
        else:
            note("T1 ✔ T1d 4 个分类覆盖的件号与上游闸实跑一致 (上游分的类: %s)" % (src.get("t1d_groups"),))

        t2_src = set(src.get("t2") or [])
        t2_led = set()
        for e in groups.get("T2", []):
            t2_led |= set(e.get("items") or [])
        if t2_src != t2_led:
            fail("T1 ★上游闸实跑的 T2 恒真四件 %s ≠ 台账登记的 %s ⇒ 判红★" % (
                sorted(t2_src), sorted(t2_led)))
        else:
            note("T1 ✔ T2 恒真四件与上游闸实跑一致: %s" % (sorted(t2_src),))

        t3_src = set(src.get("t3") or [])
        t3_led = set()
        for e in groups.get("T3", []):
            t3_led |= set(e.get("items") or [])
        if t3_src != t3_led:
            fail("T1 ★上游闸实跑的 T3 过期件 %s ≠ 台账登记的 %s ⇒ 判红★" % (
                sorted(t3_src), sorted(t3_led)))
        else:
            note("T1 ✔ T3 期望值过期件与上游闸实跑一致: %s" % (sorted(t3_src),))

        z_src = set(src.get("zero_data") or [])
        z_led = set()
        for e in groups.get("0data", []):
            z_led |= set(e.get("items") or [])
        if z_src != z_led:
            fail("T1 ★0data 闸实跑的红项 %s ≠ 台账登记的 %s ⇒ 判红★" % (
                sorted(z_src), sorted(z_led)))
        else:
            note("T1 ✔ 0data 四条与 0data 闸实跑一致: %s" % (sorted(z_src),))
    else:
        for e in src.get("err", []):
            fail("T1 " + e)

    # ---- verdict: 每条现状红项必须记成 RED (★不许把红项标成「已豁免」★) ----
    ALLOWED_VERDICT = ("RED",)
    for e in entries:
        v = str(e.get("verdict") or "").strip().upper()
        if v not in ALLOWED_VERDICT:
            fail("T1 ★`%s` 的 verdict=%r 不合法 (★现状红项只许记 RED; 不许把红项标成「已豁免/EXEMPT/WAIVED/SKIP」★) ⇒ 判红★" % (
                e.get("id"), e.get("verdict")))
    n_red = sum(1 for e in entries if str(e.get("verdict") or "").strip().upper() == "RED")
    if entries and n_red == 0:
        fail("T1 ★台账把【全部 %d 条】红项都标成了非 RED ⇒ 「全都豁免的空壳台账」⇒ 判红★" % len(entries))

    # ---- 必填字段 ----
    REQ = ("id", "group", "items", "title", "verdict", "root_cause_class", "root_cause",
           "evidence", "expire_or_due", "fix_owner", "fix_proposal", "source_iss",
           "zero_condition", "zero_condition_text")
    for e in entries:
        for k in REQ:
            v = e.get(k)
            if v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, list) and not v):
                fail("T1 ★`%s` 缺必填字段 `%s` ⇒ 判红★" % (e.get("id"), k))
        ev = e.get("evidence")
        if isinstance(ev, list):
            for x in ev:
                if not re.search(r"\[(官网|实测|媒体|推算|0数据)\]", str(x)):
                    fail("T1 ★`%s` 的证据没有标等级 [官网]/[实测]/[媒体]/[推算]/[0数据] ⇒ 判红★" % e.get("id"))
                    break
    return groups


# ==============================================================================
# T2 · 四分类归因 (★每条红必须归到且只归到一类★)
# ==============================================================================
def judge_t2(ledger, entries):
    defs = ledger.get("class_definitions")
    if not isinstance(defs, dict):
        fail("T2 ★台账没有 class_definitions (四分类的定义) ⇒ 判红★")
        return
    for c in CLASSES:
        if not (defs.get(c) or "").strip():
            fail("T2 ★四分类 `%s` 没有定义 ⇒ 判红★" % c)
    for e in entries:
        cls = (e.get("root_cause_class") or "").strip()
        if cls not in CLASSES:
            fail("T2 ★`%s` 的 root_cause_class=%r 归不到类 (只许 %s) ⇒ 判红★" % (
                e.get("id"), e.get("root_cause_class"), list(CLASSES)))
            continue
        # ★③ 类: 必须给「怎么让它有牙」的修法 ★
        if cls == "③":
            fp = (e.get("fix_proposal") or "")
            if "有牙" not in fp:
                fail("T2 ★`%s` 归到 ③ (恒真断言/假绿) 但 fix_proposal 里没有【怎么让它有牙】的修法 ⇒ 判红★" % e.get("id"))
        # ★④ 类: 必须带降级方案 (★不许挂成阻塞项★) ★
        if cls == "④":
            deg = (e.get("degradation") or e.get("fix_proposal") or "")
            if not deg.strip():
                fail("T2 ★`%s` 归到 ④ (实测/外部依赖) 但没有降级方案 ⇒ 判红★" % e.get("id"))
            elif not re.search(r"实测样件|官网参数|替代型号|改设计路径|绕开", deg):
                fail("T2 ★`%s` 归到 ④ 但降级方案里没有三类路径 (实测样件 / 官网参数替代 / 改设计路径) ⇒ 判红★" % e.get("id"))
        # ★类名一致性 (★归一化后比对: 去掉空格与斜杠★) ★
        name = (e.get("root_cause_class_name") or "").strip()
        norm = lambda s: re.sub(r"[\s／/·、,，]+", "", str(s or ""))
        if name and norm(name) not in norm(defs.get(cls) or ""):
            fail("T2 ★`%s` 的 root_cause_class_name=%r 与 class_definitions[`%s`] 对不上 ⇒ 判红★" % (
                e.get("id"), name, cls))
    # ★每类至少一条 (★空类 ⇒ 归因塌了 ⇒ 判红★) ★
    seen = set((e.get("root_cause_class") or "").strip() for e in entries)
    for c in CLASSES:
        if c not in seen:
            fail("T2 ★四分类 `%s` 下一条红都没有 ⇒ 归因塌了 ⇒ 判红★" % c)
    # ★件号 → 唯一允许的归因类 (★归错类 ⇒ 判红★) ★
    for e in entries:
        cls = (e.get("root_cause_class") or "").strip()
        for it in (e.get("items") or []):
            want = EXPECTED_ITEM_CLASS.get(it)
            if want and cls != want:
                fail("T2 ★`%s` (件号 %s) 归到了 `%s`, 但这个件号只允许归 `%s` ⇒ 归错类 ⇒ 判红★" % (
                    e.get("id"), it, cls, want))


# ==============================================================================
# T3 · 归零条件可机判 (★只写「等实测」三个字 ⇒ 判红★)
# ==============================================================================
def judge_t3(entries):
    for e in entries:
        c = e.get("zero_condition")
        ok, detail = cond_is_machine_checkable(c)
        if not ok:
            fail("T3 ★`%s` 的归零条件【不可机判】: %s ⇒ 判红★" % (e.get("id"), detail))
        txt = (e.get("zero_condition_text") or "").strip()
        if len(txt) < 20:
            fail("T3 ★`%s` 的 zero_condition_text 太短 (%d 字) ⇒ 【只写「等实测」三个字】⇒ 判红★" % (
                e.get("id"), len(txt)))
        elif not any(a in txt for a in MACHINE_ANCHORS):
            fail("T3 ★`%s` 的 zero_condition_text 里没有任何机器锚点 (rc= / .py / .md / .yaml / stdout / md5 …) ⇒ 【不可机判】⇒ 判红★" % e.get("id"))


# ==============================================================================
# T4 · 过期与到期 (★对齐 42 条板侧动作 id + 18/25 件清单★)
# ==============================================================================
def judge_t4(entries, board_ids, m_ids):
    if board_ids is None:
        fail("T4 ★板侧动作清单读不到 (HW/PCB/BOARD_ONEPASS_PREFLIGHT.md) ⇒ fail-closed 判红★")
    if m_ids is None:
        fail("T4 ★25 件清单读不到 (MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md) ⇒ fail-closed 判红★")
    bset = set(board_ids or [])
    mset = set(m_ids or [])
    for e in entries:
        d = e.get("expire_or_due")
        if not isinstance(d, dict):
            fail("T4 ★`%s` 缺 expire_or_due ⇒ 判红★" % e.get("id"))
            continue
        for k in ("align_basis", "due_when", "expires_when"):
            if not (d.get(k) or "").strip():
                fail("T4 ★`%s` 的 expire_or_due.%s 为空 ⇒ 【它什么时候会过期 / 什么时候必须归零】没写 ⇒ 判红★" % (
                    e.get("id"), k))
        aids = d.get("align_ids") or []
        aitems = d.get("align_items") or []
        if not aids and not aitems:
            fail("T4 ★`%s` 既没对齐板侧动作 id 也没对齐 25 件清单 ⇒ 判红★" % e.get("id"))
        if board_ids is not None:
            for a in aids:
                if a not in bset:
                    fail("T4 ★`%s` 对齐的板侧动作 id `%s` 不在 42 条清单里 (⇒ 对齐口径写错) ⇒ 判红★" % (
                        e.get("id"), a))
        if m_ids is not None:
            for a in aitems:
                if a not in mset:
                    fail("T4 ★`%s` 对齐的件号 `%s` 不在 25 件清单里 (⇒ 对齐口径写错) ⇒ 判红★" % (
                        e.get("id"), a))


# ==============================================================================
# T5 · 边界自证 (零写板 / 零落表 / 零改既有闸 / 零挂链 / 未代拍)
# ==============================================================================
def judge_t5(entries):
    st = None
    try:
        st = os.stat(PCB)
    except Exception:
        fail("T5 ★板文件读不到 ⇒ 判红★")
    if st is not None:
        got = md5_of(PCB)
        if got != BOARD_MD5:
            fail("T5 ★板 md5 ≠ 基线 (%s vs %s) ⇒ 写板了 ⇒ 判红★" % (got, BOARD_MD5))
        if st.st_size != BOARD_SIZE:
            fail("T5 ★板 size ≠ 基线 (%d vs %d) ⇒ 写板了 ⇒ 判红★" % (st.st_size, BOARD_SIZE))
        if st.st_mtime_ns != BOARD_MTIME_NS:
            fail("T5 ★板 mtime_ns ≠ 基线 (%d vs %d) ⇒ 写板了 ⇒ 判红★" % (st.st_mtime_ns, BOARD_MTIME_NS))
    for rel, want in sorted(TABLES.items()):
        got = md5_of(os.path.join(PROJ, rel))
        if got != want:
            fail("T5 ★真源表 %s md5 ≠ 基线 (%s vs %s) ⇒ 落表了 ⇒ 判红★" % (rel, got, want))
    for rel, want in sorted(FROZEN.items()):
        got = md5_of(os.path.join(PROJ, rel))
        if got != want:
            fail("T5 ★既有闸/既有脚本 %s md5 ≠ 基线 (%s vs %s) ⇒ 改了既有闸的判据 ⇒ 判红★" % (
                rel, got, want))
    gt = read_text(GATECHECK)
    if gt is None:
        fail("T5 ★门禁链 state/gate_check.py 读不到 ⇒ 判红★")
    else:
        n = gt.count(GATE_NAME)
        if n:
            fail("T5 ★本闸已被挂进门禁链 (grep 命中 %d 次) ⇒ 【零挂链】被破坏 ⇒ 判红★ (★挂不挂链是 main 的地界★)" % n)
    # ★未代拍: 台账里不许出现替 main/老板拍板的判据值 ★
    FORBIDDEN = ("decision_taken_here =", "thickness_decision =", "caliber_decision =",
                 "已拍板", "本单代拍", "boss 已拍")
    for e in entries:
        blob = json.dumps(e, ensure_ascii=False)
        for w in FORBIDDEN:
            if w in blob:
                fail("T5 ★`%s` 的台账条目里出现【代拍/已拍】字样 (%r) ⇒ 【未代拍】被破坏 ⇒ 判红★" % (
                    e.get("id"), w))


# ==============================================================================
# 归零进度 (★盯归零★): 【现状】 vs 【闸坏】
# ==============================================================================
def judge_progress(entries):
    n_zero = 0
    for e in entries:
        c = e.get("zero_condition")
        try:
            ok, detail = eval_cond(c)
        except Exception as exc:
            fail("T3 ★`%s` 的归零条件求值炸了 (%r) ⇒ 【不可机判】⇒ 判红★" % (e.get("id"), exc))
            ok, detail = False, "求值异常"
        if ok:
            n_zero += 1
            if str(e.get("status_now") or "").strip().upper() != "ZERO":
                fail("T3 ★`%s` 的归零条件【已经达成】(%s) 但台账还标 %r ⇒ 台账过期 ⇒ 判红★ (★归零了必须回写台账★)" % (
                    e.get("id"), detail, e.get("status_now")))
        else:
            if str(e.get("status_now") or "").strip().upper() != "RED":
                fail("T3 ★`%s` 的归零条件【还没达成】但台账标的是 %r ⇒ 台账自相矛盾 ⇒ 判红★" % (
                    e.get("id"), e.get("status_now")))
            still("`%s` 尚未归零 ⇒ %s" % (e.get("id"), detail))
    return n_zero


# ==============================================================================
# 裸跑
# ==============================================================================
def run_live():
    print("=" * 92)
    print("ISS-444 · 结构侧验收链红项台账闸 (★mech-lead · 2026-11-30★)")
    print("=" * 92)
    print("★rc 口径: rc=0 ⇒ 绿 = 台账合规 (T1~T5 全绿) 且台账登记的红项【全部已归零】")
    print("★         rc=1 ⇒ 红 = ①【现状】那条红还没归零  ②【闸坏】台账本身有洞")
    print("★         ⇒ 【红的是现状, 不是闸坏了】★ —— 两种红 stdout 逐条分开打")
    print("★根: %s" % PROJ)
    print("")

    txt = read_text(LEDGER)
    if txt is None:
        print("★台账读不到 (%s) ⇒ fail-closed 判红★" % LEDGER)
        print("")
        print("RESULT: FAIL (1 条闸坏红项)")
        return 1
    try:
        ledger = json.loads(txt)
    except Exception as exc:
        print("★台账解析失败 (%r) ⇒ fail-closed 判红★" % exc)
        print("")
        print("RESULT: FAIL (1 条闸坏红项)")
        return 1
    if not isinstance(ledger, dict):
        print("★台账不是 dict ⇒ fail-closed 判红★")
        print("")
        print("RESULT: FAIL (1 条闸坏红项)")
        return 1

    print("── A 部分 · 台账合规性 (★红了 = 闸坏了★) ─────────────────────────────────────────")
    src = parse_source_reds()
    note("上游闸实跑: teeth_fix rc=%s · 0data rc=%s" % (src.get("teeth_fix_rc"), src.get("zero_data_rc")))
    groups = judge_t1(ledger, src)
    entries = ledger.get("entries") or []
    judge_t2(ledger, entries)
    judge_t3(entries)
    board_ids = parse_board_action_ids()
    m_ids = parse_freeze_item_ids()
    note("对齐口径: 板侧动作 id = %d 条 · 25 件清单 = %d 件" % (len(board_ids or []), len(m_ids or [])))
    judge_t4(entries, board_ids, m_ids)
    judge_t5(entries)

    print("")
    print("── B 部分 · 归零进度 (★红了 = 现状还没归零★) ─────────────────────────────────────────")
    n_zero = judge_progress(entries)
    n_total = len(entries)
    note("归零进度: %d / %d 条已归零" % (n_zero, n_total))

    print("")
    print("── 汇总 ──────────────────────────────────────────────────────────────────────────")
    print("  台账登记红项: %d 条 (T1c %d / T1d %d / T2 %d / T3 %d / 0data %d)" % (
        n_total,
        len(groups.get("T1c", [])) if groups else 0,
        len(groups.get("T1d", [])) if groups else 0,
        len(groups.get("T2", [])) if groups else 0,
        len(groups.get("T3", [])) if groups else 0,
        len(groups.get("0data", [])) if groups else 0))
    print("  【闸坏】红项: %d 条" % len(FAILS))
    print("  【现状】红项: %d 条" % len(STILL))
    if FAILS:
        print("")
        print("★★【闸坏】明细 (★红的是台账/闸本身, 不是现状★):")
        for f in FAILS:
            print("   " + f)
    print("")
    if FAILS:
        print("RESULT: FAIL (闸坏 %d 条 + 现状 %d 条 ⇒ ★红的是现状, 不是闸坏了★)" % (len(FAILS), len(STILL)))
        return 1
    if STILL:
        print("RESULT: FAIL (现状 %d 条红项尚未归零 ⇒ ★红的是现状, 不是闸坏了★)" % len(STILL))
        return 1
    print("RESULT: PASS (台账合规 + 全部红项已归零)")
    return 0


# ==============================================================================
# --selftest (★反向用例: 证明它真在读台账与上游闸, 不是写死的清单★)
# ==============================================================================
def selftest():
    global FAILS, STILL, QUIET
    print("=" * 92)
    print("ISS-444 · 结构侧验收链红项台账闸 --selftest (★反向用例★)")
    print("=" * 92)

    base_text = read_text(LEDGER)
    if base_text is None:
        print("  ❌ 基准失败: 台账读不到")
        return 1
    base = json.loads(base_text)
    src = parse_source_reds()
    board_ids = parse_board_action_ids()
    m_ids = parse_freeze_item_ids()

    def fresh():
        global FAILS, STILL, QUIET
        FAILS = []
        STILL = []
        QUIET = True

    ok = 0

    # ---- R1 · 基准: 台账合规 (闸坏 = 0 条) ----
    fresh()
    entries = base.get("entries") or []
    judge_t1(base, src)
    judge_t2(base, entries)
    judge_t3(entries)
    judge_t4(entries, board_ids, m_ids)
    judge_t5(entries)
    if FAILS:
        print("  ❌ R1 失败: 基准台账竟然有 %d 条闸坏红项: %s" % (len(FAILS), FAILS[:3]))
        return 1
    if len(entries) != 21:
        print("  ❌ R1 失败: 基准台账 %d 条, 期望 21 条" % len(entries))
        return 1
    print("  ✅ R1: 基准台账合规 (21 条 / 0 条闸坏) ✔")
    ok += 1

    # ---- R2 · 反向用例: 漏登记一条 (删掉 T2:M-15) ⇒ 判红 ----
    fresh()
    bad = json.loads(json.dumps(base))
    bad["entries"] = [e for e in bad["entries"] if e.get("id") != "T2:M-15"]
    bad["required_ids"] = [e["id"] for e in bad["entries"]]
    judge_t1(bad, src)
    if not any("T2" in f and ("条数" in f or "漏登记" in f or "恒真" in f) for f in FAILS):
        print("  ❌ R2 失败: 漏登记一条恒真件竟然没判红: %s" % FAILS[:3])
        return 1
    print("  ✅ R2: 漏登记一条 (T2:M-15) ⇒ 判红 ✔")
    ok += 1

    # ---- R3 · 反向用例: 把 8 件归并成一条 ⇒ 判红 (★不许用「归并成一条」的方式绕过★) ----
    fresh()
    bad = json.loads(json.dumps(base))
    t1c = [e for e in bad["entries"] if e.get("group") == "T1c"]
    merged = {"id": "T1c:ALL", "group": "T1c", "items": [],
              "title": "★把 8 件归并成一条★", "verdict": "RED",
              "root_cause_class": "④", "root_cause_class_name": "实测或外部依赖",
              "root_cause": "x", "evidence": ["[实测] x"], "evidence_grade": "[实测]",
              "source_iss": "ISS-436", "source_gate": "x", "source_reading": "T1c",
              "expire_or_due": {"align_ids": ["B31_P7_TARGET"], "align_items": ["M-02"],
                                "align_basis": "x", "due_when": "x", "expires_when": "x"},
              "fix_owner": "main", "fix_owner_can_be_mech": False,
              "fix_proposal": "x", "degradation": "实测样件",
              "zero_condition": {"type": "file_regex", "path": "MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md",
                                 "pattern": "zzz-never-matches-zzz"},
              "zero_condition_text": "x" * 40, "status_now": "RED"}
    for e in t1c:
        merged["items"].extend(e.get("items") or [])
    others = [e for e in bad["entries"] if e.get("group") != "T1c"]
    bad["entries"] = others + [merged]
    bad["required_ids"] = [e["id"] for e in bad["entries"]]
    judge_t1(bad, src)
    if not any("归并" in f for f in FAILS):
        print("  ❌ R3 失败: 把 8 件归并成一条竟然没判红: %s" % FAILS[:3])
        return 1
    print("  ✅ R3: 把 T1c 8 件归并成一条 ⇒ 判红 (★不许归并★) ✔")
    ok += 1

    # ---- R4 · 反向用例: 归错类 (T2:M-03 从 ③ 改成 ④) ⇒ 判红 ----
    fresh()
    bad = json.loads(json.dumps(base))
    for e in bad["entries"]:
        if e.get("id") == "T2:M-03":
            e["root_cause_class"] = "④"
            e["root_cause_class_name"] = "实测或外部依赖"
    judge_t2(bad, bad["entries"])
    if not any("T2:M-03" in f for f in FAILS):
        print("  ❌ R4 失败: 把恒真件归到 ④ 竟然没判红: %s" % FAILS[:3])
        return 1
    print("  ✅ R4: 恒真件归错类 (③→④) ⇒ 判红 ✔")
    ok += 1

    # ---- R5 · 反向用例: 归零条件只写「等实测」三个字 ⇒ 判红 ----
    fresh()
    bad = json.loads(json.dumps(base))
    for e in bad["entries"]:
        if e.get("id") == "T2:M-09":
            e["zero_condition"] = {"type": "free_text", "text": "等实测"}
            e["zero_condition_text"] = "等实测"
    judge_t3(bad["entries"])
    if not any("T2:M-09" in f and ("不可机判" in f or "白名单" in f or "太短" in f) for f in FAILS):
        print("  ❌ R5 失败: 归零条件只写「等实测」竟然没判红: %s" % FAILS[:3])
        return 1
    print("  ✅ R5: 归零条件只写「等实测」三个字 ⇒ 判红 ✔")
    ok += 1

    # ---- R6 · 反向用例: 把红项标成「已豁免」⇒ 判红 (★ISS-442 R7 的思路, 不抄代码★) ----
    fresh()
    bad = json.loads(json.dumps(base))
    for e in bad["entries"]:
        e["verdict"] = "EXEMPT"
        e["status_now"] = "WAIVED"
    judge_t1(bad, src)
    if not any("豁免" in f for f in FAILS):
        print("  ❌ R6 失败: 把红项标成「已豁免」竟然没判红: %s" % FAILS[:3])
        return 1
    print("  ✅ R6: 把红项标成「已豁免/EXEMPT」⇒ 判红 (★不许标成已豁免★) ✔")
    ok += 1

    # ---- R7 · 反向用例: 「全都豁免」的空壳台账 ⇒ 判红 ----
    fresh()
    bad = json.loads(json.dumps(base))
    for e in bad["entries"]:
        e["verdict"] = "RED"          # verdict 合规
        e["status_now"] = "ZERO"      # 但状态说它归零了
        e["zero_condition"] = {"type": "file_regex", "path": "MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md",
                               "pattern": "zzz-never-matches-zzz"}
    judge_progress(bad["entries"])
    if not any("台账过期" in f or "自相矛盾" in f for f in FAILS):
        print("  ❌ R7 失败: 「全都豁免/已归零」的空壳台账竟然没判红: %s" % FAILS[:3])
        return 1
    print("  ✅ R7: 「全都归零」的空壳台账 ⇒ 判红 (★台账过期/自相矛盾 ⇒ 判红★) ✔")
    ok += 1

    # ---- R8 · 反向用例: 到期口径缺 (清空 expires_when) ⇒ 判红 ----
    fresh()
    bad = json.loads(json.dumps(base))
    for e in bad["entries"]:
        if e.get("id") == "T1c:M-18":
            e["expire_or_due"]["expires_when"] = ""
    judge_t4(bad["entries"], board_ids, m_ids)
    if not any("T1c:M-18" in f and "expires_when" in f for f in FAILS):
        print("  ❌ R8 失败: 到期口径缺竟然没判红: %s" % FAILS[:3])
        return 1
    print("  ✅ R8: 到期口径缺 (expires_when 空) ⇒ 判红 ✔")
    ok += 1

    # ---- R9 · 反向用例: 对齐了一个不存在的板侧动作 id ⇒ 判红 ----
    fresh()
    bad = json.loads(json.dumps(base))
    for e in bad["entries"]:
        if e.get("id") == "T3:M-16":
            e["expire_or_due"]["align_ids"] = ["B99_NOT_A_REAL_ACTION"]
    judge_t4(bad["entries"], board_ids, m_ids)
    if not any("B99_NOT_A_REAL_ACTION" in f for f in FAILS):
        print("  ❌ R9 失败: 对齐假 id 竟然没判红: %s" % FAILS[:3])
        return 1
    print("  ✅ R9: 对齐不存在的板侧动作 id ⇒ 判红 ✔")
    ok += 1

    # ---- R10 · 反向用例: 台账读不到 ⇒ fail-closed 判红 ----
    fresh()
    judge_t1(None, src)
    if not FAILS:
        print("  ❌ R10 失败: 台账读不到竟然没判红")
        return 1
    print("  ✅ R10: 台账读不到 ⇒ fail-closed 判红 ✔")
    ok += 1

    # ---- R11 · 反向用例: 上游闸的红项变了而台账没跟上 ⇒ 判红 (★证明它真在读上游闸★) ----
    fresh()
    fake_src = json.loads(json.dumps(src))
    fake_src["t2"] = sorted(set(fake_src.get("t2") or []) | {"M-99"})
    judge_t1(base, fake_src)
    if not any("恒真" in f or "M-99" in f for f in FAILS):
        print("  ❌ R11 失败: 上游闸多报一件恒真而台账没跟上竟然没判红: %s" % FAILS[:3])
        return 1
    print("  ✅ R11: 上游闸多报一条红 (M-99) 而台账没跟上 ⇒ 判红 (★证明它真在读上游闸★) ✔")
    ok += 1

    # ---- R12 · 反向用例: 越界 (板 md5 变了) ⇒ 判红 ★
    fresh()
    saved_pcb = PCB
    try:
        globals()["PCB"] = os.path.join(PROJ, "tmp", "iss444", "_fake_pcb_not_exist")
        judge_t5(base["entries"])
    finally:
        globals()["PCB"] = saved_pcb
    if not any("板" in f for f in FAILS):
        print("  ❌ R12 失败: 板读不到竟然没判红: %s" % FAILS[:3])
        return 1
    print("  ✅ R12: 板文件读不到 ⇒ 零写板自证判红 (★fail-closed★) ✔")
    ok += 1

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
