#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-419 · sw-lead · 「板那一趟」S1 改名当天 · SW 侧【改名漂移检测面覆盖度闸】 (★零挂链★)
=================================================================================================
★★**这道闸判的是什么东西** ★ (★ISS-419 任务书 §②★):

  ★**只判一件事**: ★**「改名漂移检测闸」(★`SW/tools/check_sw_ref_reachability.py`★) 能不能抓到
  「板那一趟」S1 要改的那批改名? 它现在是不是已经【过期】了?** ★
  ⇒ ★**不判**「文档里有没有位号」· **不判**文档质量 · **不越权成质量闸** ★

★★★**★为什么必须有它 (★ISS-419 任务书 §①·本机实读★)** ★★★:
  ★**那道闸认「谁被改名了」的唯一判据源 = 源文件里那张冻结表 `DESIGNATOR_REGISTRY`** ★
    (★源文件 L415 判据链: `if token in idx["registry"]: return ("DESIGNATOR_DRIFT", "C2", ...)`★) ★
  ⇒ ★**冻结表过期 = 改名漂移检测面直接失守** ⇒ ★**而全仓今天【零闸覆盖】这件事** ★
    (★`state/gate_check.py` L222 只挂了那道闸本身; ISS-416 兜底闸对拍的是真相页里的 skip 文案表·
      ★**不是位号冻结表**★ ⇒ 它压根没看这张表★) ★

★★★★**★六条判据 (★逐条机器可判·不许靠注释说绿★)** ★★★★★:
  T1 冻结表新鲜度 : ★源文件 `DESIGNATOR_REGISTRY` == ★**现跑** `--freeze-registry` 的输出 (★集合相等★)
                    ⇒ ★**条数相等只是它的必要条件**★ ⇒ ★**条数相等但少了一条真位号 ⇒ 照样红** ★
                    ⇒ ★**必须现跑**·不许写死 74 或 126 ★
  T2 改名清单覆盖度: ★现读改名清单 (★`logs/iss321/rename_sets.json`·218 行·`new != old_pins` = 186 条★)
                    ⇒ ★逐个 ref 查它在不在源文件冻结表里** ★
                    ⇒ ★**判红口径 (★口径声明·★理由见下★)**: 「缺口」= ★**被 SW 文档引用** ∧ ★在待改名名单里★
                      ∧ ★**不在冻结表里**★ ⇒ ★那才是「C2 抓不到它」的真实缺口 ★
                    ⇒ ★**为什么不用「186 个全部必须在冻结表里」当判红条件**: ★**那 80 个今天没被任何
                      `SW/*.md` 引用 ⇒ `--freeze-registry` 按构造就收不到它们 (★它只收文档里出现过的 token★)
                      ⇒ ★**拿它当判红条件 ⇒ 恒红 ⇒ 恒红的闸不传递任何信息** ★ ⇒ ★**只报读数不判红** ★
  T3 桶可判性实跑 : ★用**闸自己的 `classify()`** 实跑改名后场景 (★P1 = 板改名·网表未改名★ /
                    ★P2 = 板+网表都改名 = ★真·S1 那天★) ⇒ ★统计落进 DRIFT / MISSING / 其他 的分布** ★
                    ⇒ ★任一 token 改名后【不落进 `FAIL_CLASSES` 里的任何一桶】⇒ ★**判红 + 点名**
                      (★那就是「改了名没人抓」★) ★
                    ⇒ ★`FAIL_CLASSES` 必须现读源文件·不许写死 ★
  T4 覆盖闸自证   : ★**不许自己漏自己**★ ⇒ ①源表现读自证 (正则独立数一遍 == 导入模块的条数)
                    ②重建输出自证 (★解析出的条数 == stdout 自报的「★共 N 条★」★)
                    ③**反事实自证 (★现算·不是文档里的断言★)**: ★沙盒里给源闸的冻结表加一条假 token
                      ⇒ 重建表条数不变而源表条数变 ⇒ ★**T1 必红** ★
                    ④静态自证 (★AST★): ★本闸必须真的引用源文件的 `classify` / `FAIL_CLASSES` /
                      `DESIGNATOR_REGISTRY` ⇒ ★**不许自己重写一套判据** ★
  T5 fail-closed  : ★源文件读不到 / 改名清单读不到 / `classify()` 调不起来 / 重建子进程跑不起来
                    ⇒ ★判红 + 明说【★是输入问题不是判据问题★】★ ★
  T6 零挂链 + 零写板/零落表: ★AST 扫 import (★不用 grep★·禁网络库) + ★本闸名不许出现在
                    `state/gate_check.py`★ + ★板三项指纹 (md5/size/mtime) 与三张真源表 md5
                    **前后逐字相同**★ + ★**源文件 `check_sw_ref_reachability.py` 的 md5 前后逐字相同**
                    (★本单不许改它★) ★

★★★**★本闸不许做什么 (★写死★)** ★★★:
  ★**零写板** (只读板文件算 md5/size/mtime) ★
  ★**零落表** (只读网表/脚表/BOM 算 md5) ★
  ★**零改既有闸判据** (★`check_sw_ref_reachability.py` / `_v2.py` / `check_sw_silent_skip_guard.py`
    一律**只现读**·一个字节都不许改★) ★
  ★**零改既有页正文** (★真相页是【新建】文件·既有页只许引用★) ★
  ★**零挂链** (★`state/gate_check.py` 一个字节都不许动★) ★
  ★**零外发** (★源码里不许 import smtplib / requests / urllib / http.client / socket★) ★
  ★**不代拍** (★「冻结表什么时候重建 / 重建前还是重建后 / SOP 那条恒等式改成什么」都是 main 的地界★
    ⇒ ★本闸只报事实·§5 机器块 `decision_taken_here` = `not_decided_here`★) ★
  ★**不自签** (★不许写 `state/issue_log.yaml`★) ★

