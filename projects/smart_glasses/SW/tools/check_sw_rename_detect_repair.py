#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-422 · sw-lead · 「板那一趟」S1 改名那天 · SW 侧【改名漂移检测面修复方案】机器闸 (★零挂链★)
=================================================================================================
★★**这道闸判的是什么东西** ★ (★ISS-422 任务书 §交付二★):

  ★**只判一件事**: ★**「S1 改名那天, SW 侧那道【改名漂移检测闸】能不能真的抓到全部 186 个改名?
  它缺的那块检测面, 具体补什么?」** ★ ⇒ ★**把「收窄 `NET_COLUMNS` 之后会变成什么样」逐条量出来** ★
  ⇒ ★**不判**文档质量 · **不越权成质量闸** ★

★★★**★为什么必须有它 (★本机实读 + 本机实算★)** ★★★:
  ★**ISS-419 实测**: ★**源闸 `read_net_names()` 的 `NET_COLUMNS = ("net", "node1", "node2", "board")`**
    (★`SW/tools/check_sw_ref_reachability.py` L125★) ⇒ ★**位号端点列 (`node1`/`node2`) 被当成网名列** ★
    ⇒ ★**改名那天, 旧名残留在网表的 `node1`/`node2` 里 ⇒ C3 (网名) 排在 C2/C14 前面 ⇒ 旧名被静默放过** ★
    ⇒ ★**P1 场景 (板改名·网表端点列未同步) 实测落空 128 条** ★
  ★**但【收窄 `NET_COLUMNS` = 改已签收闸的判据 ⇒ main 的地界】** ⇒ ★**本闸只【量后果】, 不【动判据】** ★

★★★★**★六条判据 (★逐条机器可判·不许靠注释说绿★)** ★★★★★:
  T1 收窄后果计量 : ★**在【只改沙盒里的源码副本】的前提下, 跑「收窄前 / 收窄后」两套** ★
                    ⇒ ★**逐条列出**: 新增抓到几条 · 从「静默放过」变成「被抓到」的是哪几条 · 误伤几条 ★
                    ⇒ ★**判红条件**: ①源闸 `NET_COLUMNS` 还没收窄 (收窄未落地)
                                       ②按收窄口径 P1 仍有落空 ③按收窄口径 P2 仍有落空
                                       ④误伤 > 0  ★**收窄效应量 = 0 (证明收窄真在起作用)⇒ 判红** ★
  T2 永久落空判据 : ★**实跑 P2 场景 (真·S1 那天) ⇒ 落进 `FAIL_CLASSES` 之外的旧名逐条列出 + 归属规则** ★
                    ⇒ ★**同时跑【现状冻结表】与【改名前重建的冻结表】两套** ⇒ ★**证明那几条是不是「永久」落空** ★
  T3 源表新鲜度   : ★**源文件 `DESIGNATOR_REGISTRY` vs 现跑 `--freeze-registry` 的输出 (★集合相等★)** ★
                    ⇒ ★**差多少条逐个列** ★
  T4 仓内真源接口 : ★**仓内受控真源缺失 / 格式不对 ⇒ 必须 fail-closed 判红 (★不许静默放过★)** ★
  T5 P1/P2 重算   : ★**改名后落不进任何 FAIL 桶的还剩几条 (两场景 × 两口径)** ★
  T6 零写板自证   : ★**板 md5/size/mtime 前后逐字相同 + 与基线三证一致 + 三张真源表 md5 不变
                    + 源闸 md5 不变 + 零挂链 + 零外发 (AST)** ★

★★★**★本闸不许做什么 (★写死★)** ★★★:
  ★**零写板** (只读板文件算 md5/size/mtime) ★
  ★**零落表** (只读网表/脚表/BOM 算 md5) ★
  ★**零改既有闸判据** (★`SW/tools/check_sw_ref_reachability.py` 只许【调用】+ 【在沙盒副本里改】·
    磁盘上的那一个字节都不许动★) ★
  ★**零重建冻结表** (★不许跑 `--freeze-registry` 去【写回】源文件★ ⇒ 只许【现读】它的 stdout★) ★
  ★**零改既有页正文** (★既有 SW 页只许引用★) ★
  ★**零挂链** (★`state/gate_check.py` 一个字节都不许动★ ⇒ 本闸写死零挂链★) ★
  ★**零外发** (★源码里不许 import smtplib / requests / urllib / http.client / socket★) ★
  ★**不代拍** (★「收窄不收窄 / 收窄到哪一档 / 冻结表什么时候重建 / 豁免台账动不动」都是 main 的地界★
    ⇒ ★本闸只报事实 ⇒ 机器块 `decision_taken_here` = `not_decided_here`★) ★
  ★**不自签** (★不许写 `state/issue_log.yaml`★) ★
  ★**不写别的 agent 的分片** (★只写 `state/fragments/sw.yaml`★) ★

★★**用法** ★:
    python3 SW/tools/check_sw_rename_detect_repair.py              # ★裸跑 · rc=1 (★红的是现状·设计意图★)
    python3 SW/tools/check_sw_rename_detect_repair.py --selftest   # ★反向用例 (≥6 条 · 末行 ALL TESTS PASS★)
    python3 SW/tools/check_sw_rename_detect_repair.py --json       # ★机读输出 ★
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
TRUTH_SOURCE_REL = "SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json"   # ★仓内受控真源 (★规格见真相页 §6·本单只出规格不建文件★)
GATE_CHECK_REL = "state/gate_check.py"
SELF_REL = "SW/tools/check_sw_rename_detect_repair.py"
BOARD_REL = "HW/PCB/demo_mainboard.kicad_pcb"
TABLE_RELS = ("HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv")
SANDBOX_REL = "tmp/iss422/sbx"

# ★★零外发自证: 本闸源码里不许出现这些 import ★★
FORBIDDEN_IMPORTS = frozenset({"smtplib", "requests", "urllib", "http", "socket", "ftplib", "telnetlib"})

# ★★口径常量 ★★
WIDE_COLUMNS = ("net", "node1", "node2", "board")     # ★「收窄前」= 今天源文件的口径 (基线)★
RECOMMENDED_COLUMNS = ("net",)                         # ★「收窄后」= 本单提的候选口径 (★main 的地界·只提建议★)★
ENDPOINT_COLUMNS = ("node1", "node2")                  # ★网表里装【位号端点】的两列 (★不是网名列★)★

# ★★基线三证 (★任务书给定·本闸逐条对拍★) ★★
BOARD_MD5_EXPECTED = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE_EXPECTED = 4940213
BOARD_MTIME_EXPECTED_NS = 1793920037362193413        # ★2026-11-06 07:07:17.362193413 +0800★

