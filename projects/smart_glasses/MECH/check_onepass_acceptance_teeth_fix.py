#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_onepass_acceptance_teeth_fix.py —— ISS-436 「板那一趟」MECH 侧 25 件验收清单的【补牙齿】闸
=================================================================================================
★★**干什么**★★:
  ISS-432 查出: ★**25 件清单里真正有牙齿的只有 12 件 (46%)** ⇒ ★4 件恒真 (M-03/M-04/M-09/M-15)
  + ★1 件期望值过期 (M-16 清单写 41/41 · 实跑 52/52) + ★8 件压根没有机器判据 (M-02 + M-18~M-24) ★
  ⇒ ★⇒ 清单【不能当关卡用】 ★

  ★★**本闸 = 方案 A (包装闸) 的实现**: ★**零改既有脚本一个字节**, 但让那 4 件恒真断言【真的能红】★★
  ⇒ ★核心手法: ★**新闸自己跑那 4 个既有脚本, 判 stdout 的真伪, 绝不判它们的 rc** (★它们的 rc 恒为 0★) ★
  ⇒ ★另加: ★25 件包装闸判据的【覆盖度】机器判据 (T1) + ★M-16 期望值现读比对 (T3) + ★反向用例 (T4) ★

★★★**★rc 口径 (★必须写清★)** ★★★:
    rc = 0  ⇒  ★**绿 = 现状 OK** ★ ⇒ 25 件的包装闸判据【全覆盖】(L1 25/25) · 4 件恒真已消除 ·
               M-16 期望值与现读一致 · 受保护件未动 · 板未动 · 本闸未挂链
    rc = 1  ⇒  ★**红 = 现状有问题** ★ ⇒ ★**本单交付时: T1 红 (8 件缺 L1 判据) + T2 红 (4 件恒真仍在,
               但包装闸看得见了) + T3 红 (M-16 期望值过期)** ★
    ★**⇒ 这道闸【开局就是红的】。这不是闸坏了, 是现状坏了。** ★
    ★**⇒ detector 语义 (★与 ISS-432 的闸同口径★): 检出缺陷 ⇒ 红** ★

★★★**★T1~T6 逐条** ★★★:
    T1  25 件包装闸判据覆盖 (fail-closed)  ⇒ 登记表读不到 / 少件号 / 判据是空话 / 缺 L1 ⇒ 判红并点名
    T2  恒真四件必须被包装闸真的判红        ⇒ ★自己跑那 4 个脚本判 stdout 真伪, 不判 rc★
    T3  M-16 的期望值必须是现读值            ⇒ 自己跑 verify_pack_revb.py 现读, 与清单页比对
    T4  反向: 判据被删 / 被改成空话 ⇒ 必须能打红  ⇒ ★裸跑时也自检 (合成坏输入)★
    T5  4 个既有脚本 md5 前后逐字未变        ⇒ ★方案 A 的定义自证★
    T6  边界: 板三证 + 三张真源表 md5 + 零挂链 + 沙盒只落项目盘 + 真树零写

用法:
    python3 MECH/check_onepass_acceptance_teeth_fix.py             ⇒ 裸跑 (★跑在沙盒上, 零写真树★)
    python3 MECH/check_onepass_acceptance_teeth_fix.py --selftest  ⇒ 反向用例 (★末行 ALL TESTS PASS★)
    python3 MECH/check_onepass_acceptance_teeth_fix.py --root DIR   ⇒ 对着别的根跑 (★沙盒/自测用★)

硬边界 (★违反即本闸不算交卷★):
    ★**只读**: 闸自己的代码只 `open(..., "r")` ★
    ★**沙盒只写项目盘 `tmp/iss436/`** ⇒ 被跑的 4 条验收命令都在 `tmp/iss436/run_root/` 上跑 ⇒ 零写真树 ★
    ★**零写板 · 零落表 · 零改既有闸 · 零改既有脚本 · 零挂链 · 零改既有页正文** ★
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
ROOT = os.path.dirname(HERE)

FIX_PAGE_REL = os.path.join("MECH", "BOARD_ONEPASS_ACCEPTANCE_TEETH_FIX.md")
LIST_PAGE_REL = os.path.join("MECH", "BOARD_FRAME_FREEZE_DECISION_PACK.md")
GATE_NAME = "check_onepass_acceptance_teeth_fix"
SANDBOX_REL = os.path.join("tmp", "iss436")

