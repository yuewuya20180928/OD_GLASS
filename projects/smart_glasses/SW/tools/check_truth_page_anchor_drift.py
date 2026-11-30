#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_truth_page_anchor_drift.py —— ISS-441 通用【真相页证据行锚漂移闸】 (★新闸·零挂链★)

═══════════════════════════════════════════════════════════════════════════════
★**本闸是谁**: SW 侧 · sw-lead · ISS-441 (2026-11-30)
★**本闸判什么**: ★**全仓**真相页机器块里【用行号钉证据】的锚, 现在指没指对位置
★**本闸不判什么**: 不判板面铜 · 不判布通 · 不改任何既有真相页正文 · 不改任何既有闸判据
                 · 不挂 `state/gate_check.py` · 不外发 · 不代 main 决定【这 39 条该怎么修】
═══════════════════════════════════════════════════════════════════════════════

★**★它与现有两道闸的本质区别★**:
  ★`check_sw_unc45_fw_usage.py` / `check_sw_unc45_unjudgeable_closure.py`
    ⇒ ★**只查它们自己那一张表** ★ (★一个块一个块写死★)
  ★★**本闸查【全仓】** ⇒ 遍历 `SW/` `HW/` `MECH/` 全部 `*.md` 的全部 ```json <tag>``` 机器块
    ⇒ 任何新增真相页【自动进覆盖面】 ⇒ ⇒ **不再有"没人管的那一半"** ★

★**★判据 (★与现有两道闸 T2 同款, 但覆盖面从【一张表】扩到【全仓】★)**:
  读该锚指向的那一行 ⇒ 该行必须含该行的【身份串】 ⇒ 否则 = 【锚已漂】

★**★★【身份串】三档 (★ISS-441 的机制修法·本闸支持★)★★:
  ★**档 1 · `evidence_specs` (★新机制·最高优先★)**:
    行里若声明 `evidence_specs: [{path, line, expect:[...], why}]`
    ⇒ ★**该行所有锚改由 spec 的 `expect` 判** ⇒ ⇒ 期望串【显式化】⇒ 不再假红
    ⇒ ⇒ ★**这是本单建议 main 采用的机制修法 (真相页自产 + 显式期望串)★**
  ★**档 2 · 机器块级 `evidence_expect_map`**: `{ "<锚串>": ["期望串", ...] }`
  ★**档 3 · 兜底 (现状)**: 该行的 `net` + `designators[]` ⇒ ★**与现有两道闸完全同口径★**
    ⇒ ★⇒ 档 3 判红 = 【现状口径下的红】, 但本闸会【逐条标明它到底是哪一类】 ★
    (★真漂 / 判据不适用 / 分片行号锚 / 行号语义陷阱★) ⇒ ★**不许把"判据不适用"当成"漂"去改行号** ★

★**★★【行号语义】(★ISS-441 头号发现★)★★:
  python `str.splitlines()` 会在 `\\x0b \\x0c \\x1c \\x85 \\u2028` 上【也切行】,
  而 `wc -l` / `awk` / `sed -n 'Np'` / `grep -n` / 人 数行 ⇒ 只认 `\\n`
  ⇒ ★**同一个"行号", 两种数法可以差几十行** ★
  ⇒ ★实测: `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt` (★PDF 抽取文本★) 里
    有 **47 个 form feed (\\x0c)** ⇒ 真行数 2921, python `splitlines()` 切出 2967 ⇒ 差 46 行 ★
  ⇒ ⇒ 真相页作者 (sed/grep 数行) 与现有闸 (splitlines 读行) 读的【不是同一行】 ★
  ⇒ ⇒ ★**本闸默认用【真行号语义】(只认 \\n)⇒ 与作者数法一致★** ★
  ⇒ ⇒ 并且 T2b 会【显式点名】哪些被引文件有语义陷阱

退出码:
  0 = 全过 (T1..T6 全绿)
  1 = 有不通过项 (★逐条打印·不许只说"有漂移"★)
  2 = 用法错误 / 依赖缺失
  ★**--selftest** ⇒ 跑 6 条反向用例 ⇒ 末行逐字 `ALL TESTS PASS` ⇒ rc=0
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))          # ← SW/tools/ ⇒ 项目根
sys.path.insert(0, HERE)

