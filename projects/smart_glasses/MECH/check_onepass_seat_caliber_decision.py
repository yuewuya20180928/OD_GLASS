#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_onepass_seat_caliber_decision.py —— ISS-439 「板那一趟」开工前 · 座体口径八连问【复算闸】
=================================================================================================
干什么:
  把 ISS-389 遗留下来的 8 条【还没人拍】的结构侧口径问题收成:
    ① 一份【单一决策记录】 (MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json · ★值全空·待填模板★)
    ② 一道【复算闸】 (本脚本) ⇒ 谁拍完, 下游余量【自动重算】, 不用再靠两页文档互相打架

★★**rc 口径 (★必须写清·不许含糊★)**★★:
    rc = 0  ⇒  ★**决策记录本身合法 + 耦合自洽 + 几何自洽 + 边界完好** ★
               ⇒ 读数里会明确写当前是【待拍 (8 条中 N 条待拍)】还是【全拍 (8/8)】
               ⇒ ★★**rc=0 【不等于】结构侧可以开工了** ★★ (★本闸不代拍, 只复算★)
    rc = 1  ⇒  ★**红 = 记录坏了 / 耦合矛盾 / 几何不自洽 / 边界破了** ★
               (★T1 格式坏 · T4 耦合矛盾 · T3 几何冲突 · T5 边界破★)
    ★★**「值没填」的正确读数是【待拍 N 条】, 不是「绿」** ★★
    ★★**本闸【不代拍】: 它只把 8 个候选的后果算出来, 谁选由 main / 老板说了算** ★★

★★★**T1~T5 逐条** ★★★:
    T1  决策记录格式          ⇒ spec 逐字相等 + 8 条 question 齐全 + selected ∈ options
    T2  待拍诚实              ⇒ selected 为空 ⇒ 判【待拍 (8 条中 N 条待拍)】(★不是绿·不是闸坏了★)
    T3  全链复算              ⇒ 按已填的 selected 重算【X 向罩住余量 / Y 向余量 / 开口 Y 容纳 /
                                清空区中心 / 结构件总宽增量 / 返工判定】★每个数都能追到
                                MECH/service_port_check.py 的哪个常量 + 源页的哪一行★
    T4  耦合一致性            ⇒ OI-12 与 OI-14 必须一起拍 (★只填一个 ⇒ 红★) + 条件规则 CR-1/CR-2
    T5  边界自证              ⇒ 板三证 + 三张真源表 md5 + 零挂链 + 沙盒只落项目盘 + 零外发

★★**阈值零自造 (★硬纪律★)** ★★:
    ★**CRIT / TOL 只读 `import MECH/service_port_check.py`** ★ ⇒ 本脚本一个判据数字都不自造
    ★**几何输入也不复制粘贴** ★ ⇒ 每个几何值都在【运行期回源页正则解析 + 定位行号】,
      源页漂移 (字面量不在了) ⇒ **fail-closed 判红** ⇒ 不会出现「文档改了闸还在按老数算」
    ★**复算结果还要跟已签收页逐格对拍 (交叉校验)** ★ ⇒ 算错 ⇒ 自己先红

★★**口径声明 (★本闸唯一的建模选择·显式写出·不许藏★)** ★★:
    ★**罩开口 Y 放大 (OI-13 路 B) 时, 开口以【现行开口中心 68.6000】为中心对称放大** ★
    ⇒ 与 ISS-389 §5.3 的每边余量算法 (罩开口 Y 宽 − 清空区 Y 宽) ÷ 2 一致 (J_DEBUG 侧两者同心) ;
      落点 C2 侧的余量按【铜箔 Y 相对罩开口 Y 每边内缩 ≥ 2 × 每边名义需求】判 (ISS-389 U-9 口径)

用法:
    python3 MECH/check_onepass_seat_caliber_decision.py              ⇒ 裸跑 (★读数 = 待拍 N 条★)
    python3 MECH/check_onepass_seat_caliber_decision.py --selftest   ⇒ 反向用例 (★末行 ALL TESTS PASS★)
    python3 MECH/check_onepass_seat_caliber_decision.py --json       ⇒ 机器可读读数
    python3 MECH/check_onepass_seat_caliber_decision.py --root DIR   ⇒ 对着别的根跑 (★沙盒/自测用★)

硬边界 (★违反即本闸不算交卷★):
    ★**只读**: 本脚本只 `open(..., "r")` 真树文件; 唯一写入 = 沙盒 `tmp/iss439/` (★项目盘内★)
    ★**零写板 · 零落表 · 零改既有脚本 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍** ★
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
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# —— 交付物 (新建) ——
DECISION_REL = os.path.join("MECH", "BOARD_ONEPASS_SEAT_CALIBER_DECISION.json")
GATE_NAME = "check_onepass_seat_caliber_decision"
# ★★2026-12-04 04:4x main: 加【挂链状态由台账登记】判据 (★照 HW/check_onepass_boardside_universe_delta.py 的 T6 范式★)
#   ★**为什么**: 本闸 T5 原写死「零挂链 ⇒ state/gate_check.py 里本闸名必须 0 次」⇒ main 一旦把它挂进链, 本闸自己红
#   ★**⇒ 挂了闸 = 链上多一道红** ⇒ ★**挂链被永久堵死** ⇒ 改成【状态由登记册登记】⇒ 挂了绿 · 被人偷删挂链立刻红
#   ★**判据方向未松**: 「待 main 挂链 ⇒ 必须 0 次」这条期望一字未动, 只是它的成立与否改由登记册说了算
GATE_REL = "MECH/check_onepass_seat_caliber_decision.py"
HOOK_LEDGER_REL = "HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json"
HOOK_PENDING = "待 main 挂链"
HOOK_HOOKED = "已挂链"
SANDBOX_REL = os.path.join("tmp", "iss439")

# —— 判据源 (★唯一阈值源★) ——
SPC_REL = os.path.join("MECH", "service_port_check.py")

# —— 板三证 (★与派活书逐字一致★) ——
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME_NS = 1793920037362193413
assert BOARD_MTIME_NS % 1000 == 413, "★板 mtime ns 基线的纳秒尾部被改了★"

# —— 三张真源表 (★零落表自证★) ——
SOURCE_TABLE_MD5 = {
    os.path.join("HW", "netlist_v1.csv"): "6aee500e60ba0732f83a9cf557ba90ab",
    os.path.join("HW", "netlist_v1_pins.csv"): "9174309df1ec9411ac8e8d9e80ee386a",
    os.path.join("HW", "BOM_v1.csv"): "5b9993992405904a60ac96a020b375d8",
}

# —— 决策记录规格 (★逐字固定★) ——
SPEC = "board-seat-caliber-decision/v1"

# —— 8 条 question 的 key (★逐字固定·顺序即页面顺序★) ——
QKEYS = [
    "iss389_oi1_housing_width_window",
    "iss389_oi2_b33_scope_window",
    "iss389_oi3_juart_landing_window",
    "iss389_oi5_clearance_x_tier_window",
    "iss389_oi11_seat_height_window",
    "iss389_oi12_cover_criterion_window",
    "iss389_oi13_y_zero_margin_window",
    "iss389_oi14_dp1_correction_window",
]
Q_OI = {
    "iss389_oi1_housing_width_window": "OI-1",
    "iss389_oi2_b33_scope_window": "OI-2",
    "iss389_oi3_juart_landing_window": "OI-3",
    "iss389_oi5_clearance_x_tier_window": "OI-5",
    "iss389_oi11_seat_height_window": "OI-11",
    "iss389_oi12_cover_criterion_window": "OI-12",
    "iss389_oi13_y_zero_margin_window": "OI-13",
    "iss389_oi14_dp1_correction_window": "OI-14",
}
K_OI1, K_OI2, K_OI3, K_OI5 = QKEYS[0], QKEYS[1], QKEYS[2], QKEYS[3]
K_OI11, K_OI12, K_OI13, K_OI14 = QKEYS[4], QKEYS[5], QKEYS[6], QKEYS[7]

PATH_A = "path_A_criterion_unchanged"
PATH_B = "path_B_nominal_margin"

# —— OI-11 的三档 h (★与 MECH/BOARD_ONEPASS_DEBUG_SEAT_3D_FIT.md §3.1 的三档一致★) ——
H_TIERS = {"param_three_tier": None, "lock_0.9000": 0.90,
           "lock_2.5400": 2.54, "lock_4.0000": 4.00}
# OI-3 的三候选 (★只读键名·几何在源页★)
LANDINGS = {"C1_rot270": "C1", "C2_rot90": "C2", "C3_rot90": "C3"}
# OI-13 的三条路 (★罩开口 Y 宽·几何在源页★)
OPEN_PATHS = ["path_A_accept_zero_margin", "path_B_widen_5.6000", "path_B_widen_5.8000"]

# —— 源页 (★几何输入的出处·只读★) ——
P_JDEBUG = os.path.join("MECH", "BOARD_ONEPASS_JDEBUG_1P27_CLEARANCE.md")
P_JUART = os.path.join("MECH", "BOARD_ONEPASS_JUART_1P27_CLEARANCE.md")
P_FRAME = os.path.join("MECH", "BOARD_PORT_OPENING_S6_FRAME_CALIBER.md")
P_3DFIT = os.path.join("MECH", "BOARD_ONEPASS_DEBUG_SEAT_3D_FIT.md")
P_REWORK = os.path.join("MECH", "BOARD_ONEPASS_DEBUG_SEAT_REWORK_SPEC.md")
P_SYNC = os.path.join("MECH", "BOARD_ONEPASS_MECH_SYNC.md")

