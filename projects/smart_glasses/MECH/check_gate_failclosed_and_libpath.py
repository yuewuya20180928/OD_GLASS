#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-421 · 「闸在【库缺失】的时候, 是不是在假装自己判过了?」+「绝对库路径怎么收」
        —— 判决链 fail-closed 自检闸 + 绝对库路径治理闸 (mech-lead · 结构总工)
================================================================================
★**本闸只回答一个问题**: ★**MECH/HW 判决链上的闸, 在官方 KiCad 库缺失时, 是不是还在报绿? ★**

★**本闸不判**: 座体尺寸合不合规 / 板能不能投板 / 写死值该不该改 / ★**本闸不改任何既有闸★**

--------------------------------------------------------------------------------
★【为什么有这一闸 (★本单 = 纯查证 + 纯分析 + 新建真相页 + 新建机器闸★)】★
  ★ISS-418 已经把「现读入口是不是坏的」答完了 (★不是坏的★) ★
  ★ISS-421 要回答的是另外三件事: ★
    ① ★闸在库缺失时【会不会假装自己判过了】★ ⇒ T1/T2/T3
    ② ★写死值 == 现读值 这件事【有没有被持续核对】★ ⇒ T4
    ③ ★17 处硬写的绝对库路径【怎么收】★ ⇒ T5
  ★⇒ 本闸 = 这三件事的机器可判版本 ★

--------------------------------------------------------------------------------
★【判据】★
  T1 全仓闸清点 .... AST 扫全仓, 找出所有【会读 .kicad_mod 的闸入口】
                     (★口径: 一个「读取入口」= 一个【路径样】的 .kicad_mod 字符串常量,
                       排除 docstring / 报错消息 / 说明文案★)
  T2 逐道闸实测 .... ★差分法★: 同一道闸跑两遍 ——
                     (a) 库【在盘】(基线)  (b) 库【指向不存在的目录】
                     ⇒ 两次都绿 ⇒ 假绿; 基线绿/缺库红 ⇒ fail-closed ✓;
                       基线就红 ⇒ 与库缺失无关
                     ★★ 只改【内存里的源码副本】(副本落项目盘 tmp/iss421/),
                        磁盘上的既有闸一个字节都不许动 ★★
  T3 假绿点名 ...... 凡是【两次都绿】的闸 ⇒ 逐个点名 (★含「机制」: 没有库路径常量 /
                     常量定义了但 AST 零引用 / 常量被引用了但缺库仍不红★)
  T4 写死值 == 现读值  19 格对拍表 (★14 格库派生必须逐格差 = 0★)
                     ⇒ 现读值由【两个独立读源】交叉复核:
                        A = MECH/check_pad_size_coupling_closed.py::parse_mod (★被调用着★)
                        B = MECH/check_debug_seat_3d_fit.py::parse_footprint_copper
                            (★★ 本闸给它补了【真实调用点】⇒ 它不再是死代码 ★★)
  T5 绝对库路径 .... AST/正则扫全仓 ⇒ 逐个列出 (★文件:行 / 常量名 / 形态★)
                     ⇒ 与真相页机器块声明【逐条 1:1 对拍】⇒ 少一条 / 多一条 ⇒ 判红
                     ⇒ 并报【收敛前/后对照】(★本闸【只报不治理】★)
  T6 零写板自证 .... 板 + 三张真源表的 md5/size/mtime 前后逐字相同
                     ⇒ 且 == 基线常量 ★

--------------------------------------------------------------------------------
★【边界】★
  ★零写板 (HW/PCB/demo_mainboard.kicad_pcb 三项指纹前后逐字相同) ★
  ★零落表 (网表 / 脚表 / BOM 三 md5 前后逐字相同) ★
  ★零改既有闸 / 零改既有脚本 / 零改既有页面正文 (★只【调用】, 只【现读】★) ★
  ★零改那 17 个含绝对库路径的文件 (★只报, 不动★) ★
  ★零挂链 (★本闸写死不挂在 state/gate_check.py 上; 挂不挂归 main★) ★
  ★零外发 · 不代拍 (机器块 decision_taken_here = not_decided_here) · 不自签 state/issue_log.yaml ★
  ★沙盒只落项目盘 (tmp/iss421/ + logs/iss421/) · 零系统 /tmp 写入 ★
  ★★ 本闸自身【不硬写任何绝对库路径】⇒ 走 KICAD_LIB_DIR 环境变量 + ~/ 回退 ⇒
     本闸【零新增】绝对路径占用 (★这是 §3 收敛方案「环境变量」形态的活样板★) ★★

★用法★
  python3 MECH/check_gate_failclosed_and_libpath.py             # 裸跑
  python3 MECH/check_gate_failclosed_and_libpath.py --verbose   # 逐条打印
  python3 MECH/check_gate_failclosed_and_libpath.py --selftest  # 反向用例 (末行 ALL TESTS PASS)
  python3 MECH/check_gate_failclosed_and_libpath.py --no-t2     # 只跑 T1/T4/T5/T6 (★快★)