import scan_evidence_anchor_drift as scan_mod            # ★同目录扫描器·复用★

# ═══════════════════════════════════════════════════════════════════════════
# 常量
# ═══════════════════════════════════════════════════════════════════════════

DEFAULT_ROOTS = ("SW", "HW", "MECH")

# ★**真相页机器块清单 (★已签收件的机器块, 删掉整个块 ⇒ T3 必须红★)** ★
TRUTH_PAGE_BLOCK_MANIFEST = {
    "SW/BOARD_ONEPASS_C4_BUCKET_SOURCE_DEDUP.md": ["iss428-c4-bucket-table"],
    "SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md": [
        "iss424-unc45-table", "iss427-unc45-unjudgeable-append"],
    "SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md": [
        "iss427-unc45-unjudgeable-append", "iss427-unc45-unjudgeable-table"],
}

# ★**零写板自证基线 (★板三证 + 三张真源表 md5★)** ★
BASELINE_BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BASELINE_BOARD_SIZE = 4940213
BASELINE_BOARD_MTIME_NS = 1793920037362193413
BASELINE_SOURCE_TABLES = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}
DEFAULT_BOARD = "HW/PCB/demo_mainboard.kicad_pcb"
DEFAULT_GATE_CHECK = "state/gate_check.py"

SELF_NAME = "check_truth_page_anchor_drift"


# ═══════════════════════════════════════════════════════════════════════════
# 工具
# ═══════════════════════════════════════════════════════════════════════════


def md5_of(rel):
    p = os.path.join(PROJ, rel)
    if not os.path.isfile(p):
        return None
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def board_stat(rel=DEFAULT_BOARD):
    p = os.path.join(PROJ, rel)
    st = os.stat(p)
    return {"md5": md5_of(rel), "size": st.st_size, "mtime_ns": st.st_mtime_ns}


# ═══════════════════════════════════════════════════════════════════════════
# 扫描 (★复用扫描器 + 加档 1/档 2 机制★)
# ═══════════════════════════════════════════════════════════════════════════


def spec_expect_map(block_obj):
    """★档 2 · 机器块级 `evidence_expect_map`: { "<锚串>": ["期望串", ...] }★"""
    m = block_obj.get("evidence_expect_map")
    if isinstance(m, dict):
        return m
    return {}


def row_specs(row):
    """★档 1 · 行级 `evidence_specs`: [{path, line, expect:[...], why}]★"""
    sp = row.get("evidence_specs")
    if isinstance(sp, list):
        return sp
    return None


def scan_all(roots, line_mode="native", extra_pages=(), only_extra=False):
    """⇒ (records, stats, blocks_found)"""
    recs, stats = scan_mod.scan(list(roots), "all", line_mode)
    blocks_found = {}
    for p_abs, p_rel, _ in scan_mod.iter_truth_pages(roots):
        for tag, _obj in scan_mod.iter_machine_blocks(p_abs):
            blocks_found.setdefault(p_rel, set()).add(tag)

    # ★**档 1 / 档 2: 把"显式期望串"套上去 ⇒ 这类锚不再按 net/designators 判★**
    #   ⇒ 需要重跑一遍带 spec 的判定
    extra = []
    if only_extra:
        recs = []
        for p in extra_pages:
            p_abs = os.path.join(PROJ, p) if not os.path.isabs(p) else p
            if not os.path.isfile(p_abs):
                continue
            rel = os.path.relpath(p_abs, PROJ)
            pm = os.path.getmtime(p_abs)
            for tag, obj in scan_mod.iter_machine_blocks(p_abs):
                blocks_found.setdefault(rel, set()).add(tag)
                emap = spec_expect_map(obj)
                rows = obj.get("rows")
                if not isinstance(rows, list):
                    continue
                for i, row in enumerate(rows):
                    if not isinstance(row, dict):
                        continue
                    found = []
                    scan_mod.walk_evidence_lines(row, "row", found)
                    for fieldpath, anchor in found:
                        is_top = (fieldpath == "row.evidence_lines")
                        rec = judge_with_spec(rel, pm, tag, i, fieldpath, anchor,
                                              row, emap, line_mode)
                        rec["tier"] = "top" if is_top else "nested"
                        extra.append(rec)
        recs = extra
    return recs, stats, blocks_found