# —— 几何输入解析规则 ——
#   每条 = (key, page, pattern, kind) ★kind:
#     "num"    → 第 1 组是数值
#     "range"  → 第 1/2 组是区间上下界 ⇒ 宽度 = hi − lo (★另存 _lo/_hi★)
#     "pair"   → 第 1/2 组两个数值 (存 _a / _b)
#     "quad"   → 第 1..4 组 = x_lo, x_hi, y_lo, y_hi
#     "triple" → 第 1..3 组三个数值 (C1/C2/C3 中心)
#     "hrow"   → h 档那一行的 6 个数
#     "marg"   → OI-5 档那一行的 2 个数 (名义/最坏)
GEOM_RULES = [
    # —— 铜箔 (官方 P1.27 THT) ——
    ("cu_x_debug", P_JDEBUG,
     r"铜箔 X 宽\*\* ★ \| ★\*\*1\.7750\*\* ★ \| ★\*\*4\.0850\*\* ★ \| ★\*\*([0-9.]+)\*\* ★", "num"),
    ("cu_y", P_JDEBUG,
     r"铜箔 Y 高 \| 0\.9000 \| 0\.9000 \| ★\*\*([0-9.]+)\*\* ★", "num"),
    ("cu_x_juart", P_JUART,
     r"官方 THT 铜箔 X 宽\*\* ★ \| ★\*\*`([0-9.]+)`", "num"),
    ("cu_x_juart_cur", P_JUART,
     r"现状铜箔 X 区间 / 宽 \| ★`[0-9.]+\.\.[0-9.]+` \(宽 `([0-9.]+)`\)", "num"),
    # —— 真相页 (开口 / 必须清空区) ——
    ("clr_x_debug", P_FRAME,
     r"调试口 · 必须清空区\*\* \(座体宽 [0-9.]+ = 板读铜箔宽\) \| ★\*\*X ([0-9.]+)\.\.([0-9.]+)", "range"),
    ("clr_y_debug", P_FRAME,
     r"调试口 · 必须清空区\*\* \(座体宽 [0-9.]+ = 板读铜箔宽\) \| ★\*\*X [0-9.]+\.\.[0-9.]+ × Y ([0-9.]+)\.\.([0-9.]+)", "range"),
    ("clr_x_juart", P_FRAME,
     r"检修口 · 必须清空区\*\* \(座体宽 [0-9.]+,.*?\) \| ★\*\*X ([0-9.]+)\.\.([0-9.]+)", "range"),
    ("clr_y_juart", P_FRAME,
     r"检修口 · 必须清空区\*\* \(座体宽 [0-9.]+,.*?\) \| ★\*\*X [0-9.]+\.\.[0-9.]+ × Y ([0-9.]+)\.\.([0-9.]+)", "range"),
    ("open_x_debug", P_FRAME,
     r"调试口 · 开口 \(居中解\)\*\* ★ \| ★\*\*X ([0-9.]+)\.\.([0-9.]+) × Y", "range"),
    ("open_y_debug", P_FRAME,
     r"调试口 · 开口 \(居中解\)\*\* ★ \| ★\*\*X [0-9.]+\.\.[0-9.]+ × Y ([0-9.]+)\.\.([0-9.]+)", "range"),
    ("open_x_juart", P_FRAME,
     r"检修口 · 开口 \(居中解\)\*\* ★ \| ★\*\*X ([0-9.]+)\.\.([0-9.]+) × Y", "range"),
    ("open_y_juart", P_FRAME,
     r"检修口 · 开口 \(居中解\)\*\* ★ \| ★\*\*X [0-9.]+\.\.[0-9.]+ × Y ([0-9.]+)\.\.([0-9.]+)", "range"),
    # —— OI-5 三档里的第 ② 档 (4.0850) ——
    ("clr_x_debug_t2", P_SYNC,
     r"必须清空区 X\*\* ★ \| [0-9.]+\.\.[0-9.]+ \(宽 [0-9.]+\) \| ★\*\*[0-9.]+\.\.[0-9.]+ \(宽 ([0-9.]+),", "num"),
    # —— 落点三候选 (ISS-386 §2 表 + §2.1 中心) ——
    ("land_centers", P_3DFIT,
     r"`C1` 需中心 `([0-9.]+)` / `C2` 需中心 `([0-9.]+)` / `C3` 需中心 `([0-9.]+)`", "triple"),
    ("land_c1", P_3DFIT,
     r"\| `C1` \| rot 270 \| `\([0-9.]+, [0-9.]+\)` \| X `([0-9.]+)\.\.([0-9.]+)` × Y `([0-9.]+)\.\.([0-9.]+)`", "quad"),
    ("land_c2", P_3DFIT,
     r"\| `C2` \| rot 90 \| `\([0-9.]+, [0-9.]+\)` \| X `([0-9.]+)\.\.([0-9.]+)` × Y `([0-9.]+)\.\.([0-9.]+)`", "quad"),
    ("land_c3", P_3DFIT,
     r"\| `C3` \| rot 90 \| `\([0-9.]+, [0-9.]+\)` \| X `([0-9.]+)\.\.([0-9.]+)` × Y `([0-9.]+)\.\.([0-9.]+)`", "quad"),
    # —— OI-13 的开口 Y 放大档 (ISS-389 §5.3 表) ——
    ("open_widen_5600", P_REWORK, r"Δ = 0\.5000` ⇒ `([0-9.]+)`", "num"),
    ("open_widen_5800", P_REWORK, r"Δ = 0\.6000` ⇒ `([0-9.]+)`", "num"),
    ("open_accept_4600", P_REWORK, r"路 A — 接受零余量\*\* ★ \| `([0-9.]+)`", "num"),
    # —— 交叉校验用 (★已签收页的期望值★) ——
    ("ref_pathA", P_REWORK,
     r"路 A — 判据不动\*\* ★ \| 「最坏余量 = 余量 − `TOL` ≥ `CRIT`」保持 \| `J_DEBUG` `([0-9.]+)` · `J_UART` `([0-9.]+)`", "pair"),
    ("ref_pathB", P_REWORK,
     r"路 B — 判据改口径 \(名义余量\)\*\* ★ \| 「名义余量 ≥ `CRIT`」\(不扣 `TOL`\) \| `J_DEBUG` `([0-9.]+)` · `J_UART` `([0-9.]+)`", "pair"),
    ("ref_clr_y_target", P_REWORK, r"`2\.8000` — Y `([0-9.]+)\.\.([0-9.]+)`", "range"),
    ("ref_h090", P_3DFIT,
     r"\| `0\.90` \| `([0-9.]+)` \(铜箔 Y `[0-9.]+` 支配\) \| `(-?[0-9.]+)` / `(-?[0-9.]+)` \| `([0-9.]+)` \| `(-?[0-9.]+)` / `(-?[0-9.]+)`", "hrow"),
    ("ref_h254", P_3DFIT,
     r"\| `2\.54` \(★现行模型★\) \| `([0-9.]+)` \| `(-?[0-9.]+)` / `(-?[0-9.]+)` \| `([0-9.]+)` \| `(-?[0-9.]+)` / `(-?[0-9.]+)`", "hrow"),
    ("ref_h400", P_3DFIT,
     r"\| `4\.00` \| `([0-9.]+)` \| `(-?[0-9.]+)` / `(-?[0-9.]+)` \| `([0-9.]+)` \| `(-?[0-9.]+)` / `(-?[0-9.]+)`", "hrow"),
    ("ref_oi5_t1", P_3DFIT, r"\| `1\.7750` \| `(-?[0-9.]+)` \| `(-?[0-9.]+)` \|", "marg"),
    ("ref_oi5_t2", P_3DFIT, r"\| `4\.0850` \| `(-?[0-9.]+)` \| `(-?[0-9.]+)` \|", "marg"),
    ("ref_oi5_t3", P_3DFIT, r"\| `4\.8100` \| `(-?[0-9.]+)` \| `(-?[0-9.]+)` \|", "marg"),
    ("ref_juart_s0", P_JUART,
     r"\| ★\*\*现状 \(S0\)\*\* ★ \| `[0-9.]+` `\[实测\]` \| `[0-9.]+` `\[实测\]` \| `[0-9.]+\.\.[0-9.]+` \| `(-?[0-9.]+)` `\[推算\]` \| `(-?[0-9.]+)`", "marg"),
    ("ref_c2_inset", P_REWORK, r"内缩只有 `([0-9.]+)` ⇒ 差 `([0-9.]+)`", "pair"),
]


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


def load_spc(root: str):
    """★只读 import 既有闸 ⇒ 阈值零自造 (★零副作用: 只执行模块顶层定义★)
       ★★直接 compile+exec 源码 (★不走 importlib 的 .pyc 缓存★) ⇒ 沙盒里改了常量立刻生效,
          不会因为 __pycache__ 里同尺寸同秒的旧 .pyc 而读到陈旧值★★"""
    import types
    p = os.path.join(root, SPC_REL)
    with open(p, "r", encoding="utf-8") as f:
        src = f.read()
    mod = types.ModuleType("spc_readonly_iss439")
    mod.__file__ = p
    code = compile(src, p, "exec")
    exec(code, mod.__dict__)          # ★只执行模块顶层 (无副作用: 只定义常量与函数)★
    return mod


def load_decision(root: str):
    p = os.path.join(root, DECISION_REL)
    if not os.path.isfile(p):
        return None, "★决策记录文件不存在: %s★" % DECISION_REL
    try:
        return json.loads(read_text(p)), None
    except Exception as e:  # noqa: BLE001
        return None, "★决策记录 JSON 解析失败: %s★" % e


# ==================================================================================================
# 几何输入: 运行期回源页解析 (★源页漂移 ⇒ fail-closed★)
# ==================================================================================================
def load_geom(root: str):
    """⇒ (geom dict, errors list) · 每个几何值都带 provenance = "file:line"★"""
    geom: dict = {}
    prov: dict = {}
    errs: list = []
    cache: dict = {}
    for key, page, pattern, kind in GEOM_RULES:
        p = os.path.join(root, page)
        if p not in cache:
            cache[p] = read_text(p) if os.path.isfile(p) else None
        text = cache[p]
        if text is None:
            errs.append("★几何源页缺失: %s (%s)★" % (page, key))
            continue
        m = re.search(pattern, text)
        if not m:
            errs.append("★几何源漂移: %s 里找不到 %s 的字面量 (★fail-closed★)★" % (page, key))
            continue
        vals = [float(g) for g in m.groups()]
        prov[key] = "%s:%d" % (page, text[: m.start()].count("\n") + 1)
        if kind == "num":
            geom[key] = vals[0]
        elif kind == "range":
            geom[key] = vals[1] - vals[0]
            geom[key + "_lo"], geom[key + "_hi"] = vals[0], vals[1]
        elif kind == "pair":
            geom[key + "_a"], geom[key + "_b"] = vals[0], vals[1]
        elif kind == "triple":
            geom["land_c1_center"], geom["land_c2_center"], geom["land_c3_center"] = vals
        elif kind == "quad":
            geom[key + "_x_lo"], geom[key + "_x_hi"] = vals[0], vals[1]
            geom[key + "_y_lo"], geom[key + "_y_hi"] = vals[2], vals[3]
            geom[key + "_x"] = vals[1] - vals[0]
            geom[key + "_y"] = vals[3] - vals[2]
        elif kind == "hrow":
            geom[key] = {"clr_y": vals[0], "cover_nom": vals[1], "cover_worst": vals[2],
                         "open_y": vals[3], "open_nom": vals[4], "open_worst": vals[5]}
        elif kind == "marg":
            geom[key] = {"nom": vals[0], "worst": vals[1]}
    geom["_prov"] = prov
    return geom, errs