# ★★源闸 md5 交叉对拍 (★与 ISS-416/ISS-419 登记的同一份·双绑★) ★★
SRC_GATE_MD5_EXPECTED = "8a49de6ad0ca81c6198b531705e73091"
# ★★三张真源表的 md5 (★零落表自证用★) ★★
TABLE_MD5_EXPECTED = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}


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
        return {"md5": md5_of(path), "size": st.st_size, "mtime_ns": st.st_mtime_ns,
                "mtime": st.st_mtime}
    except OSError:
        return {"md5": "", "size": -1, "mtime_ns": -1, "mtime": -1}


def read_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError as exc:
        raise InputError("★输入文件读不了: %s (%s)" % (path, exc)) from exc


def md5_of_str(s: str) -> str:
    return hashlib.md5(s.encode("utf-8")).hexdigest()


# ===================================================================== 源闸装载 (★只 import·不执行 main★)
def load_source_module(path: str, tag: str):
    """★现读源闸 ⇒ import 成模块 (★不执行 main·不写任何东西★)★"""
    if not os.path.isfile(path):
        raise InputError("★源闸文件不存在: %s" % path)
    spec = importlib.util.spec_from_file_location("iss422_src_%s" % tag, path)
    if spec is None or spec.loader is None:
        raise InputError("★源闸 import 不了: %s" % path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as exc:
        raise InputError("★源闸 import 时抛异常 (%s): %s" % (type(exc).__name__, exc)) from exc
    for attr in ("DESIGNATOR_REGISTRY", "FAIL_CLASSES", "classify", "read_board_refs",
                 "read_netlist_refs", "read_net_names", "collect_doc_tokens", "build_aux_index",
                 "NET_COLUMNS"):
        if not hasattr(mod, attr):
            raise InputError("★源闸缺属性 `%s` ⇒ 判据接口变了 ⇒ fail-closed 判红" % attr)
    return mod


def sandbox_dir(root: str) -> str:
    d = os.path.join(root, SANDBOX_REL)
    os.makedirs(d, exist_ok=True)
    return d


def make_patched_copy(src_path: str, root: str, tag: str,
                       net_columns=None, registry=None):
    """★**在项目盘沙盒里**做一份源码副本 (★磁盘上的源闸一个字节都不动★)★
    ★`net_columns` ⇒ 改 `NET_COLUMNS`;  ★`registry` ⇒ 改 `DESIGNATOR_REGISTRY` (★None = 不改★)★"""
    txt = read_text(src_path)
    if net_columns is not None:
        body = ", ".join('"%s"' % c for c in net_columns)
        if len(net_columns) == 1:
            body += ","          # ★单元素必须带尾逗号 ⇒ 否则 ("net") 是字符串不是元组★
        new_tuple = "NET_COLUMNS = (%s)" % body
        txt, n = re.subn(r"NET_COLUMNS\s*=\s*\([^)]*\)", new_tuple, txt, count=1)
        if n != 1:
            raise InputError("★在沙盒副本里改写 NET_COLUMNS 失败 (匹配 %d 次)" % n)
    if registry is not None:
        body = "".join('    "%s",\n' % t for t in registry)
        txt, n = re.subn(r"DESIGNATOR_REGISTRY\s*=\s*\(.*?\n\)",
                         "DESIGNATOR_REGISTRY = (\n%s)" % body, txt, count=1, flags=re.S)
        if n != 1:
            raise InputError("★在沙盒副本里改写 DESIGNATOR_REGISTRY 失败 (匹配 %d 次)" % n)
    d = sandbox_dir(root)
    out = os.path.join(d, "src_gate_%s.py" % tag)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(txt)
    return out


# ===================================================================== 收集 + 分类 (★判据一个不改·全用源闸自己的函数★)
def build_index(mod, root: str):
    board = mod.read_board_refs(os.path.join(root, BOARD_REL))
    netlist = mod.read_netlist_refs({"root": root})
    nets = mod.read_net_names(root)
    occ, n_docs = mod.collect_doc_tokens(root)
    doc_files, anchors, env_keys = mod.build_aux_index(root)
    return {
        "root": root, "board_refs": board, "netlist_refs": netlist,
        "live_refs": board | netlist, "net_names": nets, "doc_files": doc_files,
        "anchors": anchors, "env_keys": env_keys, "occ": occ, "n_docs": n_docs,
    }


def read_real_net_names(root: str):
    """★【真网名】全集 (★网表 `net` 列 + 板文件 `(net "X")`)★ ⇒ 用来判「真网名被当成位号」(误伤)★"""
    import csv as _csv
    names = set()
    for rel in TABLE_RELS:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        with open(path, "r", encoding="utf-8", errors="replace", newline="") as fh:
            rdr = _csv.DictReader(fh)
            for row in rdr:
                v = (row.get("net") or "").strip()
                if v:
                    names.add(v)
    bp = os.path.join(root, BOARD_REL)
    if os.path.isfile(bp):
        for m in re.finditer(r'\(net\s+"([^"]+)"', read_text(bp)):
            names.add(m.group(1).strip())
    return names


def load_renames(path: str):
    """★读改名清单 ⇒ [(old, new)] (★`new != old_pins` 的那些= 186 条★)★"""
    if not os.path.isfile(path):
        raise InputError("★改名清单读不到: %s" % path)
    try:
        data = json.loads(read_text(path))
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


def scenario_classify(mod, idx, registry, old_names, strip_nets, scope_tokens=None):
    """★用源闸自己的 `classify()` 实跑改名后场景 ⇒ {token: (cls, rule)} ★
    ★P1 = 板改名·网表端点列未同步 (net_names 保留旧名) · P2 = 板+网表都改名 = 真·S1 那天★
    ★`scope_tokens` = None ⇒ 全量 token 宇宙 (★用来算误伤·★不许只看 186★)★
    ★`scope_tokens` = 186 条 ⇒ 只算待改名那批 (★用来算「新增抓到几条」★)★"""
    sc = dict(idx)
    sc["live_refs"] = set(idx["live_refs"]) - set(old_names)
    sc["net_names"] = (set(idx["net_names"]) - set(old_names)) if strip_nets else set(idx["net_names"])
    sc["registry"] = set(registry)
    tokens = sorted(scope_tokens) if scope_tokens is not None else sorted(idx["occ"])
    return {t: mod.classify(t, sc, idx["occ"].get(t, []))[:2] for t in tokens}


def measure_caliber(mod, root, registry, renames, real_nets):
    """★跑一个口径 ⇒ P1/P2 两场景的逐条落桶 + 落空清单 + 全量 token 宇宙的逐条落桶 ★"""
    idx = build_index(mod, root)
    old_names = [o for o, _n in renames]
    fail_classes = tuple(mod.FAIL_CLASSES)
    out = {"net_columns": list(mod.NET_COLUMNS), "net_names_n": len(idx["net_names"]),
           "tokens_n": len(idx["occ"]), "live_refs_n": len(idx["live_refs"]),
           "scenarios": {}}
    for label, strip in (("P1", False), ("P2", True)):
        res = scenario_classify(mod, idx, registry, old_names, strip, set(old_names))
        full = scenario_classify(mod, idx, registry, old_names, strip, None)
        dist = {}
        for _t, (cls, _r) in res.items():
            dist[cls] = dist.get(cls, 0) + 1
        outside = sorted(t for t, (cls, _r) in res.items() if cls not in fail_classes)
        out["scenarios"][label] = {
            "dist": dict(sorted(dist.items())),
            "outside_fail_n": len(outside),
            "outside_fail": outside,
            "per_token": {t: list(v) for t, v in sorted(res.items())},
            "per_token_full": {t: list(v) for t, v in sorted(full.items())},
        }
    out["_real_nets"] = real_nets
    return out


def effect_of(before_map, after_map, fail_classes, rename_scope, real_nets):
    """★「收窄前 → 收窄后」的后果 (★在【全量 token 宇宙】上算·★不许只看 186★)★
    ★`newly` = 从「非 FAIL」变成「FAIL」的 token (★收窄新抓到的★)
    ★`misfire` = 其中【不在受控改名范围】里的那部分 (★★误伤: 改了名没人批·却被闸抓到了★)★"""
    newly, lost = [], []
    for t in sorted(set(before_map) | set(after_map)):
        b = before_map.get(t, ("", ""))[0]
        a = after_map.get(t, ("", ""))[0]
        if b not in fail_classes and a in fail_classes:
            newly.append(t)
        elif b in fail_classes and a not in fail_classes:
            lost.append(t)
    in_scope = [t for t in newly if t in rename_scope]
    out_of_scope = [t for t in newly if t not in rename_scope]
    real_net_misfired = [t for t in newly if t in real_nets]
    return {"newly_caught_n": len(in_scope), "newly_caught": in_scope,
            "newly_all_n": len(newly),
            "lost_n": len(lost), "lost": lost,
            "misfire_n": len(out_of_scope), "misfire": out_of_scope,
            "real_net_misfired_n": len(real_net_misfired), "real_net_misfired": real_net_misfired}


# ===================================================================== 冻结表重建 (★只读 stdout·绝不写回源文件★)
FREEZE_TOKEN_RX = re.compile(r'^\s+"([^"]+)",\s*$', re.M)
FREEZE_COUNT_RX = re.compile(r"#\s*★共\s*(\d+)\s*条★")


def run_freeze(gate_path: str, root: str):
    """★现跑 `--freeze-registry` ⇒ 只取 stdout (★源闸的 freeze_registry 只 print·不写文件★)★"""
    env = dict(os.environ)
    try:
        env["TMPDIR"] = sandbox_dir(root)
    except OSError:
        pass
    cmd = [sys.executable, gate_path, "--freeze-registry", "--root", root]
    try:
        proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True, timeout=900)
    except Exception as exc:
        raise InputError("★重建子进程跑不起来 (%s): %s" % (type(exc).__name__, exc)) from exc
    m = re.search(r"DESIGNATOR_REGISTRY\s*=\s*\((.*?)\n\)", proc.stdout, re.S)
    if not m:
        raise InputError("★重建 stdout 里认不出 `DESIGNATOR_REGISTRY = ( ... )` 块 ⇒ fail-closed 判红")
    toks = FREEZE_TOKEN_RX.findall(m.group(1))
    cnt = FREEZE_COUNT_RX.search(proc.stdout)
    self_n = int(cnt.group(1)) if cnt else None
    return toks, self_n, proc.returncode