def judge_with_spec(page_rel, page_mtime, tag, idx, fieldpath, anchor, row,
                    emap, line_mode):
    """★判单条锚; 若该行/该块声明了【显式期望串】, 则用期望串判, 否则用 net/designators★"""
    rec = scan_mod.judge_anchor(page_rel, page_mtime, tag, idx, fieldpath,
                                anchor, row, line_mode)
    exp = None
    src = None
    specs = row_specs(row)
    if specs:
        for s in specs:
            if not isinstance(s, dict):
                continue
            spath = s.get("path")
            sline = s.get("line")
            if spath is None or sline is None:
                continue
            if "%s:%s" % (spath, sline) == anchor or (
                    spath == anchor.rpartition(":")[0]
                    and str(sline) == anchor.rpartition(":")[2]):
                exp = s.get("expect")
                src = "evidence_specs"
                break
    if exp is None:
        e2 = emap.get(anchor)
        if isinstance(e2, list):
            exp = e2
            src = "evidence_expect_map"
    if exp is None:
        return rec
    # ★**有显式期望串 ⇒ 用期望串重判★**
    exp = [e for e in exp if isinstance(e, str) and e]
    if not exp:
        return rec
    toks = exp
    rec["tokens"] = toks
    if ":" not in anchor:
        return rec
    fpath, _, lno = anchor.rpartition(":")
    if not lno.isdigit():
        return rec
    abs_p = os.path.join(PROJ, fpath)
    if not os.path.isfile(abs_p):
        return rec
    lines = scan_mod.read_lines(abs_p, line_mode)
    if lines is None:
        return rec
    n = int(lno)
    if n < 1 or n > len(lines):
        return rec
    content = lines[n - 1]
    rec["line_text"] = content.strip()
    rec["expect_source"] = src
    if any(t in content for t in toks):
        rec["verdict"] = "OK"
        rec["cause"] = None
        rec["fix"] = None
        rec["candidates"] = []
        rec["sec_hit"] = None
    else:
        rec["verdict"] = "DRIFT"
        rec["fix"] = ("★显式期望串不满足★ (期望 %s) ⇒ 该锚真的指错了 ⇒ 改行号"
                      % ("/".join(toks)))
        rec["cause"] = "X"
        rec["candidates"] = []
        rec["sec_hit"] = None
    return rec


# ═══════════════════════════════════════════════════════════════════════════
# 判据
# ═══════════════════════════════════════════════════════════════════════════