def gprov(geom, key):
    return geom.get("_prov", {}).get(key, "?")


# ==================================================================================================
# 判据链 (★核心公式★ · 每个数都能追到 service_port_check.py 的常量★)
# ==================================================================================================
def crit_of(spc):
    """★CRIT / TOL 现场从 service_port_check.py 取 (★不写死★)★"""
    return float(spc.CRIT), float(spc.TOL["fdm_part"])


def req_of(spc, path):
    """★达标所需每边【名义】余量 ★
       路 A (判据不动): 名义 = CRIT + TOL  ⇒ 最坏 = 名义 − TOL ≥ CRIT (★恰好过阈★)
       路 B (名义口径):   名义 = CRIT        ⇒ FDM 公差不再扣除 (★装配后实际余量只剩 名义 − TOL★)"""
    crit, tol = crit_of(spc)
    if path == PATH_A:
        return crit + tol, "CRIT %.2f + TOL['fdm_part'] %.2f" % (crit, tol)
    if path == PATH_B:
        return crit, "CRIT %.2f (名义口径·不扣 TOL)" % crit
    raise ValueError("未知判据路径: %r" % path)


def verdict(spc, nom, path):
    """★单边余量判决 ⇒ (verdict str, worst float, trace str)★"""
    crit, tol = crit_of(spc)
    worst = nom - tol
    if path == PATH_A:
        ok = worst >= crit - 1e-9
        return ("绿" if ok else "红"), worst, "最坏 = 名义 − TOL['fdm_part'] %.2f ≥ CRIT %.2f" % (tol, crit)
    ok = nom >= crit - 1e-9
    return ("绿" if ok else "红"), worst, "名义 ≥ CRIT %.2f (★不扣 TOL; 装配后实际余量 = 名义 − TOL = %.4f★)" % (crit, worst)


def compute_state(spc, geom, sel, path=None):
    """★全链复算 ⇒ state dict (★每个数带溯源★)★
       sel  : {question_key: selected 字符串或 ""}
       path : 判据路径 (PATH_A / PATH_B); None ⇒ OI-12 未选 ⇒ 相关量一律 None"""
    crit, tol = crit_of(spc)
    st: dict = {"crit": crit, "tol": tol, "lines": [], "conflicts": [], "path": path}

    def emit(s):
        st["lines"].append(s)

    req = None
    req_trace = "待拍 (OI-12 未选) ⇒ 每边名义余量需求待定"
    if path is not None:
        req, req_trace = req_of(spc, path)
    st["req_nominal"] = req
    st["req_trace"] = req_trace
    if path is not None:
        emit("· 判据路径 (OI-12): %s ⇒ 每边名义余量需求 = %s = %.4f  [溯源: service_port_check.py CRIT/TOL]"
             % (path, req_trace, req))

    cu_x_dbg = geom["cu_x_debug"]          # 4.8100
    cu_y = geom["cu_y"]                    # 1.0000
    cu_x_ua = geom["cu_x_juart"]           # 2.2700
    cu_x_ua_cur = geom["cu_x_juart_cur"]  # 0.7750

    # —— X 向 (J_DEBUG): 现状三档 (OI-5) → 目标宽 → 结构件总宽增量 ——
    tier = sel.get(K_OI5) or None
    st["oi5_tier"] = tier
    tiers = {"1.7750": geom["clr_x_debug"], "4.0850": geom["clr_x_debug_t2"], "4.8100": cu_x_dbg}
    clr_x_dbg_now = tiers.get(tier) if tier else None
    st["clr_x_debug_now"] = clr_x_dbg_now
    if clr_x_dbg_now is not None:
        m = (clr_x_dbg_now - cu_x_dbg) / 2.0
        st["dbg_x_margin_nom"] = m
        v, worst, tr = verdict(spc, m, path) if path else ("待定", m - tol, "待 OI-12")
        st["dbg_x_verdict"], st["dbg_x_margin_worst"] = v, worst
        emit("· J_DEBUG 罩住余量 X (现状清空区 %.4f vs 官方 THT 铜箔 %.4f): 名义 %+.4f / 最坏 %+.4f ⇒ %s  [判据 %s]"
             % (clr_x_dbg_now, cu_x_dbg, m, worst, v, tr))
    if req is not None:
        tgt_dbg_x = cu_x_dbg + 2 * req
        st["tgt_clr_x_debug"] = tgt_dbg_x
        emit("· 目标清空区 X (J_DEBUG) = 铜箔 %.4f + 2 × %.4f = %.4f  [铜箔溯源: %s]"
             % (cu_x_dbg, req, tgt_dbg_x, gprov(geom, "cu_x_debug")))
        if clr_x_dbg_now is not None:
            st["dbg_total_width_delta"] = tgt_dbg_x - clr_x_dbg_now
            emit("· 结构件总宽增量 (J_DEBUG) = 目标 %.4f − 现状 %.4f = %+.4f" %
                 (tgt_dbg_x, clr_x_dbg_now, tgt_dbg_x - clr_x_dbg_now))

    # —— X 向 (J_UART): OI-2 决定铜箔宽 · OI-1 决定出件宽 ——
    scope = sel.get(K_OI2) or None
    st["oi2_scope"] = scope
    oi1 = sel.get(K_OI1) or None
    st["oi1_width"] = float(oi1) if oi1 else None
    if scope is not None:
        cu_x_ua_eff = cu_x_ua if scope == "contains_juart" else cu_x_ua_cur
        st["cu_x_juart_eff"] = cu_x_ua_eff
        if oi1:
            m = (float(oi1) - cu_x_ua_eff) / 2.0
            st["uart_x_margin_nom"] = m
            v, worst, tr = verdict(spc, m, path) if path else ("待定", m - tol, "待 OI-12")
            st["uart_x_verdict"], st["uart_x_margin_worst"] = v, worst
            emit("· J_UART 罩住余量 X (OI-1 出件宽 %.4f vs %s 铜箔 %.4f): 名义 %+.4f / 最坏 %+.4f ⇒ %s  [判据 %s]"
                 % (float(oi1), "换官方 THT 后" if scope == "contains_juart" else "现状未换 land",
                    cu_x_ua_eff, m, worst, v, tr))
        if scope == "contains_juart" and req is not None:
            st["tgt_clr_x_juart"] = cu_x_ua + 2 * req
            emit("· 目标清空区 X (J_UART, 若 OI-2 含) = 铜箔 %.4f + 2 × %.4f = %.4f" % (cu_x_ua, req, cu_x_ua + 2 * req))
        if scope == "excludes_juart":
            m = (geom["clr_x_juart"] - cu_x_ua_cur) / 2.0
            st["uart_x_margin_nom"] = m
            v, worst, tr = verdict(spc, m, path) if path else ("待定", m - tol, "待 OI-12")
            st["uart_x_verdict"], st["uart_x_margin_worst"] = v, worst
            emit("· J_UART 不换 land ⇒ 铜箔维持 %.4f, 罩住余量 X 名义 %+.4f / 最坏 %+.4f ⇒ %s  [★但 1.27mm 实物排针仍落不进 0.50 pitch 自绘占位 land (Δ pitch 0.77) ⇒ 结构件零返工 ≠ 实物装得上★]"
                 % (cu_x_ua_cur, m, worst, v))

    # —— Y 向: OI-11 (h) ⇒ 现状 Y (ISS-386 §3.1 口径) + 出件 Y (ISS-389 D-2/U-2 口径) ——
    oi11 = sel.get(K_OI11) or None
    st["oi11"] = oi11
    h = H_TIERS.get(oi11) if oi11 else None
    if oi11 == "param_three_tier":
        h = 4.00
        st["h_note"] = "★三档参数化 ⇒ 本闸按【上界档 4.0000】复算 (★保守·与 ISS-386 DP-5 同源★)"
    st["h"] = h
    if h is not None:
        clr_y_seat = max(h, cu_y)                     # 座体占位 (ISS-386 §3.1 口径)
        st["clr_y_seat"] = clr_y_seat
        m = (clr_y_seat - cu_y) / 2.0
        st["cover_y_now_nom"] = m
        v, worst, tr = verdict(spc, m, path) if path else ("待定", m - tol, "待 OI-12")
        st["cover_y_now_verdict"], st["cover_y_now_worst"] = v, worst
        emit("· 现状 Y 向 (座体高 h = %.4f): 清空区 Y 有效高 = max(h, 铜箔 Y %.4f) = %.4f ⇒ 罩住余量 Y 名义 %+.4f / 最坏 %+.4f ⇒ %s  [★现状口径·ISS-386 §3.1★]"
             % (h, cu_y, clr_y_seat, m, worst, v))
        if req is not None:
            clr_y_req = cu_y + 2 * req                # 判据需求 (ISS-389 D-2/U-2 口径)
            clr_y_target = max(clr_y_seat, clr_y_req)
            st["clr_y_req"], st["clr_y_target"] = clr_y_req, clr_y_target
            open_y_req = clr_y_target + 2 * req
            st["open_y_required"] = open_y_req
            emit("· 出件 Y 向: 判据需求清空区 Y = 铜箔 %.4f + 2 × %.4f = %.4f ; 座体占位 %.4f ⇒ 目标清空区 Y = %.4f ; 罩开口 Y 需求 = %.4f + 2 × %.4f = %.4f"
                 % (cu_y, req, clr_y_req, clr_y_seat, clr_y_target, clr_y_target, req, open_y_req))
            om = (open_y_req - clr_y_target) / 2.0
            emit("·   ⇒ 罩开口 Y 若刚好等于需求 %.4f, 每边余量 = %+.4f / 最坏 %+.4f  [判据 %s]"
                 % (open_y_req, om, om - tol, tr if path else "待 OI-12"))

    # —— 罩开口 Y 选定值 (OI-13) ——
    oi13 = sel.get(K_OI13) or None
    st["oi13"] = oi13
    chosen_open_y = None
    if oi13 == "path_A_accept_zero_margin":
        chosen_open_y = geom["open_accept_4600"]
    elif oi13 == "path_B_widen_5.6000":
        chosen_open_y = geom["open_widen_5600"]
    elif oi13 == "path_B_widen_5.8000":
        chosen_open_y = geom["open_widen_5800"]
    st["chosen_open_y"] = chosen_open_y
    open_y_lo = open_y_hi = None
    if chosen_open_y is not None:
        # ★★口径声明: 放大时以【现行开口中心 68.6000】为中心对称放大 (见文件头「口径声明」)★★
        ctr = (geom["open_y_juart_lo"] + geom["open_y_juart_hi"]) / 2.0
        open_y_lo, open_y_hi = ctr - chosen_open_y / 2.0, ctr + chosen_open_y / 2.0
        st["open_y_lo"], st["open_y_hi"] = open_y_lo, open_y_hi
        if st.get("clr_y_target") is not None:
            om = (chosen_open_y - st["clr_y_target"]) / 2.0
            st["open_y_margin_nom"] = om
            v, worst, tr = verdict(spc, om, path) if path else ("待定", om - tol, "待 OI-12")
            st["open_y_verdict"], st["open_y_margin_worst"] = v, worst
            emit("· 罩开口 Y (OI-13 选 %s) = %.4f (Y %.4f..%.4f) ; 相对目标清空区 Y %.4f ⇒ 每边余量 %+.4f / 最坏 %+.4f ⇒ %s"
                 % (oi13, chosen_open_y, open_y_lo, open_y_hi, st["clr_y_target"], om, worst, v))
            if st.get("open_y_required") is not None and chosen_open_y + 1e-9 < st["open_y_required"]:
                st["conflicts"].append(
                    "★罩开口 Y 装不下: OI-13 选 %s ⇒ %.4f ; 但需求 = %.4f ⇒ 差 %.4f★"
                    % (oi13, chosen_open_y, st["open_y_required"], st["open_y_required"] - chosen_open_y))

    # —— 落点 (OI-3) ⇒ 清空区中心 + 铜箔 Y 相对罩开口 Y 每边内缩 ——
    oi3 = sel.get(K_OI3) or None
    st["oi3"] = oi3
    if oi3:
        cand = LANDINGS[oi3]
        center = geom["land_%s_center" % cand.lower()]
        cur_center = (geom["clr_x_juart_lo"] + geom["clr_x_juart_hi"]) / 2.0
        st["clear_center_x"], st["cur_clear_center_x"] = center, cur_center
        st["clear_center_shift"] = center - cur_center
        emit("· 落点 %s (%s) ⇒ 座体清空区中心 X = %.4f (现状 %.4f ⇒ 移 %+.4f)  [溯源: %s]"
             % (oi3, cand, center, cur_center, center - cur_center, gprov(geom, "land_centers")))
        if open_y_lo is not None:
            cu_lo = geom["land_%s_y_lo" % cand.lower()]
            cu_hi = geom["land_%s_y_hi" % cand.lower()]
            inset = min(cu_lo - open_y_lo, open_y_hi - cu_hi)
            st["copper_inset_y"] = inset
            if req is not None:
                need_inset = 2 * req
                st["copper_inset_need"], st["ecc_tol_y"] = need_inset, inset - need_inset
                emit("·   铜箔 Y 相对罩开口 Y 每边内缩 = %.4f (需求 2 × %.4f = %.4f) ⇒ 偏心容差 %+.4f  [铜箔 bbox 溯源: %s]"
                     % (inset, req, need_inset, inset - need_inset, gprov(geom, "land_%s" % cand.lower())))
                if inset + 1e-9 < need_inset:
                    st["conflicts"].append(
                        "★落点 %s 的铜箔装不进罩开口 Y: 每边内缩 %.4f < 需求 %.4f ⇒ 差 %.4f★"
                        % (oi3, inset, need_inset, need_inset - inset))

    # —— 返工判定 ——
    st["rework_debug"] = ("要返工" if st.get("dbg_x_verdict") == "红"
                          else ("不用返工" if st.get("dbg_x_verdict") == "绿" else "待拍"))
    if scope == "contains_juart":
        st["rework_juart"] = ("要返工" if st.get("uart_x_verdict") == "红"
                              else ("不用返工" if st.get("uart_x_verdict") == "绿" else "待拍"))
    elif scope == "excludes_juart":
        st["rework_juart"] = "零返工 (★但实物排针落不进 0.50 pitch 自绘占位 land ⇒ Δ pitch 0.77 ⇒ 结构件零返工 ≠ 实物装得上★)"
    else:
        st["rework_juart"] = "待拍 (OI-2 未选)"

    # —— DP-1 订正目标 (OI-14) ——
    oi14 = sel.get(K_OI14) or None
    st["oi14"] = oi14
    if oi14 == "withdraw_correction_keep_3.4700":
        st["dp1_target"] = 3.4700
    elif oi14 in ("correct_4.0700_new_page_only", "correct_4.0700_with_old_page"):
        st["dp1_target"] = 4.0700
    else:
        st["dp1_target"] = None
    return st


