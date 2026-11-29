# -*- coding: utf-8 -*-
"""
=================================================================================================
ISS-426 · 「板那一趟」方案 C3 (SoM 下移 y 6 → 12) 的【结构侧代价 + 与 C1 的约束集合边界】
=================================================================================================
作者   : mech-lead (结构总工 · 带散热)
日期   : 2026-11-30
闸名   : check_optionc_c3_som_shift_struct_cost.py
被测对象: C3 = ★SoM 承载区整体下移 (Δy)★ —— 板框不变, 承载区在框内挪位

★**本闸是什么** ★
  纯查证 + 纯分析闸。**零写板** (官方板一个字节都不动) · **零落表** (网表/脚表/BOM md5 逐字不变)
  · **零挂链** (本闸【不许】进 state/gate_check.py ⇒ grep -c 必须 = 0) · **零外发**。
  T1~T7 七条判据 + `--selftest` 六条反向用例 (a)~(f) + (g) 零挂链自证。

★**判据来源 (★阈值零漂移 · 只读复用上一趟的闸★)** ★
  本闸【不重抄阈值】。它只读 import:
    ① MECH/check_optionc_c1_widen_feasibility.py  (★ISS-423 上一趟我自己建的闸 ★ 只读调用 ★)
       —— 用它的 load_criteria() / compute_rows() ⇒ C1 侧的判据读数与 C3 侧同源同口径
    ② MECH/board_frame_feasibility.py            (chains / holes_fit / p5 / board_weight_g / evaluate)
    ③ MECH/check_board_frame_candidate_compat_gate.py (read_board / _fit_frame)
    ④ MECH/service_port_check.py                  (BASE / TOL / CRIT 唯一出处)
  ⇒ **C3 的数与 C1 的数是同一把尺子量出来的** ⇒ §3 约束集合对拍表才有意义。

★**零写板自证 (T7)** ★
  板三证 md5/size/mtime + 三张真源表 (网表 / 脚表 / BOM) md5, 运行前后逐字比对。

★**rc 语义** ★
  rc=0 : --selftest 全过 (末行逐字 `ALL TESTS PASS`)
  rc=1 : 裸跑 = 【闸自检全绿 + 现状判决「C3 在结构侧不成立」】 ⇒ ★这是现状判决, 不是闸坏★
  rc=2 : 【闸自检有红】(T1~T7 任一红) ⇒ ★读数不可信, 不许采信★
  rc=3 : 判据来源库不可达 (fail-closed, T3) ⇒ ★环境问题不是判据问题★
"""

import argparse
import datetime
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

PAGE_REL = "MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md"
C1_PAGE_REL = "MECH/BOARD_ONEPASS_OPTIONC_C1_WIDEN_FEASIBILITY.md"
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
GATE_CHECK_REL = "state/gate_check.py"
SANDBOX_REL = "tmp/iss426"
LOG_REL = "logs/iss426"
C1_GATE_REL = "MECH/check_optionc_c1_widen_feasibility.py"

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
    (C1_GATE_REL, "★ISS-423 上一趟的闸 (★只读调用 · C1 侧读数同源★)"),
    ("MECH/board_frame_feasibility.py", "判据实现 (chains / holes_fit / p5 / board_weight_g / evaluate)"),
    ("MECH/service_port_check.py", "阈值唯一出处 (BASE / TOL / CRIT)"),
    ("MECH/check_board_frame_candidate_compat_gate.py", "承载区外溢判据 (read_board / _fit_frame)"),
    ("HW/PCB/demo_mainboard.kicad_pcb", "板面实测 (Edge.Cuts / 铜层 / 板厚 / J_SOM 承载区 / 邻近器件)"),
    ("HW/PCB/BOARD_FRAME_CALIBER.md", "帧真源 (§6 cal:FRAMES)"),
    ("HW/PCB/STACKUP.md", "层数真源 (从板文件反读)"),
    ("HW/PCB/LAYOUT_FIX_SPEC.md", "方案 C 原文 (C1 / C2 / C3 / C4 · 顶条带 3.56 / 9)"),
    ("HW/PCB/demo_mainboard_params.json", "板段参数 (板尺寸 / 层数 / 板厚)"),
    ("state/gen_pcb_netlist_board.py", "★SOM_AREA 承载区真源 (x,y,w,h)★"),
    (C1_PAGE_REL, "C1 真相页 (ISS-423 · 交叉引用)"),
    (PAGE_REL, "本单真相页 (T1 候选集 / T4 结论 / T5 对拍 / T6 顶条带)"),
]

# ★**C3 派生候选集 (★main 2026-11-30 00:2x 裁决 Q1: 派生档, 不改权威表★)** ★
# Δy 档 = 0 (基线) / 2 / 4 / 6 (规格页原文档) / 8 / 10 mm
DY_TIERS = [0.00, 2.00, 4.00, 6.00, 8.00, 10.00]
# ★**规格页原文那一对数 (★登记用 · 不许当结构侧净空用★)** ★
SPEC_DY = 6.00                 # LAYOUT_FIX_SPEC §方案C 「SoM 下移 (y 6 → 12)」
SPEC_TOPSTRIP_FROM = 3.56      # 「板顶条带从 3.56mm 加宽到 ~9mm」
SPEC_TOPSTRIP_TO = 9.00
SPEC_TOPSTRIP_FROM_TXT = "3.56"   # ★在规格页正文里搜的字符串形态★
SPEC_TOPSTRIP_TO_TXT = "~9"

AXES = [
    {
        "axis": "A", "axis_cn": "甲", "fid": "A_B160x100", "base_fid": "B160x100",
        "name": "甲族 · 台架板族 (基档 B160x100 160.00×100.00)",
        "frame_l": 160.00, "frame_w": 100.00,
        "native_layers": 8, "native_thk": 1.60,
        "pinset_applicable": False,
        "why": ("★C3 原文 = 「SoM 下移 (y 6 → 12)」⇒ 只动 Y ⇒ 甲族以现役台架板 160×100 为基档, "
                "Δy 取 0/2/4/6/8/10 六档 (main 指定) ⇒ 板框与层数【一字不变】★"),
    },
    {
        "axis": "B", "axis_cn": "乙", "fid": "B_F30A", "base_fid": "F30A",
        "name": "乙族 · 产品内板族 (基档 F30A 60.00×30.00)",
        "frame_l": 60.00, "frame_w": 30.00,
        "native_layers": 6, "native_thk": 1.00,
        "pinset_applicable": True,
        "why": ("★同规则派生 (上位轴只换基档, 步长不变) ⇒ 乙族以产品内板 60×30 为基档, "
                "Δy 取 0/2/4/6/8/10 六档 ⇒ 板框与层数【一字不变】★"),
    },
]
THICKNESS_TIERS = [0.80, 1.00, 1.22, 1.60]

# ★**判红顺序 (binding 字段用, 顺序即「先断哪条」★)** ★
BIND_ORDER = ["盖板内腔", "H链", "V链", "L链", "套A孔位", "P-5净空", "板重",
              "承载区外溢", "承载区框边净空", "承载区邻近器件净空"]

# ★**约束集合对拍表的约束清单 (★每条都要有机器探针★)** ★
CONSTRAINTS = [
    ("盖板内腔", "cavity"),
    ("H链", "h_chain"),
    ("V链", "v_chain"),
    ("L链", "l_chain"),
    ("套A孔位", "holes_fit"),
    ("P-5净空", "p5_clear"),
    ("承载区外溢", "carrier_overflow"),
    ("承载区框边净空", "carrier_edge_clear"),
    ("承载区邻近器件净空", "carrier_neighbor_gap"),
    ("板顶条带净空", "topstrip_clear"),
    ("板重", "weight"),
    ("配重偏移", "cog_offset"),
    ("开口末端承接", "open_end"),
]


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
    dt = datetime.datetime.fromtimestamp(st.st_mtime)
    mtime_str = dt.strftime("%Y-%m-%d %H:%M:%S") + ".%09d" % (st.st_mtime_ns % 1000000000)
    return {"ok": True, "md5": md5_file(path), "size": st.st_size,
            "mtime_ns": st.st_mtime_ns, "mtime": mtime_str}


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


def tier_id(axis: str, dy: float, thk: float) -> str:
    return "%s_dy%+.0f_t%.2f" % (axis, dy, thk)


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
    """★只读复用 ISS-423 那一趟的闸的 load_criteria() (★判据来源与读法零漂移★)★"""
    c1_path = os.path.join(lib_root, C1_GATE_REL)
    if not os.path.isfile(c1_path):
        raise GateError("ISS-423 闸不可达 (环境问题, 不是判据问题): %s" % c1_path)
    c1 = load_module(c1_path, "c1_readonly_iss426")
    crit = c1.load_criteria(lib_root)
    gen_text = read_text(os.path.join(lib_root, "state", "gen_pcb_netlist_board.py"))
    m = re.search(r"^SOM_AREA\s*=\s*\(([^)]*)\)", gen_text, re.M)
    if not m:
        raise GateError("state/gen_pcb_netlist_board.py 里读不到 SOM_AREA 真源 (环境问题)")
    nums = [float(v) for v in re.findall(r"[-+]?\d*\.?\d+", m.group(1))]
    if len(nums) != 4:
        raise GateError("SOM_AREA 不是 4 元组 (x,y,w,h): %r" % (nums,))
    crit["c1"] = c1
    crit["som_area"] = {"x": nums[0], "y": nums[1], "w": nums[2], "h": nums[3],
                        "raw": "SOM_AREA = (%g, %g, %g, %g)" % tuple(nums),
                        "src": "state/gen_pcb_netlist_board.py"}
    crit["gen_text"] = gen_text
    crit["layout_text"] = read_text(os.path.join(lib_root, "HW", "PCB", "LAYOUT_FIX_SPEC.md"))
    return crit


# ==================================================================================================
# ★板面邻近器件 (★承载区上下最近邻 · 机读·不靠人眼★)★
# ==================================================================================================
def build_neighbors(board: dict) -> dict:
    """把板面所有非 J_SOM 器件的焊盘 bbox 收成一张表 (★供「承载区邻近器件净空」判据用★)。"""
    out = []
    for fp in board["footprints"]:
        ref = fp.get("ref") or ""
        if not ref or ref.startswith("J_SOM"):
            continue
        pads = fp.get("pads_abs") or []
        if not pads:
            continue
        x0 = min(min(p[0], p[2]) for p in pads)
        x1 = max(max(p[0], p[2]) for p in pads)
        y0 = min(min(p[1], p[3]) for p in pads)
        y1 = max(max(p[1], p[3]) for p in pads)
        out.append({"ref": ref, "x0": x0, "x1": x1, "y0": y0, "y1": y1})
    out.sort(key=lambda r: (r["y0"], r["ref"]))
    return out


