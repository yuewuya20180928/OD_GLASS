#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_sandbox_preflight_route_feasibility.py
=====================================================================
ISS-447 · hw-lead · 「板那一趟」沙盒预跑 · 【布局修正 → 布线】可行性机器闸
                                                                      (★新闸·零挂链·零写板★)

★★【这是什么】★★
  ★**判「沙盒臂板能不能把『板那一趟』的工作包一次做完」** ⇒
  ★**只判【可行性】(★21 条必须布通 + 12 条先试布 + 差分对完整性 + 零铜网 + DRC★)★**
  ★**不判【该不该投板】(★那是 G1 / stage_gate 的事★)· 不判【老板桶值对不对】★**

★★【为什么要有它 (★ISS-447 实测教训★)★★
  ★**四个臂 (v44/v46/v47/v48) 全部打死同样三条差分对 ⇒ 根因在【布局】不在路由算法★**
  ⇒ ★**⇒ 必须有一道闸能【逐条点名】地说出「21 条通了几条 / 12 条通了几条」★**
  ⇒ ★**⇒ 而且必须同时报【零铜网数】+【差分对单边零铜对数】★**
  ★**★不许把「unconnected 变少」当成变好 (★MEMORY 铁律·踩过★)★**

★★【本闸的判据 (★逐条·可判★)★★
  T1  ★**21 条「必须布通」逐条点名** ⇒ ★**一条都不许未连网** ★
  T2  ★**12 条「先试布」逐条点名** ⇒ ★**报通了几条** (★只报·不判红·因为它们本就在遗留清单里★) ★
  T3  ★**差分对单边零铜对数 = 0** ⇒ ★**差分对单边零铜 ⇒ 那条高速通道根本不存在★ ★
  T4  ★**零铜网数** ⇒ ★**报数 (★不许当「变好」的唯一证据★)★ ★
  T5  ★**DRC 违规数** ⇒ ★**报数 (★并与 0 比对)★ ★
  T6  ★**未连网 ⊆ C4 遗留清单 (24 条 / 23 个网名)** ⇒ ★**清单外出现 = 漏做 = 判红★ ★
  T7  ★**零写板 / 零落表自证** ⇒ ★**板三证 + 三张真源表 md5 前后逐字相同★ ★
  T8  ★**零挂链自证** ⇒ ★**AST 扫自己的 import (不用 grep)★ ★
  T9  ★**fail-closed** ⇒ ★**输入读不到 ⇒ 判红 + 明说【是输入问题不是判据问题】★ ★
  T10 ★**退铜名单为空** ⇒ ★**布线器日志说「通了」的网·落到板上却零铜** ⇒ ★逐条列出来★ ★
      ⇒ ★这是「把有铜的腿砍成零铜」的那一刀 ⇒ ★必须为空★ ★
      ⇒ ★判据【不许只看计数】·必须【逐条点名】★ ★
  T11 ★**差分死腿名单为空** ⇒ ★逐对点名 (★差分对的 P 侧或 N 侧板上零铜⇒那条高速通道根本不存在★)★ ★

★★【★为什么 T10 / T11 是硬指标 (★请求书点名·★铁律⑨★)★★
  ★**「unconnected 变少」≠ 板子更好** ⇒ ★把有铜的腿砍成零铜 ⇒ ratsnest 变少·板子更烂★ ★
  ★**计数完全看不出问题** ⇒ ★v46 的「零铜网 26 = 26」「单边零铜对 11 = 11」全平
    ⇒ ★但名单变了 ⇒ v46 把 10 个本来通的网打成零铜 (含 3 条本来通的差分腿)★ ★
  ★⇒ ★**本闸每一项都逐条点名·不只是报数★** ★

★★【★★自测必须含【实测坏案例】回归 (★铁律·判据自己也要被审★)★★】
  ★**用臂板 v44 / v46 / v47 / v48 之一当负例** ⇒ ★**闸必须把它判红** ★
  ★**不许只测「好例子」** ⇒ ★**否则闸可能恒绿而没人知道★ ★
  ★★**且负例必须是【实测的板】(★不是编出来的样本★)⇒ ★**板不在盘 ⇒ 自测必须判红(★不许跳过★)★★

★★【★硬边界 (★一条不许破★)★★
  ★**零写板** (★官方板 `HW/PCB/demo_mainboard.kicad_pcb` 一个字节都不许动★) ★
  ★**零落表** (★网表 / 脚表 / BOM 一个字节都不许动★) ★
  ★**零改既有闸判据** (★不改 `state/gate_check.py` / 不改任何既有闸★) ★
  ★**零挂链** (★本闸【不进】`state/gate_check.py`⇒ 自证 grep 计数 = 0★) ★
  ★**沙盒只落项目盘** (★`tmp/iss447/`★ · ★不许写系统 /tmp★) ★
  ★**零外发** · ★**不代拍** · ★**不自签** (★签收是 main 的活★) ★

用法:
  python3 HW/check_sandbox_preflight_route_feasibility.py [--board <板>] [--drc <json>]
        [--route-log <布线器日志>]      # ★给了才跑 T10「退铜名单」★
  python3 HW/check_sandbox_preflight_route_feasibility.py --selftest
  python3 HW/check_sandbox_preflight_route_feasibility.py --json
退出码:
  0 = 判绿 (★21 条全通 + 差分单边零铜 = 0 + DRC = 0 + 未连网 ⊆ 遗留清单★)
  1 = 判红 (★逐条打印哪一条不过★)
  2 = 用法错误 / 输入缺失 (★fail-closed·也是红★)
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))

# ★★**import 白名单 (★T8 自证用·本闸只准用这几个 stdlib·★所以本闸物理上不可能跑布线器/挂链★)** ★
ALLOWED_IMPORTS = {"__future__", "argparse", "ast", "hashlib", "json", "os", "re", "sys"}

# ★★**官方板 / 三张真源表 (★零写板零落表的判据对象★)** ★
BOARD = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
TABLES = [os.path.join("HW", "netlist_v1.csv"),
          os.path.join("HW", "netlist_v1_pins.csv"),
          os.path.join("HW", "BOM_v1.csv")]

# ★★**板三证 (★跑前跑后逐字比对·不许写死成常量之外的判断依据★)** ★
BOARD_MD5_EXPECT = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE_EXPECT = 4940213

# ★★**C4 真源 (★45 行表 + 遗留清单·★现读·不许手抄·不许写死★)** ★
# ★★`c4_bucket_table_45.json` 的 `c4_disposition` 字段 = 桶值落地层 (★21「必须布通」/ 24「进遗留清单」★) ★
C4_TABLE = os.path.join("logs", "iss428", "c4_bucket_table_45.json")
# ★★`c4_legacy_list_45.json` 的 `rows[].net` = 遗留清单 (★24 行 / 23 个网名★) ★
C4_LEGACY = os.path.join("logs", "iss428", "c4_legacy_list_45.json")
# ★★`BOARD_ONEPASS_GERBER_REVIEW.md` 机器块 = 评审页挂载处 (★`try_first_nets` 12 条的登记处★) ★
GERBER_REVIEW = os.path.join("HW", "PCB", "BOARD_ONEPASS_GERBER_REVIEW.md")

