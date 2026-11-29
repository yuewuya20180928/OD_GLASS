#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MECH/check_optionc_c1_widen_feasibility.py
=================================================================================================
ISS-423 · 「板那一趟」方案 C1 (板加宽 x 方向 +10..20mm 或加高) 的【结构侧可行域机器判决闸】
                (mech-lead · 结构总工 · 带散热 · 2026-11-29)
=================================================================================================
★**本闸只回答一个问题**: ★
    ★**老板 2026-11-29 22:5x 新登记的 optionC 待拍项里的 C1 (板加宽/加高), 在【结构侧】到底成不成立?
      如果成立, 加宽窗口在哪几档? 如果不成立, 是哪条判据先断的?** ★

★**结论是【两层】的** (★因为「画哪块板」(甲/乙) 是老板还没答的【上位问题】★):
    ★**上位轴** = 甲 (台架板 160×100) / 乙 (产品内板 60×30) ★
    ★**下位轴** = 加宽档 (X × Y) × 板厚四档 × 层数三档 ★

--------------------------------------------------------------------------------
★【判据来源 (★阈值零漂移 · 零自造★)】★
  ★本闸**不重抄任何阈值** ⇒ ★只读 import 三个既有脚本, 直接取它们的常量与实现: ★
    ① `MECH/board_frame_feasibility.py`   ⇒ BASE/TOL/CRIT + `chains()` / `holes_fit()` /
                                            `p5_clearance()` / `board_weight_g()` / `evaluate()`
                                            (★H 链 / 盖板内腔 / V 链 / L 链 / 套 A 孔位 / P-5 净空★)
    ② `MECH/service_port_check.py`         ⇒ 经由 ① 只读 import ⇒ BASE/TOL/CRIT 唯一出处
    ③ `MECH/check_board_frame_candidate_compat_gate.py` ⇒ `read_board()` (板面实测: Edge.Cuts /
                                            铜层数 / 板厚 / 全板占位并集 / J_SOM 承载区 bbox)
                                            + `_fit_frame()` (★承载区外溢 / 占位外溢 判据★)
  ★本闸【新增】的判据只有 1 条 (★出处同样不是自造★):
    ★**板重判据** = 板重 ≤ `service_port_check.BASE['mass_total_lo']` (整机质量预算下限 48.90 g)
      ⇒ 出处: ①的 BASE 同一个常量 ⇒ 零自造 ★

--------------------------------------------------------------------------------
★【候选集 (★派生档 · 【不改权威表】★)】★
  ★候选帧的权威表 = `HW/PCB/BOARD_FRAME_CALIBER.md` §2 `cal:FRAMES` ⇒ ★**本闸一个字节都不动它** ★
  ★**本闸在沙盒里派生加宽档** (★main 2026-11-29 23:4x 裁决 Q1: 派生档, 不改权威表★):
    甲族 (基档 `B160x100` 160.00×100.00): X = 160/170/180/190 × Y = 100/105/110
    乙族 (基档 `F30A`     60.00×30.00):  X = 60 /70 /80 /90  × Y = 30 /35 /40
    每档同时带 板厚四档 {0.80,1.00,1.22,1.60} × 层数三档 {4,6,8}
  ★⇒ 2 族 × 12 几何档 × 12 (层×厚) = ★**288 档** ★

--------------------------------------------------------------------------------
★【本闸的 6 条 T 判据】★
  T1 加宽档候选集自守 ..... 闸内候选集 逐条 == 真相页 `cal:WIDEN_TIERS` 块 (★少一档/多一档/改一档 即红★)
  T2 逐档结构判据 ........ 288 档每档出数 (盖板内腔 / V 链 / L 链 / H 链 / 板重 / 套A孔位 /
                            P-5 净空 / 承载区外溢 / 占位并集外溢) + 红绿 + 断点
  T3 库缺失 fail-closed ... 判据来源库任一文件不可达 ⇒ ★判红并点名「【环境问题】不是【判据问题】」★
  T4 两层结论自守 ........ 真相页 `cal:CONCLUSION` 块每一格 == T2 实算读数 (★编出来的数 ⇒ 判红★)
  T5 层数口径订正 ........ 板面实测铜层数 (8) == STACKUP.md == demo_mainboard_params.json;
                            且 `LAYOUT_FIX_SPEC.md` 的「层数 4 → 6」必须被【点名登记】为冲突口径
  T6 零写板自证 .......... 板 md5/size/mtime 前后逐字相同 且 == 基线; 三张真源表 md5 不变

--------------------------------------------------------------------------------
★【退出码语义 (★裸跑 rc 的含义 · 交卷页必须写清★)】★
  rc = 0  ⇒ C1 在【某一口径】上存在【全口径通过】的加宽档 (★今天不是这个★)
  rc = 1  ⇒ ★**C1 在结构侧【不成立】** ★ (★今天是这个★ ⇒ 这是【现状判决】, 不是闸坏了★)
  rc = 2  ⇒ ★**闸自检有红 (T1/T3/T5/T6 有红) ⇒ 闸本身不可信 ⇒ 读数不许采信** ★
  rc = 0 (--selftest) ⇒ 6 条反向用例全过 (末行逐字 `ALL TESTS PASS`)

--------------------------------------------------------------------------------
★【边界 (★硬★)】★
  ★零写板 (板三证前后逐字相同) · 零落表 (网表/脚表/BOM 三 md5 不变) · ★**零改既有闸/既有页正文**★
  ★**零挂链** (★本闸写死不进 `state/gate_check.py`★) · 零外发 · 不代拍 · 不自签 `state/issue_log.yaml`
  ★沙盒只落项目盘 (`tmp/iss423/` + `logs/iss423/`) ⇒ 零系统 `/tmp` 写入
  ★本闸自身【零新增绝对库路径占用】⇒ 全部路径由 `--root` / `--lib-root` 决定

用法:
  python3 MECH/check_optionc_c1_widen_feasibility.py                 # 裸跑 (出表 0~表 5)
  python3 MECH/check_optionc_c1_widen_feasibility.py --json          # 机器可读
  python3 MECH/check_optionc_c1_widen_feasibility.py --dump-blocks   # 打印真相页机器块 (cal:WIDEN_TIERS / cal:CONCLUSION)
  python3 MECH/check_optionc_c1_widen_feasibility.py --selftest      # 6 条反向用例 ⇒ 末行 ALL TESTS PASS
  python3 MECH/check_optionc_c1_widen_feasibility.py --root DIR      # 沙盒根 (只读判据, 零写板)
  python3 MECH/check_optionc_c1_widen_feasibility.py --root DIR --lib-root DIR  # 库根与树根分离 (T3 反向用例用)
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

# ==================================================================================================
# ★常量 / 路径★
# ==================================================================================================
HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)

PAGE_REL = "MECH/BOARD_ONEPASS_OPTIONC_C1_WIDEN_FEASIBILITY.md"
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
GATE_CHECK_REL = "state/gate_check.py"
SANDBOX_REL = "tmp/iss423"
LOG_REL = "logs/iss423"

# ★**基线三证 (★派活书逐字给定 · 收工前逐字比对★)** ★
BASELINE_BOARD = {
    "md5": "611b869e13518c3c023fb178f91a0075",
    "size": 4940213,
    "mtime": "2026-11-06 07:07:17.362193413",
}
# ★**三张真源表 (网表 / 脚表 / BOM) 基线 md5** ★
BASELINE_TABLES = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

# ★**判据来源库 (★T3 fail-closed 的对象★)** ★
LIB_FILES = [
    ("MECH/service_port_check.py", "阈值唯一出处 (BASE / TOL / CRIT)"),
    ("MECH/board_frame_feasibility.py", "判据实现 (chains / holes_fit / p5 / board_weight_g / evaluate)"),
    ("MECH/check_board_frame_candidate_compat_gate.py", "承载区外溢判据 (read_board / _fit_frame)"),
    ("HW/PCB/demo_mainboard.kicad_pcb", "板面实测 (Edge.Cuts / 铜层 / 板厚 / 全板占位 / J_SOM 承载区)"),
    ("HW/PCB/BOARD_FRAME_CALIBER.md", "帧真源 (§2 cal:FRAMES)"),
    ("HW/PCB/STACKUP.md", "层数真源 (从板文件反读)"),
    ("HW/PCB/LAYOUT_FIX_SPEC.md", "方案 C 原文 (C1 / C2 / C3 / C4)"),
    ("HW/PCB/demo_mainboard_params.json", "板段参数 (板尺寸 / 层数 / 板厚)"),
    (PAGE_REL, "本单真相页 (T1 候选集对拍 + T4 结论表对拍)"),
]

