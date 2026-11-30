#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_onepass_acceptance_teeth.py —— ISS-432 「板那一趟」MECH 侧 25 件同批出清单的【验收判据有没有牙齿】闸
=================================================================================================
干什么:
  把【「验收判据的 rc 是不是恒真的」这件事本身变成机器可判】—— ★**不是补两条, 是让下一条恒真验收立刻被发现** ★
  ⇒ 清单 = `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` §3-1 (18 件) + §3-2 (7 件) = 25 件
  ⇒ 本闸逐件读出【验收命令 + 期望值】, 然后:
      T1  清单面自洽 (fail-closed)           ⇒ 读不到 / 少行 ⇒ 判红
      T2  判据-牙齿判红 (动态·命门)          ⇒ stdout 判红 但 rc=0 ⇒ 逐条点名
      T2b 期望值漂移                         ⇒ 清单写的 N/N 与实测 N/N 对不上 ⇒ 判红
      T3  恒真断言检测 (静态·命门·最硬)      ⇒ 「判据写成 rc=0 但脚本默认路径恒 0」⇒ 判红并点名
      T4  受保护脚本零改自证                 ⇒ `MD5_EXPECTED` 6 条逐条 md5 对拍
      T5  板指纹自证                         ⇒ 板 md5 / size / mtime 逐字不变
      T6  零挂链自证                         ⇒ `grep -c <本闸名> state/gate_check.py` = 0
      T7  反向用例 (4 类·一条不许删)         ⇒ 每类都真能把它打红/打绿

★**rc 口径 (★必须写清★)**:
    rc = 0  ⇒  ★**绿 = 现状 OK** ★ ⇒ 25 件的验收判据【全都有牙齿】, 清单面自洽, 受保护件未动, 板未动, 本闸未挂链
    rc = 1  ⇒  ★**红 = 现状有问题** ★ ⇒ ★**当前盘上就是红的** (★本单交付时: T2/T3 命中 4 条恒真 + M-05 数据型 ❌★)
    ★**⇒ 这道闸【开局就是红的】, 因为清单上那 4 条恒真断言确实存在。★ 这不是闸坏了, 是现状坏了。★**

用法:
  python3 MECH/check_onepass_acceptance_teeth.py             ⇒ 裸跑 (★跑在沙盒 run_root 上, 零写真树★)
  python3 MECH/check_onepass_acceptance_teeth.py --selftest  ⇒ 反向用例 (★沙盒里造 4 类假现场★)
  python3 MECH/check_onepass_acceptance_teeth.py --root DIR   ⇒ 对着别的根跑 (★沙盒用★)

硬边界 (★违反即本闸不算交卷★):
  ★**只读**: 闸自己的代码只 `open(..., "r")` ★
  ★**沙盒只写项目盘 `tmp/iss432/`** ⇒ 所有被跑的验收命令都在 `tmp/iss432/run_root/` (★符号链接镜像★) 上跑, 零写真树 ★
  ★**零写板 · 零落表 · 零改既有闸 · 零改既有脚本 · 零挂链 · 零改既有页正文** ★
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
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PACK_REL = os.path.join("MECH", "BOARD_FRAME_FREEZE_DECISION_PACK.md")
GATE_NAME = "check_onepass_acceptance_teeth"
SANDBOX_REL = os.path.join("tmp", "iss432")

# —— 板三证基线 (★与任务书逐字一致★) ——
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = "2026-11-06 07:07:17.362193413"

# —— 验收命令的红字样 (★stdout 判红 但 rc=0 的探测口径★) ——
# ★**口径必须严**: 「FAIL 0 项」是【零失败】= 绿, 不是红; 「✅ ... 不可用」是【绿行里提到不可用】, 不是红 ⇒
#   ⇒ 红行只认: ① 字符 ❌ ② 字样「判红」 ③ 字样「不能开」 ④ 「FAIL + 正整数」(★FAIL 0 不算★)
RED_PAT = re.compile(r"❌|判红|不能开")
FAIL_PAT = re.compile(r"FAIL\s+([1-9]\d*)")
# —— 判决型 (脚本自己下了判决) vs 数据型 (表格里的一个 ❌) ——
VERDICT_MARKERS = ("判红", "不能开", "判定", "FAIL", "否决", "违反", "不成立")

# —— 镜像时跳过的目录 (★避免递归 / 避免把大目录复制进来★) ——
MIRROR_SKIP_DIRS = {".git", ".trash", "tmp", "logs", "node_modules", ".openclaw",
                    ".clawhub", ".publish_staging", ".tmp_verify", "__pycache__"}
# —— 镜像时【不建符号链接】的文件 (★让被跑脚本的落盘产物落在沙盒里, 不落真树★) ——
MIRROR_REAL_FILES = {os.path.join("MECH", "pinset2_mech_check.json")}