def run_checks(recs, stats, blocks_found, board_now, roots, gate_check_rel,
               check_manifest=True, manifest=None):
    res = []
    manifest = manifest or TRUTH_PAGE_BLOCK_MANIFEST

    # ── T1 · 全仓扫描面 + 逐条点名 (★有漂移就红·红的是现状★) ─────────────
    t1 = []
    if not recs:
        t1.append("扫描到 0 条锚 ⇒ 扫描面为空")
    drift = [r for r in recs if r["verdict"] == "DRIFT"]
    deleted = [r for r in recs if r["verdict"] == "DELETED_ANCHOR"]
    other = [r for r in recs if r["verdict"] not in ("OK", "DRIFT")]
    for r in other:
        t1.append("%s [%s] idx%s %s ⇒ %s"
                  % (r["page"], r["tag"], r["row_idx"], r["anchor"], r["verdict"]))
    if drift:
        t1.append("★有 %d 条证据行锚漂移 ⇒ 逐条点名见下方" % len(drift))
    if deleted:
        t1.append("★有 %d 条【该删】(声明的锚条数对不上) ⇒ 见下方" % len(deleted))
    res.append(("T1", "全仓扫描 + 逐条点名 (★有漂移即红★)", not t1,
                ("锚 %d 条 · 漂 0 条 · 逐条见下方点名段" % len(recs))
                if not t1 else
                ("锚 %d 条 · 漂 %d 条 ⇒ 逐条点名见下方 (★红的是现状·不是闸坏了★) · "
                 "【该删】%d 条 · 另有 %d 条异常: %s"
                 % (len(recs), len(drift), len(deleted), len(other),
                    "; ".join(t1[:6]) if other else "无"))))

    # ── T2 · 分级 + 真漂识别 ─────────────────────────────────────────────
    cause = {}
    for r in drift:
        cause[r["cause"]] = cause.get(r["cause"], 0) + 1
    # ★**真漂 = 【源文件在真相页落笔之后被合法改过】且【不是分片】⇒ 那条才可能只是行号后移★**
    real_shift = [r for r in drift
                  if r["cause"] == "A" and r.get("candidates")]
    res.append(("T2", "漂移分级 (A/B/C) + 真漂识别", True,
                "漂 %d 条 ⇒ %s (★A=源文件被合法改过⇒行号后移 · B=被引行不含身份串 · "
                "C=分片行号锚·结构上不可能稳★) · ★**真·指错位置(可重指)= %d 条** ⇒ "
                "其余 %d 条是【判据不适用 / 分片锚】⇒ ★**不许拿【漂】当【行号错】去改锚** ★"
                % (len(drift),
                   "/".join("%s=%d" % (k, cause[k]) for k in sorted(cause)),
                   len(real_shift), len(drift) - len(real_shift))))

    # ── T2b · 行号语义自检 (★ISS-441 头号发现★) ──────────────────────────
    traps = stats.get("semantics_trap") or []
    trap_msgs = []
    for t in traps:
        trap_msgs.append("%s (真行数 %d vs python splitlines %d · form feed %d ⇒ 差 %d 行)"
                         % (t["path"], t["native_lines"], t["splitlines_lines"],
                            t["formfeeds"], t["splitlines_lines"] - t["native_lines"]))
    res.append(("T2b", "行号语义自检 (★真行号 vs python splitlines★)", True,
                ("★被引文件 %d 个存在语义陷阱★ ⇒ ★**本闸读行一律用【真行号语义】(只认 \\n)★** ⇒ "
                 "真相页作者 (sed/grep 数行) 与本闸读的是同一行 ⇒ %s"
                 % (len(traps), " | ".join(trap_msgs)))
                if traps else "被引文件行号语义全部一致 (无 form feed 陷阱)"))

    # ── T3 · fail-closed ─────────────────────────────────────────────────
    t3 = []
    if not roots:
        t3.append("扫描根为空")
    if stats.get("pages", 0) <= 0:
        t3.append("扫不到任何真相页")
    if stats.get("blocks", 0) <= 0:
        t3.append("扫不到任何机器块")
    if not recs:
        t3.append("扫不到任何证据行锚")
    # ★**机器块清单: 谁把已签收件的整个机器块删了 ⇒ 必须红 (不许静默跳过)★**
    scope = set(blocks_found.keys())
    for page, tags in sorted(manifest.items()):
        if not os.path.isfile(os.path.join(PROJ, page)):
            t3.append("★真相页缺失★: %s 不存在了 ⇒ 不许静默跳过 ⇒ 判红" % page)
            continue
        if page not in scope:
            continue
        got = blocks_found.get(page, set())
        for tag in tags:
            if tag not in got:
                t3.append("★机器块缺失★: %s 的 `%s` 块不见了 ⇒ "
                          "不许静默跳过 ⇒ 判红" % (page, tag))
    res.append(("T3", "fail-closed (★扫不到 / 块被删 ⇒ 一律红★)", not t3,
                ("真相页 %d · 机器块 %d · 锚 %d · 清单 %d 块全在"
                 % (stats.get("pages", 0), stats.get("blocks", 0), len(recs),
                    sum(len(v) for v in manifest.values())))
                if not t3 else "; ".join(t3[:6])))

    # ── T5 · 零写板零落表自证 ────────────────────────────────────────────
    t5 = []
    if board_now["md5"] != BASELINE_BOARD_MD5:
        t5.append("板 md5 变了 %s ⇒ 基线 %s" % (board_now["md5"], BASELINE_BOARD_MD5))
    if board_now["size"] != BASELINE_BOARD_SIZE:
        t5.append("板 size 变了 %s ⇒ 基线 %s" % (board_now["size"], BASELINE_BOARD_SIZE))
    if board_now["mtime_ns"] != BASELINE_BOARD_MTIME_NS:
        t5.append("板 mtime 变了 %s ⇒ 基线 %s"
                  % (board_now["mtime_ns"], BASELINE_BOARD_MTIME_NS))
    for rel, want in sorted(BASELINE_SOURCE_TABLES.items()):
        got = md5_of(rel)
        if got != want:
            t5.append("真源表 %s md5 变了 %s ⇒ 基线 %s" % (rel, got, want))
    res.append(("T5", "零写板零落表自证 (★板三证 + 三张真源表 md5★)", not t5,
                ("板 %s / %d B / mtime_ns %s · 三张真源表 md5 全部与基线逐字相同"
                 % (board_now["md5"], board_now["size"], board_now["mtime_ns"]))
                if not t5 else "; ".join(t5[:6])))

    # ── T6 · 零挂链自证 ──────────────────────────────────────────────────
    gc = os.path.join(PROJ, gate_check_rel)
    hits = 0
    if os.path.isfile(gc):
        hits = open(gc, encoding="utf-8", errors="replace").read().count(SELF_NAME)
    res.append(("T6", "零挂链自证 (★本闸不在门禁链里★)", hits == 0,
                "grep %s %s ⇒ %d (★0 = 零挂链成立★)"
                % (SELF_NAME, gate_check_rel, hits)))

    # ── T4 · 反向用例自证 (★跑 --selftest·6 条必须真能打红★) ─────────────
    if os.environ.get("ISS441_SELFTEST_CHILD") == "1":
        res.append(("T4", "反向用例自证 (★--selftest 6 条★)", True,
                    "★子进程·不自递归★ (真实验证请手动跑 --selftest)"))
    else:
        env = dict(os.environ)
        env["ISS441_SELFTEST_CHILD"] = "1"
        cp = subprocess.run([sys.executable, os.path.abspath(__file__), "--selftest"],
                            capture_output=True, text=True, cwd=PROJ, env=env)
        last = [l for l in (cp.stdout or "").strip().splitlines() if l.strip()]
        res.append(("T4", "反向用例自证 (★--selftest 6 条★)", cp.returncode == 0,
                    ("子进程 rc=0 · 末行 %s"
                     % (last[-1] if last else "(空)"))))

    return res