# ★**派生候选集 (★main Q1 裁决: 派生档, 不改权威表★)** ★
FAMILIES = [
    {
        "axis": "A", "axis_cn": "甲",
        "fid": "A_B160x100", "base_fid": "B160x100",
        "name": "甲族 · 台架板族 (基档 B160x100 160.00×100.00)",
        "x": [160.00, 170.00, 180.00, 190.00],
        "y": [100.00, 105.00, 110.00],
        "pinset_applicable": False,
        "native_layers": 8, "native_thk": 1.60,
        "why": ("★C1 原文 (HW/PCB/LAYOUT_FIX_SPEC.md §方案C) = 「板加宽 (x 方向 +10..20mm) 或加高」★"
                " ⇒ 甲族以现役台架板 160×100 为基档, X 取 +0/+10/+20/+30 四档 (main 指定), "
                "Y 取 +0/+5/+10 三档 (『或加高』) ⇒ 12 几何档"),
    },
    {
        "axis": "B", "axis_cn": "乙",
        "fid": "B_F30A", "base_fid": "F30A",
        "name": "乙族 · 产品内板族 (基档 F30A 60.00×30.00)",
        "x": [60.00, 70.00, 80.00, 90.00],
        "y": [30.00, 35.00, 40.00],
        "pinset_applicable": True,
        "native_layers": 6, "native_thk": 1.00,
        "why": ("★甲乙两轴同规则派生 (上位轴只换基档, 步长不变) ⇒ 乙族以产品内板 60×30 为基档, "
                "X 取 +0/+10/+20/+30 四档, Y 取 +0/+5/+10 三档 ⇒ 12 几何档"),
    },
]
THICKNESS_TIERS = [0.80, 1.00, 1.22, 1.60]
LAYER_TIERS = [4, 6, 8]

# ★**判红顺序 (★binding 字段用, 顺序即「先断哪条」★)** ★
BIND_ORDER = ["盖板内腔", "H链", "V链", "L链", "套A孔位", "P-5净空", "板重"]

# ★**C2 层数冲突口径的登记串 (★T5 要点名★)** ★
LAYER_CONFLICT_TEXT = "层数 4 → 6"
LAYER_CONFLICT_ALT = "层数 4 -> 6"


class GateError(Exception):
    """可读错误 —— 绝不抛裸 Traceback。"""