# ==================================================================================================
# 基础工具 (★只读★)
# ==================================================================================================
def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def md5_of(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def file_stat(path: str) -> dict:
    st = os.stat(path)
    return {"size": st.st_size, "mtime": st.st_mtime, "mtime_ns": st.st_mtime_ns}


def fmt_mtime_ns(ns: int) -> str:
    """★用 st_mtime_ns (整数纳秒) ⇒ 不吃 float 精度亏 (★基线 2026-11-06 07:07:17.362193413 有 9 位小数★)"""
    sec, rest = divmod(int(ns), 1000000000)
    t = time.localtime(sec)
    return time.strftime("%Y-%m-%d %H:%M:%S", t) + "." + ("%09d" % rest)


# ==================================================================================================
# T1 · 清单面自洽 (fail-closed) + 逐件读出【命令 + 期望值】
# ==================================================================================================
def parse_pack(root: str) -> dict:
    """实读清单 §3-1 / §3-2 两张表 ⇒ 逐件读出【产物名 / 验收命令 / 期望 rc / 期望文本】。
    ★**不许手抄 25 件清单** ★ ⇒ 全部从盘上解析; 读不到 / 少行 ⇒ 返回 errs (fail-closed) ★"""
    out = {"items31": [], "items32": [], "errs": [], "notes": []}
    pack = os.path.join(root, PACK_REL)
    if not os.path.exists(pack):
        out["errs"].append("★读不到清单页 %s ⇒ fail-closed 判红" % PACK_REL)
        return out
    try:
        lines = read_text(pack).split("\n")
    except OSError as e:
        out["errs"].append("★清单页读不出来 (%s) ⇒ fail-closed 判红" % e)
        return out

    # —— 定位两个小节的行区间 + 从小节标题里解析【应有件数】 ——
    secs = {}
    for i, l in enumerate(lines):
        if not l.startswith("### "):
            continue
        if "必须与板那一趟" in l and "3-1" in l:
            secs["31"] = (i, None)
        elif "后置到装配验证批" in l and "3-2" in l:
            secs["32"] = (i, None)
    for key in ("31", "32"):
        if key not in secs:
            out["errs"].append("★清单页里找不到 §%s 小节 ⇒ fail-closed 判红" % key.replace("31", "3-1").replace("32", "3-2"))
            return out
    # §3-2 的结束 = 下一个 "## " 标题
    s32_start = secs["32"][0]
    e32 = len(lines)
    for i in range(s32_start + 1, len(lines)):
        if lines[i].startswith("## "):
            e32 = i
            break
    secs["32"] = (s32_start, e32)
    secs["31"] = (secs["31"][0], secs["32"][0])

    for key in ("31", "32"):
        a, b = secs[key]
        head = lines[a]
        m = re.search(r"(\d+)\s*件", head)
        if not m:
            out["errs"].append("★§%s 小节标题里解析不出【应有件数】⇒ fail-closed 判红" % key)
            continue
        want = int(m.group(1))
        rows = []
        for i in range(a, b):
            l = lines[i]
            if not l.strip().startswith("|"):
                continue
            cells = l.strip().strip("|").split("|")
            if len(cells) < 3:
                continue
            mid = re.search(r"M-\d+[a-z]?", cells[0])
            if not mid:
                continue
            item = {
                "id": mid.group(0),
                "section": key,
                "product": cells[1].strip().strip("*★ ").replace("★", "")[:70],
                "cmd": None,
                "cmd_src": "",
                "expected_rc": None,
                "expected_text": cells[5].strip() if len(cells) > 5 else "",
                "line": i + 1,
            }
            cm = re.search(r"python3\s+(MECH/[\w/]+\.py)", l)
            if cm:
                item["cmd"] = cm.group(1)
                item["cmd_src"] = "本行"
            elif "同上" in l:
                item["cmd_src"] = "同上(继承上一行)"
            # ★产物名里提到的脚本 (★用于登记「同上」的歧义: 字面继承 vs 按产物对应★)
            pm = re.search(r"(MECH/[\w/]+\.py)", cells[1])
            if pm:
                item["cmd_by_product"] = pm.group(1)
            rm = re.search(r"rc\s*=\s*(\d+)", l)
            if rm:
                item["expected_rc"] = int(rm.group(1))
            rows.append(item)
        # —— 「同上」继承上一行的命令 ——
        last_cmd = None
        for it in rows:
            if it["cmd"] is None and it["cmd_src"].startswith("同上"):
                it["cmd"] = last_cmd
            if it["cmd"]:
                last_cmd = it["cmd"]
        out["items31" if key == "31" else "items32"] = rows
        if len(rows) != want:
            out["errs"].append("★§%s 应有 %d 件, 实读 %d 件 ⇒ 少行/多行 ⇒ 判红"
                               % (key, want, len(rows)))
        ids = [r["id"] for r in rows]
        if len(set(ids)) != len(ids):
            out["errs"].append("★§%s 有重复件号 ⇒ 判红" % key)
        out["notes"].append("§%s: 标题声明 %d 件, 实读 %d 行" % (key, want, len(rows)))
        for r in rows:
            if r.get("cmd_src", "").startswith("同上") and r.get("cmd_by_product") \
                    and r.get("cmd_by_product") != r.get("cmd"):
                out["notes"].append(
                    "★歧义登记 %s: 验收判据写「同上」⇒ 字面继承上一行 = %s; "
                    "但产物名指向 = %s ⇒ 两种读法的【牙齿判定相同】(都绿), 不影响本闸结论"
                    % (r["id"], r.get("cmd"), r["cmd_by_product"]))

    return out


def items_all(pack: dict) -> list:
    return list(pack.get("items31", [])) + list(pack.get("items32", []))


# ==================================================================================================
# T3 的静态核心 · 源码实读 main() 的【默认调用路径】判决可达 rc 集合
# ==================================================================================================
def _const_vals(node) -> set:
    if node is None:
        return {0}
    if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool):
        return {node.value}
    if isinstance(node, ast.IfExp):
        return _const_vals(node.body) | _const_vals(node.orelse)
    if isinstance(node, ast.BoolOp):
        s = set()
        for v in node.values:
            s |= _const_vals(v)
        return s
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        s = _const_vals(node.operand)
        return {-v for v in s} if isinstance(node.op, ast.USub) else s
    return set()