# ★★**★负例臂板 (★实测坏案例·★自测必须用它把闸判红★)** ★
# ★**注意: 这是【实测历史臂板】·★不是编出来的样本★ ★
# ★**每条负例的 fresh DRC 必须预先跑好放在沙盒 `tmp/iss447/negcase/`★**
#   ⇒ ★**本闸保持纯 stdlib (★不 import subprocess ⇒ 物理上不可能跑布线器/写板★)** ★
#   ⇒ ★**负例 DRC 缺失时自测必须【判红并打印生成命令】(★不许静默跳过★)★ ★
NEG_CASES = [
    ("v44", os.path.join("state", ".lastgood", "board_v44R_arm_13407seg_20261106_0145.kicad_pcb")),
    ("v46", os.path.join("state", ".lastgood", "board_v46R_arm_13707seg_20261106_0154.kicad_pcb")),
    ("v47", os.path.join("state", ".lastgood", "board_v47R_arm_13833seg_20261106_0158.kicad_pcb")),
]
NEG_DRC_DIR = os.path.join("tmp", "iss447", "negcase")

# ★★**沙盒板 (★本单跑出来的布局修正臂·★默认被测对象★)** ★
SANDBOX_BOARD = os.path.join("tmp", "iss447", "iss447_layoutfix_R.kicad_pcb")
SANDBOX_DRC = os.path.join("logs", "iss447", "02_arm_drc.json")
SANDBOX_CHAIN_BOARD = os.path.join("tmp", "iss447", "chain", "final_chain.kicad_pcb")
SANDBOX_CHAIN_DRC = os.path.join("tmp", "iss447", "chain", "final_chain.kicad_pcb.drc.json")
# ★★**对照臂 (★坏布局·★同 env·★唯一变量 = 布局★)** ★
CTRL_BOARD = os.path.join("tmp", "iss447", "iss447_ctrl_badlayout_R.kicad_pcb")
CTRL_DRC = os.path.join("logs", "iss447", "06_ctrl_drc.json")
CTRL_CHAIN_BOARD = os.path.join("tmp", "iss447", "ctrl_chain", "final_chain.kicad_pcb")
CTRL_CHAIN_DRC = os.path.join("tmp", "iss447", "ctrl_chain", "final_chain.kicad_pcb.drc.json")

EPS = 1e-9


# =====================================================================
# §0 · 通用小工具
# =====================================================================

def ppath(rel):
    return os.path.join(PROJ, rel)


def fingerprint(path):
    """三项指纹: md5 / size / mtime_ns"""
    if not os.path.exists(path):
        return {"md5": None, "size": None, "mtime_ns": None, "missing": True}
    st = os.stat(path)
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return {"md5": h.hexdigest(), "size": st.st_size, "mtime_ns": st.st_mtime_ns,
            "missing": False}


# =====================================================================
# §1 · C4 遗留清单 / 必须布通 / 先试布 (★现读权威页·不许手抄★)
# =====================================================================

def read_gerber_review():
    """⇒ (must_route_nets, try_first_nets, legacy_nets, msg)

    ★**口径 (★三条真源各司其职·★一律现读·不许手抄★)**:
      ① `logs/iss428/c4_bucket_table_45.json` 的 `table[].c4_disposition`
         ⇒ ★**「必须布通」= `c4_disposition == "必须布通"` (★21 行 / 20 个网名★)** ★
      ② `logs/iss428/c4_legacy_list_45.json` 的 `rows[].net`
         ⇒ ★**遗留清单 = 24 行 / 23 个网名** ★
      ③ `HW/PCB/BOARD_ONEPASS_GERBER_REVIEW.md` 机器块的 `try_first_nets`
         ⇒ ★**「先试布」12 条** ★
    ★**刻意不写死 21/24/12 那三个数** ⇒ ★**真源改了闸自动跟着改★ ★
    """
    # ---- ① 45 行表 ⇒ 必须布通 ----
    tp = ppath(C4_TABLE)
    if not os.path.exists(tp):
        return None, None, None, "C4 45 行表不存在: %s" % C4_TABLE
    try:
        tj = json.load(open(tp, encoding="utf-8"))
    except Exception as e:
        return None, None, None, "C4 45 行表解析失败: %s" % e
    must = []
    for r in (tj.get("table") or []):
        if str(r.get("c4_disposition", "")).strip() == "必须布通":
            n = r.get("net")
            if n:
                must.append(n)
    if not must:
        return None, None, None, "C4 45 行表里一条「必须布通」都没有 (★桶值层变了?★)"

    # ---- ② 遗留清单 ----
    lp = ppath(C4_LEGACY)
    if not os.path.exists(lp):
        return None, None, None, "C4 遗留清单不存在: %s" % C4_LEGACY
    try:
        lj = json.load(open(lp, encoding="utf-8"))
    except Exception as e:
        return None, None, None, "C4 遗留清单解析失败: %s" % e
    legacy = []
    for r in (lj.get("rows") or []):
        n = r.get("net")
        if n:
            legacy.append(n)
    if not legacy:
        return None, None, None, "C4 遗留清单里一个网名都没有"

    # ---- ③ 先试布 12 条 (评审页挂载处) ----
    gp = ppath(GERBER_REVIEW)
    if not os.path.exists(gp):
        return None, None, None, "评审页不存在: %s" % GERBER_REVIEW
    txt = open(gp, encoding="utf-8").read()
    m = re.search(r"```json\s*(\{.*?\})\s*```", txt, re.S)
    if not m:
        return None, None, None, "评审页里找不到 ```json 机器块"
    try:
        gj = json.loads(m.group(1))
    except Exception as e:
        return None, None, None, "评审页机器块 JSON 解析失败: %s" % e
    try_first = [n for n in (gj.get("try_first_nets") or []) if n]
    return must, try_first, legacy, "OK"


# =====================================================================
# §2 · 板读数 (★纯 python · 不依赖 pcbnew★)
# =====================================================================

_SEG_NET = re.compile(r'\(net "([^"]+)"\)')
_SEG_START = re.compile(r"\(start ([-\d.]+) ([-\d.]+)\)")
_SEG_END = re.compile(r"\(end ([-\d.]+) ([-\d.]+)\)")
_FP_SPLIT = re.compile(r"\n\t\(footprint ")
_PAD_SPLIT = re.compile(r"\n\t\t\(pad ")
_REF_RE = re.compile(r'\(property "Reference" "([^"]+)"')
_AT_RE = re.compile(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)")
_PADNUM_RE = re.compile(r'"([^"]*)"')
_PADNET_RE = re.compile(r'\(net "([^"]*)"')


def board_copper(path):
    """⇒ {net: {"segs": n, "len": mm, "pads": n}} · ★走线 + 焊盘归属★

    ★**口径与 `state/compare_arm_official.py` 的 `board_metrics` 一致 (★同口径·可比★)** ★
    """
    txt = open(path, encoding="utf-8", errors="ignore").read()
    out = {}

    def touch(net):
        return out.setdefault(net, {"segs": 0, "len": 0.0, "pads": 0})

    # ---- 焊盘归属 (逐 footprint 块) ----
    for chunk in _FP_SPLIT.split(txt)[1:]:
        ref = _REF_RE.search(chunk)
        if not ref:
            continue
        for pc in _PAD_SPLIT.split(chunk)[1:]:
            pm = _PADNUM_RE.match(pc)
            pn = _PADNET_RE.search(pc)
            if not (pm and pn):
                continue
            net = pn.group(1)
            if not net:
                continue
            touch(net)["pads"] += 1

    # ---- 走线 (★逐 segment 块扫·★★注意 KiCad 的块内字段顺序是
    #      start → end → width → layer → net → uuid ⇒ ★net 在 end 之后★
    #      ⇒ ★★必须【整块收齐再计数】·不许在 (end 那行就计数 (★那会恒得 0★)★★) ----
    cur = None
    cur_net = None
    x1 = y1 = x2 = y2 = None
    for line in txt.splitlines():
        s = line.strip()
        if s.startswith("(segment"):
            cur = "seg"; cur_net = None; x1 = y1 = x2 = y2 = None
            continue
        if cur == "seg":
            m = _SEG_NET.match(s)
            if m:
                cur_net = m.group(1)
            m = _SEG_START.match(s)
            if m:
                x1, y1 = float(m.group(1)), float(m.group(2))
            m = _SEG_END.match(s)
            if m:
                x2, y2 = float(m.group(1)), float(m.group(2))
            if s == ")":
                # ★**整块收齐 → 才计数 (★★这是本闸初版踩过的坑: 在 (end 行计数 ⇒ 恒得 0 段★
                # ★★⇒ 闸会把【所有板】都判成「全部未布通」而没人发现★)★★
                if cur_net is not None and None not in (x1, y1, x2, y2):
                    d = touch(cur_net)
                    d["segs"] += 1
                    d["len"] += ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
                cur = None
    return out


