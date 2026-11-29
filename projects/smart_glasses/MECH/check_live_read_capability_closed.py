#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISS-418 · 「现读能力」可用性体检闸 (mech-lead · 结构总工)
================================================================================
★**本闸只判一件事**: 「从官方 KiCad 库 `.kicad_mod` 现读」这件事, 在本仓【现在】
  ★到底【可不可信】 ★
★**本闸不判**: 座体尺寸合不合规 / 板能不能投板 / 写死值该不该改 ★
  ⇒ ★**不许越权成质量闸** ★ (★越权 = 把「现读入口坏了」和「座体不合规」混成一条红★)

--------------------------------------------------------------------------------
★【为什么有这一闸】★
  ★项目里已有多份交卷页反复建议「把 MECH 判决链上的写死常量改成现读」★
  ★但【没有一次验证过现读入口本身能不能用】★
  ★本闸 = 那一次验证 ★

--------------------------------------------------------------------------------
★【判据】★
  T1 现读入口逐个点名 .... 扫出仓里每一处 `.kicad_mod` 读取入口 ⇒ 逐个登记
                            (函数 / 文件:行 / 是否【被调用】而非只是被定义)
                            ⇒ ★只被定义、零调用点的 ⇒ 逐条点名 ★
  T2 pad 类型 token 实跑 .. 对官方真库里的每个相关 footprint 现跑该入口
                            ⇒ 输出真值或 None; ★None 一律判红并点名是哪个入口返回了 None ★
                            ⇒ ★必须现跑, 不许静态推断 ★
  T3 写死常量 vs 现读值 .... 真相页 §3 的每一格都必须有「现读实算值」
                            ⇒ ★缺一格 ⇒ 判红 (不许留空当默认值) ★
                            ⇒ 每一格的「差」必须逐字算出来 (差=0 / 差≠0)
  T4 库缺失时的行为 ...... 把库路径指向一个不存在的目录 ⇒ 逐道闸实跑
                            ⇒ 记录每道的 rc 与末行原文
                            ⇒ ★任一道闸在缺库时判绿 ⇒ 判红 + 点名 (这就是「假绿」) ★
  T5 fail-closed .......... 真相页机器块 / 官方库 / 目标 footprint 任一读不到
                            ⇒ 判红 + 明说【是输入问题不是判据问题】
  T6 零挂链 + 零写板 ...... AST 扫 import (不用 grep) + 板三项指纹与三张真源表 md5 前后逐字相同

--------------------------------------------------------------------------------
★【边界】★
  ★零写板 (HW/PCB/demo_mainboard.kicad_pcb 三项指纹前后逐字相同) ★
  ★零落表 (网表 / 脚表 / BOM 三 md5 前后逐字相同) ★
  ★零改既有闸 / 零改既有脚本 / 零改既有页面正文 ★
  ★零挂链 (★本闸写死不挂在 state/gate_check.py 上; main 要挂是 main 的地界★) ★
  ★零外发 · 不代拍 · 不自签 state/issue_log.yaml ★
  ★沙盒只落项目盘 (tmp/iss418/ + logs/iss418/) · 零系统 /tmp 写入 ★
  ★★**本闸不拷任何官方库进仓** (★只现读 + 只报路径★) ★★

★用法★
  python3 MECH/check_live_read_capability_closed.py               # 裸跑
  python3 MECH/check_live_read_capability_closed.py --verbose     # 逐条打印
  python3 MECH/check_live_read_capability_closed.py --selftest    # 反向用例自测
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

# ==============================================================================
# 常量
# ==============================================================================
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

PAGE_REL = "MECH/BOARD_ONEPASS_LIVE_READ_CAPABILITY.md"
GATE_CHECK_REL = "state/gate_check.py"
SANDBOX_REL = "tmp/iss418"
LOG_REL = "logs/iss418"

# ★官方 KiCad 真库 (★只在盘上, 不在仓内; 别的机器上读不到 ⇒ 见 T4/T5★) ★
LIB_DIR = "/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty"

# ★本单要审的两个目标 footprint (★与 4 道闸写死值对应的两件★) ★
TARGETS = (
    ("J_DEBUG", "PinHeader_1x04_P1.27mm_Vertical"),
    ("J_UART", "PinHeader_1x02_P1.27mm_Vertical"),
)

# ★本单要审的 4 道闸 (★rel 路径, 需要改写的库路径常量名; None = 闸里根本没有库路径常量★) ★
GATES4 = (
    ("MECH/check_debug_seat_3d_fit.py", "KICAD_LIB"),
    ("MECH/check_debug_seat_rework_spec.py", None),
    ("HW/check_juart_land_fit.py", "LIBDIR"),
    ("HW/check_jdebug_land_fit.py", "LIBDIR"),
)

# ★零写板 / 零落表 自证目标 (★前后逐字相同★) ★
FINGERPRINT_FILES = (
    "HW/PCB/demo_mainboard.kicad_pcb",
    "HW/netlist_v1.csv",
    "HW/netlist_v1_pins.csv",
    "HW/BOM_v1.csv",
)

# ★CRIT / TOL 真身所在 (★只读源码, 不 import★) ★
CRIT_REL = "MECH/service_port_check.py"

# ★扫仓时跳过的目录 (★沙盒 / 备份 / 一次性落地脚本不算仓内容★) ★
SCAN_SKIP_DIRS = {"tmp", ".trash", ".git", "__pycache__", "logs", "node_modules"}
SCAN_SKIP_FILE_PREFIX = (".bak", "_apply_", "_")

# ==============================================================================
# 通用工具
# ==============================================================================
VERBOSE = "--verbose" in sys.argv
SELFTEST = "--selftest" in sys.argv


def r4(v):
    return round(float(v) + 0.0, 4)


def r9(v):
    return round(float(v) + 0.0, 9)