# ═══════════════════════════════════════════════════════════════════════════
# main
# ═══════════════════════════════════════════════════════════════════════════


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="ISS-441 通用真相页证据行锚漂移闸 (★全仓·零挂链★)")
    ap.add_argument("--roots", default=",".join(DEFAULT_ROOTS))
    ap.add_argument("--line-mode", choices=("native", "splitlines"), default="native")
    ap.add_argument("--extra-page", action="append", default=[],
                    help="★额外要扫的真相页文件 (相对项目根)★")
    ap.add_argument("--only-extra", action="store_true",
                    help="★只扫 --extra-page (★沙盒自测用·不许漏掉全仓面★)")
    ap.add_argument("--json-out", default="")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--manifest", default="",
                    help="★额外的机器块清单 (JSON: {页面: [tag, ...]})·★沙盒自测用★")
    a = ap.parse_args(argv)
    a.roots = [r.strip() for r in a.roots.split(",") if r.strip()]
    a.extra_pages = list(a.extra_page)
    return a


def load_manifest(path):
    m = dict((k, list(v)) for k, v in TRUTH_PAGE_BLOCK_MANIFEST.items())
    if not path:
        return m
    p = os.path.join(PROJ, path) if not os.path.isabs(path) else path
    with open(p, encoding="utf-8") as fh:
        extra = json.load(fh)
    for k, v in (extra or {}).items():
        m.setdefault(k, [])
        for t in v:
            if t not in m[k]:
                m[k].append(t)
    return m