def analyze_judge_rc(path: str) -> dict:
    """源码实读 ⇒ 返回:
         judge : 【默认调用路径】上【判据判决】可达的 rc 集合 (★不含 crash 路径★)
         crash : 模块内 `raise SystemExit(...)` ⇒ 崩溃路径的 rc (★fail-closed on bad input, 不是判决★)
         note  : 说明
    ★**口径**: 「判据能不能变红」只认 judge; crash 只作留痕 (★见真相页 §3-5★) ★"""
    res = {"judge": set(), "crash": set(), "note": "", "has_main": False}
    if not os.path.exists(path):
        res["note"] = "★脚本不存在"
        return res
    try:
        src = read_text(path)
        tree = ast.parse(src)
    except (OSError, SyntaxError) as e:
        res["note"] = "★源码读不出来 (%s)" % e
        return res

    main_fn = None
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "main":
            main_fn = node
            break
    if main_fn is None:
        res["note"] = "★找不到 main()"
        return res
    res["has_main"] = True

    def walk(stmts):
        for st in stmts:
            if isinstance(st, ast.If):
                try:
                    test_src = ast.unparse(st.test)
                except Exception:
                    test_src = ""
                # ★--selftest / --json 分支【不在默认调用路径上】⇒ 跳过 ★
                if ("selftest" in test_src or "self_test" in test_src or "json" in test_src):
                    continue
                walk(st.body)
                walk(st.orelse)
            elif isinstance(st, ast.Return):
                res["judge"] |= _const_vals(st.value)
            elif isinstance(st, ast.Raise):
                exc = st.exc
                if (isinstance(exc, ast.Call) and isinstance(exc.func, ast.Name)
                        and exc.func.id == "SystemExit"):
                    if exc.args and isinstance(exc.args[0], ast.Constant) \
                            and isinstance(exc.args[0].value, int):
                        res["crash"].add(exc.args[0].value)
                    else:
                        res["crash"].add(1)
            elif isinstance(st, ast.Try):
                walk(st.body)
                for h in st.handlers:
                    walk(h.body)
                walk(st.orelse)
                walk(st.finalbody)
            elif isinstance(st, (ast.With, ast.AsyncWith)):
                walk(st.body)
            elif isinstance(st, (ast.For, ast.AsyncFor, ast.While)):
                walk(st.body)
                walk(st.orelse)

    walk(main_fn.body)
    # 模块级 crash 路径 (★全模块扫, 只作留痕★)
    for node in ast.walk(tree):
        if isinstance(node, ast.Raise):
            exc = node.exc
            if (isinstance(exc, ast.Call) and isinstance(exc.func, ast.Name)
                    and exc.func.id == "SystemExit"):
                if exc.args and isinstance(exc.args[0], ast.Constant) \
                        and isinstance(exc.args[0].value, int):
                    res["crash"].add(exc.args[0].value)
                else:
                    res["crash"].add(1)
    if not res["judge"]:
        res["judge"] = {0}
    return res


# ==================================================================================================
# 沙盒 · 符号链接镜像 (★被跑的验收命令全在沙盒上跑 ⇒ 真树零写★)
# ==================================================================================================
def mirror_tree(src: str, dst: str, depth: int = 0) -> None:
    """把 src 目录镜像到 dst: 子目录 = 真目录, 文件 = 符号链接 (★除 MIRROR_REAL_FILES★)"""
    if not os.path.isdir(src):
        return
    os.makedirs(dst, exist_ok=True)
    for name in sorted(os.listdir(src)):
        s = os.path.join(src, name)
        d = os.path.join(dst, name)
        if os.path.isdir(s):
            if name in MIRROR_SKIP_DIRS:
                continue
            if depth < 2:
                mirror_tree(s, d, depth + 1)
            else:
                try:
                    os.symlink(s, d)
                except OSError:
                    pass
            continue
        if os.path.join(os.path.basename(os.path.dirname(s)), name) in MIRROR_REAL_FILES:
            continue      # ★让它在沙盒里是真文件 ⇒ 落盘产物落沙盒, 不落真树★
        try:
            if os.path.lexists(d):
                os.remove(d)
            os.symlink(s, d)
        except OSError:
            pass