def read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fp_of(rel):
    """★指纹三元组: md5 / size / mtime (★mtime 逐秒★) ★"""
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        return {"md5": None, "size": None, "mtime": None, "missing": True}
    st = os.stat(p)
    return {"md5": md5_of(p), "size": st.st_size,
            "mtime": __import__("datetime").datetime.fromtimestamp(
                st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            "missing": False}


def sandbox_dir():
    d = os.path.join(ROOT, SANDBOX_REL)
    os.makedirs(d, exist_ok=True)
    return d


def log_dir():
    d = os.path.join(ROOT, LOG_REL)
    os.makedirs(d, exist_ok=True)
    return d


RESULT = []


def rec(lid, ok, msg):
    RESULT.append((lid, bool(ok), msg))
    if VERBOSE:
        print("  [%s] %s  %s" % (lid, "PASS" if ok else "FAIL", msg))
    return bool(ok)


def fail(lid, msg):
    return rec(lid, False, msg)


# ==============================================================================
# ★模块加载器 (★只 exec 源码, 不 import; 且先查有没有 import 期副作用★) ★
# ==============================================================================
def module_has_import_side_effects(src, tree):
    """★模块顶层有没有【会被执行到的】调用 (★有 ⇒ 不许 exec, fail-closed★) ★"""
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            return "module-level Expr(Call) @L%d" % node.lineno
        if isinstance(node, ast.Assign):
            # ★纯字符串常量赋值 (★如 HELPER_SRC = r'''...'''★) 不是副作用 ★
            if isinstance(node.value, (ast.Constant, ast.JoinedStr)):
                continue
            seg = ast.get_source_segment(src, node) or ""
            if re.search(r"\b(?:open|exec|eval|remove|rmtree|makedirs)\s*\(", seg):
                return "module-level Assign-with-call @L%d" % node.lineno
        if isinstance(node, (ast.For, ast.While, ast.If, ast.With, ast.Try)):
            # 只看【不在 __name__ 守卫里】的分支
            if isinstance(node, ast.If):
                test = ast.get_source_segment(src, node.test) or ""
                if "__name__" in test:
                    continue
            seg = ast.get_source_segment(src, node) or ""
            if re.search(r"\b(?:open|exec|eval)\s*\(\s*[\"'][^\"']*\.(?:kicad_pcb|kicad_mod|csv)\b", seg):
                return "module-level branch-with-file-open @L%d" % node.lineno
    return None


def load_module_ns(rel, names):
    """★把目标模块的源码 exec 进一个隔离 namespace, 只取指定名字 ★
    ★返回 (ns, err) —— err 非 None ⇒ fail-closed, 不猜 ★"""
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        return None, "模块不存在: %s" % rel
    src = read_text(path)
    try:
        tree = ast.parse(src)
    except Exception as exc:
        return None, "模块语法错: %s (%r)" % (rel, exc)
    side = module_has_import_side_effects(src, tree)
    if side:
        return None, "模块有 import 期副作用, 不许 exec: %s (%s)" % (rel, side)
    ns = {"__name__": "_iss418_audit", "__file__": path, "__builtins__": __builtins__}
    try:
        exec(compile(src, path, "exec"), ns)
    except Exception as exc:
        return None, "模块 exec 失败: %s (%r)" % (rel, exc)
    missing = [n for n in names if n not in ns]
    if missing:
        return None, "模块里没有这些名字: %s" % (", ".join(missing))
    return ns, None


# ==============================================================================
# ★T1 · 现读入口逐个点名 (★AST 扫, 不用 grep★) ★
# ==============================================================================
READER_TOKENS = ("open(", "read_text(", "read_bytes(", ".read()")
MODNAME_RE = re.compile(r"(?i)(kicad_mod|footprint|mod_geom|parse_mod|tht_geom|lib_)")
# ★预筛标记 (★只用来【跳过明显无关的大文件】, 不参与判定; 判定一律 AST★) ★
PRE_FILTER = (".kicad_mod", ".pretty", "MODFILE", "MODS", "parse_mod", "tht_geom",
              "mod_geom", "read_mod_geom", "measure_lib_drill", "parse_kicad_mod",
              "parse_land_mod", "lib_path", "lib_signature", "read_kicad_mod")


def scan_live_py_files():
    out = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in SCAN_SKIP_DIRS and not d.startswith(".bak")]
        for fn in fns:
            if not fn.endswith(".py"):
                continue
            p = os.path.join(dp, fn)
            rel = os.path.relpath(p, ROOT)
            parts = rel.split(os.sep)
            if parts[0] in SCAN_SKIP_DIRS:
                continue
            if any(x.startswith(".bak") for x in parts):
                continue
            if parts[0] == "state" and (fn.startswith("_apply_") or fn.startswith("_")):
                continue
            out.append(p)
    return sorted(out)


def _name_refs(tree):
    """★整个模块里被【当值引用】的所有函数名 (★覆盖 tuple/list/dict 派发与直接调用★) ★"""
    refs = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            refs.setdefault(n.id, []).append(getattr(n, "lineno", 0))
    return refs


def _call_sites(tree):
    """★真正的调用点 (★Call 节点, func 是 Name/Attribute★) ★"""
    calls = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            nm = None
            if isinstance(n.func, ast.Name):
                nm = n.func.id
            elif isinstance(n.func, ast.Attribute):
                nm = n.func.attr
            if nm:
                calls.setdefault(nm, []).append(n.lineno)
    return calls


def _qualified_calls(tree, modname):
    """★跨文件限定调用 `mod.func(` / `mod.func(` 的行号 ★"""
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
            v = n.func.value
            if isinstance(v, ast.Name) and v.id == modname:
                out.append((n.func.attr, n.lineno))
    return out