def print_report(recs, stats, res, roots, line_mode):
    drift = [r for r in recs if r["verdict"] == "DRIFT"]
    deleted = [r for r in recs if r["verdict"] == "DELETED_ANCHOR"]
    top_drift = [r for r in drift if r["tier"] == "top"]
    nest_drift = [r for r in drift if r["tier"] == "nested"]
    print("=" * 100)
    print("  ISS-441 闸 · 通用【真相页证据行锚】漂移 (★全仓·零挂链·不代 main 拍修法★)")
    print("=" * 100)
    print("  扫描根: %s" % ", ".join(roots))
    print("  行号语义: %s"
          % ("native (★只认 \\n ⇒ 与 wc -l/awk/sed/grep 一致★)"
             if line_mode == "native" else "splitlines (★python 语义·对照用★)"))
    print("  真相页 %d 个 · 机器块 %d 个 · 行 %d 行 · 锚 %d 条"
          % (stats.get("pages", 0), stats.get("blocks", 0), stats.get("rows", 0),
             len(recs)))
    print("  ★**派活书口径 (行级)**: 锚 %d · 漂 %d   |   ★**完整口径 (含嵌套)**: 漂 %d"
          % (len([r for r in recs if r["tier"] == "top"]), len(top_drift),
             len(nest_drift)))
    print("-" * 100)
    nfail = 0
    for tid, name, ok, msg in res:
        print("  %s %s %s — %s" % ("✅" if ok else "❌", tid, name, msg))
        if not ok:
            nfail += 1
    print("-" * 100)
    if drift:
        print("  ★★★【逐条点名】%d 条漂移锚 (★红的是现状·不是闸坏了★) ★★★" % len(drift))
        for i, r in enumerate(drift, 1):
            print("  %3d) %s [%s] idx%s %s  net=%s"
                  % (i, r["page"], r["tag"], r["row_idx"], r["field"], r["net"]))
            print("       锚: %s" % r["anchor"])
            print("       ★现在那行★: %s" % ((r["line_text"] or "")[:110]))
            print("       漂因: %s   修法: %s" % (r["cause"], r["fix"]))
            if r.get("candidates"):
                print("       候选行: %s"
                      % "; ".join("L%d %s" % (c["line"], c["text"][:60])
                                  for c in r["candidates"][:4]))
    else:
        print("  ★无漂移★")
    if deleted:
        print("  ★★★【该删】%d 条 (★行级声明的锚条数与盘上对不上⇒有人删了锚★) ★★★" % len(deleted))
        for i, r in enumerate(deleted, 1):
            print("  %3d) %s [%s] idx%s %s net=%s"
                  % (i, r["page"], r["tag"], r["row_idx"], r["field"], r["net"]))
            print("       %s" % r["fix"])
    print("-" * 100)
    return nfail


def main(argv=None):
    a = parse_args(argv)
    if a.selftest:
        return selftest(a)

    recs, stats, blocks_found = scan_all(a.roots, a.line_mode, a.extra_pages,
                                          a.only_extra)
    board_now = board_stat()
    res = run_checks(recs, stats, blocks_found, board_now, a.roots,
                     DEFAULT_GATE_CHECK,
                     manifest=load_manifest(a.manifest))
    nfail = print_report(recs, stats, res, a.roots, a.line_mode)

    if a.json_out:
        d = os.path.dirname(os.path.abspath(a.json_out))
        if d and not os.path.isdir(d):
            os.makedirs(d, exist_ok=True)
        with open(a.json_out, "w", encoding="utf-8") as fh:
            json.dump({"results": [{"tid": t, "name": n, "ok": o, "msg": m}
                                    for t, n, o, m in res],
                       "stats": stats,
                       "records": recs}, fh, ensure_ascii=False, indent=1)

    if nfail:
        print("❌ 不通过 %d 项" % nfail)
        return 1
    print("✅ 全过 (T1..T6) — ★本闸零挂链, 状态由人工触发★")
    return 0