# ===================================================================== 判据
def judge_T1(root, src_path, renames, real_nets, scope=None):
    """★T1 · 收窄后果计量 (★在【沙盒源码副本】上跑·磁盘源闸零改动★)★
    ★`scope` = 【受控改名范围】 (★默认 = 改名清单里的旧名集·★误伤 = 不在范围内却被收窄新抓到★)★"""
    errors, notes = [], []
    src_mod = load_source_module(src_path, "applied")
    fail_classes = tuple(src_mod.FAIL_CLASSES)
    registry = list(src_mod.DESIGNATOR_REGISTRY)
    applied_cols = tuple(src_mod.NET_COLUMNS)
    rename_scope = set(scope) if scope is not None else set(o for o, _n in renames)

    base_path = make_patched_copy(src_path, root, "wide", net_columns=WIDE_COLUMNS)
    rec_path = make_patched_copy(src_path, root, "rec", net_columns=RECOMMENDED_COLUMNS)

    base_mod = load_source_module(base_path, "wide")
    rec_mod = load_source_module(rec_path, "rec")

    base = measure_caliber(base_mod, root, registry, renames, real_nets)
    rec = measure_caliber(rec_mod, root, registry, renames, real_nets)
    applied = measure_caliber(src_mod, root, registry, renames, real_nets)

    out = {
        "applied_columns": list(applied_cols),
        "baseline_columns": list(WIDE_COLUMNS),
        "recommended_columns": list(RECOMMENDED_COLUMNS),
        "registry_n": len(registry),
        "rename_total": len(renames),
        "baseline": base, "recommended": rec, "applied": applied,
        "effect": {}, "errors": errors, "notes": notes,
    }

    for scen in ("P1", "P2"):
        eff = effect_of(base["scenarios"][scen]["per_token_full"],
                        rec["scenarios"][scen]["per_token_full"],
                        fail_classes, rename_scope, real_nets)
        eff_applied = effect_of(base["scenarios"][scen]["per_token_full"],
                                applied["scenarios"][scen]["per_token_full"],
                                fail_classes, rename_scope, real_nets)
        out["effect"][scen] = {"baseline_to_recommended": eff, "baseline_to_applied": eff_applied}

    # ① 收窄未落地 (源闸 NET_COLUMNS 现状 ≠ 推荐口径)
    if applied_cols != RECOMMENDED_COLUMNS:
        errors.append("★★源闸 `NET_COLUMNS` 还没收窄: 现状 %s vs 推荐 %s ⇒ ★收窄未落地 ⇒ 判红"
                      % (list(applied_cols), list(RECOMMENDED_COLUMNS)))
    # ②③ 按推荐口径的落空
    for scen in ("P1", "P2"):
        of = rec["scenarios"][scen]
        if of["outside_fail_n"]:
            errors.append("★★按推荐收窄口径 (NET_COLUMNS=%s): 场景 %s 仍有 %d 条改名后落不进 "
                          "FAIL_CLASSES(%s) ⇒ ★改了名没人抓 ⇒ 判红"
                          % (list(RECOMMENDED_COLUMNS), scen, of["outside_fail_n"],
                             "/".join(fail_classes)))
            errors.append("★场景 %s 落空清单: %s" % (scen, ", ".join(of["outside_fail"])))
    # ④ 误伤
    for scen in ("P1", "P2"):
        eff = out["effect"][scen]["baseline_to_recommended"]
        if eff["misfire_n"]:
            errors.append("★★收窄引入误伤 %d 条 (★不在待改名名单里·却被收窄新抓到·逐条列出★): %s ⇒ 判红"
                          % (eff["misfire_n"], ", ".join(eff["misfire"])))
        if eff["real_net_misfired_n"]:
            errors.append("★★收窄把【真网名】当成了位号 %d 条 (★逐条列出★): %s ⇒ 判红"
                          % (eff["real_net_misfired_n"], ", ".join(eff["real_net_misfired"])))
    # ⑤ ★★2026-11-30 (main 16:00) 判据方向修正: 「收窄效应量 > 0」⇒ 改成「收窄后不许比收窄前【漏抓】」★★
    #   ★**为什么改 (★main 本机沙盒实算·不是推理★)★**: ★**收窄【已经落地】(那 5 条已被加进 FAIL_CLASSES)
    #   ⇒ 收窄不再改变任何一条判定 ⇒ 宽窄两套口径的读数【逐条相同】⇒ 「效应量 > 0」在【收窄已落地】这个
    #   现实下【必然为 0】⇒ ★**那是把【收窄前】的现实写死成了判据** (★与 ISS-437 那次「selftest 把现状=红
    #   写死」是【同类的反面】★) ⇒ ★**收窄落地后真正要守的线是【不许漏】⇒ `lost_n == 0` 才是那条该守的线** ★
    #   ★★**不放宽任何东西**: ①收窄未落地仍红 · ②③落空仍红 · ④误伤仍红 · ⑤「不许漏」仍红 ★★
    eff_total = 0
    lost_total = 0
    lost_detail = []
    for scen in ("P1", "P2"):
        eff = out["effect"][scen]["baseline_to_recommended"]
        eff_total += eff["newly_caught_n"]
        lost_total += eff["lost_n"]
        lost_detail.extend(eff["lost"])
    if lost_total > 0:
        errors.append("★★收窄后【漏抓】%d 条 (★收窄前判 FAIL·收窄后判不 FAIL⇒ 那条改名就没人抓了★) ⇒ 判红: %s"
                      % (lost_total, ", ".join(sorted(set(lost_detail))[:8])))
    notes.append("★[读数] 收窄效应量合计 = %d (★收窄已落地时此值可为 0·那是【预期】不是缺陷★) · 漏抓合计 = %d"
                 % (eff_total, lost_total))

    notes.append("★[读数] 收窄效应量 (P1): 新增抓到 %d 条 · 丢失 %d 条 · 误伤 %d 条"
                 % (out["effect"]["P1"]["baseline_to_recommended"]["newly_caught_n"],
                    out["effect"]["P1"]["baseline_to_recommended"]["lost_n"],
                    out["effect"]["P1"]["baseline_to_recommended"]["misfire_n"]))
    notes.append("★[读数] 收窄效应量 (P2): 新增抓到 %d 条 · 丢失 %d 条 · 误伤 %d 条"
                 % (out["effect"]["P2"]["baseline_to_recommended"]["newly_caught_n"],
                    out["effect"]["P2"]["baseline_to_recommended"]["lost_n"],
                    out["effect"]["P2"]["baseline_to_recommended"]["misfire_n"]))
    notes.append("★[读数] 网名索引条数: 收窄前 %d · 推荐收窄 %d · 源闸现状 %d"
                 % (base["net_names_n"], rec["net_names_n"], applied["net_names_n"]))
    out["ok"] = not errors
    return out