def build_carrier_bands(board: dict) -> list:
    """把 4 个 SoM 座 (J_SOM_P1..P4) 的【焊盘实体带】收出来 (★不当成一个大 bbox★)。"""
    out = []
    for fp in board["footprints"]:
        ref = fp.get("ref") or ""
        if not ref.startswith("J_SOM"):
            continue
        pads = fp.get("pads_abs") or []
        if not pads:
            continue
        out.append({
            "ref": ref,
            "x0": min(min(p[0], p[2]) for p in pads),
            "x1": max(max(p[0], p[2]) for p in pads),
            "y0": min(min(p[1], p[3]) for p in pads),
            "y1": max(max(p[1], p[3]) for p in pads),
        })
    out.sort(key=lambda b: (b["y0"], b["x0"], b["ref"]))
    return out


def neighbor_gaps(neighbors: list, bands: list, dy: float,
                  frame_l: float, frame_w: float) -> dict:
    """承载区每个座带【上下沿】与邻近器件的净空 (★机读最近邻·逐座带算·不是大 bbox★)。

    ★口径★
      对每个 SoM 座带 (板面实测焊盘实体, 随 Δy 平移):
        上沿净空 = min(同 X 带内、整块在该带上方的器件的 (带上沿 − 器件下沿)); 没有 ⇒ 板框顶边
        下沿净空 = min(同 X 带内、器件下沿 ≥ 该带下沿的 (器件上沿 − 带下沿));
                   ★器件若被座带【吞进去】, 该式自然变负 ⇒ 判红★
                   没有 ⇒ 板框底边
    """
    top = {"gap": None, "ref": None, "band": None}
    bot = {"gap": None, "ref": None, "band": None}
    for b in bands:
        by0 = b["y0"] + dy
        by1 = b["y1"] + dy
        above = [n for n in neighbors if not (n["x1"] < b["x0"] - 1e-9 or n["x0"] > b["x1"] + 1e-9)
                 and n["y1"] <= by0 + 1e-9]
        below = [n for n in neighbors if not (n["x1"] < b["x0"] - 1e-9 or n["x0"] > b["x1"] + 1e-9)
                 and n["y1"] > by0 + 1e-9]
        if above:
            n = max(above, key=lambda r: r["y1"])
            tgap, twho = by0 - n["y1"], n["ref"]
        else:
            tgap, twho = by0, "板框顶边"
        if below:
            n = min(below, key=lambda r: r["y0"])
            bgap, bwho = n["y0"] - by1, n["ref"]
        else:
            bgap, bwho = frame_w - by1, "板框底边"
        if top["gap"] is None or tgap < top["gap"]:
            top = {"gap": tgap, "ref": twho, "band": b["ref"]}
        if bot["gap"] is None or bgap < bot["gap"]:
            bot = {"gap": bgap, "ref": bwho, "band": b["ref"]}
    return {"top": top, "bottom": bot}


# ==================================================================================================
# ★T2 · 逐档结构判据 (★2 轴 × 6 Δy 档 × 4 板厚档 = 48 档★)★
# ==================================================================================================
def compute_rows(crit: dict) -> list:
    bff = crit["bff"]
    compat = crit["compat"]
    board = crit["board"]
    BASE = crit["BASE"]
    CRIT = crit["CRIT"]
    mass_lo = float(BASE["mass_total_lo"])
    som = board["som_union_bbox"]
    if som is None:
        raise GateError("板面读不到 J_SOM 承载区 (环境问题)")
    cx0, cy0, cx1, cy1 = som
    neighbors = build_neighbors(board)
    bands = build_carrier_bands(board)
    som_area = crit["som_area"]
    rows = []
    for ax in AXES:
        L = ax["frame_l"]
        W = ax["frame_w"]
        for dy in DY_TIERS:
            for thk in THICKNESS_TIERS:
                # ★**承载区在框内挪 Δy (★板框/层数/板厚一律不动★)** ★
                s_x0, s_y0, s_x1, s_y1 = cx0, cy0 + dy, cx1, cy1 + dy
                # ★**板框级判据 (★走既有 evaluate() · 阈值零漂移·一字不改★)** ★
                frame = {"fid": "%s_dy%+.0f" % (ax["fid"], dy),
                         "name": "%s Δy=%+.0f" % (ax["name"], dy),
                         "pcb_l": L, "pcb_w": W,
                         "native_layers": ax["native_layers"], "native_thk": ax["native_thk"],
                         "pinset_applicable": ax["pinset_applicable"]}
                r = bff.evaluate(frame, ax["native_layers"], thk)
                # ★**板框级判红原因 (★沿用 ISS-423 的归并口径★)** ★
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
                weight_g = r["weight_g"]
                if weight_g > mass_lo + 1e-9 and "板重" not in bind_a:
                    bind_a.append("板重")
                bind_a = [t for t in BIND_ORDER if t in bind_a]
                va = "GREEN" if not bind_a else "RED"

                # ★**增量判据 1 · 承载区外溢 (★走既有 _fit_frame·只把 bbox 平移★)** ★
                fit = compat._fit_frame(L, W, (s_x0, s_y0, s_x1, s_y1))
                bind_b = []
                if not fit["as_is"]:
                    bind_b.append("承载区外溢")
                # ★**增量判据 2 · 承载区到板框上下边的净空** ★
                top_edge = s_y0 - 0.0
                bot_edge = W - s_y1
                edge_min = min(top_edge, bot_edge, s_x0 - 0.0, L - s_x1)
                if top_edge < CRIT - 1e-9 or bot_edge < CRIT - 1e-9:
                    bind_b.append("承载区框边净空")
                # ★**增量判据 3 · 承载区与邻近器件的净空 (★机读最近邻·逐座带★)** ★
                ng = neighbor_gaps(neighbors, bands, dy, L, W)
                top_gap = ng["top"]["gap"] if ng["top"]["gap"] is not None else top_edge
                top_who = ng["top"]["ref"] or "板框顶边"
                bot_gap = ng["bottom"]["gap"] if ng["bottom"]["gap"] is not None else bot_edge
                bot_who = ng["bottom"]["ref"] or "板框底边"
                bot_band = ng["bottom"]["band"]
                if top_gap < CRIT - 1e-9 or bot_gap < CRIT - 1e-9:
                    bind_b.append("承载区邻近器件净空")
                bind_b = [t for t in BIND_ORDER if t in bind_b]
                vb = "GREEN" if not bind_b else "RED"

                # ★**板顶条带净空 (★结构侧口径: 板框顶边 → 承载区上沿★)** ★
                topstrip = s_y0
                topstrip_somarea = som_area["y"] + dy
                # ★**配重偏移 (★承载区形心 vs 板框中心★ · 观测项 · 无机器阈值)** ★
                carrier_cx = (s_x0 + s_x1) / 2.0
                carrier_cy = (s_y0 + s_y1) / 2.0
                frame_cx = L / 2.0
                frame_cy = W / 2.0
                cog_dx = carrier_cx - frame_cx
                cog_dy = carrier_cy - frame_cy
                cog_offset = ((cog_dx ** 2 + cog_dy ** 2) ** 0.5)
                # ★**座体间相对净空 (★J_UART / J_DEBUG 与 SoM 4 座★)** ★
                ju = [n for n in neighbors if n["ref"] == "J_UART"]
                jd = [n for n in neighbors if n["ref"] == "J_DEBUG"]
                ju_gap = None
                if ju:
                    ju_gap = ju[0]["y0"] - s_y1
                jd_dx = None
                if jd:
                    jd_dx = jd[0]["x0"] - s_x1
                rows.append({
                    "row_id": tier_id(ax["axis"], dy, thk),
                    "axis": ax["axis"], "axis_cn": ax["axis_cn"], "fid": ax["fid"],
                    "dy": dy, "thk": thk, "layers": ax["native_layers"],
                    "native": abs(thk - ax["native_thk"]) < 1e-9,
                    "frame_l": L, "frame_w": W,
                    # —— 板框级 (继承) ——
                    "cavity": round(r["cavity"], 4), "cavity_margin": round(r["cavity_margin"], 4),
                    "h_margin": round(r["h_margin"], 4), "h_margin_g": round(r["h_margin_graphite"], 4),
                    "v_need": round(r["v_need"], 4), "v_margin": round(r["v_margin"], 4),
                    "v_worst": round(r["v_worst"], 4),
                    "l_need": round(r["l_need"], 4), "l_margin": round(r["l_margin"], 4),
                    "holes_fit": (None if not ax["pinset_applicable"] else bool(r["holes"]["all_fit"])),
                    "p2_gap": (None if not ax["pinset_applicable"] else round(r["p5"]["p2_gap"], 4)),
                    "s2_gap": (None if not ax["pinset_applicable"] else round(r["p5"]["s2_gap"], 4)),
                    "weight_g": round(r["weight_g"], 4),
                    "mass_lo": mass_lo,
                    "open_end_margin_x": round(r["open_end_margin_x"], 4),
                    "open_at_board_end": bool(r["open_at_board_end"]),
                    "va": va, "bind_a": bind_a,
                    # —— 增量 (C3 特有) ——
                    "carrier_x0": round(s_x0, 4), "carrier_y0": round(s_y0, 4),
                    "carrier_x1": round(s_x1, 4), "carrier_y1": round(s_y1, 4),
                    "carrier_ovx": fit["overflow_x"], "carrier_ovy": fit["overflow_y"],
                    "carrier_delta_w": fit["delta_w"], "carrier_delta_h": fit["delta_h"],
                    "carrier_env": bool(fit["envelope"]),
                    "top_edge_clear": round(top_edge, 4), "bot_edge_clear": round(bot_edge, 4),
                    "carrier_edge_min": round(edge_min, 4),
                    "top_gap": round(top_gap, 4), "top_who": top_who,
                    "bot_gap": round(bot_gap, 4), "bot_who": bot_who, "bot_band": bot_band,
                    "topstrip_clear": round(topstrip, 4),
                    "topstrip_somarea": round(topstrip_somarea, 4),
                    "cog_offset": round(cog_offset, 4),
                    "cog_dx": round(cog_dx, 4), "cog_dy": round(cog_dy, 4),
                    "seat_uart_gap": (None if ju_gap is None else round(ju_gap, 4)),
                    "seat_debug_dx": (None if jd_dx is None else round(jd_dx, 4)),
                    "vb": vb, "bind_b": bind_b,
                    "total": "RED" if (va == "RED" or vb == "RED") else "GREEN",
                })
    return rows


# ==================================================================================================
# ★C1 侧读数 (★只读调用上一趟的闸 compute_rows★)★
# ==================================================================================================
def compute_c1_rows(crit: dict) -> list:
    c1 = crit["c1"]
    return c1.compute_rows(crit)


# ==================================================================================================
# ★真相页机器块解析 (★T1 / T4 / T5 / T6★)★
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
        except Exception as exc:                       # noqa: BLE001
            raise GateError("真相页机器块 cal:%s 解析失败: %s" % (name, exc))
    return blocks