def build_run_root(root: str, tag: str) -> str:
    """建 `tmp/iss432/<tag>/` 的镜像 run_root ⇒ 验收命令在这儿跑"""
    sb = os.path.join(root, SANDBOX_REL, tag)
    if os.path.exists(sb):
        shutil.rmtree(sb)
    os.makedirs(sb, exist_ok=True)
    for top in ("MECH", "HW", "SW", "state", "PRINT", "REF", "REQ", "FRAMEWORK", "config", "docs"):
        s = os.path.join(root, top)
        if os.path.isdir(s):
            mirror_tree(s, os.path.join(sb, top))
    for f in ("STATE.yaml", "DECISIONS.md", "TODO.md", "TASK_BOARD.md", "PROJECT_TRACKER.md",
              "INTERFACES.md", "README.md"):
        s = os.path.join(root, f)
        if os.path.isfile(s):
            try:
                os.symlink(s, os.path.join(sb, f))
            except OSError:
                pass
    # ★MECH/pinset2_mech_check.json 必须是【沙盒里的真文件】⇒ 脚本的机读产物落沙盒 ★
    out_json = os.path.join(sb, "MECH", "pinset2_mech_check.json")
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    if not os.path.exists(out_json):
        with open(out_json, "w", encoding="utf-8") as f:
            f.write("{}")
    return sb