# ==================================================================================================
# ★小工具★
# ==================================================================================================
def md5_file(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(path: str) -> dict:
    try:
        st = os.stat(path)
    except OSError as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": True, "md5": md5_file(path), "size": st.st_size,
            "mtime_ns": st.st_mtime_ns, "mtime": st.st_mtime}


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def load_module(path: str, name: str):
    """只读 import 一个脚本 (★绝不写回它★)。"""
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise GateError("模块加载失败 (不是合法 python 文件?): %s" % path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tier_id(axis: str, x: float, y: float) -> str:
    return "%s_%gx%g" % (axis, x, y)


# ==================================================================================================
# ★T3 · 判据来源库可达性 (★fail-closed★)★
# ==================================================================================================
def check_lib_reachable(lib_root: str) -> dict:
    rows = []
    missing = []
    for rel, why in LIB_FILES:
        p = os.path.join(lib_root, rel)
        ok = os.path.isfile(p)
        if ok:
            try:
                with open(p, "rb") as fh:
                    fh.read(1)
            except OSError:
                ok = False
        rows.append({"rel": rel, "why": why, "ok": ok})
        if not ok:
            missing.append(rel)
    return {"lib_root": lib_root, "rows": rows, "missing": missing, "ok": not missing}


# ==================================================================================================
# ★判据装载 (★全部来自 lib_root ⇒ 沙盒可换库★)★
# ==================================================================================================
def load_criteria(lib_root: str) -> dict:
    bff_path = os.path.join(lib_root, "MECH", "board_frame_feasibility.py")
    cmp_path = os.path.join(lib_root, "MECH", "check_board_frame_candidate_compat_gate.py")
    board_path = os.path.join(lib_root, BOARD_REL)
    for p in (bff_path, cmp_path, board_path):
        if not os.path.isfile(p):
            raise GateError("判据来源库不可达 (环境问题, 不是判据问题): %s" % p)
    bff = load_module(bff_path, "bff_readonly_iss423")
    compat = load_module(cmp_path, "compat_readonly_iss423")
    try:
        board = compat.read_board(board_path)
    except Exception as exc:                       # noqa: BLE001 —— compat 的 GateError 也是异常
        raise GateError("板面实读失败 (环境问题): %s" % exc)
    params_path = os.path.join(lib_root, "HW", "PCB", "demo_mainboard_params.json")
    try:
        with open(params_path, "r", encoding="utf-8") as fh:
            params = json.load(fh)
    except Exception as exc:                       # noqa: BLE001
        raise GateError("demo_mainboard_params.json 读不出来 (环境问题): %s" % exc)
    return {
        "lib_root": lib_root,
        "bff": bff,
        "compat": compat,
        "BASE": dict(bff.BASE),
        "TOL": dict(bff.TOL),
        "CRIT": bff.CRIT,
        "board": board,
        "params": params,
        "stackup_text": read_text(os.path.join(lib_root, "HW", "PCB", "STACKUP.md")),
        "layout_text": read_text(os.path.join(lib_root, "HW", "PCB", "LAYOUT_FIX_SPEC.md")),
        "caliber_text": read_text(os.path.join(lib_root, "HW", "PCB", "BOARD_FRAME_CALIBER.md")),
    }


# ==================================================================================================
# ★T2 · 逐档结构判据 (★288 档★)★
# ==================================================================================================
def compute_rows(crit: dict) -> list:
    bff = crit["bff"]
    compat = crit["compat"]
    board = crit["board"]
    BASE = crit["BASE"]
    mass_lo = float(BASE["mass_total_lo"])
    rows = []
    for fam in FAMILIES:
        for x in fam["x"]:
            for y in fam["y"]:
                tid = tier_id(fam["axis"], x, y)
                frame = {
                    "fid": tid,
                    "name": "%s %gx%g" % (fam["name"], x, y),
                    "pcb_l": x, "pcb_w": y,
                    "native_layers": fam["native_layers"],
                    "native_thk": fam["native_thk"],
                    "pinset_applicable": fam["pinset_applicable"],
                }
                # ★**几何判据一律走既有实现 (★阈值零漂移★)** ★
                for layers in LAYER_TIERS:
                    for thk in THICKNESS_TIERS:
                        r = bff.evaluate(frame, layers, thk)
                        # ★**承载区 / 占位并集 外溢 (★走既有 _fit_frame★)** ★
                        fit_som = compat._fit_frame(x, y, board["som_union_bbox"])
                        fit_all = compat._fit_frame(x, y, board["pad_union_bbox"])

                        # ★**板重判据 (★新增 1 条 · 阈值取既有 BASE['mass_total_lo']★)** ★
                        weight_v = "GREEN" if r["weight_g"] <= mass_lo + 1e-9 else "RED"

                        # ★**V-A 腔体侧 (★判红原因一律取既有实现 evaluate() 的 red_reasons, 不自己重推★)** ★
                        bind_a = []
                        for s in r["red_reasons"]:
                            if "盖板内腔" in s:
                                tag = "盖板内腔"
                            elif "H 链" in s:
                                tag = "H链"
                            elif "V 链" in s:
                                tag = "V链"
                            elif "L 链" in s:
                                tag = "L链"
                            elif "孔位不成立" in s:
                                tag = "套A孔位"
                            elif "P-5" in s:
                                tag = "P-5净空"
                            else:
                                tag = s
                            if tag not in bind_a:
                                bind_a.append(tag)
                        if weight_v == "RED":
                            bind_a.append("板重")
                        bind_a = [t for t in BIND_ORDER if t in bind_a]
                        va = "GREEN" if not bind_a else "RED"

                        # ★**V-B 装载侧 (★现役板占位 / J_SOM 承载区 原位外溢★)** ★
                        bind_b = []
                        if not fit_all["as_is"]:
                            bind_b.append("占位并集外溢")
                        if not fit_som["as_is"]:
                            bind_b.append("承载区外溢")
                        vb = "GREEN" if not bind_b else "RED"

                        rows.append({
                            "row_id": "%s|%d|%.2f" % (tid, layers, thk),
                            "axis": fam["axis"], "axis_cn": fam["axis_cn"],
                            "tier": tid, "x": x, "y": y,
                            "layers": layers, "thk": thk,
                            "native": bool(r["native"]),
                            "cavity": round(r["cavity"], 4),
                            "cavity_margin": round(r["cavity_margin"], 4),
                            "h_need": round(r["h_need"], 4),
                            "h_margin": round(r["h_margin"], 4),
                            "v_need": round(r["v_need"], 4),
                            "v_margin": round(r["v_margin"], 4),
                            "v_worst": round(r["v_worst"], 4),
                            "l_need": round(r["l_need"], 4),
                            "l_margin": round(r["l_margin"], 4),
                            "holes_fit": (None if not fam["pinset_applicable"] else bool(r["holes"]["all_fit"])),
                            "p2_gap": (None if not fam["pinset_applicable"] else round(r["p5"]["p2_gap"], 4)),
                            "s2_gap": (None if not fam["pinset_applicable"] else round(r["p5"]["s2_gap"], 4)),
                            "weight_g": round(r["weight_g"], 4),
                            "weight_v": weight_v,
                            "mass_lo": mass_lo,
                            "carrier_ovx": fit_som["overflow_x"],
                            "carrier_ovy": fit_som["overflow_y"],
                            "carrier_as_is": bool(fit_som["as_is"]),
                            "carrier_env": bool(fit_som["envelope"]),
                            "carrier_delta_w": fit_som["delta_w"],
                            "carrier_delta_h": fit_som["delta_h"],
                            "pad_ovx": fit_all["overflow_x"],
                            "pad_ovy": fit_all["overflow_y"],
                            "pad_as_is": bool(fit_all["as_is"]),
                            "pad_delta_w": fit_all["delta_w"],
                            "pad_delta_h": fit_all["delta_h"],
                            "open_end_margin_x": round(r["open_end_margin_x"], 4),
                            "open_at_board_end": bool(r["open_at_board_end"]),
                            "va": va, "vb": vb,
                            "bind_a": "|".join(bind_a),
                            "bind_b": "|".join(bind_b),
                        })
    return rows


# ==================================================================================================
# ★真相页机器块解析 (★T1 / T4★)★
# ==================================================================================================
_BLOCK_RE = re.compile(r"```json\s+cal:([A-Za-z0-9_]+)\s*\n(.*?)\n```", re.S)


def read_page_blocks(page_path: str) -> dict:
    if not os.path.isfile(page_path):
        raise GateError("真相页不存在: %s" % page_path)
    text = read_text(page_path)
    blocks = {}
    for name, body in _BLOCK_RE.findall(text):
        try:
            blocks[name] = json.loads(body)
        except Exception as exc:                   # noqa: BLE001
            raise GateError("真相页机器块 cal:%s 解析失败: %s" % (name, exc))
    return blocks


def gate_tier_block() -> dict:
    """闸内自带的候选集块 (★T1 的左半边★)。"""
    return {
        "schema": "iss423.widen_tiers.v1",
        "families": [
            {
                "axis": f["axis"], "axis_cn": f["axis_cn"], "base_fid": f["base_fid"],
                "x": list(f["x"]), "y": list(f["y"]),
                "pinset_applicable": bool(f["pinset_applicable"]),
                "native_layers": int(f["native_layers"]), "native_thk": float(f["native_thk"]),
            }
            for f in FAMILIES
        ],
        "thickness_tiers": list(THICKNESS_TIERS),
        "layer_tiers": list(LAYER_TIERS),
    }


def check_t1(page_blocks: dict) -> dict:
    """T1 · 加宽档候选集自守 (★闸内候选集 逐条 == 真相页 cal:WIDEN_TIERS★)。"""
    errs = []
    if "WIDEN_TIERS" not in page_blocks:
        return {"ok": False, "errs": ["真相页缺机器块 cal:WIDEN_TIERS (★候选集没有绑定对象⇒不可信★)"]}
    page = page_blocks["WIDEN_TIERS"]
    mine = gate_tier_block()
    if page.get("schema") != mine["schema"]:
        errs.append("schema 不一致: 真相页 %r vs 闸内 %r" % (page.get("schema"), mine["schema"]))
    pf = page.get("families") or []
    mf = mine["families"]
    if len(pf) != len(mf):
        errs.append("族数不一致: 真相页 %d vs 闸内 %d" % (len(pf), len(mf)))
    for i, m in enumerate(mf):
        if i >= len(pf):
            errs.append("真相页缺族 %s" % m["axis"])
            continue
        p = pf[i]
        for k in ("axis", "axis_cn", "base_fid"):
            if p.get(k) != m[k]:
                errs.append("族 %s 的 %s 不一致: 真相页 %r vs 闸内 %r" % (m["axis"], k, p.get(k), m[k]))
        for k in ("x", "y"):
            pv = [float(v) for v in (p.get(k) or [])]
            mv = [float(v) for v in m[k]]
            if pv != mv:
                errs.append("族 %s 的 %s 档位不一致: 真相页 %s vs 闸内 %s" % (m["axis"], k, pv, mv))
        if bool(p.get("pinset_applicable")) != bool(m["pinset_applicable"]):
            errs.append("族 %s 的 pinset_applicable 不一致" % m["axis"])
        if int(p.get("native_layers", -1)) != int(m["native_layers"]):
            errs.append("族 %s 的 native_layers 不一致" % m["axis"])
        if abs(float(p.get("native_thk", -1)) - float(m["native_thk"])) > 1e-9:
            errs.append("族 %s 的 native_thk 不一致" % m["axis"])
    pt = [float(v) for v in (page.get("thickness_tiers") or [])]
    if pt != [float(v) for v in THICKNESS_TIERS]:
        errs.append("板厚档不一致: 真相页 %s vs 闸内 %s" % (pt, THICKNESS_TIERS))
    pl = [int(v) for v in (page.get("layer_tiers") or [])]
    if pl != list(LAYER_TIERS):
        errs.append("层数档不一致: 真相页 %s vs 闸内 %s" % (pl, LAYER_TIERS))
    return {"ok": not errs, "errs": errs}


# ==================================================================================================
# ★T4 · 两层结论自守 (★真相页 cal:CONCLUSION 每格 == T2 实算读数★)★
# ==================================================================================================
_ROW_FIELDS = [
    "axis", "tier", "x", "y", "layers", "thk",
    "va", "vb",
    "cavity", "v_margin", "v_worst", "l_margin", "h_margin",
    "weight_g", "weight_v",
    "carrier_ovx", "carrier_ovy", "pad_ovx", "pad_ovy",
    "bind_a", "bind_b",
]


def _cmp_field(name, want, got) -> bool:
    if name in ("x", "y", "thk", "cavity", "v_margin", "v_worst", "l_margin", "h_margin",
                "weight_g", "carrier_ovx", "carrier_ovy", "pad_ovx", "pad_ovy"):
        try:
            return abs(float(want) - float(got)) <= 1e-4
        except (TypeError, ValueError):
            return False
    if name in ("layers",):
        return int(want) == int(got)
    return str(want) == str(got)


def check_t4(page_blocks: dict, rows: list) -> dict:
    errs = []
    if "CONCLUSION" not in page_blocks:
        return {"ok": False, "errs": ["真相页缺机器块 cal:CONCLUSION (★两层结论没有绑定对象⇒不可信★)"],
                "n_declared": 0, "n_rows": len(rows)}
    blk = page_blocks["CONCLUSION"]
    if blk.get("schema") != "iss423.conclusion.v1":
        errs.append("cal:CONCLUSION schema 不一致: %r" % blk.get("schema"))
    declared = blk.get("rows") or []
    by_id = {r["row_id"]: r for r in rows}
    seen = set()
    for rec in declared:
        if not isinstance(rec, list) or len(rec) != len(_ROW_FIELDS):
            errs.append("cal:CONCLUSION 有行字段数不是 %d: %r" % (len(_ROW_FIELDS), rec))
            continue
        d = dict(zip(_ROW_FIELDS, rec))
        rid = "%s|%.2f" % (d["tier"], float(d["thk"]))
        rid = "%s|%d|%.2f" % (d["tier"], int(d["layers"]), float(d["thk"]))
        if rid in seen:
            errs.append("cal:CONCLUSION 有重复行: %s" % rid)
            continue
        seen.add(rid)
        row = by_id.get(rid)
        if row is None:
            errs.append("cal:CONCLUSION 有闸内不存在的行: %s" % rid)
            continue
        for f in _ROW_FIELDS:
            if f in ("axis", "tier"):
                continue
            got = row.get(f)
            want = d.get(f)
            if got is None:
                got = ""
            if not _cmp_field(f, want, got):
                errs.append("cal:CONCLUSION %s 的 %s = %r, 但 T2 实算 = %r" % (rid, f, want, got))
    missing = sorted(set(by_id) - seen)
    for rid in missing[:20]:
        errs.append("T2 实算有行但 cal:CONCLUSION 没登记: %s" % rid)
    if len(missing) > 20:
        errs.append("... 另有 %d 行未登记" % (len(missing) - 20))
    # 窗口声明自守
    win = blk.get("windows") or {}
    for axis in ("A", "B"):
        if axis not in win:
            errs.append("cal:CONCLUSION 缺 windows[%s]" % axis)
            continue
        calc = sorted({r["tier"] for r in rows if r["axis"] == axis and r["va"] == "GREEN"})
        decl = sorted(set(win[axis]))
        if calc != decl:
            errs.append("windows[%s] 与 T2 实算不一致: 声明 %s vs 实算 %s" % (axis, decl, calc))
    return {"ok": not errs, "errs": errs[:40], "n_err": len(errs),
            "n_declared": len(declared), "n_rows": len(rows)}


# ==================================================================================================
# ★T5 · 层数口径订正 (★板面实测 8 铜层 ★)★
# ==================================================================================================
def check_t5(crit: dict) -> dict:
    errs = []
    board_layers = int(crit["board"]["copper_layer_count"])
    params_board = (crit["params"] or {}).get("board") or {}
    params_layers = params_board.get("layers")
    stackup = crit["stackup_text"]
    layout = crit["layout_text"]
    conflict_found = (LAYER_CONFLICT_TEXT in layout) or (LAYER_CONFLICT_ALT in layout)
    stackup_ok = bool(re.search(r"\|\s*★?\*?\*?层数\*\*?\s*\|[^|]*?8\s*铜层", stackup)) or ("8 铜层" in stackup)
    if board_layers != 8:
        errs.append("板面实测铜层数 = %d (≠8) ⇒ 层数口径不在板文件真源上" % board_layers)
    if params_layers is None or int(params_layers) != 8:
        errs.append("demo_mainboard_params.json board.layers = %r (≠8)" % (params_layers,))
    if not stackup_ok:
        errs.append("HW/PCB/STACKUP.md 里没读到「8 铜层」(★该文件由 state/read_board_stackup.py 从板文件反读★)")
    if not conflict_found:
        errs.append("LAYOUT_FIX_SPEC.md 里找不到 C2 的「%s」口径 ⇒ 冲突口径没被登记 (★本闸必须点名它★)"
                    % LAYER_CONFLICT_TEXT)
    return {
        "ok": not errs, "errs": errs,
        "board_layers": board_layers,
        "params_layers": params_layers,
        "stackup_says_8": stackup_ok,
        "conflict_text": LAYER_CONFLICT_TEXT,
        "conflict_found": conflict_found,
        "adopted_caliber": "板面实测 8 铜层 (F.Cu + In1..In6.Cu + B.Cu; 内层 6 层)",
    }


# ==================================================================================================
# ★T6 · 零写板自证★
# ==================================================================================================
def check_t6(root: str, before: dict, after: dict) -> dict:
    errs = []
    b = before.get("board", {})
    a = after.get("board", {})
    if not b.get("ok") or not a.get("ok"):
        errs.append("板文件读不出来 (环境问题)")
    else:
        if b["md5"] != a["md5"]:
            errs.append("★板 md5 变了: %s → %s (★零写板破★)" % (b["md5"], a["md5"]))
        if b["size"] != a["size"]:
            errs.append("★板 size 变了: %d → %d" % (b["size"], a["size"]))
        if b["mtime_ns"] != a["mtime_ns"]:
            errs.append("★板 mtime 变了: %s → %s" % (b["mtime"], a["mtime"]))
        if b["md5"] != BASELINE_BOARD["md5"]:
            errs.append("★板 md5 ≠ 基线 %s (实测 %s)" % (BASELINE_BOARD["md5"], b["md5"]))
        if b["size"] != BASELINE_BOARD["size"]:
            errs.append("★板 size ≠ 基线 %d (实测 %d)" % (BASELINE_BOARD["size"], b["size"]))
    tables = {}
    for rel, want in BASELINE_TABLES.items():
        p = os.path.join(root, rel)
        got = md5_file(p) if os.path.isfile(p) else "MISSING"
        tables[rel] = got
        if got != want:
            errs.append("★真源表 %s md5 ≠ 基线 (%s vs %s)" % (rel, got, want))
    return {"ok": not errs, "errs": errs, "tables": tables}


# ==================================================================================================
# ★判决聚合★
# ==================================================================================================
def summarize(rows: list) -> dict:
    per_axis = {}
    for fam in FAMILIES:
        ax = fam["axis"]
        sub = [r for r in rows if r["axis"] == ax]
        va_tiers = sorted({r["tier"] for r in sub if r["va"] == "GREEN"})
        both_tiers = sorted({r["tier"] for r in sub if r["va"] == "GREEN" and r["vb"] == "GREEN"})
        per_axis[ax] = {
            "axis_cn": fam["axis_cn"],
            "n_rows": len(sub),
            "va_tiers": va_tiers,
            "vb_tiers": sorted({r["tier"] for r in sub if r["vb"] == "GREEN"}),
            "both_tiers": both_tiers,
            "va_green_rows": sum(1 for r in sub if r["va"] == "GREEN"),
            "vb_green_rows": sum(1 for r in sub if r["vb"] == "GREEN"),
            "n_va_green": sum(1 for r in sub if r["va"] == "GREEN"),
        }
    established = any(per_axis[a]["both_tiers"] for a in per_axis)
    return {"per_axis": per_axis, "established": established,
            "axis_with_va_window": [a for a in sorted(per_axis) if per_axis[a]["va_tiers"]]}


def windows_detail(rows: list, axis: str) -> dict:
    """某个轴上 V-A 全绿的档 → 明细 (每档哪些板厚/层数组合绿)。"""
    out = {}
    for r in rows:
        if r["axis"] != axis or r["va"] != "GREEN":
            continue
        out.setdefault(r["tier"], []).append("%d层/%.2fmm" % (r["layers"], r["thk"]))
    return out


# ==================================================================================================
# ★打印★
# ==================================================================================================
def _hr(ch="=", n=110):
    print(ch * n)


def print_table0(crit: dict) -> None:
    _hr()
    print("【表 0】判据出处表 (★阈值零自造: 只读 import 既有闸脚本⇒零漂移★)")
    _hr()
    for k, v in sorted(crit["bff"].SOURCES.items()):
        print("  %-16s = %s" % (k, v))
    print("  %-16s = MECH/check_board_frame_candidate_compat_gate.py read_board()/_fit_frame() (承载区外溢/占位外溢)" % "carrier_overflow")
    print("  %-16s = MECH/service_port_check.py BASE['mass_total_lo'] = %.2f g (★板重判据: 板重不得重过整机质量预算下限★)" % ("weight_crit", float(crit["BASE"]["mass_total_lo"])))
    print("  %-16s = 派生档 (★main 2026-11-29 23:4x 裁决 Q1: 派生档, 不改 HW/PCB/BOARD_FRAME_CALIBER.md★)" % "widen_tiers")
    print("  ★CRIT = %.2f (2 × TOL['fdm_part']) · cavity_req = %.2f · cav_v = %.2f · cav_l = %.2f"
          % (crit["CRIT"], crit["BASE"]["cavity_req"], crit["BASE"]["cav_v"], crit["BASE"]["cav_l"]))
    print()


def print_table_tiers(crit: dict, rows: list, axis: str) -> None:
    fam = [f for f in FAMILIES if f["axis"] == axis][0]
    _hr()
    print("【表 %s】%s —— 12 几何档 × 板厚四档 × 层数三档 = 144 档 (★机器可判★)"
          % ("1" if axis == "A" else "2", fam["name"]))
    _hr()
    print("  档位集合: X = %s × Y = %s   (★派生档, 未进权威表★)"
          % ("/".join("%g" % v for v in fam["x"]), "/".join("%g" % v for v in fam["y"])))
    print("  %-14s%3s%6s%5s | %7s%8s | %8s%8s%8s | %8s%8s | %8s%7s | %7s%7s | %5s %-4s | %s"
          % ("档", "层", "板厚", "原生", "内腔", "内腔余", "V需求", "V余", "V最坏",
             "L需求", "L余", "板重g", "重判", "承载外溢", "占位外溢", "V-A", "V-B", "断点(V-A/V-B)"))
    print("  " + "-" * 108)
    sub = [r for r in rows if r["axis"] == axis]
    for r in sub:
        holes = "N/A" if r["holes_fit"] is None else ("成立" if r["holes_fit"] else "不成立")
        print("  %-14s%3d%6.2f%5s | %7.2f%+8.2f | %8.2f%+8.2f%+8.2f | %8.2f%+8.2f | %8.3f%7s | %7.2f%7.2f | %7.2f%7.2f | %5s %-4s | %s / %s"
              % (r["tier"], r["layers"], r["thk"], "★" if r["native"] else " ",
                 r["cavity"], r["cavity_margin"], r["v_need"], r["v_margin"], r["v_worst"],
                 r["l_need"], r["l_margin"], r["weight_g"], r["weight_v"],
                 r["carrier_ovx"], r["carrier_ovy"], r["pad_ovx"], r["pad_ovy"],
                 r["va"], r["vb"],
                 (r["bind_a"] or "—"), (r["bind_b"] or "—")))
    print("  " + "-" * 108)
    print("  ★内腔 = 盖板内腔 (需 ≥%.2f) · V 链 = pcb_w + 走线槽 vs 根部净高 (余/最坏 需 ≥%.2f) · L 链 = 电芯+板长+弯折余 vs 内腔长 (需 ≥%.2f)"
          % (crit["BASE"]["cavity_req"], crit["CRIT"], crit["CRIT"]))
    print("  ★承载外溢 / 占位外溢 = J_SOM 承载区 / 全板占位并集 【原位外溢 mm】 (★0 = 原位装得下★)")
    print("  ★套 A 孔位: 甲族 = 口径不适用 (★套 A 是 F30A 帧的坐标★) · 乙族 = %s"
          % ("成立" if (sub and sub[0]["holes_fit"]) else "—"))
    print()


def print_table3(rows: list, summ: dict) -> None:
    _hr()
    print("【表 3】两层结论 (★上位轴 × 下位轴★) —— C1 在结构侧成不成立")
    _hr()
    print("  %-4s%-6s%-10s%-10s | %-28s | %-28s | %s"
          % ("轴", "中文", "V-A 绿档", "V-B 绿档", "V-A 腔体侧窗口 (档 → 层/厚组合)", "V-B 装载侧窗口", "一句话"))
    for axis in sorted(summ["per_axis"]):
        pa = summ["per_axis"][axis]
        det = windows_detail(rows, axis)
        va_txt = " / ".join("%s(%s)" % (k, ",".join(v)) for k, v in sorted(det.items())) or "★无★"
        vb_txt = (" / ".join(pa["vb_tiers"]) or "★无★")
        if pa["both_tiers"]:
            one = "★C1 在本轴【成立】: %s 全口径绿★" % ",".join(pa["both_tiers"])
        elif pa["va_tiers"]:
            one = "C1 在本轴【腔体侧成立、装载侧不成立】⇒ 需另一轴/另一形态"
        else:
            one = "★C1 在本轴【零窗口】(加宽只会更红)★"
        print("  %-4s%-6s%-10s%-10s | %-28s | %-28s | %s"
              % (axis, pa["axis_cn"], str(len(pa["va_tiers"])), str(len(pa["vb_tiers"])),
                 va_txt[:28], vb_txt[:28], one))
    print()


def print_table4(rows: list, crit: dict) -> None:
    _hr()
    print("【表 4】「越加越红」机器验证 (★甲/乙 两族各扫一遍 X 与 Y★)")
    _hr()
    for fam in FAMILIES:
        ax = fam["axis"]
        y0 = fam["y"][0]
        x0 = fam["x"][0]
        print("  ★%s (%s)★" % (fam["name"], fam["base_fid"]))
        print("    ── 固定 Y=%g, 只加宽 X (★L 链随 X 线性变差; V 链不随 X 变★) ──" % y0)
        print("    %-8s %-9s %-9s %-9s %-9s %-9s" % ("X", "L需求", "L余", "V余", "内腔(t=1.00)", "板重g(t=1.60)"))
        for x in fam["x"]:
            r = [q for q in rows if q["axis"] == ax and q["x"] == x and q["y"] == y0
                 and q["layers"] == fam["native_layers"] and q["thk"] == 1.00][0]
            r16 = [q for q in rows if q["axis"] == ax and q["x"] == x and q["y"] == y0
                   and q["layers"] == fam["native_layers"] and q["thk"] == 1.60][0]
            print("    %-8g %-9.2f %+-9.2f %+-9.2f %-9.2f %-9.3f"
                  % (x, r["l_need"], r["l_margin"], r["v_margin"], r["cavity"], r16["weight_g"]))
        print("    ── 固定 X=%g, 只加高 Y (★V 链随 Y 线性变差; L 链不随 Y 变★) ──" % x0)
        print("    %-8s %-9s %-9s %-9s %-9s %-9s" % ("Y", "V需求", "V余", "V最坏", "L余", "承载区外溢Y"))
        for y in fam["y"]:
            r = [q for q in rows if q["axis"] == ax and q["x"] == x0 and q["y"] == y
                 and q["layers"] == fam["native_layers"] and q["thk"] == 1.00][0]
            print("    %-8g %-9.2f %+-9.2f %+-9.2f %+-9.2f %-9.2f"
                  % (y, r["v_need"], r["v_margin"], r["v_worst"], r["l_margin"], r["carrier_ovy"]))
        print()
    print("  ★读法: L 余 = %.2f − pcb_l (每 +1mm X 多欠 1.00mm) · V 余 = %.2f − pcb_w (每 +1mm Y 多欠 1.00mm)"
          % (crit["BASE"]["cav_l"] - crit["BASE"]["cell_l"] - crit["BASE"]["conn_margin"],
             crit["BASE"]["cav_v"] - crit["BASE"]["duct_v"]))
    print("  ★⇒ 【板越大 ⇒ V 链/L 链需求越大 ⇒ 越红】★ —— 这就是「加宽」在结构侧的机制性天花板。")
    print()


def print_table5(t_res: dict, rows: list, summ: dict, crit: dict) -> None:
    _hr()
    print("【表 5】闸自检 (T1~T6) + 判决 + 转绿条件")
    _hr()
    for key, label in (("T1", "加宽档候选集自守 (闸内 ↔ 真相页 cal:WIDEN_TIERS)"),
                       ("T3", "库缺失 fail-closed (判据来源库可达)"),
                       ("T4", "两层结论自守 (真相页 cal:CONCLUSION ↔ T2 实算)"),
                       ("T5", "层数口径订正 (板面实测 8 铜层)"),
                       ("T6", "零写板自证 (板三证 + 三张真源表)")):
        r = t_res.get(key, {})
        print("  %-4s %-52s %s" % (key, label, "✅ PASS" if r.get("ok") else "❌ RED"))
        for e in (r.get("errs") or [])[:8]:
            print("        · %s" % e)
    print()
    print("  ★T2 (逐档结构判据) = 本闸【数据层】: 共 %d 档, 每档 5 类判据全部出数 (盖板内腔 / V 链 / L 链 / 板重 / 承载区外溢)"
          % len(rows))
    print("  ★判决: C1 在结构侧 = %s"
          % ("★成立 (存在全口径通过的加宽档)★" if summ["established"] else "★不成立 (今天没有任何一轴存在全口径通过的加宽档)★"))
    for axis in sorted(summ["per_axis"]):
        pa = summ["per_axis"][axis]
        print("    · 轴 %s (%s): V-A 腔体侧绿档 %s · V-B 装载侧绿档 %s"
              % (axis, pa["axis_cn"], pa["va_tiers"] or "无", pa["vb_tiers"] or "无"))
    print("  ★转绿条件 (★要同时满足, 缺一不转绿★):")
    print("    ① 上位轴答「乙 (产品内板)」 · ② 承载区/占位并集外溢判据按【产品板 ≠ 现役板重画】豁免")
    print("    ③ 档位落在唯一窗口 (乙族 70×30, 板厚 ≤1.00) —— ★这三条里有两条不是我能拍的★")
    print("  ★本页/本闸【不代拍】: 上位轴 (甲/乙) 由老板拍; 豁免口径由 main 拍。")
    _hr()


# ==================================================================================================
# ★真相页机器块 dump (★给真相页作者用★)★
# ==================================================================================================
def dump_blocks(rows: list) -> str:
    tier_blk = gate_tier_block()
    out_rows = []
    for r in rows:
        out_rows.append([
            r["axis"], r["tier"], r["x"], r["y"], r["layers"], r["thk"],
            r["va"], r["vb"],
            r["cavity"], r["v_margin"], r["v_worst"], r["l_margin"], r["h_margin"],
            r["weight_g"], r["weight_v"],
            r["carrier_ovx"], r["carrier_ovy"], r["pad_ovx"], r["pad_ovy"],
            r["bind_a"], r["bind_b"],
        ])
    summ = summarize(rows)
    concl = {
        "schema": "iss423.conclusion.v1",
        "rows": out_rows,
        "windows": {a: summ["per_axis"][a]["va_tiers"] for a in ("A", "B")},
    }
    s = []
    s.append("```json cal:WIDEN_TIERS")
    s.append(json.dumps(tier_blk, ensure_ascii=False, indent=2, sort_keys=False))
    s.append("```")
    s.append("")
    s.append("```json cal:CONCLUSION")
    s.append(json.dumps(concl, ensure_ascii=False, indent=1, sort_keys=False))
    s.append("```")
    return "\n".join(s)


# ==================================================================================================
# ★反向用例 (--selftest) —— 6 条, 一条不许删★
# ==================================================================================================
SBX_FILES = [
    ("MECH/service_port_check.py", "copy"),
    ("MECH/board_frame_feasibility.py", "copy"),
    ("MECH/check_board_frame_candidate_compat_gate.py", "copy"),
    ("HW/PCB/demo_mainboard.kicad_pcb", "copy"),
    ("HW/PCB/BOARD_FRAME_CALIBER.md", "copy"),
    ("HW/PCB/STACKUP.md", "copy"),
    ("HW/PCB/LAYOUT_FIX_SPEC.md", "copy"),
    ("HW/PCB/demo_mainboard_params.json", "copy"),
    (PAGE_REL, "copy"),
    ("HW/netlist_v1.csv", "copy"),
    ("HW/netlist_v1_pins.csv", "copy"),
    ("HW/BOM_v1.csv", "copy"),
]


def make_sandbox(root: str, case: str) -> str:
    """建一个沙盒根 (★只落项目盘 tmp/iss423/★) —— 复制判据来源库 + 真相页 + 板文件。"""
    sbx = os.path.join(root, SANDBOX_REL, case)
    if os.path.isdir(sbx):
        shutil.rmtree(sbx)
    for rel, _mode in SBX_FILES:
        src = os.path.join(root, rel)
        dst = os.path.join(sbx, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    return sbx


def run_gate(gate_path: str, args: list) -> tuple:
    cmd = [sys.executable, gate_path] + args
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout + ("\n[stderr]\n" + p.stderr if p.stderr.strip() else "")


def selftest(root: str) -> int:
    errs = []
    print("=" * 110)
    print("[反向用例] ISS-423 check_optionc_c1_widen_feasibility.py")
    print("  ★目标: 证明本闸【真的在读判据 / 真的在读候选集 / 真的 fail-closed / 真的没写板】★")
    print("=" * 110)

    def ok(cond, msg):
        if cond:
            print("  [OK ] %s" % msg)
        else:
            print("  [NG ] %s" % msg)
            errs.append(msg)
        return bool(cond)

    gate_path = os.path.join(HERE, "check_optionc_c1_widen_feasibility.py")
    sandbox_root = os.path.join(root, SANDBOX_REL)

    # ── 基线: 沙盒基线必须与真仓同判 (★证明沙盒可信★) ─────────────────────────
    sbx_base = make_sandbox(root, "selftest_base")
    rc0, out0 = run_gate(gate_path, ["--root", sbx_base])
    ok(rc0 == 1, "基线沙盒 rc=1 (★C1 不成立 = 现状判决, 不是闸坏★) (实测 rc=%d)" % rc0)
    ok("ALL TESTS PASS" not in out0, "基线沙盒输出里没有 ALL TESTS PASS (★--selftest 才是★)")

    # ── (a) 阈值改松 ⇒ T2 该档必须从红变绿 ────────────────────────────────────
    print("\n>>> (a) 把沙盒里 service_port_check.py 的 BASE['cav_l'] 130→200 ⇒ "
          "乙族 80×30 档的 L 链必须从红变绿 (★证明 T2 真的在读判据阈值★)")
    sbx_a = make_sandbox(root, "selftest_a")
    spc = os.path.join(sbx_a, "MECH", "service_port_check.py")
    txt = read_text(spc)
    old = '"cav_l":     130.00'
    ok(bool(re.search(r'"cav_l":\s*130\.00', txt)),
       "(a)0 沙盒里找得到 BASE['cav_l'] = 130.00 这一行")
    txt2 = re.sub(r'("cav_l":\s*)130\.00', r'\g<1>200.00', txt, count=1)
    ok(txt2 != txt, "(a)0b 沙盒里的 cav_l 阈值确实被改松了 (★改的是沙盒副本★)")
    with open(spc, "w", encoding="utf-8") as fh:
        fh.write(txt2)
    rc_a, out_a = run_gate(gate_path, ["--root", sbx_a])

    def row_verdict(out, tier, layers, thk):
        for ln in out.splitlines():
            if ln.strip().startswith(tier + " ") and (" %d " % layers) in ln:
                pass
        return None

    def find_row(out, tier, layers, thk):
        """取表 1/表 2 里那一行的 V-A / V-B 两列 (★第 8 段 = 「V-A V-B」★)。"""
        pat = re.compile(r"^\s*%s\s+%d\s+%.2f\s" % (re.escape(tier), layers, thk), re.M)
        for ln in out.splitlines():
            if pat.match(ln):
                segs = ln.split("|")
                # [0]档 [1]内腔 [2]V [3]L [4]板重 [5]承载外溢 [6]占位外溢 [7]V-A/V-B [8][9]断点
                if len(segs) >= 10:
                    va_vb = segs[7].split()
                    if len(va_vb) >= 2:
                        return va_vb[0], va_vb[1], ln
        return None, None, None

    base_va, base_vb, _ = find_row(out0, "B_80x30", 6, 1.00)
    mut_va, mut_vb, _ = find_row(out_a, "B_80x30", 6, 1.00)
    ok(base_va is not None and mut_va is not None,
       "(a)1 基线与改松后都读得到 B_80x30 / 6 层 / 1.00mm 那一行")
    if base_va and mut_va:
        ok(base_va == "RED",
           "(a)2 基线: 该档 V-A = RED (L 链判红)")
        ok(mut_va == "GREEN",
           "(a)3 改松后: 该档 V-A = GREEN (★L 链余 从判红变判绿 ⇒ 证明 T2 真在读阈值★)")
    else:
        errs.append("(a)3 读不到行")

    # ── (b) 候选集删掉一档 ⇒ T1 判红 ─────────────────────────────────────────
    print("\n>>> (b) 把闸的沙盒副本里甲族 X 档删掉 180 ⇒ T1 必须判红 "
          "(★证明 T1 与真相页/候选集是真绑定★)")
    sbx_b = make_sandbox(root, "selftest_b")
    gate_copy_b = os.path.join(sandbox_root, "selftest_b_gate.py")
    gtxt = read_text(gate_path)
    oldb = '"x": [160.00, 170.00, 180.00, 190.00],'
    ok(oldb in gtxt, "(b)0 闸源码里找得到甲族 X 档列表")
    gtxt2 = gtxt.replace(oldb, '"x": [160.00, 170.00, 190.00],', 1)
    with open(gate_copy_b, "w", encoding="utf-8") as fh:
        fh.write(gtxt2)
    rc_b, out_b = run_gate(gate_copy_b, ["--root", sbx_b])
    ok("T1" in out_b and "RED" in out_b, "(b)1 输出里出现 T1 RED")
    ok("档位不一致" in out_b, "(b)2 T1 判红原因点名「档位不一致」(★不是别的红★)")
    ok(rc_b == 2, "(b)3 rc=2 (★闸自检有红 ⇒ 闸不可信★) (实测 rc=%d)" % rc_b)

    # ── (c) 库路径指到不存在的目录 ⇒ T3 判红 ─────────────────────────────────
    print("\n>>> (c) 把判据来源库根指到一个不存在的目录 ⇒ T3 必须判红 "
          "(★证明 fail-closed 真的 fail-closed, 且点名是环境问题★)")
    sbx_c = make_sandbox(root, "selftest_c")
    rc_c, out_c = run_gate(gate_path, ["--root", sbx_c, "--lib-root",
                                       os.path.join(sandbox_root, "__NO_SUCH_LIB_ISS423__")])
    ok("T3" in out_c and "RED" in out_c, "(c)1 输出里出现 T3 RED")
    ok("环境问题" in out_c and "不是" in out_c and "判据问题" in out_c,
       "(c)2 T3 判红原因点名「环境问题不是判据问题」")
    ok(rc_c == 2, "(c)3 rc=2 (★闸不可信 ⇒ 读数不许采信★) (实测 rc=%d)" % rc_c)

    # ── (d) T4 结论表一格数字改错 ⇒ T4 判红 ──────────────────────────────────
    print("\n>>> (d) 把沙盒里真相页 cal:CONCLUSION 的一格数字改错 ⇒ T4 必须判红 "
          "(★证明结论不是编出来的★)")
    sbx_d = make_sandbox(root, "selftest_d")
    page_d = os.path.join(sbx_d, PAGE_REL)
    ptxt = read_text(page_d)
    mb = list(re.finditer(r"```json\s+cal:CONCLUSION\s*\n(.*?)\n```", ptxt, re.S))
    ok(len(mb) == 1, "(d)0 真相页里找得到唯一一块 cal:CONCLUSION")
    if mb:
        body = mb[0].group(1)
        try:
            cblk = json.loads(body)
        except Exception as exc:                   # noqa: BLE001
            cblk = None
            ok(False, "(d)0b cal:CONCLUSION 解析失败: %s" % exc)
        if cblk and cblk.get("rows"):
            r0 = cblk["rows"][0]
            idx_cav = _ROW_FIELDS.index("cavity")
            oldnum = r0[idx_cav]
            r0[idx_cav] = round(float(oldnum) + 1.23, 4)
            cblk["rows"][0] = r0
            newbody = json.dumps(cblk, ensure_ascii=False, indent=1, sort_keys=False)
            ptxt2 = ptxt[:mb[0].start(1)] + newbody + ptxt[mb[0].end(1):]
            with open(page_d, "w", encoding="utf-8") as fh:
                fh.write(ptxt2)
            rc_d, out_d = run_gate(gate_path, ["--root", sbx_d])
            ok("T4" in out_d and "RED" in out_d, "(d)1 输出里出现 T4 RED")
            ok("T2 实算" in out_d, "(d)2 T4 判红原因点名「与 T2 实算不一致」(★结论表被改 ⇒ 抓到★)")
            ok(rc_d == 2, "(d)3 rc=2 (实测 rc=%d)" % rc_d)
        else:
            errs.append("(d)1 cal:CONCLUSION 里没有行")

    # ── (e) 层数口径改成 4→6 ⇒ T5 判红 ───────────────────────────────────────
    print("\n>>> (e) 把沙盒里层数口径 (STACKUP.md + demo_mainboard_params.json) 改成「4→6」⇒ "
          "T5 必须判红 (★证明层数口径这条订正是活的★)")
    sbx_e = make_sandbox(root, "selftest_e")
    stk = os.path.join(sbx_e, "HW", "PCB", "STACKUP.md")
    stxt = read_text(stk)
    ok("8 铜层" in stxt, "(e)0 STACKUP.md 里找得到「8 铜层」")
    with open(stk, "w", encoding="utf-8") as fh:
        fh.write(stxt.replace("8 铜层", "4 铜层", 1))
    par = os.path.join(sbx_e, "HW", "PCB", "demo_mainboard_params.json")
    pj = json.loads(read_text(par))
    pj["board"]["layers"] = 4
    with open(par, "w", encoding="utf-8") as fh:
        json.dump(pj, fh, ensure_ascii=False, indent=2)
    rc_e, out_e = run_gate(gate_path, ["--root", sbx_e])
    ok("T5" in out_e and "RED" in out_e, "(e)1 输出里出现 T5 RED")
    ok("层数" in out_e, "(e)2 T5 判红原因点名「层数」")
    ok(rc_e == 2, "(e)3 rc=2 (实测 rc=%d)" % rc_e)

    # ── (f) 板文件 md5 改掉 ⇒ T6 判红 (★只许在沙盒副本上做★) ────────────────
    print("\n>>> (f) 把沙盒里的板文件改掉 (★只改沙盒副本, 真板一个字节都不碰★) ⇒ T6 必须判红")
    sbx_f = make_sandbox(root, "selftest_f")
    brd = os.path.join(sbx_f, "HW", "PCB", "demo_mainboard.kicad_pcb")
    before = snapshot(brd)
    with open(brd, "a", encoding="utf-8") as fh:
        fh.write("\n")
    after = snapshot(brd)
    ok(before["md5"] != after["md5"], "(f)0 沙盒板副本 md5 确实变了 (%s → %s)" % (before["md5"], after["md5"]))
    real = snapshot(os.path.join(root, BOARD_REL))
    ok(real["md5"] == BASELINE_BOARD["md5"] and real["size"] == BASELINE_BOARD["size"],
       "(f)1 ★真板三证未变★ (md5 %s / size %d)" % (real["md5"], real["size"]))
    rc_f, out_f = run_gate(gate_path, ["--root", sbx_f])
    ok("T6" in out_f and "RED" in out_f, "(f)2 输出里出现 T6 RED")
    ok(rc_f == 2, "(f)3 rc=2 (实测 rc=%d)" % rc_f)

    # ── (g) 额外: 零挂链自证 (★本闸不许进 state/gate_check.py★) ─────────────
    print("\n>>> (g) 零挂链自证: state/gate_check.py 里不许出现本闸")
    gc = read_text(os.path.join(root, GATE_CHECK_REL))
    ok("check_optionc_c1_widen_feasibility" not in gc,
       "(g)1 state/gate_check.py 里 0 处引用本闸 (★grep -c = 0★)")

    print()
    print("=" * 110)
    if errs:
        print("[反向用例] ❌ 不一致 (⇒ rc=2):")
        for e in errs:
            print("   ❌ %s" % e)
        print("=" * 110)
        return 2
    print("[反向用例] ✅ 一致 —— (a) 阈值改松 ⇒ T2 红→绿 · (b) 候选集删档 ⇒ T1 红 · "
          "(c) 库路径失效 ⇒ T3 红 · (d) 结论表改数 ⇒ T4 红 · (e) 层数口径改 ⇒ T5 红 · "
          "(f) 板 md5 改 ⇒ T6 红 · (g) 零挂链自证过")
    print("[反向用例] ★⇒ 没有任何一条是「改了输入还照样绿」的假闸★")
    print("=" * 110)
    print("ALL TESTS PASS")
    return 0


# ==================================================================================================
# ★主流程★
# ==================================================================================================
def snapshot_board_and_tables(root: str) -> dict:
    out = {"board": snapshot(os.path.join(root, BOARD_REL))}
    out["tables"] = {rel: (md5_file(os.path.join(root, rel))
                           if os.path.isfile(os.path.join(root, rel)) else "MISSING")
                     for rel in BASELINE_TABLES}
    return out


def run(root: str, lib_root: str, as_json: bool, dump: bool, write_logs: bool) -> int:
    before = snapshot_board_and_tables(root)
    lib = check_lib_reachable(lib_root)
    t_res = {"T1": {"ok": False, "errs": []}, "T3": lib, "T4": {"ok": False, "errs": []},
             "T5": {"ok": False, "errs": []}, "T6": {"ok": False, "errs": []}}
    if not lib["ok"]:
        t_res["T3"]["errs"] = ["判据来源库不可达: 缺 %d 个 ⇒ %s"
                               % (len(lib["missing"]), ", ".join(lib["missing"])),
                               "★这是【环境问题】(文件缺失 / 路径不可达), 不是【判据问题】(阈值本身没有错)★"]
        t_res["T6"] = check_t6(root, before, snapshot_board_and_tables(root))
        if as_json:
            print(json.dumps({"verdict": "UNTRUSTWORTHY", "t3": lib}, ensure_ascii=False, indent=2))
        else:
            _hr()
            print("BOARD-OPTIONC-C1-WIDEN FEASIBILITY — ISS-423 (MECH 侧) | mech-lead 2026-11-29")
            _hr()
            print("★❌ RED — T3 判红 ⇒ 判据来源库不可达 ⇒ 本闸【不可信】⇒ 读数不许采信★")
            print("  库根: %s" % lib_root)
            for r in lib["rows"]:
                print("    %-6s %-62s %s" % ("✅" if r["ok"] else "❌", r["rel"], r["why"]))
            for e in t_res["T3"]["errs"]:
                print("  · %s" % e)
            _hr()
        return 2

    crit = load_criteria(lib_root)
    rows = compute_rows(crit)
    summ = summarize(rows)

    if dump:
        # ★--dump-blocks 只出块, 不需要真相页已存在 (★真相页作者用★) ★
        print(dump_blocks(rows))
        return 0

    try:
        page_blocks = read_page_blocks(os.path.join(root, PAGE_REL))
    except GateError as exc:
        page_blocks = {}
        t_res["T1"]["errs"] = [str(exc)]
    t_res["T1"] = check_t1(page_blocks) if page_blocks else t_res["T1"]
    t_res["T4"] = check_t4(page_blocks, rows)
    t_res["T5"] = check_t5(crit)
    after = snapshot_board_and_tables(root)
    t_res["T6"] = check_t6(root, before, after)

    self_red = [k for k in ("T1", "T3", "T5", "T6") if not t_res[k].get("ok")]
    if not t_res["T4"].get("ok"):
        self_red.append("T4")
    verdict = "ESTABLISHED" if summ["established"] else "NOT_ESTABLISHED"
    rc = 2 if self_red else (0 if summ["established"] else 1)

    if as_json:
        print(json.dumps({
            "verdict": verdict, "rc": rc,
            "self_check_red": self_red,
            "t1": t_res["T1"], "t3": {"ok": t_res["T3"]["ok"]},
            "t4": t_res["T4"], "t5": t_res["T5"], "t6": t_res["T6"],
            "summary": summ, "rows": rows,
        }, ensure_ascii=False, indent=2, default=str))
        return rc

    _hr()
    print("BOARD-OPTIONC-C1-WIDEN FEASIBILITY — ISS-423 「板那一趟」方案 C1 结构侧可行域 | mech-lead 2026-11-29")
    _hr()
    b = crit["board"]
    print("★盘上板只读实读: Edge.Cuts %.2f × %.2f mm · 铜层 %d · 板厚 %s · %d 封装 · 形态 %s"
          % (b["edge_nominal"][0], b["edge_nominal"][1], b["copper_layer_count"],
             b["thickness"], b["footprint_count"], b["form"]))
    print("★J_SOM 承载区 (焊盘实体) bbox = (%.2f, %.2f)..(%.2f, %.2f) = %.2f × %.2f mm"
          % (b["som_union_bbox"][0], b["som_union_bbox"][1], b["som_union_bbox"][2], b["som_union_bbox"][3],
             b["som_union_bbox"][2] - b["som_union_bbox"][0], b["som_union_bbox"][3] - b["som_union_bbox"][1]))
    print("★全板占位并集 bbox = %.2f × %.2f mm · 判据来源 = 只读 import 既有闸 (阈值零漂移) · CRIT = %.2f"
          % (b["pad_union_bbox"][2] - b["pad_union_bbox"][0],
             b["pad_union_bbox"][3] - b["pad_union_bbox"][1], crit["CRIT"]))
    print("★层数口径: 板面实测 %d 铜层 (★唯一真源★) · STACKUP.md/params.json 必须一致 · "
          "LAYOUT_FIX_SPEC 的「%s」被登记为冲突口径 (★不采用★)"
          % (crit["board"]["copper_layer_count"], LAYER_CONFLICT_TEXT))
    print()
    print_table0(crit)
    print_table_tiers(crit, rows, "A")
    print_table_tiers(crit, rows, "B")
    print_table3(rows, summ)
    print_table4(rows, crit)
    print_table5(t_res, rows, summ, crit)

    if write_logs:
        logdir = os.path.join(root, LOG_REL)
        os.makedirs(logdir, exist_ok=True)
        with open(os.path.join(logdir, "widen_rows.json"), "w", encoding="utf-8") as fh:
            json.dump({"verdict": verdict, "summary": summ, "rows": rows},
                      fh, ensure_ascii=False, indent=1, default=str)
        with open(os.path.join(logdir, "widen_rows.csv"), "w", encoding="utf-8") as fh:
            fh.write(",".join(_ROW_FIELDS) + "\n")
            for r in rows:
                fh.write(",".join(str(r.get(f, "")) for f in _ROW_FIELDS) + "\n")
        with open(os.path.join(logdir, "gate_last_run.txt"), "w", encoding="utf-8") as fh:
            fh.write("ISS-423 check_optionc_c1_widen_feasibility.py\n")
            fh.write("verdict=%s rc=%d self_check_red=%s\n" % (verdict, rc, self_red))
            fh.write("t1=%s t3=%s t4=%s t5=%s t6=%s\n"
                     % (t_res["T1"]["ok"], t_res["T3"]["ok"], t_res["T4"]["ok"],
                        t_res["T5"]["ok"], t_res["T6"]["ok"]))
    return rc


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=REPO_ROOT, help="树根 (默认 = 仓根)")
    ap.add_argument("--lib-root", default=None, help="判据来源库根 (默认 = --root)")
    ap.add_argument("--json", dest="as_json", action="store_true", help="机器可读")
    ap.add_argument("--dump-blocks", dest="dump", action="store_true", help="打印真相页机器块")
    ap.add_argument("--selftest", "--self-test", dest="selftest", action="store_true",
                    help="反向用例 (6 条) ⇒ 末行 ALL TESTS PASS")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.root)
    lib_root = os.path.abspath(args.lib_root) if args.lib_root else root

    if args.selftest:
        return selftest(root)
    return run(root, lib_root, args.as_json, args.dump, write_logs=(root == REPO_ROOT))


if __name__ == "__main__":
    sys.exit(main())