def gate_tier_block() -> dict:
    """闸内自带的候选集块 (★T1 的左半边★)。"""
    return {
        "schema": "iss426.c3_tiers.v1",
        "dy_tiers": list(DY_TIERS),
        "thickness_tiers": list(THICKNESS_TIERS),
        "axes": [
            {"axis": a["axis"], "axis_cn": a["axis_cn"], "base_fid": a["base_fid"],
             "frame_l": a["frame_l"], "frame_w": a["frame_w"],
             "native_layers": a["native_layers"], "native_thk": a["native_thk"],
             "pinset_applicable": bool(a["pinset_applicable"])}
            for a in AXES
        ],
    }


def check_t1(page_blocks: dict) -> dict:
    """T1 · C3 候选集自守 (★闸内候选集 逐条 == 真相页 cal:C3_TIERS★)。"""
    errs = []
    if "C3_TIERS" not in page_blocks:
        return {"ok": False, "errs": ["真相页缺机器块 cal:C3_TIERS (★候选集没有绑定对象⇒不可信★)"]}
    page = page_blocks["C3_TIERS"]
    mine = gate_tier_block()
    if page.get("schema") != mine["schema"]:
        errs.append("schema 不一致: 真相页 %r vs 闸内 %r" % (page.get("schema"), mine["schema"]))
    pd = [float(v) for v in (page.get("dy_tiers") or [])]
    md = [float(v) for v in mine["dy_tiers"]]
    if pd != md:
        errs.append("Δy 档位不一致: 真相页 %s vs 闸内 %s" % (pd, md))
    pt = [float(v) for v in (page.get("thickness_tiers") or [])]
    mt = [float(v) for v in mine["thickness_tiers"]]
    if pt != mt:
        errs.append("板厚档不一致: 真相页 %s vs 闸内 %s" % (pt, mt))
    pa = page.get("axes") or []
    ma = mine["axes"]
    if len(pa) != len(ma):
        errs.append("轴数不一致: 真相页 %d vs 闸内 %d" % (len(pa), len(ma)))
    for i, m in enumerate(ma):
        if i >= len(pa):
            errs.append("真相页缺轴 %s" % m["axis"])
            continue
        p = pa[i]
        for k in ("axis", "axis_cn", "base_fid"):
            if p.get(k) != m[k]:
                errs.append("轴 %s 的 %s 不一致: 真相页 %r vs 闸内 %r" % (m["axis"], k, p.get(k), m[k]))
        for k in ("frame_l", "frame_w", "native_thk"):
            if abs(float(p.get(k, -1)) - float(m[k])) > 1e-9:
                errs.append("轴 %s 的 %s 不一致: 真相页 %r vs 闸内 %r" % (m["axis"], k, p.get(k), m[k]))
        if int(p.get("native_layers", -1)) != int(m["native_layers"]):
            errs.append("轴 %s 的 native_layers 不一致" % m["axis"])
        if bool(p.get("pinset_applicable")) != bool(m["pinset_applicable"]):
            errs.append("轴 %s 的 pinset_applicable 不一致" % m["axis"])
    return {"ok": not errs, "errs": errs}


# ==================================================================================================
# ★T4 · 两层结论自守 (★真相页 cal:CONCLUSION 每格 == T2 实算读数★)★
# ==================================================================================================
_ROW_FIELDS = [
    "axis", "dy", "thk", "va", "vb", "total",
    "cavity", "cavity_margin", "h_margin", "v_margin", "v_worst", "l_margin",
    "weight_g", "weight_v",
    "carrier_y0", "carrier_y1", "carrier_ovx", "carrier_ovy",
    "top_edge_clear", "bot_edge_clear", "carrier_edge_min",
    "top_gap", "top_who", "bot_gap", "bot_who", "bot_band",
    "topstrip_clear", "topstrip_somarea",
    "cog_offset", "cog_dx", "cog_dy", "seat_uart_gap", "seat_debug_dx",
    "open_end_margin_x", "open_at_board_end",
    "bind_a", "bind_b",
]


def _cmp_field(name, want, got) -> bool:
    if name in ("dy", "thk", "cavity", "cavity_margin", "h_margin", "v_margin", "v_worst",
                "l_margin", "weight_g", "carrier_y0", "carrier_y1", "carrier_ovx",
                "carrier_ovy", "top_edge_clear", "bot_edge_clear", "carrier_edge_min",
                "top_gap", "bot_gap",
                "topstrip_clear", "topstrip_somarea", "cog_offset", "seat_uart_gap",
                "seat_debug_dx", "open_end_margin_x"):
        try:
            if want in ("", None) and got in ("", None):
                return True
            return abs(float(want) - float(got)) <= 1e-4
        except (TypeError, ValueError):
            return False
    return str(want) == str(got)


def check_t4(page_blocks: dict, rows: list) -> dict:
    errs = []
    if "CONCLUSION" not in page_blocks:
        return {"ok": False, "errs": ["真相页缺机器块 cal:CONCLUSION (★两层结论没有绑定对象⇒不可信★)"],
                "n_declared": 0, "n_rows": len(rows)}
    blk = page_blocks["CONCLUSION"]
    if blk.get("schema") != "iss426.conclusion.v1":
        errs.append("cal:CONCLUSION schema 不一致: %r" % blk.get("schema"))
    declared = blk.get("rows") or []
    by_id = {r["row_id"]: r for r in rows}
    seen = set()
    for rec in declared:
        if not isinstance(rec, list) or len(rec) != len(_ROW_FIELDS):
            errs.append("cal:CONCLUSION 有行字段数不是 %d: %r" % (len(_ROW_FIELDS), rec))
            continue
        d = dict(zip(_ROW_FIELDS, rec))
        rid = "%s_dy%+.0f_t%.2f" % (d["axis"], float(d["dy"]), float(d["thk"]))
        if rid in seen:
            errs.append("cal:CONCLUSION 有重复行: %s" % rid)
            continue
        seen.add(rid)
        row = by_id.get(rid)
        if row is None:
            errs.append("cal:CONCLUSION 有闸内不存在的行: %s" % rid)
            continue
        for f in _ROW_FIELDS:
            if f == "axis":
                continue
            got = row.get(f)
            want = d.get(f)
            if got is None:
                got = ""
            if want is None:
                want = ""
            if f in ("bind_a", "bind_b"):
                got = ",".join(got) if isinstance(got, (list, tuple)) else str(got)
            if f == "weight_v":
                got = "GREEN" if (float(row["weight_g"]) <= float(row["mass_lo"]) + 1e-9) else "RED"
            if not _cmp_field(f, want, got):
                errs.append("cal:CONCLUSION %s 的 %s = %r, 但 T2 实算 = %r" % (rid, f, want, got))
    missing = sorted(set(by_id) - seen)
    for rid in missing[:20]:
        errs.append("T2 实算有行但 cal:CONCLUSION 没登记: %s" % rid)
    if len(missing) > 20:
        errs.append("... 另有 %d 行未登记" % (len(missing) - 20))
    # —— 窗口声明自守 (★每轴的「C3 可用 Δy 窗口」必须能从 T2 读数重算★) ——
    win = blk.get("windows") or {}
    for axis in ("A", "B"):
        if axis not in win:
            errs.append("cal:CONCLUSION 缺 windows[%s]" % axis)
            continue
        decl = win[axis]
        if not isinstance(decl, dict):
            errs.append("windows[%s] 不是对象" % axis)
            continue
        for key in ("inc_green_dy", "total_green_dy"):
            calc = sorted({r["dy"] for r in rows if r["axis"] == axis
                           and (r["vb"] == "GREEN" if key == "inc_green_dy" else r["total"] == "GREEN")})
            got = sorted(float(v) for v in (decl.get(key) or []))
            if got != calc:
                errs.append("windows[%s].%s 与 T2 实算不一致: 声明 %s vs 实算 %s"
                            % (axis, key, got, calc))
        for key in ("inc_max_dy",):
            calc_max = max([r["dy"] for r in rows if r["axis"] == axis and r["vb"] == "GREEN"],
                           default=None)
            got = decl.get(key)
            if (calc_max is None and got is not None) or \
               (calc_max is not None and (got is None or abs(float(got) - calc_max) > 1e-9)):
                errs.append("windows[%s].%s 与 T2 实算不一致: 声明 %r vs 实算 %r"
                            % (axis, key, got, calc_max))
    return {"ok": not errs, "errs": errs[:40], "n_err": len(errs),
            "n_declared": len(declared), "n_rows": len(rows)}


# ==================================================================================================
# ★T5 · 约束集合对拍表自守 (★C1 / C3 / 共用 / 都不触发 · 每格都有出处 + 机器探针★)★
# ==================================================================================================
def _c3_probe(r: dict, probe: str):
    """C3 侧探针: 从【本闸 T2 实算行】取一个约束的读数 (★数值 + 判定★)。"""
    if probe == "cavity":
        return (r["cavity"], "RED" if r["cavity_margin"] < -1e-9 else "GREEN")
    if probe == "h_chain":
        return (r["h_margin"], "RED" if r["h_margin"] < crit_crit[0] - 1e-9 else "GREEN")
    if probe == "v_chain":
        return (r["v_margin"], "RED" if r["v_worst"] < crit_crit[0] - 1e-9 else "GREEN")
    if probe == "l_chain":
        return (r["l_margin"], "RED" if r["l_margin"] < crit_crit[0] - 1e-9 else "GREEN")
    if probe == "holes_fit":
        return (r["holes_fit"], r["holes_fit"])
    if probe == "p5_clear":
        return (r["p2_gap"], r["p2_gap"])
    if probe == "carrier_overflow":
        return (r["carrier_ovy"], r["vb"])
    if probe == "carrier_edge_clear":
        return (r["carrier_edge_min"], r["vb"])
    if probe == "carrier_neighbor_gap":
        return (r["bot_gap"], r["vb"])
    if probe == "topstrip_clear":
        return (r["topstrip_clear"], "GREEN")
    if probe == "weight":
        return (r["weight_g"], "RED" if r["weight_g"] > r["mass_lo"] + 1e-9 else "GREEN")
    if probe == "cog_offset":
        return (r["cog_offset"], "OBS")
    if probe == "open_end":
        return (r["open_end_margin_x"], r["open_at_board_end"])
    raise GateError("未知探针: %s" % probe)