★★**用法** ★:
    python3 SW/tools/check_sw_rename_detect_coverage.py              # ★裸跑 · rc=1 (★红的是现状·设计意图★)
    python3 SW/tools/check_sw_rename_detect_coverage.py --selftest   # ★反向用例自检 (★末行 ALL TESTS PASS★)
    python3 SW/tools/check_sw_rename_detect_coverage.py --json       # ★机读输出 ★
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

# ===================================================================== 路径常量 (★全部相对项目根★)
SRC_GATE_REL = "SW/tools/check_sw_ref_reachability.py"
RENAME_LIST_REL = "logs/iss321/rename_sets.json"
GATE_CHECK_REL = "state/gate_check.py"
SELF_REL = "SW/tools/check_sw_rename_detect_coverage.py"
BOARD_REL = "HW/PCB/demo_mainboard.kicad_pcb"
TABLE_RELS = ("HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv")
SANDBOX_REL = "tmp/iss419/coverage_sbx"

# ★★零外发自证: 本闸源码里不许出现这些 import ★★
FORBIDDEN_IMPORTS = frozenset({"smtplib", "requests", "urllib", "http", "socket", "ftplib", "telnetlib"})

# ★★源闸的 md5 交叉对拍 (★建闸日 2026-11-25 实测·与 ISS-416 兜底闸登记的 digest 同一份·双绑★) ★★
# ★**源闸被改过 ⇒ 本闸读到的判据可能已经变了 ⇒ 判红 (可见)·不许悄悄跟着变** ★
SRC_GATE_MD5_EXPECTED = "1c4e74aafd772e84c7908f7e199d7208"


class InputError(Exception):
    """★fail-closed: 输入读不到 ⇒ 抛这个 ⇒ 判红 (★是输入问题不是判据问题★)"""


# ===================================================================== 小工具
def md5_of(path: str) -> str:
    h = hashlib.md5()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return ""


def stat_of(path: str):
    try:
        st = os.stat(path)
        return {"md5": md5_of(path), "size": st.st_size, "mtime": int(st.st_mtime)}
    except OSError:
        return {"md5": "", "size": -1, "mtime": -1}


def read_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError as exc:
        raise InputError("★输入文件读不了: %s (%s)" % (path, exc)) from exc


def load_source_module(root: str):
    """★现读源闸 (★只 import·不执行 main·不写任何东西★)★"""
    path = os.path.join(root, SRC_GATE_REL)
    if not os.path.isfile(path):
        raise InputError("★源闸文件不存在: %s" % SRC_GATE_REL)
    spec = importlib.util.spec_from_file_location("iss419_src_gate", path)
    if spec is None or spec.loader is None:
        raise InputError("★源闸 import 不了: %s" % SRC_GATE_REL)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as exc:  # ★fail-closed: 源闸调不起来 ⇒ 判红★ #
        raise InputError("★源闸 import 时抛异常 (%s): %s" % (type(exc).__name__, exc)) from exc
    for attr in ("DESIGNATOR_REGISTRY", "FAIL_CLASSES", "classify", "read_board_refs",
                 "read_netlist_refs", "read_net_names", "collect_doc_tokens", "build_aux_index"):
        if not hasattr(mod, attr):
            raise InputError("★源闸缺属性 `%s` ⇒ 判据接口变了 ⇒ fail-closed 判红" % attr)
    return mod


FREEZE_TOKEN_RX = re.compile(r'^\s+"([^"]+)",\s*$', re.M)
FREEZE_COUNT_RX = re.compile(r"#\s*★共\s*(\d+)\s*条★")


def run_freeze(root: str):
    """★现跑源闸的 `--freeze-registry` ⇒ 返回 (token 列表, stdout, stderr, rc)★
    ★**输出到 stdout·绝不写盘**★ (★源闸的 freeze_registry 只 print·不写文件·本单实测过★)★"""
    env = dict(os.environ)
    sbx = os.path.join(root, SANDBOX_REL)
    try:
        os.makedirs(sbx, exist_ok=True)
        env["TMPDIR"] = sbx
    except OSError:
        env["TMPDIR"] = os.path.join(root, "tmp")
    cmd = [sys.executable, os.path.join(root, SRC_GATE_REL), "--freeze-registry", "--root", root]
    try:
        proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True, timeout=600)
    except Exception as exc:
        raise InputError("★重建子进程跑不起来 (%s): %s" % (type(exc).__name__, exc)) from exc
    return proc.stdout, proc.stderr, proc.returncode


def parse_freeze(stdout: str):
    """★从重建 stdout 里解析 token 列表 + 自报条数 ★"""
    m = re.search(r"DESIGNATOR_REGISTRY\s*=\s*\((.*?)\n\)", stdout, re.S)
    if not m:
        raise InputError("★重建 stdout 里认不出 `DESIGNATOR_REGISTRY = ( ... )` 块 ⇒ fail-closed 判红")
    tokens = FREEZE_TOKEN_RX.findall(m.group(1))
    cnt = FREEZE_COUNT_RX.search(stdout)
    self_n = int(cnt.group(1)) if cnt else None
    return tokens, self_n


def load_rename_list(root: str):
    """★现读改名清单 ⇒ 返回 [(old, new)] (★`new != old_pins` 的那些= 186 条★)★"""
    path = os.path.join(root, RENAME_LIST_REL)
    if not os.path.isfile(path):
        raise InputError("★改名清单读不到: %s" % RENAME_LIST_REL)
    txt = read_text(path)
    try:
        data = json.loads(txt)
    except Exception as exc:
        raise InputError("★改名清单不是合法 JSON (%s): %s" % (type(exc).__name__, exc)) from exc
    rows = data.get("rows") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise InputError("★改名清单里没有 `rows` 列表 ⇒ fail-closed 判红")
    out = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        old = (r.get("old_pins") or "").strip()
        new = (r.get("new") or "").strip()
        if old and new and new != old:
            out.append((old, new))
    if not out:
        raise InputError("★改名清单里挑不出 `new != old_pins` 的行 ⇒ 口径变了 ⇒ fail-closed 判红")
    return out