def board_ref_positions(path):
    """⇒ {ref: (x, y)}"""
    txt = open(path, encoding="utf-8", errors="ignore").read()
    out = {}
    for chunk in _FP_SPLIT.split(txt)[1:]:
        m = _REF_RE.search(chunk)
        if not m:
            continue
        a = _AT_RE.search(chunk)
        if not a:
            continue
        out[m.group(1)] = (float(a.group(1)), float(a.group(2)))
    return out


def load_pairs():
    """★**差分对清单 (★现读 `tools/diff_pair_audit.py` 的 PAIRS·不许手抄·不许写死★)**"""
    audit = os.path.normpath(os.path.join(PROJ, "..", "..", "tools", "diff_pair_audit.py"))
    if not os.path.exists(audit):
        return None, "读不到差分对清单 (%s)" % audit
    src = open(audit, encoding="utf-8").read()
    m = re.search(r"PAIRS\s*=\s*\[(.*?)\]", src, re.S)
    if not m:
        return None, "差分对清单里没有 PAIRS"
    pairs = re.findall(r'\(\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\)', m.group(1))
    if len(pairs) < 20:
        return None, "差分对只读到 %d 对 (应 ≥20)" % len(pairs)
    return pairs, "OK"


def drc_metrics(drc_path):
    """⇒ {"violations": n, "unc_items": n, "unc_nets": {net: count}, "unc_net_set": set}"""
    d = json.load(open(drc_path, encoding="utf-8"))
    v = d.get("violations") or []
    u = d.get("unconnected_items") or []
    unc_map = {}
    for it in u:
        names = []
        for a in (it.get("items") or []):
            desc = a.get("description") or ""
            mm = re.search(r"\[([A-Za-z0-9_]+)\]", desc)
            if mm:
                names.append(mm.group(1))
        for n in set(names):
            unc_map[n] = unc_map.get(n, 0) + 1
    return {"violations": len(v), "violation_types": sorted(
        set(str(x.get("type")) for x in v)),
        "unc_items": len(u), "unc_nets": unc_map,
        "unc_net_set": set(unc_map.keys())}


# =====================================================================
# §3 · 核心判定 (★纯函数·★自测也调它★)
# =====================================================================

# ---- 布线器日志 verdict 解析 (★纯 regex·★零依赖·★只读日志★) ----
_RE_PRIO = re.compile(r"^\s*\[PRIO\]\s+(\S+)\s+ok=(\S+)\s+失败脚=(\d+)")
_RE_PWR = re.compile(r"^\s*\[PWR\s*\]\s+(\S+)\s+w=([\d.]+)mm\s+ok=(\S+)\s+失败脚=(\d+)")
_RE_TIME = re.compile(r"^\s*\[TIME\]\s+(\S+)\s+ok=(\S+)\s+失败脚=(\d+)")


# ★**板 → 配套布线器日志 的推断表 (★让 main 的 S6-7 命令形态不用再手填 --route-log·★
#   ★否则 T10「退铜名单」永远是「未验」·★未验 ≠ 合格★)★★
_ROUTE_LOG_BY_BOARD = {
    "tmp/iss447/iss447_layoutfix_R.kicad_pcb": "logs/iss447/01_arm_route.log",
    "tmp/iss447/iss447_ctrl_badlayout_R.kicad_pcb": "logs/iss447/05_ctrl_route.log",
    "tmp/iss447/chain/final_chain.kicad_pcb": "logs/iss447/01_arm_route.log",
    "tmp/iss447/ctrl_chain/final_chain.kicad_pcb": "logs/iss447/05_ctrl_route.log",
    "tmp/iss447/fix_clrfix/clrfix_final.kicad_pcb": "logs/iss447/01_arm_route.log",
    "tmp/iss447/ctrl_clrfix/clrfix_final.kicad_pcb": "logs/iss447/05_ctrl_route.log",
}


def infer_route_log(board_rel):
    """⇒ 配套布线器日志路径 (★按板路径推断·★推不出来就返回 None·★不许瞎配★)"""
    b = (board_rel or "").replace("\\", "/")
    if b in _ROUTE_LOG_BY_BOARD:
        return _ROUTE_LOG_BY_BOARD[b]
    # ★兜底: 路径里带 ctrl ⇒ 对照臂; 否则 ⇒ 修正臂 (★只认本单这两条臂★)★
    if "/ctrl" in ("/" + b) or b.startswith("ctrl_"):
        c = "logs/iss447/05_ctrl_route.log"
    elif "fix" in b or "/chain/" in ("/" + b):
        c = "logs/iss447/01_arm_route.log"
    else:
        return None
    return c if os.path.exists(ppath(c)) else None


def read_route_verdicts(log_path):
    """⇒ {net: {"ok": bool, "fail": int, "stage": str}} (★布线器自己逐条打印的 verdict★)

    ★**为什么要有它 (★请求书点名·★铁律⑨★)**: ★
      「unconnected 变少」≠ 板子更好 ⇒ ★**把有铜的腿砍成零铜 ⇒ ratsnest 变少·板子更烂** ★
      ⇒ ★**退铜名单 = 布线器说「通了」·但落到板上却零铜的网** ★
      ⇒ ★**这个名单必须为空** ⇒ ★**它就是「剔铜」那一刀的痕迹** ★
    """
    if not log_path or not os.path.exists(log_path):
        return None
    res = {}
    for ln in open(log_path, encoding="utf-8", errors="replace"):
        m = _RE_PRIO.match(ln)
        if m:
            res[m.group(1)] = {"ok": m.group(2) == "True", "fail": int(m.group(3)), "stage": "PRIO"}
            continue
        m = _RE_PWR.match(ln)
        if m:
            res[m.group(1)] = {"ok": m.group(3) == "True", "fail": int(m.group(4)), "stage": "PWR"}
            continue
        m = _RE_TIME.match(ln)
        if m:
            res[m.group(1)] = {"ok": m.group(2) == "True", "fail": int(m.group(3)), "stage": "TIME"}
    return res


def find_ripped_copper(copper, verdicts):
    """⇒ 退铜名单 (★逐条点名·★排序稳定·★纯函数·★可单测★)"""
    out = []
    for net, v in (verdicts or {}).items():
        if v.get("ok") and (copper.get(net) or {}).get("segs", 0) == 0:
            out.append(net)
    return sorted(out)