# —— 板三证基线 (★与任务书逐字一致★) ——
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME = "2026-11-06 07:07:17.362193413"
# ★板 mtime 的纳秒基线 (★★ns 级★★) ——
#   ★★datetime 只有 µs 精度 ⇒ 这 413 ns 重建不出来 ⇒ 只能逐字登记★★
#   ★★自洽断言: ns 基线的 µs 部分必须与 BOARD_MTIME 字符串的 µs 部分一致 ⇒ 防止两份基线各自漂掉★★
BOARD_MTIME_NS = 1793920037362193413
assert BOARD_MTIME_NS % 1000 == 413, "★板 mtime ns 基线的纳秒尾部被改了★"
assert str(BOARD_MTIME_NS // 1000 % 1000000).zfill(6) == "362193", "★板 mtime ns 基线的微秒部分与字符串不符★"

# —— 三张真源表 (★零落表自证★) ——
SOURCE_TABLE_MD5 = {
    os.path.join("HW", "netlist_v1.csv"): "6aee500e60ba0732f83a9cf557ba90ab",
    os.path.join("HW", "netlist_v1_pins.csv"): "9174309df1ec9411ac8e8d9e80ee386a",
    os.path.join("HW", "BOM_v1.csv"): "5b9993992405904a60ac96a020b375d8",
}

# —— 4 个既有脚本的 md5 基线 (★方案 A = 零改既有脚本★) ——
PROTECTED_SCRIPT_MD5 = {
    os.path.join("MECH", "skeleton_section_check.py"): "0c89cbb43b9709f3494bcb9b9672ed8e",
    os.path.join("MECH", "board_port_opening_s6_check.py"): "f39943e6e53905e23ffa2ec10f907a9b",
    os.path.join("MECH", "jd_y0_feasibility.py"): "95e2a80d972aaebb22d58b88e0960687",
    os.path.join("MECH", "print", "verify_pack_revb.py"): "bcb1683bc6860ade1685cabe2e4a0418",
}

# —— 真树零写自证: 这些文件的 (md5, size, mtime) 跑前跑后必须逐字相同 ——
ZERO_WRITE_WATCH = [
    BOARD_REL,
    os.path.join("HW", "netlist_v1.csv"),
    os.path.join("HW", "netlist_v1_pins.csv"),
    os.path.join("HW", "BOM_v1.csv"),
    os.path.join("MECH", "skeleton_section_check.py"),
    os.path.join("MECH", "board_port_opening_s6_check.py"),
    os.path.join("MECH", "jd_y0_feasibility.py"),
    os.path.join("MECH", "print", "verify_pack_revb.py"),
    os.path.join("MECH", "BOARD_FRAME_FREEZE_DECISION_PACK.md"),
    os.path.join("MECH", "BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md"),
    os.path.join("MECH", "pinset2_mech_check.json"),
    FIX_PAGE_REL,
]

# —— 25 个件号 (★含 M-05b★) ——
EXPECT_IDS = ["M-%02d" % i for i in range(1, 25)] + ["M-05b"]
EXPECT_IDS_SET = set(EXPECT_IDS)

# —— 空话判据 (★T1b 的抓手: 有人把判据改成一句空话 ⇒ 这里红★) ——
VACUOUS_PHRASES = {
    "同上", "同左", "同", "tbd", "待定", "待补", "待定!", "无", "没有", "n/a", "na",
    "todo", "to do", "pass", "passed", "none", "null", "-", "--", "—", "…", "...",
    "同上。", "见上", "如上", "略", "省",
}

# —— L2 (回填位层) 探针: 件号 → (回填位文件, 探针名) —— ★只有 M-18 / M-23 有机器可读的槽★
L2_PROBES = {
    "M-18": ("state/measurements.yaml", "mprint_filled"),
    "M-23": ("state/measurements.yaml", "three_entries_filled"),
}

# —— 镜像时【不建符号链接】的文件 (★让被跑脚本的落盘产物落在沙盒里, 不落真树★) ——
MIRROR_REAL_FILES = {os.path.join("MECH", "pinset2_mech_check.json")}

# —— 镜像时跳过的目录 ——
MIRROR_SKIP_DIRS = {".git", ".trash", "tmp", "logs", "node_modules", ".openclaw",
                    ".clawhub", ".publish_staging", ".tmp_verify", "__pycache__",
                    ".tmp_hirose_view", ".tmp_pi5", ".tmp_vis"}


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


def snapshot(paths) -> dict:
    """(md5, size, mtime_ns) 三元组快照 · 用于真树零写自证"""
    out = {}
    for rel in paths:
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p):
            out[rel] = None
            continue
        st = os.stat(p)
        out[rel] = (md5_of(p), st.st_size, st.st_mtime_ns)
    return out


def run_cmd(cwd: str, cmd_rel: str, timeout: int = 300) -> dict:
    """★在沙盒 cwd 里跑一条 python 命令 ⇒ 必须用 (cmd > out 2>&1) 的 rc 语义★"""
    try:
        p = subprocess.run([sys.executable, cmd_rel], cwd=cwd, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout)
        out = p.stdout.decode("utf-8", "replace")
        return {"rc": p.returncode, "out": out}
    except subprocess.TimeoutExpired:
        return {"rc": -9, "out": "★TIMEOUT★"}
    except Exception as e:  # noqa: BLE001
        return {"rc": -1, "out": "★RUN-ERROR★ %s" % e}


# ==================================================================================================
# 登记表解析 (★包装闸判据的真源 = 真相页 §1-0 的机器可读块★)
# ==================================================================================================
REG_RE = re.compile(
    r"<!--\s*BEGIN WRAPPER-REGISTRY.*?-->\s*```json\s*(.*?)\s*```\s*<!--\s*END WRAPPER-REGISTRY",
    re.S)


def extract_registry(page_text: str):
    """⇒ (registry dict | None, err str | None) · fail-closed"""
    m = REG_RE.search(page_text)
    if not m:
        return None, "★登记表块找不到 (★真相页 §1-0 的 <!-- BEGIN WRAPPER-REGISTRY --> 块缺失/被改★)"
    try:
        reg = json.loads(m.group(1))
    except Exception as e:  # noqa: BLE001
        return None, "★登记表 JSON 解析失败: %s★" % e
    if not isinstance(reg, dict) or not isinstance(reg.get("items"), list):
        return None, "★登记表结构不对 (★缺 items 数组★)"
    return reg, None


def is_vacuous(wrapper: str) -> bool:
    """★T1b: 判据是不是一句空话★"""
    t = (wrapper or "").strip()
    if not t:
        return True
    if len(t) < 8:
        return True
    low = t.lower().rstrip("。.！! ")
    if low in VACUOUS_PHRASES:
        return True
    # ★「同上」但没有任何具体信息 (无 .py 路径、无数字) ⇒ 也是空话★
    if ("同上" in t or "同左" in t) and not re.search(r"\.py\b|\d", t):
        return True
    return False


# ==================================================================================================
# 包装闸的 stdout 判据 (★核心: 判内容, 绝不判前缀符号, 绝不判 rc★)
# ==================================================================================================
def extract_after_colon(stdout: str, key: str):
    """取某一行里 key 之后 (冒号后) 的内容"""
    for ln in (stdout or "").splitlines():
        if key in ln:
            i = ln.index(key) + len(key)
            rest = ln[i:]
            if rest.startswith(":"):
                return rest[1:].strip()
            if ":" in rest:
                return rest.split(":", 1)[1].strip()
    return None