def _c1_probe(r: dict, probe: str, ctx: dict):
    """C1 侧探针: 从【ISS-423 那一趟的闸的 T2 行】取同一个约束的读数 (★同一把尺子★)。

    ★C1 = 板框变 (X 加宽 / Y 加高) ⇒ 承载区【不动】⇒ 承载区与邻近器件的相对位置逐字不变★
    ★⇒ 承载区邻近器件净空 / 板顶条带净空 这两条在 C1 侧必然「不触发」 (机器探针自证)★
    """
    som = ctx["som"]
    og_x1 = ctx["og_x1"]
    if probe == "cavity":
        return (r["cavity"], "RED" if r["cavity_margin"] < -1e-9 else "GREEN")
    if probe == "h_chain":
        return (r["h_margin"], "RED" if r["h_margin"] < crit_crit[0] - 1e-9 else "GREEN")
    if probe == "v_chain":
        return (r["v_margin"], "RED" if r["v_worst"] < crit_crit[0] - 1e-9 else "GREEN")
    if probe == "l_chain":
        return (r["l_margin"], "RED" if r["l_margin"] < crit_crit[0] - 1e-9 else "GREEN")
    if probe == "holes_fit":
        return (r["holes_fit"], r["holes_fit"])
    if probe == "p5_clear":
        return (r["p2_gap"], r["p2_gap"])
    if probe == "carrier_overflow":
        return (r["carrier_ovy"], r["vb"])
    if probe == "carrier_edge_clear":
        cl = min(som[0] - 0.0, r["x"] - som[2], som[1] - 0.0, r["y"] - som[3])
        return (round(cl, 4), "RED" if cl < crit_crit[0] - 1e-9 else "GREEN")
    if probe == "carrier_neighbor_gap":
        # ★承载区不动 ⇒ 与邻近器件的净空逐字不变 (C1 不触发这条)★
        return (ctx["c1_neighbor_gap"], "OBS")
    if probe == "topstrip_clear":
        # ★板顶条带 = 板框顶边 → 承载区上沿 (承载区不动 ⇒ 不变)★
        return (round(som[1], 4), "GREEN")
    if probe == "weight":
        return (r["weight_g"], "RED" if r["weight_g"] > r["mass_lo"] + 1e-9 else "GREEN")
    if probe == "cog_offset":
        ccx = (som[0] + som[2]) / 2.0
        ccy = (som[1] + som[3]) / 2.0
        dx = ccx - r["x"] / 2.0
        dy = ccy - r["y"] / 2.0
        return (round(((dx ** 2 + dy ** 2) ** 0.5), 4), "OBS")
    if probe == "open_end":
        return (round(r["x"] - og_x1, 4), "RED" if (r["x"] - og_x1) <= 2.0 else "GREEN")
    raise GateError("未知探针: %s" % probe)


# ★_probe_value 需要 CRIT (★模块级占位 · 在 run() 里赋值★)
crit_crit = [0.60]


def _diff(b, m) -> bool:
    """两个读数有没有变 (★数值变 或 判定翻转★)。"""
    if b is None or m is None:
        return False
    if str(b[1]) != str(m[1]):
        return True
    try:
        return abs(float(b[0]) - float(m[0])) > 1e-9
    except (TypeError, ValueError):
        return str(b[0]) != str(m[0])


def _triggered(base: list, mods: list) -> bool:
    """base 与任一 modified 读数有没有变 (★只要有一条变就算「触发」★)。"""
    if not base or not mods:
        return False
    for m in mods:
        if _diff(base[0], m):
            return True
    return False


def check_t5(page_blocks: dict, rows: list, c1_rows: list, crit: dict) -> dict:
    errs = []
    if "CONSTRAINT_CROSSCHECK" not in page_blocks:
        return {"ok": False, "errs": ["真相页缺机器块 cal:CONSTRAINT_CROSSCHECK (★对拍表没有绑定对象⇒不可信★)"]}
    blk = page_blocks["CONSTRAINT_CROSSCHECK"]
    if blk.get("schema") != "iss426.constraint_crosscheck.v1":
        errs.append("cal:CONSTRAINT_CROSSCHECK schema 不一致: %r" % blk.get("schema"))
    declared = blk.get("rows") or []
    if not declared:
        errs.append("cal:CONSTRAINT_CROSSCHECK 没有行")
    som = crit["board"]["som_union_bbox"]
    og = crit["bff"].open_geometry()
    ng = neighbor_gaps(build_neighbors(crit["board"]), build_carrier_bands(crit["board"]), 0.0,
                       1e9, 1e9)
    c1_neighbor_gap = round(ng["bottom"]["gap"], 4) if ng["bottom"]["gap"] is not None else 0.0
    ctx = {"som": som, "og_x1": og["open_x1"], "c1_neighbor_gap": c1_neighbor_gap}
    seen = set()
    for rec in declared:
        for k in ("constraint", "axis", "c1", "c3", "cls", "src", "probe"):
            if k not in rec:
                errs.append("cal:CONSTRAINT_CROSSCHECK 有行缺字段 %s: %r" % (k, rec))
        if "constraint" not in rec or "axis" not in rec:
            continue
        key = (rec.get("constraint"), rec.get("axis"))
        if key in seen:
            errs.append("cal:CONSTRAINT_CROSSCHECK 有重复行: %r" % (key,))
            continue
        seen.add(key)
        constraint = rec.get("constraint")
        axis = rec.get("axis")
        probe = rec.get("probe")
        if constraint not in dict(CONSTRAINTS):
            errs.append("cal:CONSTRAINT_CROSSCHECK 约束名不在闸内清单: %r" % constraint)
            continue
        if probe != dict(CONSTRAINTS)[constraint]:
            errs.append("cal:CONSTRAINT_CROSSCHECK %s 的探针不一致: %r vs 闸内 %r"
                        % (constraint, probe, dict(CONSTRAINTS)[constraint]))
            continue
        if not (rec.get("src") or "").strip():
            errs.append("cal:CONSTRAINT_CROSSCHECK %s/%s 缺出处" % (constraint, axis))
        ax = [a for a in AXES if a["axis"] == axis]
        if not ax:
            errs.append("cal:CONSTRAINT_CROSSCHECK 轴名不认识: %r" % axis)
            continue
        a = ax[0]
        native = a["native_thk"]
        # —— C1 侧 (★基档 vs 加宽/加高档 · 原生板厚★) ——
        c1_base = [_c1_probe(r, probe, ctx) for r in c1_rows
                   if r["axis"] == axis and abs(r["thk"] - native) < 1e-9
                   and abs(r["x"] - a["frame_l"]) < 1e-9 and abs(r["y"] - a["frame_w"]) < 1e-9]
        c1_mod = [_c1_probe(r, probe, ctx) for r in c1_rows
                  if r["axis"] == axis and abs(r["thk"] - native) < 1e-9
                  and (abs(r["x"] - a["frame_l"]) > 1e-9 or abs(r["y"] - a["frame_w"]) > 1e-9)]
        c1_hit = _triggered(c1_base, c1_mod)
        # —— C3 侧 (★Δy=0 vs Δy>0 · 原生板厚★) ——
        c3_base = [_c3_probe(r, probe) for r in rows
                   if r["axis"] == axis and abs(r["dy"]) < 1e-9 and abs(r["thk"] - native) < 1e-9]
        c3_mod = [_c3_probe(r, probe) for r in rows
                  if r["axis"] == axis and r["dy"] > 1e-9 and abs(r["thk"] - native) < 1e-9]
        c3_hit = _triggered(c3_base, c3_mod)
        want_c1 = "是" if c1_hit else "否"
        want_c3 = "是" if c3_hit else "否"
        if rec.get("c1") != want_c1:
            errs.append("cal:CONSTRAINT_CROSSCHECK %s/%s 的 c1 = %r, 但机器探针算出 %r"
                        % (constraint, axis, rec.get("c1"), want_c1))
        if rec.get("c3") != want_c3:
            errs.append("cal:CONSTRAINT_CROSSCHECK %s/%s 的 c3 = %r, 但机器探针算出 %r"
                        % (constraint, axis, rec.get("c3"), want_c3))
        want_cls = ("共用" if (c1_hit and c3_hit) else "C1触发" if c1_hit
                    else "C3触发" if c3_hit else "都不触发")
        if rec.get("cls") != want_cls:
            errs.append("cal:CONSTRAINT_CROSSCHECK %s/%s 的 cls = %r, 但按探针应为 %r"
                        % (constraint, axis, rec.get("cls"), want_cls))
    # —— 覆盖度自守: 每条约束 × 每轴都必须有一行 ——
    for cname, _probe in CONSTRAINTS:
        for ax in ("A", "B"):
            if (cname, ax) not in seen:
                errs.append("cal:CONSTRAINT_CROSSCHECK 缺 %s/%s 这一格" % (cname, ax))
    return {"ok": not errs, "errs": errs[:40], "n_err": len(errs), "n_declared": len(declared)}


# ==================================================================================================
# ★T6 · 顶条带净空口径 (★必须用实算 · 不许照抄规格页的 3.56 / 9★)★
# ==================================================================================================
def check_t6(page_blocks: dict, rows: list, crit: dict) -> dict:
    errs = []
    if "TOPSTRIP" not in page_blocks:
        return {"ok": False, "errs": ["真相页缺机器块 cal:TOPSTRIP (★顶条带口径没有绑定对象★)"]}
    blk = page_blocks["TOPSTRIP"]
    if blk.get("schema") != "iss426.topstrip.v1":
        errs.append("cal:TOPSTRIP schema 不一致: %r" % blk.get("schema"))
    layout = crit["layout_text"]
    if SPEC_TOPSTRIP_FROM_TXT not in layout:
        errs.append("LAYOUT_FIX_SPEC.md 里读不到规格页的「%s」⇒ 顶条带口径没被登记"
                    % SPEC_TOPSTRIP_FROM_TXT)
    if SPEC_TOPSTRIP_TO_TXT not in layout:
        errs.append("LAYOUT_FIX_SPEC.md 里读不到规格页的「%s」⇒ 顶条带口径没被登记"
                    % SPEC_TOPSTRIP_TO_TXT)
    if not re.search(r"SoM\s*下移\s*\(y\s*6\s*→\s*12\)", layout):
        errs.append("LAYOUT_FIX_SPEC.md 里读不到「SoM 下移 (y 6 → 12)」⇒ C3 原文口径没被登记")
    declared = blk.get("rows") or []
    by = {}
    for rec in declared:
        by[(rec.get("axis"), float(rec.get("dy", 0)))] = rec
    for r in rows:
        if not r["native"]:
            continue
        key = (r["axis"], r["dy"])
        rec = by.get(key)
        if rec is None:
            errs.append("cal:TOPSTRIP 缺 %s/Δy=%+.0f 这一行" % (r["axis"], r["dy"]))
            continue
        for f in ("topstrip_clear", "topstrip_somarea"):
            if abs(float(rec.get(f, -1)) - float(r[f])) > 1e-4:
                errs.append("cal:TOPSTRIP %s/Δy=%+.0f 的 %s = %r, 但 T2 实算 = %r"
                            % (r["axis"], r["dy"], f, rec.get(f), r[f]))
        if abs(float(rec.get("spec_from", -1)) - SPEC_TOPSTRIP_FROM) > 1e-9:
            errs.append("cal:TOPSTRIP %s/Δy=%+.0f 的 spec_from ≠ 规格页原文 %s"
                        % (r["axis"], r["dy"], SPEC_TOPSTRIP_FROM))
        if abs(float(rec.get("spec_to", -1)) - SPEC_TOPSTRIP_TO) > 1e-9:
            errs.append("cal:TOPSTRIP %s/Δy=%+.0f 的 spec_to ≠ 规格页原文 %s"
                        % (r["axis"], r["dy"], SPEC_TOPSTRIP_TO))
        # ★**结构侧净空不得等于规格页那两个数 (★不许照抄★)** ★
        if abs(float(r["topstrip_clear"]) - SPEC_TOPSTRIP_FROM) <= 1e-6:
            errs.append("cal:TOPSTRIP %s/Δy=%+.0f 的结构侧净空 = 规格页的 %s ⇒ 那是照抄不是实算"
                        % (r["axis"], r["dy"], SPEC_TOPSTRIP_FROM))
    # —— 规格页 Δ 与 C3 的 Δ 必须对得上 (★3.56 + 6 = 9.56 ≈ ~9★) ——
    if abs((SPEC_TOPSTRIP_TO - SPEC_TOPSTRIP_FROM) - SPEC_DY) > 1.0:
        errs.append("规格页顶条带增量 (%.2f) 与 C3 的 Δy (%.2f) 差得太远 ⇒ 对拍口径存疑"
                    % (SPEC_TOPSTRIP_TO - SPEC_TOPSTRIP_FROM, SPEC_DY))
    return {"ok": not errs, "errs": errs[:40], "n_err": len(errs), "n_declared": len(declared)}