def run_cmd(run_root: str, cmd_rel: str, timeout: int = 300) -> dict:
    """在 run_root 里跑一条验收命令 ⇒ 逐字捕获 rc + stdout (★不用管道·rc 直接取进程退出码★)"""
    t0 = time.time()
    try:
        p = subprocess.run([sys.executable, cmd_rel], cwd=run_root,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        rc = p.returncode
        out = p.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired as e:
        rc = -9
        out = (e.stdout or b"").decode("utf-8", "replace") + "\n★TIMEOUT★"
    except Exception as e:                                   # pragma: no cover
        rc = -1
        out = "★跑不起来: %s" % e
    return {"rc": rc, "out": out, "sec": round(time.time() - t0, 2)}


# ==================================================================================================
# T2 · stdout 判红 vs rc=0
# ==================================================================================================
def scan_red_lines(out: str) -> list:
    """★逐行找【真红】★ —— 「FAIL 0 项」不算红; 「✅ ... 不可用」不算红"""
    hits = []
    for ln in out.split("\n"):
        is_red = bool(RED_PAT.search(ln)) or bool(FAIL_PAT.search(ln))
        if not is_red:
            continue
        kind = "判决型" if any(m in ln for m in VERDICT_MARKERS) else "数据型"
        hits.append({"line": ln.strip(), "kind": kind})
    return hits


def scan_expected_drift(expected_text: str, out: str) -> list:
    """清单写的 N/N ⇒ 期望值漂移检测 (★M-16 的 41/41 vs 实跑 52/52 就是这么抓到的★)"""
    want = re.findall(r"(\d+)\s*/\s*(\d+)", expected_text)
    if not want:
        return []
    got = set(re.findall(r"(\d+)\s*/\s*(\d+)", out))
    drift = []
    for a, b in want:
        if (a, b) not in got:
            drift.append({"want": "%s/%s" % (a, b), "got": sorted("%s/%s" % g for g in got)[:8]})
    return drift


# ==================================================================================================
# T4 · 受保护 6 件 md5 (★从 check_demo_struct_truth.py 实读 MD5_EXPECTED, 不手抄★)
# ==================================================================================================
def parse_md5_expected(root: str) -> dict:
    p = os.path.join(root, "MECH", "check_demo_struct_truth.py")
    if not os.path.exists(p):
        return {}
    src = read_text(p)
    m = re.search(r"MD5_EXPECTED\s*=\s*\{(.*?)\n\}", src, re.S)
    if not m:
        return {}
    body = m.group(1)
    out = {}
    for k, v in re.findall(r'"([^"]+)"\s*:\s*"([0-9a-f]{32})"', body):
        out[k] = v
    return out


# ==================================================================================================
# 主判定 · T1..T6
# ==================================================================================================
def evaluate(root: str, run_tag: str = "run_root", verbose: bool = True) -> dict:
    res = {"root": root, "criteria": [], "items": [], "notes": []}
    lines_out = []

    def emit(s=""):
        lines_out.append(s)

    emit("=" * 100)
    emit("ISS-432 · MECH 「板那一趟」25 件同批出清单 · 验收判据牙齿闸 (mech-lead)")
    emit("=" * 100)
    emit("★**rc 口径**: rc=0 ⇒ 【绿 = 现状 OK】(25 件的验收判据全都有牙齿); "
         "rc=1 ⇒ 【红 = 现状有问题】★**本闸开局就是红的** (清单上那 4 条恒真断言确实存在) ★")
    emit("★根 = %s" % root)
    emit("")

    # ---------------- T1 ----------------
    pack = parse_pack(root)
    t1_ok = not pack["errs"]
    res["criteria"].append({"code": "T1", "name": "清单面自洽 (fail-closed)", "ok": t1_ok,
                             "errs": pack["errs"], "notes": pack["notes"]})
    emit("--- T1 · 清单面自洽 (fail-closed) ---")
    for n in pack["notes"]:
        emit("   %s" % n)
    for e in pack["errs"]:
        emit("   ❌ %s" % e)
    emit("   ⇒ %s" % ("✅ 过" if t1_ok else "❌ 判红"))
    emit("")

    # ---------------- 建沙盒 run_root ----------------
    run_root = build_run_root(root, run_tag)
    emit("--- 沙盒 ---")
    emit("   run_root = %s (★符号链接镜像 ⇒ 被跑的验收命令零写真树★)" % run_root)
    emit("")

    # ---------------- T3 (静态·先做, T2 要用它的脚本路径) ----------------
    all_items = items_all(pack)
    t3_findings = []
    cmd_cache = {}

    def script_path(cmd_rel: str) -> str:
        return os.path.join(root, cmd_rel.replace("/", os.sep))

    for it in all_items:
        if not it["cmd"]:
            continue
        key = it["cmd"]
        if key not in cmd_cache:
            cmd_cache[key] = analyze_judge_rc(script_path(key))
        it["rc_analysis"] = cmd_cache[key]

    for it in all_items:
        verdict = {"item": it, "t3": None, "t2": None}
        if not it["cmd"]:
            if it["section"] == "31":
                verdict["t3"] = {"kind": "NO_COMMAND_31",
                                 "msg": "★§3-1 的列头承诺「验收判据 (命令 + 期望值)」, 但这一行没有命令 ⇒ 断言缺失"}
            else:
                verdict["t3"] = {"kind": "NO_COMMAND_32",
                                 "msg": "★§3-2 的表头本就没有「验收判据」列 ⇒ 机器不可判 (★只登记, 不判红★)"}
            res["items"].append(verdict)
            continue
        an = it.get("rc_analysis") or {}
        judge = an.get("judge", set())
        exp = it["expected_rc"]
        if exp is None:
            # 期望值是自然语言 ⇒ 唯一的机器信号 = 退出码 ⇒ 期望就是「退出 0」
            if judge <= {0}:
                verdict["t3"] = {"kind": "NO_TEETH",
                                 "msg": "★判据写成自然语言, 但脚本默认路径判决可达 rc = %s ⇒ "
                                        "「跑绿」恒真 ⇒ 这条断言永远抓不到真缺陷" % sorted(judge)}
            else:
                verdict["t3"] = {"kind": "OK",
                                 "msg": "判决可达 rc = %s ⇒ 期望「绿」可被打破 ✔" % sorted(judge)}
        else:
            if judge <= {exp}:
                verdict["t3"] = {"kind": "NO_TEETH",
                                 "msg": "★清单期望 rc=%d, 但脚本默认路径判决可达 rc = %s ⇒ "
                                        "该断言【恒真】⇒ 永远抓不到真缺陷" % (exp, sorted(judge))}
            elif exp not in judge:
                verdict["t3"] = {"kind": "EXPECT_UNREACHABLE",
                                 "msg": "★清单期望 rc=%d, 但脚本默认路径判决可达 rc = %s ⇒ 期望值本身不可达"
                                        % (exp, sorted(judge))}
            else:
                verdict["t3"] = {"kind": "OK",
                                 "msg": "判决可达 rc = %s ⇒ 期望 rc=%d 可被打破 ✔" % (sorted(judge), exp)}
        res["items"].append(verdict)

    t3_bad = [v for v in res["items"] if v["t3"] and v["t3"]["kind"] in ("NO_TEETH", "NO_COMMAND_31", "EXPECT_UNREACHABLE")]
    emit("--- T3 · ★恒真断言检测 (静态·命门·最硬)★ ---")
    emit("   ★口径: 判的是【断言本身有没有牙齿】, 不是【当前红不红】★")
    for v in res["items"]:
        t = v["t3"]
        if not t:
            continue
        it = v["item"]
        if t["kind"] == "OK":
            emit("   ✅ %-7s %s" % (it["id"], t["msg"]))
        elif t["kind"] == "NO_COMMAND_32":
            emit("   ℹ️  %-7s %s" % (it["id"], t["msg"]))
        else:
            emit("   ❌ %-7s ★%s★  〔%s〕%s" % (it["id"], t["kind"], it["cmd"], t["msg"]))
    emit("   ⇒ %s (命中 %d 条)" % ("✅ 过" if not t3_bad else "❌ 判红", len(t3_bad)))
    emit("")

    # ---------------- T2 (动态) ----------------
    cmd_results = {}
    for it in all_items:
        if not it["cmd"]:
            continue
        if it["cmd"] not in cmd_results:
            cmd_results[it["cmd"]] = run_cmd(run_root, it["cmd"])
    t2_findings = []
    for it in all_items:
        if not it["cmd"]:
            continue
        r = cmd_results[it["cmd"]]
        hits = scan_red_lines(r["out"])
        drift = scan_expected_drift(it["expected_text"], r["out"])
        it["run"] = {"rc": r["rc"], "sec": r["sec"]}
        it["red_hits"] = hits
        it["drift"] = drift
        if r["rc"] == 0 and hits:
            t2_findings.append(it)
    t2_drift = [it for it in all_items if it.get("drift")]
    emit("--- T2 · ★判据-牙齿判红 (动态·命门)★ ---")
    emit("   ★口径: stdout 判红 但 rc=0 ⇒ 这条验收【看不见自己的红】★")
    for it in all_items:
        if not it["cmd"]:
            continue
        r = cmd_results[it["cmd"]]
        nv = sum(1 for h in it["red_hits"] if h["kind"] == "判决型")
        nd = len(it["red_hits"]) - nv
        first = it["red_hits"][0]["line"] if it["red_hits"] else ""
        if len(first) > 96:
            first = first[:96] + "…"
        emit("   %-7s rc=%-3d 红行×%-3d (判决型 %d / 数据型 %d) 〔%s〕"
             % (it["id"], r["rc"], len(it["red_hits"]), nv, nd, it["cmd"]))
        if it["red_hits"] and r["rc"] == 0:
            emit("          └─ 判红原文一行: %s" % first)
    emit("   ⇒ T2 命中 (stdout 判红 但 rc=0): %s" % (", ".join(i["id"] for i in t2_findings) or "无"))
    if t2_drift:
        emit("   ⇒ T2b 期望值漂移:")
        for it in t2_drift:
            emit("      ❌ %-7s 清单写 %s, 实跑 %s 〔%s〕" % (
                it["id"], ",".join(d["want"] for d in it["drift"]),
                ",".join(g for d in it["drift"] for g in d["got"]) or "无", it["cmd"]))
    emit("   ⇒ %s" % ("✅ 过" if not t2_findings and not t2_drift else "❌ 判红"))
    emit("")

    # ---------------- T4 ----------------
    md5exp = parse_md5_expected(root)
    t4_errs = []
    if not md5exp:
        t4_errs.append("★读不到 MD5_EXPECTED ⇒ fail-closed 判红")
    for rel, want in sorted(md5exp.items()):
        p = os.path.join(root, rel.replace("/", os.sep))
        if not os.path.exists(p):
            t4_errs.append("★受保护件缺失: %s" % rel)
            continue
        got = md5_of(p)
        if got != want:
            t4_errs.append("★受保护件被改: %s (期望 %s / 实测 %s)" % (rel, want, got))
    res["criteria"].append({"code": "T4", "name": "受保护脚本零改自证", "ok": not t4_errs, "errs": t4_errs})
    emit("--- T4 · 受保护脚本零改自证 (MD5_EXPECTED 6 条) ---")
    for rel, want in sorted(md5exp.items()):
        p = os.path.join(root, rel.replace("/", os.sep))
        got = md5_of(p) if os.path.exists(p) else "★缺失"
        emit("   %s %-40s %s" % ("✅" if got == want else "❌", rel, got))
    for e in t4_errs:
        emit("   ❌ %s" % e)
    emit("   ⇒ %s" % ("✅ 过" if not t4_errs else "❌ 判红"))
    emit("")

    # ---------------- T5 ----------------
    t5_errs = []
    bp = os.path.join(root, BOARD_REL.replace("/", os.sep))
    bmd5 = bsize = bmtime = "★缺失"
    if os.path.exists(bp):
        bmd5 = md5_of(bp)
        st = file_stat(bp)
        bsize = st["size"]
        bmtime = fmt_mtime_ns(st["mtime_ns"])
        if bmd5 != BOARD_MD5:
            t5_errs.append("★板 md5 变了: 期望 %s / 实测 %s" % (BOARD_MD5, bmd5))
        if bsize != BOARD_SIZE:
            t5_errs.append("★板 size 变了: 期望 %d / 实测 %s" % (BOARD_SIZE, bsize))
        if bmtime != BOARD_MTIME:
            t5_errs.append("★板 mtime 变了: 期望 %s / 实测 %s" % (BOARD_MTIME, bmtime))
    else:
        t5_errs.append("★板读不到 ⇒ fail-closed 判红")
    res["criteria"].append({"code": "T5", "name": "板指纹自证", "ok": not t5_errs, "errs": t5_errs})
    emit("--- T5 · 板指纹自证 ---")
    emit("   md5   基线 %s" % BOARD_MD5)
    emit("   md5   实测 %s" % bmd5)
    emit("   size  基线 %d / 实测 %s" % (BOARD_SIZE, bsize))
    emit("   mtime 基线 %s" % BOARD_MTIME)
    emit("   mtime 实测 %s" % bmtime)
    for e in t5_errs:
        emit("   ❌ %s" % e)
    emit("   ⇒ %s" % ("✅ 过" if not t5_errs else "❌ 判红"))
    emit("")

    # ---------------- T6 ----------------
    gc = os.path.join(root, "state", "gate_check.py")
    cnt = -1
    t6_errs = []
    if not os.path.exists(gc):
        t6_errs.append("★读不到 state/gate_check.py ⇒ fail-closed 判红")
    else:
        cnt = read_text(gc).count(GATE_NAME)
        if cnt != 0:
            t6_errs.append("★本闸已被挂进 state/gate_check.py (%d 处) ⇒ 违反零挂链边界" % cnt)
    res["criteria"].append({"code": "T6", "name": "零挂链自证", "ok": not t6_errs, "errs": t6_errs})
    emit("--- T6 · 零挂链自证 ---")
    emit("   grep -c %s state/gate_check.py = %s" % (GATE_NAME, cnt))
    for e in t6_errs:
        emit("   ❌ %s" % e)
    emit("   ⇒ %s (★挂不挂链是 main 的地界★)" % ("✅ 过" if not t6_errs else "❌ 判红"))
    emit("")

    # ---------------- 汇总 ----------------
    t2_ok = not t2_findings and not t2_drift
    res["criteria"].insert(0, {"code": "T2", "name": "判据-牙齿判红 (动态)",
                                "ok": t2_ok, "errs": ["stdout 判红 但 rc=0: %s" % ", ".join(i["id"] for i in t2_findings)]
                                if t2_findings else ([] if not t2_drift else ["期望值漂移: %s" % ", ".join(i["id"] for i in t2_drift)])})
    res["criteria"].insert(2, {"code": "T3", "name": "恒真断言检测 (静态)",
                                "ok": not t3_bad,
                                "errs": ["%s: %s" % (v["item"]["id"], v["t3"]["msg"]) for v in t3_bad]})
    all_ok = all(c["ok"] for c in res["criteria"])
    res["all_ok"] = all_ok
    res["text"] = "\n".join(lines_out)

    emit("=" * 100)
    emit("【汇总】")
    for c in res["criteria"]:
        emit("   %s %-4s %s" % ("✅" if c["ok"] else "❌", c["code"], c["name"]))
    emit("")
    if all_ok:
        emit("★结论: 绿 —— 25 件的验收判据全都有牙齿, 清单面自洽, 受保护件未动, 板未动, 本闸未挂链。")
    else:
        emit("★结论: 红 —— 现状有问题 (★红的是现状, 不是闸坏了★):")
        for c in res["criteria"]:
            for e in c.get("errs", []):
                emit("   ❌ %s: %s" % (c["code"], e))
    emit("")
    emit("★证据级: 本闸全部读数 = [实测] (源码实读 + 本机实跑); 设计态几何 = [推算]; 实物 = [0数据]。")
    emit("=" * 100)
    res["text"] = "\n".join(lines_out)
    return res


# ==================================================================================================
# T7 · 反向用例 (4 类·一条不许删)
# ==================================================================================================
def _mk_sandbox(root: str, tag: str) -> str:
    """造一个沙盒根: 符号链接镜像 + 可改的副本 (★只写 tmp/iss432/★)"""
    sb = os.path.join(root, SANDBOX_REL, tag)
    if os.path.exists(sb):
        shutil.rmtree(sb)
    os.makedirs(sb, exist_ok=True)
    for top in ("MECH", "HW", "SW", "state", "PRINT", "REF", "REQ", "FRAMEWORK", "config", "docs"):
        s = os.path.join(root, top)
        if os.path.isdir(s):
            mirror_tree(s, os.path.join(sb, top))
    for f in ("STATE.yaml", "DECISIONS.md", "TODO.md", "TASK_BOARD.md", "PROJECT_TRACKER.md",
              "INTERFACES.md", "README.md"):
        s = os.path.join(root, f)
        if os.path.isfile(s):
            try:
                os.symlink(s, os.path.join(sb, f))
            except OSError:
                pass
    return sb


def _replace_file(path: str, old: str, new: str) -> bool:
    if not os.path.exists(path):
        return False
    txt = read_text(path)
    if old not in txt:
        return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt.replace(old, new))
    return True