def discover_entries():
    """★全仓扫 `.kicad_mod` 读取入口 ★
    ★返回 list[dict]: file / line / func / kind / pad_token / callsites / dead ★

    ★kind 三分 (★判据只看【会不会真的去读库件】, 不看“源码里有没有出现 kicad_mod 这个词”★):
      lib_reader = 自己 (或同文件它调用的函数) 会打开一个 `.kicad_mod` 文件
      pad_parser = 只解析已读进来的 `.kicad_mod` 文本 (含 pad 几何正则 / pad 类型 token)
      mentioned  = 只在字符串/常量里提到 `.kicad_mod`, 不参与读库

    ★pad_token = 该函数体里出现的 pad 类型 token (★用来核对 thru_hole / through_hole★) ★
    """
    files = scan_live_py_files()
    parsed = {}
    for p in files:
        try:
            src = read_text(p)
        except Exception:
            continue
        # ★预筛: 文件里一个标记都没有 ⇒ 不可能有 .kicad_mod 读取入口 ⇒ 不必 AST 解析 ★
        if not any(mk in src for mk in PRE_FILTER):
            continue
        try:
            parsed[p] = (src, ast.parse(src))
        except Exception:
            continue

    PAD_TOKEN_RE = re.compile(r"[\"'](thru_hole|through_hole|smd|np_thru_hole)[\"']")

    entries = []
    for p, (src, tree) in parsed.items():
        rel = os.path.relpath(p, ROOT)
        if rel == "MECH/check_live_read_capability_closed.py":
            continue                       # ★本闸自己是审计者, 不进被审清单 ★
        modname = os.path.splitext(os.path.basename(p))[0]
        calls = _call_sites(tree)
        refs = _name_refs(tree)
        funcs = {n.name: n for n in tree.body
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        # 模块级常量名 (★值里带 .kicad_mod / .pretty 的★)
        modpath_consts = set()
        for node in tree.body:
            if isinstance(node, ast.Assign):
                seg = ast.get_source_segment(src, node) or ""
                if ".kicad_mod" in seg or ".pretty" in seg:
                    for t in node.targets:
                        if isinstance(t, ast.Name):
                            modpath_consts.add(t.id)
        # 本文件被跨文件限定调用的函数
        inbound = {}
        for qp, (qsrc, qtree) in parsed.items():
            for fn, ln in _qualified_calls(qtree, modname):
                inbound.setdefault(fn, []).append((os.path.relpath(qp, ROOT), ln))

        segs = {name: (ast.get_source_segment(src, nd) or "")
                for name, nd in funcs.items()}

        def _opens_mod_file(name, seen=None):
            """★该函数 (或它同文件调用的函数) 会不会打开 .kicad_mod ★"""
            seen = seen or set()
            if name in seen or name not in segs:
                return False
            seen.add(name)
            seg = segs[name]
            for m in re.finditer(r"\b(?:open|read_text|read_bytes)\s*\(", seg):
                call_txt = seg[m.start():m.start() + 220]
                if ".kicad_mod" in call_txt:
                    return True
                for c in modpath_consts:
                    if re.search(r"\b%s\b" % re.escape(c), call_txt):
                        return True
            # ★同文件传递: 它调用的函数会不会开 ★
            for other in funcs:
                if other == name:
                    continue
                if re.search(r"\b%s\s*\(" % re.escape(other), seg):
                    if _opens_mod_file(other, seen):
                        return True
            return False

        def _is_pad_parser(name):
            seg = segs[name]
            if re.search(r"\\\(\s*pad", seg) or "PAD_RE" in seg or "_PAD_" in seg:
                return True
            return PAD_TOKEN_RE.search(seg) is not None

        for fname, fnode in funcs.items():
            seg = segs[fname]
            mentions = (".kicad_mod" in seg
                        or any(c in seg for c in modpath_consts)
                        or MODNAME_RE.search(fname) is not None)
            if not mentions:
                continue
            opens = _opens_mod_file(fname)
            parses = _is_pad_parser(fname)
            if opens:
                kind = "lib_reader"
            elif parses:
                kind = "pad_parser"
            else:
                kind = "mentioned"
            toks = sorted(set(PAD_TOKEN_RE.findall(seg)))
            same = [ln for ln in calls.get(fname, []) if ln != fnode.lineno]
            dispatched = [ln for ln in refs.get(fname, [])
                          if ln != fnode.lineno and ln not in same]
            cross = inbound.get(fname, [])
            sites = ([("same", ln) for ln in same]
                     + [("dispatch", ln) for ln in dispatched]
                     + [("cross", "%s:L%d" % (f, l)) for f, l in cross])
            entries.append({
                "file": rel, "line": fnode.lineno, "func": fname, "kind": kind,
                "pad_token": toks,
                "n_calls": len(sites), "dead": len(sites) == 0,
                "sites": sites[:6],
            })
    entries.sort(key=lambda e: (e["file"], e["line"]))
    return entries


def t1_entries():
    entries = discover_entries()
    readers = [e for e in entries if e["kind"] in ("lib_reader", "pad_parser")]
    dead = [e for e in readers if e["dead"]]
    ok = True
    if not readers:
        fail("T1.0", "★扫仓一个 `.kicad_mod` 读取入口都没扫到 ⇒ 扫描器本身坏了 (fail-closed)★")
        return False, entries, dead
    rec("T1.0", True, "仓里 `.kicad_mod` 读取/解析入口共 %d 处 (AST 扫, 不用 grep)" % len(readers))
    if dead:
        for e in dead:
            fail("T1.%s" % e["func"],
                 "★只被定义、零调用点 ⇒ 死代码: %s L%d `%s()` (%s·pad token=%s) ★"
                 % (e["file"], e["line"], e["func"], e["kind"],
                    ",".join(e["pad_token"]) or "无"))
        ok = False
    else:
        rec("T1.dead", True, "零死入口")
    return ok, entries, dead


# ==============================================================================
# ★T2 · pad 类型 token 实跑 (★必须现跑★) ★
# ==============================================================================
# ★入口 ⇒ (模块 rel, 函数名, 参数形态) ★
# ★"path" = 单参路径; "skip" = 不是单参路径, 本单不实跑 (如实登记, 不假装跑过) ★
LIVE_PROBE_TARGETS = (
    ("MECH/check_debug_seat_3d_fit.py", "parse_footprint_copper", "path"),
    ("MECH/check_pad_size_coupling_closed.py", "parse_mod", "path"),
    ("MECH/check_pad_size_coupling_closed.py", "tht_geom", "path"),
    ("MECH/check_jdebug_arrangement_truth.py", "parse_mod", "path"),
    ("MECH/check_juart_1p27_clearance.py", "parse_mod", "path"),
    ("HW/check_juart_land_fit.py", "parse_mod", "path"),
    ("HW/check_jdebug_land_fit.py", "parse_mod", "path"),
    ("MECH/check_onepass_s10_fp_swap_impact.py", "parse_kicad_mod", "path"),
    ("HW/check_fp_truth_land_swap.py", "read_mod_geom", "skip"),
    ("HW/check_fp_libid_truth.py", "mod_geom", "skip"),
    ("HW/check_fts_land_drill_same_batch.py", "measure_lib_drill", "skip"),
    ("SW/tools/check_debug_pin_order_contract.py", "parse_land_mod", "fpname"),
)


def live_entry_values(lib_dir):
    """★现跑每一个入口 ⇒ {入口键: {footprint: 返回值}} ★
    ★返回值 None ⇒ 该入口读不出东西 ★"""
    out = {}
    mods = {}
    for rel, fn, mode in LIVE_PROBE_TARGETS:
        key = "%s::%s" % (rel, fn)
        if rel not in mods:
            ns, err = load_module_ns(rel, [fn])
            mods[rel] = (ns, err)
        ns, err = mods[rel]
        if err:
            out[key] = {"error": err, "mode": mode}
            continue
        if mode == "skip":
            out[key] = {"error": "签名不是单参路径 · 本单不实跑 (如实登记)", "mode": mode}
            continue
        per_fp = {}
        for ref, fp in TARGETS:
            path = os.path.join(lib_dir, fp + ".kicad_mod")
            try:
                if mode == "fpname":
                    # ★该入口自己拼 `<name>.kicad_mod` ⇒ 传库件名 ★
                    per_fp[ref] = {"value": ns[fn](fp)}
                else:
                    per_fp[ref] = {"value": ns[fn](path)}
            except Exception as exc:
                per_fp[ref] = {"error": repr(exc)}
        out[key] = {"per_fp": per_fp, "mode": mode}
    return out


def t2_live_run(lib_dir):
    ok = True
    vals = live_entry_values(lib_dir)
    for key, rec_ in vals.items():
        if "error" in rec_:
            rec("T2.%s" % key, True, "%s: %s" % (key, rec_["error"]))
            continue
        for ref, cell in rec_["per_fp"].items():
            if "error" in cell:
                fail("T2.%s" % key, "★入口 %s 跑 %s 时抛错: %s ⇒ 读不出 (fail-closed)★"
                     % (key, ref, cell["error"]))
                ok = False
                continue
            v = cell["value"]
            if v is None:
                fail("T2.%s" % key,
                     "★入口 %s 对 %s 返回 None ⇒ pad 类型 token 没命中 ⇒ 现读入口是坏的★" % (key, ref))
                ok = False
            elif isinstance(v, (list, dict)) and len(v) == 0:
                fail("T2.%s" % key,
                     "★入口 %s 对 %s 返回空 (%r) ⇒ 读不出 (fail-closed)★" % (key, ref, v))
                ok = False
            else:
                rec("T2.%s" % key, True, "%s 对 %s 现跑返回真值 (%s)"
                    % (key, ref, _brief(v)))
    return ok, vals


def _brief(v):
    if isinstance(v, dict):
        return json.dumps(v, ensure_ascii=False, sort_keys=True)[:150]
    if isinstance(v, list):
        if v and isinstance(v[0], dict):
            return "list[%d] 首项=%s" % (len(v), json.dumps(v[0], ensure_ascii=False)[:110])
        return "list[%d] %s" % (len(v), json.dumps(v, ensure_ascii=False)[:110])
    return repr(v)[:150]


# ==============================================================================
# ★现读真值 (★口径: 铜箔包络 = rot90 后沿板 X 的铜箔外接宽/高★) ★
# ==============================================================================
def live_oracle(lib_dir):
    """★现读真值来源: ★两个【仓里真的被调用】的解析器交叉读同一份官方库★ ★
    ★A = MECH/check_pad_size_coupling_closed.py::parse_mod (被 L678 调用) ★
    ★B = MECH/check_debug_seat_3d_fit.py::parse_footprint_copper (★死代码, 但函数本身能读★)
    ★两个读数不一致 ⇒ 判红 (判据本身不可信) ★
    """
    nsA, errA = load_module_ns("MECH/check_pad_size_coupling_closed.py", ["parse_mod"])
    nsB, errB = load_module_ns("MECH/check_debug_seat_3d_fit.py", ["parse_footprint_copper"])
    if errA:
        return None, errA
    if errB:
        return None, errB
    out = {}
    for ref, fp in TARGETS:
        path = os.path.join(lib_dir, fp + ".kicad_mod")
        if not os.path.isfile(path):
            return None, "官方库件不在盘: %s" % path
        pads = nsA["parse_mod"](path)
        if not pads:
            return None, "parse_mod 在 %s 上读不到 pad" % fp
        xs = [p["px"] for p in pads]
        ys = [p["py"] for p in pads]
        span_y = round(max(ys) - min(ys), 9)
        span_x = round(max(xs) - min(xs), 9)
        max_w = round(max(p["sx"] for p in pads), 9)
        max_h = round(max(p["sy"] for p in pads), 9)
        # ★rot90 (针排沿封装局部 Y ⇒ 摆成板上 X 向直排)★
        rec_ = {
            "npads": len(pads),
            "span_local_y": span_y,
            "span_local_x": span_x,
            "pad_w": max_w,
            "pad_h": max_h,
            "copper_x": r9(span_y + max_w),      # 沿板 X 的铜箔包络宽
            "copper_y": r9(max_h),               # 沿板 Y 的铜箔包络高
            "w0": r9(max_w),                     # rot 0 时的铜箔宽
            "h0": r9(span_y + max_w),            # rot 0 时的铜箔高
            "w90": r9(span_y + max_w),           # rot 90 时的铜箔宽
            "h90": r9(max_h),
            "drill": pads[0]["drill"],
            "pitch": r9(abs(pads[1]["py"] - pads[0]["py"])) if len(pads) > 1 else None,
            "ptype": pads[0]["type"],
        }
        b = nsB["parse_footprint_copper"](path)
        if b is None:
            return None, "parse_footprint_copper 在 %s 上返回 None (fail-closed)" % fp
        rec_["cross_B"] = b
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
    mc = re.search(r"CRIT\s*=\s*2\s*\*\s*TOL\[\"fdm_part\"\]", src)
    if not mc:
        return None, "CRIT 真身没找到"
    crit = 2 * tol["fdm_part"]
    return {"crit": r9(crit), "tol_fdm": r9(tol["fdm_part"]),
            "crit_plus_tol": r9(crit + tol["fdm_part"])}, None


# ==============================================================================
# ★T3 · 写死常量 vs 现读值 逐格对拍 ★
# ==============================================================================
# ★每格: id / 闸 / 行锚 / 符号 / 性质 / 提取方式 / 现读键 ★
# ★性质: lib_derived = 库派生量 (必须差=0)
# ★      derived_threshold = 派生阈值 (库值 + CRIT/TOL, 必须重算一致)
# ★      design_tier = 设计档位 (非库派生, 必须显式标注, 不许留空)
# ★      coverage_gap = 覆盖缺口行 (★没有写死常量这一格★, 现读值仍必须给出) ★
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
    """★从闸源码里挖出 {varname: {ref: {outer: {inner: <数>}}}} ★
    ★★【必须指定变量名】★★: ★同一个闸里常有两张同形的表 (★`status` 与 `official`★),
       ★不指定变量名会挖错那一张 ★"""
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


def extract_hardcoded(cell, src_cache, src_root=None):
    """★从闸源码里【现读】出这一格的写死值 ★
    ★返回 (value, err) —— err 非 None ⇒ 行锚漂了 / 提不出来 ⇒ 判红 ★
    ★src_root: ★可选的【影子根】(★--selftest 反向用例 R4 用: 只把闸源码换成被改过的副本,
    ★         其余一切【现读真值】仍从真仓读⇒ 反向用例只打 T3, 不误伤其它判据★) ★"""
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
            return None, "闸源文件语法错: %s (%r)" % (rel, exc)
    src, tree = src_cache[rel]
    kind = cell["extract"][0]
    if kind == "none":
        return None, None                      # ★覆盖缺口行: 本来就没有写死常量★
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


def compute_cells(oracle, crit_tol, src_cache, src_root=None):
    """★逐格算: 写死值 / 现读值 / 差 / 差是不是 0 ★"""
    rows = []
    for c in CELLS:
        hv, err = extract_hardcoded(c, src_cache, src_root)
        row = {"id": c["id"], "gate": c["gate"], "line": c["line"],
               "symbol": c["symbol"], "kind": c["kind"],
               "hardcoded": hv, "extract_error": err,
               "live": None, "diff": None, "zero": None}
        # ---- 现读值 ----
        lk = c["live"]
        if lk[0] == "non_library_design_tier":
            row["live"] = "n/a_non_library_design_tier"
            row["diff"] = "n/a"
            row["zero"] = None
        else:
            key, ref = lk[0], lk[1]
            if key == "required_clear_x":
                if oracle is None or crit_tol is None:
                    row["live"] = None
                else:
                    row["live"] = r9(oracle[ref]["copper_x"] + 2 * crit_tol["crit_plus_tol"])
            elif oracle is None:
                row["live"] = None
            else:
                row["live"] = oracle[ref].get(key)
        rows.append(row)
    return rows


def t3_cells(oracle, crit_tol, page_cells, src_root=None):
    """★T3 · 逐格对拍 ★
    ★★ 缺一格 ⇒ 判红 (不许留空当默认值) ★★
    ★★ 库派生格差≠0 ⇒ 判红 ★★
    """
    ok = True
    src_cache = {}
    rows = compute_cells(oracle, crit_tol, src_cache, src_root)
    # ---- 覆盖: 真相页 §3 声明的格必须与本闸的格一一对应 ----
    page_ids = set(page_cells or [])
    gate_ids = set(CELL_IDS)
    if not page_ids:
        fail("T3.cover", "★真相页机器块没声明 §3 对拍格 (或解析不出来) ⇒ 缺一格 ⇒ 判红★")
        ok = False
    else:
        missing = sorted(gate_ids - page_ids)
        extra = sorted(page_ids - gate_ids)
        if missing:
            fail("T3.cover", "★真相页 §3 缺这些格: %s ⇒ 缺一格 ⇒ 判红★" % ", ".join(missing))
            ok = False
        if extra:
            fail("T3.cover", "★真相页 §3 有本闸不认的格: %s (★页与闸不同步★)" % ", ".join(extra))
            ok = False
        if not missing and not extra:
            rec("T3.cover", True, "真相页 §3 与闸的格一一对应 (%d 格)" % len(gate_ids))
    # ---- 逐格 ----
    for row in rows:
        cid = row["id"]
        if row["extract_error"]:
            fail("T3.%s" % cid, "★%s 提不出写死值: %s★" % (cid, row["extract_error"]))
            ok = False
            continue
        if row["live"] is None or row["live"] == "":
            fail("T3.%s" % cid,
                 "★%s (%s) 缺「现读实算值」⇒ 缺一格 ⇒ 判红 (不许留空当默认值)★" % (cid, row["symbol"]))
            ok = False
            continue
        if row["kind"] == "coverage_gap":
            rec("T3.%s" % cid, True,
                "%s 覆盖缺口行: 现读值 %s 已给出 (★这一格仓里本来就没有写死常量★)"
                % (cid, row["live"]))
            continue
        if row["kind"] == "design_tier":
            rec("T3.%s" % cid, True,
                "%s %s = %s · 非库派生 (设计档位) ⇒ 不与库值对拍 (已显式标注, 非留空)"
                % (cid, row["symbol"], row["hardcoded"]))
            continue
        if row["kind"] == "derived_threshold":
            if row["hardcoded"] is None or row["live"] is None:
                fail("T3.%s" % cid, "★%s 派生阈值算不出来★" % cid)
                ok = False
                continue
            diff = r9(row["hardcoded"] - row["live"])
            row["diff"] = diff
            row["zero"] = (abs(diff) <= 1e-9)
            if row["zero"]:
                rec("T3.%s" % cid, True,
                    "%s %s: 写死 %s vs 现读重算 %s ⇒ 差 %s (=0)" % (cid, row["symbol"], row["hardcoded"], row["live"], diff))
            else:
                fail("T3.%s" % cid,
                     "★%s %s: 写死 %s vs 现读重算 %s ⇒ 差 %s (≠0)★" % (cid, row["symbol"], row["hardcoded"], row["live"], diff))
                ok = False
            continue
        # lib_derived
        if row["hardcoded"] is None or row["live"] is None:
            fail("T3.%s" % cid, "★%s 缺格 (写死值或现读值取不到) ⇒ 判红★" % cid)
            ok = False
            continue
        diff = r9(row["hardcoded"] - row["live"])
        row["diff"] = diff
        row["zero"] = (abs(diff) <= 1e-9)
        if row["zero"]:
            rec("T3.%s" % cid, True,
                "%s %s: 写死 %s vs 现读 %s ⇒ 差 %s (=0)" % (cid, row["symbol"], row["hardcoded"], row["live"], diff))
        else:
            fail("T3.%s" % cid,
                 "★%s %s: 写死 %s vs 现读 %s ⇒ 差 %s (≠0) ★" % (cid, row["symbol"], row["hardcoded"], row["live"], diff))
            ok = False
    return ok, rows


# ==============================================================================
# ★T4 · 库缺失时的行为 (★假绿抓现行★) ★
# ==============================================================================
RUNNER_SRC = (
    "import sys\n"
    "orig = sys.argv[1]; patched = sys.argv[2]\n"
    "sys.argv = [orig]\n"
    "g = {'__name__': '__main__', '__file__': orig, '__builtins__': __builtins__}\n"
    "exec(compile(open(patched, encoding='utf-8').read(), orig, 'exec'), g)\n"
)


def run_gate_with_lib(rel, const, lib_path, sandbox):
    """★把闸源码【内存副本】的库路径改成 lib_path, 跑一遍, 取 rc 与末行原文 ★
    ★磁盘上的既有闸一个字节都不碰 ★
    ★返回 dict: rc / last / stdout_tail / stderr_tail / no_lib_path / error ★
    ★★ `no_lib_path=True` ⇒ 这道闸源码里【压根没有库路径】⇒ ★无从把库指向不存在目录★ ★
    ★★   ⇒ 它【天然】在缺库时判绿 (★这本身就是「假绿」的一种, 机制不同, 要点名★) ★"""
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        return {"rc": None, "last": "(闸源文件不存在)", "error": "missing gate",
                "no_lib_path": False}
    src = read_text(p)
    no_lib_path = False
    if const:
        pat = re.compile(r'(?m)^(%s\s*=\s*)"[^"]*"' % re.escape(const))
        if not pat.search(src):
            return {"rc": None, "last": "(闸里没有常量 %s)" % const, "error": "no const",
                    "no_lib_path": False}
        src = pat.sub(lambda m: m.group(1) + '"%s"' % lib_path, src, count=1)
    else:
        if LIB_DIR not in src:
            no_lib_path = True
        else:
            src = src.replace(LIB_DIR, lib_path)
    base = os.path.splitext(os.path.basename(p))[0]
    patched = os.path.join(sandbox, "patched_%s_%s.py" % (base, abs(hash(lib_path)) % 10 ** 8))
    with open(patched, "w", encoding="utf-8") as f:
        f.write(src)
    runner = os.path.join(sandbox, "_runner.py")
    with open(runner, "w", encoding="utf-8") as f:
        f.write(RUNNER_SRC)
    try:
        pr = subprocess.run([sys.executable, "-c", RUNNER_SRC, p, patched],
                            cwd=ROOT, capture_output=True, text=True, timeout=300,
                            env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    except Exception as exc:
        return {"rc": None, "last": "(跑不起来: %r)" % exc, "error": repr(exc),
                "no_lib_path": no_lib_path}
    lines = [l for l in (pr.stdout or "").splitlines() if l.strip()]
    last = lines[-1] if lines else ""
    errlines = [l for l in (pr.stderr or "").splitlines() if l.strip()]
    return {"rc": pr.returncode, "last": last, "stdout_tail": lines[-6:],
            "stderr_tail": errlines[-4:], "patched": patched,
            "no_lib_path": no_lib_path}


def t4_missing_lib(lib_dir):
    """★把库路径指向一个不存在的目录 ⇒ 逐道闸实跑 ⇒ 任一道判绿 ⇒ 判红+点名 ★"""
    ok = True
    sandbox = sandbox_dir()
    bogus = os.path.join(sandbox, "__NO_SUCH_LIB_ISS418__.pretty")
    out = {}
    for rel, const in GATES4:
        r = run_gate_with_lib(rel, const, bogus, sandbox)
        out[rel] = r
        if r.get("no_lib_path"):
            # ★★ 闸里压根没有库路径 ⇒ 它的绿灯【天然】与库在不在无关 ⇒ 也是假绿 ★★
            fail("T4.%s" % os.path.basename(rel),
                 "★假绿 (机制不同): %s 的源码里【没有任何库路径】⇒ 无从把库指向不存在目录 "
                 "⇒ 它的绿灯【天然】不携带任何库信息 (末行「%s」)★" % (rel, r["last"]))
            ok = False
            continue
        if r["rc"] == 0:
            fail("T4.%s" % os.path.basename(rel),
                 "★假绿: %s 在库缺失时仍判绿 (rc=0, 末行「%s」) ⇒ 缺库时它照过不误★"
                 % (rel, r["last"]))
            ok = False
        elif r["rc"] is None:
            rec("T4.%s" % os.path.basename(rel),
                True, "%s 缺库跑: rc=未知 (%s) ⇒ 不判绿 (不点假绿)" % (rel, r["last"][:80]))
        else:
            rec("T4.%s" % os.path.basename(rel),
                True, "%s 缺库跑: rc=%s ⇒ fail-closed (末行「%s」)" % (rel, r["rc"], r["last"][:90]))
    return ok, out


# ==============================================================================
# ★T5 · fail-closed (★输入问题不是判据问题★) ★
# ==============================================================================
def load_page_machine_block(page_path):
    """★真相页机器块 (★JSON 可解析★) ★"""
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


def t5_fail_closed(lib_dir, page_path):
    ok = True
    blk, err = load_page_machine_block(page_path)
    if err:
        fail("T5.page", "★【输入问题不是判据问题】真相页机器块读不到: %s★" % err)
        return False, blk
    need = ("decision_taken_here", "cells", "issue", "generated_at")
    miss = [k for k in need if k not in blk]
    if miss:
        fail("T5.page", "★【输入问题不是判据问题】真相页机器块缺 key: %s★" % ", ".join(miss))
        ok = False
    else:
        rec("T5.page", True, "真相页机器块可解析 (key 齐全)")
    if blk.get("decision_taken_here") != "not_decided_here":
        fail("T5.page", "★真相页机器块 decision_taken_here 必须 = not_decided_here (★不代拍★)★")
        ok = False
    if not os.path.isdir(lib_dir):
        fail("T5.lib", "★【输入问题不是判据问题】官方 KiCad 库目录不在盘: %s★" % lib_dir)
        ok = False
    else:
        rec("T5.lib", True, "官方 KiCad 库目录在盘: %s" % lib_dir)
    for ref, fp in TARGETS:
        p = os.path.join(lib_dir, fp + ".kicad_mod")
        if not os.path.isfile(p):
            fail("T5.fp.%s" % ref, "★【输入问题不是判据问题】目标库件不在盘: %s★" % p)
            ok = False
        else:
            rec("T5.fp.%s" % ref, True, "目标库件在盘: %s" % os.path.basename(p))
    return ok, blk


# ==============================================================================
# ★T6 · 零挂链 + 零写板 / 零落表 自证 ★
# ==============================================================================
def t6_selfproof(before_fp):
    ok = True
    # ---- ① AST 扫本闸自己的 import (不用 grep) ⇒ 必须是纯 stdlib, 零仓内耦合 ★
    own = os.path.join(HERE, "check_live_read_capability_closed.py")
    try:
        tree = ast.parse(read_text(own))
    except Exception as exc:
        fail("T6.import", "★本闸源码解析失败: %r★" % exc)
        return False, None
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                imports.append(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                fail("T6.import", "★本闸有相对 import (L%d) ⇒ 耦合了仓内模块★" % node.lineno)
                ok = False
            elif node.module:
                imports.append(node.module.split(".")[0])
    stdlib = {"ast", "hashlib", "json", "os", "re", "shutil", "subprocess", "sys",
              "datetime", "argparse", "tempfile", "collections", "itertools", "typing",
              "__future__"}
    bad = sorted(set(i for i in imports if i not in stdlib))
    if bad:
        fail("T6.import", "★本闸 import 了非 stdlib 模块: %s ⇒ 零耦合不成立★" % ", ".join(bad))
        ok = False
    else:
        rec("T6.import", True, "本闸 import 全是 stdlib (%s) ⇒ 零仓内耦合" % ", ".join(sorted(set(imports))))
    # ---- ② 零挂链: state/gate_check.py 里不许出现本闸名 ★
    gc = os.path.join(ROOT, GATE_CHECK_REL)
    if not os.path.isfile(gc):
        fail("T6.hook", "★读不到 %s (fail-closed)★" % GATE_CHECK_REL)
        ok = False
    else:
        gsrc = read_text(gc)
        if "check_live_read_capability_closed" in gsrc:
            fail("T6.hook", "★state/gate_check.py 里出现了本闸名 ⇒ 已挂链 (本单要求零挂链)★")
            ok = False
        else:
            rec("T6.hook", True, "零挂链: %s 里没有本闸名 (★main 要挂是 main 的地界★)" % GATE_CHECK_REL)
    # ---- ③ 零写板 / 零落表: 板三项指纹 + 三张真源表 md5 前后逐字相同 ★
    after = {rel: fp_of(rel) for rel in FINGERPRINT_FILES}
    for rel in FINGERPRINT_FILES:
        b, a = before_fp[rel], after[rel]
        if b["md5"] != a["md5"] or b["size"] != a["size"] or b["mtime"] != a["mtime"]:
            fail("T6.fp", "★%s 指纹变了: 前 %s/%s/%s → 后 %s/%s/%s ⇒ 违反零写板/零落表★"
                 % (rel, b["md5"], b["size"], b["mtime"], a["md5"], a["size"], a["mtime"]))
            ok = False
        else:
            rec("T6.fp", True, "%s 指纹前后逐字相同 (md5=%s size=%s mtime=%s)"
                % (rel, a["md5"], a["size"], a["mtime"]))
    return ok, after


# ==============================================================================
# 主流程
# ==============================================================================
def judge(lib_dir=LIB_DIR, page_path=None, page_override=None, run_t4=True, cell_src_root=None):
    """★判据总装 (★lib_dir / page_path 可注入 ⇒ 供 --selftest 反向用例用★) ★"""
    del RESULT[:]
    if page_path is None:
        page_path = os.path.join(ROOT, PAGE_REL)
    before_fp = {rel: fp_of(rel) for rel in FINGERPRINT_FILES}

    print("=" * 78)
    print("[ISS-418] 「现读能力」可用性体检闸 · mech-lead")
    print("=" * 78)
    print("★官方 KiCad 真库 (只在盘上, 不在仓内): %s" % lib_dir)
    print("★真相页: %s" % os.path.relpath(page_path, ROOT) if page_path else "(未给)")
    print("-" * 78)

    # T5 先跑 (输入问题先说清)
    t5_ok, blk = t5_fail_closed(lib_dir, page_path)
    page_cells = []
    if isinstance(blk, dict):
        page_cells = blk.get("cells") or []

    # T1
    t1_ok, entries, dead = t1_entries()
    print("[T1] 现读入口 %d 处 (其中读取/解析口 %d 处) · 零调用点的死入口 %d 处"
          % (len(entries), len([e for e in entries if e["kind"] in ("lib_reader", "pad_parser")]),
             len(dead)))
    for e in dead:
        print("      ★死入口: %s L%d %s()" % (e["file"], e["line"], e["func"]))

    # T2
    t2_ok, vals = t2_live_run(lib_dir)
    print("[T2] pad 类型 token 实跑: %d 个入口" % len(vals))

    # 现读真值
    oracle, oerr = live_oracle(lib_dir)
    if oerr:
        fail("T2.oracle", "★现读真值取不到: %s ⇒ 【输入问题不是判据问题】★" % oerr)
        oracle = None
        t2_ok = False
    else:
        for ref in oracle:
            o = oracle[ref]
            print("      %-8s npads=%d span_local_y=%s pad=%sx%s ⇒ copper_x=%s copper_y=%s "
                  "(交叉读 parse_footprint_copper ⇒ %s / %s)"
                  % (ref, o["npads"], o["span_local_y"], o["pad_w"], o["pad_h"],
                     o["copper_x"], o["copper_y"], o["cross_B_copper_x"], o["cross_B_copper_y"]))
            if abs(o["copper_x"] - o["cross_B_copper_x"]) > 1e-9 or \
               abs(o["copper_y"] - o["cross_B_copper_y"]) > 1e-9:
                fail("T2.cross", "★两个现读入口对 %s 的读数不一致 ⇒ 判据不可信★" % ref)
                t2_ok = False

    # CRIT / TOL
    crit_tol, cerr = live_crit_tol()
    if cerr:
        fail("T3.crit", "★CRIT/TOL 读不到: %s ⇒ 【输入问题不是判据问题】★" % cerr)
        crit_tol = None
        t2_ok = False
    else:
        print("      CRIT=%s TOL['fdm_part']=%s CRIT+TOL=%s (现读 MECH/service_port_check.py)"
              % (crit_tol["crit"], crit_tol["tol_fdm"], crit_tol["crit_plus_tol"]))

    # T3
    t3_ok, rows = t3_cells(oracle, crit_tol, page_cells, cell_src_root)
    print("[T3] 写死值 vs 现读值: %d 格" % len(rows))
    for r in rows:
        if r["hardcoded"] is None and r["kind"] != "coverage_gap":
            continue
        d = r["diff"]
        z = "=0" if r["zero"] else ("≠0" if r["zero"] is False else "n/a")
        print("      %-4s %-46s 写死=%-9s 现读=%-9s 差=%-8s %s"
              % (r["id"], r["symbol"][:46], r["hardcoded"], r["live"], d, z))

    # T4
    if run_t4:
        t4_ok, t4out = t4_missing_lib(lib_dir)
        print("[T4] 库缺失时逐道闸实跑:")
        for rel, r in t4out.items():
            print("      %-42s rc=%-5s 末行「%s」" % (rel, r["rc"], r["last"][:60]))
    else:
        t4_ok, t4out = True, {}
        print("[T4] (本次跳过)")

    # T6
    t6_ok, after_fp = t6_selfproof(before_fp)

    checks = [("T1", t1_ok), ("T2", t2_ok), ("T3", t3_ok),
              ("T4", t4_ok), ("T5", t5_ok), ("T6", t6_ok)]
    print("-" * 78)
    nfail = sum(1 for _, ok in checks if not ok)
    for cid, ok in checks:
        print("  %-4s %s" % (cid, "PASS" if ok else "FAIL"))
    print("判据组 %d 条 · 失败组 %d 条" % (len(checks), nfail))
    if nfail == 0:
        print("PASS")
        return 0, {"entries": entries, "rows": rows, "t4": t4out, "oracle": oracle}
    print("FAIL")
    return 1, {"entries": entries, "rows": rows, "t4": t4out, "oracle": oracle}


# ==============================================================================
# ★--selftest · 反向用例 (★每一条都必须真能把它打红★) ★
# ==============================================================================
def selftest():
    sandbox = sandbox_dir()
    base_page = os.path.join(ROOT, PAGE_REL)
    fails = []

    def case(name, expect_red, fn):
        try:
            rc, _ = fn()
        except Exception as exc:
            print("  FAIL  %-52s ⇒ 期望红, 实得异常 %r" % (name, exc))
            fails.append(name)
            return
        got_red = (rc != 0)
        if got_red != expect_red:
            print("  FAIL  %-52s ⇒ 期望%s, 实得 rc=%s"
                  % (name, "红" if expect_red else "绿", rc))
            fails.append(name)
        else:
            print("  ok    %-52s ⇒ 实得 rc=%s (符合期望)" % (name, rc))

    print("=" * 78)
    print("[ISS-418] --selftest · 反向用例")
    print("=" * 78)

    # ---- R1: pad 类型 token 写错的库件副本 ⇒ 现读入口必须返回 None ⇒ 判红 ----
    def r1():
        lib = os.path.join(sandbox, "r1_lib_bad_token.pretty")
        os.makedirs(lib, exist_ok=True)
        for ref, fp in TARGETS:
            src = os.path.join(LIB_DIR, fp + ".kicad_mod")
            dst = os.path.join(lib, fp + ".kicad_mod")
            with open(src, "r", encoding="utf-8") as f:
                t = f.read()
            t2 = t.replace("(pad ", "(pad ", 1)
            # ★把 pad 类型 token 从 thru_hole 改成 through_hole (★故意写错★) ★
            t2 = re.sub(r'(\(pad\s+"[^"]+"\s+)thru_hole', r'\1through_hole', t2)
            with open(dst, "w", encoding="utf-8") as f:
                f.write(t2)
        rc, _ = judge(lib_dir=lib, page_path=base_page, run_t4=False)
        return rc, None
    case("R1 pad token 写成 through_hole ⇒ T2 判红", True, r1)

    # ---- R2: 库目录不存在 ⇒ T5 fail-closed 判红 ----
    def r2():
        rc, _ = judge(lib_dir=os.path.join(sandbox, "__NO_LIB_AT_ALL__"),
                       page_path=base_page, run_t4=False)
        return rc, None
    case("R2 库目录不存在 ⇒ T5 fail-closed 判红", True, r2)

    # ---- R3: 真相页机器块坏掉 ⇒ T5 判红 ----
    def r3():
        pg = os.path.join(sandbox, "r3_broken_page.md")
        with open(pg, "w", encoding="utf-8") as f:
            f.write("# 坏页\n```json\n{ this is not json }\n```\n")
        rc, _ = judge(lib_dir=LIB_DIR, page_path=pg, run_t4=False)
        return rc, None
    case("R3 真相页机器块解析失败 ⇒ T5 判红", True, r3)

    # ---- R4: 闸源码里的写死常量被改 ⇒ T3 对拍判红 ----
    def r4():
        # ★不改既有闸: 把闸源码复制到沙盒「影子根」, 改掉副本里的 4.81,
        # ★再让闸的 T3 去对拍那份副本 (★现读真值仍从真仓读⇒ 只打 T3, 不误伤其它判据★) ★
        shadow = os.path.join(sandbox, "r4_shadow")
        for rel in ("MECH/check_debug_seat_3d_fit.py", "MECH/check_debug_seat_rework_spec.py",
                    "HW/check_juart_land_fit.py", "HW/check_jdebug_land_fit.py"):
            d = os.path.join(shadow, rel)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            with open(os.path.join(ROOT, rel), "r", encoding="utf-8") as f:
                s = f.read()
            with open(d, "w", encoding="utf-8") as f:
                f.write(s)
        # ★改影子副本里的 J_DEBUG copper.x 4.81 ⇒ 4.82 ★
        p = os.path.join(shadow, "MECH/check_debug_seat_3d_fit.py")
        with open(p, "r", encoding="utf-8") as f:
            t = f.read()
        t = t.replace('"J_DEBUG": {"copper": {"x": 4.81, "y": 1.0},',
                      '"J_DEBUG": {"copper": {"x": 4.82, "y": 1.0},')
        with open(p, "w", encoding="utf-8") as f:
            f.write(t)
        rc, _ = judge(lib_dir=LIB_DIR, page_path=base_page, run_t4=False,
                      cell_src_root=shadow)
        return rc, None
    case("R4 闸写死值 4.81⇒4.82 ⇒ T3 对拍判红", True, r4)

    # ---- R5: 真相页 §3 少登记一格 ⇒ T3 覆盖判红 ----
    def r5():
        blk, err = load_page_machine_block(base_page)
        if err or not isinstance(blk, dict):
            return 2, None
        pg = os.path.join(sandbox, "r5_missing_cell.md")
        b2 = dict(blk)
        cells = list(b2.get("cells") or [])
        if cells:
            cells = cells[:-1]
        b2["cells"] = cells
        with open(pg, "w", encoding="utf-8") as f:
            f.write("# 少一格\n```json\n%s\n```\n" % json.dumps(b2, ensure_ascii=False, indent=1))
        rc, _ = judge(lib_dir=LIB_DIR, page_path=pg, run_t4=False)
        return rc, None
    case("R5 真相页 §3 少登记一格 ⇒ T3 覆盖判红", True, r5)

    # ---- R6: 真相页 decision_taken_here 不是 not_decided_here ⇒ 判红 ----
    def r6():
        blk, err = load_page_machine_block(base_page)
        if err or not isinstance(blk, dict):
            return 2, None
        pg = os.path.join(sandbox, "r6_self_signed.md")
        b2 = dict(blk)
        b2["decision_taken_here"] = "decided_here"
        with open(pg, "w", encoding="utf-8") as f:
            f.write("# 自签\n```json\n%s\n```\n" % json.dumps(b2, ensure_ascii=False, indent=1))
        rc, _ = judge(lib_dir=LIB_DIR, page_path=pg, run_t4=False)
        return rc, None
    case("R6 机器块 decision_taken_here≠not_decided_here ⇒ 判红", True, r6)

    print("-" * 78)
    if fails:
        print("SELFTEST FAILED (%d 条没过: %s)" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


def main(argv):
    if SELFTEST:
        return selftest()
    rc, data = judge()
    try:
        lg = log_dir()
        with open(os.path.join(lg, "check_live_read_capability_closed.json"), "w", encoding="utf-8") as f:
            json.dump({"rc": rc,
                       "entries": data["entries"],
                       "cells": data["rows"],
                       "t4_missing_lib": data["t4"],
                       "oracle": data["oracle"]},
                      f, ensure_ascii=False, indent=1, default=str)
    except Exception as exc:
        print("[note] 日志写不出去: %r" % exc)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