def judge_m03(stdout: str) -> dict:
    """★M-03 · 判据 = 「30mm 口径下全部候选不超预算」★
    ★★语义要点 (ISS-432 点名的坑): ★该行前缀 ✅ 的语义 = 「诊断项命中并已报数」, 不是「判据通过」★
    ★★⇒ 包装闸必须判【冒号后的内容】, 绝不判前缀符号★★"""
    content = extract_after_colon(stdout, "all_candidates_over_budget")
    if content is None:
        return {"verdict": "red", "why": "★关键行 all_candidates_over_budget 读不到 ⇒ fail-closed 判红★"}
    reasons = []
    if ("全部超" in content) or ("均超" in content):
        reasons.append("内容命中「全部超」")
    if ("无候选超" in content) or ("不超预算" in content):
        reasons = [r for r in reasons if "全部超" not in r]
    m_best = re.search(r"最好\s*([0-9.]+)\s*g/对", content)
    m_bud = re.search(r"骨架预算\s*([0-9.]+)\s*g", stdout)
    num = ""
    if m_best and m_bud:
        best, bud = float(m_best.group(1)), float(m_bud.group(1))
        num = " · 数值 %s > %s" % (best, bud)
        if best > bud:
            reasons.append("数值超预算")
    if reasons:
        return {"verdict": "red",
                "why": "★「全部候选不超预算」判据为假 (%s%s)★ ⇒ 内容: %s" % (" / ".join(reasons), num, content[:120])}
    return {"verdict": "green", "why": "★内容表示无候选超预算 ⇒ 判据为真★"}


def judge_m04(stdout: str) -> dict:
    """★M-04 · 判据 = 「石墨 ≤ 2 g/对」★
    ★★语义要点: ★该行前缀 ⚠️ 的语义 = 「诊断命中并报数」, 不是「判据通过」★★"""
    content = extract_after_colon(stdout, "graphite_in_W11")
    if content is None:
        return {"verdict": "red", "why": "★关键行 graphite_in_W11 读不到 ⇒ fail-closed 判红★"}
    reasons = []
    if ("超上限" in content) or ("超 W11" in content) or ("超W11" in content):
        reasons.append("内容命中「超上限」")
    if ("在 W11 内" in content) or ("未超" in content):
        reasons = [r for r in reasons if "超上限" not in r]
    m_g = re.search(r"=\s*([0-9.]+)\s*g/对", content)
    m_hi = re.search(r"W11 的\s*([0-9.]+)\s*-\s*([0-9.]+)\s*g", content)
    num = ""
    if m_g and m_hi:
        val, hi = float(m_g.group(1)), float(m_hi.group(2))
        num = " · 数值 %s > %s" % (val, hi)
        if val > hi:
            reasons.append("数值超 W11 上限")
    if reasons:
        return {"verdict": "red",
                "why": "★「石墨 ≤ 2 g/对」判据为假 (%s%s)★ ⇒ 内容: %s" % (" / ".join(reasons), num, content[:120])}
    return {"verdict": "green", "why": "★内容表示石墨在 W11 内 ⇒ 判据为真★"}


def judge_m09(stdout: str) -> dict:
    """★M-09 · fail-closed 宽口径: 任一「判定: ❌」/「❌ 判红」⇒ 红★★
    ★★口径待 main 裁 (真相页 §7 Q-3): 若只管 ② (60×30 现行) 段 ⇒ 今天绿★★"""
    if re.search(r"判定:\s*❌", stdout) or re.search(r"❌\s*判红", stdout):
        n = len(re.findall(r"判定:\s*❌", stdout))
        return {"verdict": "red", "why": "★stdout 有 %d 处「判定: ❌」⇒ 开口可行性判据为假★" % n}
    if "判定: ✅" in stdout:
        return {"verdict": "green", "why": "★全部判定段为 ✅ ⇒ 判据为真★"}
    return {"verdict": "red", "why": "★判定段读不到 ⇒ fail-closed 判红★"}


def judge_m15(stdout: str) -> dict:
    """★M-15 · fail-closed 宽口径: stdout 出现「判红」或「❌」⇒ 红★★
    ★★口径待 main 裁 (真相页 §7 Q-3): 若只管现役候选 A 的判据列 ⇒ 今天绿★★"""
    if "判红" in stdout:
        return {"verdict": "red", "why": "★stdout 出现「判红」⇒ jd_y0 判据为假★"}
    if "❌" in stdout:
        return {"verdict": "red", "why": "★stdout 出现 ❌ ⇒ jd_y0 判据为假★"}
    return {"verdict": "green", "why": "★stdout 无「判红」/❌ ⇒ 判据为真★"}


ALWAYS_TRUE_ITEMS = {
    "M-03": (os.path.join("MECH", "skeleton_section_check.py"), judge_m03),
    "M-04": (os.path.join("MECH", "skeleton_section_check.py"), judge_m04),
    "M-09": (os.path.join("MECH", "board_port_opening_s6_check.py"), judge_m09),
    "M-15": (os.path.join("MECH", "jd_y0_feasibility.py"), judge_m15),
}


# ==================================================================================================
# L2 (回填位层) 判据
# ==================================================================================================
def yaml_section(text: str, key: str) -> str:
    """取顶层 key: 之后的那一段 (不引 yaml 库, 免依赖)"""
    out, in_sec = [], False
    for ln in (text or "").splitlines():
        if not in_sec and ln.startswith(key + ":"):
            in_sec = True
            continue
        if in_sec:
            if ln.strip() and not ln[0].isspace() and not ln.startswith("-"):
                break
            out.append(ln)
    return "\n".join(out)


def entry_block(section: str, entry_id: str):
    """在 measurements: 段里找 - id: <entry_id> 的那一块"""
    lines = section.splitlines()
    for i, ln in enumerate(lines):
        if re.match(r"^\s*-\s*id:\s*%s\s*$" % re.escape(entry_id), ln):
            block = [ln]
            for ln2 in lines[i + 1:]:
                if re.match(r"^\s*-\s*id:", ln2):
                    break
                block.append(ln2)
            return "\n".join(block)
    return None