def build_index(mod, root: str):
    """★用源闸自己的收集函数建索引 (★判据一个不改★)★"""
    board = mod.read_board_refs(os.path.join(root, BOARD_REL))
    netlist = mod.read_netlist_refs({"root": root})
    nets = mod.read_net_names(root)
    occ, n_docs = mod.collect_doc_tokens(root)
    doc_files, anchors, env_keys = mod.build_aux_index(root)
    return {
        "root": root,
        "board_refs": board,
        "netlist_refs": netlist,
        "live_refs": board | netlist,
        "net_names": nets,
        "doc_files": doc_files,
        "anchors": anchors,
        "env_keys": env_keys,
        "occ": occ,
        "n_docs": n_docs,
    }


def classify_scenario(mod, idx, registry, old_names, strip_nets: bool):
    """★用源闸自己的 `classify()` 实跑改名后场景 ⇒ 返回 {token: (cls, rule)} ★
    ★`strip_nets=True` ⇒ P2 (★板+网表都改名= 真·S1 那天★) · `False` ⇒ P1 (★板改名·网表未改名★) ★"""
    sc_idx = dict(idx)
    sc_idx["live_refs"] = set(idx["live_refs"]) - set(old_names)
    sc_idx["net_names"] = (set(idx["net_names"]) - set(old_names)) if strip_nets else set(idx["net_names"])
    sc_idx["registry"] = set(registry)
    out = {}
    for tok in sorted(set(old_names)):
        cls, rule, _note = mod.classify(tok, sc_idx, idx["occ"].get(tok, []))
        out[tok] = (cls, rule)
    return out


def full_gate_distribution(mod, idx, registry, old_names, strip_nets: bool):
    """★全量 token 宇宙的分类分布 (★= 那道闸当天会报什么★)★"""
    sc_idx = dict(idx)
    sc_idx["live_refs"] = set(idx["live_refs"]) - set(old_names)
    sc_idx["net_names"] = (set(idx["net_names"]) - set(old_names)) if strip_nets else set(idx["net_names"])
    sc_idx["registry"] = set(registry)
    dist = {}
    for tok in sorted(idx["occ"]):
        dist[tok] = mod.classify(tok, sc_idx, idx["occ"][tok])[0]
    return dist


# ===================================================================== 判据
def judge_T1(src_registry, fresh_tokens, fresh_self_n):
    """★T1 · 冻结表新鲜度 (★集合相等·条数相等只是必要条件★)★"""
    errors = []
    src = set(src_registry)
    fresh = set(fresh_tokens)
    missing = sorted(fresh - src)     # ★盘面有·表里没有 ⇒ 检测面漏了这些★
    extra = sorted(src - fresh)       # ★表里有·盘面已没有 ⇒ 表里有陈旧项★
    if fresh_self_n is not None and fresh_self_n != len(fresh):
        errors.append("★★重建 stdout 自报「共 %d 条」≠ 解析出的 %d 条 ⇒ 输出被截断/被手改 ⇒ 判红"
                      % (fresh_self_n, len(fresh)))
    if src != fresh:
        errors.append("★★源文件冻结表 ≠ 现跑重建表: 源表 %d 条 · 重建表 %d 条 · 差 %d 条 ⇒ "
                      "★C2 改名漂移检测面已失守 ⇒ 判红"
                      % (len(src), len(fresh), len(missing) + len(extra)))
        if missing:
            errors.append("★【盘面 live·表里没有】%d 条 (★C2 抓不到它们·逐条列出★): %s"
                          % (len(missing), ", ".join(missing)))
        if extra:
            errors.append("★【表里有·盘面已没有】%d 条 (★陈旧项★): %s"
                          % (len(extra), ", ".join(extra)))
    return {"ok": not errors, "errors": errors, "src_count": len(src), "fresh_count": len(fresh),
            "missing": missing, "extra": extra}


def judge_T2(src_registry, renames, idx):
    """★T2 · 改名清单覆盖度 (★口径声明见文件头★)★"""
    errors = []
    notes = []
    src = set(src_registry)
    occ = idx["occ"]
    not_in = [old for old, _new in renames if old not in src]
    referenced = [(old, new) for old, new in renames if old in occ]
    gap = [(old, new) for old, new in referenced if old not in src]
    unreferenced = [(old, new) for old, new in renames if old not in occ]
    if gap:
        errors.append("★★%d 个【被 SW 文档引用 且 在待改名名单里】的位号【不在源文件冻结表里】⇒ "
                      "★C2 抓不到它们 ⇒ 判红 (★逐条列出★)" % len(gap))
        errors.append("★缺口清单: %s" % ", ".join(o for o, _n in gap))
    if not_in:
        notes.append("★[读数·不单独判红] %d/%d 个待改名 ref 不在源文件冻结表里 (★其中 %d 条根本没被任何 "
                     "`SW/*.md` 引用 ⇒ `--freeze-registry` 按构造收不到 ⇒ 不构成检测面缺口★)"
                     % (len(not_in), len(renames), len(unreferenced)))
    return {"ok": not errors, "errors": errors, "notes": notes, "total": len(renames),
            "in_registry": len(renames) - len(not_in), "not_in_registry": len(not_in),
            "not_in_registry_list": not_in,
            "referenced": len(referenced), "unreferenced": len(unreferenced),
            "gap": [o for o, _n in gap], "gap_count": len(gap)}