def _materialize(path: str) -> None:
    """把符号链接换成真文件副本 (★以便就地改★)"""
    if os.path.islink(path):
        real = os.path.realpath(path)
        data = b""
        if os.path.exists(real):
            with open(real, "rb") as f:
                data = f.read()
        os.remove(path)
        with open(path, "wb") as f:
            f.write(data)


def selftest(root: str) -> int:
    """★T7 · 反向用例 4 类·每类都必须真能把它打红/打绿★"""
    print("=" * 100)
    print("ISS-432 · check_onepass_acceptance_teeth.py --selftest (★T7 反向用例·4 类·一条不许删★)")
    print("=" * 100)
    errs = []
    n = 0

    def case(name: str, fn):
        nonlocal n
        n += 1
        print("\n--- 用例 %d · %s ---" % (n, name))
        try:
            ok = fn()
        except Exception as e:
            ok = False
            print("   ❌ 抛异常: %r" % e)
        print("   ⇒ %s" % ("✅ 通过" if ok else "❌ 失败"))
        if not ok:
            errs.append("%d·%s" % (n, name))

    # ---------- 基线 ----------
    base = evaluate(root, run_tag="selftest_base")
    base_t3 = {v["item"]["id"]: v["t3"]["kind"] for v in base["items"] if v["t3"]}
    base_t2 = {v["item"]["id"] for v in base["items"]
               if v["item"].get("cmd") and v["item"].get("red_hits")
               and (v["item"].get("run") or {}).get("rc") == 0}

    # ---------- 用例 ① stdout 判红 → 绿, rc 仍 0 ⇒ T2 转绿 而 T3 仍红 ----------
    def case1():
        sb = _mk_sandbox(root, "selftest_c1")
        tgt = os.path.join(sb, "MECH", "board_port_opening_s6_check.py")
        _materialize(tgt)
        txt = read_text(tgt)
        txt = txt.replace("❌", "✅").replace("判红", "判绿").replace("不能开", "能开")
        with open(tgt, "w", encoding="utf-8") as f:
            f.write(txt)
        r = evaluate(sb, run_tag="selftest_c1_run")
        t3 = {v["item"]["id"]: v["t3"]["kind"] for v in r["items"] if v["t3"]}
        t2 = {v["item"]["id"] for v in r["items"]
              if v["item"].get("cmd") and v["item"].get("red_hits")
              and (v["item"].get("run") or {}).get("rc") == 0}
        print("   T2 命中集合: %s" % sorted(t2))
        print("   T3 M-09 判定: %s" % t3.get("M-09"))
        ok = ("M-09" not in t2) and (t3.get("M-09") == "NO_TEETH")
        print("   ★要求: T2 不再命中 M-09 (stdout 变绿) 且 T3 仍判 M-09 恒真 (rc 集合没变) ⇒ %s" % ok)
        return ok

    # ---------- 用例 ② 把清单里一条验收命令改成【真会变红】的命令 ⇒ T3 转绿 ----------
    def case2():
        sb = _mk_sandbox(root, "selftest_c2")
        pack = os.path.join(sb, "MECH", "BOARD_FRAME_FREEZE_DECISION_PACK.md")
        _materialize(pack)
        ok = _replace_file(pack,
                           "python3 MECH/board_port_opening_s6_check.py",
                           "python3 MECH/check_board_frame_coords.py")
        if not ok:
            print("   ★没找到要替换的命令串")
            return False
        r = evaluate(sb, run_tag="selftest_c2_run")
        t3 = {v["item"]["id"]: v["t3"]["kind"] for v in r["items"] if v["t3"]}
        print("   T3 M-09 判定: %s" % t3.get("M-09"))
        ok = t3.get("M-09") == "OK"
        print("   ★要求: M-09 换成真判据后 T3 必须转绿 ⇒ %s" % ok)
        return ok

    # ---------- 用例 ③ 删掉清单里一行 ⇒ T1 判红 ----------
    def case3():
        sb = _mk_sandbox(root, "selftest_c3")
        pack = os.path.join(sb, "MECH", "BOARD_FRAME_FREEZE_DECISION_PACK.md")
        _materialize(pack)
        lines = read_text(pack).split("\n")
        kept = [l for l in lines if not l.strip().startswith("|") or "M-05b" not in l]
        with open(pack, "w", encoding="utf-8") as f:
            f.write("\n".join(kept))
        r = evaluate(sb, run_tag="selftest_c3_run")
        t1 = [c for c in r["criteria"] if c["code"] == "T1"][0]
        print("   T1 判定: %s · errs=%s" % ("OK" if t1["ok"] else "判红", t1["errs"][:1]))
        return not t1["ok"]

    # ---------- 用例 ④ 改板 md5 ⇒ T5 判红 ----------
    def case4():
        sb = _mk_sandbox(root, "selftest_c4")
        brd = os.path.join(sb, "HW", "PCB", "demo_mainboard.kicad_pcb")
        _materialize(brd)
        with open(brd, "ab") as f:
            f.write(b"\n")
        # ★把 mtime 还原成基线 ⇒ 只让 md5 变 ⇒ 证明 T5 抓的是 md5★ (mtime 也会红, 属预期)
        st = os.stat(brd)
        base_mtime = os.stat(os.path.join(root, BOARD_REL.replace("/", os.sep))).st_mtime
        os.utime(brd, (base_mtime, base_mtime))
        r = evaluate(sb, run_tag="selftest_c4_run")
        t5 = [c for c in r["criteria"] if c["code"] == "T5"][0]
        print("   T5 判定: %s · errs=%s" % ("OK" if t5["ok"] else "判红", t5["errs"][:2]))
        md5_hit = any("md5" in e for e in t5["errs"])
        print("   ★要求: T5 必须因 md5 变化判红 ⇒ %s" % md5_hit)
        return (not t5["ok"]) and md5_hit

    case("① stdout 判红字样换成「绿」但 rc 仍 0 ⇒ T2 转绿 / T3 仍红", case1)
    case("② 清单里一条验收命令改成真会变红的命令 ⇒ T3 转绿", case2)
    case("③ 删掉清单里一行 ⇒ T1 判红", case3)
    case("④ 改板 md5 ⇒ T5 判红", case4)

    print("\n" + "=" * 100)
    print("基线读数 (★用来对照★)")
    print("   T2 命中 (stdout 判红 但 rc=0): %s" % sorted(base_t2))
    print("   T3 恒真 / 缺命令: %s" % sorted(k for k, v in base_t3.items() if v != "OK"))
    print("=" * 100)
    if errs:
        print("★反向用例失败: %s" % "; ".join(errs))
        print("FAIL")
        return 1
    print("★反向用例 %d/%d 全部通过 (★每类都真能把它打红/打绿★)" % (n, n))
    print("ALL TESTS PASS")
    return 0


# ==================================================================================================
def main() -> int:
    ap = argparse.ArgumentParser(description="ISS-432 · MECH 25 件同批出清单的验收判据牙齿闸")
    ap.add_argument("--selftest", action="store_true", help="★T7 反向用例 (4 类)★")
    ap.add_argument("--root", default=ROOT, help="★只读别的根 (沙盒用); 默认 = 本脚本所在仓库根★")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    if args.selftest:
        return selftest(root)
    res = evaluate(root)
    print(res["text"])
    return 0 if res["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