# ==================================================================================================
# ★T7 · 零写板自证 (★板三证 + 三张真源表 md5 前后逐字相同★)★
# ==================================================================================================
def snapshot_board_and_tables(root: str) -> dict:
    out = {"board": snapshot(os.path.join(root, BOARD_REL))}
    out["tables"] = {rel: (md5_file(os.path.join(root, rel))
                           if os.path.isfile(os.path.join(root, rel)) else "MISSING")
                     for rel in BASELINE_TABLES}
    return out


def check_t7(root: str, before: dict, after: dict) -> dict:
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
        if b["mtime"] != BASELINE_BOARD["mtime"]:
            errs.append("★板 mtime ≠ 基线 %s (实测 %s)" % (BASELINE_BOARD["mtime"], b["mtime"]))
    tables = {}
    for rel, want in BASELINE_TABLES.items():
        p = os.path.join(root, rel)
        got = md5_file(p) if os.path.isfile(p) else "MISSING"
        tables[rel] = got
        if got != want:
            errs.append("★真源表 %s md5 ≠ 基线 (%s vs %s)" % (rel, got, want))
    # ★**零挂链自证 (★本闸不许进 state/gate_check.py★)** ★
    gc_path = os.path.join(root, GATE_CHECK_REL)
    gc_n = 0
    if os.path.isfile(gc_path):
        gc = read_text(gc_path)
        gc_n = gc.count("check_optionc_c3_som_shift_struct_cost")
        if gc_n:
            errs.append("★state/gate_check.py 里出现 %d 处本闸引用 (★零挂链破★)" % gc_n)
    else:
        errs.append("state/gate_check.py 读不出来 (环境问题)")
    return {"ok": not errs, "errs": errs, "tables": tables, "gate_check_refs": gc_n}


# ==================================================================================================
# ★判决聚合★
# ==================================================================================================
def summarize(rows: list) -> dict:
    per_axis = {}
    for ax in AXES:
        a = ax["axis"]
        sub = [r for r in rows if r["axis"] == a]
        native = [r for r in sub if r["native"]]
        inc_green = sorted({r["dy"] for r in native if r["vb"] == "GREEN"})
        total_green = sorted({r["dy"] for r in native if r["total"] == "GREEN"})
        per_axis[a] = {
            "axis_cn": ax["axis_cn"],
            "n_rows": len(sub),
            "inc_green_dy": inc_green,
            "total_green_dy": total_green,
            "inc_max_dy": (max(inc_green) if inc_green else None),
            "bind_a": sorted({b for r in native for b in r["bind_a"]}),
            "bind_b": sorted({b for r in native for b in r["bind_b"]}),
            "n_inc_green": sum(1 for r in native if r["vb"] == "GREEN"),
            "n_total_green": sum(1 for r in native if r["total"] == "GREEN"),
            "n_native_rows": len(native),
        }
    established = any(per_axis[a["axis"]]["total_green_dy"] for a in AXES)
    return {"per_axis": per_axis, "established": established,
            "axis_with_window": [a["axis"] for a in AXES if per_axis[a["axis"]]["total_green_dy"]]}


# ==================================================================================================
# ★打印★
# ==================================================================================================
def _hr(ch="=", n=118):
    print(ch * n)


def print_table0(crit: dict) -> None:
    _hr()
    print("【表 0】判据出处表 (★阈值零自造: 只读 import 上一趟的闸 (ISS-423) ⇒ 零漂移★)")
    _hr()
    for k, v in sorted(crit["bff"].SOURCES.items()):
        print("  %-16s = %s" % (k, v))
    print("  %-16s = MECH/check_board_frame_candidate_compat_gate.py read_board()/_fit_frame() (承载区外溢)"
          % "carrier_overflow")
    print("  %-16s = CRIT = %.2f (MECH/service_port_check.py) — 承载区↔邻近器件净空判据"
          % ("seat_clearance", crit["CRIT"]))
    print("  %-16s = BASE['mass_total_lo'] = %.2f g (板重判据)" % ("weight_crit", float(crit["BASE"]["mass_total_lo"])))
    print("  %-16s = state/gen_pcb_netlist_board.py %s (承载区真源)" % ("som_area", crit["som_area"]["raw"]))
    print("  ★CRIT = %.2f · cavity_req = %.2f · cav_v = %.2f · cav_l = %.2f"
          % (crit["CRIT"], crit["BASE"]["cavity_req"], crit["BASE"]["cav_v"], crit["BASE"]["cav_l"]))
    print()


def print_table_tiers(crit: dict, rows: list, axis: str) -> None:
    ax = [a for a in AXES if a["axis"] == axis][0]
    _hr()
    print("【表 %s】%s —— 6 Δy 档 × 4 板厚档 = 24 档 (★机器可判★)"
          % ("1" if axis == "A" else "2", ax["name"]))
    _hr()
    print("  Δy 档 = %s mm (★派生档, 未进权威表★) · 板框 %g×%g · 层数 %d (★C3 不改这三样★)"
          % ("/".join("%g" % v for v in DY_TIERS), ax["frame_l"], ax["frame_w"], ax["native_layers"]))
    print("  %-22s%6s%6s | %7s%8s | %8s%8s%8s | %8s%8s | %8s%8s | %8s%8s | %-16s%-16s%7s | %-4s%-4s%-4s | %s"
          % ("档", "Δy", "板厚", "内腔", "内腔余", "V余", "V最坏", "L余", "L需求",
             "板重g", "顶条带", "承载外溢Y", "上净空", "下净空", "上邻", "下邻", "下邻隙",
             "V-A", "V-B", "总", "断点(V-A / V-B)"))
    print("  " + "-" * 118)
    sub = [r for r in rows if r["axis"] == axis]
    for r in sub:
        print("  %-22s%+6.0f%6.2f | %7.2f%+8.2f | %8.2f%8.2f%8.2f | %8.2f%8.2f | %8.3f%8.2f | %8.2f%8.2f | %-16s%-16s%7.2f | %-4s%-4s%-4s | %s"
              % (r["row_id"], r["dy"], r["thk"],
                 r["cavity"], r["cavity_margin"], r["v_margin"], r["v_worst"], r["l_margin"], r["l_need"],
                 r["weight_g"], r["topstrip_clear"], r["carrier_ovy"], r["top_edge_clear"], r["bot_edge_clear"],
                 r["top_who"], r["bot_who"], r["bot_gap"],
                 r["va"], r["vb"], r["total"],
                 ((",".join(r["bind_a"]) or "—") + " / " + (",".join(r["bind_b"]) or "—"))))
    print("  " + "-" * 118)
    print("  ★上邻/下邻 = 板面实测在承载区 X 带内、紧邻其上/下沿的器件 (★机读最近邻·非人眼★)")
    print("  ★顶条带 = 板框顶边 → 承载区上沿 (★结构侧口径·不是规格页那个 3.56★)")
    print()


def print_table3(rows: list, summ: dict, crit: dict) -> None:
    _hr()
    print("【表 3】两层结论 (★上位轴 甲/乙 × 下位轴 Δy 档★) —— C3 在结构侧成不成立")
    _hr()
    print("  %-4s%-6s%-16s%-16s | %-34s | %s"
          % ("轴", "中文", "增量绿档(Δy)", "总判绿档(Δy)", "增量判据断点 (V-B 层)", "一句话"))
    for ax in AXES:
        a = ax["axis"]
        pa = summ["per_axis"][a]
        inc = ("/".join("%g" % v for v in pa["inc_green_dy"]) or "★无★")
        tot = ("/".join("%g" % v for v in pa["total_green_dy"]) or "★无★")
        bind = ("/".join(pa["bind_b"]) or "—")
        if pa["total_green_dy"]:
            one = "★C3 在本轴【成立】: Δy = %s 全口径绿★" % tot
        elif pa["inc_green_dy"]:
            one = "C3 在本轴【增量判据有窗口, 但继承的板框级判据全红 ⇒ 总判红 ⇒ C3 救不了本轴】"
        else:
            one = "★C3 在本轴【零窗口】(增量判据全红, 且随 Δy 单调恶化)★"
        print("  %-4s%-6s%-16s%-16s | %-34s | %s" % (a, pa["axis_cn"], inc, tot, bind[:34], one))
    print()


def print_table4(rows: list, crit: dict) -> None:
    _hr()
    print("【表 4】「Δy 越大越红」机器验证 (★逐档读数★)")
    _hr()
    for ax in AXES:
        a = ax["axis"]
        native = abs(ax["native_thk"])
        print("  ★%s (%s) · 板框 %g×%g · 原生板厚 %.2f★" % (ax["name"], ax["base_fid"],
                                                            ax["frame_l"], ax["frame_w"], native))
        print("    %-6s%10s%10s%10s%10s%10s%10s%26s"
              % ("Δy", "顶条带", "承载下沿", "外溢Y", "框边下净空", "下邻净空", "配重偏移", "下邻是谁"))
        for r in rows:
            if r["axis"] != a or not r["native"]:
                continue
            print("    %+6.0f%10.2f%10.2f%10.2f%10.2f%10.2f%10.2f%26s"
                  % (r["dy"], r["topstrip_clear"], r["carrier_y1"], r["carrier_ovy"],
                     r["bot_edge_clear"], r["bot_gap"], r["cog_offset"], r["bot_who"]))
        print("    ★判红阈 CRIT = %.2f · 承载区↔邻近器件净空 判据 = min(上邻隙, 下邻隙) ≥ CRIT★" % crit["CRIT"])
        print()