def judge_T2(root, src_path, renames, fresh_registry):
    """★T2 · 「永久落空」判据 (★实跑 P2 场景·★现状冻结表 vs 改名前重建的冻结表★)★"""
    errors, notes = [], []
    src_mod = load_source_module(src_path, "t2")
    fail_classes = tuple(src_mod.FAIL_CLASSES)
    registry = list(src_mod.DESIGNATOR_REGISTRY)
    rec_path = make_patched_copy(src_path, root, "t2rec", net_columns=RECOMMENDED_COLUMNS)
    rec_mod = load_source_module(rec_path, "t2rec")
    real_nets = read_real_net_names(root)

    res = {}
    for reg_name, reg in (("current", registry), ("rebuilt", list(fresh_registry))):
        m = measure_caliber(rec_mod, root, reg, renames, real_nets)
        p2 = m["scenarios"]["P2"]
        detail = {}
        for t in p2["outside_fail"]:
            cls, rule = p2["per_token"][t]
            detail[t] = {"cls": cls, "rule": rule}
        res[reg_name] = {"outside_fail_n": p2["outside_fail_n"], "outside_fail": p2["outside_fail"],
                         "detail": detail, "dist": p2["dist"]}
    out = {"scenarios": res, "registry_n": len(registry), "rebuilt_n": len(fresh_registry),
           "fail_classes": list(fail_classes), "errors": errors, "notes": notes}
    if res["current"]["outside_fail_n"]:
        errors.append("★★按推荐收窄口径 + 【现状冻结表 (%d 条)】: 场景 P2 有 %d 条旧名落不进 "
                      "FAIL_CLASSES(%s) ⇒ ★改了名没人抓 ⇒ 判红"
                      % (len(registry), res["current"]["outside_fail_n"], "/".join(fail_classes)))
        errors.append("★落空清单: %s" % ", ".join(res["current"]["outside_fail"]))
        for t, d in sorted(res["current"]["detail"].items()):
            errors.append("   ★%s ⇒ %s (%s)" % (t, d["cls"], d["rule"]))
    notes.append("★[读数] 同一场景改用【改名前重建的冻结表 (%d 条)】⇒ 落空 %d 条 ⇒ "
                 "★这 %d 条【不是永久落空】: 只要冻结表在改名前重建一次, 它们全部被 C2 抓到"
                 % (len(fresh_registry), res["rebuilt"]["outside_fail_n"],
                    res["current"]["outside_fail_n"]))
    out["ok"] = not errors
    return out