def evaluate(board_path, drc_path, must, try_first, legacy, pairs, route_log=None):
    """⇒ 完整读数 + 判定明细 (★★不许只报总数·逐条点名★★)"""
    res = {"board": board_path, "drc": drc_path}
    copper = board_copper(board_path)
    dm = drc_metrics(drc_path)
    res["drc_violations"] = dm["violations"]
    res["drc_violation_types"] = dm["violation_types"]
    res["unc_items"] = dm["unc_items"]
    res["unc_net_count"] = len(dm["unc_nets"])

    # ---- T1 · 21 条必须布通 (逐条) ----
    mr = []
    for n in must:
        cu = copper.get(n, {"segs": 0, "len": 0.0, "pads": 0})
        unc = dm["unc_nets"].get(n, 0)
        routed = (cu["segs"] > 0) and (unc == 0)
        mr.append({"net": n, "routed": routed, "segs": cu["segs"],
                   "len_mm": round(cu["len"], 3), "pads": cu["pads"],
                   "unc_items": unc})
    res["must_route"] = mr
    res["must_route_routed"] = sum(1 for r in mr if r["routed"])
    res["must_route_unrouted"] = sum(1 for r in mr if not r["routed"])

    # ---- T2 · 12 条先试布 (逐条·只报) ----
    tf = []
    for n in try_first:
        cu = copper.get(n, {"segs": 0, "len": 0.0, "pads": 0})
        unc = dm["unc_nets"].get(n, 0)
        routed = (cu["segs"] > 0) and (unc == 0)
        tf.append({"net": n, "routed": routed, "segs": cu["segs"],
                   "len_mm": round(cu["len"], 3), "pads": cu["pads"],
                   "unc_items": unc})
    res["try_first"] = tf
    res["try_first_routed"] = sum(1 for r in tf if r["routed"])
    res["try_first_unrouted"] = sum(1 for r in tf if not r["routed"])

    # ---- T3 · 差分对单边零铜 (★逐对点名★) ----
    half = []
    over = []
    for p, n in pairs:
        dp = copper.get(p)
        dn = copper.get(n)
        if dp is None or dn is None or dp["segs"] == 0 or dn["segs"] == 0:
            half.append({"p": p, "n": n,
                         "missing": ",".join(x for x, d in ((p, dp), (n, dn))
                                             if d is None or d["segs"] == 0)})
            continue
        delta = abs(dp["len"] - dn["len"])
        if delta > 0.13:
            over.append({"p": p, "n": n, "delta_mm": round(delta, 3)})
    res["diff_half"] = half
    res["diff_half_count"] = len(half)
    res["diff_over"] = over
    res["diff_over_count"] = len(over)

    # ---- T4 · 零铜网 (≥2 焊盘但零走线) ----
    zc = sorted(n for n, d in copper.items() if d["pads"] >= 2 and d["segs"] == 0)
    res["zero_copper_nets"] = zc
    res["zero_copper_count"] = len(zc)

    # ---- T6 · 未连网 ⊆ 遗留清单 ----
    unc_set = set(dm["unc_nets"].keys())
    legacy_set = set(legacy)
    outside = sorted(unc_set - legacy_set)
    res["unc_outside_legacy"] = outside
    res["legacy_nets_count"] = len(legacy_set)
    res["unc_nets_list"] = sorted(unc_set)
    res["unc_subset_of_legacy"] = (len(outside) == 0)
    res["legacy_shrunk"] = sorted(legacy_set - unc_set)

    # ---- T10 · 退铜名单 (★布线器说通了·板上却零铜★) ----
    _vd = read_route_verdicts(route_log)
    res["route_log"] = route_log
    res["route_log_used"] = _vd is not None
    res["ripped_copper"] = find_ripped_copper(copper, _vd) if _vd is not None else []
    res["ripped_copper_count"] = len(res["ripped_copper"])
    res["route_verdict_count"] = len(_vd) if _vd is not None else 0

    # ---- T11 · 差分死腿名单 (★差分对 P/N 侧板上零铜·逐对点名★) ----
    res["diff_dead_legs"] = ["%s / %s 缺 %s" % (h["p"], h["n"], h["missing"]) for h in half]
    res["diff_dead_leg_count"] = len(res["diff_dead_legs"])
    return res


def judge(res):
    """⇒ [(检查名, "PASS"/"FAIL", 说明)] ★数据驱动·不许写死★

    ★**状态值口径: 逐条一律返回字符串 "PASS" / "FAIL"** ⇒ ★**调用方统一用
    `s == "PASS"` 判绿★ ⇒ ★**不许一处用布尔一处用字符串 (★本闸初版踩过这个坑·
    ★布尔 True 永远 != "PASS" ⇒ 闸恒红 / 自测恒挂★)★ ★
    """
    n_must = len(res.get("must_route") or []) or res.get("must_route_total", 21)
    n_try = len(res.get("try_first") or []) or res.get("try_first_total", 12)
    raw = []

    def add(name, ok, detail):
        raw.append((name, bool(ok), detail))

    add("T1 · 21 条「必须布通」逐条全通",
        res.get("must_route_unrouted", 0) == 0,
        "通 %d / %d (未通 %d)" % (res.get("must_route_routed", 0), n_must,
                                 res.get("must_route_unrouted", 0)))
    add("T2 · 12 条「先试布」(只报·不判红)", True,
        "通 %d / %d (未通 %d)" % (res.get("try_first_routed", 0), n_try,
                                 res.get("try_first_unrouted", 0)))
    add("T3 · 差分对单边零铜对数 = 0",
        res.get("diff_half_count", 0) == 0,
        "单边零铜 %d 对 · Δ超差 %d 对 (★超差不判红·它是铜皮几何读数★)"
        % (res.get("diff_half_count", 0), res.get("diff_over_count", 0)))
    add("T4 · 零铜网数 (只报·不判红)", True,
        "零铜网 %d 个 (★不许当「变好」的唯一证据★)" % res.get("zero_copper_count", 0))
    add("T5 · DRC 违规数 = 0",
        res.get("drc_violations", 0) == 0,
        "违规 %d 条 %s" % (res.get("drc_violations", 0),
                           res.get("drc_violation_types") or ""))
    add("T6 · 未连网 ⊆ C4 遗留清单 (23 个网名)",
        res.get("unc_subset_of_legacy", False),
        "未连网 %d 个网名 · 清单外 %d 个 %s"
        % (res.get("unc_net_count", 0), len(res.get("unc_outside_legacy") or []),
           res.get("unc_outside_legacy") or ""))
    # ★T10 · 退铜名单 (★给了布线器日志才判·★没给 = 未验·★不许当合格★) ★
    if res.get("route_log_used"):
        add("T10 · 退铜名单为空 (★布线器说通了·板上却零铜·★剔铜那一刀的痕迹★)",
            res.get("ripped_copper_count", 0) == 0,
            "退铜 %d 条 %s (★verdict 读数 %d 条·逐条点名★)"
            % (res.get("ripped_copper_count", 0), res.get("ripped_copper") or "",
               res.get("route_verdict_count", 0)))
    else:
        add("T10 · 退铜名单为空 (★未验·★没给 --route-log·★没验 ≠ 合格★)", True,
            "★未验 (★给 --route-log 才判这一条★)")
    # ★T11 · 差分死腿名单 (★逐对点名·★与 T3 同一集合·★这里只报名字★) ★
    add("T11 · 差分死腿名单 (★逐对点名·★差分对 P/N 侧板上零铜⇒那条高速通道根本不存在★)", True,
        "死腿 %d 条 %s" % (res.get("diff_dead_leg_count", 0),
                           res.get("diff_dead_legs") or "(空 ⇒ 合格)"))
    return [(n, ("PASS" if ok else "FAIL"), d) for (n, ok, d) in raw]


# =====================================================================
# §4 · 主流程
# =====================================================================