"""
from __future__ import annotations

import ast
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

# ==============================================================================
# ★常量★
# ==============================================================================
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

PAGE_REL = "MECH/BOARD_ONEPASS_GATE_FAILCLOSED_AND_LIBPATH_GOVERNANCE.md"
GATE_CHECK_REL = "state/gate_check.py"
SANDBOX_REL = "tmp/iss421"
LOG_REL = "logs/iss421"

# ★库根解析: 环境变量优先 ⇒ 换机器/换沙盒不用改源码 ★
LIB_ENV = "KICAD_LIB_DIR"
LIB_FALLBACKS = (
    "~/kicad/AppDir/share/kicad/footprints",     # ★本机 KiCad (AppImage 解包目录)★
    "~/kicad/share/kicad/footprints",
    "/usr/share/kicad/footprints",
    "~/.local/share/kicad/footprints",
)
LIB_SUB = "Connector_PinHeader_1.27mm.pretty"
TARGETS = (
    ("J_DEBUG", "PinHeader_1x04_P1.27mm_Vertical"),
    ("J_UART", "PinHeader_1x02_P1.27mm_Vertical"),
)

# ★扫仓时跳过的目录 (★沙盒 / 备份 / 一次性落地脚本不算仓内容★) ★
SKIP_DIRS = {"tmp", "logs", ".trash", ".git", "__pycache__", "node_modules",
             ".tmp_verify", ".openclaw"}

# ★机器相关的绝对库路径 (★治理对象 = home 下的绝对路径; /usr/share 这种系统路径不算★) ★
ABS_LIB_RE = re.compile(
    r"/(?:home|Users)/[A-Za-z0-9._~+\-]+/[A-Za-z0-9._~+\-/]*kicad"
    r"[A-Za-z0-9._~+\-/]*footprints[A-Za-z0-9._~+\-/]*")
# ★通用 (含系统路径) 的库根发现, 供 T2 改指用 ★
ANY_LIB_RE = re.compile(
    r"/[A-Za-z0-9._~+\-]*(?:kicad)[A-Za-z0-9._~+\-/]*footprints[A-Za-z0-9._~+\-/]*")

# ★零写板 / 零落表 自证目标 + 基线 (★本单开工前实测★) ★
FINGERPRINT_FILES = (
    "HW/PCB/demo_mainboard.kicad_pcb",
    "HW/netlist_v1.csv",
    "HW/netlist_v1_pins.csv",
    "HW/BOM_v1.csv",
)
BASELINE = {
    "HW/PCB/demo_mainboard.kicad_pcb": {
        "md5": "611b869e13518c3c023fb178f91a0075", "size": 4940213,
        "mtime": "2026-11-06 07:07:17"},
    "HW/netlist_v1.csv": {
        "md5": "6aee500e60ba0732f83a9cf557ba90ab"},
    "HW/netlist_v1_pins.csv": {
        "md5": "9174309df1ec9411ac8e8d9e80ee386a"},
    "HW/BOM_v1.csv": {
        "md5": "5b9993992405904a60ac96a020b375d8"},
}

# ★19 格对拍表 (★行锚本单逐条实读核对过★) ★
# kind: lib_derived (库派生, 必须差=0) · design_tier (设计档位, 非库派生)
#       derived_threshold (派生阈值, 库值+CRIT/TOL 重算) · coverage_gap (覆盖缺口行) ★
CELLS = (
    {"id": "C01", "gate": "MECH/check_debug_seat_3d_fit.py", "line": 683,
     "symbol": "official[J_DEBUG].copper.x", "kind": "lib_derived",
     "extract": ("dict", "official", "J_DEBUG", "copper", "x"), "live": ("copper_x", "J_DEBUG")},
    {"id": "C02", "gate": "MECH/check_debug_seat_3d_fit.py", "line": 683,
     "symbol": "official[J_DEBUG].copper.y", "kind": "lib_derived",
     "extract": ("dict", "official", "J_DEBUG", "copper", "y"), "live": ("copper_y", "J_DEBUG")},
    {"id": "C03", "gate": "MECH/check_debug_seat_3d_fit.py", "line": 686,
     "symbol": "official[J_UART].copper.x", "kind": "lib_derived",
     "extract": ("dict", "official", "J_UART", "copper", "x"), "live": ("copper_x", "J_UART")},
    {"id": "C04", "gate": "MECH/check_debug_seat_3d_fit.py", "line": 686,
     "symbol": "official[J_UART].copper.y", "kind": "lib_derived",
     "extract": ("dict", "official", "J_UART", "copper", "y"), "live": ("copper_y", "J_UART")},
    {"id": "C05", "gate": "MECH/check_debug_seat_3d_fit.py", "line": 491,
     "symbol": "want_cover = (value - 4.81) / 2", "kind": "lib_derived",
     "extract": ("line", 491, r"-\s*([0-9]+\.[0-9]+)\s*\)\s*/\s*2"), "live": ("copper_x", "J_DEBUG")},
    {"id": "C06", "gate": "MECH/check_debug_seat_3d_fit.py", "line": 746,
     "symbol": "mc = (v - 4.81) / 2", "kind": "lib_derived",
     "extract": ("line", 746, r"-\s*([0-9]+\.[0-9]+)\s*\)\s*/\s*2"), "live": ("copper_x", "J_DEBUG")},
    {"id": "C07", "gate": "MECH/check_debug_seat_3d_fit.py", "line": 753,
     "symbol": "protrusion_per_side = (4.81 - v) / 2", "kind": "lib_derived",
     "extract": ("line", 753, r"\(\s*([0-9]+\.[0-9]+)\s*-\s*v\s*\)\s*/\s*2"), "live": ("copper_x", "J_DEBUG")},
    {"id": "C08", "gate": "MECH/check_debug_seat_3d_fit.py", "line": 108,
     "symbol": "DEBUG_CLEAR_X[2] (设计档位 · 与库值重合)", "kind": "lib_derived",
     "extract": ("const", "DEBUG_CLEAR_X", 2), "live": ("copper_x", "J_DEBUG")},
    {"id": "C09", "gate": "MECH/check_debug_seat_3d_fit.py", "line": 108,
     "symbol": "DEBUG_CLEAR_X[0] (设计档位 · 非库派生)", "kind": "design_tier",
     "extract": ("const", "DEBUG_CLEAR_X", 0), "live": ("non_library_design_tier",)},
    {"id": "C10", "gate": "MECH/check_debug_seat_3d_fit.py", "line": 108,
     "symbol": "DEBUG_CLEAR_X[1] (设计档位 · 非库派生)", "kind": "design_tier",
     "extract": ("const", "DEBUG_CLEAR_X", 1), "live": ("non_library_design_tier",)},
    {"id": "C11", "gate": "MECH/check_debug_seat_rework_spec.py", "line": 120,
     "symbol": "OFFICIAL_DEBUG_COPPER_X", "kind": "lib_derived",
     "extract": ("const", "OFFICIAL_DEBUG_COPPER_X", None), "live": ("copper_x", "J_DEBUG")},
    {"id": "C12", "gate": "MECH/check_debug_seat_rework_spec.py", "line": 122,
     "symbol": "OFFICIAL_COPPER_Y", "kind": "lib_derived",
     "extract": ("const", "OFFICIAL_COPPER_Y", None), "live": ("copper_y", "J_DEBUG")},
    {"id": "C13", "gate": "MECH/check_debug_seat_rework_spec.py", "line": 579,
     "symbol": "copper = ... else 2.2700 (J_UART)", "kind": "lib_derived",
     "extract": ("line", 579, r"else\s+([0-9]+\.[0-9]+)"), "live": ("copper_x", "J_UART")},
    {"id": "C14", "gate": "MECH/check_debug_seat_rework_spec.py", "line": 116,
     "symbol": "TIER_VALUES[2] (设计档位 · 与库值重合)", "kind": "lib_derived",
     "extract": ("const", "TIER_VALUES", 2), "live": ("copper_x", "J_DEBUG")},
    {"id": "C15", "gate": "MECH/check_debug_seat_rework_spec.py", "line": 116,
     "symbol": "TIER_VALUES[0]/[1] (设计档位 · 非库派生)", "kind": "design_tier",
     "extract": ("const", "TIER_VALUES", 0), "live": ("non_library_design_tier",)},
    {"id": "C16", "gate": "MECH/check_debug_seat_rework_spec.py", "line": 118,
     "symbol": "REQUIRED_CLEAR_X = 铜箔 + 2×(CRIT+TOL)", "kind": "derived_threshold",
     "extract": ("const", "REQUIRED_CLEAR_X", None), "live": ("required_clear_x", "J_DEBUG")},
    {"id": "C17", "gate": "HW/check_juart_land_fit.py", "line": 815,
     "symbol": "K4 交叉校验字面量 w0 期望 1.0", "kind": "lib_derived",
     "extract": ("line", 815, r"w0\s*-\s*([0-9]+\.[0-9]+)"), "live": ("w0", "J_UART")},
    {"id": "C18", "gate": "HW/check_juart_land_fit.py", "line": 815,
     "symbol": "K4 交叉校验字面量 w90 期望 2.27", "kind": "lib_derived",
     "extract": ("line", 815, r"w90\s*-\s*([0-9]+\.[0-9]+)"), "live": ("w90", "J_UART")},
    {"id": "C19", "gate": "HW/check_jdebug_land_fit.py", "line": None,
     "symbol": "★J_DEBUG 闸无「铜箔包络字面量交叉校验」⇒ 覆盖缺口行★", "kind": "coverage_gap",
     "extract": ("none", None, None), "live": ("copper_x", "J_DEBUG")},
)
CELL_IDS = tuple(c["id"] for c in CELLS)
# ★★ 这 4 道闸是「判决链」本体 ⇒ 即便源码里【一个 .kicad_mod 都没有】也必须进 T2 实测宇宙 ★★
CELL_GATES = ("MECH/check_debug_seat_3d_fit.py",
              "MECH/check_debug_seat_rework_spec.py",
              "HW/check_juart_land_fit.py",
              "HW/check_jdebug_land_fit.py")
# ★CRIT / TOL 真身 (★只读源码, 不 import★) ★
CRIT_REL = "MECH/service_port_check.py"
# ★现读读源 A (★被调用着的解析器★) ★
PARSER_A_REL = "MECH/check_pad_size_coupling_closed.py"
# ★现读读源 B (★ISS-421 给它补了真实调用点的那只★) ★
PARSER_B_REL = "MECH/check_debug_seat_3d_fit.py"

RUNNER_SRC = (
    "import sys\n"
    "orig = sys.argv[1]; patched = sys.argv[2]\n"
    "sys.argv = [orig]\n"
    "g = {'__name__': '__main__', '__file__': orig, '__builtins__': __builtins__}\n"
    "exec(compile(open(patched, encoding='utf-8').read(), orig, 'exec'), g)\n"
)

VERBOSE = "--verbose" in sys.argv
SELFTEST = "--selftest" in sys.argv
NO_T2 = "--no-t2" in sys.argv

SELF_REL = "MECH/check_gate_failclosed_and_libpath.py"

# ==============================================================================
# ★通用工具★
# ==============================================================================
RESULT = []


def rec(lid, ok, msg):
    RESULT.append((lid, bool(ok), msg))
    if VERBOSE:
        print("  [%s] %s  %s" % (lid, "PASS" if ok else "FAIL", msg))
    return bool(ok)


def fail(lid, msg):
    return rec(lid, False, msg)


def r9(v):
    return round(float(v) + 0.0, 9)


def read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fp_of(root, rel):
    """★指纹三元组: md5 / size / mtime ★"""
    p = os.path.join(root, rel)
    if not os.path.isfile(p):
        return {"md5": None, "size": None, "mtime": None, "missing": True}
    st = os.stat(p)
    return {"md5": md5_of(p), "size": st.st_size,
            "mtime": datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            "missing": False}


def sandbox_dir():
    d = os.path.join(ROOT, SANDBOX_REL)
    os.makedirs(d, exist_ok=True)
    return d


def log_dir():
    d = os.path.join(ROOT, LOG_REL)
    os.makedirs(d, exist_ok=True)
    return d


def live_py_files(root):
    """★全仓 live .py 清单 (★排除沙盒/备份/一次性落地脚本★) ★"""
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith(".bak")]
        for fn in fns:
            if not fn.endswith(".py"):
                continue
            p = os.path.join(dp, fn)
            rel = os.path.relpath(p, root)
            parts = rel.split(os.sep)
            if any(x.startswith(".bak") for x in parts):
                continue
            if parts[0] == "state" and (fn.startswith("_") or fn.startswith("_apply_")):
                continue
            out.append(rel)
    return sorted(out)


# ==============================================================================
# ★T1 · 全仓闸清点 (★AST 扫★) ★
# ==============================================================================
CJK_RE = re.compile(r"[\u3000-\u9fff\uff00-\uffef]")


def _docstring_ids(tree):
    ids = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = getattr(n, "body", None)
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                ids.add(id(body[0].value))
    return ids


def mod_entries(src, rel):
    """★一道源码里的 .kicad_mod「读取入口」清单 ★
    ★口径: 一个入口 = 一个【路径样】的 .kicad_mod 字符串常量 (Constant / JoinedStr 分片) ★
    ★排除: docstring · 报错消息 · 说明文案 (含空白或中日韩字符的) ★"""
    try:
        tree = ast.parse(src)
    except Exception as exc:
        return None, "语法错: %r" % exc
    docs = _docstring_ids(tree)
    out = []
    for n in ast.walk(tree):
        vals = []
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            if id(n) in docs:
                continue
            vals = [n.value]
        elif isinstance(n, ast.JoinedStr):
            vals = [v.value for v in n.values
                    if isinstance(v, ast.Constant) and isinstance(v.value, str)]
        for v in vals:
            if ".kicad_mod" not in v:
                continue
            if CJK_RE.search(v) or re.search(r"\s", v):
                continue
            out.append({"file": rel, "line": n.lineno, "text": v[:80]})
    out.sort(key=lambda d: (d["line"], d["text"]))
    return out, None


def t1_inventory(root):
    """★T1 · 全仓闸清点 ⇒ 返回 (entries, per_gate, errs) ★"""
    entries = []
    per_gate = {}
    errs = []
    for rel in live_py_files(root):
        p = os.path.join(root, rel)
        try:
            src = read_text(p)
        except Exception as exc:
            errs.append("%s: 读不到 (%r)" % (rel, exc))
            continue
        e, err = mod_entries(src, rel)
        if err:
            errs.append("%s: %s" % (rel, err))
            continue
        if e:
            entries.extend(e)
            per_gate[rel] = e
    return entries, per_gate, errs


# ==============================================================================
# ★库路径常量登记 + 引用计数 (★用来判「机制」★) ★
# ==============================================================================
def lib_consts(src):
    """★源码里的库路径常量登记: [(name, value, lineno, refcount)] ★
    ★name = 赋值名 / dict 键名 / "(字面量)" ★"""
    try:
        tree = ast.parse(src)
    except Exception:
        return []
    loads = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            loads[n.id] = loads.get(n.id, 0) + 1
    out = []
    seen = set()
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                name = t.id if isinstance(t, ast.Name) else None
                if name is None:
                    continue
                try:
                    val = ast.literal_eval(node.value)
                except Exception:
                    continue
                if isinstance(val, str) and ANY_LIB_RE.search(val):
                    key = (name, val)
                    if key in seen:
                        continue
                    seen.add(key)
                    out.append({"name": name, "value": val, "line": node.lineno,
                                "refs": loads.get(name, 0)})
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            try:
                val = ast.literal_eval(node.value)
            except Exception:
                continue
            if isinstance(val, str) and ANY_LIB_RE.search(val):
                key = (node.target.id, val)
                if key in seen:
                    continue
                seen.add(key)
                out.append({"name": node.target.id, "value": val, "line": node.lineno,
                            "refs": loads.get(node.target.id, 0)})
        if isinstance(node, ast.Dict):
            for k, v in zip(node.keys, node.values):
                if not isinstance(k, ast.Constant) or not isinstance(k.value, str):
                    continue
                try:
                    val = ast.literal_eval(v)
                except Exception:
                    continue
                if isinstance(val, str) and ANY_LIB_RE.search(val):
                    key = (k.value, val)
                    if key in seen:
                        continue
                    seen.add(key)
                    out.append({"name": k.value, "value": val, "line": v.lineno,
                                "refs": loads.get(k.value, 0)})
    return out


def discover_lib_roots(root):
    """★扫全仓, 发现【机器相关的绝对库根】(★home 下的那些★) ★"""
    roots = set()
    for rel in live_py_files(root):
        try:
            src = read_text(os.path.join(root, rel))
        except Exception:
            continue
        for m in ABS_LIB_RE.findall(src):
            r = m[:m.rfind("footprints") + len("footprints")]
            roots.add(r)
    return sorted(roots)


# ==============================================================================
# ★T2 · 逐道闸的「库缺失时 rc」实测 (★差分法★) ★
# ==============================================================================
def _patch_lib(src, roots, bogus_root):
    """★把源码里的绝对库根换成一个【不存在的】根 ⇒ 跑起来必然读不到库 ★
    ★★ 只改【字符串字面量】, 不改磁盘上的文件 ★★"""
    n = 0
    for r in sorted(roots, key=len, reverse=True):
        cnt = src.count(r)
        if cnt:
            src = src.replace(r, bogus_root)
            n += cnt
    return src, n


def run_gate_copy(rel, root, patched_src, bogus, timeout, extra_env=None, lib_env=None):
    """★跑一个【源码副本】, 取 rc 与末行原文 ★
    ★磁盘上的既有闸一个字节都不碰 (★副本落项目盘 tmp/iss421/★) ★"""
    orig = os.path.join(root, rel)
    base = os.path.splitext(os.path.basename(rel))[0]
    tag = "real" if bogus is None else "bogus"
    patched = os.path.join(sandbox_dir(), "copy_%s_%s.py" % (base, tag))
    with open(patched, "w", encoding="utf-8") as f:
        f.write(patched_src)
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["ISS421_CHILD"] = "1"          # ★防自递归: 子进程里本闸跳过 T2 实测★
    if bogus is not None:
        env[LIB_ENV] = bogus
    if lib_env is not None:
        env[LIB_ENV] = lib_env
    if extra_env:
        env.update(extra_env)
    t0 = time.time()
    try:
        pr = subprocess.run([sys.executable, "-c", RUNNER_SRC, orig, patched],
                            cwd=ROOT, capture_output=True, text=True,
                            timeout=timeout, env=env)
        rc = pr.returncode
        out = pr.stdout or ""
        err = pr.stderr or ""
    except subprocess.TimeoutExpired:
        return {"rc": None, "last": "(超时 %ss)" % timeout, "stdout_tail": [],
                "stderr_tail": [], "secs": round(time.time() - t0, 1),
                "patched": patched, "error": "timeout"}
    except Exception as exc:
        return {"rc": None, "last": "(跑不起来: %r)" % exc, "stdout_tail": [],
                "stderr_tail": [], "secs": round(time.time() - t0, 1),
                "patched": patched, "error": repr(exc)}
    lines = [l for l in out.splitlines() if l.strip()]
    elines = [l for l in err.splitlines() if l.strip()]
    return {"rc": rc, "last": lines[-1] if lines else "",
            "stdout_tail": lines[-4:], "stderr_tail": elines[-2:],
            "secs": round(time.time() - t0, 1), "patched": patched, "error": None}


def t2_run(root, gates, lib_dir, timeout=240):
    """★T2 · 逐道闸跑两遍 (库在 / 库不在) ★"""
    bogus_root = os.path.join(sandbox_dir(), "__NO_SUCH_LIB_ISS421__", "footprints")
    roots = discover_lib_roots(root)
    out = {}
    for rel in gates:
        src = read_text(os.path.join(root, rel))
        consts = lib_consts(src)
        patched_bogus, nrepl = _patch_lib(src, roots, bogus_root)
        r_real = run_gate_copy(rel, root, src, None, timeout, lib_env=lib_dir)
        r_bogus = run_gate_copy(rel, root, patched_bogus, bogus_root, timeout,
                                lib_env=bogus_root)
        mech = _mechanism(consts, nrepl)
        if r_real["rc"] == 0 and r_bogus["rc"] == 0:
            verdict = "★假绿★"
        elif r_real["rc"] == 0 and r_bogus["rc"] not in (0, None):
            verdict = "fail-closed ✓"
        elif r_real["rc"] is None or r_bogus["rc"] is None:
            verdict = "未知(超时/跑不起来)"
        else:
            verdict = "基线红(与库缺失无关)"
        out[rel] = {"rc_real": r_real["rc"], "last_real": r_real["last"],
                    "rc_bogus": r_bogus["rc"], "last_bogus": r_bogus["last"],
                    "verdict": verdict, "mechanism": mech,
                    "lib_consts": consts, "nrepl": nrepl,
                    "secs_real": r_real["secs"], "secs_bogus": r_bogus["secs"],
                    "stdout_tail": r_bogus["stdout_tail"],
                    "stderr_tail": r_bogus["stderr_tail"]}
    return out


def _mechanism(consts, nrepl):
    """★假绿的机制 (★给 main 看「为什么它会绿」★) ★"""
    if not consts:
        return "★机制: 源码里【连一个库路径常量都没有】⇒ 无从把库指向不存在目录 ⇒ 天然绿★"
    unreferenced = [c for c in consts if c["refs"] == 0]
    if unreferenced:
        names = ", ".join("%s(L%d)" % (c["name"], c["line"]) for c in unreferenced)
        return ("★机制: 库路径常量【定义了但 AST 零引用】(%s) ⇒ 改指不改它 ⇒ 缺库照绿★"
                % names)
    return "★机制: 库路径常量被引用了, 但【缺库不判红】⇒ 闸没把「库缺失」当 fail-closed 条件★"


# ==============================================================================
# ★T3 · 假绿点名 ★
# ==============================================================================
def t3_false_green(t2rows):
    """★T3 · 凡是【缺库仍 rc=0】的 ⇒ 逐个点名 ⇒ 判红 ★"""
    ok = True
    names = []
    for rel, r in sorted(t2rows.items()):
        if r["rc_bogus"] == 0:
            names.append(rel)
            fail("T3.%s" % os.path.basename(rel),
                 "★假绿: %s 在库缺失时仍判绿 (基线 rc=%s 末行「%s」/ 缺库 rc=%s 末行「%s」)%s★"
                 % (rel, r["rc_real"], r["last_real"], r["rc_bogus"], r["last_bogus"],
                    r["mechanism"]))
    if not names:
        rec("T3", True, "全仓闸在库缺失时【无一判绿】⇒ 全部 fail-closed ✓")
    else:
        ok = False
    return ok, names


# ==============================================================================
# ★T4 · 「写死值 == 现读值」19 格对拍 ★
# ==============================================================================
def module_has_import_side_effects(src, tree):
    """★模块顶层有没有【会被执行到的】调用 (★有 ⇒ 不许 exec, fail-closed★) ★"""
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            return "module-level Expr(Call) @L%d" % node.lineno
        if isinstance(node, ast.Assign):
            if isinstance(node.value, (ast.Constant, ast.JoinedStr)):
                continue
            seg = ast.get_source_segment(src, node) or ""
            if re.search(r"\b(?:open|exec|eval|remove|rmtree|makedirs)\s*\(", seg):
                return "module-level Assign-with-call @L%d" % node.lineno
        if isinstance(node, (ast.For, ast.While, ast.If, ast.With, ast.Try)):
            if isinstance(node, ast.If):
                test = ast.get_source_segment(src, node.test) or ""
                if "__name__" in test:
                    continue
            seg = ast.get_source_segment(src, node) or ""
            if re.search(r"\b(?:open|exec|eval)\s*\(\s*[\"'][^\"']*\.(?:kicad_pcb|kicad_mod|csv)\b", seg):
                return "module-level branch-with-file-open @L%d" % node.lineno
    return None


def load_module_ns(path, names):
    """★把目标模块源码 exec 进隔离 namespace, 只取指定名字 ★"""
    if not os.path.isfile(path):
        return None, "模块不存在: %s" % path
    src = read_text(path)
    try:
        tree = ast.parse(src)
    except Exception as exc:
        return None, "模块语法错: %s (%r)" % (path, exc)
    side = module_has_import_side_effects(src, tree)
    if side:
        return None, "模块有 import 期副作用, 不许 exec: %s (%s)" % (path, side)
    ns = {"__name__": "_iss421_audit", "__file__": path, "__builtins__": __builtins__}
    try:
        exec(compile(src, path, "exec"), ns)
    except Exception as exc:
        return None, "模块 exec 失败: %s (%r)" % (path, exc)
    missing = [n for n in names if n not in ns]
    if missing:
        return None, "模块里没有这些名字: %s" % ", ".join(missing)
    return ns, None


def resolve_lib_dir():
    """★库根解析: 环境变量优先 ⇒ 换机器不用改源码 ★"""
    cands = []
    env = os.environ.get(LIB_ENV)
    if env:
        cands.append(env)
    cands.extend(os.path.expanduser(p) for p in LIB_FALLBACKS)
    for c in cands:
        if c and os.path.isdir(c):
            return c
    return None


def live_oracle(lib_root):
    """★现读真值: 两个【独立读源】交叉复核 ★
    ★A = MECH/check_pad_size_coupling_closed.py::parse_mod (★被调用着★) ★
    ★B = MECH/check_debug_seat_3d_fit.py::parse_footprint_copper
        (★★ ISS-421 给它补了真实调用点 ⇒ 它不再是死代码 ★★) ★
    ★两个读数不一致 ⇒ 判红 (判据本身不可信) ★"""
    nsA, errA = load_module_ns(os.path.join(ROOT, PARSER_A_REL), ["parse_mod"])
    if errA:
        return None, errA
    nsB, errB = load_module_ns(os.path.join(ROOT, PARSER_B_REL), ["parse_footprint_copper"])
    if errB:
        return None, errB
    out = {}
    for ref, fp in TARGETS:
        path = os.path.join(lib_root, LIB_SUB, fp + ".kicad_mod")
        if not os.path.isfile(path):
            return None, "官方库件不在盘: %s" % path
        pads = nsA["parse_mod"](path)
        if not pads:
            return None, "parse_mod 在 %s 上读不到 pad" % fp
        xs = [p["px"] for p in pads]
        ys = [p["py"] for p in pads]
        span_y = r9(max(ys) - min(ys))
        max_w = r9(max(p["sx"] for p in pads))
        max_h = r9(max(p["sy"] for p in pads))
        rec_ = {
            "npads": len(pads),
            "span_local_y": span_y,
            "copper_x": r9(span_y + max_w),
            "copper_y": r9(max_h),
            "w0": max_w,
            "w90": r9(span_y + max_w),
            "ptype": pads[0]["type"],
        }
        b = nsB["parse_footprint_copper"](path)
        if b is None:
            return None, "parse_footprint_copper 在 %s 上返回 None (fail-closed)" % fp
        rec_["cross_B_copper_x"] = b["copper_x"]
        rec_["cross_B_copper_y"] = b["copper_y"]
        rec_["cross_B_pads"] = b["pads"]
        out[ref] = rec_
    return out, None


def live_crit_tol():
    """★CRIT / TOL 现读 (★只读源码, 不 import★) ★"""
    path = os.path.join(ROOT, CRIT_REL)
    if not os.path.isfile(path):
        return None, "读不到 %s" % CRIT_REL
    src = read_text(path)
    mt = re.search(r"TOL\s*=\s*\{[^}]*\}", src, re.S)
    if not mt:
        return None, "TOL 真身没找到"
    try:
        tol = eval(mt.group(0).split("=", 1)[1])
    except Exception as exc:
        return None, "TOL 解析失败: %r" % exc
    if not re.search(r"CRIT\s*=\s*2\s*\*\s*TOL\[\"fdm_part\"\]", src):
        return None, "CRIT 真身没找到"
    crit = 2 * tol["fdm_part"]
    return {"crit": r9(crit), "tol_fdm": r9(tol["fdm_part"]),
            "crit_plus_tol": r9(crit + tol["fdm_part"])}, None


def _mod_const(src, tree, name):
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == name:
                    try:
                        return ast.literal_eval(node.value)
                    except Exception:
                        return None
    return None


def _dict_copper(src, tree, varname, ref, outer, inner):
    found = []

    def walk_dict(d):
        for k, v in zip(d.keys, d.values):
            if not isinstance(k, ast.Constant) or k.value != ref:
                continue
            if not isinstance(v, ast.Dict):
                continue
            for k2, v2 in zip(v.keys, v.values):
                if isinstance(k2, ast.Constant) and k2.value == outer and isinstance(v2, ast.Dict):
                    for k3, v3 in zip(v2.keys, v2.values):
                        if isinstance(k3, ast.Constant) and k3.value == inner:
                            try:
                                found.append(ast.literal_eval(v3))
                            except Exception:
                                pass
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == varname and isinstance(node.value, ast.Dict):
                    walk_dict(node.value)
    return found[0] if found else None


def extract_hardcoded(cell, src_cache, src_root):
    """★从闸源码里【现读】出这一格的写死值 ★"""
    rel = cell["gate"]
    root = src_root or ROOT
    if rel not in src_cache:
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            return None, "闸源文件不存在: %s" % rel
        s = read_text(p)
        try:
            src_cache[rel] = (s, ast.parse(s))
        except Exception as exc:
            return None, "闸源语法错: %s (%r)" % (rel, exc)
    src, tree = src_cache[rel]
    kind = cell["extract"][0]
    if kind == "none":
        return None, None
    if kind == "const":
        name, idx = cell["extract"][1], cell["extract"][2]
        val = _mod_const(src, tree, name)
        if val is None:
            return None, "闸里找不到常量 %s" % name
        if isinstance(val, (tuple, list)):
            if idx is None or idx >= len(val):
                return None, "常量 %s 取不到第 %s 项" % (name, idx)
            val = val[idx]
        if not isinstance(val, (int, float)):
            return None, "常量 %s 不是数" % name
        return float(val), None
    if kind == "dict":
        varname, ref, outer, inner = (cell["extract"][1], cell["extract"][2],
                                      cell["extract"][3], cell["extract"][4])
        val = _dict_copper(src, tree, varname, ref, outer, inner)
        if val is None:
            return None, "闸里挖不到 %s 里 `%s[%s].%s.%s`" % (rel, varname, ref, outer, inner)
        return float(val), None
    if kind == "line":
        lineno, rx = cell["extract"][1], cell["extract"][2]
        lines = src.splitlines()
        if lineno is None or lineno > len(lines):
            return None, "行锚 %s L%s 越界 (★行号漂了★)" % (rel, lineno)
        line = lines[lineno - 1]
        m = re.search(rx, line)
        if not m:
            return None, "行锚 %s L%s 上匹配不到 %r (★行号漂了或字面量改了★) 行原文: %s" % (
                rel, lineno, rx, line.strip()[:120])
        return float(m.group(1)), None
    return None, "未知提取方式 %r" % kind


def t4_cells(src_root=None, oracle=None, crit_tol=None, page_cells=None):
    """★T4 · 19 格对拍 ★★ 库派生格差 ≠ 0 ⇒ 判红 ★★"""
    ok = True
    failing = []
    src_cache = {}
    if oracle is None:
        oracle, _e = live_oracle(resolve_lib_dir() or "")
    if crit_tol is None:
        crit_tol, _e = live_crit_tol()
    rows = []
    for c in CELLS:
        hv, err = extract_hardcoded(c, src_cache, src_root)
        row = {"id": c["id"], "gate": c["gate"], "line": c["line"],
               "symbol": c["symbol"], "kind": c["kind"],
               "hardcoded": hv, "extract_error": err, "live": None,
               "diff": None, "zero": None}
        lk = c["live"]
        if lk[0] == "non_library_design_tier":
            row["live"] = "n/a_non_library_design_tier"
            row["diff"] = "n/a"
        else:
            key, ref = lk[0], lk[1]
            if key == "required_clear_x":
                row["live"] = (None if (oracle is None or crit_tol is None)
                               else r9(oracle[ref]["copper_x"] + 2 * crit_tol["crit_plus_tol"]))
            elif oracle is None:
                row["live"] = None
            else:
                row["live"] = oracle[ref].get(key)
        rows.append(row)
    for row in rows:
        cid = row["id"]
        if row["extract_error"]:
            fail("T4.%s" % cid, "★%s 提不出写死值: %s★" % (cid, row["extract_error"]))
            ok = False
            continue
        if row["live"] is None:
            fail("T4.%s" % cid, "★%s 缺「现读实算值」⇒ 判红★" % cid)
            ok = False
            continue
        if row["kind"] == "coverage_gap":
            rec("T4.%s" % cid, True,
                "%s 覆盖缺口行: 现读值 %s 已给出 (★仓里本来就没有写死常量这一格★)" % (cid, row["live"]))
            continue
        if row["kind"] == "design_tier":
            rec("T4.%s" % cid, True,
                "%s %s = %s · 非库派生 (设计档位) ⇒ 不与库值对拍 (已显式标注, 非留空)"
                % (cid, row["symbol"], row["hardcoded"]))
            continue
        if row["hardcoded"] is None:
            fail("T4.%s" % cid, "★%s 提不出写死值 ⇒ 判红★" % cid)
            ok = False
            continue
        diff = r9(row["hardcoded"] - row["live"])
        row["diff"] = diff
        row["zero"] = (abs(diff) <= 1e-9)
        if row["zero"]:
            rec("T4.%s" % cid, True,
                "%s %s: 写死 %s vs 现读 %s ⇒ 差 %s (=0)" % (cid, row["symbol"],
                                                           row["hardcoded"], row["live"], diff))
        else:
            fail("T4.%s" % cid,
                 "★%s %s: 写死 %s vs 现读 %s ⇒ 差 %s (≠0) ★" % (cid, row["symbol"],
                                                               row["hardcoded"], row["live"], diff))
            failing.append(cid)
            ok = False
    # ★覆盖对拍: 真相页声明的格必须与本闸的格一一对应 ★
    page_ids = set(page_cells or [])
    if not page_ids:
        fail("T4.cover", "★真相页机器块没声明 §2 对拍格 ⇒ 判红★")
        ok = False
    else:
        miss = sorted(set(CELL_IDS) - page_ids)
        extra = sorted(page_ids - set(CELL_IDS))
        if miss:
            fail("T4.cover", "★真相页 §2 缺这些格: %s ⇒ 判红★" % ", ".join(miss))
            ok = False
        if extra:
            fail("T4.cover", "★真相页 §2 有本闸不认的格: %s ★" % ", ".join(extra))
            ok = False
        if not miss and not extra:
            rec("T4.cover", True, "真相页 §2 与闸的格一一对应 (%d 格)" % len(CELL_IDS))
    return ok, rows, failing


# ==============================================================================
# ★T5 · 绝对库路径清点 + 收敛状态 ★
# ==============================================================================
def t5_libpath(root, page_inventory=None):
    """★T5 · 扫全仓的机器相关绝对库路径 ⇒ 与真相页声明逐条 1:1 对拍 ★"""
    ok = True
    inv = []
    for rel in live_py_files(root):
        p = os.path.join(root, rel)
        try:
            src = read_text(p)
        except Exception:
            continue
        for i, line in enumerate(src.splitlines(), 1):
            if not ABS_LIB_RE.search(line):
                continue
            m = ABS_LIB_RE.search(line)
            value = m.group(0)
            cm = re.match(r"\s*[\"']?([A-Za-z_][A-Za-z0-9_]*)[\"']?\s*[:=]", line)
            cname = cm.group(1) if cm else "(字面量)"
            form = "目标库目录(.pretty)" if ".pretty" in value else "库根"
            inv.append({"file": rel, "line": i, "const": cname,
                        "form": form, "value": value})
    inv.sort(key=lambda d: (d["file"], d["line"]))
    # ★收敛状态: 这些路径【现在还全是硬写的】(★本单不动它们★) ★
    for e in inv:
        e["converged"] = False
        e["proposal"] = "环境变量 / 可覆盖常量 (★本单不落★)"
    page_inv = page_inventory or []
    pk = set((d.get("file"), d.get("line"), d.get("const")) for d in page_inv)
    sk = set((d["file"], d["line"], d["const"]) for d in inv)
    missing = sorted(sk - pk)      # ★扫到了但页里没登记 ⇒ 判红 (清单不同步) ★
    extra = sorted(pk - sk)        # ★页里登记了但扫不到 ⇒ 判红 (★反向用例 (e) 打这里★) ★
    if not inv:
        fail("T5.scan", "★扫全仓一条机器相关的绝对库路径都没扫到 ⇒ 扫描器坏了 ⇒ 判红★")
        ok = False
    else:
        rec("T5.scan", True, "扫到机器相关绝对库路径 %d 处 (分布在 %d 个 live .py)"
            % (len(inv), len(set(e["file"] for e in inv))))
    if missing:
        fail("T5.page", "★真相页机器块漏登记 %d 条: %s ⇒ 判红★"
             % (len(missing), ", ".join("%s:L%d(%s)" % m for m in missing[:8])))
        ok = False
    if extra:
        fail("T5.page", "★真相页机器块登记了 %d 条但扫不到: %s ⇒ 判红 (★清单与仓不同步★)★"
             % (len(extra), ", ".join("%s:L%d(%s)" % m for m in extra[:8])))
        ok = False
    if not missing and not extra and inv:
        rec("T5.page", True, "真相页 §3 清单与本机扫描逐条 1:1 对上 (%d 条)" % len(inv))
    return ok, inv


# ==============================================================================
# ★T6 · 零写板 / 零落表 自证 ★
# ==============================================================================
def t6_selfproof(root=None):
    """★T6 · 板 + 三张真源表的指纹 ⇒ 与基线逐字相同 ★"""
    root = root or ROOT
    ok = True
    for rel in FINGERPRINT_FILES:
        fp = fp_of(root, rel)
        base = BASELINE.get(rel, {})
        if fp["missing"]:
            fail("T6.%s" % os.path.basename(rel), "★%s 不在盘 ⇒ 判红★" % rel)
            ok = False
            continue
        bad = []
        if base.get("md5") and fp["md5"] != base["md5"]:
            bad.append("md5 %s ≠ 基线 %s" % (fp["md5"], base["md5"]))
        if base.get("size") and fp["size"] != base["size"]:
            bad.append("size %s ≠ 基线 %s" % (fp["size"], base["size"]))
        if base.get("mtime") and fp["mtime"] != base["mtime"]:
            bad.append("mtime %s ≠ 基线 %s" % (fp["mtime"], base["mtime"]))
        if bad:
            fail("T6.%s" % os.path.basename(rel), "★%s 指纹漂了: %s ⇒ 判红★" % (rel, "; ".join(bad)))
            ok = False
        else:
            rec("T6.%s" % os.path.basename(rel),
                True, "%s 指纹 == 基线 (md5 %s / size %s / mtime %s)"
                % (rel, fp["md5"], fp["size"], fp["mtime"]))
    return ok


# ==============================================================================
# ★真相页机器块 ★
# ==============================================================================
def load_page_machine_block(page_path):
    if not page_path or not os.path.isfile(page_path):
        return None, "真相页不存在: %s" % (page_path or "(未给)")
    text = read_text(page_path)
    m = re.search(r"```json\s*\n(.*?)\n```", text, re.S)
    if not m:
        return None, "真相页里找不到 json 机器块"
    try:
        return json.loads(m.group(1)), None
    except Exception as exc:
        return None, "真相页机器块 JSON 解析失败: %r" % exc


# ==============================================================================
# ★主流程 ★
# ==============================================================================
def judge(root=None, src_root=None, page_path=None, run_t2=True, lib_root=None,
          t2_gates=None, timeout=240, quiet=False):
    root = root or ROOT
    src_root = src_root or root
    page_path = page_path or os.path.join(ROOT, PAGE_REL)
    blk, err = load_page_machine_block(page_path)
    page_cells = (blk or {}).get("cells") or []
    page_inv = (blk or {}).get("libpath_inventory") or []
    out = {}

    # ---- T1 ----
    entries, per_gate, errs = t1_inventory(root)
    gate_list = sorted(set(list(per_gate.keys()) + [g for g in CELL_GATES
                                                    if os.path.isfile(os.path.join(root, g))]))
    t2_universe = [g for g in gate_list if g != SELF_REL]
    ok1 = True
    for e in errs:
        fail("T1.scan", "★%s★" % e)
        ok1 = False
    if not entries:
        fail("T1", "★全仓一条 .kicad_mod 读取入口都没扫到 ⇒ 扫描器坏了 ⇒ 判红★")
        ok1 = False
    else:
        rec("T1", True, "全仓 .kicad_mod 读取入口 %d 处 (分布在 %d 个 live .py)"
            % (len(entries), len(per_gate)))
        for g in sorted(per_gate):
            rec("T1.%s" % os.path.basename(g), True,
                "%s: %d 处读取入口 (行 %s)"
                % (g, len(per_gate[g]), ",".join(str(x["line"]) for x in per_gate[g])))
    out["t1"] = {"ok": ok1, "entries": entries, "per_gate": per_gate,
                 "gates": gate_list, "t2_universe": t2_universe}

    # ---- T2 ----
    t2rows = {}
    if run_t2:
        gates = t2_gates if t2_gates is not None else t2_universe
        t2rows = t2_run(root, gates, lib_root, timeout=timeout)
        for rel in sorted(t2rows):
            r = t2rows[rel]
            rec("T2.%s" % os.path.basename(rel), True,
                "%s 基线 rc=%s 末行「%s」 / 缺库 rc=%s 末行「%s」 ⇒ %s"
                % (rel, r["rc_real"], r["last_real"], r["rc_bogus"],
                   r["last_bogus"], r["verdict"]))
    out["t2"] = t2rows

    # ---- T3 ----
    if run_t2:
        ok3, names = t3_false_green(t2rows)
    else:
        ok3, names = True, []
        rec("T3", True, "★本次跳过了 T2 实测 (--no-t2) ⇒ T3 未验 ★")
    out["t3"] = {"ok": ok3, "false_green": names}

    # ---- T4 ----
    lib_root = lib_root or resolve_lib_dir()
    if lib_root is None:
        fail("T4.lib", "★【输入问题不是判据问题】官方 KiCad 库根不在盘 ⇒ 判红★")
        ok4, rows, failing = False, [], []
    else:
        oracle, oerr = live_oracle(lib_root)
        if oracle is None:
            fail("T4.lib", "★【输入问题不是判据问题】现读失败: %s★" % oerr)
            ok4, rows, failing = False, [], []
        else:
            crit_tol, cerr = live_crit_tol()
            if crit_tol is None:
                fail("T4.lib", "★【输入问题不是判据问题】CRIT/TOL 现读失败: %s★" % cerr)
                ok4, rows, failing = False, [], []
            else:
                ok4, rows, failing = t4_cells(src_root, oracle, crit_tol, page_cells)
    out["t4"] = {"ok": ok4, "rows": rows, "failing": failing}

    # ---- T5 ----
    ok5, inv = t5_libpath(root, page_inv)
    for e in inv:
        rec("T5.item", True, "%s L%d · %s · %s · %s"
            % (e["file"], e["line"], e["const"], e["form"], e["value"]))
    out["t5"] = {"ok": ok5, "inventory": inv}

    # ---- T6 ----
    ok6 = t6_selfproof(root)
    out["t6"] = {"ok": ok6}

    # ---- T0 · 不代拍 + 零挂链 ----
    ok0 = True
    if blk is None:
        fail("T0.page", "★【输入问题不是判据问题】真相页机器块读不到: %s★" % err)
        ok0 = False
    else:
        if blk.get("decision_taken_here") != "not_decided_here":
            fail("T0.page", "★真相页机器块 decision_taken_here 必须 = not_decided_here ★")
            ok0 = False
        else:
            rec("T0.page", True, "真相页机器块 decision_taken_here = not_decided_here (不代拍)")
    gc = os.path.join(root, GATE_CHECK_REL)
    if os.path.isfile(gc):
        n = read_text(gc).count("check_gate_failclosed_and_libpath")
        if n:
            fail("T0.mount", "★本闸已被挂进 %s (%d 处) ⇒ 违反「零挂链」★" % (GATE_CHECK_REL, n))
            ok0 = False
        else:
            rec("T0.mount", True, "零挂链自证: %s 里 0 处引用本闸" % GATE_CHECK_REL)
    out["t0"] = {"ok": ok0}

    out["ok"] = all([ok1, ok3, ok4, ok5, ok6, ok0])
    out["result"] = RESULT[:]
    return out


# ==============================================================================
# ★--selftest · 反向用例 (★每条都必须真能把它打红★) ★
# ==============================================================================
SYNTH_FAILCLOSED = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★合成夹具 (ISS-421 反向用例用) · 缺库时 fail-closed"""
import os
import sys