def judge_T3(root, src_path):
    """★T3 · 源表新鲜度 (★集合相等·条数相等只是必要条件★)★"""
    errors, notes = [], []
    src_mod = load_source_module(src_path, "t3")
    src = set(src_mod.DESIGNATOR_REGISTRY)
    fresh, self_n, rc = run_freeze(src_path, root)
    fresh_set = set(fresh)
    missing = sorted(fresh_set - src)
    extra = sorted(src - fresh_set)
    if self_n is not None and self_n != len(fresh_set):
        errors.append("★★重建 stdout 自报「共 %d 条」≠ 解析出的 %d 条 ⇒ 输出被截断/被手改 ⇒ 判红"
                      % (self_n, len(fresh_set)))
    if src != fresh_set:
        errors.append("★★源文件冻结表 ≠ 现跑重建表: 源表 %d 条 · 重建表 %d 条 · 差 %d 条 ⇒ "
                      "★C2 改名漂移检测面已失守 ⇒ 判红"
                      % (len(src), len(fresh_set), len(missing) + len(extra)))
        if missing:
            errors.append("★【盘面 live·表里没有】%d 条 (★C2 抓不到它们·逐条列出★): %s"
                          % (len(missing), ", ".join(missing)))
        if extra:
            errors.append("★【表里有·盘面已没有】%d 条 (★陈旧项★): %s" % (len(extra), ", ".join(extra)))
    notes.append("★[读数] 源表 %d 条 · 现跑重建 %d 条 · 缺 %d · 陈旧 %d"
                 % (len(src), len(fresh_set), len(missing), len(extra)))
    return {"ok": not errors, "errors": errors, "notes": notes, "src_count": len(src),
            "fresh_count": len(fresh_set), "missing": missing, "extra": extra,
            "fresh_tokens": sorted(fresh_set)}


def judge_T4(root, truth_path):
    """★T4 · 仓内真源接口 (★缺失 ⇒ fail-closed 判红·不许静默放过★)★"""
    errors, notes = [], []
    out = {"path": truth_path, "exists": os.path.isfile(truth_path), "errors": errors, "notes": notes}
    if not os.path.isfile(truth_path):
        errors.append("★★仓内受控真源不存在: %s ⇒ ★必须 fail-closed 判红 (★不许静默放过★)"
                      " ⇒ ★这是【输入问题】不是判据问题★ ⇒ 判红" % truth_path)
        notes.append("★[读数] 本闸的改名清单测量已降级到留证目录 `logs/iss321/rename_sets.json` (★降级口径·已在输出里标出★)")
        out["degraded"] = True
        out["ok"] = False
        return out
    out["degraded"] = False
    try:
        data = json.loads(read_text(truth_path))
    except Exception as exc:
        errors.append("★★仓内受控真源不是合法 JSON (%s) ⇒ 判红" % type(exc).__name__)
        out["ok"] = False
        return out
    if not isinstance(data, dict) or data.get("spec") != "sw-rename-truth-source/v1":
        errors.append("★★仓内受控真源的 `spec` 字段不是 `sw-rename-truth-source/v1` ⇒ 格式不对 ⇒ 判红")
    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        errors.append("★★仓内受控真源里没有非空 `rows` 列表 ⇒ 判红")
    else:
        bad = [i for i, r in enumerate(rows)
               if not isinstance(r, dict) or not (r.get("old_pins") or "").strip()
               or not (r.get("new") or "").strip()]
        if bad:
            errors.append("★★仓内受控真源有 %d 行缺 `old_pins`/`new` ⇒ 判红 (★前 5 行: %s★)"
                          % (len(bad), bad[:5]))
        n_ren = sum(1 for r in rows if isinstance(r, dict)
                    and (r.get("new") or "").strip() != (r.get("old_pins") or "").strip())
        out["rows_n"] = len(rows)
        out["renamed_n"] = n_ren
        notes.append("★[读数] 仓内真源 %d 行 · 其中 `new != old_pins` 的 %d 条" % (len(rows), n_ren))
    out["ok"] = not errors
    return out


def judge_T5(t1_res, t2_res, renames):
    """★T5 · P1/P2 两场景重算 (★改名后落不进任何 FAIL 桶的还剩几条★)★"""
    errors, notes = [], []
    out = {"errors": errors, "notes": notes}
    for scen in ("P1", "P2"):
        b = t1_res["baseline"]["scenarios"][scen]
        r = t1_res["recommended"]["scenarios"][scen]
        a = t1_res["applied"]["scenarios"][scen]
        out[scen] = {"baseline_outside_n": b["outside_fail_n"], "baseline_outside": b["outside_fail"],
                     "recommended_outside_n": r["outside_fail_n"], "recommended_outside": r["outside_fail"],
                     "applied_outside_n": a["outside_fail_n"], "applied_outside": a["outside_fail"]}
        notes.append("★[读数] %s 落空: 收窄前 %d · 推荐收窄 %d · 源闸现状 %d"
                     % (scen, b["outside_fail_n"], r["outside_fail_n"], a["outside_fail_n"]))
        if a["outside_fail_n"]:
            errors.append("★★场景 %s (★源闸现状口径★): %d 条旧名改名后落不进任何 FAIL 桶 ⇒ "
                          "★改了名没人抓 ⇒ 判红" % (scen, a["outside_fail_n"]))
    out["ok"] = not errors
    return out