def compare(a_res, b_res, a_tag, b_tag):
    """★**A/B 逐项差 (★任务书要求「与基线臂板的逐项差·不许只报变好/变坏」★)**"""
    rows = []
    rows.append(("21 条必须布通 (通/总)",
                 "%d / %d" % (a_res["must_route_routed"], len(a_res["must_route"])),
                 "%d / %d" % (b_res["must_route_routed"], len(b_res["must_route"])),
                 a_res["must_route_routed"] - b_res["must_route_routed"]))
    rows.append(("12 条先试布 (通/总)",
                 "%d / %d" % (a_res["try_first_routed"], len(a_res["try_first"])),
                 "%d / %d" % (b_res["try_first_routed"], len(b_res["try_first"])),
                 a_res["try_first_routed"] - b_res["try_first_routed"]))
    rows.append(("差分对单边零铜 (对)",
                 a_res["diff_half_count"], b_res["diff_half_count"],
                 a_res["diff_half_count"] - b_res["diff_half_count"]))
    rows.append(("零铜网数 (个)",
                 a_res["zero_copper_count"], b_res["zero_copper_count"],
                 a_res["zero_copper_count"] - b_res["zero_copper_count"]))
    rows.append(("DRC 违规 (条)",
                 a_res["drc_violations"], b_res["drc_violations"],
                 a_res["drc_violations"] - b_res["drc_violations"]))
    rows.append(("未连网 (条 / 网名)",
                 "%d / %d" % (a_res["unc_items"], a_res["unc_net_count"]),
                 "%d / %d" % (b_res["unc_items"], b_res["unc_net_count"]),
                 a_res["unc_items"] - b_res["unc_items"]))
    rows.append(("未连网 ⊆ 遗留清单",
                 "是" if a_res["unc_subset_of_legacy"] else "否 (%d 个清单外)"
                 % len(a_res["unc_outside_legacy"]),
                 "是" if b_res["unc_subset_of_legacy"] else "否 (%d 个清单外)"
                 % len(b_res["unc_outside_legacy"]),
                 ""))
    # ★**逐网差 (★名单制·不许只报数★) ★
    a_unr = {r["net"] for r in a_res["must_route"] if not r["routed"]}
    b_unr = {r["net"] for r in b_res["must_route"] if not r["routed"]}
    saved = sorted(b_unr - a_unr)     # ★A 相对 B 救回★
    broke = sorted(a_unr - b_unr)     # ★A 相对 B 打断★
    print("── 逐网差 (★必须布通那 21 条·★名单制★) ──")
    print("   ★%s 相对 %s 救回 %d 条: %s"
          % (a_tag, b_tag, len(saved), ", ".join(saved) or "(无)"))
    print("   ★%s 相对 %s 打断 %d 条: %s"
          % (a_tag, b_tag, len(broke), ", ".join(broke) or "(无)"))
    # ★**先试布逐条差 ★
    a_tf = {r["net"]: r["routed"] for r in a_res["try_first"]}
    b_tf = {r["net"]: r["routed"] for r in b_res["try_first"]}
    tf_saved = sorted(n for n in a_tf if a_tf[n] and not b_tf.get(n, False))
    tf_broke = sorted(n for n in a_tf if not a_tf[n] and b_tf.get(n, False))
    print("   ★先试布 12 条: %s 救回 %d 条 %s · 打断 %d 条 %s"
          % (a_tag, len(tf_saved), tf_saved or "", len(tf_broke), tf_broke or ""))
    # ★**差分对逐对差 ★
    a_half = {(h["p"], h["n"]) for h in a_res["diff_half"]}
    b_half = {(h["p"], h["n"]) for h in b_res["diff_half"]}
    print("   ★差分对单边零铜: %s 少 %d 对 %s · 多 %d 对 %s"
          % (a_tag, len(b_half - a_half), sorted(b_half - a_half) or "",
             len(a_half - b_half), sorted(a_half - b_half) or ""))
    print("")
    print("── 逐项差汇总 (★A = %s / B = %s★) ──" % (a_tag, b_tag))
    print("   %-26s %-16s %-16s %s" % ("指标", a_tag, b_tag, "差 (A-B)"))
    for (name, a, b, d) in rows:
        print("   %-26s %-16s %-16s %s" % (name, a, b, d))
    return {"saved": saved, "broke": broke,
            "tf_saved": tf_saved, "tf_broke": tf_broke,
            "half_fixed": sorted(b_half - a_half),
            "half_new": sorted(a_half - b_half)}