def print_table5(t_res: dict, rows: list, summ: dict, crit: dict) -> None:
    _hr()
    print("【表 5】闸自检 (T1~T7) + 判决 + 转绿条件")
    _hr()
    labels = {
        "T1": "C3 候选集自守 (闸内 ↔ 真相页 cal:C3_TIERS)",
        "T2": "逐档结构判据 (承载区上下净空/盖板内腔/承载区外溢/板重·配重/开口末端承接/座体间相对净空)",
        "T3": "库缺失 fail-closed (判据来源库可达)",
        "T4": "两层结论自守 (真相页 cal:CONCLUSION ↔ T2 实算)",
        "T5": "约束集合对拍表自守 (cal:CONSTRAINT_CROSSCHECK ↔ 机器探针)",
        "T6": "顶条带净空口径 (实算 · 不许照抄 3.56 / 9)",
        "T7": "零写板自证 (板三证 + 三张真源表 md5 + 零挂链)",
    }
    for k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7"):
        r = t_res.get(k) or {}
        ok = r.get("ok")
        print("  %-4s %-4s %s" % (k, "✅" if ok else "❌", labels.get(k, "")))
        for e in (r.get("errs") or [])[:6]:
            print("        · %s" % e)
    v = summ["established"]
    print("  " + "-" * 118)
    print("  ★判决: %s" % ("★C3 在结构侧【成立】★" % "有窗口" if v else "★C3 在结构侧【不成立】(无窗口)★"))
    print("  ★转绿条件: 承载区↔邻近器件净空 与 承载区外溢 两档同时转绿 —— "
          "★结构侧无任何手段能把它转绿 (板框/腔体是上游约束)★")
    print("  ★本闸【零挂链】: 不进 state/gate_check.py (★恒红的闸不传递信息·会淹没真红★)")
    print()


# ★**约束集合对拍表的出处串 (★每条约束的机器可追出处★)** ★
CONSTRAINT_SRC = {
    "盖板内腔": "MECH/board_frame_feasibility.py chains() cavity = h_outer_out − (wall+pad_thermal+air_gap+thk) · 阈值 BASE['cavity_req']=4.50 (MECH/service_port_check.py)",
    "H链": "chains() h_margin = cav_h − (wall+frame_thk+thk+air_gap+pad_thermal+wall) · 阈值 CRIT=0.60",
    "V链": "chains() v_margin = cav_v − (pcb_w+duct_v) · v_worst = v_margin − 2×TOL['fdm_part'] · 阈值 CRIT=0.60",
    "L链": "chains() l_margin = cav_l − (cell_l+pcb_l+conn_margin) · 阈值 CRIT=0.60",
    "套A孔位": "bff.holes_fit() · PIN_SET_A (P1/P2/S1/S2) · 仅乙族适用 (F30A 帧坐标)",
    "P-5净空": "bff.p5_clear() 夹具基准孔壁 → J_DEBUG 焊盘阵列最近距离 · 阈值 CRIT=0.60 · 仅乙族适用",
    "承载区外溢": "compat._fit_frame() 原位外溢 · J_SOM 400 焊盘并集 bbox vs 板框",
    "承载区框边净空": "板框边 → 承载区 bbox 边 (本闸自算) · 阈值 CRIT=0.60",
    "承载区邻近器件净空": "本闸机读最近邻 (板面实测 · X 带内) · 阈值 CRIT=0.60",
    "板顶条带净空": "板框顶边 → 承载区上沿 (本闸自算 · 实算)",
    "板重": "bff.board_weight_g() = l×w×t×1.85/1000 · 阈值 BASE['mass_total_lo']=48.90",
    "配重偏移": "承载区形心 ↔ 板框中心 二维距离 (本闸自算) · 观测项 (无机器阈值)",
    "开口末端承接": "bff.evaluate() open_end_margin_x = pcb_l − open_x1 · 观察阈 2.00 (ISS-271 §3.1)",
}


def _pick_far(base: list, mods: list):
    """在 modified 读数里挑【变化最大】的那一个 (★只用于展示·判触发用 _triggered★)。"""
    if not mods:
        return None
    if not base:
        return mods[0][0]
    b = base[0]
    best = mods[0]
    best_d = -1.0
    for m in mods:
        try:
            d = abs(float(m[0]) - float(b[0]))
        except (TypeError, ValueError):
            d = 0.0 if str(m[0]) == str(b[0]) else 1e9
        if d > best_d:
            best_d = d
            best = m
    return best[0]


def dump_crosscheck(rows: list, c1_rows: list, crit: dict) -> dict:
    """把「C1 / C3 / 共用 / 都不触发」四类用同一套机器探针算出来 (★真相页对拍表的机器来源★)。"""
    som = crit["board"]["som_union_bbox"]
    og = crit["bff"].open_geometry()
    ng = neighbor_gaps(build_neighbors(crit["board"]), build_carrier_bands(crit["board"]), 0.0,
                       1e9, 1e9)
    ctx = {"som": som, "og_x1": og["open_x1"],
           "c1_neighbor_gap": round(ng["bottom"]["gap"], 4) if ng["bottom"]["gap"] is not None else 0.0}
    out = []
    for cname, probe in CONSTRAINTS:
        for ax in AXES:
            a = ax["axis"]
            native = ax["native_thk"]
            c1_base = [_c1_probe(r, probe, ctx) for r in c1_rows
                       if r["axis"] == a and abs(r["thk"] - native) < 1e-9
                       and abs(r["x"] - ax["frame_l"]) < 1e-9 and abs(r["y"] - ax["frame_w"]) < 1e-9]
            c1_mod = [_c1_probe(r, probe, ctx) for r in c1_rows
                      if r["axis"] == a and abs(r["thk"] - native) < 1e-9
                      and (abs(r["x"] - ax["frame_l"]) > 1e-9 or abs(r["y"] - ax["frame_w"]) > 1e-9)]
            c1_hit = _triggered(c1_base, c1_mod)
            c3_base = [_c3_probe(r, probe) for r in rows
                       if r["axis"] == a and abs(r["dy"]) < 1e-9 and abs(r["thk"] - native) < 1e-9]
            c3_mod = [_c3_probe(r, probe) for r in rows
                      if r["axis"] == a and r["dy"] > 1e-9 and abs(r["thk"] - native) < 1e-9]
            c3_hit = _triggered(c3_base, c3_mod)
            cls = ("共用" if (c1_hit and c3_hit) else "C1触发" if c1_hit
                   else "C3触发" if c3_hit else "都不触发")
            out.append({
                "constraint": cname, "axis": a, "axis_cn": ax["axis_cn"],
                "c1": "是" if c1_hit else "否",
                "c3": "是" if c3_hit else "否",
                "cls": cls, "probe": probe, "src": CONSTRAINT_SRC[cname],
                "c1_base": c1_base[0][0] if c1_base else None,
                "c1_mod": _pick_far(c1_base, c1_mod),
                "c3_base": c3_base[0][0] if c3_base else None,
                "c3_mod": _pick_far(c3_base, c3_mod),
            })
    return {"schema": "iss426.constraint_crosscheck.v1", "rows": out}


# ==================================================================================================
# ★真相页机器块 dump (★给真相页作者用★)★
# ==================================================================================================
def dump_blocks(rows: list, c1_rows: list, summ: dict, crit: dict) -> str:
    out = []
    out.append("```json cal:C3_TIERS")
    out.append(json.dumps(gate_tier_block(), ensure_ascii=False, indent=1))
    out.append("```")
    out.append("")
    out.append("```json cal:CONCLUSION")
    recs = []
    for r in rows:
        recs.append([
            r["axis"], r["dy"], r["thk"], r["va"], r["vb"], r["total"],
            r["cavity"], r["cavity_margin"], r["h_margin"], r["v_margin"], r["v_worst"], r["l_margin"],
            r["weight_g"], "GREEN" if r["weight_g"] <= r["mass_lo"] + 1e-9 else "RED",
            r["carrier_y0"], r["carrier_y1"], r["carrier_ovx"], r["carrier_ovy"],
            r["top_edge_clear"], r["bot_edge_clear"], r["carrier_edge_min"],
            r["top_gap"], r["top_who"], r["bot_gap"], r["bot_who"], r["bot_band"],
            r["topstrip_clear"], r["topstrip_somarea"],
            r["cog_offset"], r["cog_dx"], r["cog_dy"],
            r["seat_uart_gap"], r["seat_debug_dx"],
            r["open_end_margin_x"], r["open_at_board_end"],
            ",".join(r["bind_a"]), ",".join(r["bind_b"]),
        ])
    blk = {"schema": "iss426.conclusion.v1",
           "fields": _ROW_FIELDS,
           "rows": recs,
           "windows": {}}
    for ax in AXES:
        a = ax["axis"]
        pa = summ["per_axis"][a]
        blk["windows"][a] = {"inc_green_dy": pa["inc_green_dy"],
                             "total_green_dy": pa["total_green_dy"],
                             "inc_max_dy": pa["inc_max_dy"]}
    out.append(json.dumps(blk, ensure_ascii=False, indent=1))
    out.append("```")
    out.append("")
    out.append("```json cal:TOPSTRIP")
    ts = {"schema": "iss426.topstrip.v1",
          "spec_from": SPEC_TOPSTRIP_FROM, "spec_to": SPEC_TOPSTRIP_TO, "spec_dy": SPEC_DY,
          "rows": []}
    for r in rows:
        if not r["native"]:
            continue
        ts["rows"].append({"axis": r["axis"], "dy": r["dy"],
                           "topstrip_clear": r["topstrip_clear"],
                           "topstrip_somarea": r["topstrip_somarea"],
                           "spec_from": SPEC_TOPSTRIP_FROM, "spec_to": SPEC_TOPSTRIP_TO})
    out.append(json.dumps(ts, ensure_ascii=False, indent=1))
    out.append("```")
    out.append("")
    out.append("```json cal:CONSTRAINT_CROSSCHECK")
    out.append(json.dumps(dump_crosscheck(rows, c1_rows, crit), ensure_ascii=False, indent=1))
    out.append("```")
    return "\n".join(out)


# ==================================================================================================
# ★反向用例 (--selftest) —— 6 条 (a)~(f) + (g) 零挂链自证, 一条不许删★
# ==================================================================================================
SBX_FILES = [
    (C1_GATE_REL, "copy"),
    ("MECH/board_frame_feasibility.py", "copy"),
    ("MECH/service_port_check.py", "copy"),
    ("MECH/check_board_frame_candidate_compat_gate.py", "copy"),
    ("HW/PCB/demo_mainboard.kicad_pcb", "copy"),
    ("HW/PCB/BOARD_FRAME_CALIBER.md", "copy"),
    ("HW/PCB/STACKUP.md", "copy"),
    ("HW/PCB/LAYOUT_FIX_SPEC.md", "copy"),
    ("HW/PCB/demo_mainboard_params.json", "copy"),
    ("state/gen_pcb_netlist_board.py", "copy"),
    (C1_PAGE_REL, "copy"),
    (PAGE_REL, "copy"),
    ("HW/netlist_v1.csv", "copy"),
    ("HW/netlist_v1_pins.csv", "copy"),
    ("HW/BOM_v1.csv", "copy"),
    (GATE_CHECK_REL, "copy"),
]