def judge_T3(mod, idx, src_registry, renames):
    """★T3 · C2 桶可判性实跑 (★用闸自己的 classify()·不许改判据★)★
    ★**口径声明 (★写在判据里·不许含糊★)**: ★判红集合 = 【待改名 ∧ 被 `SW/*.md` 引用】的 ref★
      ⇒ ★**闸看不见的那些 (★今天没被任何文档引用·闸的 token 宇宙里根本没有它们·改名当天没有旧名可漂★)
      只报读数·不判红**★ ⇒ ★**理由**: ★那 80 条 `--freeze-registry` 按构造也收不到 ⇒ ★**拿它们当缺口
      等于要求判据去抓【文档里根本没有的引用】⇒ 判据永远抓不到 ⇒ 恒红 ⇒ 不传递信息** ★"""
    errors = []
    notes = []
    fail_classes = tuple(mod.FAIL_CLASSES)
    occ = idx["occ"]
    old_names = [o for o, _n in renames]
    judged = [o for o in old_names if o in occ]          # ★闸能看见的 (★被文档引用★)★
    invisible = [o for o in old_names if o not in occ]    # ★闸看不见的 ★
    out = {}
    for label, strip in (("P1", False), ("P2", True)):
        res = classify_scenario(mod, idx, src_registry, old_names, strip)
        dist_all = {}
        dist_judged = {}
        for tok in old_names:
            cls = res[tok][0]
            dist_all[cls] = dist_all.get(cls, 0) + 1
            if tok in occ:
                dist_judged[cls] = dist_judged.get(cls, 0) + 1
        j_out = sorted(t for t in judged if res[t][0] not in fail_classes)
        out[label] = {
            "dist_all_186": dict(sorted(dist_all.items())),
            "dist_judged": dict(sorted(dist_judged.items())),
            "judged_count": len(judged),
            "outside_fail": j_out,
            "invisible_count": len(invisible),
            "per_token": {t: list(v) for t, v in sorted(res.items())},
        }
        if j_out:
            errors.append("★★场景 %s: %d 个【被文档引用·所以闸看得见】的旧名改名后【落不进 "
                          "FAIL_CLASSES(%s)】⇒ ★改了名没人抓 ⇒ 判红"
                          % (label, len(j_out), "/".join(fail_classes)))
            errors.append("★场景 %s 落空清单: %s" % (label, ", ".join(j_out)))
    notes.append("★[读数·不判红] 另有 %d 个待改名 ref 闸【看不见】(★今天没被任何 `SW/*.md` 引用·"
                 "不在 token 宇宙里·改名当天没有旧名可漂·`--freeze-registry` 按构造也收不到★)"
                 % len(invisible))
    return {"ok": not errors, "errors": errors, "notes": notes, "scenarios": out,
            "judged_count": len(judged), "invisible_count": len(invisible),
            "invisible_list": invisible,
            "fail_classes": list(fail_classes)}


def judge_T4(root, src_text, mod, fresh_tokens, fresh_self_n):
    """★T4 · 覆盖闸自证 (★不许自己漏自己★)★
    ★**errors = 真失败 (判红)·notes = 自证通过的读数 (绿但不隐藏)★** ★"""
    errors = []
    notes = []
    # ① 源表现读自证: 正则独立数一遍 == 导入模块的条数
    src_count = len(mod.DESIGNATOR_REGISTRY)
    m_blk = re.search(r"DESIGNATOR_REGISTRY\s*=\s*\((.*?)\n\)", src_text, re.S)
    rx_tokens = FREEZE_TOKEN_RX.findall(m_blk.group(1)) if m_blk else []
    if len(rx_tokens) != src_count:
        errors.append("★★源表现读自证失败: 正则数出 %d 条 ≠ 导入模块 %d 条 ⇒ 读法不一致 ⇒ 判红"
                      % (len(rx_tokens), src_count))
    # ② 重建输出自证
    if fresh_self_n is None:
        errors.append("★重建 stdout 里没有自报的「★共 N 条★」⇒ 无法自证 ⇒ 判红")
    elif fresh_self_n != len(fresh_tokens):
        errors.append("★重建 stdout 自报 %d 条 ≠ 解析出 %d 条 ⇒ 判红" % (fresh_self_n, len(fresh_tokens)))
    # ③ 反事实自证 (★现算·沙盒里给源闸的冻结表加一条假 token ⇒ T1 必红★)
    try:
        sbx = os.path.join(root, SANDBOX_REL)
        os.makedirs(sbx, exist_ok=True)
        cp = os.path.join(sbx, "src_gate_t4_counterfact.py")
        shutil.copy2(os.path.join(root, SRC_GATE_REL), cp)
        txt = open(cp, "r", encoding="utf-8", errors="replace").read()
        marker = "\n)\n# ★共 %d 条★" % src_count
        pos = txt.find(marker)
        if pos < 0:
            errors.append("★反事实自证: 在沙盒副本里找不到冻结表的收尾锚点 ⇒ 判红")
        else:
            patched = txt[:pos] + '\n    "ISS419_FAKE_TOKEN_X",\n' + txt[pos:]
            patched = patched.replace("# ★共 %d 条★" % src_count,
                                      "# ★共 %d 条★" % (src_count + 1))
            with open(cp, "w", encoding="utf-8") as fh:
                fh.write(patched)
            out2, _e2, rc2 = run_freeze_copy(root, cp)
            if rc2 != 0:
                errors.append("★反事实自证: 沙盒副本跑重建失败 (rc=%d) ⇒ 判红" % rc2)
            else:
                t2, n2 = parse_freeze(out2)
                # ★**反事实的命题**: 沙盒源表 = 现状 + 1 条假 token (⇒ %d 条)★
                #   ·重建表必须【不变】(仍是 %d 条) ⇒ 证明重建表是现算的·与源表无关★
                #   ·⇒ 沙盒里的 T1 必然: 源表 %d ≠ 重建表 %d ⇒ ★**T1 必红** ★
                if len(t2) != len(fresh_tokens) or n2 != len(fresh_tokens):
                    errors.append("★★反事实自证失败: 沙盒里给源表加了 1 条假 token 后·重建表条数应【不变】"
                                  "仍为 %d ·但读到 %d ⇒ 重建输出没跟着源表走 ⇒ T1 读的不是现跑结果 ⇒ 判红"
                                  % (len(fresh_tokens), len(t2)))
                else:
                    notes.append("★[自证通过] 沙盒源表 %d 条 (现状 %d + 1 条假 token) ≠ 重建表 %d 条 "
                                 "⇒ 沙盒里的 T1 必红 ⇒ 证明 T1 的红来自「源表 ≠ 现跑结果」"
                                 % (src_count + 1, src_count, len(fresh_tokens)))
    except Exception as exc:
        errors.append("★反事实自证跑不起来 (%s): %s ⇒ 判红" % (type(exc).__name__, exc))
    # ④ 静态自证 (AST): 本闸必须引用源闸的三个判据接口 ⇒ 不许自己重写一套
    try:
        tree = ast.parse(open(os.path.abspath(__file__), "r", encoding="utf-8", errors="replace").read())
        used = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                used.add(node.attr)
            if isinstance(node, ast.Name):
                used.add(node.id)
        for need in ("classify", "FAIL_CLASSES", "DESIGNATOR_REGISTRY"):
            if need not in used:
                errors.append("★静态自证失败: 本闸源码里没有引用源闸的 `%s` ⇒ 可能自己重写了一套判据 ⇒ 判红" % need)
    except Exception as exc:
        errors.append("★静态自证跑不起来 (%s): %s ⇒ 判红" % (type(exc).__name__, exc))
    return {"ok": not errors, "errors": errors, "notes": notes}