# ═══════════════════════════════════════════════════════════════════════════
# --selftest : 6 条反向用例 (★每条必须真能把它打红★)
# ═══════════════════════════════════════════════════════════════════════════

SANDBOX = os.path.join(PROJ, "tmp", "iss441", "selftest")
SANDBOX_PAGE = "SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md"
BLOCK_TAG = "iss427-unc45-unjudgeable-table"


def _make_sandbox_page(mutate_block=None, drop_block=False, drop_anchor=False,
                       add_specs=False):
    """★造一份沙盒真相页 (★真页一个字节不动★) ⇒ 返回 (相对路径, 绝对路径)★"""
    if os.path.isdir(SANDBOX):
        shutil.rmtree(SANDBOX)
    os.makedirs(SANDBOX, exist_ok=True)
    src = os.path.join(PROJ, SANDBOX_PAGE)
    txt = open(src, encoding="utf-8").read()
    m = re.search(r"```json\s+" + re.escape(BLOCK_TAG) + r"\s*\n(.*?)\n```", txt, re.S)
    if not m:
        raise AssertionError("沙盒造页失败: 找不到块 %s" % BLOCK_TAG)
    if drop_block:
        newtxt = txt[:m.start()] + txt[m.end():]
    else:
        blk = json.loads(m.group(1))
        if drop_anchor:
            for r in blk.get("rows", []):
                ev = r.get("evidence_lines")
                if isinstance(ev, list) and ev:
                    ev.pop(0)
                    break
            # ★"删掉一条锚" ⇒ 必须被归到【该删】类 ⇒ 靠行级 `evidence_n` 声明的条数★
            for r in blk.get("rows", []):
                ev = r.get("evidence_lines")
                if isinstance(ev, list) and r.get("evidence_n"):
                    r["evidence_n"] = len(ev) + 1
                    break
        if add_specs:
            for r in blk.get("rows", []):
                ev = r.get("evidence_lines") or []
                specs = []
                for a in ev:
                    if ":" not in a:
                        continue
                    f, _, l = a.rpartition(":")
                    specs.append({"path": f, "line": int(l),
                                  "expect": ["__NO_SUCH_TOKEN_ISS441__"],
                                  "why": "★故意写错的期望串·用于反向用例★"})
                r["evidence_specs"] = specs
        if mutate_block:
            mutate_block(blk)
        newblk = "```json %s\n%s\n```" % (BLOCK_TAG, json.dumps(blk, ensure_ascii=False,
                                                              indent=1))
        newtxt = txt[:m.start()] + newblk + txt[m.end():]
    rel = "tmp/iss441/selftest/SANDBOX_TRUTH_PAGE.md"
    dst = os.path.join(PROJ, rel)
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(newtxt)
    return rel, dst


def _run_gate(extra_pages, only_extra=True, roots=None, manifest=None):
    cmd = [sys.executable, os.path.abspath(__file__)]
    cmd += ["--roots", ",".join(roots or DEFAULT_ROOTS)]
    for p in extra_pages:
        cmd += ["--extra-page", p]
    if only_extra:
        cmd += ["--only-extra"]
    if manifest:
        cmd += ["--manifest", manifest]
    cp = subprocess.run(cmd, capture_output=True, text=True, cwd=PROJ)
    return cp


SANDBOX_MANIFEST = "tmp/iss441/selftest/SANDBOX_MANIFEST.json"


def _write_sandbox_manifest(page_rel, tags):
    p = os.path.join(PROJ, SANDBOX_MANIFEST)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump({page_rel: list(tags)}, fh, ensure_ascii=False, indent=1)
    return SANDBOX_MANIFEST