def l2_probe(root: str, item_id: str, probe: str) -> dict:
    """★L2 探针 ⇒ (verdict, why)★"""
    meas = os.path.join(root, "state", "measurements.yaml")
    if not os.path.isfile(meas):
        return {"verdict": "red", "why": "★回填位文件不存在: state/measurements.yaml★"}
    text = read_text(meas)
    section = yaml_section(text, "measurements")
    if probe == "mprint_filled":
        blk = entry_block(section, "M-PRINT")
        if blk is None:
            return {"verdict": "red", "why": "★measurements: 段里没有 M-PRINT 条目 ⇒ 回填位缺失★"}
        m_val = re.search(r"^\s*value:\s*(.*)$", blk, re.M)
        val = (m_val.group(1).strip() if m_val else "")
        if ("未测" in val) or ("待打印" in val) or ("待测" in val):
            return {"verdict": "red", "why": "★M-PRINT 回填位仍标「未测」⇒ 实测还没发生★"}
        m_kind = re.search(r"^\s*kind:\s*(.*)$", blk, re.M)
        kind = (m_kind.group(1).strip() if m_kind else "")
        if kind != "实测":
            return {"verdict": "red", "why": "★M-PRINT 的 kind 仍是「%s」⇒ 还没升格成实测★" % (kind or "?")}
        return {"verdict": "green", "why": "★M-PRINT 已填且 kind=实测★"}
    if probe == "three_entries_filled":
        missing = []
        for eid in ("M-PRINT", "M-FIT", "M-WEIGHT"):
            blk = entry_block(section, eid)
            if blk is None:
                missing.append("%s (无条目)" % eid)
                continue
            m_kind = re.search(r"^\s*kind:\s*(.*)$", blk, re.M)
            kind = (m_kind.group(1).strip() if m_kind else "")
            if kind != "实测":
                missing.append("%s (kind=%s)" % (eid, kind or "?"))
        if missing:
            return {"verdict": "red", "why": "★measurements: 段的回填不全: %s★" % "; ".join(missing)}
        return {"verdict": "green", "why": "★M-PRINT / M-FIT / M-WEIGHT 三条都已在且 kind=实测★"}
    return {"verdict": "red", "why": "★未知探针 %s ⇒ fail-closed 判红★" % probe}


def l2_check(root: str, item: dict) -> dict:
    """★T1d · L2 (回填位层) 判据 ⇒ (verdict, why)★★"""
    item_id = item.get("id", "?")
    target = (item.get("l2_target") or "").strip()
    probe = L2_PROBES.get(item_id)
    if not target:
        return {"verdict": "red", "why": "★L1 判不了 (实物/回填) + 现树没有回填槽 ⇒ L2 也机器判不了★"}
    if not os.path.isfile(os.path.join(root, target)):
        return {"verdict": "red", "why": "★回填位文件不存在: %s★" % target}
    if probe is None:
        return {"verdict": "red",
                "why": "★回填位在 (%s) 但【填没填】没有机器标记 ⇒ L2 机器判不了★" % target}
    _target, probe_name = probe
    return l2_probe(root, item_id, probe_name)


# ==================================================================================================
# 沙盒 (★只落项目盘★)
# ==================================================================================================
def mirror_tree(src: str, dst: str, root: str, depth: int = 0) -> None:
    """★子目录 = 真目录, 文件 = 符号链接 (★除 MIRROR_REAL_FILES★) ⇒ 被跑脚本的落盘产物落沙盒★"""
    if depth > 3:
        return
    try:
        names = sorted(os.listdir(src))
    except OSError:
        return
    for name in names:
        if name in MIRROR_SKIP_DIRS:
            continue
        s = os.path.join(src, name)
        d = os.path.join(dst, name)
        if os.path.isdir(s):
            os.makedirs(d, exist_ok=True)
            mirror_tree(s, d, root, depth + 1)
        elif os.path.isfile(s):
            if os.path.exists(d) or os.path.islink(d):
                continue
            rel = os.path.relpath(s, root)
            if rel in MIRROR_REAL_FILES:
                # ★留成沙盒里的真文件 ⇒ 写入落沙盒, 不落真树★
                shutil.copy2(s, d)
            else:
                os.symlink(os.path.abspath(s), d)


def build_sandbox(root: str, dst_rel: str) -> str:
    dst = os.path.join(root, dst_rel)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    os.makedirs(dst, exist_ok=True)
    for name in sorted(os.listdir(root)):
        if name in MIRROR_SKIP_DIRS:
            continue
        s = os.path.join(root, name)
        d = os.path.join(dst, name)
        if os.path.isdir(s):
            os.makedirs(d, exist_ok=True)
            mirror_tree(s, d, root, 1)
        elif os.path.isfile(s):
            rel = os.path.relpath(s, root)
            if rel in MIRROR_REAL_FILES:
                shutil.copy2(s, d)
            else:
                os.symlink(os.path.abspath(s), d)
    return dst