def run_freeze_copy(root, script_path):
    env = dict(os.environ)
    sbx = os.path.join(root, SANDBOX_REL)
    try:
        os.makedirs(sbx, exist_ok=True)
        env["TMPDIR"] = sbx
    except OSError:
        pass
    cmd = [sys.executable, script_path, "--freeze-registry", "--root", root]
    proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True, timeout=600)
    return proc.stdout, proc.stderr, proc.returncode


def judge_T5(root):
    """★T5 · fail-closed (★是输入问题不是判据问题★)★"""
    errors = []
    for rel in (SRC_GATE_REL, RENAME_LIST_REL, GATE_CHECK_REL, BOARD_REL) + TABLE_RELS:
        if not os.path.isfile(os.path.join(root, rel)):
            errors.append("★输入问题 (★不是判据问题★): `%s` 不存在 ⇒ fail-closed 判红" % rel)
    return {"ok": not errors, "errors": errors}


def judge_T6(root, before, src_path):
    """★T6 · 零挂链 + 零写板/零落表 + 源闸 md5 前后逐字相同 ★"""
    errors = []
    me = os.path.basename(__file__)
    gc = ""
    try:
        gc = read_text(os.path.join(root, GATE_CHECK_REL))
    except InputError:
        errors.append("★`%s` 读不到 ⇒ fail-closed 判红" % GATE_CHECK_REL)
    if gc and me in gc:
        errors.append("★★零挂链自证失败: `%s` 出现在 `%s` 里 ⇒ 本闸被挂链了 ⇒ 判红" % (me, GATE_CHECK_REL))
    # ★零外发 (AST 扫 import·不用 grep)★
    try:
        src = open(os.path.abspath(__file__), "r", encoding="utf-8", errors="replace").read()
        tree = ast.parse(src)
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for al in node.names:
                    mods.add(al.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    mods.add(node.module.split(".")[0])
        for m in sorted(mods):
            if m in FORBIDDEN_IMPORTS:
                errors.append("★零外发自证失败: 本闸 import 了 `%s` ⇒ 判红" % m)
    except SyntaxError:
        errors.append("★本闸源码解析失败 ⇒ fail-closed 判红")
    # ★前后指纹逐字相同★
    after = collect_fingerprints(root)
    for key in sorted(before):
        if before[key] != after.get(key):
            errors.append("★★零扰动失败: `%s` 前后指纹不同: %s ⇒ %s ⇒ 判红"
                          % (key, before[key], after.get(key)))
    if after.get(SRC_GATE_REL, {}).get("md5") != SRC_GATE_MD5_EXPECTED:
        errors.append("★★源闸 `%s` 的 md5 = %s ≠ 本闸登记的 %s ⇒ 源闸判据被改过 ⇒ 本闸读数口径可能已变 ⇒ 判红"
                      % (SRC_GATE_REL, after.get(SRC_GATE_REL, {}).get("md5"), SRC_GATE_MD5_EXPECTED))
    return {"ok": not errors, "errors": errors, "before": before, "after": after}


def collect_fingerprints(root):
    out = {}
    out[BOARD_REL] = stat_of(os.path.join(root, BOARD_REL))
    for rel in TABLE_RELS:
        out[rel] = {"md5": md5_of(os.path.join(root, rel))}
    out[SRC_GATE_REL] = {"md5": md5_of(os.path.join(root, SRC_GATE_REL))}
    return out


# ===================================================================== 主流程
def analyze(root: str):
    root = os.path.abspath(root)
    before = collect_fingerprints(root)
    results = {}
    fatal = None
    try:
        mod = load_source_module(root)
        src_text = read_text(os.path.join(root, SRC_GATE_REL))
        stdout, stderr, rc = run_freeze(root)
        if rc != 0:
            raise InputError("★重建子进程 rc=%d (★是输入问题不是判据问题★): %s" % (rc, stderr.strip()[:300]))
        fresh_tokens, fresh_self_n = parse_freeze(stdout)
        renames = load_rename_list(root)
        idx = build_index(mod, root)
        src_registry = list(mod.DESIGNATOR_REGISTRY)

        results["T1"] = judge_T1(src_registry, fresh_tokens, fresh_self_n)
        results["T2"] = judge_T2(src_registry, renames, idx)
        results["T3"] = judge_T3(mod, idx, src_registry, renames)
        results["T4"] = judge_T4(root, src_text, mod, fresh_tokens, fresh_self_n)
        results["T5"] = judge_T5(root)
        results["T6"] = judge_T6(root, before, os.path.join(root, SRC_GATE_REL))

        results["_facts"] = {
            "root": root,
            "src_registry_count": len(src_registry),
            "fresh_registry_count": len(fresh_tokens),
            "fresh_self_reported": fresh_self_n,
            "sw_md_count": idx["n_docs"],
            "doc_token_universe": len(idx["occ"]),
            "rename_total": len(renames),
            "rename_in_src_registry": len([1 for o, _n in renames if o in set(src_registry)]),
            "rename_referenced": len([1 for o, _n in renames if o in idx["occ"]]),
            "live_refs": len(idx["live_refs"]),
            "net_names": len(idx["net_names"]),
        }
        # ★全量分布 (当天那道闸会报什么)★
        results["_facts"]["full_today"] = _dist(full_gate_distribution(
            mod, idx, src_registry, [], False))
        results["_facts"]["full_P1"] = _dist(full_gate_distribution(
            mod, idx, src_registry, [o for o, _n in renames], False))
        results["_facts"]["full_P2"] = _dist(full_gate_distribution(
            mod, idx, src_registry, [o for o, _n in renames], True))
        idx0 = dict(idx)
        idx0["registry"] = set()
        fresh_set = set(fresh_tokens)
        results["_facts"]["full_P2_rebuilt"] = _dist(full_gate_distribution(
            mod, idx0, fresh_set, [o for o, _n in renames], True))
        results["_facts"]["full_P1_rebuilt"] = _dist(full_gate_distribution(
            mod, idx0, fresh_set, [o for o, _n in renames], False))
    except InputError as exc:
        fatal = str(exc)
    except Exception as exc:  # ★fail-closed: 任何没预料到的异常 ⇒ 判红★ #
        fatal = "★未预料异常 (★是输入问题不是判据问题★): %s: %s" % (type(exc).__name__, exc)

    ok = fatal is None and all(results[k]["ok"] for k in ("T1", "T2", "T3", "T4", "T5", "T6"))
    return {"ok": ok, "fatal": fatal, "results": results, "root": root}


def _dist(mapping):
    out = {}
    for v in mapping.values():
        out[v] = out.get(v, 0) + 1
    return dict(sorted(out.items()))


def format_report(res, verbose=True):
    lines = []
    W = 92
    lines.append("=" * W)
    lines.append("ISS-419 · SW 侧「改名漂移检测面覆盖度闸」 · check_sw_rename_detect_coverage.py")
    lines.append("=" * W)
    facts = res["results"].get("_facts")
    if facts:
        lines.append("项目根        : %s" % facts["root"])
        lines.append("SW/*.md       : %d 份 · ★token 宇宙 %d 个·live 位号 %d 个·网名索引 %d 个★"
                     % (facts["sw_md_count"], facts["doc_token_universe"],
                        facts["live_refs"], facts["net_names"]))
        lines.append("冻结表        : ★源文件 %d 条★ · ★现跑 --freeze-registry %d 条★ (★stdout 自报 %s★)"
                     % (facts["src_registry_count"], facts["fresh_registry_count"],
                        facts["fresh_self_reported"]))
        lines.append("待改名        : ★%d 条★ (★其中 %d 条在源文件冻结表里·%d 条被 SW 文档引用★)"
                     % (facts["rename_total"], facts["rename_in_src_registry"], facts["rename_referenced"]))
        lines.append("")
        lines.append("【★那道闸当天会报什么 (★全量 token 宇宙口径·实测★)★】")
        for k, label in (("full_today", "今天 (盘面未改名·源表现状)"),
                         ("full_P1", "P1 板改名·网表未改名·源表现状"),
                         ("full_P2", "P2 板+网表都改名·源表现状 = ★真·S1 那天★"),
                         ("full_P1_rebuilt", "P1 + 重建后的表"),
                         ("full_P2_rebuilt", "P2 + 重建后的表")):
            lines.append("   %-44s %s" % (label, json.dumps(facts.get(k, {}), ensure_ascii=False)))
        lines.append("")
    if res["fatal"]:
        lines.append("【★★fail-closed★★】")
        lines.append("   %s" % res["fatal"])
        lines.append("   ★是输入问题不是判据问题★")
        lines.append("")
    titles = {
        "T1": "T1 冻结表新鲜度 (★源文件表 == 现跑重建表★)",
        "T2": "T2 改名清单覆盖度 (★逐个 ref 查冻结表★)",
        "T3": "T3 C2 桶可判性实跑 (★用闸自己的 classify()★)",
        "T4": "T4 覆盖闸自证 (★不许自己漏自己★)",
        "T5": "T5 fail-closed (★是输入问题不是判据问题★)",
        "T6": "T6 零挂链 + 零写板/零落表 + 源闸 md5 前后逐字相同",
    }
    for key in ("T1", "T2", "T3", "T4", "T5", "T6"):
        r = res["results"].get(key)
        if r is None:
            continue
        lines.append("─" * W)
        lines.append("%s  ⇒ %s" % (titles[key], "✔ 绿" if r["ok"] else "✘ 红"))
        for e in r["errors"]:
            for chunk in _wrap(e, W - 5):
                lines.append("   " + chunk)
        for n in r.get("notes", []):
            for chunk in _wrap(n, W - 5):
                lines.append("   " + chunk)
        lines.append("")
    lines.append("=" * W)
    lines.append("【判决】 %s (rc=%d)" % ("✔ 绿" if res["ok"] else "✘ 红", 0 if res["ok"] else 1))
    lines.append("   ★rc=1 = 现状真缺口 (★设计意图: 今天就该红·红的是现状不是判据★)")
    lines.append("=" * W)
    return "\n".join(lines)


def _wrap(text, width):
    out = []
    cur = ""
    for ch in text:
        cur += ch
        if len(cur) >= width:
            out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return out


# ===================================================================== 反向用例自检
def selftest() -> int:
    print("=" * 92)
    print("ISS-419 · 反向用例自检 (★每条必须自证: 红的集合 == 预期那几条★)")
    print("=" * 92)
    cases = []

    base = analyze(DEFAULT_ROOT)
    facts = base["results"].get("_facts") or {}
    red_now = sorted(k for k in ("T1", "T2", "T3", "T4", "T5", "T6")
                     if not base["results"].get(k, {}).get("ok", False))
    print("  (取证: 真盘裸跑 ⇒ 红的是 %s)" % (", ".join(red_now) if red_now else "(无)"))

    def c_pos(w):
        return "★正向★ 真盘 ⇒ T1/T2/T3 红 (★现状真缺口: 冻结表过期 + 改名清单有缺口 + 改名后落不进 FAIL 桶★)"

    cases.append((c_pos, "T1,T2,T3", "positive"))

    # ---- ① 反向用例: 「条数对得上但少了一条真位号」的假表 ⇒ T1 必红 ----
    def c1(w):
        """★造一份【条数与重建表相同·但内容不同】的假表 ⇒ T1 必红★"""
        mod = load_source_module(DEFAULT_ROOT)
        fresh = set(w["fresh_tokens"])
        fake = sorted(fresh)                      # ★同样多★
        fake[0] = "ISS419_FAKE_NOT_A_REAL_REF"    # ★但换掉一条真位号★
        r = judge_T1(fake, w["fresh_tokens"], w["fresh_self_n"])
        w["judge_T1_result"] = r
        return ("★造一份【条数与重建表相同(%d 条)·但内容不同】的假表 ⇒ T1 必红★"
                % len(fake))

    cases.append((c1, "T1", "negative"))

    # ---- ② 反向用例: 源表补齐到重建表 ⇒ T1 绿 (证明 T1 的红来自「表 != 现跑结果」) ----
    def c2(w):
        r = judge_T1(sorted(set(w["fresh_tokens"])), w["fresh_tokens"], w["fresh_self_n"])
        w["judge_T1_result"] = r
        return "把源表换成【现跑重建表】⇒ T1 应当【转绿】(★证明 T1 的红来自表与现跑结果不一致★)"

    cases.append((c2, "", "negative"))

    # ---- ③ 反向用例: 冻结表加一条假 token ⇒ T2 必红 (缺口 +1) ----
    def c3(w):
        mod = load_source_module(DEFAULT_ROOT)
        idx = build_index(mod, DEFAULT_ROOT)
        renames = load_rename_list(DEFAULT_ROOT)
        # ★把源表【删掉一条真正被引用且待改名的 ref】⇒ 缺口应当变大 ⇒ T2 必红★
        reg = list(mod.DESIGNATOR_REGISTRY)
        victim = None
        for old, _new in renames:
            if old in idx["occ"] and old in set(reg):
                victim = old
                break
        reg = [t for t in reg if t != victim]
        r = judge_T2(reg, renames, idx)
        w["judge_T2_result"] = r
        w["victim"] = victim
        return ("把源表里的 `%s` (★真·被引用且待改名★) 删掉 ⇒ T2 缺口应当 +1 ⇒ T2 必红" % victim)

    cases.append((c3, "T2", "negative"))

    # ---- ④ 反向用例: 源表补齐到重建表 ⇒ T2 缺口应当变 0 ⇒ T2 转绿 ----
    def c4(w):
        mod = load_source_module(DEFAULT_ROOT)
        idx = build_index(mod, DEFAULT_ROOT)
        renames = load_rename_list(DEFAULT_ROOT)
        r = judge_T2(sorted(set(w["fresh_tokens"])), renames, idx)
        w["judge_T2_result"] = r
        return "把源表换成【现跑重建表】⇒ T2 缺口应当【转绿】(★证明 T2 的红来自「不在冻结表」而不是别的★)"

    cases.append((c4, "", "negative"))

    # ---- ⑤ 反向用例: T3 的「落不进 FAIL_CLASSES」清单随源表变化 ⇒ T3 真在读源表 ----
    def c5(w):
        mod = load_source_module(DEFAULT_ROOT)
        idx = build_index(mod, DEFAULT_ROOT)
        renames = load_rename_list(DEFAULT_ROOT)
        r_now = judge_T3(mod, idx, list(mod.DESIGNATOR_REGISTRY), renames)
        r_new = judge_T3(mod, idx, sorted(set(w["fresh_tokens"])), renames)
        w["judge_T3_now"] = r_now
        w["judge_T3_new"] = r_new
        p1_now = len(r_now["scenarios"]["P1"]["outside_fail"])
        p1_new = len(r_new["scenarios"]["P1"]["outside_fail"])
        return ("把源表换成【现跑重建表】⇒ T3 的 P1 落空数应当从 %d 降到 %d ⇒ 证明 T3 真在读源表"
                % (p1_now, p1_new))

    cases.append((c5, "", "negative"))

    # ---- ⑥ 反向用例: 源闸 md5 被改 ⇒ T6 必红 ----
    def c6(w):
        fake_before = dict(w["fingerprints"])
        fake_before[SRC_GATE_REL] = {"md5": "0" * 32}
        r = judge_T6(DEFAULT_ROOT, fake_before, os.path.join(DEFAULT_ROOT, SRC_GATE_REL))
        w["judge_T6_result"] = r
        return "把「开工前指纹」里的源闸 md5 改成假值 ⇒ T6 (前后逐字相同) 应当红"

    cases.append((c6, "T6", "negative"))

    # ---- ⑦ 反向用例: 板 md5 变了 ⇒ T6 必红 (零写板自证) ----
    def c7(w):
        fake_before = dict(w["fingerprints"])
        fake_before[BOARD_REL] = dict(fake_before[BOARD_REL])
        fake_before[BOARD_REL]["md5"] = "0" * 32
        r = judge_T6(DEFAULT_ROOT, fake_before, os.path.join(DEFAULT_ROOT, SRC_GATE_REL))
        w["judge_T6_result"] = r
        return "把「开工前指纹」里的板 md5 改成假值 ⇒ T6 (零写板) 应当红"

    cases.append((c7, "T6", "negative"))

    # ---- ⑧ 反向用例: 源表多一条盘面已没有的陈旧项 ⇒ T1 必红 ----
    def c8(w):
        reg = sorted(set(w["fresh_tokens"])) + ["ISS419_STALE_ENTRY"]
        r = judge_T1(reg, w["fresh_tokens"], w["fresh_self_n"])
        w["judge_T1_result"] = r
        return "给源表加一条【盘面已没有】的陈旧项 ⇒ T1 必红 (★证明 T1 是集合比较不是只比条数★)"

    cases.append((c8, "T1", "negative"))

    # ---- ⑨ 反向用例: 改名清单读不到 ⇒ T5 必红 (fail-closed) ----
    def c9(w):
        fake_root = os.path.join(DEFAULT_ROOT, "tmp", "iss419", "no_such_root_for_selftest")
        r = judge_T5(fake_root)
        w["judge_T5_result"] = r
        return ("★把输入根指向一个不存在的目录 (★改名清单/源闸/板/三表全都读不到★) ⇒ "
                "T5/fail-closed 必红 (★是输入问题不是判据问题★)")

    cases.append((c9, "T5", "negative"))

    # ---- ⑩ 反向用例: 零挂链自证 ----
    def c10(w):
        r = judge_T6(DEFAULT_ROOT, w["fingerprints"], os.path.join(DEFAULT_ROOT, SRC_GATE_REL))
        w["judge_T6_result"] = r
        return "真盘 ⇒ T6 的零挂链 + 零外发 + 前后指纹应当全绿"

    cases.append((c10, "", "positive"))

    # =================================================================
    npass = 0
    for i, (fn, expect_red, kind) in enumerate(cases, 1):
        w = {"fresh_tokens": None, "fresh_self_n": None, "fingerprints": collect_fingerprints(DEFAULT_ROOT)}
        mod = load_source_module(DEFAULT_ROOT)
        stdout, _stderr, rc = run_freeze(DEFAULT_ROOT)
        w["fresh_tokens"], w["fresh_self_n"] = parse_freeze(stdout)
        desc = fn(w)
        # ★每条用例自证: 红的集合 == 预期那几条★★
        got_red = _case_red(i, w, base)
        want_red = set(x for x in expect_red.split(",") if x)
        ok = (got_red == want_red)
        print("  [%s] 用例 %2d · %s" % ("PASS" if ok else "FAIL", i, desc))
        print("         ★红的集合 = %s · 预期 = %s ⇒ %s"
              % (sorted(got_red) if got_red else "(绿)", sorted(want_red) if want_red else "(绿)",
                 "一致" if ok else "★不一致★"))
        if ok:
            npass += 1
    print("")
    print("反向用例: %d/%d 通过 (★每条都自证「红的集合 == 预期那几条」★)" % (npass, len(cases)))
    if npass == len(cases):
        print("ALL TESTS PASS")
        return 0
    print("★有用例没过 ⇒ 判据可能没被真读★")
    return 1


def _case_red(idx, w, base):
    """★每条反向用例单独算它自己的「红集合」★ (★序号与 cases 列表一一对应·不许错位★)★"""
    # 用例 1: 正向 ⇒ 真盘裸跑的红集合
    if idx == 1:
        return set(k for k in ("T1", "T2", "T3", "T4", "T5", "T6")
                   if not base["results"].get(k, {}).get("ok", False))
    # 用例 2: 假表(条数同·内容不同) ⇒ T1 红
    if idx == 2:
        return set() if w["judge_T1_result"]["ok"] else {"T1"}
    # 用例 3: 源表换成重建表 ⇒ T1 绿
    if idx == 3:
        return set() if w["judge_T1_result"]["ok"] else {"T1"}
    # 用例 4: 源表删掉一条真·被引用且待改名的 ref ⇒ T2 红
    if idx == 4:
        return set() if w["judge_T2_result"]["ok"] else {"T2"}
    # 用例 5: 源表换成重建表 ⇒ T2 缺口归零 ⇒ T2 绿
    if idx == 5:
        return set() if w["judge_T2_result"]["ok"] else {"T2"}
    # 用例 6: 源表换成重建表 ⇒ T3 的 P1 落空数应当下降 ⇒ 证明 T3 真在读源表
    if idx == 6:
        now = w["judge_T3_now"]["scenarios"]["P1"]["outside_fail"]
        new = w["judge_T3_new"]["scenarios"]["P1"]["outside_fail"]
        return set() if len(new) < len(now) else {"T3"}
    # 用例 7: 源闸 md5 被改 ⇒ T6 红
    if idx == 7:
        return set() if w["judge_T6_result"]["ok"] else {"T6"}
    # 用例 8: 板 md5 被改 ⇒ T6 红
    if idx == 8:
        return set() if w["judge_T6_result"]["ok"] else {"T6"}
    # 用例 9: 源表多一条陈旧项 ⇒ T1 红 (证明 T1 是集合比较不是只比条数)
    if idx == 9:
        return set() if w["judge_T1_result"]["ok"] else {"T1"}
    # 用例 10: 改名清单读不到 ⇒ T5 红
    if idx == 10:
        return set() if w["judge_T5_result"]["ok"] else {"T5"}
    # 用例 11: 真盘 ⇒ T6 应当全绿
    if idx == 11:
        return set() if w["judge_T6_result"]["ok"] else {"T6"}
    return set()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=DEFAULT_ROOT, help="项目根 (默认: 脚本上两级)")
    ap.add_argument("--selftest", action="store_true", help="反向用例自检")
    ap.add_argument("--json", action="store_true", help="机读输出")
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()

    res = analyze(args.root)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    else:
        print(format_report(res))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