# ==================================================================================================
# 决策影响矩阵 (★每个候选的结构侧后果·逐候选算·不排序不建议★)
# ==================================================================================================
def option_effects(spc, geom, doc):
    """⇒ {question_key: [(option, [效果串…]), …]} ★每个候选的后果自己算出来★"""
    crit, tol = crit_of(spc)
    cu_x_dbg, cu_y = geom["cu_x_debug"], geom["cu_y"]
    cu_x_ua, cu_x_ua_cur = geom["cu_x_juart"], geom["cu_x_juart_cur"]
    rn_a, rn_b = crit + tol, crit
    out: dict = {}

    def eff(k):
        return out.setdefault(k, [])

    # —— OI-1: J_UART 座体必须清空区 X 宽 (出件宽) ——
    for opt in ("2.5400", "3.4700", "4.0700"):
        w = float(opt)
        bits = []
        for scope_tag, cu in (("若 OI-2 含 (铜箔 2.2700)", cu_x_ua),
                              ("若 OI-2 不含 (铜箔 0.7750)", cu_x_ua_cur)):
            m = (w - cu) / 2.0
            v, worst, _ = verdict(spc, m, PATH_A)
            vb, _, _ = verdict(spc, m, PATH_B)
            bits.append("%s: 名义 %+.4f / 最坏 %+.4f ⇒ 路A %s · 路B %s" % (scope_tag, m, worst, v, vb))
        bits.append("路A 目标清空区 X = 铜箔 2.2700 + 2 × %.4f = %.4f" % (rn_a, cu_x_ua + 2 * rn_a))
        bits.append("路B 目标清空区 X = 铜箔 2.2700 + 2 × %.4f = %.4f" % (rn_b, cu_x_ua + 2 * rn_b))
        eff(K_OI1).append((opt, bits))

    # —— OI-2: B33 含不含 J_UART ——
    for opt, desc in (("contains_juart", "含 ⇒ J_UART 结构件同批返工"),
                      ("excludes_juart", "不含 ⇒ J_UART 结构件零返工")):
        bits = [desc]
        if opt == "contains_juart":
            m = (4.0700 - cu_x_ua) / 2.0
            v, worst, _ = verdict(spc, m, PATH_A)
            bits.append("按出件宽 4.0700: 罩住余量 X 名义 %+.4f / 最坏 %+.4f ⇒ %s (路A 判据)" % (m, worst, v))
            bits.append("清空区 2.5400×2.5400 → %.4f×%.4f (X %+.4f · Y %+.4f), 中心随落点移 %+.4f/%+.4f/%+.4f"
                        % (cu_x_ua + 2 * rn_a, cu_y + 2 * rn_a, (cu_x_ua + 2 * rn_a) - 2.5400,
                           (cu_y + 2 * rn_a) - 2.5400, -0.9250, 0.1450, 0.0450))
            bits.append("★罩开口 Y 只有落点 C1/C3 才不动, C2 要改 (见 OI-3/OI-13)")
        else:
            m = (2.5400 - cu_x_ua_cur) / 2.0
            bits.append("铜箔维持 %.4f ⇒ 罩住余量 X 名义 %+.4f / 最坏 %+.4f (现状档)"
                        % (cu_x_ua_cur, m, m - tol))
            bits.append("★但板上 BOM (HW/BOM_v1.csv:77) 与网表 (HW/netlist_v1.csv:399) 写的 1.27mm 实物排针仍落不进 0.50 pitch 自绘占位 land ⇒ Δ pitch 0.77 ⇒ 结构件零返工 ≠ 实物装得上")
        eff(K_OI2).append((opt, bits))

    # —— OI-3: 落点三选一 ——
    for opt, cand in LANDINGS.items():
        center = geom["land_%s_center" % cand.lower()]
        cur = (geom["clr_x_juart_lo"] + geom["clr_x_juart_hi"]) / 2.0
        cu_lo = geom["land_%s_y_lo" % cand.lower()]
        cu_hi = geom["land_%s_y_hi" % cand.lower()]
        inset = min(cu_lo - geom["open_y_juart_lo"], geom["open_y_juart_hi"] - cu_hi)
        bits = ["清空区中心 X = %.4f (现状 %.4f ⇒ 移 %+.4f)" % (center, cur, center - cur),
                "铜箔 Y bbox %.4f..%.4f ⇒ 相对罩开口 Y 每边内缩 = %.4f (需求 2 × %.4f = %.4f) ⇒ 偏心容差 %+.4f"
                % (cu_lo, cu_hi, inset, rn_a, 2 * rn_a, inset - 2 * rn_a)]
        if inset + 1e-9 < 2 * rn_a:
            bits.append("★路A 判据下【不可行】(差 %.4f) ⇒ 必须配 OI-13 放大开口 Y 或 OI-11 定 4.0000"
                        % (2 * rn_a - inset))
        else:
            bits.append("★路A 判据下可行 (偏心容差 %+.4f)" % (inset - 2 * rn_a))
        eff(K_OI3).append((opt, bits))

    # —— OI-5: J_DEBUG 清空区 X 三档 ——
    for opt, cur in (("1.7750", geom["clr_x_debug"]), ("4.0850", geom["clr_x_debug_t2"]),
                     ("4.8100", cu_x_dbg)):
        m = (cur - cu_x_dbg) / 2.0
        v, worst, _ = verdict(spc, m, PATH_A)
        vb, _, _ = verdict(spc, m, PATH_B)
        bits = ["现状清空区 X %.4f vs 铜箔 %.4f ⇒ 罩住余量 X 名义 %+.4f / 最坏 %+.4f ⇒ 路A %s · 路B %s"
                % (cur, cu_x_dbg, m, worst, v, vb),
                "三档红绿方向【完全相同】(全红) ⇒ 只改返工幅度, 不改『结构件要不要动』",
                "路A 目标 %.4f ⇒ 结构件总宽增量 %+.4f ; 路B 目标 %.4f ⇒ 总宽增量 %+.4f"
                % (cu_x_dbg + 2 * rn_a, cu_x_dbg + 2 * rn_a - cur, cu_x_dbg + 2 * rn_b, cu_x_dbg + 2 * rn_b - cur)]
        eff(K_OI5).append((opt, bits))

    # —— OI-11: 座体真实高 h ——
    for opt, h in (("param_three_tier", 4.00), ("lock_0.9000", 0.90),
                   ("lock_2.5400", 2.54), ("lock_4.0000", 4.00)):
        seat = max(h, cu_y)
        m = (seat - cu_y) / 2.0
        v, worst, _ = verdict(spc, m, PATH_A)
        clr_y_target = max(seat, cu_y + 2 * rn_a)
        open_y_req = clr_y_target + 2 * rn_a
        bits = ["现状清空区 Y 有效高 = max(h %.4f, 铜箔 Y %.4f) = %.4f ⇒ 罩住余量 Y 名义 %+.4f / 最坏 %+.4f ⇒ %s"
                % (h, cu_y, seat, m, worst, v),
                "出件目标清空区 Y = max(座体占位 %.4f, 判据需求 %.4f) = %.4f ⇒ 罩开口 Y 需求 %.4f"
                % (seat, cu_y + 2 * rn_a, clr_y_target, open_y_req)]
        if opt == "param_three_tier":
            bits.append("★本闸按上界档 4.0000 复算 (保守); ISS-390 §6.1: 厂件柱高 3.05 ⇒ h=0.90 档物理装不下 ⇒ 可行档 2.54 / 4.00")
        if opt == "lock_4.0000":
            bits.append("★一次改动同时解掉 OI-13 与落点 C2 的 0.2000 死结 (罩开口 Y 需求 %.4f ⇒ OI-13 必须走放大路)" % open_y_req)
        eff(K_OI11).append((opt, bits))

    # —— OI-12: 罩住判据口径 ——
    for opt, tag in ((PATH_A, "路 A (判据不动)"), (PATH_B, "路 B (名义余量口径)")):
        req, trace = req_of(spc, opt)
        bits = ["每边名义余量需求 = %s = %.4f" % (trace, req),
                "J_DEBUG 目标清空区 X = 铜箔 %.4f + 2 × %.4f = %.4f" % (cu_x_dbg, req, cu_x_dbg + 2 * req),
                "J_UART 目标清空区 X = 铜箔 %.4f + 2 × %.4f = %.4f" % (cu_x_ua, req, cu_x_ua + 2 * req),
                "目标清空区 Y = 铜箔 %.4f + 2 × %.4f = %.4f" % (cu_y, req, cu_y + 2 * req)]
        if opt == PATH_A:
            bits.append("★最坏余量 = 名义 − TOL ≥ CRIT ⇒ 每边 0.9000 ⇒ 恰好压线; 不改任何既有判据页")
        else:
            bits.append("★FDM ±0.3000 公差不再扣除 ⇒ 装配后实际余量只剩 %.4f (名义 %.4f − TOL)" % (req - tol, req))
            bits.append("★J_DEBUG 的 %.4f 比通用库件 courtyard 6.0900 还小 0.0800 ⇒ 『比 courtyard 还大』的反常消失" % (cu_x_dbg + 2 * req))
            bits.append("★J_UART 的 %.4f 正好等于 ISS-377 DP-1 那个数 ⇒ OI-14 的订正动作要撤销 (两条必须一起拍)" % (cu_x_ua + 2 * req))
        eff(K_OI12).append((opt, bits))

    # —— OI-13: Y 向零余量 ——
    for opt, w, tag in (("path_A_accept_zero_margin", geom["open_accept_4600"], "路 A (接受零余量)"),
                         ("path_B_widen_5.6000", geom["open_widen_5600"], "路 B (放大 Δ0.5000)"),
                         ("path_B_widen_5.8000", geom["open_widen_5800"], "路 B (放大 Δ0.6000)")):
        clr_y_target = max(max(2.54, cu_y), cu_y + 2 * rn_a)
        om = (w - clr_y_target) / 2.0
        v, worst, _ = verdict(spc, om, PATH_A)
        bits = ["罩开口 Y = %.4f ; 相对目标清空区 Y %.4f ⇒ 每边余量 %+.4f / 最坏 %+.4f ⇒ %s (路A 判据)"
                % (w, clr_y_target, om, worst, v),
                "罩开口 Y 需求 = 目标清空区 Y %.4f + 2 × %.4f = %.4f" % (clr_y_target, rn_a, clr_y_target + 2 * rn_a)]
        if opt == "path_A_accept_zero_margin":
            bits.append("★开口零改动 ⇒ 代价 = J_DEBUG 与落点 C1/C3 的 Y 向偏心容差 0.0000 + 装配全靠人工对位")
        else:
            bits.append("★罩开口 Y 重做 ⇒ 罩外观缝 + 防水防尘 + 镜脚壁厚同批重做 (两件同批)")
        eff(K_OI13).append((opt, bits))

    # —— OI-14: DP-1 订正 ——
    for opt, bits in (
        ("correct_4.0700_new_page_only",
         ["订正目标 = 4.0700 (铜箔 2.2700 + 2 × 0.9000) ⇒ 最坏 0.6000 = CRIT ⇒ 恰好过阈",
          "★订正块只写在新页与机器块 (老页 ISS-377 是已签收件 ⇒ 零改)"]),
        ("correct_4.0700_with_old_page",
         ["订正目标 = 4.0700 (同左)",
          "★订正块往老页 ISS-377 §3.2 落 ⇒ 要改已签收页 (main 的地界)"]),
        ("withdraw_correction_keep_3.4700",
         ["撤销订正 ⇒ 保持 3.4700 (铜箔 2.2700 + 2 × CRIT) ⇒ 最坏 0.3000 < CRIT 0.6000 ⇒ 那一趟会再判红",
          "★只在 OI-12 走路 B (名义余量口径) 时才成立 ⇒ 两条必须一起拍"])):
        eff(K_OI14).append((opt, bits))
    return out