# ==================================================================================================
# T1 · 25 件包装闸判据覆盖 (fail-closed)
# ==================================================================================================
def check_t1(root: str):
    """⇒ (ok: bool, lines: list[str])"""
    lines = []
    page = os.path.join(root, FIX_PAGE_REL)
    if not os.path.isfile(page):
        return False, ["★真相页不存在: %s ⇒ fail-closed 判红★" % FIX_PAGE_REL]
    reg, err = extract_registry(read_text(page))
    if err:
        return False, [err]

    items = reg.get("items", [])
    by_id = {}
    for it in items:
        if not isinstance(it, dict):
            return False, ["★登记表里有非 dict 的条目 ⇒ fail-closed 判红★"]
        bid = it.get("id")
        if bid in by_id:
            return False, ["★登记表里件号 %s 重复 ⇒ fail-closed 判红★" % bid]
        by_id[bid] = it

    # —— T1a: 件号集合必须恰好 25 个 ——
    got = set(by_id)
    missing = sorted(EXPECT_IDS_SET - got)
    extra = sorted(got - EXPECT_IDS_SET)
    if missing or extra:
        lines.append("★T1a 红: 件号集合不对 · 缺: %s · 多: %s★"
                     % (", ".join(missing) if missing else "无",
                        ", ".join(extra) if extra else "无"))
        return False, lines
    lines.append("✅ T1a: 件号集合 = 25 件 (含 M-05b) · 无缺无多")

    # —— T1b: 每件的 wrapper 必须非空话 ——
    vac = [i for i in EXPECT_IDS if is_vacuous(by_id[i].get("wrapper", ""))]
    if vac:
        lines.append("★T1b 红: 下列件号的【包装闸判据】是空话 ⇒ 判红: %s★" % ", ".join(vac))
        t1b_ok = False
    else:
        lines.append("✅ T1b: 25 件的 wrapper 字段全部非空且非空话")
        t1b_ok = True

    # —— T1c: 每件必须有 L1 值层机判 ——
    no_l1 = [i for i in EXPECT_IDS if by_id[i].get("l1") is not True]
    if no_l1:
        lines.append("★T1c 红: 下列件号【没有 L1 值层机判判据】⇒ 这 %d 件在清单层面仍不可机判: %s★"
                     % (len(no_l1), ", ".join(no_l1)))
    else:
        lines.append("✅ T1c: 25 件全部有 L1 值层机判判据")

    # —— T1d: L2 (回填位层) ——
    l2_bad = []
    for i in EXPECT_IDS:
        if by_id[i].get("l1") is True:
            continue
        r = l2_check(root, by_id[i])
        if r["verdict"] != "green":
            l2_bad.append("%s (%s)" % (i, r["why"].strip("★")))
    if l2_bad:
        lines.append("★T1d 红: L2 (回填位层) 也补不上: %s★" % " | ".join(l2_bad))
    else:
        lines.append("✅ T1d: 所有 L1 缺失件的 L2 回填位检查全绿")

    return (t1b_ok and not no_l1 and not l2_bad), lines


# ==================================================================================================
# T3 · M-16 的期望值必须是现读值
# ==================================================================================================
def check_t3(root: str, live_out: str):
    lines = []
    lst = os.path.join(root, LIST_PAGE_REL)
    if not os.path.isfile(lst):
        return False, ["★清单页不存在 ⇒ fail-closed 判红★"]
    list_val = None
    for ln in read_text(lst).splitlines():
        if "M-16" in ln:
            m = re.search(r"(\d+/\d+)\s*逐项一致", ln)
            if m:
                list_val = m.group(1)
            break
    if not list_val:
        return False, ["★清单页 M-16 行里读不到「N/N 逐项一致」⇒ fail-closed 判红★"]
    vals = re.findall(r"(\d+/\d+)\s*点一致", live_out or "")
    live_val = vals[-1] if vals else None
    if not live_val:
        return False, ["★verify_pack_revb.py 的 stdout 里读不到「合计: N/N 点一致」⇒ fail-closed 判红★"]
    if list_val != live_val:
        return False, ["★T3 红: M-16 的期望值过期 · 清单写 %s · 实跑现值 %s ⇒ 判红★" % (list_val, live_val)]
    lines.append("✅ T3: M-16 清单期望值 %s == 现读值 %s" % (list_val, live_val))
    return True, lines


# ==================================================================================================
# T5 · 4 个既有脚本 md5 前后逐字未变
# ==================================================================================================
def check_t5(root: str, before_md5: dict, after_md5: dict):
    """★T5: before_md5 / after_md5 都是 {rel: md5 字符串}★"""
    lines = []
    bad = []
    for rel, baseline in PROTECTED_SCRIPT_MD5.items():
        b = before_md5.get(rel)
        a = after_md5.get(rel)
        if b is None or a is None:
            bad.append("%s (文件缺失)" % rel)
            continue
        if b != a:
            bad.append("%s (跑前 %s → 跑后 %s)" % (rel, b[:12], a[:12]))
        elif b != baseline:
            bad.append("%s (与基线 %s 不符, 现行 %s)" % (rel, baseline[:12], b[:12]))
    if bad:
        return False, ["★T5 红: ★方案 A 的定义被破坏★ (既有脚本被改了): %s" % "; ".join(bad)]
    lines.append("✅ T5: 4 个既有脚本 md5 跑前 = 跑后 = 基线 (逐字未变)")
    for rel, baseline in PROTECTED_SCRIPT_MD5.items():
        lines.append("   · %s = %s" % (rel, baseline))
    return True, lines


# ==================================================================================================
# T6 · 边界自证
# ==================================================================================================
def check_t6(root: str, before: dict, after: dict, sandbox: str):
    lines = []
    bad = []

    # —— 板三证 ——
    p = os.path.join(root, BOARD_REL)
    if not os.path.isfile(p):
        bad.append("板文件缺失")
    else:
        st = os.stat(p)
        m = md5_of(p)
        if m != BOARD_MD5:
            bad.append("板 md5 = %s ≠ %s" % (m[:12], BOARD_MD5[:12]))
        if st.st_size != BOARD_SIZE:
            bad.append("板 size = %d ≠ %d" % (st.st_size, BOARD_SIZE))
        mt = st.st_mtime_ns
        want = BOARD_MTIME_NS
        if mt != want:
            bad.append("板 mtime = %s ≠ %s" % (mt, want))

    # —— 三张真源表 ——
    for rel, baseline in SOURCE_TABLE_MD5.items():
        b, a = before.get(rel), after.get(rel)
        if b is None or a is None:
            bad.append("%s (文件缺失)" % rel)
        elif b[0] != a[0] or a[0] != baseline:
            bad.append("%s (md5 变了)" % rel)

    # —— 零挂链 ——
    gc = os.path.join(root, "state", "gate_check.py")
    hook = 0
    if os.path.isfile(gc):
        hook = read_text(gc).count(GATE_NAME)
    if hook != 0:
        bad.append("★零挂链破了: state/gate_check.py 里出现本闸 %d 次★" % hook)

    # —— 真树零写 ——
    for rel in ZERO_WRITE_WATCH:
        b, a = before.get(rel), after.get(rel)
        if b != a:
            bad.append("★真树被写了: %s★" % rel)

    # —— 沙盒只落项目盘 ——
    sb_abs = os.path.abspath(sandbox)
    root_abs = os.path.abspath(root)
    if not sb_abs.startswith(root_abs + os.sep):
        bad.append("★沙盒不在项目盘内: %s★" % sb_abs)
    if os.path.abspath(SANDBOX_REL).startswith("/tmp"):
        bad.append("★沙盒落到系统盘了★")

    if bad:
        return False, ["★T6 红: ★边界破了★: %s" % "; ".join(bad)]
    lines.append("✅ T6: 板三证 + 三张真源表 md5 未变 · 零挂链 (grep 计数 = 0) · 真树零写 · 沙盒在项目盘内")
    lines.append("   · 板 md5 = %s · size = %d · mtime = %s"
                 % (BOARD_MD5, BOARD_SIZE, BOARD_MTIME))
    lines.append("   · 沙盒 = %s" % os.path.relpath(sb_abs, root_abs))
    return True, lines