def selftest(a):
    print("=" * 100)
    print("  ISS-441 闸 · --selftest (★6 条反向用例·每条必须真能把它打红★)")
    print("=" * 100)
    fails = []

    def check(name, cond, detail):
        print("  %s %s — %s" % ("✅" if cond else "❌", name, detail))
        if not cond:
            fails.append(name)

    base_board = board_stat()

    # ── (a) 沙盒页锚行号改错 ⇒ 必须被抓 ─────────────────────────────────
    def mut_line(blk):
        for r in blk.get("rows", []):
            ev = r.get("evidence_lines")
            if isinstance(ev, list) and ev:
                f, _, l = ev[0].rpartition(":")
                ev[0] = "%s:%d" % (f, int(l) + 137)
                return
        raise AssertionError("没有可改的锚")
    rel, _ = _make_sandbox_page(mutate_block=mut_line)
    cp = _run_gate([rel])
    check("(a) 沙盒真相页里把某条锚的行号改错 ⇒ 闸必须 rc≠0",
          cp.returncode != 0, "rc=%d (期望非 0)" % cp.returncode)
    check("(a) 且必须【逐条点名】那条锚",
          "SANDBOX_TRUTH_PAGE.md" in cp.stdout and "DRIFT" not in cp.stdout.split("逐条点名")[0][-400:]
          if "逐条点名" in cp.stdout else False,
          "点名段出现 SANDBOX_TRUTH_PAGE.md = %s"
          % ("SANDBOX_TRUTH_PAGE.md" in cp.stdout))

    # ── (b) 删掉一条锚 ⇒ 必须被归到【该删】类 ──────────────────────────
    rel, _ = _make_sandbox_page(drop_anchor=True)
    cp = _run_gate([rel])
    check("(b) 沙盒真相页里删掉一条锚 ⇒ 闸必须 rc≠0",
          cp.returncode != 0, "rc=%d (期望非 0)" % cp.returncode)
    check("(b) 且必须被归到【该删】类",
          "该删" in cp.stdout and "DELETED_ANCHOR" not in cp.stdout,
          "输出含『该删』= %s" % ("该删" in cp.stdout))

    # ── (c) 删掉整个机器块 ⇒ 必须判红 (不许静默跳过) ───────────────────
    rel, _ = _make_sandbox_page(drop_block=True)
    man = _write_sandbox_manifest(rel, [BLOCK_TAG])
    cp = _run_gate([rel], manifest=man)
    check("(c) 沙盒真相页里删掉整个机器块 ⇒ 闸必须 rc≠0",
          cp.returncode != 0, "rc=%d (期望非 0)" % cp.returncode)
    check("(c) 且必须点名『机器块缺失』",
          "机器块缺失" in cp.stdout,
          "输出含『机器块缺失』= %s" % ("机器块缺失" in cp.stdout))

    # ── (d) 显式期望串写错 ⇒ 判红 (★证明档 1 机制真的会判★) ─────────────
    rel, _ = _make_sandbox_page(add_specs=True)
    cp = _run_gate([rel])
    check("(d) 显式期望串 (evidence_specs) 写错 ⇒ 闸必须 rc≠0",
          cp.returncode != 0, "rc=%d (期望非 0)" % cp.returncode)
    check("(d) 且必须点名『显式期望串不满足』",
          "显式期望串不满足" in cp.stdout,
          "输出含『显式期望串不满足』= %s" % ("显式期望串不满足" in cp.stdout))

    # ── (e) 扫描面为空 ⇒ fail-closed 必须红 ────────────────────────────
    empty_root = "tmp/iss441/selftest/EMPTY"
    os.makedirs(os.path.join(PROJ, empty_root), exist_ok=True)
    cp = _run_gate([], only_extra=False, roots=[empty_root])
    check("(e) 扫描面为空 (★扫不到任何真相页★) ⇒ 必须 fail-closed 判红",
          cp.returncode != 0, "rc=%d (期望非 0)" % cp.returncode)

    # ── (f) 真板三证在 selftest 后逐字未变 ─────────────────────────────
    after = board_stat()
    check("(f) 真板三证在 selftest 后逐字未变",
          after["md5"] == base_board["md5"] and after["size"] == base_board["size"]
          and after["mtime_ns"] == base_board["mtime_ns"],
          "md5=%s size=%s mtime_ns=%s" % (after["md5"], after["size"],
                                           after["mtime_ns"]))

    print("-" * 100)
    if fails:
        print("❌ selftest 失败 %d 项: %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