# ==================================================================================================
# T1 · 决策记录格式
# ==================================================================================================
def check_t1(doc):
    lines, bad = [], []
    if doc is None:
        return False, ["★T1 红: 决策记录读不到★"]
    if doc.get("spec") != SPEC:
        bad.append("spec = %r ≠ %r" % (doc.get("spec"), SPEC))
    qs = doc.get("questions")
    if not isinstance(qs, list):
        bad.append("questions 不是数组")
        qs = []
    keys = [q.get("key") for q in qs if isinstance(q, dict)]
    missing = [k for k in QKEYS if k not in keys]
    extra = [k for k in keys if k not in QKEYS]
    if missing:
        bad.append("缺 question: %s" % ", ".join(missing))
    if extra:
        bad.append("多 question: %s" % ", ".join(extra))
    for q in qs:
        if not isinstance(q, dict):
            bad.append("question 不是对象")
            continue
        k = q.get("key")
        opts = q.get("options")
        if not isinstance(opts, list) or not opts:
            bad.append("%s 的 options 不是非空数组" % k)
            continue
        sel = q.get("selected")
        if not isinstance(sel, str):
            bad.append("%s 的 selected 不是字符串 (待填模板必须留空字符串)" % k)
            continue
        if sel != "" and sel not in opts:
            bad.append("%s 的 selected = %r 不在 options %s 里" % (k, sel, opts))
        for f in ("selected_by", "decided_at"):
            if not isinstance(q.get(f, ""), str):
                bad.append("%s 的 %s 不是字符串" % (k, f))
    if bad:
        return False, ["★T1 红: 决策记录格式不合法: %s★" % "; ".join(bad)]
    lines.append("✅ T1: spec 逐字 = %s · 8 条 question 齐全 · selected 全部 ∈ options (★待填模板的 selected 全空 = 合法★)" % SPEC)
    return True, lines


# ==================================================================================================
# T2 · 待拍诚实
# ==================================================================================================
def check_t2(doc):
    qs = doc.get("questions", []) if isinstance(doc, dict) else []
    sel_map = {q.get("key"): q.get("selected", "") for q in qs if isinstance(q, dict)}
    pending = [k for k in QKEYS if not sel_map.get(k)]
    decided = [k for k in QKEYS if sel_map.get(k)]
    lines = []
    if pending:
        lines.append("★待拍 (8 条中 %d 条待拍)★ ⇒ ★结构侧【尚未放行】: 待拍项 = %s"
                     % (len(pending), ", ".join("%s(%s)" % (Q_OI[k], k) for k in pending)))
        lines.append("   · 已拍 %d 条: %s" % (len(decided),
                     ", ".join("%s(%s)=%s" % (Q_OI[k], k, sel_map[k]) for k in decided) or "无"))
        lines.append("   · ★★**本闸不代拍: 建议值在 MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md §A-1, 一律标【建议·非已决定】★★**")
    else:
        lines.append("✅ 全拍 (8/8) ⇒ 8 条口径全部有值 ⇒ 下游余量已按 selected 重算 (见 T3)")
    return (not pending), lines, pending, decided


# ==================================================================================================
# T4 · 耦合一致性
# ==================================================================================================
def check_t4(doc):
    lines, bad = [], []
    qs = doc.get("questions", []) if isinstance(doc, dict) else []
    sel = {q.get("key"): q.get("selected", "") for q in qs if isinstance(q, dict)}
    s12, s14 = sel.get(K_OI12, ""), sel.get(K_OI14, "")
    if bool(s12) != bool(s14):
        bad.append("OI-12 与 OI-14 必须一起拍 (★现在只填了一个: OI-12=%r / OI-14=%r★)" % (s12, s14))
    else:
        lines.append("✅ T4a: OI-12 与 OI-14 %s (★both empty = 都待拍, 不是矛盾★)"
                     % ("都填了" if s12 else "都还没填"))
    if s12 and s14:
        if s12 == PATH_B and s14 != "withdraw_correction_keep_3.4700":
            bad.append("CR-1: OI-12 走路 B (改名义余量口径) ⇒ 3.4700 反而对 ⇒ OI-14 必须撤销订正, 现在是 %r" % s14)
        if s12 == PATH_A and s14 == "withdraw_correction_keep_3.4700":
            bad.append("CR-2: OI-12 走路 A (判据不动) ⇒ 3.4700 差 0.6000 不过阈 ⇒ OI-14 必须订正, 现在是 %r" % s14)
        if s12 == PATH_A and s14.startswith("correct_4.0700"):
            lines.append("✅ T4b: CR-1/CR-2 自洽 (OI-12 走路 A ⇒ OI-14 订正为 4.0700)")
        if s12 == PATH_B and s14 == "withdraw_correction_keep_3.4700":
            lines.append("✅ T4b: CR-1/CR-2 自洽 (OI-12 走路 B ⇒ OI-14 撤销订正, 保持 3.4700)")
    return (not bad), lines, bad