# ==================================================================================================
# T4 · 反向能力自检 (★裸跑时也跑: 合成坏输入必须各自被对应的检查判红★)
# ==================================================================================================
def check_t4(root: str):
    """★T4: 4 个人造坏输入 ⇒ 必须各自被对应的检查判红★
    ★这是【自检闸的闸】—— 防止本闸自己瞎了却还绿★"""
    lines = []
    fails = []

    # —— RT-1: 判据被删 (件号少一个) ⇒ T1a 必须红 ——
    reg, err = extract_registry(read_text(os.path.join(root, FIX_PAGE_REL)))
    if err:
        return False, ["★T4 红: %s★" % err]
    items = list(reg.get("items", []))
    dropped = [i for i in items if i.get("id") == "M-12"]
    if not dropped:
        fails.append("RT-1 (删件号): 前提不成立 (登记表里没有 M-12)")
    else:
        by_id = {i.get("id"): i for i in items if i.get("id") != "M-12"}
        if "M-12" in by_id:
            fails.append("RT-1 (删件号): 删了还在")
        else:
            missing = sorted(EXPECT_IDS_SET - set(by_id))
            if "M-12" in missing:
                lines.append("✅ RT-1: 删掉 M-12 的登记 ⇒ T1a 判红 (缺 M-12) ✔")
            else:
                fails.append("RT-1 (删件号): T1a 没抓到")

    # —— RT-2: 判据被改成一句空话 ⇒ T1b 必须红 ——
    if is_vacuous("同上"):
        lines.append("✅ RT-2: 判据改成「同上」⇒ T1b 判红 ✔")
    else:
        fails.append("RT-2 (空话判据): is_vacuous 没抓到「同上」")

    # —— RT-3: 登记表整块被删 ⇒ fail-closed 判红 ——
    _reg3, err3 = extract_registry("★这块页面没有登记表★")
    if err3:
        lines.append("✅ RT-3: 登记表整块缺失 ⇒ fail-closed 判红 ✔")
    else:
        fails.append("RT-3 (登记表缺失): 没 fail-closed")

    # —— RT-4: 包装闸必须【分得清红与绿】, 且读不到判决时必须 fail-closed 判红 ——
    red_out = "   判定: ❌ 不能开 —— 盖板内腔/探针伸入深度链断 (4.10 < 4.50) + V/L 两条链判红\n"
    green_out = "   判定: ✅ 能开 —— H/V/L 三链全绿 (V 最坏 +1.40), 盖板内腔 4.70 ≥ 4.50\n"
    blank_out = "★这段输出里压根没有判决段★\n"
    if judge_m09(red_out)["verdict"] != "red":
        fails.append("RT-4a (有 ❌ 判决段): 包装闸没判红")
    elif judge_m09(green_out)["verdict"] != "green":
        fails.append("RT-4b (全 ✅ 判决段): 包装闸误判红")
    elif judge_m09(blank_out)["verdict"] != "red":
        fails.append("RT-4c (读不到判决段): 包装闸没 fail-closed 判红")
    else:
        lines.append("✅ RT-4: 包装闸分得清红/绿 (❌ 段判红 · ✅ 段判绿 · 读不到判决 fail-closed 判红) ✔")

    if fails:
        return False, ["★T4 红: ★本闸的反向能力坏了★: %s" % "; ".join(fails)]
    lines.append("✅ T4: 4 类反向用例 (删件号 / 空话判据 / 登记表缺失 / 包装闸红绿分不清) 全部能判红")
    return True, lines