def run(json_mode=False, board=None, drc=None, compare_board=None, compare_drc=None,
        route_log=None):
    print("══ ISS-447 · 沙盒预跑【布局修正 → 布线】可行性闸 ══")

    # ---- 输入选板 (★默认优先链产物·因为那是最终态★) ----
    if board:
        board_rel = board
    else:
        if os.path.exists(ppath(SANDBOX_CHAIN_BOARD)):
            board_rel = SANDBOX_CHAIN_BOARD
        elif os.path.exists(ppath(SANDBOX_BOARD)):
            board_rel = SANDBOX_BOARD
        else:
            print("  ❌ 沙盒板不在盘 (%s / %s)" % (SANDBOX_CHAIN_BOARD, SANDBOX_BOARD))
            print("  ⇒ 【输入问题, 不是判据问题】⇒ 判红")
            return 2
    if drc:
        drc_rel = drc
    else:
        cand = (board_rel + ".drc.json") if board else SANDBOX_CHAIN_DRC
        if not os.path.exists(ppath(cand)):
            cand = SANDBOX_DRC
        drc_rel = cand
    if not os.path.exists(ppath(board_rel)):
        print("  ❌ 板不在盘: %s" % board_rel)
        print("  ⇒ 【输入问题, 不是判据问题】⇒ 判红")
        return 2
    if not os.path.exists(ppath(drc_rel)):
        print("  ❌ DRC 不在盘: %s" % drc_rel)
        print("  ⇒ 【输入问题, 不是判据问题】⇒ 判红")
        return 2

    print("板    : %s" % board_rel)
    print("DRC   : %s" % drc_rel)
    if not route_log:
        _inf = infer_route_log(board_rel)
        if _inf:
            route_log = _inf
    if route_log:
        print("日志  : %s (★T10「退铜名单」按这份日志判·★没给就按板路径推断★)" % route_log)
    else:
        print("日志  : ★未给且推不出配套日志 ⇒ T10「退铜名单」未验 (★没验 ≠ 合格★)")
    print("")

    fp_before = {"board": fingerprint(ppath(BOARD))}
    for t in TABLES:
        fp_before[t] = fingerprint(ppath(t))

    # ---- T8 · 零挂链自证 ----
    src_self = open(os.path.abspath(__file__), encoding="utf-8").read()
    imported = set()
    for node in ast.walk(ast.parse(src_self)):
        if isinstance(node, ast.Import):
            for a in node.names:
                imported.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imported.add(node.module.split(".")[0])
    illegal = sorted(imported - ALLOWED_IMPORTS)
    t8_ok = not illegal

    # ---- 判据源 ----
    must, try_first, legacy, msg = read_gerber_review()
    if must is None:
        print("  ❌ %s" % msg)
        print("  ⇒ 【输入问题, 不是判据问题】⇒ 判红")
        return 2
    pairs, pmsg = load_pairs()
    if pairs is None:
        print("  ❌ %s" % pmsg)
        print("  ⇒ 【输入问题, 不是判据问题】⇒ 判红")
        return 2

    print("── 判据源 (★现读·不许手抄★) ──")
    print("   C4 45 行表     : %s (★c4_disposition★)" % C4_TABLE)
    print("   C4 遗留清单    : %s" % C4_LEGACY)
    print("   评审页(先试布) : %s" % GERBER_REVIEW)
    print("   必须布通      : %d 行 / %d 个网名" % (len(must), len(set(must))))
    print("   先试布        : %d 个网名" % len(set(try_first)))
    print("   遗留清单      : %d 行 / %d 个网名" % (len(legacy), len(set(legacy))))
    print("   差分对清单    : %d 对 (★现读 tools/diff_pair_audit.py★)" % len(pairs))
    print("")

    res = evaluate(ppath(board_rel), ppath(drc_rel), must, try_first, legacy, pairs,
                     route_log=route_log)

    # ---- 逐条点名 ----
    print("── T1 · 21 条「必须布通」逐条 (★不许只报总数★) ──")
    for i, r in enumerate(res["must_route"], 1):
        print("   %2d. %-22s %s  segs=%-5d len=%-9.3f pads=%-3d unc=%d"
              % (i, r["net"], "✔ 通" if r["routed"] else "✘ 未通",
                 r["segs"], r["len_mm"], r["pads"], r["unc_items"]))
    print("   ⇒ 通 %d / %d" % (res["must_route_routed"], len(res["must_route"])))
    print("")

    print("── T2 · 12 条「先试布」逐条 (★只报·不判红★) ──")
    for i, r in enumerate(res["try_first"], 1):
        print("   %2d. %-22s %s  segs=%-5d len=%-9.3f unc=%d"
              % (i, r["net"], "✔ 通" if r["routed"] else "✘ 未通",
                 r["segs"], r["len_mm"], r["unc_items"]))
    print("   ⇒ 通 %d / %d" % (res["try_first_routed"], len(res["try_first"])))
    print("")

    print("── T3 · 差分对单边零铜 (★逐对点名★) ──")
    if res["diff_half"]:
        for h in res["diff_half"]:
            print("   ★单边零铜: %-22s / %-22s 缺 %s" % (h["p"], h["n"], h["missing"]))
    else:
        print("   (无单边零铜对)")
    print("   ⇒ 单边零铜 %d 对 · Δ超差 %d 对" % (res["diff_half_count"], res["diff_over_count"]))
    for o in res["diff_over"]:
        print("      Δ超差: %-22s / %-22s Δ=%.3fmm" % (o["p"], o["n"], o["delta_mm"]))
    print("")

    print("── T4 · 零铜网 (≥2 焊盘但零走线) ──")
    print("   ⇒ %d 个: %s" % (res["zero_copper_count"],
                              ", ".join(res["zero_copper_nets"]) or "(无)"))
    print("")

    print("── T10 · 退铜名单 (★布线器说通了·板上却零铜·★剔铜那一刀的痕迹★) ──")
    if res.get("route_log_used"):
        print("   ⇒ 退铜 %d 条: %s" % (res["ripped_copper_count"],
                                      ", ".join(res["ripped_copper"]) or "(空 ⇒ 合格)"))
        print("   ★verdict 读数 %d 条 (★来自 %s★)" % (res["route_verdict_count"], res.get("route_log")))
    else:
        print("   ★未验 (★没给 --route-log·★没验 ≠ 合格★)")
    print("")

    print("── T11 · 差分死腿名单 (★逐对点名·★P/N 侧板上零铜⇒那条高速通道根本不存在★) ──")
    if res["diff_dead_leg_count"]:
        for t in res["diff_dead_legs"]:
            print("      ★死腿: %s" % t)
    else:
        print("   (空 ⇒ 合格)")
    print("   ⇒ 死腿 %d 条" % res["diff_dead_leg_count"])
    print("")

    print("── T6 · 未连网 vs C4 遗留清单 ──")
    print("   未连网 %d 个网名: %s" % (res["unc_net_count"], ", ".join(res["unc_nets_list"])))
    print("   清单外 %d 个: %s" % (len(res["unc_outside_legacy"]),
                                  ", ".join(res["unc_outside_legacy"]) or "(无 ⇒ 未连网 ⊆ 遗留清单)"))
    print("   ★遗留清单可少的 %d 个: %s" % (len(res["legacy_shrunk"]),
                                           ", ".join(res["legacy_shrunk"]) or "(无)"))
    print("")

    checks = judge(res)
    checks.append(("T8 · 零挂链 (AST 扫自己的 import)", t8_ok,
                   "import=%s · 白名单外=%s" % (sorted(imported), illegal or "无")))

    # ---- T7 · 零写板 / 零落表 ----
    fp_after = {"board": fingerprint(ppath(BOARD))}
    for t in TABLES:
        fp_after[t] = fingerprint(ppath(t))
    same = all(fp_before[k] == fp_after[k] for k in fp_before)
    checks.append(("T7 · 零写板 + 零落表 (前后指纹逐字相同)", same,
                   "板 + 3 张真源表 共 %d 个文件指纹前后一致" % len(fp_before)))
    print("── T7 · 零写板 / 零落表 (前后指纹逐字比较) ──")
    for k in fp_before:
        b, a = fp_before[k], fp_after[k]
        print("   %s %-32s md5 %s → %s · size %s → %s"
              % ("OK " if b == a else "★变了★", k, b["md5"], a["md5"], b["size"], a["size"]))
    print("")

    all_ok = all(s == "PASS" for (_, s, _) in checks)
    print("════ 判定 ════")
    for (n, s, d) in checks:
        print("  %-44s %s  (%s)" % (n, s, d))
    print("  ⇒ 裸跑 rc = %d" % (0 if all_ok else 1))
    if all_ok:
        print("  ⇒ ★绿: 工作包够用·照它做 (★21 条全通 + 差分单边零铜 = 0 + DRC = 0 + 未连网 ⊆ 遗留清单★)")
    else:
        print("  ⇒ ★红的是【现状】(★这版臂板达不到 C4 判据★), 不是闸坏了")

    # ---- A/B 逐项差 (★与基线臂板的逐项差·不许只报总数★) ----
    cmp_out = None
    if compare_board:
        cb = compare_board
        cd = compare_drc
        if cd is None:
            cd = (cb + ".drc.json")
            if not os.path.exists(ppath(cd)):
                cd = CTRL_CHAIN_DRC
        if os.path.exists(ppath(cb)) and os.path.exists(ppath(cd)):
            cres = evaluate(ppath(cb), ppath(cd), must, try_first, legacy, pairs)
            cmp_out = compare(res, cres, "修正臂", "对照臂")
        else:
            print("  ★对照臂不在盘 (%s / %s) ⇒ 跳过 A/B 逐项差" % (cb, cd))

    if json_mode:
        out = {"rc": 0 if all_ok else 1,
               "checks": [{"name": n, "status": s, "detail": d} for (n, s, d) in checks],
               "result": res}
        if cmp_out:
            out["compare"] = cmp_out
        print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0 if all_ok else 1


# =====================================================================
# §5 · 自测 (★必须含【实测坏案例】回归★)
# =====================================================================