# ==================================================================================================
# T5 · 边界自证
# ==================================================================================================
def read_hook_status(root: str, gate_rel: str):
    """★挂链状态由台账登记 ⇒ (status, note) ★★status=None ⇒ 未登记 / 读不到 ⇒ fail-closed★★"""
    p = os.path.join(root, HOOK_LEDGER_REL)
    txt = read_text(p)
    if txt is None:
        return None, ("★挂链状态登记册读不到: %s ⇒ fail-closed" % os.path.basename(p))
    try:
        led = json.loads(txt)
    except Exception as e:  # noqa: BLE001
        return None, ("★挂链状态登记册解析失败: %s ⇒ fail-closed" % e)
    reg = led.get("hook_status_registry") or {}
    ent = reg.get(gate_rel)
    if not isinstance(ent, dict) or not str(ent.get("hook_status") or "").strip():
        return None, ("★本闸未在登记册 hook_status_registry 里登记 ⇒ 无法自证挂链状态 ⇒ fail-closed")
    return str(ent.get("hook_status")).strip(), "登记册 hook_status=%s" % ent.get("hook_status")


def check_t5(root: str, sandbox: str):
    lines, bad = [], []
    p = os.path.join(root, BOARD_REL)
    if not os.path.isfile(p):
        bad.append("板文件缺失")
    else:
        stt = os.stat(p)
        if md5_of(p) != BOARD_MD5:
            bad.append("板 md5 ≠ 基线")
        if stt.st_size != BOARD_SIZE:
            bad.append("板 size ≠ %d" % BOARD_SIZE)
        if stt.st_mtime_ns != BOARD_MTIME_NS:
            bad.append("板 mtime ≠ 基线")
    for rel, base in SOURCE_TABLE_MD5.items():
        fp = os.path.join(root, rel)
        if not os.path.isfile(fp):
            bad.append("%s 缺失" % rel)
        elif md5_of(fp) != base:
            bad.append("%s md5 ≠ 落表台账登记值" % rel)
    gc = os.path.join(root, "state", "gate_check.py")
    hook = read_text(gc).count(GATE_NAME) if os.path.isfile(gc) else -1
    # ★★2026-12-04 04:4x main: 「零挂链」⇒ 【挂链状态由登记册登记】(★照 universe_delta 的 T6 范式★)
    #   登记册写「待 main 挂链」⇒ 期望链上命中 0 次 ; 写「已挂链」⇒ 期望 ≥1 次 ; 未登记 ⇒ fail-closed
    hstatus, hnote = read_hook_status(root, GATE_REL)
    if hstatus is None:
        bad.append("★%s★" % hnote)
    elif hstatus == HOOK_PENDING:
        if hook != 0:
            bad.append("★零挂链破了: 登记册状态=「待 main 挂链」⇒ state/gate_check.py 里出现本闸 %d 次 (★期望 0 次★)" % hook)
    elif hstatus == HOOK_HOOKED:
        if hook < 1:
            bad.append("★挂链被偷删: 登记册状态=「已挂链」⇒ state/gate_check.py 里出现本闸 %d 次 (★期望 ≥1 次★)" % hook)
    else:
        bad.append("★登记册 hook_status=%r 非法 (★合法值只有「待 main 挂链」/「已挂链」★)" % hstatus)
    sb = os.path.abspath(sandbox)
    if not sb.startswith(os.path.abspath(root) + os.sep):
        bad.append("★沙盒不在项目盘内★")
    if bad:
        return False, ["★T5 红: 边界破了: %s★" % "; ".join(bad)]
    lines.append("✅ T5: 板三证 md5/size/mtime 逐字等于基线 · 三张真源表 md5 未变 · %s · 链上命中计数 = %d · 沙盒在项目盘内" % (hnote, hook))
    lines.append("   · 板 md5 = %s · size = %d" % (BOARD_MD5, BOARD_SIZE))
    return True, lines


def zero_outbound_check(root: str):
    """★零外发: AST 自证 —— 本闸 + MECH 域, 一行都不碰 smtplib / requests / urllib / socket★"""
    banned = {"smtplib", "requests", "urllib", "socket"}
    hits = []
    files = []
    for dirpath, dirnames, filenames in os.walk(os.path.join(root, "MECH")):
        dirnames[:] = [d for d in dirnames if d not in ("__pycache__", "print", "tools")]
        files += [os.path.join(dirpath, fn) for fn in filenames if fn.endswith(".py")]
    for fp in files:
        try:
            tree = ast.parse(read_text(fp), filename=fp)
        except Exception:  # noqa: BLE001
            continue
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                mods = [node.module.split(".")[0]]
            for m in mods:
                if m in banned:
                    hits.append("%s:%d %s" % (os.path.relpath(fp, root), node.lineno, m))
    return hits


# ==================================================================================================
# 交叉校验: 本闸复算 vs 已签收页的期望值 (★算错 ⇒ 自己先红★)
# ==================================================================================================
def cross_check(spc, geom):
    lines, ok = [], True
    crit, tol = crit_of(spc)
    rn_a, rn_b = crit + tol, crit
    cu_x_dbg, cu_y, cu_x_ua = geom["cu_x_debug"], geom["cu_y"], geom["cu_x_juart"]

    def cmp(name, got, ref):
        nonlocal ok
        if ref is None:
            ok = False
            lines.append("★交叉校验红: %s 的期望值在源页里没解析到 (★fail-closed★)★" % name)
        elif abs(got - ref) > 1e-6:
            ok = False
            lines.append("★交叉校验红: %s 本闸算 %.4f ≠ 源页 %.4f★" % (name, got, ref))
        else:
            lines.append("✅ 交叉校验: %s = %.4f == 源页期望值" % (name, got))

    cmp("J_DEBUG 目标清空区 X (路 A)", cu_x_dbg + 2 * rn_a, geom.get("ref_pathA_a"))
    cmp("J_UART 目标清空区 X (路 A)", cu_x_ua + 2 * rn_a, geom.get("ref_pathA_b"))
    cmp("J_DEBUG 目标清空区 X (路 B)", cu_x_dbg + 2 * rn_b, geom.get("ref_pathB_a"))
    cmp("J_UART 目标清空区 X (路 B)", cu_x_ua + 2 * rn_b, geom.get("ref_pathB_b"))
    cmp("目标清空区 Y (路 A)", cu_y + 2 * rn_a, geom.get("ref_clr_y_target"))
    for tier, key, cur in (("1.7750", "ref_oi5_t1", geom["clr_x_debug"]),
                           ("4.0850", "ref_oi5_t2", geom["clr_x_debug_t2"]),
                           ("4.8100", "ref_oi5_t3", cu_x_dbg)):
        m = (cur - cu_x_dbg) / 2.0
        row = geom.get(key) or {}
        cmp("OI-5 %s 档 现状罩住余量 X (名义)" % tier, m, row.get("nom"))
        cmp("OI-5 %s 档 现状罩住余量 X (最坏)" % tier, m - tol, row.get("worst"))
    for h, key in ((0.90, "ref_h090"), (2.54, "ref_h254"), (4.00, "ref_h400")):
        row = geom.get(key)
        if row is None:
            ok = False
            lines.append("★交叉校验红: h = %.2f 档的源页行没解析到 (★fail-closed★)★" % h)
            continue
        seat = max(h, cu_y)
        cmp("h = %.2f 档 清空区 Y 有效高" % h, seat, row["clr_y"])
        cmp("h = %.2f 档 罩住余量 Y (名义)" % h, (seat - cu_y) / 2.0, row["cover_nom"])
        cmp("h = %.2f 档 罩住余量 Y (最坏)" % h, (seat - cu_y) / 2.0 - tol, row["cover_worst"])
        cmp("h = %.2f 档 罩开口 Y" % h, max(geom["open_y_debug"], h + 2 * rn_a), row["open_y"])
    cmp("J_UART 现状 (S0) 罩住余量 X (名义)", (geom["clr_x_juart"] - geom["cu_x_juart_cur"]) / 2.0,
        (geom.get("ref_juart_s0") or {}).get("nom"))
    inset_c2 = min(geom["land_c2_y_lo"] - geom["open_y_juart_lo"],
                    geom["open_y_juart_hi"] - geom["land_c2_y_hi"])
    cmp("落点 C2 铜箔 Y 每边内缩", inset_c2, geom.get("ref_c2_inset_a"))
    cmp("落点 C2 内缩缺口", 2 * rn_a - inset_c2, geom.get("ref_c2_inset_b"))
    return ok, lines