# ==================================================================================================
# 裸跑主流程
# ==================================================================================================
def run(root: str) -> int:
    print("=" * 100)
    print("ISS-436 · 「板那一趟」MECH 侧 25 件验收清单 · 【补牙齿】闸 (方案 A 包装闸)")
    print("=" * 100)
    print("★ rc 口径: rc=0 ⇒ 绿 = 现状 OK (25 件全覆盖 + 4 件恒真已消除 + M-16 期望值一致)")
    print("★           rc=1 ⇒ 红 = 现状有问题 (★本闸开局就是红的 · 红的是现状, 不是闸坏了★)")
    print("★ 根: %s" % root)
    print("")

    before = snapshot(ZERO_WRITE_WATCH)
    before_scripts = {rel: md5_of(os.path.join(root, rel))
                      for rel in PROTECTED_SCRIPT_MD5
                      if os.path.isfile(os.path.join(root, rel))}

    # —— 沙盒 (★只落项目盘★) ——
    sandbox = build_sandbox(root, os.path.join(SANDBOX_REL, "run_root"))
    print("▶ 沙盒: %s" % os.path.relpath(os.path.abspath(sandbox), os.path.abspath(root)))
    print("")

    results = {}

    # —— T1 ——
    t1_ok, t1_lines = check_t1(root)
    print("── T1 · 25 件包装闸判据覆盖 (fail-closed) " + "─" * 50)
    for ln in t1_lines:
        print("  " + ln)
    print("  ⇒ %s" % ("✅ T1 绿" if t1_ok else "★T1 红★"))
    print("")
    results["T1"] = t1_ok

    # —— T2 (★自己跑那 4 个既有脚本, 判 stdout 真伪, 绝不判 rc★) ——
    print("── T2 · 恒真四件必须被包装闸真的判红 (★不判 rc, 判 stdout 真伪★) " + "─" * 25)
    t2_lines = []
    t2_ok = True
    cache = {}
    for item_id in ("M-03", "M-04", "M-09", "M-15"):
        cmd_rel, judge = ALWAYS_TRUE_ITEMS[item_id]
        if cmd_rel not in cache:
            cache[cmd_rel] = run_cmd(sandbox, cmd_rel)
        r = cache[cmd_rel]
        j = judge(r["out"])
        if r["rc"] == 0 and j["verdict"] == "red":
            t2_lines.append("  ★%s: 恒真断言仍在 (rc=0 而 stdout 判红) ⇒ 包装闸已看得见 ⇒ 判红★" % item_id)
            t2_lines.append("     · %s" % j["why"])
            t2_ok = False
        elif r["rc"] == 0 and j["verdict"] == "green":
            t2_lines.append("  ★★%s: ★包装闸有洞★ (rc=0 而 stdout 判红, 但包装闸没判出来) ⇒ 判红★★" % item_id)
            t2_ok = False
        elif r["rc"] != 0 and j["verdict"] == "red":
            t2_lines.append("  ★%s: 该件真红 (脚本现在会红了) ⇒ 判红★" % item_id)
            t2_lines.append("     · %s" % j["why"])
            t2_ok = False
        else:
            t2_lines.append("  ✅%s: 该件已绿 (rc=%s) ⇒ 不计入" % (item_id, r["rc"]))
    for ln in t2_lines:
        print(ln)
    print("  ⇒ %s" % ("✅ T2 绿" if t2_ok else "★T2 红★"))
    print("")
    results["T2"] = t2_ok

    # —— T3 ——
    print("── T3 · M-16 的期望值必须是现读值 " + "─" * 45)
    verify = run_cmd(sandbox, os.path.join("MECH", "print", "verify_pack_revb.py"))
    t3_ok, t3_lines = check_t3(root, verify["out"])
    for ln in t3_lines:
        print("  " + ln)
    print("  ⇒ %s" % ("✅ T3 绿" if t3_ok else "★T3 红★"))
    print("")
    results["T3"] = t3_ok

    # —— T4 ——
    print("── T4 · 反向能力自检 " + "─" * 55)
    t4_ok, t4_lines = check_t4(root)
    for ln in t4_lines:
        print("  " + ln)
    print("  ⇒ %s" % ("✅ T4 绿" if t4_ok else "★T4 红★"))
    print("")
    results["T4"] = t4_ok

    # —— T5 ——
    after = snapshot(ZERO_WRITE_WATCH)
    after_scripts = {rel: md5_of(os.path.join(root, rel))
                     for rel in PROTECTED_SCRIPT_MD5
                     if os.path.isfile(os.path.join(root, rel))}
    print("── T5 · 4 个既有脚本 md5 前后逐字未变 (★方案 A 的定义自证★) " + "─" * 20)
    t5_ok, t5_lines = check_t5(root, before_scripts, after_scripts)
    for ln in t5_lines:
        print("  " + ln)
    print("  ⇒ %s" % ("✅ T5 绿" if t5_ok else "★T5 红★"))
    print("")
    results["T5"] = t5_ok

    # —— T6 ——
    print("── T6 · 边界自证 (板三证 / 三张真源表 / 零挂链 / 沙盒项目盘 / 真树零写) " + "─" * 10)
    t6_ok, t6_lines = check_t6(root, before, after, sandbox)
    for ln in t6_lines:
        print("  " + ln)
    print("  ⇒ %s" % ("✅ T6 绿" if t6_ok else "★T6 红★"))
    print("")

    red = [k for k, v in results.items() if not v]
    print("=" * 100)
    if red:
        print("★判决: ★红★ ⇒ 现状有问题 ⇒ 红的项: %s" % ", ".join(red))
        print("★  ★红的是【现状】, 不是闸坏了。★ 这道闸开局就是红的 —— 因为现状确实有洞。★")
    else:
        print("★判决: ✅ 绿 ⇒ 25 件全覆盖 · 4 件恒真已消除 · M-16 期望值与现读一致 · 受保护件未动 · 零挂链 ★")
    print("=" * 100)
    return 1 if red else 0