def make_sandbox(root: str, case: str) -> str:
    """建一个沙盒根 (★只落项目盘 tmp/iss426/★) —— 复制判据来源库 + 真相页 + 板文件。"""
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
    print("=" * 118)
    print("[反向用例] ISS-426 check_optionc_c3_som_shift_struct_cost.py")
    print("  ★目标: 证明本闸【真的在读判据 / 真的在读候选集 / 真的 fail-closed / "
          "真的在对拍表上 / 真的没写板 / 真的没挂链】★")
    print("=" * 118)

    def ok(cond, msg):
        if cond:
            print("  [OK ] %s" % msg)
        else:
            print("  [NG ] %s" % msg)
            errs.append(msg)
        return bool(cond)

    gate_path = os.path.join(HERE, "check_optionc_c3_som_shift_struct_cost.py")
    sandbox_root = os.path.join(root, SANDBOX_REL)

    def jrun(sbx, extra=None):
        rc, out = run_gate(gate_path, ["--root", sbx, "--json"] + (extra or []))
        try:
            data = json.loads(out)
        except Exception:                                    # noqa: BLE001
            data = {}
        return rc, out, data

    # ── 基线: 沙盒基线必须与真仓同判 (★证明沙盒可信★) ─────────────────────────
    sbx_base = make_sandbox(root, "selftest_base")
    rc0, out0, d0 = jrun(sbx_base)
    ok(rc0 == 1, "基线沙盒 rc=1 (★C3 不成立 = 现状判决, 不是闸坏★) (实测 rc=%d)" % rc0)
    ok("ALL TESTS PASS" not in out0, "基线沙盒输出里没有 ALL TESTS PASS (★--selftest 才是★)")
    ok(bool(d0) and d0.get("verdict") == "NOT_ESTABLISHED",
       "基线沙盒判决 = NOT_ESTABLISHED (★C3 在结构侧不成立★)")
    ok(bool(d0) and not d0.get("self_check_red"),
       "基线沙盒 T1~T7 全绿 (★读数可采信★) self_check_red=%s" % (d0.get("self_check_red") if d0 else "?"))
    base_rows = {r["row_id"]: r for r in (d0.get("rows") or [])}

    # ── (a) 阈值改松 ⇒ T2 该档必须从红变绿 ────────────────────────────────────
    print("\n>>> (a) 把沙盒里 service_port_check.py 的 TOL['fdm_part'] 0.30→0.10 "
          "(⇒ CRIT 0.60→0.20) ⇒ 甲族 Δy=0 档的「承载区邻近器件净空」必须从红变绿 "
          "(★证明 T2 真的在读判据阈值★)")
    sbx_a = make_sandbox(root, "selftest_a")
    spc = os.path.join(sbx_a, "MECH", "service_port_check.py")
    txt = read_text(spc)
    ok(bool(re.search(r'"fdm_part"\s*:\s*0\.30', txt)),
       "(a)0 沙盒里找得到 TOL['fdm_part'] = 0.30 这一行")
    txt2 = re.sub(r'("fdm_part"\s*:\s*)0\.30', r'\g<1>0.10', txt, count=1)
    ok(txt2 != txt, "(a)0b 沙盒里的 fdm_part 阈值确实被改松了 (★改的是沙盒副本★)")
    with open(spc, "w", encoding="utf-8") as fh:
        fh.write(txt2)
    rc_a, out_a, d_a = jrun(sbx_a)
    mut_rows = {r["row_id"]: r for r in (d_a.get("rows") or [])}
    key = "A_dy+0_t1.60"
    ok(key in base_rows and key in mut_rows, "(a)1 基线与改松后都读得到 %s 那一档" % key)
    if key in base_rows and key in mut_rows:
        ok(base_rows[key]["vb"] == "RED",
           "(a)2 基线: 该档 V-B = RED (承载区邻近器件净空 0.36 < CRIT 0.60)")
        ok(mut_rows[key]["vb"] == "GREEN",
           "(a)3 改松后: 该档 V-B = GREEN (★判据阈值改松 ⇒ 红变绿 ⇒ 证明 T2 真在读阈值★)")
        ok(base_rows[key]["bot_gap"] == mut_rows[key]["bot_gap"],
           "(a)4 净空读数本身没变 (★只有阈值变了 ⇒ 改的是判据不是数据★)")

    # ── (b) 候选集删掉一档 ⇒ T1 判红 ─────────────────────────────────────────
    print("\n>>> (b) 把闸的沙盒副本里 Δy 档删掉 6.00 ⇒ T1 必须判红 "
          "(★证明 T1 与真相页候选集是真绑定★)")
    sbx_b = make_sandbox(root, "selftest_b")
    gate_copy_b = os.path.join(sandbox_root, "selftest_b_gate.py")
    gtxt = read_text(gate_path)
    oldb = "DY_TIERS = [0.00, 2.00, 4.00, 6.00, 8.00, 10.00]"
    ok(oldb in gtxt, "(b)0 闸源码里找得到 Δy 档列表")
    gtxt2 = gtxt.replace(oldb, "DY_TIERS = [0.00, 2.00, 4.00, 8.00, 10.00]", 1)
    ok(gtxt2 != gtxt, "(b)0b 闸副本里的 Δy 档确实被删掉一档")
    with open(gate_copy_b, "w", encoding="utf-8") as fh:
        fh.write(gtxt2)
    rc_b, out_b = run_gate(gate_copy_b, ["--root", sbx_b, "--json"])
    try:
        db = json.loads(out_b)
    except Exception:                                        # noqa: BLE001
        db = {}
    ok(bool(db) and db.get("t1") and not db["t1"].get("ok"), "(b)1 T1 判红")
    ok("档位不一致" in out_b or "Δy 档位不一致" in out_b,
       "(b)2 T1 判红原因点名「档位不一致」(★不是别的红★)")
    ok(rc_b == 2, "(b)3 rc=2 (★闸自检有红 ⇒ 闸不可信★) (实测 rc=%d)" % rc_b)

    # ── (c) 库路径指到不存在的目录 ⇒ T3 判红 ─────────────────────────────────
    print("\n>>> (c) 把判据来源库根指到一个不存在的目录 ⇒ T3 必须判红 "
          "(★证明 fail-closed 真的 fail-closed, 且点名是环境问题★)")
    sbx_c = make_sandbox(root, "selftest_c")
    rc_c, out_c = run_gate(gate_path, ["--root", sbx_c, "--lib-root",
                                       os.path.join(sandbox_root, "__NO_SUCH_LIB_ISS426__")])
    ok("T3" in out_c and "RED" in out_c, "(c)1 输出里出现 T3 RED")
    ok("环境问题" in out_c and "判据问题" in out_c,
       "(c)2 T3 判红原因点名「环境问题不是判据问题」")
    ok(rc_c in (2, 3), "(c)3 rc ∈ {2,3} (★闸不可信 ⇒ 读数不许采信★) (实测 rc=%d)" % rc_c)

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
        except Exception as exc:                            # noqa: BLE001
            cblk = None
            ok(False, "(d)0b cal:CONCLUSION 解析失败: %s" % exc)
        if cblk and cblk.get("rows"):
            r0 = cblk["rows"][0]
            idx = _ROW_FIELDS.index("cavity")
            oldnum = r0[idx]
            r0[idx] = round(float(oldnum) + 1.23, 4)
            cblk["rows"][0] = r0
            newbody = json.dumps(cblk, ensure_ascii=False, indent=1)
            ptxt2 = ptxt[:mb[0].start(1)] + newbody + ptxt[mb[0].end(1):]
            with open(page_d, "w", encoding="utf-8") as fh:
                fh.write(ptxt2)
            rc_d, out_d, d_d = jrun(sbx_d)
            ok(bool(d_d) and d_d.get("t4") and not d_d["t4"].get("ok"), "(d)1 T4 判红")
            ok("T2 实算" in out_d, "(d)2 T4 判红原因点名「与 T2 实算不一致」(★结论表被改 ⇒ 抓到★)")
            ok(rc_d == 2, "(d)3 rc=2 (实测 rc=%d)" % rc_d)
        else:
            errs.append("(d)1 cal:CONCLUSION 里没有行")

    # ── (e) 约束集合对拍表里 C3 触发的一格改成「否」⇒ T5 判红 ────────────────
    print("\n>>> (e) 把沙盒里真相页 cal:CONSTRAINT_CROSSCHECK 里「C3 触发」的一格改成「否」"
          " ⇒ T5 必须判红 (★证明对拍表不是编的★)")
    sbx_e = make_sandbox(root, "selftest_e")
    page_e = os.path.join(sbx_e, PAGE_REL)
    etxt = read_text(page_e)
    me = list(re.finditer(r"```json\s+cal:CONSTRAINT_CROSSCHECK\s*\n(.*?)\n```", etxt, re.S))
    ok(len(me) == 1, "(e)0 真相页里找得到唯一一块 cal:CONSTRAINT_CROSSCHECK")
    if me:
        ebody = me[0].group(1)
        try:
            eblk = json.loads(ebody)
        except Exception as exc:                            # noqa: BLE001
            eblk = None
            ok(False, "(e)0b cal:CONSTRAINT_CROSSCHECK 解析失败: %s" % exc)
        if eblk and eblk.get("rows"):
            hit = None
            for rec in eblk["rows"]:
                if rec.get("c3") == "是" and rec.get("cls") in ("C3触发", "共用"):
                    hit = rec
                    break
            ok(hit is not None, "(e)1 对拍表里找得到一行 C3=是 的格 (★存在可被改坏的格★)")
            if hit:
                hit["c3"] = "否"
                if hit["cls"] == "共用":
                    hit["cls"] = "C1触发"
                newbody = json.dumps(eblk, ensure_ascii=False, indent=1)
                etxt2 = etxt[:me[0].start(1)] + newbody + etxt[me[0].end(1):]
                with open(page_e, "w", encoding="utf-8") as fh:
                    fh.write(etxt2)
                rc_e, out_e, d_e = jrun(sbx_e)
                ok(bool(d_e) and d_e.get("t5") and not d_e["t5"].get("ok"), "(e)2 T5 判红")
                ok("机器探针" in out_e, "(e)3 T5 判红原因点名「机器探针」(★不是别的红★)")
                ok(rc_e == 2, "(e)4 rc=2 (实测 rc=%d)" % rc_e)
        else:
            errs.append("(e)1 cal:CONSTRAINT_CROSSCHECK 里没有行")

    # ── (f) 板文件 md5 改掉 ⇒ T7 判红 (★只许在沙盒副本上做★) ────────────────
    print("\n>>> (f) 把沙盒里的板文件改掉 (★只改沙盒副本, 真板一个字节都不碰★) ⇒ T7 必须判红")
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
    rc_f, out_f, d_f = jrun(sbx_f)
    ok(bool(d_f) and d_f.get("t7") and not d_f["t7"].get("ok"), "(f)2 T7 判红")
    ok(rc_f == 2, "(f)3 rc=2 (实测 rc=%d)" % rc_f)

    # ── (g) 额外: 零挂链自证 (★本闸不许进 state/gate_check.py★) ─────────────
    print("\n>>> (g) 零挂链自证: state/gate_check.py 里不许出现本闸")
    gc = read_text(os.path.join(root, GATE_CHECK_REL))
    ok("check_optionc_c3_som_shift_struct_cost" not in gc,
       "(g)1 state/gate_check.py 里 0 处引用本闸 (★grep -c = 0★)")

    # ── (h) 额外: 顶条带口径改成规格页的 3.56/9 ⇒ T6 判红 ────────────────────
    print("\n>>> (h) 把沙盒里真相页 cal:TOPSTRIP 的结构侧净空改成规格页的「3.56」"
          " ⇒ T6 必须判红 (★证明顶条带口径这条订正是活的★)")
    sbx_h = make_sandbox(root, "selftest_h")
    page_h = os.path.join(sbx_h, PAGE_REL)
    htxt = read_text(page_h)
    mh = list(re.finditer(r"```json\s+cal:TOPSTRIP\s*\n(.*?)\n```", htxt, re.S))
    ok(len(mh) == 1, "(h)0 真相页里找得到唯一一块 cal:TOPSTRIP")
    if mh:
        hbody = mh[0].group(1)
        try:
            hblk = json.loads(hbody)
        except Exception as exc:                            # noqa: BLE001
            hblk = None
            ok(False, "(h)0b cal:TOPSTRIP 解析失败: %s" % exc)
        if hblk and hblk.get("rows"):
            hblk["rows"][0]["topstrip_clear"] = SPEC_TOPSTRIP_FROM
            newbody = json.dumps(hblk, ensure_ascii=False, indent=1)
            htxt2 = htxt[:mh[0].start(1)] + newbody + htxt[mh[0].end(1):]
            with open(page_h, "w", encoding="utf-8") as fh:
                fh.write(htxt2)
            rc_h, out_h, d_h = jrun(sbx_h)
            ok(bool(d_h) and d_h.get("t6") and not d_h["t6"].get("ok"), "(h)1 T6 判红")
            ok(rc_h == 2, "(h)2 rc=2 (实测 rc=%d)" % rc_h)
        else:
            errs.append("(h)1 cal:TOPSTRIP 里没有行")

    print()
    print("=" * 118)
    if errs:
        print("[反向用例] ❌ 不一致 (⇒ rc=2):")
        for e in errs:
            print("   ❌ %s" % e)
        print("=" * 118)
        return 2
    print("[反向用例] ✅ 一致 —— (a) 阈值改松 ⇒ T2 红→绿 · (b) 候选集删档 ⇒ T1 红 · "
          "(c) 库路径失效 ⇒ T3 红 · (d) 结论表改数 ⇒ T4 红 · (e) 对拍表改格 ⇒ T5 红 · "
          "(f) 板 md5 改 ⇒ T7 红 · (g) 零挂链自证过 · (h) 顶条带照抄 3.56 ⇒ T6 红")
    print("[反向用例] ★⇒ 没有任何一条是「改了输入还照样绿」的假闸★")
    print("=" * 118)
    print("ALL TESTS PASS")
    return 0