# ==================================================================================================
# 裸跑主流程
# ==================================================================================================
def run(root: str, as_json: bool = False) -> int:
    out_lines = []

    def P(s=""):
        out_lines.append(s)
        if not as_json:
            print(s)

    P("=" * 100)
    P("ISS-439 · 「板那一趟」开工前 · 座体口径八连问【复算闸】 (mech-lead · 2026-11-30)")
    P("=" * 100)
    P("★ rc 口径: rc=0 ⇒ 决策记录合法 + 耦合自洽 + 几何自洽 + 边界完好; ★★rc=0 【不等于】结构侧可以开工★★")
    P("★           读数里会写明当前是【待拍 (8 条中 N 条待拍)】还是【全拍 (8/8)】")
    P("★           rc=1 ⇒ 红 = 记录坏了 / 耦合矛盾 / 几何不自洽 / 边界破了")
    P("★ 判据源: 只读 import MECH/service_port_check.py ⇒ CRIT / TOL 零自造")
    P("★ 根: %s" % root)
    P("")

    spc = load_spc(root)
    crit, tol = crit_of(spc)
    geom, geom_errs = load_geom(root)

    doc, doc_err = load_decision(root)
    t1_ok, t1_lines = check_t1(doc)
    for l in t1_lines:
        P(l)
    if doc_err:
        P("★T1 红: %s★" % doc_err)
    for e in geom_errs:
        P("★几何源 红: %s★" % e)
    P("")
    P("── 判据链常量 (★全部来自 MECH/service_port_check.py L126-L127★) " + "─" * 34)
    P("   · CRIT = 2 x TOL['fdm_part'] = %.2f · TOL['fdm_part'] = %.2f" % (crit, tol))
    P("   · 达标所需每边名义余量: 路 A = CRIT + TOL = %.4f · 路 B = CRIT = %.4f" % (crit + tol, crit))
    P("")
    P("── 几何输入 (★运行期回源页解析·每条带 file:line★) " + "─" * 40)
    for k in ("cu_x_debug", "cu_y", "cu_x_juart", "cu_x_juart_cur", "clr_x_debug", "clr_y_debug",
              "clr_x_juart", "clr_y_juart", "open_x_debug", "open_y_debug",
              "open_x_juart", "open_y_juart", "clr_x_debug_t2"):
        if k in geom:
            P("   · %-18s = %10.4f   ← %s" % (k, geom[k], gprov(geom, k)))
    P("")

    t2_ok, t2_lines, pending, decided = check_t2(doc)
    P("── T2 · 待拍诚实 " + "─" * 78)
    for l in t2_lines:
        P(l)
    P("")

    t4_ok, t4_lines, t4_bad = check_t4(doc)
    P("── T4 · 耦合一致性 " + "─" * 74)
    for l in t4_lines:
        P(l)
    for b in t4_bad:
        P("★T4 红: %s★" % b)
    P("")

    sel_map = {}
    if isinstance(doc, dict):
        for q in doc.get("questions", []):
            if isinstance(q, dict):
                sel_map[q.get("key")] = q.get("selected", "")
    path = sel_map.get(K_OI12) or None
    state = compute_state(spc, geom, sel_map, path) if not geom_errs else {"lines": [], "conflicts": []}
    P("── T3 · 全链复算 (★按已填的 selected 重算下游余量★) " + "─" * 48)
    for l in state.get("lines", []):
        P(l)
    for c in state.get("conflicts", []):
        P(c)
    if not decided:
        P("   · ★全部待拍 ⇒ 下游余量无 selected 可依 ⇒ 本闸【不】给任何假设值 (★不代拍★)")
    P("")

    P("── T3b · 决策影响矩阵 (★每个候选的结构侧后果·不排序不建议★) " + "─" * 32)
    effects = option_effects(spc, geom, doc) if not geom_errs else {}
    for q in (doc.get("questions", []) if isinstance(doc, dict) else []):
        if not isinstance(q, dict):
            continue
        k = q.get("key")
        P("   【%s】%s" % (Q_OI.get(k, "?"), q.get("ask", "")))
        for opt, bits in effects.get(k, []):
            for i, b in enumerate(bits):
                P("      · %s %s" % (("⇒" if i == 0 else "  "), b))
            P("")
    P("")

    x_ok, x_lines = cross_check(spc, geom) if not geom_errs else (False, ["★几何源红·跳过交叉校验★"])
    P("── 交叉校验 (★本闸复算 vs 已签收页 ISS-371/374/386/389 的期望值★) " + "─" * 30)
    for l in x_lines:
        P(l)
    P("")

    sandbox = os.path.join(root, SANDBOX_REL)
    t5_ok, t5_lines = check_t5(root, sandbox)
    P("── T5 · 边界自证 " + "─" * 78)
    for l in t5_lines:
        P(l)
    ob_hits = zero_outbound_check(root)
    if ob_hits:
        P("★零外发 红: MECH 域命中 %s★" % ", ".join(ob_hits))
    else:
        P("✅ 零外发: AST 自证 MECH 域全树, smtplib/requests/urllib/socket 0 命中")
    P("")

    red = []
    if not t1_ok:
        red.append("T1")
    if not t4_ok:
        red.append("T4")
    if not x_ok:
        red.append("T3(交叉校验)")
    if not t5_ok:
        red.append("T5")
    if ob_hits:
        red.append("T5(零外发)")
    if state.get("conflicts"):
        red.append("T3(几何冲突)")
    if geom_errs:
        red.append("T3(几何源漂移)")

    P("=" * 100)
    if red:
        P("★判决: ★红★ ⇒ 红的项: %s" % ", ".join(red))
        P("★  ★红的是【决策记录 / 选出来的组合】, 不是闸坏了。★")
        rc = 1
    else:
        if pending:
            P("★判决: 【待拍 (8 条中 %d 条待拍)】 ⇒ 结构侧【尚未放行】 (★不是「绿」·不是「可以开工了」★)" % len(pending))
        else:
            P("★判决: 【全拍 (8/8)】 ⇒ 下游余量已重算完毕 (★但签收权在 main / 老板, 本闸不代拍★)")
        rc = 0
    P("=" * 100)

    if as_json:
        print(json.dumps({
            "spec": SPEC, "rc": rc, "pending": pending, "decided": decided,
            "red": red, "crit": crit, "tol": tol,
            "geom_errors": geom_errs, "outbound_hits": ob_hits,
            "state": {k: v for k, v in state.items() if k != "lines"},
            "lines": out_lines,
        }, ensure_ascii=False, indent=2, default=str))
    return rc


# ==================================================================================================
# --selftest · 反向用例 (★≥6 条·每条自证「它真在被读」★)
# ==================================================================================================
def build_sandbox(root: str, dst: str) -> str:
    """★沙盒 (★项目盘内★) · MECH 下用符号链接, service_port_check.py 用真文件 (★可改★)★"""
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    os.makedirs(os.path.join(dst, "MECH"), exist_ok=True)
    os.makedirs(os.path.join(dst, "state"), exist_ok=True)
    for rel in (DECISION_REL, SPC_REL, P_JDEBUG, P_JUART, P_FRAME, P_3DFIT, P_REWORK, P_SYNC):
        src = os.path.join(root, rel)
        tgt = os.path.join(dst, rel)
        if not os.path.isfile(src):
            continue
        if os.path.lexists(tgt):
            os.unlink(tgt)
        if rel == SPC_REL:
            shutil.copyfile(src, tgt)
        else:
            os.symlink(src, tgt)
    gc = os.path.join(root, "state", "gate_check.py")
    tgt = os.path.join(dst, "state", "gate_check.py")
    if os.path.isfile(gc) and not os.path.lexists(tgt):
        os.symlink(gc, tgt)
    for rel in list(SOURCE_TABLE_MD5) + [BOARD_REL]:
        src = os.path.join(root, rel)
        tgt = os.path.join(dst, rel)
        os.makedirs(os.path.dirname(tgt), exist_ok=True)
        if os.path.isfile(src) and not os.path.lexists(tgt):
            os.symlink(src, tgt)
    return dst


def write_decision(dst: str, mutate=None):
    """★每次都从【真树的原始决策记录】重新起一份 (★不然上一条反向用例的破坏会泄到下一条★)★"""
    doc = json.loads(read_text(os.path.join(ROOT, DECISION_REL)))
    if mutate:
        mutate(doc)
    p = os.path.join(dst, DECISION_REL)
    if os.path.lexists(p):
        os.unlink(p)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    return doc