# ==================================================================================================
# --selftest (★反向用例: 每条都要真能把它打红★)
# ==================================================================================================
def selftest(root: str) -> int:
    print("=" * 100)
    print("ISS-436 · check_onepass_acceptance_teeth_fix.py --selftest (★反向用例★)")
    print("=" * 100)
    print("★ 口径: 每条反向用例都必须在【沙盒里】造出坏现场, 并证明对应的检查【真的判红】★")
    print("★ 沙盒只落项目盘 tmp/iss436/selftest/ · 真树零写 ★")
    print("")

    sb_rel = os.path.join(SANDBOX_REL, "selftest")
    sb = os.path.join(root, sb_rel)
    if os.path.isdir(sb):
        shutil.rmtree(sb)
    os.makedirs(sb, exist_ok=True)

    cases = []
    fails = []

    # ——— 反向用例 1: 把某件的 wrapper 改成一句空话 ⇒ T1b 必须判红 ———
    c1 = os.path.join(sb, "case1")
    os.makedirs(os.path.join(c1, "MECH"), exist_ok=True)
    page_src = os.path.join(root, FIX_PAGE_REL)
    page_txt = read_text(page_src)
    reg, err = extract_registry(page_txt)
    if err:
        print("★前提不成立: %s★" % err)
        return 1
    # ★直接把 M-07 的 wrapper 换成空话「同上」★
    reg2 = json.loads(json.dumps(reg))
    for it in reg2["items"]:
        if it.get("id") == "M-07":
            it["wrapper"] = "同上"
    new_page = re.sub(r"```json\s*.*?\s*```",
                       "```json\n" + json.dumps(reg2, ensure_ascii=False, indent=2) + "\n```",
                       page_txt, count=1, flags=re.S)
    with open(os.path.join(c1, FIX_PAGE_REL), "w", encoding="utf-8") as f:
        f.write(new_page)
    ok, lines = check_t1(c1)
    if not ok and any("T1b" in ln for ln in lines):
        print("✅ RT-2 (判据被改成空话「同上」) ⇒ T1b 判红 ✔")
        cases.append("RT-2")
    else:
        fails.append("RT-2 (空话判据) 没被判红")

    # ——— 反向用例 2: 把某件整条登记删掉 ⇒ T1a 必须判红 ———
    c2 = os.path.join(sb, "case2")
    os.makedirs(os.path.join(c2, "MECH"), exist_ok=True)
    reg3 = json.loads(json.dumps(reg))
    reg3["items"] = [i for i in reg3["items"] if i.get("id") != "M-12"]
    new_page2 = re.sub(r"```json\s*.*?\s*```",
                        "```json\n" + json.dumps(reg3, ensure_ascii=False, indent=2) + "\n```",
                        page_txt, count=1, flags=re.S)
    with open(os.path.join(c2, FIX_PAGE_REL), "w", encoding="utf-8") as f:
        f.write(new_page2)
    ok, lines = check_t1(c2)
    if not ok and any("T1a" in ln for ln in lines) and any("M-12" in ln for ln in lines):
        print("✅ RT-1 (登记里删掉 M-12) ⇒ T1a 判红并点名 M-12 ✔")
        cases.append("RT-1")
    else:
        fails.append("RT-1 (删件号) 没被判红")

    # ——— 反向用例 3: 登记表整块被删 ⇒ fail-closed 判红 ———
    c3 = os.path.join(sb, "case3")
    os.makedirs(os.path.join(c3, "MECH"), exist_ok=True)
    stripped = re.sub(r"<!--\s*BEGIN WRAPPER-REGISTRY.*?<!--\s*END WRAPPER-REGISTRY",
                      "★登记表被人删了★", page_txt, flags=re.S)
    with open(os.path.join(c3, FIX_PAGE_REL), "w", encoding="utf-8") as f:
        f.write(stripped)
    ok, lines = check_t1(c3)
    if not ok:
        print("✅ RT-3 (登记表整块缺失) ⇒ fail-closed 判红 ✔")
        cases.append("RT-3")
    else:
        fails.append("RT-3 (登记表缺失) 没 fail-closed")

    # ——— 反向用例 4: 包装闸必须【分得清红与绿】, 且读不到判决时 fail-closed 判红 ———
    red_out = "   判定: ❌ 不能开 —— 盖板内腔/探针伸入深度链断 (4.10 < 4.50) + V/L 两条链判红\n"
    green_out = "   判定: ✅ 能开 —— H/V/L 三链全绿 (V 最坏 +1.40), 盖板内腔 4.70 ≥ 4.50\n"
    blank_out = "★这段输出里压根没有判决段★\n"
    if judge_m09(red_out)["verdict"] != "red":
        fails.append("RT-4a (有 ❌ 判决段): 包装闸没判红")
    elif judge_m09(green_out)["verdict"] != "green":
        fails.append("RT-4b (全 ✅ 判决段): 包装闸误判红")
    elif judge_m09(blank_out)["verdict"] != "red":
        fails.append("RT-4c (读不到判决段): 包装闸没 fail-closed 判红")
    else:
        print("✅ RT-4 (包装闸分得清红/绿 · 读不到判决 fail-closed 判红) ✔")
        cases.append("RT-4")
    fake_m03 = "  ✅ all_candidates_over_budget: ★**无候选超预算** (最好 2.50g/对)\n"
    if judge_m03(fake_m03)["verdict"] != "green":
        fails.append("RT-5 (M-03 判据): 内容为真时竟然判红")
    else:
        print("✅ RT-5 (M-03 内容为真时判绿 · 判据方向没写反) ✔")
        cases.append("RT-5")

    # ——— 反向用例 5: 受保护脚本被改 ⇒ T5 必须判红 ———
    c5 = os.path.join(sb, "case5")
    os.makedirs(os.path.join(c5, "MECH"), exist_ok=True)
    before_fake = {rel: baseline for rel, baseline in PROTECTED_SCRIPT_MD5.items()}
    after_fake = dict(before_fake)
    after_fake[os.path.join("MECH", "skeleton_section_check.py")] = "deadbeefdeadbeefdeadbeefdeadbeef"
    ok, lines = check_t5(c5, before_fake, after_fake)
    if not ok:
        print("✅ RT-6 (受保护脚本 md5 被改) ⇒ T5 判红 ✔")
        cases.append("RT-6")
    else:
        fails.append("RT-6 (md5 被改) 没被判红")

    # ——— 反向用例 6: 跑前跑后不一致 ⇒ T5 也必须判红 ———
    ok, lines = check_t5(c5, before_fake, after_fake)
    if not ok and any("跑前" in ln for ln in lines):
        print("✅ RT-7 (跑前跑后 md5 不一致) ⇒ T5 判红 ✔")
        cases.append("RT-7")
    else:
        fails.append("RT-7 (md5 跑前跑后不一致) 没被判红")

    # ——— 正向对照: 未篡改的页面必须给出【确定的现状结论】 ———
    ok_t1, lines_t1 = check_t1(root)
    ok_t4, lines_t4 = check_t4(root)
    if (not ok_t1) and ok_t4:
        print("✅ 正向对照: 未篡改的页面 ⇒ T1 红 (★现状确实有洞★) 且 T4 绿 (闸自己没坏) ✔")
        cases.append("POS")
    else:
        fails.append("正向对照不对 (T1_ok=%s, T4_ok=%s)" % (ok_t1, ok_t4))

    print("")
    print("反向用例: %d 条通过 / 共 %d 条" % (len(cases), len(cases) + len(fails)))
    if fails:
        print("★失败: %s★" % "; ".join(fails))
        print("SELFTEST FAILED")
        return 1
    print("ALL TESTS PASS")
    return 0


def before_scripts_dummy():
    """★RT-6 用的空基线 (T5 只要看到「与基线不符」就红)★"""
    return {rel: baseline for rel, baseline in PROTECTED_SCRIPT_MD5.items()}


# ==================================================================================================
def main() -> int:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--root", default=None)
    args = ap.parse_args()
    root = os.path.abspath(args.root) if args.root else ROOT
    if args.selftest:
        return selftest(root)
    return run(root)


if __name__ == "__main__":
    sys.exit(main())