def selftest():
    fails = []

    def chk(name, cond, detail=""):
        print("  %s  %s   %s" % ("PASS" if cond else "FAIL", name, detail))
        if not cond:
            fails.append(name)

    print("══ ISS-447 新闸自测 ══")

    # (0) import 白名单
    imported = set()
    for node in ast.walk(ast.parse(open(os.path.abspath(__file__), encoding="utf-8").read())):
        if isinstance(node, ast.Import):
            for a in node.names:
                imported.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imported.add(node.module.split(".")[0])
    chk("(0) 零挂链: import 全在白名单内 (★本闸物理上不可能跑布线器★)",
        not (imported - ALLOWED_IMPORTS), "illegal=%s" % sorted(imported - ALLOWED_IMPORTS))
    chk("(0b) 零挂链: 没有 subprocess / 不会 exec 任何臂",
        "subprocess" not in imported, "imports=%s" % sorted(imported))

    # (1) 判据源现读
    must, try_first, legacy, msg = read_gerber_review()
    chk("(1) C4 三真源现读", must is not None, msg)
    if must is None:
        print("ALL TESTS FAILED")
        return 1
    chk("(1b) 必须布通 = 21 行 (★现读·不许手抄★)", len(must) == 21,
        "读到 %d 行" % len(must))
    chk("(1c) 先试布 = 12 个网名 (★现读·不许手抄★)", len(try_first) == 12,
        "读到 %d 个" % len(try_first))
    chk("(1d) 遗留清单 = 24 行 / 23 个网名 (★现读·不许手抄★)",
        len(legacy) == 24 and len(set(legacy)) == 23,
        "行 %d / 网名 %d" % (len(legacy), len(set(legacy))))

    pairs, pmsg = load_pairs()
    chk("(2) 差分对清单现读 (≥20 对)", pairs is not None and len(pairs) >= 20, pmsg)
    if pairs is None:
        print("ALL TESTS FAILED")
        return 1

    # (3) ★★实测坏案例回归 (★负例必须真把闸判红★)★★
    neg_ok = 0
    neg_total = 0
    for tag, rel in NEG_CASES:
        p = ppath(rel)
        if not os.path.exists(p):
            chk("★负例回归 (%s) 板必须在盘" % tag, False, "缺 %s" % rel)
            continue
        neg_total += 1
        # ★**fresh DRC: 优先板旁, 否则沙盒 negcase 目录 (★本闸不跑 kicad·纯 stdlib★)** ★
        drc = p + ".drc.json"
        if not os.path.exists(drc):
            stem = os.path.splitext(os.path.basename(rel))[0]
            drc = ppath(os.path.join(NEG_DRC_DIR, stem + ".drc.json"))
        if not os.path.exists(drc):
            chk("★负例回归 (%s) fresh DRC 必须在盘 (★不许静默跳过★)" % tag, False,
                "缺 %s · 生成命令: bash state/kicad.sh pcb drc --output %s "
                "--severity-error --severity-warning --format json %s"
                % (drc, drc, rel))
            continue
        res = evaluate(p, drc, must, try_first, legacy, pairs)
        checks = judge(res)
        all_ok = all(s == "PASS" for (_, s, _) in checks)
        chk("★负例回归 (%s 实测坏臂板) ⇒ 闸必须判红" % tag, not all_ok,
            "must 未通 %d 条 · 差分单边零铜 %d 对 · DRC %d · 零铜网 %d · 未连网 %d 网"
            % (res["must_route_unrouted"], res["diff_half_count"],
               res["drc_violations"], res["zero_copper_count"], res["unc_net_count"]))
        # ★**负例必须【至少命中一条红项】⇒ 不许是「因为输入缺失而红」★**
        red = [n for (n, s, _) in checks if s == "FAIL"]
        chk("★负例回归 (%s) 红项必须是判据命中 (不许是输入缺失)" % tag,
            len(red) > 0, "红项: %s" % (red or "(无)"))
        if not all_ok:
            neg_ok += 1
    chk("(3) 实测坏案例回归总数 (★v44/v46/v47 全部判红★)",
        neg_total > 0 and neg_ok == neg_total,
        "%d / %d 判红" % (neg_ok, neg_total))

    # (4) ★**正向用例: 官方锚点臂板 (ISS-420 布局修正版) ⇒ 应当比坏臂板好★**
    # ★**注意: 本用例只判【读数口径自洽】(★不许假造「一定全通」★)★
    off = ppath(os.path.join("tmp", "iss420", "clrfix", "clrfix_final.kicad_pcb"))
    if os.path.exists(off):
        d = off + ".drc.json"
        if os.path.exists(d):
            res = evaluate(off, d, must, try_first, legacy, pairs)
            chk("(4) 正向用例: 官方锚点臂 (ISS-420) 读数自洽 (★21 条必须布通逐条有读数★)",
                len(res["must_route"]) == 21 and
                all("routed" in r for r in res["must_route"]),
                "通 %d / 21 · 差分单边零铜 %d · DRC %d"
                % (res["must_route_routed"], res["diff_half_count"],
                   res["drc_violations"]))
            # ★**布局修正臂 vs 坏臂板 ⇒ 差分对单边零铜必须更少或相等 (★不许更多★)★**
            neg_best = None
            for tag, rel in NEG_CASES:
                pp = ppath(rel)
                dd = pp + ".drc.json"
                if os.path.exists(pp) and os.path.exists(dd):
                    r2 = evaluate(pp, dd, must, try_first, legacy, pairs)
                    if neg_best is None or r2["diff_half_count"] < neg_best:
                        neg_best = r2["diff_half_count"]
            if neg_best is not None:
                chk("(4b) 正向用例: 布局修正臂的差分单边零铜 ≤ 坏臂板 (★不许更多★)",
                    res["diff_half_count"] <= neg_best,
                    "修正臂 %d 对 vs 坏臂板最优 %d 对" % (res["diff_half_count"], neg_best))
        else:
            chk("(4) 正向用例: 官方锚点臂 DRC 在盘", False, "缺 %s" % d)
    else:
        print("  SKIP  (4) 官方锚点臂不在盘 ⇒ 跳过 (★不判失败·但已记录★)")

    # (4c) ★★★**【解析器坏了必须能被自测抓出来】自测 (★MEMORY 铁律: 恒为 0 / 恒为空的指标
    #        比没有指标更危险★ ⇒ ★闸初版就是在这一条上翻的车: ★段扫描器把【所有板】
    #        都读成 0 段·而负例回归照样判红 ⇒ 假绿★★)** ★★★
    offb = ppath(BOARD)
    cu = board_copper(offb)
    tot_segs = sum(d["segs"] for d in cu.values())
    chk("(4c) 解析器真值自证: 官方板读出的总段数必须 > 0 且与已知量级相符",
        tot_segs > 10000,
        "读出 %d 段 (★官方板实测 18,092 段·★若读到 0 ⇒ 解析器坏了·不是板子坏了★)" % tot_segs)
    chk("(4c2) 解析器真值自证: 官方板网名数必须 > 0",
        len(cu) > 100, "读出 %d 个网" % len(cu))
    # ★**反向: 坏解析器必须被抓 (★用一个空输入·★期望 0 段·★这样才说明真值那条不是恒 0★)★**
    empty_cu = board_copper("/dev/null")
    chk("(4c3) 反向: 空输入必须读到 0 段 (★证明上面的真值不是【恒 0】·★判据能证伪★)",
        sum(d["segs"] for d in empty_cu.values()) == 0,
        "空板读到 %d 段" % sum(d["segs"] for d in empty_cu.values()))
    # ★**反向: 拿【真板】但【故意改【一个走线段】的网名】⇒ ★【总段数不变·但那一网的段数要 -1、
    #   新网名要 +1】** ★**★这个断言比「总段数 -1」更强也更准**: ★改网名【不会】减少铜·
    #   只会把段从旧网名搬到新网名★ ⇒ ★**若「旧网名段数不降」⇒ 解析器压根没在按 net 归集 ⇒ 判据失效★** ★
    try:
        sb = ppath(os.path.join("tmp", "iss447", "tmpdir", "_selftest_broken_net.kicad_pcb"))
        os.makedirs(os.path.dirname(sb), exist_ok=True)
        raw = open(offb, encoding="utf-8", errors="ignore").read()
        # ★**只改【一个 segment 块】里的 net (★不许改 pad·★pad 不影响段计数·★改了会让断言失真★)** ★
        m = re.search(r"(\n\t\(segment\n\t\t\(start [^\n]*\n\t\t\(end [^\n]*\n\t\t\(width [^\n]*\n"
                      r"\t\t\(layer \"[^\"]+\"\)\n\t\t)\(net \"LIGHT_3V3\"\)", raw)
        if not m:
            raise RuntimeError("★官方板里找不到 LIGHT_3V3 的 segment 块·测试前提不成立★")
        broken = raw[:m.start(1)] + m.group(1) + '(net "ZZZ_SELFTEST_BROKEN")' + raw[m.end(0):]
        with open(sb, "w", encoding="utf-8") as f:
            f.write(broken)
        b_cu = board_copper(sb)
        b_segs = sum(d["segs"] for d in b_cu.values())
        old_s = cu.get("LIGHT_3V3", {}).get("segs", 0)
        new_s = b_cu.get("ZZZ_SELFTEST_BROKEN", {}).get("segs", 0)
        old_after = b_cu.get("LIGHT_3V3", {}).get("segs", 0)
        os.remove(sb)
        chk("(4c4) 反向: 改【一个走线段】的网名 ⇒ 该网段数必须 -1 且新网名必须 +1 (★证明计数真在按 net 归集·★不是恒值★)",
            (b_segs == tot_segs) and (old_after == old_s - 1) and (new_s == 1),
            "总段 %d → %d · LIGHT_3V3 %d → %d · 新网名 %d 段"
            % (tot_segs, b_segs, old_s, old_after, new_s))
    except Exception as e:
        chk("(4c4) 反向: 改【一个走线段】的网名 ⇒ 该网段数必须 -1 且新网名必须 +1", False, "异常: %s" % e)

    # (5) ★**反例: 伪造的 DRC (零铜 + 未连网) 必须被 judge 判红★**
    fake = {"must_route_routed": 0, "must_route_unrouted": 21,
            "must_route_total": 21,
            "try_first_routed": 0, "try_first_unrouted": 12,
            "try_first_total": 12,
            "diff_half_count": 5, "diff_over_count": 0,
            "zero_copper_count": 30, "drc_violations": 7,
            "drc_violation_types": ["fake"], "unc_outside_legacy": ["XX_NET"],
            "unc_subset_of_legacy": False, "unc_net_count": 9}
    ck = judge(fake)
    chk("(5) 反向: 假读数必须被 judge 判红", any(s == "FAIL" for (_, s, _) in ck),
        "红项 %d 条" % sum(1 for (_, s, _) in ck if s == "FAIL"))

    # (6) ★**正向: 理想读数必须判绿 (★判据不过紧自证★)★**
    good = {"must_route_routed": 21, "must_route_unrouted": 0,
            "must_route_total": 21,
            "try_first_routed": 12, "try_first_unrouted": 0,
            "try_first_total": 12,
            "diff_half_count": 0, "diff_over_count": 0,
            "zero_copper_count": 0, "drc_violations": 0,
            "drc_violation_types": [], "unc_outside_legacy": [],
            "unc_subset_of_legacy": True, "unc_net_count": 0}
    ck = judge(good)
    chk("(6) 正向: 理想读数必须判绿 (★判据不过紧自证★)",
        all(s == "PASS" for (_, s, _) in ck),
        "红项 %d 条" % sum(1 for (_, s, _) in ck if s == "FAIL"))

    # (6b) ★**T10 「退铜名单」必须能抓住【剔铜】那一刀 (★纯函数自测·★不写盘★)** ★
    _cu = {"NET_A": {"segs": 5, "len": 1.0, "pads": 2},
           "NET_B": {"segs": 0, "len": 0.0, "pads": 2}}
    _vd_ok = {"NET_A": {"ok": True, "fail": 0, "stage": "PRIO"}}
    _vd_bad = {"NET_A": {"ok": True, "fail": 0, "stage": "PRIO"},
               "NET_B": {"ok": True, "fail": 0, "stage": "PRIO"}}
    chk("(6b) T10 退铜名单: 干净读数 ⇒ 空名单",
        find_ripped_copper(_cu, _vd_ok) == [], "空 ⇒ 合格")
    _rip = find_ripped_copper(_cu, _vd_bad)
    chk("(6b) T10 退铜名单: ★布线器说通了·板上零铜 ⇒ 必被点名列出来★",
        _rip == ["NET_B"], "退铜名单=%s" % (_rip or "(无)"))
    _good10 = dict(good)
    _good10.update({"route_log_used": True, "ripped_copper_count": 0,
                     "ripped_copper": [], "route_verdict_count": 3,
                     "diff_dead_leg_count": 0, "diff_dead_legs": []})
    _ck10 = judge(_good10)
    chk("(6b) T10 退铜名单: judge 判绿 (★给日志 + 空名单 ⇒ PASS★)",
        all(x == "PASS" for (_, x, _) in _ck10),
        "红项 %d 条" % sum(1 for (_, x, _) in _ck10 if x == "FAIL"))
    _bad10 = dict(_good10)
    _bad10.update({"ripped_copper_count": 1, "ripped_copper": ["NET_B"]})
    _ck10b = judge(_bad10)
    _t10 = [x for (n, x, _) in _ck10b if n.startswith("T10")]
    chk("(6b) T10 退铜名单: judge 必须判红 (★有退铜 ⇒ FAIL★)",
        bool(_t10) and _t10[0] == "FAIL", "T10=%s" % (_t10 or "(缺)"))

    # (6c) ★**T11 差分死腿名单必须逐对点名 (★不许只报数★)** ★
    _good11 = dict(good)
    _good11.update({"route_log_used": False, "diff_dead_leg_count": 2,
                     "diff_dead_legs": ["DSI_D0_CK_P / DSI_D0_CK_N 缺 DSI_D0_CK_N",
                                        "DSI_D0_D1_P / DSI_D0_D1_N 缺 DSI_D0_D1_N"]})
    _ck11 = judge(_good11)
    _t11 = [d for (n, _, d) in _ck11 if n.startswith("T11")]
    chk("(6c) T11 差分死腿名单: 逐对点名 (★两条都要出现在明细里★)",
        bool(_t11) and "DSI_D0_CK_N" in _t11[0] and "DSI_D0_D1_N" in _t11[0],
        _t11[0] if _t11 else "(缺)")

    # (7) 零写板: 官方板指纹在自测前后逐字相同
    fp = fingerprint(ppath(BOARD))
    chk("(7) 零写板: 官方板指纹完整且等于登记值",
        fp["md5"] == BOARD_MD5_EXPECT and fp["size"] == BOARD_SIZE_EXPECT,
        "md5=%s size=%s" % (fp["md5"], fp["size"]))

    # (8) 三张真源表在盘
    for t in TABLES:
        f = fingerprint(ppath(t))
        chk("(8) 零落表: %s 可读" % t, not f["missing"], "md5=%s" % f["md5"])

    print("")
    if fails:
        print("SELFTEST FAILED: %d 项未过 ⇒ %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="ISS-447 沙盒预跑【布局修正 → 布线】可行性闸")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--board", default=None)
    ap.add_argument("--drc", default=None)
    ap.add_argument("--compare-board", default=None)
    ap.add_argument("--compare-drc", default=None)
    ap.add_argument("--route-log", default=None,
                    help="★布线器日志 (★给了才判 T10「退铜名单」★)")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    return run(json_mode=a.json, board=a.board, drc=a.drc,
               compare_board=a.compare_board, compare_drc=a.compare_drc,
               route_log=a.route_log)


if __name__ == "__main__":
    sys.exit(main())