def selftest(root: str) -> int:
    fails = []
    sbx = build_sandbox(root, os.path.join(root, SANDBOX_REL, "selftest_root"))

    def say(s):
        print(s)

    # —— RT-1: 改坏 spec ⇒ T1 红 ——
    write_decision(sbx, lambda d: d.update(spec="board-seat-caliber-decision/v2"))
    doc, _ = load_decision(sbx)
    ok1, _l = check_t1(doc)
    if ok1:
        fails.append("RT-1 (改坏 spec): T1 没抓到")
    else:
        say("✅ RT-1: 改坏 spec ⇒ T1 判红 ✔")

    # —— RT-2: 删一条 question ⇒ T1 红 ——
    write_decision(sbx, lambda d: d["questions"].pop(3))
    doc, _ = load_decision(sbx)
    ok2, _l = check_t1(doc)
    if ok2:
        fails.append("RT-2 (删 question): T1 没抓到")
    else:
        say("✅ RT-2: 删掉一条 question ⇒ T1 判红 ✔")

    # —— RT-3: selected 填一个不在 options 里的值 ⇒ T1 红 ——
    def _bad_sel(d):
        for q in d["questions"]:
            if q["key"] == K_OI3:
                q["selected"] = "C4_rot180"
    write_decision(sbx, _bad_sel)
    doc, _ = load_decision(sbx)
    ok3, _l = check_t1(doc)
    if ok3:
        fails.append("RT-3 (越界 selected): T1 没抓到")
    else:
        say("✅ RT-3: selected 填了不在选项集合里的值 ⇒ T1 判红 ✔")

    # —— RT-4: OI-12 / OI-14 只填一个 ⇒ T4 红 ——
    # ★★2026-12-01 09:2x (main): ★**夹具修 (★只改夹具·判据一字未动★)** ★★
    #   原写法 = 「把 OI-12 填成 PATH_A」⇒ ★**隐含假设【真实决策记录里 OI-14 是空的】** ★
    #   ⇒ ★**2026-12-01 老板拍板后真实记录里 OI-14 也已填 ⇒ 这条反向用例变成【两个都填】⇒ T4 抓不到 ⇒ 用例红 (rc=2)★**
    #   ⇒ ★**这是【夹具状态依赖】, 不是判据坏了** (T4 的 `bool(s12) != bool(s14)` 判据本身逐字未动★)
    #   ⇒ 修法 = ★**用例自己显式把 OI-14 清空** ⇒ 用例与真实记录的状态解耦 (★任何时刻都测同一条判据★)
    def _one_of_pair(d):
        for q in d["questions"]:
            if q["key"] == K_OI12:
                q["selected"] = PATH_A
            if q["key"] == K_OI14:
                q["selected"] = ""          # ★★夹具: 显式清空 ⇒ 保证【只填一个】★★
    write_decision(sbx, _one_of_pair)
    doc, _ = load_decision(sbx)
    ok4, _l, bad4 = check_t4(doc)
    if ok4:
        fails.append("RT-4 (只填一个): T4 没抓到")
    else:
        say("✅ RT-4: OI-12 与 OI-14 只填一个 ⇒ T4 判红 (%s) ✔" % bad4[0][:70])

    # —— RT-5: 改坏阈值来源 (沙盒里换 service_port_check.py 的常量) ⇒ 余量读数必须跟着变 ——
    spc_path = os.path.join(sbx, SPC_REL)
    txt = read_text(spc_path)
    patched = txt.replace('"fdm_part": 0.30', '"fdm_part": 0.45')
    if patched == txt:
        fails.append("RT-5 (改阈值来源): 沙盒里没能改到 TOL 常量 (★源文件形态变了★)")
    else:
        with open(spc_path, "w", encoding="utf-8") as f:
            f.write(patched)
        st_new = compute_state(load_spc(sbx), load_geom(sbx)[0],
                               {K_OI12: PATH_A, K_OI5: "4.8100", K_OI2: "contains_juart", K_OI1: "4.0700"}, PATH_A)
        st_old = compute_state(load_spc(root), load_geom(root)[0],
                               {K_OI12: PATH_A, K_OI5: "4.8100", K_OI2: "contains_juart", K_OI1: "4.0700"}, PATH_A)
        if abs(st_new["tgt_clr_x_debug"] - st_old["tgt_clr_x_debug"]) < 1e-9:
            fails.append("RT-5 (改阈值来源): 余量读数没跟着变 ⇒ 阈值是写死的")
        else:
            say("✅ RT-5: 沙盒里把 TOL['fdm_part'] 0.30 → 0.45 ⇒ 目标清空区 X %.4f → %.4f (读数跟着变 ✔)"
                % (st_old["tgt_clr_x_debug"], st_new["tgt_clr_x_debug"]))
        with open(spc_path, "w", encoding="utf-8") as f:
            f.write(txt)

    # —— RT-6: 全填上且自洽 ⇒ 判【全拍】而不是红 ——
    def _all_ok(d):
        pick = {
            K_OI1: "4.0700", K_OI2: "contains_juart", K_OI3: "C1_rot270",
            K_OI5: "4.8100", K_OI11: "lock_2.5400", K_OI12: PATH_A,
            K_OI13: "path_A_accept_zero_margin", K_OI14: "correct_4.0700_new_page_only",
        }
        for q in d["questions"]:
            v = pick.get(q["key"])
            if v:
                q["selected"] = v
                q["selected_by"] = "selftest"
                q["decided_at"] = "2026-11-30T00:00:00+08:00"
    write_decision(sbx, _all_ok)
    doc, _ = load_decision(sbx)
    t1_ok, _ = check_t1(doc)
    t2_ok, t2_lines, pending, decided = check_t2(doc)
    t4_ok, _l, _b = check_t4(doc)
    sel3 = {q["key"]: q["selected"] for q in doc["questions"]}
    st = compute_state(load_spc(sbx), load_geom(sbx)[0], sel3, PATH_A)
    if pending:
        fails.append("RT-6 (全填自洽): 仍有待拍 %d 条" % len(pending))
    elif st.get("conflicts"):
        fails.append("RT-6 (全填自洽): 出现几何冲突 %s" % st["conflicts"])
    elif not (t1_ok and t4_ok):
        fails.append("RT-6 (全填自洽): T1/T4 判红")
    else:
        say("✅ RT-6: 8 条全填且自洽 ⇒ 判【全拍 (8/8)】而不是红 ✔ (清空区中心 %.4f · 总宽增量 %+.4f · 返工 %s/%s)"
            % (st.get("clear_center_x", float("nan")), st.get("dbg_total_width_delta", float("nan")),
               st.get("rework_debug"), st.get("rework_juart")))

    # —— RT-7: 耦合矛盾 (OI-12 走 B 但 OI-14 仍要订正) ⇒ T4 红 ——
    def _cr1(d):
        pick = {K_OI12: PATH_B, K_OI14: "correct_4.0700_new_page_only"}
        for q in d["questions"]:
            if q["key"] in pick:
                q["selected"] = pick[q["key"]]
    write_decision(sbx, _cr1)
    doc, _ = load_decision(sbx)
    ok7, _l, bad7 = check_t4(doc)
    if ok7:
        fails.append("RT-7 (CR-1 矛盾): T4 没抓到")
    else:
        say("✅ RT-7: OI-12 走 B 但 OI-14 仍订正 ⇒ T4 判红 (CR-1) ✔")

    # —— RT-8: 几何冲突 (落点 C2 + 开口 Y 不放大) ⇒ T3 抓到 ——
    def _c2(d):
        pick = {K_OI12: PATH_A, K_OI13: "path_A_accept_zero_margin",
                K_OI11: "lock_2.5400", K_OI3: "C2_rot90"}
        for q in d["questions"]:
            if q["key"] in pick:
                q["selected"] = pick[q["key"]]
    write_decision(sbx, _c2)
    doc, _ = load_decision(sbx)
    sel4 = {q["key"]: q["selected"] for q in doc["questions"]}
    st = compute_state(load_spc(sbx), load_geom(sbx)[0], sel4, PATH_A)
    if not st.get("conflicts"):
        fails.append("RT-8 (C2 几何冲突): T3 没抓到")
    else:
        say("✅ RT-8: 落点 C2 + 罩开口 Y 不放大 ⇒ T3 抓到几何冲突 ✔")

    # —— RT-9: 决策记录 JSON 坏 ⇒ fail-closed 判红 ——
    p = os.path.join(sbx, DECISION_REL)
    if os.path.lexists(p):
        os.unlink(p)
    with open(p, "w", encoding="utf-8") as f:
        f.write("{ this is not json ")
    doc, err = load_decision(sbx)
    ok9, _l = check_t1(doc)
    if ok9 or not err:
        fails.append("RT-9 (JSON 坏): 没 fail-closed")
    else:
        say("✅ RT-9: 决策记录 JSON 坏 ⇒ fail-closed 判红 ✔")

    # —— RT-10: 源页漂移 (沙盒里把源页的标签改掉) ⇒ 几何源 fail-closed ——
    write_decision(sbx, lambda d: None)
    pristine_frame = read_text(os.path.join(root, P_FRAME))
    frame = os.path.join(sbx, P_FRAME)
    real_frame = os.path.realpath(frame)
    if os.path.islink(frame):
        os.unlink(frame)
        shutil.copyfile(real_frame, frame)
    ftxt = pristine_frame.replace("检修口 · 必须清空区", "检修口 · 必须清空X")
    with open(frame, "w", encoding="utf-8") as f:
        f.write(ftxt)
    _g, gerr = load_geom(sbx)
    if not gerr:
        fails.append("RT-10 (源页漂移): 几何源没 fail-closed")
    else:
        say("✅ RT-10: 源页标签漂移 ⇒ 几何源 fail-closed 判红 ✔")

    # —— RT-11: 源页数值漂移 (改一个几何数) ⇒ 交叉校验必须红 ——
    write_decision(sbx, lambda d: None)
    ftxt = pristine_frame.replace("17.620..20.160", "17.620..20.999")
    with open(frame, "w", encoding="utf-8") as f:
        f.write(ftxt)
    _g2, gerr2 = load_geom(sbx)
    xok2, xlines2 = cross_check(load_spc(sbx), _g2) if not gerr2 else (False, [])
    if xok2 or not xlines2:
        fails.append("RT-11 (源页数值漂移): 交叉校验没抓到")
    else:
        reds = [l for l in xlines2 if l.startswith("★")]
        say("✅ RT-11: 源页数值漂移 ⇒ 交叉校验判红 (%s) ✔" % (reds[0] if reds else xlines2[0])[:80])

    # —— RT-12/13/14: T5 的【挂链状态由登记册登记】三个分支 (★2026-12-04 04:4x main★)——
    #   ★**为什么要有这三条**: T5 原写死「零挂链 ⇒ 链上命中必须 0 次」⇒ main 一旦把它挂进链, 本闸自己红
    #   ⇒ 改成【状态由登记册登记】⇒ 但★**判据换了就得被审**★ ⇒ 三条分别测: 前提不成立 ⇒ 红 / 前提成立且已挂 ⇒ 绿 / 未登记 ⇒ fail-closed
    def _sandbox_hook_fixture(status, with_name):
        """★在沙盒里构造【挂链状态登记册】+【gate_check 副本】⇒ T5 三个分支各自可测
           ★★注意: 沙盒里的 state/gate_check.py 是【符号链接】⇒ 必须先 unlink 再写·★绝不许穿过符号链接写回真文件★★"""
        lp = os.path.join(sbx, HOOK_LEDGER_REL)
        os.makedirs(os.path.dirname(lp), exist_ok=True)
        if os.path.lexists(lp):
            os.unlink(lp)
        led = json.loads(read_text(os.path.join(root, HOOK_LEDGER_REL)))
        reg = led.setdefault("hook_status_registry", {})
        if status is None:
            reg.pop(GATE_REL, None)
        else:
            reg[GATE_REL] = {"hook_status": status, "by": "selftest",
                              "note": "★selftest 夹具·★", "flip_rule": "★selftest 夹具·★"}
        with open(lp, "w", encoding="utf-8") as f:
            json.dump(led, f, ensure_ascii=False, indent=1)
        gp = os.path.join(sbx, "state", "gate_check.py")
        if os.path.lexists(gp):
            os.unlink(gp)                      # ★★先 unlink 符号链接·★否则会写穿到真文件★★
        gtxt = read_text(os.path.join(root, "state", "gate_check.py")) or ""
        if with_name:
            gtxt = gtxt + "\n# %s\n" % GATE_NAME
        os.makedirs(os.path.dirname(gp), exist_ok=True)
        with open(gp, "w", encoding="utf-8") as f:
            f.write(gtxt)

    _sandbox_hook_fixture(HOOK_PENDING, True)
    ok12, l12 = check_t5(sbx, os.path.join(sbx, SANDBOX_REL))
    if ok12:
        fails.append("RT-12 (零挂链被破): T5 没抓到")
    else:
        say("✅ RT-12: 登记册写「待 main 挂链」+ 链上已有本闸 ⇒ T5 判红 (%s) ✔" % l12[0][:76])

    _sandbox_hook_fixture(HOOK_HOOKED, True)
    ok13, l13 = check_t5(sbx, os.path.join(sbx, SANDBOX_REL))
    if not ok13:
        fails.append("RT-13 (已挂链): T5 误判红 (%s)" % (l13[0][:70] if l13 else ""))
    else:
        say("✅ RT-13: 登记册写「已挂链」+ 链上确实有本闸 ⇒ T5 判绿 (★挂了不红·★) ✔")

    _sandbox_hook_fixture(None, True)
    ok14, l14 = check_t5(sbx, os.path.join(sbx, SANDBOX_REL))
    if ok14:
        fails.append("RT-14 (未登记): T5 没 fail-closed")
    else:
        say("✅ RT-14: 登记册里没有本闸 ⇒ T5 fail-closed 判红 (%s) ✔" % l14[0][:76])

    print("=" * 100)
    if fails:
        print("[反向用例] ❌ 不一致 (⇒ rc=2):")
        for f in fails:
            print("   ❌ %s" % f)
    else:
        print("[反向用例] ✅ 一致 —— 14 条反向用例全抓到 (★RT-1..RT-14★)")
    print("=" * 100)
    return 0 if not fails else 2


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", "--self-test", dest="selftest", action="store_true",
                    help="反向用例 (★末行 ALL TESTS PASS★)")
    ap.add_argument("--json", action="store_true", help="机器可读读数")
    ap.add_argument("--root", default=ROOT, help="对着别的根跑 (★沙盒/自测用★)")
    args = ap.parse_args()
    if args.selftest:
        rc = selftest(args.root)
        if rc == 0:
            print("ALL TESTS PASS")
        return rc
    return run(args.root, as_json=args.json)


if __name__ == "__main__":
    sys.exit(main())