# ==================================================================================================
# ★主流程★
# ==================================================================================================
def run(root: str, lib_root: str, as_json: bool, dump: bool, write_logs: bool) -> int:
    before = snapshot_board_and_tables(root)
    lib = check_lib_reachable(lib_root)
    t_res = {"T1": {"ok": False, "errs": []}, "T2": {"ok": False, "errs": []},
             "T3": lib, "T4": {"ok": False, "errs": []}, "T5": {"ok": False, "errs": []},
             "T6": {"ok": False, "errs": []}, "T7": {"ok": False, "errs": []}}
    if not lib["ok"]:
        t_res["T3"]["errs"] = ["判据来源库不可达: 缺 %d 个 ⇒ %s"
                               % (len(lib["missing"]), ", ".join(lib["missing"])),
                               "★这是【环境问题】(文件缺失 / 路径不可达), 不是【判据问题】(阈值本身没有错)★"]
        t_res["T7"] = check_t7(root, before, snapshot_board_and_tables(root))
        if as_json:
            print(json.dumps({"verdict": "UNTRUSTWORTHY", "rc": 3,
                              "self_check_red": ["T3"],
                              "t3": lib}, ensure_ascii=False, indent=2))
        else:
            _hr()
            print("BOARD-OPTIONC-C3-SOM-SHIFT STRUCT COST — ISS-426 (MECH 侧) | mech-lead 2026-11-30")
            _hr()
            print("★❌ RED — T3 判红 ⇒ 判据来源库不可达 ⇒ 本闸【不可信】⇒ 读数不许采信★")
            print("  库根: %s" % lib_root)
            for r in lib["rows"]:
                print("    %-6s %-62s %s" % ("✅" if r["ok"] else "❌", r["rel"], r["why"]))
            for e in t_res["T3"]["errs"]:
                print("  · %s" % e)
            _hr()
        return 3

    try:
        crit = load_criteria(lib_root)
    except GateError as exc:
        t_res["T3"]["errs"] = [str(exc),
                               "★这是【环境问题】(判据来源库读不出来), 不是【判据问题】★"]
        if as_json:
            print(json.dumps({"verdict": "UNTRUSTWORTHY", "rc": 3,
                              "self_check_red": ["T3"], "t3": t_res["T3"]},
                             ensure_ascii=False, indent=2))
        else:
            _hr()
            print("★❌ RED — 判据来源装载失败 (环境问题): %s" % exc)
            _hr()
        return 3

    crit_crit[0] = crit["CRIT"]
    rows = compute_rows(crit)
    c1_rows = compute_c1_rows(crit)
    summ = summarize(rows)

    if dump:
        print(dump_blocks(rows, c1_rows, summ, crit))
        return 0

    try:
        page_blocks = read_page_blocks(os.path.join(root, PAGE_REL))
    except GateError as exc:
        page_blocks = {}
        t_res["T1"]["errs"] = [str(exc)]
    t_res["T1"] = check_t1(page_blocks) if page_blocks else t_res["T1"]
    t_res["T2"] = {"ok": True, "errs": [], "n_rows": len(rows),
                    "note": "T2 是实算层 (每档每条判据都出数) ⇒ 恒绿; 真伪由 T4 反查"}
    t_res["T4"] = check_t4(page_blocks, rows)
    t_res["T5"] = check_t5(page_blocks, rows, c1_rows, crit)
    t_res["T6"] = check_t6(page_blocks, rows, crit)
    after = snapshot_board_and_tables(root)
    t_res["T7"] = check_t7(root, before, after)

    self_red = [k for k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7")
                if not t_res.get(k, {}).get("ok")]
    verdict = "ESTABLISHED" if summ["established"] else "NOT_ESTABLISHED"
    rc = 2 if self_red else (0 if summ["established"] else 1)

    if as_json:
        print(json.dumps({
            "verdict": verdict, "rc": rc,
            "self_check_red": self_red,
            "t1": t_res["T1"], "t2": t_res["T2"], "t3": {"ok": t_res["T3"]["ok"]},
            "t4": t_res["T4"], "t5": t_res["T5"], "t6": t_res["T6"], "t7": t_res["T7"],
            "summary": summ, "rows": rows,
            "c1_rows": c1_rows,
        }, ensure_ascii=False, indent=2, default=str))
        return rc

    _hr()
    print("BOARD-OPTIONC-C3-SOM-SHIFT STRUCT COST — ISS-426 「板那一趟」方案 C3 (SoM 下移) 结构侧代价 | mech-lead 2026-11-30")
    _hr()
    b = crit["board"]
    print("★盘上板只读实读: Edge.Cuts %.2f × %.2f mm · 铜层 %d · 板厚 %s · %d 封装 · 形态 %s"
          % (b["edge_nominal"][0], b["edge_nominal"][1], b["copper_layer_count"],
             b["thickness"], b["footprint_count"], b["form"]))
    print("★J_SOM 承载区 (400 焊盘实体) bbox = (%.2f, %.2f)..(%.2f, %.2f) = %.2f × %.2f mm"
          % (b["som_union_bbox"][0], b["som_union_bbox"][1], b["som_union_bbox"][2], b["som_union_bbox"][3],
             b["som_union_bbox"][2] - b["som_union_bbox"][0], b["som_union_bbox"][3] - b["som_union_bbox"][1]))
    print("★承载区真源 (state/gen_pcb_netlist_board.py) = %s ⇒ 占 y %.2f..%.2f"
          % (crit["som_area"]["raw"], crit["som_area"]["y"], crit["som_area"]["y"] + crit["som_area"]["h"]))
    print("★判据来源 = 只读 import ISS-423 那一趟的闸 (阈值零漂移) · CRIT = %.2f · Δy 档 = %s"
          % (crit["CRIT"], "/".join("%g" % v for v in DY_TIERS)))
    print()
    print_table0(crit)
    print_table_tiers(crit, rows, "A")
    print_table_tiers(crit, rows, "B")
    print_table3(rows, summ, crit)
    print_table4(rows, crit)
    print_table5(t_res, rows, summ, crit)

    if write_logs:
        logdir = os.path.join(root, LOG_REL)
        os.makedirs(logdir, exist_ok=True)
        with open(os.path.join(logdir, "c3_rows.json"), "w", encoding="utf-8") as fh:
            json.dump({"verdict": verdict, "summary": summ, "rows": rows,
                       "c1_rows": c1_rows}, fh, ensure_ascii=False, indent=1, default=str)
        with open(os.path.join(logdir, "c3_rows.csv"), "w", encoding="utf-8") as fh:
            fh.write(",".join(_ROW_FIELDS) + "\n")
            for r in rows:
                fh.write(",".join(str(r.get(f, "")) for f in _ROW_FIELDS) + "\n")
        with open(os.path.join(logdir, "gate_last_run.txt"), "w", encoding="utf-8") as fh:
            fh.write("ISS-426 check_optionc_c3_som_shift_struct_cost.py\n")
            fh.write("verdict=%s rc=%d self_check_red=%s\n" % (verdict, rc, self_red))
            fh.write("t1=%s t2=%s t3=%s t4=%s t5=%s t6=%s t7=%s\n"
                     % (t_res["T1"]["ok"], t_res["T2"]["ok"], t_res["T3"]["ok"],
                        t_res["T4"]["ok"], t_res["T5"]["ok"], t_res["T6"]["ok"],
                        t_res["T7"]["ok"]))
    return rc


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=REPO_ROOT, help="树根 (默认 = 仓根)")
    ap.add_argument("--lib-root", default=None, help="判据来源库根 (默认 = --root)")
    ap.add_argument("--json", dest="as_json", action="store_true", help="机器可读")
    ap.add_argument("--dump-blocks", dest="dump", action="store_true", help="打印真相页机器块")
    ap.add_argument("--selftest", "--self-test", dest="selftest", action="store_true",
                    help="反向用例 (8 条) ⇒ 末行 ALL TESTS PASS")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.root)
    lib_root = os.path.abspath(args.lib_root) if args.lib_root else root

    if args.selftest:
        return selftest(root)
    return run(root, lib_root, args.as_json, args.dump, write_logs=(root == REPO_ROOT))


if __name__ == "__main__":
    sys.exit(main())