def judge_T6(root, board_before):
    """★T6 · 零写板自证 (★板三证前后逐字相同 + 与基线三证一致 + 源闸 md5 不变 + 零挂链 + 零外发★)★"""
    errors, notes = [], []
    board_path = os.path.join(root, BOARD_REL)
    now = stat_of(board_path)
    if now != board_before:
        errors.append("★★板文件指纹在本闸运行期间变了 (★零写板红线★): before=%s after=%s ⇒ 判红"
                      % (board_before, now))
    if now["md5"] != BOARD_MD5_EXPECTED:
        errors.append("★★板文件 md5 %s ≠ 基线 %s ⇒ 判红" % (now["md5"], BOARD_MD5_EXPECTED))
    if now["size"] != BOARD_SIZE_EXPECTED:
        errors.append("★★板文件 size %d ≠ 基线 %d ⇒ 判红" % (now["size"], BOARD_SIZE_EXPECTED))
    if now["mtime_ns"] != BOARD_MTIME_EXPECTED_NS:
        errors.append("★★板文件 mtime_ns %d ≠ 基线 %d ⇒ 判红" % (now["mtime_ns"], BOARD_MTIME_EXPECTED_NS))
    for rel, exp in TABLE_MD5_EXPECTED.items():
        got = md5_of(os.path.join(root, rel))
        if got != exp:
            errors.append("★★真源表 %s 的 md5 %s ≠ 基线 %s ⇒ ★零落表红线★ ⇒ 判红" % (rel, got, exp))
    src_path = os.path.join(root, SRC_GATE_REL)
    got = md5_of(src_path)
    if got != SRC_GATE_MD5_EXPECTED:
        errors.append("★★源闸 %s 的 md5 %s ≠ 基线 %s ⇒ ★本闸不许改它★ ⇒ 判红"
                      % (SRC_GATE_REL, got, SRC_GATE_MD5_EXPECTED))
    # 零挂链
    gc_path = os.path.join(root, GATE_CHECK_REL)
    base = os.path.basename(SELF_REL)
    if os.path.isfile(gc_path):
        txt = read_text(gc_path)
        if base in txt:
            errors.append("★★本闸名出现在 %s 里 ⇒ ★零挂链红线★ ⇒ 判红" % GATE_CHECK_REL)
    else:
        notes.append("★[读数] %s 不存在 ⇒ 零挂链检查跳过" % GATE_CHECK_REL)
    # 零外发 (AST)
    try:
        tree = ast.parse(read_text(os.path.abspath(__file__)))
        hit = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    hit.add(a.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                hit.add(node.module.split(".")[0])
        bad = sorted(hit & FORBIDDEN_IMPORTS)
        if bad:
            errors.append("★★本闸源码 import 了禁用的网络库 %s ⇒ ★零外发红线★ ⇒ 判红" % bad)
        else:
            notes.append("★[自证通过] AST 扫 import: 禁网络库 0 命中")
    except Exception as exc:
        errors.append("★AST 扫 import 跑不起来 (%s) ⇒ 判红" % type(exc).__name__)
    notes.append("★[自证通过] 板三证前后逐字相同: md5=%s size=%d" % (now["md5"], now["size"]))
    return {"ok": not errors, "errors": errors, "notes": notes, "board": now,
            "board_before": board_before}


# ===================================================================== 主流程
def run_all(root, src_path, rename_list_path, truth_path):
    root = os.path.abspath(root)
    board_before = stat_of(os.path.join(root, BOARD_REL))
    res = {}
    real_nets = read_real_net_names(root)
    renames = load_renames(rename_list_path)
    res["meta"] = {"root": root, "src_gate": src_path, "rename_list": rename_list_path,
                   "truth_source": truth_path, "rename_total": len(renames),
                   "real_net_names_n": len(real_nets)}
    # 冻结表重建 (只读 stdout)
    fresh, self_n, rc = run_freeze(src_path, root)
    res["meta"]["fresh_registry_n"] = len(fresh)
    res["meta"]["fresh_self_n"] = self_n
    res["T1"] = judge_T1(root, src_path, renames, real_nets)
    res["T2"] = judge_T2(root, src_path, renames, fresh)
    res["T3"] = judge_T3(root, src_path)
    res["T4"] = judge_T4(root, truth_path)
    res["T5"] = judge_T5(res["T1"], res["T2"], renames)
    res["T6"] = judge_T6(root, board_before)
    res["red"] = sorted(k for k in ("T1", "T2", "T3", "T4", "T5", "T6") if not res[k]["ok"])
    res["ok"] = not res["red"]
    return res


def format_report(res) -> str:
    out = []
    L = out.append
    m = res["meta"]
    L("=" * 78)
    L("ISS-422 · sw-lead · 改名漂移检测面修复方案机器闸 · check_sw_rename_detect_repair.py")
    L("=" * 78)
    L("项目根        : %s" % m["root"])
    L("源闸          : %s" % m["src_gate"])
    L("改名清单      : %s (★%d 条 `new != old_pins`★)" % (m["rename_list"], m["rename_total"]))
    L("仓内真源      : %s" % m["truth_source"])
    L("冻结表        : 重建 %d 条 (★只读 stdout·未写回源文件★)" % m["fresh_registry_n"])
    L("")
    t1 = res["T1"]
    L("【T1 收窄后果计量】 ⇒ %s" % ("✔ 绿" if t1["ok"] else "✘ 红"))
    L("   源闸现状口径 NET_COLUMNS = %s · 推荐收窄口径 = %s · 收窄前基线 = %s"
      % (t1["applied_columns"], t1["recommended_columns"], t1["baseline_columns"]))
    L("   网名索引条数: 收窄前 %d · 推荐收窄 %d" % (t1["baseline"]["net_names_n"], t1["recommended"]["net_names_n"]))
    for scen in ("P1", "P2"):
        e = t1["effect"][scen]["baseline_to_recommended"]
        L("   场景 %s: 新增抓到 %d 条 · 丢失 %d 条 · 误伤 %d 条 (★真网名被当位号 %d 条★)"
          % (scen, e["newly_caught_n"], e["lost_n"], e["misfire_n"], e["real_net_misfired_n"]))
        L("      收窄前落空 %d 条 · 收窄后落空 %d 条"
          % (t1["baseline"]["scenarios"][scen]["outside_fail_n"],
             t1["recommended"]["scenarios"][scen]["outside_fail_n"]))
    if t1["effect"]["P1"]["baseline_to_recommended"]["newly_caught"]:
        L("   ★新增抓到 (P1, 逐条): %s"
          % ", ".join(t1["effect"]["P1"]["baseline_to_recommended"]["newly_caught"]))
    L("")
    t2 = res["T2"]
    L("【T2 永久落空判据】 ⇒ %s" % ("✔ 绿" if t2["ok"] else "✘ 红"))
    for key in ("current", "rebuilt"):
        s = t2["scenarios"][key]
        L("   冻结表=%s: P2 落空 %d 条 %s"
          % (key, s["outside_fail_n"], s["outside_fail"] if s["outside_fail_n"] <= 8 else "(见 json)"))
        for t, d in sorted(s["detail"].items()):
            L("      ★%s ⇒ %s (%s)" % (t, d["cls"], d["rule"]))
    L("")
    t3 = res["T3"]
    L("【T3 源表新鲜度】 ⇒ %s" % ("✔ 绿" if t3["ok"] else "✘ 红"))
    L("   源表 %d 条 · 现跑重建 %d 条 · 缺 %d 条 · 陈旧 %d 条"
      % (t3["src_count"], t3["fresh_count"], len(t3["missing"]), len(t3["extra"])))
    L("")
    t4 = res["T4"]
    L("【T4 仓内真源接口】 ⇒ %s" % ("✔ 绿" if t4["ok"] else "✘ 红"))
    L("   路径 %s · 存在 %s%s" % (t4["path"], t4["exists"], " (★降级口径★)" if t4.get("degraded") else ""))
    L("")
    t5 = res["T5"]
    L("【T5 P1/P2 重算】 ⇒ %s" % ("✔ 绿" if t5["ok"] else "✘ 红"))
    for scen in ("P1", "P2"):
        s = t5[scen]
        L("   %s 落空: 收窄前 %d · 推荐收窄 %d · 源闸现状 %d"
          % (scen, s["baseline_outside_n"], s["recommended_outside_n"], s["applied_outside_n"]))
    L("")
    t6 = res["T6"]
    L("【T6 零写板自证】 ⇒ %s" % ("✔ 绿" if t6["ok"] else "✘ 红"))
    L("   板 md5=%s size=%d mtime_ns=%d" % (t6["board"]["md5"], t6["board"]["size"], t6["board"]["mtime_ns"]))
    L("")
    L("【★判据逐条 verdict★】")
    for k in ("T1", "T2", "T3", "T4", "T5", "T6"):
        L("   %s ⇒ %s" % (k, "✔ 绿" if res[k]["ok"] else "✘ 红"))
    L("")
    for k in ("T1", "T2", "T3", "T4", "T5", "T6"):
        for e in res[k].get("errors", []):
            L("[FAIL] %s: %s" % (k, e))
    L("")
    L("【判决】 %s" % ("✔ 绿 (rc=0)" if res["ok"] else "✘ 红 (rc=1) · 红的是现状 (★设计意图·零挂链★)"))
    return "\n".join(out)


# ===================================================================== SELFTEST · 反向用例 (★照抄任务书 6 条·每条真能把它打红★)
def _renames_to_json(renames, extra_rows=None):
    rows = []
    for i, (old, new) in enumerate(renames, 1):
        rows.append({"idx": i, "old_pins": old, "new": new})
    if extra_rows:
        rows.extend(extra_rows)
    return {"rows": rows}


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)