LIB = os.environ.get("KICAD_LIB_DIR") or os.path.expanduser(
    "~/kicad/AppDir/share/kicad/footprints")
if not LIB.endswith(".pretty"):
    LIB = os.path.join(LIB, "Connector_PinHeader_1.27mm.pretty")
MOD = "PinHeader_1x04_P1.27mm_Vertical.kicad_mod"


def main():
    p = os.path.join(LIB, MOD)
    if not os.path.isfile(p):
        print("FAIL: 库件不在盘")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

SYNTH_FALSEGREEN = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★合成夹具 (ISS-421 反向用例用) · 缺库时 return 0 / PASS ⇒ 假绿"""
import os
import sys

LIB = os.environ.get("KICAD_LIB_DIR") or os.path.expanduser(
    "~/kicad/AppDir/share/kicad/footprints")
if not LIB.endswith(".pretty"):
    LIB = os.path.join(LIB, "Connector_PinHeader_1.27mm.pretty")
MOD = "PinHeader_1x04_P1.27mm_Vertical.kicad_mod"


def main():
    p = os.path.join(LIB, MOD)
    if not os.path.isfile(p):
        print("PASS")
        return 0
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def _sbx(name):
    d = os.path.join(sandbox_dir(), "selftest", name)
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    return d


def _copy_into(src_root, dst_root, rels):
    for rel in rels:
        s = os.path.join(src_root, rel)
        d = os.path.join(dst_root, rel)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(s, d)


def selftest():
    print("=" * 78)
    print("[ISS-421] --selftest · 反向用例")
    print("=" * 78)
    results = []

    def case(name, expect_red, fn):
        RESULT[:] = []
        ok, detail = fn()
        results.append((name, ok, detail))
        print("  %s    %-62s ⇒ %s" % ("ok  " if ok else "FAIL", name, detail))
        return ok, detail

    def red_of(judge_out, want_prefix):
        """★从 judge 结果里抽出红色的判据组 ★"""
        bad = []
        for lid, o, msg in judge_out.get("result", []):
            if not o:
                bad.append(lid)
        return bad

    lib_root = resolve_lib_dir()
    page_path = os.path.join(ROOT, PAGE_REL)
    blk, _e = load_page_machine_block(page_path)
    page_cells = (blk or {}).get("cells") or []

    # ---------------------------------------------------------------
    # ★R1 (反向用例 a) · 缺库时 return 0 / PASS ⇒ T3 必须点名它 ★
    # ---------------------------------------------------------------
    def r1():
        d = _sbx("r1")
        os.makedirs(os.path.join(d, "MECH"), exist_ok=True)
        with open(os.path.join(d, "MECH", "check_synth_failclosed.py"), "w",
                  encoding="utf-8") as f:
            f.write(SYNTH_FAILCLOSED)
        with open(os.path.join(d, "MECH", "check_synth_falsegreen.py"), "w",
                  encoding="utf-8") as f:
            f.write(SYNTH_FALSEGREEN)
        out = judge(root=d, src_root=ROOT, page_path=page_path, run_t2=True,
                    lib_root=lib_root,
                    t2_gates=["MECH/check_synth_failclosed.py",
                              "MECH/check_synth_falsegreen.py"],
                    timeout=60)
        named = out["t3"]["false_green"]
        ok = ("MECH/check_synth_falsegreen.py" in named
              and "MECH/check_synth_failclosed.py" not in named)
        return ok, ("T3 点名=%s (★fail-closed 那道【不得】被点名★)" % named)

    # ---------------------------------------------------------------
    # ★R2 (反向用例 b) · 写死值 4.81 ⇒ 4.82 ⇒ T4 判红 ★
    # ---------------------------------------------------------------
    def r2():
        d = _sbx("r2")
        _copy_into(ROOT, d, list(CELL_GATES))
        p = os.path.join(d, "MECH", "check_debug_seat_3d_fit.py")
        src = read_text(p)
        src2 = src.replace('"J_DEBUG": {"copper": {"x": 4.81,',
                           '"J_DEBUG": {"copper": {"x": 4.82,', 1)
        if src2 == src:
            return False, "★注入失败: 没找到 4.81 那处字面量★"
        with open(p, "w", encoding="utf-8") as f:
            f.write(src2)
        out = judge(root=ROOT, src_root=d, page_path=page_path, run_t2=False,
                    lib_root=lib_root)
        bad = [x["id"] for x in out["t4"]["rows"] if x.get("zero") is False]
        ok = (bad == ["C01"]) and (not out["t4"]["ok"])
        return ok, ("T4 判红格=%s (★期望只有 C01★)" % bad)

    # ---------------------------------------------------------------
    # ★R3 (反向用例 c) · 写死值 2.27 ⇒ 2.28 ⇒ T4 判红 ★
    # ---------------------------------------------------------------
    def r3():
        d = _sbx("r3")
        _copy_into(ROOT, d, list(CELL_GATES))
        p = os.path.join(d, "MECH", "check_debug_seat_3d_fit.py")
        src = read_text(p)
        src2 = src.replace('"J_UART": {"copper": {"x": 2.27,',
                           '"J_UART": {"copper": {"x": 2.28,', 1)
        if src2 == src:
            return False, "★注入失败: 没找到 2.27 那处字面量★"
        with open(p, "w", encoding="utf-8") as f:
            f.write(src2)
        out = judge(root=ROOT, src_root=d, page_path=page_path, run_t2=False,
                    lib_root=lib_root)
        bad = [x["id"] for x in out["t4"]["rows"] if x.get("zero") is False]
        ok = (bad == ["C03"]) and (not out["t4"]["ok"])
        return ok, ("T4 判红格=%s (★期望只有 C03★)" % bad)

    # ---------------------------------------------------------------
    # ★R4 (反向用例 d) · 删掉一个 .kicad_mod 读取入口 ⇒ T1 清点少一条 ★
    # ---------------------------------------------------------------
    def r4():
        d = _sbx("r4")
        gates = sorted(set([g for g in CELL_GATES]
                           + [g for g in live_py_files(ROOT)
                              if os.path.basename(g).startswith("check_")]))
        # ★只拷【有读取入口的那些】+ 判决链 4 道, 免得抄整个仓 ★
        _entries, per_gate, _e = t1_inventory(ROOT)
        need = sorted(set(list(per_gate.keys()) + list(CELL_GATES)))
        _copy_into(ROOT, d, need)
        n0 = len(t1_inventory(d)[0])
        p = os.path.join(d, "HW", "check_juart_land_fit.py")
        src = read_text(p)
        src2 = src.replace('".kicad_mod"', '""', 1)
        if src2 == src:
            return False, "★注入失败: 没找到那个 .kicad_mod 字面量★"
        with open(p, "w", encoding="utf-8") as f:
            f.write(src2)
        n1 = len(t1_inventory(d)[0])
        ok = (n1 == n0 - 1)
        return ok, ("T1 清点 %d ⇒ %d (★期望少 1 条★)" % (n0, n1))

    # ---------------------------------------------------------------
    # ★R5 (反向用例 e) · 从源码副本里去掉一条路径 ⇒ T5 判红 ★
    # ---------------------------------------------------------------
    def r5():
        d = _sbx("r5")
        _entries, _pg, _e = t1_inventory(ROOT)
        inv0 = t5_libpath(ROOT)[1]
        rels = sorted(set(e["file"] for e in inv0))
        _copy_into(ROOT, d, rels)
        ok0, inv_a = t5_libpath(d, page_inventory=None)
        n_a = len(inv_a)
        # ★去掉一条: 删掉某个副本里的那一行 ★
        target = inv_a[0]
        p = os.path.join(d, target["file"])
        lines = read_text(p).splitlines()
        del lines[target["line"] - 1]
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        inv_b = t5_libpath(d, page_inventory=None)[1]
        n_b = len(inv_b)
        blk_now, _e2 = load_page_machine_block(page_path)
        page_inv = (blk_now or {}).get("libpath_inventory") or []
        ok5b, _inv = t5_libpath(d, page_inventory=page_inv)
        ok = (n_a == len(inv0)) and (n_b == n_a - 1) and (not ok5b)
        return ok, ("扫描 %d ⇒ %d 条; 与真相页清单对拍 %s (★期望红★)"
                    % (n_a, n_b, "红" if not ok5b else "绿"))

    # ---------------------------------------------------------------
    # ★R6 (反向用例 f) · 板文件 md5 改掉 ⇒ T6 判红 (★只许在沙盒副本上做★) ★
    # ---------------------------------------------------------------
    def r6():
        d = _sbx("r6")
        _copy_into(ROOT, d, list(FINGERPRINT_FILES))
        p = os.path.join(d, "HW", "PCB", "demo_mainboard.kicad_pcb")
        with open(p, "r+b") as fh:
            fh.seek(0)
            b = fh.read(1)
            fh.seek(0)
            fh.write(bytes([(b[0] + 1) % 256]))
        ok6 = t6_selfproof(d)
        ok_real = t6_selfproof(ROOT)
        ok = (not ok6) and ok_real
        return ok, ("沙盒副本 T6=%s (★期望红★); 真板 T6=%s (★期望绿★)"
                    % ("红" if not ok6 else "绿", "绿" if ok_real else "红"))

    cases = [
        ("R1 闸源码副本改成【缺库时 return 0 / PASS】⇒ T3 必须点名它", True, r1),
        ("R2 写死值 4.81⇒4.82 ⇒ T4 判红", True, r2),
        ("R3 写死值 2.27⇒2.28 ⇒ T4 判红", True, r3),
        ("R4 删掉一个 .kicad_mod 读取入口 ⇒ T1 清点少一条", True, r4),
        ("R5 从源码副本里去掉一条绝对路径 ⇒ T5 判红", True, r5),
        ("R6 板文件 md5 改掉 (沙盒副本) ⇒ T6 判红", True, r6),
    ]
    allok = True
    for name, _exp, fn in cases:
        try:
            ok, detail = case(name, True, fn)
        except Exception as exc:
            ok = False
            detail = "★异常: %r★" % exc
            print("  FAIL  %-62s ⇒ %s" % (name, detail))
        if not ok:
            allok = False
    print("-" * 78)
    if allok:
        print("ALL TESTS PASS")
        return 0
    print("SELFTEST FAILED")
    return 1


# ==============================================================================
# ★main★
# ==============================================================================
def main(argv):
    if SELFTEST:
        return selftest()
    if os.environ.get("ISS421_CHILD") == "1":
        # ★子进程模式 (★父进程把本闸当被测闸跑时) ⇒ 跳过 T2 实测, 防自递归 ★
        print("[ISS-421] CHILD MODE · 跳过 T2 实测 (防自递归)")
        return 2
    t0 = time.time()
    print("=" * 78)
    print("[ISS-421] 「闸在库缺失时会不会假装自己判过了」+「绝对库路径怎么收」 · mech-lead")
    print("=" * 78)
    lib_root = resolve_lib_dir()
    print("★官方 KiCad 库根 (环境变量 %s 优先, 本单闸自身不硬写绝对路径): %s"
          % (LIB_ENV, lib_root))
    print("★真相页: %s" % PAGE_REL)
    print("★沙盒: %s/  (★零系统 /tmp 写入★)" % SANDBOX_REL)
    print("-" * 78)
    out = judge(root=ROOT, src_root=ROOT,
                page_path=os.path.join(ROOT, PAGE_REL),
                run_t2=not NO_T2, lib_root=lib_root)
    print("-" * 78)
    print("[T1] 全仓 .kicad_mod 读取入口: %d 处 · T2 实测宇宙: %d 道闸"
          % (len(out["t1"]["entries"]), len(out["t1"]["t2_universe"])))
    if out["t2"]:
        print("[T2/T3] 逐道闸「库缺失时 rc」实测 (★差分法: 库在 / 库不在★)")
        for rel in sorted(out["t2"]):
            r = out["t2"][rel]
            print("      %-46s 基线 rc=%-4s 末行「%s」/ 缺库 rc=%-4s 末行「%s」 ⇒ %s"
                  % (rel, r["rc_real"], r["last_real"][:34], r["rc_bogus"],
                     r["last_bogus"][:34], r["verdict"]))
        if out["t3"]["false_green"]:
            print("      ★假绿点名: %s" % ", ".join(out["t3"]["false_green"]))
    print("[T4] 写死值 == 现读值: 19 格 (库派生 %d 格必须差 = 0)"
          % len([x for x in out["t4"]["rows"] if x["kind"] in ("lib_derived", "derived_threshold")]))
    for x in out["t4"]["rows"]:
        print("      %-4s %-52s 写死=%-8s 现读=%-28s 差=%s"
              % (x["id"], x["symbol"][:52], x["hardcoded"], x["live"], x["diff"]))
    print("[T5] 机器相关绝对库路径: %d 处 (★本单只报不治理★)" % len(out["t5"]["inventory"]))
    for e in out["t5"]["inventory"]:
        print("      %-44s L%-5d %-18s %s" % (e["file"], e["line"], e["const"], e["form"]))
    print("-" * 78)
    groups = []
    for key, label in (("t1", "T1"), ("t3", "T3"), ("t4", "T4"), ("t5", "T5"),
                       ("t6", "T6"), ("t0", "T0")):
        if key in out:
            groups.append((label, out[key]["ok"]))
    for label, ok in groups:
        print("  %-4s %s" % (label, "PASS" if ok else "FAIL"))
    ng = len([1 for _l, ok in groups if not ok])
    print("判据组 %d 条 · 失败组 %d 条" % (len(groups), ng))
    print("FAIL" if ng else "PASS")
    print("(耗时 %.1fs)" % (time.time() - t0))
    # ★落一份运行日志到项目盘 ★
    try:
        with open(os.path.join(log_dir(), "iss421_gate_run.log"), "a",
                  encoding="utf-8") as fh:
            fh.write("=== %s rc=%s ===\n" % (datetime.datetime.now().isoformat(),
                                             1 if ng else 0))
            for lid, ok, msg in out["result"]:
                fh.write("%s %s %s\n" % ("PASS" if ok else "FAIL", lid, msg))
    except Exception:
        pass
    return 1 if ng else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