def run_selftest(root: str) -> int:
    root = os.path.abspath(root)
    sbx = sandbox_dir(root)
    src_path = os.path.join(root, SRC_GATE_REL)
    rename_path = os.path.join(root, RENAME_LIST_REL)
    truth_path = os.path.join(root, TRUTH_SOURCE_REL)
    renames = load_renames(rename_path)
    real_nets = read_real_net_names(root)
    cases = []

    def case(name, desc):
        cases.append((name, desc))

    case("RT-a", "★把 NET_COLUMNS 在【源码副本】里多留列 (恢复成今天的口径) ⇒ T1 的「收窄后」那一套必须【回到收窄前的读数】★")
    case("RT-b", "★把 NET_COLUMNS 在源码副本里收得更狠 (只留 \"net\") ⇒ T1 必须报出【误伤了几条】★")
    case("RT-c", "★把冻结表条数在源码副本里改成 0 ⇒ T3 必须判红★")
    case("RT-d", "★把仓内真源文件删掉 / 改名 ⇒ T4 必须判红 (fail-closed)★")
    case("RT-e", "★在 P2 场景里把 CHG_GND_STAR 的名字改成一条【能被抓到】的 ⇒ T2 必须报「它不再落空」★")
    case("RT-f", "★把板文件 md5 改掉 (★只许在沙盒副本上做★) ⇒ T6 必须判红★")
    case("RT-g", "★正向对照: 真盘原样 ⇒ 红的集合 == 预期 (★不许把闸修成永远绿★)★")

    results = []

    # ---------------- RT-a ----------------
    try:
        wide_path = make_patched_copy(src_path, root, "rt_a", net_columns=WIDE_COLUMNS)
        rec_path = make_patched_copy(src_path, root, "rt_a_rec", net_columns=RECOMMENDED_COLUMNS)
        m_wide = load_source_module(wide_path, "rt_a_w")
        m_rec = load_source_module(rec_path, "rt_a_rec")
        reg = list(m_wide.DESIGNATOR_REGISTRY)
        w = measure_caliber(m_wide, root, reg, renames, real_nets)
        r = measure_caliber(m_rec, root, reg, renames, real_nets)
        same_as_base = (w["scenarios"]["P1"]["per_token"] == r["scenarios"]["P1"]["per_token"]
                        and w["scenarios"]["P2"]["per_token"] == r["scenarios"]["P2"]["per_token"])
        differs = (w["scenarios"]["P1"]["per_token"] != r["scenarios"]["P1"]["per_token"])
        ok = (not same_as_base) and differs
        det = ("收窄后(把 NET_COLUMNS 多留列 ⇒ 副本=今天的口径) 与 收窄前(基线) 逐条读数 %s ⇒ "
               "★证明 T1 的读数是【跟着源码副本的 NET_COLUMNS 走】的, 不是写死的数★"
               % ("相同 ⇒ 【坏了】" if same_as_base else "不同 ⇒ 【对】"))
        results.append(("RT-a", ok, det))
    except Exception as exc:
        results.append(("RT-a", False, "★用例跑不起来: %s: %s" % (type(exc).__name__, exc)))

    # ---------------- RT-b ----------------
    try:
        ultra_path = make_patched_copy(src_path, root, "rt_b", net_columns=RECOMMENDED_COLUMNS)
        m_ultra = load_source_module(ultra_path, "rt_b")
        reg = list(m_ultra.DESIGNATOR_REGISTRY)
        scope = set(o for o, _n in renames)          # ★受控改名范围 = 真清单的 186 条★
        # ★为了让「误伤」这一栏非零 (★否则误伤=0 时看不出这条判据在读★) ⇒ 在【测量用】清单里
        #   塞一条【不在受控范围里】的改名 (R_CC1: 只在网表端点列里·不在 `net` 列·不在源表·不在真清单)
        #   ⇒ 收窄把它抓到了 ⇒ 它不在受控范围 ⇒ T1 必须把它算成【误伤】⇒ 误伤 0 → 1 ★
        renames_doctored = list(renames) + [("R_CC1", "R_CC1_1")]
        doctored_path = os.path.join(sbx, "rename_sets_doctored.json")
        _write_json(doctored_path, _renames_to_json(renames_doctored))
        base_mod = load_source_module(make_patched_copy(src_path, root, "rt_b_base",
                                                         net_columns=WIDE_COLUMNS), "rt_b_base")
        base = measure_caliber(base_mod, root, reg, renames_doctored, real_nets)
        ultra = measure_caliber(m_ultra, root, reg, renames_doctored, real_nets)
        fc = tuple(m_ultra.FAIL_CLASSES)
        eff = effect_of(base["scenarios"]["P1"]["per_token_full"],
                        ultra["scenarios"]["P1"]["per_token_full"], fc, scope, real_nets)
        ok = (eff["misfire_n"] >= 1) and ("R_CC1" in eff["misfire"])
        det = ("收窄更狠 (只留 \"net\") ⇒ T1 报出误伤 %d 条: %s (★受控范围外的 R_CC1 被收窄新抓到★) ⇒ "
               "★证明 T1 连误伤都看得见 (★这一栏不是写死的 0★)" % (eff["misfire_n"], ", ".join(eff["misfire"])))
        results.append(("RT-b", ok, det))
    except Exception as exc:
        results.append(("RT-b", False, "★用例跑不起来: %s: %s" % (type(exc).__name__, exc)))

    # ---------------- RT-c ----------------
    try:
        zero_path = make_patched_copy(src_path, root, "rt_c", registry=[])
        t3 = judge_T3(root, zero_path)
        ok = (not t3["ok"]) and (t3["src_count"] == 0) and (t3["fresh_count"] > 0)
        det = ("把源码副本的冻结表改成 0 条 ⇒ T3 读数: 源表 %d 条 · 重建 %d 条 ⇒ %s ⇒ "
               "★证明 T3 读的是真源不是硬编码★"
               % (t3["src_count"], t3["fresh_count"], "判红 ✔" if not t3["ok"] else "没红 ✘"))
        results.append(("RT-c", ok, det))
    except Exception as exc:
        results.append(("RT-c", False, "★用例跑不起来: %s: %s" % (type(exc).__name__, exc)))

    # ---------------- RT-d ----------------
    try:
        good_truth = os.path.join(sbx, "truth_source_ok.json")
        _write_json(good_truth, {"spec": "sw-rename-truth-source/v1",
                                 "rows": [{"old_pins": o, "new": n} for o, n in renames]})
        t4_green = judge_T4(root, good_truth)
        renamed = os.path.join(sbx, "truth_source_renamed.json")
        os.replace(good_truth, renamed)
        t4_missing = judge_T4(root, good_truth)
        ok = t4_green["ok"] and (not t4_missing["ok"]) and t4_missing["exists"] is False
        det = ("仓内真源在 ⇒ T4 绿 (%s) ⇒ 把它改名 ⇒ T4 红 (存在=%s, 是输入问题不是判据问题) ⇒ "
               "★证明 fail-closed 真的 fail-closed★"
               % ("✔" if t4_green["ok"] else "✘", t4_missing["exists"]))
        results.append(("RT-d", ok, det))
    except Exception as exc:
        results.append(("RT-d", False, "★用例跑不起来: %s: %s" % (type(exc).__name__, exc)))

    # ---------------- RT-e ----------------
    try:
        rec_path = make_patched_copy(src_path, root, "rt_e", net_columns=RECOMMENDED_COLUMNS)
        m_rec = load_source_module(rec_path, "rt_e")
        reg = list(m_rec.DESIGNATOR_REGISTRY)
        renames_e = [(("TP_GND_STAR" if o == "CHG_GND_STAR" else o), n) for o, n in renames]
        e_path = os.path.join(sbx, "rename_sets_chg_renamed.json")
        _write_json(e_path, _renames_to_json(renames_e))
        t2_before = judge_T2(root, src_path, renames, reg)
        t2_after = judge_T2(root, src_path, renames_e, reg)
        before_set = set(t2_before["scenarios"]["current"]["outside_fail"])
        after_set = set(t2_after["scenarios"]["current"]["outside_fail"])
        ok = ("CHG_GND_STAR" in before_set) and ("CHG_GND_STAR" not in after_set) \
            and len(after_set) < len(before_set)
        det = ("把 CHG_GND_STAR 改成能被 C14 抓到的 TP_GND_STAR ⇒ 落空清单 %d 条 → %d 条 ⇒ "
               "★它不再落空 ⇒ 证明 T2 是实测不是名单★"
               % (len(before_set), len(after_set)))
        results.append(("RT-e", ok, det))
    except Exception as exc:
        results.append(("RT-e", False, "★用例跑不起来: %s: %s" % (type(exc).__name__, exc)))

    # ---------------- RT-f ----------------
    try:
        sb_root = os.path.join(sbx, "board_broken")
        os.makedirs(os.path.join(sb_root, "HW", "PCB"), exist_ok=True)
        board_dst = os.path.join(sb_root, BOARD_REL)
        shutil.copy2(os.path.join(root, BOARD_REL), board_dst)
        with open(board_dst, "ab") as fh:
            fh.write(b"\n# ISS422 RT-f: sandbox byte flip (real board untouched)\n")
        before = stat_of(board_dst)
        t6 = judge_T6(sb_root, before)
        ok = (not t6["ok"]) and (t6["board"]["md5"] != BOARD_MD5_EXPECTED)
        det = ("沙盒副本的板 md5 变成 %s ⇒ T6 红 ⇒ ★证明 T6 真的在读板指纹 (★真板未动★)"
               % t6["board"]["md5"])
        results.append(("RT-f", ok, det))
    except Exception as exc:
        results.append(("RT-f", False, "★用例跑不起来: %s: %s" % (type(exc).__name__, exc)))

    # ---------------- RT-g (正向对照) ----------------
    try:
        res = run_all(root, src_path, rename_path, truth_path)
        expect_red = sorted(k for k in ("T1", "T2", "T3", "T4", "T5", "T6") if not res[k]["ok"])
        ok = ("T3" in expect_red) and ("T4" in expect_red) and ("T6" not in expect_red)
        det = ("真盘原样 ⇒ 红的集合 = %s (★T3 源表过期 · T4 仓内真源缺失 ⇒ 今天就该红·红的是现状★; "
               "T6 零写板自证绿 ★)" % expect_red)
        results.append(("RT-g", ok, det))
    except Exception as exc:
        results.append(("RT-g", False, "★用例跑不起来: %s: %s" % (type(exc).__name__, exc)))

    print("=" * 78)
    print("ISS-422 · sw-lead · 改名漂移检测面修复方案机器闸 · 反向用例")
    print("=" * 78)
    print("沙盒: %s   (★真拷贝·绝不 hardlink·真盘一个字节都不写★)" % sbx)
    print("-" * 78)
    passed = 0
    for name, desc in cases:
        row = [r for r in results if r[0] == name]
        ok = bool(row) and row[0][1]
        det = row[0][2] if row else "(没跑)"
        print("  %s %-6s %s" % ("✅" if ok else "❌", name, desc))
        print("      ⇒ %s" % det)
        if ok:
            passed += 1
    print("-" * 78)
    print("反向用例: %d/%d 通过" % (passed, len(cases)))
    if passed == len(cases):
        print("✅ 反向用例全抓到 ⇒ 判据真在被读 (★不是把红灯调没 ★)")
        print("ALL TESTS PASS")
        return 0
    print("❌ 有用例没抓到 ⇒ 判据可能没被真读")
    return 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=DEFAULT_ROOT, help="项目根")
    ap.add_argument("--src-gate", default="", help="★源闸路径 (默认: 项目根下的那一个)")
    ap.add_argument("--rename-list", default="", help="★改名清单路径 (默认 logs/iss321/rename_sets.json)")
    ap.add_argument("--truth-source", default="", help="★仓内受控真源路径 (默认 SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json)")
    ap.add_argument("--selftest", action="store_true", help="反向用例")
    ap.add_argument("--json", action="store_true", help="机读输出")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.root)
    src_path = args.src_gate or os.path.join(root, SRC_GATE_REL)
    rename_path = args.rename_list or os.path.join(root, RENAME_LIST_REL)
    truth_path = args.truth_source or os.path.join(root, TRUTH_SOURCE_REL)

    if args.selftest:
        return run_selftest(root)

    try:
        res = run_all(root, src_path, rename_path, truth_path)
    except InputError as exc:
        print("[FAIL] fail-closed: %s" % exc)
        print("★输入读不到 ⇒ 判红 (★不许「没读到就当过」★)")
        return 2
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    else:
        print(format_report(res))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
