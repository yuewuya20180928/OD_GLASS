# -*- coding: utf-8 -*-
"""
=================================================================================================
ISS-429 · 「板那一趟」方案 C2 (加内层 8→10 铜层 / 6→8 内层) 的【结构侧代价 + 与 C1/C3 的边界】
=================================================================================================
作者   : mech-lead (结构总工 · 带散热)
日期   : 2026-11-30
闸名   : check_optionc_c2_layer_cost.py
被测对象: C2 = ★加 2 个内层 (8 铜层 → 10 铜层 / 6 内层 → 8 内层)★ —— 板框不动 · 承载区不动 · **板厚增**

★**本闸是什么** ★
  纯查证 + 纯分析闸。**零写板** (官方板一个字节都不动) · **零落表** (网表/脚表/BOM md5 逐字不变)
  · **零改既有闸 / 零改权威表** (只读复用) · **零挂链** (本闸【不许】进 state/gate_check.py ⇒ grep -c 必须 = 0)
  · **零外发** · **不代拍** · **不自签 state/issue_log.yaml**。
  T1~T9 九条判据 + `--selftest` 八条反向用例 (a)~(h)。

★**判据来源 (★阈值零漂移 · 全部只读复用, 一个字都不改★)** ★
  本闸【不重抄阈值】。它只读 import:
    ① MECH/board_frame_feasibility.py            (chains / board_weight_g / evaluate / THICKNESS_TIERS / RHO_PCB / CRIT)
    ② MECH/service_port_check.py                 (BASE / TOL / CRIT · 阈值唯一出处)
    ③ MECH/check_board_frame_candidate_compat_gate.py (read_board / _fit_frame · 板面实测)
    ④ state/read_board_stackup.py                (read_stackup · ★叠层从板文件反读·唯一真源★)
  ⇒ **C2 的每个数与 C1/C3 用同一把尺子量出来** ⇒ §4 对拍表才有意义。

★**rc 语义** ★
  rc=0 : --selftest 全过 (末行逐字 `ALL TESTS PASS`)
  rc=1 : 裸跑 = 【闸自检全绿 + 现状判决「C2 在结构侧不成立」】 ⇒ ★这是现状判决, 不是闸坏★
  rc=2 : 【闸自检有红】(T1~T8 任一红) ⇒ ★读数不可信, 不许采信★
  rc=3 : 判据来源库不可达 (fail-closed, T3) ⇒ ★环境问题不是判据问题★

★**R1 自检口径修复 (★2026-11-30 04:1x · 机检发现 · 【非判据变更】★)** ★
  症状: main 2026-11-30 03:15 独立复核签收 ISS-429 时把判决写进 `state/issue_log.yaml`
        ⇒ 台账 md5 由 `c4f7b894…` 变成 `b65f6762…` ⇒ 本闸 T7 把【台账】当成【只读真源】钉死 md5
        ⇒ T7 永久假红 ⇒ 裸跑 rc 从 1 变 2 ⇒ ★「--selftest ⇒ ALL TESTS PASS」与「裸跑 rc=1」
        这两条已签收口径在现盘上【复现不出来】★★
  根因: ★`state/issue_log.yaml` 是【热文件】(main 持续追加派活/签收) ⇒ 把它的 md5 钉成基线是
        【结构性的错】: 任何人合法更新台账都会把闸打成假红 ⇒ 与 C1/C3 两道闸不同 (那两道不钉台账 md5)★
  修法: ★**只改这一项的比对口径**★ —— 台账从「钉死 md5 基线」改成「【本闸跑前 vs 跑后逐字比对】」
        (⇒ 本闸仍然证明自己【没写台账】, 但不再因 main 的合法更新而红) ★
        ★其余 9 个只读真源 (板框权威表 / 板参数 / STACKUP / 叠层反读器 / 判据实现 / 判据阈值出处)
          仍然逐字钉死 md5 ⇒ 零改权威表的证明力【一点没减】★
  ★**判据 / 阈值 / 派生公式 / 结论数 / 判决口径: 一行没动** ★ (★前后 `--dump-blocks` 与表 A/B 逐字对拍★
        ⇒ 机器块 md5 与表 md5 前后完全一致 · 见交卷页 §B2.4★)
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

PAGE_REL = "MECH/BOARD_ONEPASS_OPTIONC_C2_INNER_LAYER_COST.md"
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
GATE_CHECK_REL = "state/gate_check.py"
SANDBOX_REL = "tmp/iss429"
LOG_REL = "logs/iss429"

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
# ★**只读真源基线 md5 (★本闸跑完必须逐字不变 ⇒ 证明零改权威表/零改判据★)** ★
BASELINE_READONLY = {
    "HW/PCB/BOARD_FRAME_CALIBER.md": "cb5c24394dd6922e01c803483db66b4f",
    "HW/PCB/demo_mainboard_params.json": "7b2e27fb667dc863a2a6c1359745dbf1",
    "HW/PCB/STACKUP.md": "bec397aa93282977dcfa8aca5e240129",
    "HW/PCB/LAYOUT_FIX_SPEC.md": "a35b6fb064512d16e8e6e40c697f980b",
    "state/gen_pcb_netlist_board.py": "e6e7e0b36003f0a129170f5172b1381a",
    "state/issue_log.yaml": "c4f7b894fab2820f0a0437b982b3ee05",
    "state/read_board_stackup.py": "adfade933647890f7b2f989ac7934c78",
    "MECH/board_frame_feasibility.py": "048345b060834a270409f4da542de86d",
    "MECH/service_port_check.py": "db58ff6a2afc28b8bf517e3c57c56bc1",
    "MECH/check_board_frame_candidate_compat_gate.py": "21eac1460a9bda719b0434c46fb467f5",
}

# ★**热台账 (★不进 md5 钉死基线 · 改为「跑前跑后逐字比对」★)** ★
#   state/issue_log.yaml 由 main 持续追加 (派活 / 签收 / 追加块) ⇒ 它的 md5 会【合法地】变
#   ⇒ 把它的 md5 钉成基线 = 【任何人合法更新台账都会把闸打成假红】(★2026-11-30 03:15 main 签收
#     ISS-429 时亲历: 台账 md5 c4f7b894… → b65f6762… ⇒ T7 假红 ⇒ 裸跑 rc 1→2 ⇒ 已签收口径复现不出来★)
#   ⇒ 本闸对台账只证明一件事: ★【本闸跑完没有写台账】★ (跑前 vs 跑后逐字相同)
VOLATILE_LEDGER = ("state/issue_log.yaml",)

# ★**判据来源库 (★T3 fail-closed 的对象★)** ★
LIB_FILES = [
    ("MECH/board_frame_feasibility.py", "判据实现 (chains / evaluate / board_weight_g / THICKNESS_TIERS)"),
    ("MECH/service_port_check.py", "阈值唯一出处 (BASE / TOL / CRIT)"),
    ("MECH/check_board_frame_candidate_compat_gate.py", "板面实测 (read_board / _fit_frame)"),
    ("state/read_board_stackup.py", "★叠层从板文件反读 (read_stackup)★"),
    ("HW/PCB/demo_mainboard.kicad_pcb", "板面实测 (Edge.Cuts / 铜层 / 板厚 / J_SOM 承载区 / 邻近器件)"),
    ("HW/PCB/BOARD_FRAME_CALIBER.md", "帧真源 (§6 cal:FRAMES · 板厚档)"),
    ("HW/PCB/demo_mainboard_params.json", "板段参数 (板尺寸 / 层数 / 板厚)"),
    ("HW/PCB/STACKUP.md", "层数真源 (从板文件反读)"),
    ("HW/PCB/LAYOUT_FIX_SPEC.md", "方案 C 原文 (C1 / C2 / C3 / C4 · ★C2 的层数 4→6 冲突口径★)"),
    ("state/gen_pcb_netlist_board.py", "★SOM_AREA 承载区真源 (x,y,w,h)★"),
    ("state/issue_log.yaml", "★台账 ISS-126 (板厚档位 ⇒ 检修口净空)· 只读★"),
    (PAGE_REL, "本单真相页 (T1 候选集 / T4 结论 / T6 ISS-126 联动 / T8 SOM_AREA 冲突登记)"),
]

# ★**板厚档 (★tier 来源逐档可追 · axis=None = 两轴共用★)** ★
#   T041 → 台账 ISS-126 desc 的四档之一 (0.41)
#   T080 → MECH/board_frame_feasibility.py THICKNESS_TIERS[0] (4 层旧口径, ISS-206 已标作废)
#   T100 → THICKNESS_TIERS[1] (6 层现行 = 乙族 F30A)
#   T122 → THICKNESS_TIERS[2] (ISS-122/126 四档之一)
#   T160 → THICKNESS_TIERS[3] (盘上台架板实测, 8 铜层) ★两轴的【C2 之前基线】★
# ★**C2 专属新档 (axis 专属 · 加 2 内层后的落点)** ★
#   甲 T205 → 板文件反读材料体系 (PR2116 0.1052 / FR4 0.3271) 对称外推 ⇒ 2.0484
#   甲 T116 → 同材料体系【绝对下界】(9 片全预浸料 + 铜) ⇒ 1.1608 (★板厂 DFM 域·本单只给界★)
#   乙 T147 → 乙族基线 1.00 + 同材料体系对称增量 ⇒ 1.4683 (★乙板无板文件 ⇒ [0数据] 域★)
#   乙 T125 → 乙族基线 1.00 + 【最小增量】(+2 内层铜 + 2 片最薄介质) ⇒ 1.2464 (★下界★)
TIERS = [
    {"tier": "T041", "t": 0.41, "cu": None, "inner": None, "new": False, "axis": None,
     "why": "ISS-122/ISS-126 板厚四档之一 (台账 desc 逐字: 板厚 0.41mm → 净空 5.29)",
     "src": "state/issue_log.yaml:5891 (ISS-126 desc)"},
    {"tier": "T080", "t": 0.80, "cu": 4, "inner": 2, "new": False, "axis": None,
     "why": "4 层旧口径 (ISS-206 依 MECH/BOARD_GEOM_30MM.md §1 已标作废)",
     "src": "MECH/board_frame_feasibility.py:135 (THICKNESS_TIERS[0])"},
    {"tier": "T100", "t": 1.00, "cu": 6, "inner": 4, "new": False, "axis": None,
     "why": "6 层现行 (乙族 F30A 60×30 产品内板)",
     "src": "MECH/board_frame_feasibility.py:136 + HW/PCB/BOARD_FRAME_CALIBER.md §6 cal:FRAMES F30A"},
    {"tier": "T122", "t": 1.22, "cu": None, "inner": None, "new": False, "axis": None,
     "why": "ISS-122/ISS-126 板厚四档之一 (项目内无现役板用此档)",
     "src": "MECH/board_frame_feasibility.py:137"},
    {"tier": "T160", "t": 1.60, "cu": 8, "inner": 6, "new": False, "axis": None,
     "why": "★现役 demo 台架板实测 (板文件 general/thickness 1.6, 8 铜层) ★两轴 C2 之前的基线★",
     "src": "MECH/board_frame_feasibility.py:138 + HW/PCB/demo_mainboard_params.json board"},
    {"tier": "T205", "t": None, "cu": 10, "inner": 8, "new": True, "axis": "A",
     "why": "★C2 甲轴落点: 10 铜层 / 8 内层 · 板文件反读材料体系对称外推",
     "src": "★本单派生 (板文件反读材料体系 · 真相页 §1.2)"},
    {"tier": "T116", "t": None, "cu": 10, "inner": 8, "new": True, "axis": "A",
     "why": "★C2 甲轴【同材料体系绝对下界】(10 铜层 · 9 片全预浸料 0.1052 + 铜 0.214) · 归板厂 DFM 域",
     "src": "★本单推算下界 (同材料体系最省叠层)"},
    {"tier": "T147", "t": None, "cu": 8, "inner": 6, "new": True, "axis": "B",
     "why": "★C2 乙轴落点: 8 铜层 / 6 内层 · 乙族基线 1.00 + 同材料体系对称增量 (★乙板无板文件 ⇒ [0数据] 域★)",
     "src": "★本单派生 (板文件反读材料体系套到乙族基线)"},
    {"tier": "T125", "t": None, "cu": 8, "inner": 6, "new": True, "axis": "B",
     "why": "★C2 乙轴【最小增量下界】(1.00 + 2 内层铜 0.036 + 2 片最薄介质 0.2104)",
     "src": "★本单推算下界 (同材料体系最省叠层)"},
]

AXES = [
    {"axis": "A", "axis_cn": "甲", "fid": "A_B160x100", "base_fid": "B160x100",
     "name": "甲族 · 台架板族 (160.00×100.00)",
     "frame_l": 160.00, "frame_w": 100.00,
     "native_layers": 8, "native_thk": 1.60, "pinset_applicable": False,
     "c2_cu": 10, "c2_inner": 8,
     "why": ("★C2 的规格原文针对现役台架板 (160×100 / 8 铜层 / 6 内层) ⇒ 加 2 内层 = 10 铜层 / 8 内层★")},
    {"axis": "B", "axis_cn": "乙", "fid": "B_F30A", "base_fid": "F30A",
     "name": "乙族 · 产品内板族 (60.00×30.00)",
     "frame_l": 60.00, "frame_w": 30.00,
     "native_layers": 6, "native_thk": 1.00, "pinset_applicable": True,
     "c2_cu": 8, "c2_inner": 6,
     "why": ("★上位轴若答乙 ⇒ 6→8 铜层 / 4→6 内层 (乙板无板文件 ⇒ 叠层 [0数据] ⇒ 本单只给界)★")},
]

# ★**判红顺序 (binding 字段用, 顺序即「先断哪条」★)** ★
BIND_ORDER = ["盖板内腔", "H链", "V链", "L链", "套A孔位", "P-5净空", "板重"]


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
    if not os.path.isfile(path):
        return {"md5": None, "size": None, "mtime": None, "missing": True}
    stt = os.stat(path)
    return {"md5": md5_file(path), "size": stt.st_size,
            "mtime": datetime.datetime.fromtimestamp(stt.st_mtime).strftime("%Y-%m-%d %H:%M:%S.%f")}


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def load_module(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tier_id(axis: str, tier: str) -> str:
    return "%s_%s" % (axis, tier)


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
    spc_path = os.path.join(lib_root, "MECH", "service_port_check.py")
    stk_path = os.path.join(lib_root, "state", "read_board_stackup.py")
    board_path = os.path.join(lib_root, BOARD_REL)
    for p in (bff_path, cmp_path, spc_path, stk_path, board_path):
        if not os.path.isfile(p):
            raise GateError("判据来源库不可达 (环境问题, 不是判据问题): %s" % p)
    bff = load_module(bff_path, "bff_readonly_iss429")
    compat = load_module(cmp_path, "compat_readonly_iss429")
    spc = load_module(spc_path, "spc_readonly_iss429")
    stk = load_module(stk_path, "stk_readonly_iss429")
    try:
        board = compat.read_board(board_path)
    except Exception as exc:                       # noqa: BLE001
        raise GateError("板面实读失败 (环境问题): %s" % exc)
    try:
        st = stk.read_stackup(board_path)
    except Exception as exc:                       # noqa: BLE001
        raise GateError("叠层反读失败 (环境问题): %s" % exc)
    if not st.get("found") or not st.get("n_copper"):
        raise GateError("板文件读不到叠层 (环境问题)")

    gen_text = read_text(os.path.join(lib_root, "state", "gen_pcb_netlist_board.py"))
    m = re.search(r"^SOM_AREA\s*=\s*\(([^)]*)\)", gen_text, re.M)
    if not m:
        raise GateError("state/gen_pcb_netlist_board.py 里读不到 SOM_AREA 真源 (环境问题)")
    nums = [float(v) for v in re.findall(r"[-+]?\d*\.?\d+", m.group(1))]
    if len(nums) != 4:
        raise GateError("SOM_AREA 不是 4 元组 (x,y,w,h): %r" % (nums,))

    BASE = dict(bff.BASE)
    return {
        "lib_root": lib_root,
        "bff": bff, "compat": compat, "spc": spc, "stk": stk,
        "BASE": BASE, "TOL": dict(bff.TOL), "CRIT": bff.CRIT,
        "RHO_PCB": bff.RHO_PCB, "THICKNESS_TIERS": bff.THICKNESS_TIERS,
        "board": board, "stackup": st,
        "params": json.loads(read_text(os.path.join(lib_root, "HW", "PCB", "demo_mainboard_params.json"))),
        "stackup_text": read_text(os.path.join(lib_root, "HW", "PCB", "STACKUP.md")),
        "layout_text": read_text(os.path.join(lib_root, "HW", "PCB", "LAYOUT_FIX_SPEC.md")),
        "caliber_text": read_text(os.path.join(lib_root, "HW", "PCB", "BOARD_FRAME_CALIBER.md")),
        "issue_log_text": read_text(os.path.join(lib_root, "state", "issue_log.yaml")),
        "som_area": {"x": nums[0], "y": nums[1], "w": nums[2], "h": nums[3],
                     "x0": nums[0], "x1": nums[0] + nums[2],
                     "y0": nums[1], "y1": nums[1] + nums[3],
                     "raw": "SOM_AREA = (%g, %g, %g, %g)" % tuple(nums),
                     "src": "state/gen_pcb_netlist_board.py"},
    }


# ==================================================================================================
# ★C2 叠层增量派生 (★从板文件反读的材料体系外推 · 阈值零自造★)★
# ==================================================================================================
def derive_c2(crit: dict) -> dict:
    st = crit["stackup"]
    BASE = crit["BASE"]
    h_outer_out = float(BASE["h_outer_out"])
    wall = float(BASE["wall"])
    pad_thermal = float(BASE["pad_thermal"])
    air_gap = float(BASE["air_gap"])
    cand = float(BASE["cavity_req"])
    cu = {c["name"]: float(c["thickness"]) for c in st["copper"] if c["thickness"]}
    diel = [(d["name"], float(d["thickness"]), d["material"]) for d in st["dielectrics"] if d["thickness"]]
    n_cu = int(st["n_copper"])
    cu_sum = round(sum(cu.values()), 6)
    di_sum = round(sum(d[1] for d in diel), 6)
    cur_total = round(cu_sum + di_sum, 6)

    # 内层铜厚 = 所有 In*.Cu 的唯一值 (取第一个)
    inner_cu_vals = sorted({v for k, v in cu.items() if k.startswith("In")})
    if len(inner_cu_vals) != 1:
        raise GateError("内层铜厚不唯一 (判据来源库异常): %r" % inner_cu_vals)
    inner_cu = inner_cu_vals[0]
    outer_cu = cu.get("F.Cu")

    # 介质材料 → 厚度表 (PR2116 预浸料 / FR4 芯板)
    prepreg = sorted({round(d[1], 6) for d in diel if d[2] == "PR2116"})
    core = sorted({round(d[1], 6) for d in diel if d[2] == "FR4"})
    if len(prepreg) != 1 or len(core) != 1:
        raise GateError("介质材料/厚度不唯一 (判据来源库异常): prepreg=%r core=%r" % (prepreg, core))
    p_thk, c_thk = prepreg[0], core[0]

    # 现有介质序列 (P/C 交替, 两端 P) —— 验证对称性
    seq = ["P" if d[2] == "PR2116" else "C" for d in diel]
    if seq != ["P" if s == "P" else "C" for s in seq]:
        raise GateError("介质序列读不出 (环境问题)")
    sym_ok = seq == seq[::-1]
    alt_ok = all(seq[i] != seq[i + 1] for i in range(len(seq) - 1))

    # 加 2 内层 ⇒ 铜层 +2 ⇒ 介质层 +2 ⇒ 对称交替外推 ⇒ 恰 +1 片预浸料 +1 片芯板
    n_cu_new = n_cu + 2
    n_inner_new = n_cu_new - 2
    n_diel_new = n_cu_new - 1
    diel_new_sum = round(di_sum + p_thk + c_thk, 6)
    cu_new_sum = round(cu_sum + 2 * inner_cu, 6)
    total_new = round(diel_new_sum + cu_new_sum, 6)
    delta_total = round(total_new - cur_total, 6)

    # 绝对下界: 同材料体系最省叠层 (9 片全预浸料 + 铜)
    floor_diel = round(n_diel_new * p_thk, 6)
    floor_cu = round(2 * outer_cu + n_inner_new * inner_cu, 6)
    total_floor = round(floor_diel + floor_cu, 6)

    # 最小增量 (只加 2 内层铜 + 2 片最薄介质 ⇒ 增量下界)
    min_delta = round(2 * inner_cu + 2 * p_thk, 6)
    # 对称增量 (同材料体系: +1 片预浸料 +1 片芯板 + 2 内层铜)
    sym_delta = round(p_thk + c_thk + 2 * inner_cu, 6)

    return {
        "n_copper": n_cu, "n_inner": n_cu - 2,
        "cu": cu, "dielectrics": diel, "diel_seq": seq,
        "diel_symmetric": sym_ok, "diel_alternating": alt_ok,
        "cu_sum": cu_sum, "di_sum": di_sum, "current_total": cur_total,
        "board_general_thickness": crit["board"]["thickness"],
        "inner_cu": inner_cu, "outer_cu": outer_cu,
        "prepreg_thk": p_thk, "core_thk": c_thk,
        "n_copper_new": n_cu_new, "n_inner_new": n_inner_new, "n_dielectric_new": n_diel_new,
        "dielectric_new_sum": diel_new_sum, "cu_new_sum": cu_new_sum,
        "total_new": total_new, "delta_total": delta_total,
        "total_floor": total_floor, "floor_diel": floor_diel, "floor_cu": floor_cu,
        "min_delta": min_delta, "sym_delta": sym_delta,
        "thinnest_dielectric": min(p_thk, c_thk),
        # 净空 4.50 硬要求 ⇒ 板厚上限; 加内层的【增量预算】
        "t_max_for_cavity": round((h_outer_out - wall - pad_thermal - air_gap) - cand, 6),
    }


# ==================================================================================================
# ★T2 · 逐档结构判据 (★2 轴 × 7 档 (含下界档) = 14 档★)★
# ==================================================================================================
def tier_list(c2: dict, axis: str) -> list:
    """★逐轴的板厚档清单 (★axis 专属档的板厚在本轴现役板厚上按 C2 增量推出★)"""
    base_thk = {"A": 1.60, "B": 1.00}[axis]     # ★cal:FRAMES 的两轴现役板厚★
    out = []
    for t in TIERS:
        if t["axis"] is not None and t["axis"] != axis:
            continue
        d = dict(t)
        if d["t"] is None:
            if axis == "A":
                d["t"] = c2["total_new"] if d["tier"] == "T205" else c2["total_floor"]
            else:
                d["t"] = (round(base_thk + c2["sym_delta"], 4) if d["tier"] == "T147"
                          else round(base_thk + c2["min_delta"], 4))
        out.append(d)
    return out


def compute_rows(crit: dict, vb: dict) -> list:
    bff = crit["bff"]
    BASE = crit["BASE"]
    CRIT = crit["CRIT"]
    c2 = crit["c2"]
    mass_lo = float(BASE["mass_total_lo"])
    h_outer_out = float(BASE["h_outer_out"])
    wall = float(BASE["wall"])
    pad_thermal = float(BASE["pad_thermal"])
    air_gap = float(BASE["air_gap"])
    # 检修口净空 = h_outer_out − (wall + pad_thermal + air_gap + t)
    clear_offset = round(h_outer_out - wall - pad_thermal - air_gap, 6)
    cand = float(BASE["cavity_req"])

    rows = []
    for ax in AXES:
        L, W = ax["frame_l"], ax["frame_w"]
        tiers = tier_list(c2, ax["axis"])
        for tier in tiers:
            t = float(tier["t"])
            frame = {"fid": "%s_%s" % (ax["fid"], tier["tier"]),
                     "name": "%s %s" % (ax["name"], tier["tier"]),
                     "pcb_l": L, "pcb_w": W,
                     "native_layers": ax["native_layers"], "native_thk": ax["native_thk"],
                     "pinset_applicable": ax["pinset_applicable"]}
            r = bff.evaluate(frame, ax["native_layers"], t)
            clr = round(clear_offset - t, 6)
            w_g = r["weight_g"]
            bind = []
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
                if tag not in bind:
                    bind.append(tag)
            if w_g > mass_lo + 1e-9 and "板重" not in bind:
                bind.append("板重")
            bind = [x for x in BIND_ORDER if x in bind]
            # ★V-B 装载侧: 与板厚无关 (只加厚不扩面) ⇒ 逐档逐字不变★
            vbv = vb["verdict"][ax["axis"]]
            rows.append({
                "row_id": tier_id(ax["axis"], tier["tier"]),
                "axis": ax["axis"], "axis_cn": ax["axis_cn"], "fid": ax["fid"],
                "tier": tier["tier"], "t": t, "cu": tier["cu"], "inner": tier["inner"],
                "new_tier": bool(tier["new"]), "why": tier["why"], "src": tier["src"],
                "cavity": round(r["cavity"], 4), "cavity_margin": round(r["cavity_margin"], 4),
                "clearance": round(clr, 4), "clearance_margin": round(clr - cand, 4),
                "clearance_ok": bool(clr >= cand - 1e-9),
                "h_margin": round(r["h_margin"], 4),
                # ★石墨片口径: bff.chains() 的 graphite 缺省 = 0 ⇒ evaluate() 不带石墨 ⇒ 这里显式补上
                #   (★GRAPHITE_T 是只读真源的常量, 不是本闸自造★)
                "h_margin_graphite": round(r["h_margin"] - float(bff.GRAPHITE_T), 4),
                "v_margin": round(r["v_margin"], 4), "v_worst": round(r["v_worst"], 4),
                "l_margin": round(r["l_margin"], 4),
                "weight_g": round(w_g, 4), "weight_ok": bool(w_g <= mass_lo + 1e-9),
                "holes_fit": (None if not ax["pinset_applicable"] else bool(r["holes"]["all_fit"])),
                "p2_gap": (None if not ax["pinset_applicable"] else round(r["p5"]["p2_gap"], 4)),
                "s2_gap": (None if not ax["pinset_applicable"] else round(r["p5"]["s2_gap"], 4)),
                "open_end_margin_x": round(r["open_end_margin_x"], 4),
                "open_at_board_end": bool(r["open_at_board_end"]),
                "bind": bind, "va": "GREEN" if not bind else "RED",
                "vb": vbv["verdict"], "vb_bind": vbv["bind"],
                "total": "GREEN" if (not bind and vbv["verdict"] == "GREEN") else "RED",
                "pcb_l": L, "pcb_w": W,
                "native": bool(r["native"]),
            })
    return rows


# ==================================================================================================
# ★V-B 装载侧读数 (★加内层只加厚不扩面 ⇒ 逐字不变★)★
# ==================================================================================================
def compute_vb(crit: dict) -> dict:
    compat = crit["compat"]
    board = crit["board"]
    som = board["som_union_bbox"]
    if som is None:
        raise GateError("板面读不到 J_SOM 承载区 (环境问题)")
    pad = board.get("pad_union_bbox")
    if pad is None:
        raise GateError("板面读不到占位并集 (环境问题)")
    fit_a = compat._fit_frame(160.0, 100.0, som)
    fit_b = compat._fit_frame(60.0, 30.0, som)
    pad_a = compat._fit_frame(160.0, 100.0, pad)
    pad_b = compat._fit_frame(60.0, 30.0, pad)

    def _axis_verdict(f_car, f_pad):
        bind = []
        if f_car["overflow_x"] > 1e-9 or f_car["overflow_y"] > 1e-9:
            bind.append("承载区外溢")
        if f_pad["overflow_x"] > 1e-9 or f_pad["overflow_y"] > 1e-9:
            bind.append("占位并集外溢")
        return {
            "carrier_overflow_x": round(f_car["overflow_x"], 4),
            "carrier_overflow_y": round(f_car["overflow_y"], 4),
            "pad_overflow_x": round(f_pad["overflow_x"], 4),
            "pad_overflow_y": round(f_pad["overflow_y"], 4),
            "verdict": "GREEN" if not bind else "RED",
            "bind": bind,
        }

    return {
        "carrier_x0": round(som[0], 4), "carrier_y0": round(som[1], 4),
        "carrier_x1": round(som[2], 4), "carrier_y1": round(som[3], 4),
        "carrier_w": round(som[2] - som[0], 4), "carrier_h": round(som[3] - som[1], 4),
        "pad_x0": round(pad[0], 4), "pad_y0": round(pad[1], 4),
        "pad_x1": round(pad[2], 4), "pad_y1": round(pad[3], 4),
        "overflow_x_A": round(fit_a["overflow_x"], 4), "overflow_y_A": round(fit_a["overflow_y"], 4),
        "overflow_x_B": round(fit_b["overflow_x"], 4), "overflow_y_B": round(fit_b["overflow_y"], 4),
        "pad_overflow_x_A": round(pad_a["overflow_x"], 4),
        "pad_overflow_y_A": round(pad_a["overflow_y"], 4),
        "pad_overflow_x_B": round(pad_b["overflow_x"], 4),
        "pad_overflow_y_B": round(pad_b["overflow_y"], 4),
        "topstrip_clear_A": round(som[1], 4),
        "verdict": {"A": _axis_verdict(fit_a, pad_a), "B": _axis_verdict(fit_b, pad_b)},
        "note": "★加内层只加厚不扩面 ⇒ 承载区 bbox 与板框关系逐字不变 ⇒ V-B 判据不受 C2 影响",
    }


# ==================================================================================================
# ★Q3 · SOM_AREA 真源框 vs TP_CSI_* 焊盘带 (★结构侧影响核对·只登记不修★)★
# ==================================================================================================
def compute_som_conflict(crit: dict) -> dict:
    board = crit["board"]
    sa = crit["som_area"]
    tp = []
    for fp in board["footprints"]:
        ref = fp.get("ref") or ""
        if not ref.startswith("TP_CSI"):
            continue
        pads = fp.get("pads_abs") or []
        if not pads:
            continue
        tp.append({"ref": ref,
                    "x0": round(min(min(p[0], p[2]) for p in pads), 4),
                    "x1": round(max(max(p[0], p[2]) for p in pads), 4),
                    "y0": round(min(min(p[1], p[3]) for p in pads), 4),
                    "y1": round(max(max(p[1], p[3]) for p in pads), 4)})
    tp.sort(key=lambda r: r["ref"])
    som = board["som_union_bbox"]
    band_y0 = min(r["y0"] for r in tp) if tp else None
    band_y1 = max(r["y1"] for r in tp) if tp else None
    out = {
        "som_area_raw": sa["raw"], "som_area_src": sa["src"],
        "som_area_x0": sa["x0"], "som_area_x1": sa["x1"],
        "som_area_y0": sa["y0"], "som_area_y1": sa["y1"],
        "measured_carrier_y1": round(som[3], 4),
        "measured_carrier_x0": round(som[0], 4), "measured_carrier_x1": round(som[2], 4),
        "tp_csi_n": len(tp), "tp_csi_band_y0": band_y0, "tp_csi_band_y1": band_y1,
        "tp_csi_pads": tp,
        "overlap_truth_vs_tp": (round(sa["y1"] - band_y0, 4) if band_y0 is not None else None),
        "gap_measured_vs_tp": (round(band_y0 - som[3], 4) if band_y0 is not None else None),
        "truth_overclaim_y_bottom": round(sa["y1"] - som[3], 4),
        "truth_overclaim_y_top": round(som[1] - sa["y0"], 4),
        "truth_overclaim_x_left": round(som[0] - sa["x0"], 4),
        "truth_overclaim_x_right": round(sa["x1"] - som[2], 4),
        "som_area_is_copper": False,
        "som_area_note": "★SOM_AREA 只作装配参考 (画在 F.Fab 层), 不是铜 (state/gen_pcb_netlist_board.py:1043 注释)★",
        "skeleton_graphite_note": ("★骨架 (frame_thk 1.00) 与石墨片 (GRAPHITE_T 0.30) 是 H 向 (厚度向) 整板层 "
                                   "(XY 投影与板同长同宽 X∈[0,160]×Y∈[0,100], MECH/skeleton_section_check.py:204) "
                                   "⇒ 与板面 Y 向的 1.25mm 条带无干涉关系 ⇒ 结构侧影响 = 0★"),
        "disposition": "★只登记 · 不修 (★归 ISS-430 owner=hw-lead 的改板那一趟·本单不改 state/gen_pcb_netlist_board.py★)",
    }
    return out


# ==================================================================================================
# ★真相页机器块解析 (★T1 / T4 / T6 / T8★)★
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


def gate_tier_block(c2: dict) -> dict:
    tiers = []
    for ax in ("A", "B"):
        for t in tier_list(c2, ax):
            tiers.append({"axis": ax, "tier": t["tier"], "t": round(float(t["t"]), 4),
                          "cu": t["cu"], "inner": t["inner"], "new": bool(t["new"]),
                          "why": t["why"], "src": t["src"]})
    return {
        "schema": "iss429.c2_tiers.v1",
        "tiers": tiers,
        "axes": [{"axis": a["axis"], "axis_cn": a["axis_cn"], "base_fid": a["base_fid"],
                  "frame_l": a["frame_l"], "frame_w": a["frame_w"],
                  "native_layers": a["native_layers"], "native_thk": a["native_thk"],
                  "c2_cu": a["c2_cu"], "c2_inner": a["c2_inner"],
                  "pinset_applicable": bool(a["pinset_applicable"]), "why": a["why"]}
                 for a in AXES],
        "c2_derivation": {
            "n_copper": c2["n_copper"], "n_inner": c2["n_inner"],
            "cu_sum": c2["cu_sum"], "di_sum": c2["di_sum"],
            "current_total": c2["current_total"],
            "n_copper_new": c2["n_copper_new"], "n_inner_new": c2["n_inner_new"],
            "n_dielectric_new": c2["n_dielectric_new"],
            "dielectric_new_sum": c2["dielectric_new_sum"], "cu_new_sum": c2["cu_new_sum"],
            "total_new": c2["total_new"], "delta_total": c2["delta_total"],
            "total_floor": c2["total_floor"], "min_delta": c2["min_delta"],
            "sym_delta": c2["sym_delta"], "thinnest_dielectric": c2["thinnest_dielectric"],
            "t_max_for_cavity": c2["t_max_for_cavity"],
            "inner_cu": c2["inner_cu"], "outer_cu": c2["outer_cu"],
            "prepreg_thk": c2["prepreg_thk"], "core_thk": c2["core_thk"],
            "diel_seq": c2["diel_seq"],
            "diel_symmetric": c2["diel_symmetric"], "diel_alternating": c2["diel_alternating"],
            "conflict_caliber_registered": True,
            "conflict_caliber": ("★规格页 LAYOUT_FIX_SPEC.md §方案C 的 C2 行写「层数 4 → 6 (加 2 个内层)」, "
                                 "但板文件实测 = 8 铜层 / 6 内层 ⇒ 「4→6」这个数与板面不符 ⇒ "
                                 "★正确口径 = 加内层 (现 6 内层 → 8 内层 / 8 铜层 → 10 铜层)★ "
                                 "(★冲突口径已登记·规格页一个字没改★)"),
        },
    }


# ---- T1 ----
def check_t1(page_blocks: dict, c2: dict) -> dict:
    errs = []
    if "C2_TIERS" not in page_blocks:
        return {"ok": False, "errs": ["真相页缺机器块 cal:C2_TIERS (★候选集没有绑定对象⇒不可信★)"]}
    page = page_blocks["C2_TIERS"]
    mine = gate_tier_block(c2)
    if page.get("schema") != mine["schema"]:
        errs.append("schema 不一致: 真相页 %r vs 闸内 %r" % (page.get("schema"), mine["schema"]))
    pt = page.get("tiers") or []
    mt = mine["tiers"]
    if len(pt) != len(mt):
        errs.append("档位数不一致: 真相页 %d vs 闸内 %d" % (len(pt), len(mt)))
    for i, m in enumerate(mt):
        if i >= len(pt):
            errs.append("真相页缺档 %s" % m["tier"])
            continue
        p = pt[i]
        if p.get("tier") != m["tier"]:
            errs.append("第 %d 档的 tier 不一致: 真相页 %r vs 闸内 %r" % (i, p.get("tier"), m["tier"]))
            continue
        if abs(float(p.get("t", -1)) - float(m["t"])) > 1e-4:
            errs.append("%s 的板厚不一致: 真相页 %r vs 闸内 %r" % (m["tier"], p.get("t"), m["t"]))
        if p.get("cu") != m["cu"] or p.get("inner") != m["inner"]:
            errs.append("%s 的层数口径不一致: 真相页 %r/%r vs 闸内 %r/%r"
                        % (m["tier"], p.get("cu"), p.get("inner"), m["cu"], m["inner"]))
        if bool(p.get("new")) != bool(m["new"]):
            errs.append("%s 的 new 标记不一致" % m["tier"])
        if p.get("src") != m["src"]:
            errs.append("%s 的出处不一致 (★出处必须逐字一致★)" % m["tier"])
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
        for k in ("native_layers", "c2_cu", "c2_inner"):
            if int(p.get(k, -1)) != int(m[k]):
                errs.append("轴 %s 的 %s 不一致" % (m["axis"], k))
        if bool(p.get("pinset_applicable")) != bool(m["pinset_applicable"]):
            errs.append("轴 %s 的 pinset_applicable 不一致" % m["axis"])
    pd = page.get("c2_derivation") or {}
    md = mine["c2_derivation"]
    for k in ("n_copper", "n_copper_new", "n_inner_new", "n_dielectric_new",
              "current_total", "total_new", "total_floor", "min_delta"):
        if k in pd and abs(float(pd[k]) - float(md[k])) > 1e-4:
            errs.append("c2_derivation.%s 不一致: 真相页 %r vs 闸内 %r" % (k, pd[k], md[k]))
    for k in ("total_new", "delta_total", "total_floor", "min_delta"):
        if k not in pd:
            errs.append("c2_derivation 缺 %s" % k)
    return {"ok": not errs, "errs": errs}


# ---- T4 ----
_ROW_FIELDS = [
    "axis", "tier", "t", "cu", "inner", "new_tier",
    "cavity", "cavity_margin", "clearance", "clearance_margin", "clearance_ok",
    "h_margin", "h_margin_graphite", "v_margin", "v_worst", "l_margin",
    "weight_g", "weight_ok", "holes_fit", "p2_gap", "s2_gap",
    "open_end_margin_x", "open_at_board_end", "va", "vb", "total", "bind", "why", "src",
]


def _cmp_field(name, want, got) -> bool:
    if name in ("t", "cavity", "cavity_margin", "clearance", "clearance_margin",
                "h_margin", "h_margin_graphite", "v_margin", "v_worst", "l_margin", "weight_g"):
        try:
            return abs(float(want) - float(got)) <= 1e-4
        except (TypeError, ValueError):
            return False
    if name in ("cu", "inner"):
        return (want is None and got is None) or str(want) == str(got)
    if name in ("new_tier", "clearance_ok", "weight_ok", "open_at_board_end"):
        return bool(want) == bool(got)
    if name in ("va", "vb", "total"):
        return str(want) == str(got)
    if name == "bind":
        w = ",".join(want) if isinstance(want, (list, tuple)) else str(want)
        g = ",".join(got) if isinstance(got, (list, tuple)) else str(got)
        return w == g
    return str(want) == str(got)


def check_t4(page_blocks: dict, rows: list) -> dict:
    errs = []
    if "CONCLUSION" not in page_blocks:
        return {"ok": False, "errs": ["真相页缺机器块 cal:CONCLUSION (★结论没有绑定对象⇒不可信★)"],
                "n_declared": 0, "n_rows": len(rows)}
    blk = page_blocks["CONCLUSION"]
    if blk.get("schema") != "iss429.conclusion.v1":
        errs.append("cal:CONCLUSION schema 不一致: %r" % blk.get("schema"))
    declared = blk.get("rows") or []
    by_id = {r["row_id"]: r for r in rows}
    seen = set()
    for rec in declared:
        if not isinstance(rec, list) or len(rec) != len(_ROW_FIELDS):
            errs.append("cal:CONCLUSION 有行字段数不是 %d: %r" % (len(_ROW_FIELDS), rec))
            continue
        d = dict(zip(_ROW_FIELDS, rec))
        rid = "%s_%s" % (d["axis"], d["tier"])
        if rid in seen:
            errs.append("cal:CONCLUSION 有重复行: %s" % rid)
            continue
        seen.add(rid)
        row = by_id.get(rid)
        if row is None:
            errs.append("cal:CONCLUSION 有闸内不存在的行: %s" % rid)
            continue
        for f in _ROW_FIELDS:
            got = row.get(f)
            want = d.get(f)
            if got is None:
                got = ""
            if want is None:
                want = ""
            if not _cmp_field(f, want, got):
                errs.append("cal:CONCLUSION %s 的 %s = %r, 但 T2 实算 = %r" % (rid, f, want, got))
    missing = sorted(set(by_id) - seen)
    for rid in missing[:20]:
        errs.append("T2 实算有行但 cal:CONCLUSION 没登记: %s" % rid)
    if len(missing) > 20:
        errs.append("... 另有 %d 行未登记" % (len(missing) - 20))
    # —— 判决自守: C2 在结构侧是否成立 (由实算窗口重算, 不许写死) ——
    win = blk.get("windows") or {}
    for axis in ("A", "B"):
        if axis not in win:
            errs.append("cal:CONCLUSION 缺 windows[%s]" % axis)
            continue
        decl = win[axis]
        if not isinstance(decl, dict):
            errs.append("windows[%s] 不是对象" % axis)
            continue
        for key, want_field in (("va_green_tiers", "va"), ("total_green_tiers", "total")):
            calc = sorted({r["tier"] for r in rows if r["axis"] == axis
                           and (r[want_field] == "GREEN")})
            got = sorted(decl.get(key) or [])
            if got != calc:
                errs.append("windows[%s].%s 与 T2 实算不一致: 声明 %s vs 实算 %s"
                            % (axis, key, got, calc))
        # —— C2 专属窗口 (★只认加内层后的新档, 不许拿旧档充数★) ——
        c2_sub = [r for r in rows if r["axis"] == axis and r["new_tier"]]
        for key, want_field in (("c2_va_green_tiers", "va"), ("c2_total_green_tiers", "total"),
                                ("c2_clearance_green_tiers", "clearance_ok")):
            if want_field == "clearance_ok":
                calc = sorted({r["tier"] for r in c2_sub if r["clearance_ok"]})
            else:
                calc = sorted({r["tier"] for r in c2_sub if r[want_field] == "GREEN"})
            got = sorted(decl.get(key) or [])
            if got != calc:
                errs.append("windows[%s].%s 与 T2 实算不一致: 声明 %s vs 实算 %s"
                            % (axis, key, got, calc))
        calc_c2_tier = sorted({r["tier"] for r in c2_sub})
        got_c2_tier = sorted(decl.get("c2_tier") or [])
        if got_c2_tier != calc_c2_tier:
            errs.append("windows[%s].c2_tier 与 T2 实算不一致: 声明 %s vs 实算 %s"
                        % (axis, got_c2_tier, calc_c2_tier))
        if "established" in decl:
            calc_est = bool(decl.get("total_green_tiers"))
            if bool(decl["established"]) != calc_est:
                errs.append("windows[%s].established 与 T2 实算不一致" % axis)
        if "c2_established" in decl:
            calc_est = bool(decl.get("c2_total_green_tiers"))
            if bool(decl["c2_established"]) != calc_est:
                errs.append("windows[%s].c2_established 与 T2 实算不一致 (★C2 窗口只认新档★)" % axis)
    return {"ok": not errs, "errs": errs[:40], "n_err": len(errs),
            "n_declared": len(declared), "n_rows": len(rows)}


# ---- T5 · 叠层增量口径自守 ----
def check_t5(page_blocks: dict, crit: dict, rows: list) -> dict:
    errs = []
    c2 = crit["c2"]
    # ① 板文件实测必须是 8 铜层 / 6 内层 (C2 口径的基准)
    if c2["n_copper"] != 8 or c2["n_inner"] != 6:
        errs.append("板文件实测不是 8 铜层 / 6 内层 (C2 口径的基准被改动): %d/%d"
                    % (c2["n_copper"], c2["n_inner"]))
    # ② STACKUP.md 必须逐字写 8 铜层 (层数真源)
    if "8 铜层" not in crit["stackup_text"]:
        errs.append("HW/PCB/STACKUP.md 里找不到「8 铜层」逐字 (层数真源漂移)")
    # ③ 规格页的冲突口径 (4 → 6) 必须被点名登记 (不得静默)
    if "层数 4 → 6" not in crit["layout_text"] and "层数 4->6" not in crit["layout_text"]:
        errs.append("HW/PCB/LAYOUT_FIX_SPEC.md 里找不到 C2 的「层数 4 → 6」原文 (★冲突口径必须被登记★)")
    else:
        blk = page_blocks.get("C2_TIERS") or {}
        der = blk.get("c2_derivation") or {}
        if not der.get("conflict_caliber_registered"):
            errs.append("真相页 cal:C2_TIERS.c2_derivation 未登记「规格页 4→6 vs 板面实测 8 铜层」的冲突口径")
    # ④ 派生值必须与实算逐位一致
    blk = page_blocks.get("C2_TIERS") or {}
    der = blk.get("c2_derivation") or {}
    for k in ("total_new", "delta_total", "total_floor", "min_delta"):
        if k in der and abs(float(der[k]) - float(c2[k])) > 1e-4:
            errs.append("c2_derivation.%s 不一致: 真相页 %r vs 实算 %r" % (k, der[k], c2[k]))
    # ⑤ 加内层 ⇒ 同材料体系对称外推的板厚必然增厚 (单调) —— 结构性不变式
    if not c2["total_new"] > c2["current_total"]:
        errs.append("加内层后板厚没有增加 (违反单调性不变式): %r -> %r"
                    % (c2["current_total"], c2["total_new"]))
    # ⑤b 绝对下界必须【低于】对称外推值 (它才是下界) —— 且【允许】低于现役板厚
    #      (★现役 8 层板含 FR4 芯板 0.3271×3 ⇒ 10 层全预浸料板形式上可以更薄 ⇒ 这不是矛盾, 是下界的意义★)
    if not c2["total_floor"] < c2["total_new"]:
        errs.append("同材料体系绝对下界 %r 不低于对称外推值 %r (下界口径坏了)"
                    % (c2["total_floor"], c2["total_new"]))
    if c2["total_floor"] <= 0:
        errs.append("绝对下界为非正值 (叠层派生坏了): %r" % c2["total_floor"])
    # ⑥ T205 档的板厚必须 == 派生值
    t205 = [r for r in rows if r["tier"] == "T205"]
    if not t205:
        errs.append("T2 没有 T205 档 (C2 新档缺失)")
    else:
        for r in t205:
            if abs(r["t"] - c2["total_new"]) > 1e-4:
                errs.append("%s 的 T205 板厚 %r != 派生值 %r" % (r["row_id"], r["t"], c2["total_new"]))
    return {"ok": not errs, "errs": errs}


# ---- T6 · ISS-126 联动自守 ----
_ISS126_FIELDS = ["tier", "t", "clearance", "clearance_margin", "clearance_ok", "src"]


def check_t6(page_blocks: dict, crit: dict, rows: list) -> dict:
    errs = []
    if "ISS126_LINK" not in page_blocks:
        return {"ok": False, "errs": ["真相页缺机器块 cal:ISS126_LINK (★ISS-126 联动没有绑定对象★)"]}
    blk = page_blocks["ISS126_LINK"]
    if blk.get("schema") != "iss429.iss126_link.v1":
        errs.append("cal:ISS126_LINK schema 不一致: %r" % blk.get("schema"))
    declared = blk.get("rows") or []
    by_tier = {r["tier"]: r for r in rows if r["axis"] == "A"}
    for rec in declared:
        if not isinstance(rec, list) or len(rec) != len(_ISS126_FIELDS):
            errs.append("cal:ISS126_LINK 有行字段数不是 %d: %r" % (len(_ISS126_FIELDS), rec))
            continue
        d = dict(zip(_ISS126_FIELDS, rec))
        row = by_tier.get(d["tier"])
        if row is None:
            errs.append("cal:ISS126_LINK 引用了不存在的档: %s" % d["tier"])
            continue
        for f in _ISS126_FIELDS:
            if f == "src":
                continue
            got = row.get(f if f != "clearance" else "clearance")
            want = d.get(f)
            if f == "clearance_ok":
                if bool(want) != bool(got):
                    errs.append("cal:ISS126_LINK %s 的 clearance_ok = %r, 但 T2 实算 = %r"
                                % (d["tier"], want, got))
                continue
            if not _cmp_field(f, want, got):
                errs.append("cal:ISS126_LINK %s 的 %s = %r, 但 T2 实算 = %r"
                            % (d["tier"], f, want, got))
    # —— 台账 ISS-126 逐字对拍 ——
    log = crit["issue_log_text"]
    m = re.search(r"- desc: '(ISS-017.*?)'\n", log, re.S)
    if not m:
        errs.append("state/issue_log.yaml 里读不到 ISS-126 的 desc (台账漂移)")
    else:
        desc = m.group(1)
        for frag in ("0.41mm → 净空 5.29", "0.80mm → 4.90", "1.00mm → 4.70", "1.22mm → 4.48"):
            if frag not in desc:
                errs.append("台账 ISS-126 desc 里找不到逐字「%s」" % frag)
        if "4.50 硬要求" not in desc:
            errs.append("台账 ISS-126 desc 里找不到「4.50 硬要求」逐字")
    # —— 台账标题 vs desc 的内部矛盾必须被点名 (★登记, 不改台账★) ——
    mt = re.search(r"title: (★+板厚档位未定.*?)\n", log)
    title = mt.group(1) if mt else ""
    if "只有 4.90 那一档过" in title:
        blk2 = page_blocks.get("ISS126_LINK") or {}
        if not blk2.get("title_desc_conflict_registered"):
            errs.append("台账 ISS-126 标题「只有 4.90 那一档过」与 desc 的逐档数字 (5.29/4.90/4.70 都过) 矛盾 "
                        "★真相页未登记这处矛盾★")
        if not blk2.get("title_verbatim"):
            errs.append("cal:ISS126_LINK 缺台账标题逐字 (title_verbatim)")
        elif blk2["title_verbatim"] != title:
            errs.append("cal:ISS126_LINK.title_verbatim 与台账逐字不一致")
    # —— 净空单调性: t 增 ⇒ 净空减 (结构性不变式) ——
    seq = sorted(rows, key=lambda r: (r["axis"], r["t"]))
    for ax in ("A", "B"):
        sub = [r for r in seq if r["axis"] == ax]
        for a, b in zip(sub, sub[1:]):
            if b["clearance"] > a["clearance"] + 1e-9:
                errs.append("净空单调性被破坏 (甲/乙轴 %s→%s: %r→%r)"
                            % (a["tier"], b["tier"], a["clearance"], b["clearance"]))
    return {"ok": not errs, "errs": errs[:40]}


# ---- T8 · 零挂链自证 + Q3 SOM_AREA 冲突登记自守 ----
def check_t8(page_blocks: dict, crit: dict, vb: dict) -> dict:
    errs = []
    # ① 零挂链: state/gate_check.py 里不许出现本闸
    try:
        gc = read_text(os.path.join(crit["lib_root"], GATE_CHECK_REL))
    except OSError:
        gc = ""
    if "check_optionc_c2_layer_cost" in gc:
        errs.append("★零挂链被破坏: state/gate_check.py 里出现了本闸★")
    # ② Q3 冲突登记自守
    if "SOM_AREA_CONFLICT" not in page_blocks:
        errs.append("真相页缺机器块 cal:SOM_AREA_CONFLICT (★Q3 的真源↔板面打架必须登记★)")
        return {"ok": not errs, "errs": errs}
    blk = page_blocks["SOM_AREA_CONFLICT"]
    if blk.get("schema") != "iss429.som_area_conflict.v1":
        errs.append("cal:SOM_AREA_CONFLICT schema 不一致: %r" % blk.get("schema"))
    conf = compute_som_conflict(crit)
    for k in ("overlap_truth_vs_tp", "gap_measured_vs_tp", "truth_overclaim_y_bottom",
              "truth_overclaim_y_top", "truth_overclaim_x_left", "truth_overclaim_x_right",
              "measured_carrier_y1", "som_area_y0", "som_area_y1", "tp_csi_n"):
        if k not in blk:
            errs.append("cal:SOM_AREA_CONFLICT 缺字段 %s" % k)
            continue
        if isinstance(conf.get(k), float):
            if abs(float(blk[k]) - float(conf[k])) > 1e-4:
                errs.append("cal:SOM_AREA_CONFLICT.%s 不一致: 真相页 %r vs 实算 %r"
                            % (k, blk[k], conf[k]))
        elif blk[k] != conf.get(k):
            errs.append("cal:SOM_AREA_CONFLICT.%s 不一致: 真相页 %r vs 实算 %r"
                        % (k, blk[k], conf.get(k)))
    if blk.get("disposition") != conf["disposition"]:
        errs.append("cal:SOM_AREA_CONFLICT.disposition 与实算不一致 (★只登记不修的处置必须逐字一致★)")
    return {"ok": not errs, "errs": errs[:40]}


# ==================================================================================================
# ---- T9 · ★零成本替代口径 + 「C2 只加厚不扩面」不变式 自守 ----
def check_t9(page_blocks: dict, crit: dict, rows: list, vb: dict) -> dict:
    errs = []
    c2 = crit["c2"]
    BASE = crit["BASE"]
    clear_offset = round(float(BASE["h_outer_out"]) - float(BASE["wall"])
                         - float(BASE["pad_thermal"]) - float(BASE["air_gap"]), 6)
    # ① 「C2 只加厚不扩面」不变式: 每档板框尺寸 == 该轴基档
    for r in rows:
        ax = next(a for a in AXES if a["axis"] == r["axis"])
        if abs(r["pcb_l"] - ax["frame_l"]) > 1e-9 or abs(r["pcb_w"] - ax["frame_w"]) > 1e-9:
            errs.append("%s 的板框尺寸被改了 (C2 不许扩面): %r×%r vs 轴基档 %r×%r"
                        % (r["row_id"], r["pcb_l"], r["pcb_w"], ax["frame_l"], ax["frame_w"]))
    # ② 零成本替代口径块必须登记
    if "ZERO_COST_ALT" not in page_blocks:
        return {"ok": False, "errs": ["真相页缺机器块 cal:ZERO_COST_ALT (★低成本替代口径必须登记★)"]}
    blk = page_blocks["ZERO_COST_ALT"]
    if blk.get("schema") != "iss429.zero_cost_alt.v1":
        errs.append("cal:ZERO_COST_ALT schema 不一致: %r" % blk.get("schema"))
    want = {
        "board_thk": 1.60,
        "board_thk_unchanged": True,
        "outline_unchanged": True,
        "carrier_unchanged": True,
        "struct_geom_cost_mm": 0,
        "clearance_now": round(clear_offset - 1.60, 4),
        "clearance_if_c2": round(clear_offset - c2["total_new"], 4),
    }
    for k, v in want.items():
        if k not in blk:
            errs.append("cal:ZERO_COST_ALT 缺字段 %s" % k)
            continue
        got = blk[k]
        if isinstance(v, bool):
            if bool(got) != v:
                errs.append("cal:ZERO_COST_ALT.%s = %r, 但实算 = %r" % (k, got, v))
        elif isinstance(v, float):
            if abs(float(got) - v) > 1e-4:
                errs.append("cal:ZERO_COST_ALT.%s = %r, 但实算 = %r" % (k, got, v))
        elif got != v:
            errs.append("cal:ZERO_COST_ALT.%s = %r, 但实算 = %r" % (k, got, v))
    if "clearance_delta" in blk:
        calc_delta = round((clear_offset - c2["total_new"]) - (clear_offset - 1.60), 4)
        if abs(float(blk["clearance_delta"]) - calc_delta) > 1e-4:
            errs.append("cal:ZERO_COST_ALT.clearance_delta = %r, 但实算 = %r"
                        % (blk["clearance_delta"], calc_delta))
    else:
        errs.append("cal:ZERO_COST_ALT 缺字段 clearance_delta")
    # ③ c2_established 必须与 T2 实算一致 (★不许自己写「C2 不成立★」)
    c2_green = [r for r in rows if r["new_tier"] and r["total"] == "GREEN"]
    if "c2_established" in blk and bool(blk["c2_established"]) != bool(c2_green):
        errs.append("cal:ZERO_COST_ALT.c2_established = %r, 但 T2 实算 = %r"
                    % (blk["c2_established"], bool(c2_green)))
    # ④ 承载区必须逐字不变 (V-B 装载侧)
    if abs(vb["overflow_x_A"]) > 1e-9 or abs(vb["overflow_y_A"]) > 1e-9:
        errs.append("甲轴承载区外溢不为 0 (C2 不许动承载区): %r/%r"
                    % (vb["overflow_x_A"], vb["overflow_y_A"]))
    return {"ok": not errs, "errs": errs[:40]}


# ★T7 · 零写板 + 零落表 + 零改只读真源 (★前后逐字比对★)★
# ==================================================================================================
def snapshot_board_and_tables(root: str) -> dict:
    out = {"board": snapshot(os.path.join(root, BOARD_REL)), "tables": {}, "readonly": {}}
    for rel in BASELINE_TABLES:
        out["tables"][rel] = snapshot(os.path.join(root, rel))
    for rel in BASELINE_READONLY:
        out["readonly"][rel] = snapshot(os.path.join(root, rel))
    return out


def check_t7(root: str, before: dict, after: dict) -> dict:
    errs = []
    b0, b1 = before["board"], after["board"]
    if b0["md5"] != BASELINE_BOARD["md5"]:
        errs.append("开工前板 md5 ≠ 派活书基线: %r vs %r" % (b0["md5"], BASELINE_BOARD["md5"]))
    if b1["md5"] != BASELINE_BOARD["md5"]:
        errs.append("收工后板 md5 ≠ 派活书基线: %r vs %r" % (b1["md5"], BASELINE_BOARD["md5"]))
    if b1["size"] != BASELINE_BOARD["size"]:
        errs.append("收工后板 size ≠ 派活书基线: %r vs %r" % (b1["size"], BASELINE_BOARD["size"]))
    if b1["mtime"][:26] != BASELINE_BOARD["mtime"][:26]:
        errs.append("收工后板 mtime ≠ 派活书基线: %r vs %r" % (b1["mtime"], BASELINE_BOARD["mtime"]))
    for rel, want in BASELINE_TABLES.items():
        got = after["tables"].get(rel, {})
        if got.get("md5") != want:
            errs.append("真源表 %s md5 变了: %r vs 基线 %r" % (rel, got.get("md5"), want))
    for rel, want in BASELINE_READONLY.items():
        got = after["readonly"].get(rel, {})
        if rel in VOLATILE_LEDGER:
            # ★热台账: 跑前跑后逐字比对 (★证明本闸没写台账, 但不因 main 的合法更新而红★)
            b = before["readonly"].get(rel, {})
            if got.get("md5") != b.get("md5"):
                errs.append("★热台账 %s 在本闸跑动期间被改: %r → %r (★本闸不得写台账★)"
                            % (rel, b.get("md5"), got.get("md5")))
            continue
        if got.get("md5") != want:
            errs.append("★只读真源 %s 被改: %r vs 基线 %r (★零改权威表/零改判据★)" % (rel, got.get("md5"), want))
    return {"ok": not errs, "errs": errs}


# ==================================================================================================
# ★汇总 + 打印★
# ==================================================================================================
def summarize(rows: list) -> dict:
    out = {}
    for ax in ("A", "B"):
        sub = [r for r in rows if r["axis"] == ax]
        va_green = sorted({r["tier"] for r in sub if r["va"] == "GREEN"})
        clr_green = sorted({r["tier"] for r in sub if r["clearance_ok"]})
        total_green = sorted({r["tier"] for r in sub if r["total"] == "GREEN"})
        c2 = [r for r in sub if r["new_tier"]]
        out[ax] = {
            "n_rows": len(sub),
            "va_green_tiers": va_green,
            "total_green_tiers": total_green,
            "clearance_green_tiers": clr_green,
            "established": bool(total_green),
            "c2_tier": [r["tier"] for r in c2],
            # ★C2 专属窗口 (★只认加内层后的新档, 不拿旧档充数★) ★
            "c2_va_green_tiers": sorted({r["tier"] for r in c2 if r["va"] == "GREEN"}),
            "c2_total_green_tiers": sorted({r["tier"] for r in c2 if r["total"] == "GREEN"}),
            "c2_clearance_green_tiers": sorted({r["tier"] for r in c2 if r["clearance_ok"]}),
            "c2_established": bool([r for r in c2 if r["total"] == "GREEN"]),
        }
    out["_c2_established"] = bool(out["A"]["c2_established"] or out["B"]["c2_established"])
    out["_c2_clearance_only"] = bool(out["A"]["c2_clearance_green_tiers"]
                                     or out["B"]["c2_clearance_green_tiers"])
    return out


def _hr(ch="=", n=118):
    print(ch * n)


def print_table0(crit: dict) -> None:
    c2 = crit["c2"]
    BASE = crit["BASE"]
    _hr()
    print("【表 0】判据出处表 (★每个阈值都能追到一行出处; 本闸阈值零自造 = 只读 import★)")
    _hr()
    b = crit["board"]
    print("  板只读实读 : md5 %s · %d 封装 · Edge.Cuts %.2f × %.2f mm · 铜层 %d · 板厚 %s"
          % (b["md5"], b["footprint_count"], b["edge_nominal"][0], b["edge_nominal"][1],
             b["copper_layer_count"], b["thickness"]))
    print("  叠层反读   : %d 铜层 / %d 内层 · 铜合计 %.4f · 介质合计 %.4f · 合计 %.4f (板声明 %s)"
          % (c2["n_copper"], c2["n_inner"], c2["cu_sum"], c2["di_sum"],
             c2["current_total"], c2["board_general_thickness"]))
    print("  介质序列   : %s  (对称=%s · 交替=%s)"
          % (" ".join("%s%.4f" % (d[2][:2], d[1]) for d in c2["dielectrics"]),
             c2["diel_symmetric"], c2["diel_alternating"]))
    print("  C2 派生    : %d 铜层 / %d 内层 / %d 介质层 ⇒ 成品板厚 %.4f (Δ %+.4f) · 绝对下界 %.4f"
          % (c2["n_copper_new"], c2["n_inner_new"], c2["n_dielectric_new"],
             c2["total_new"], c2["delta_total"], c2["total_floor"]))
    print("  判据阈值   : CRIT %.2f (= 2 × TOL['fdm_part']) · cavity_req %.2f · mass_total_lo %.2f g"
          % (crit["CRIT"], BASE["cavity_req"], BASE["mass_total_lo"]))
    print("  净空公式   : %.2f − t  (⇒ 过 4.50 的板厚上限 = %.2f mm)"
          % (BASE["h_outer_out"] - BASE["wall"] - BASE["pad_thermal"] - BASE["air_gap"],
             BASE["h_outer_out"] - BASE["wall"] - BASE["pad_thermal"] - BASE["air_gap"] - BASE["cavity_req"]))
    print("  板重阈值   : 甲轴 160×100 ⇒ t > %.4f mm 即越 %.2f g 预算"
          % (BASE["mass_total_lo"] * 1000.0 / (160.0 * 100.0 * crit["RHO_PCB"]), BASE["mass_total_lo"]))
    _hr()


def print_table_tiers(rows: list, axis: str) -> None:
    ax_cn = "甲" if axis == "A" else "乙"
    _hr()
    print("【表 %s】%s族 · 板厚档 × 逐档结构判据 (★机器可判★)" % (axis, ax_cn))
    _hr()
    hdr = ("%-6s %-8s %-5s %-9s %-9s %-8s %-9s %-8s %-8s %-9s %-6s %-6s %s"
           % ("档", "t", "铜层", "净空", "净空余", "过4.50", "H链", "H链+石墨",
              "V余", "L余", "板重g", "VA", "判红原因"))
    print(hdr)
    print("-" * 118)
    for r in [x for x in rows if x["axis"] == axis]:
        print("%-6s %-8.4f %-5s %-9.4f %+-9.4f %-8s %-9.4f %-8.4f %-8.4f %-9.4f %-6.2f %-6s %s"
              % (r["tier"] + ("*" if r["new_tier"] else ""), r["t"], r["cu"] if r["cu"] else "-",
                 r["clearance"], r["clearance_margin"], "✅" if r["clearance_ok"] else "❌",
                 r["h_margin"], r["h_margin_graphite"], r["v_margin"], r["l_margin"],
                 r["weight_g"], r["va"], "|".join(r["bind"]) or "-"))


def print_table3(rows: list, summ: dict) -> None:
    _hr()
    print("【表 3】判决摘要 (★全部由 T2 实算推出, 无一条写死★)")
    _hr()
    for ax, cn in (("A", "甲"), ("B", "乙")):
        s = summ[ax]
        print("  %s族: V-A 绿档 = %s · 净空绿档 = %s · V-A+V-B 全绿档 = %s"
              % (cn, s["va_green_tiers"] or "【零个】", s["clearance_green_tiers"] or "【零个】",
                 s["total_green_tiers"] or "【零个】"))
        print("       ★C2 专属新档 %s: V-A 绿 = %s · 净空(4.50) 绿 = %s · 全绿 = %s ⇒ C2 在本轴 %s★"
              % (s["c2_tier"] or "【无】", s["c2_va_green_tiers"] or "【零个】",
                 s["c2_clearance_green_tiers"] or "【零个】", s["c2_total_green_tiers"] or "【零个】",
                 "成立" if s["c2_established"] else "★不成立★"))
    print()
    print("  ★总体判决 = %s (★只认 C2 专属新档★)"
          % ("C2 在结构侧成立" if summ.get("_c2_established") else "★C2 在结构侧无窗口 (不成立)★"))
    print("  ★加内层只加厚不扩面 ⇒ 板厚单调↑ ⇒ 检修口净空 (%.2f − t) 单调↓ ⇒ 4.50 硬要求【只会更破】★"
          % (5.70,))


def print_table4(rows: list, vb: dict) -> None:
    _hr()
    print("【表 4】V-B 装载侧 (承载区级) —— ★加内层只加厚不扩面 ⇒ 逐字不变★")
    _hr()
    print("  承载区 bbox 实测 : x %.2f..%.2f / y %.2f..%.2f = %.2f × %.2f mm"
          % (vb["carrier_x0"], vb["carrier_x1"], vb["carrier_y0"], vb["carrier_y1"],
             vb["carrier_w"], vb["carrier_h"]))
    print("  甲轴承载区外溢   : x %.2f / y %.2f  (板框 160×100 ⇒ 装得下)"
          % (vb["overflow_x_A"], vb["overflow_y_A"]))
    print("  乙轴承载区外溢   : x %.2f / y %.2f  (板框 60×30 ⇒ 装不下)"
          % (vb["overflow_x_B"], vb["overflow_y_B"]))
    print("  占位并集外溢     : 甲 x %.2f / y %.2f · 乙 x %.2f / y %.2f"
          % (vb["pad_overflow_x_A"], vb["pad_overflow_y_A"],
             vb["pad_overflow_x_B"], vb["pad_overflow_y_B"]))
    print("  V-B 判决         : 甲 %s (%s) · 乙 %s (%s)"
          % (vb["verdict"]["A"]["verdict"], "|".join(vb["verdict"]["A"]["bind"]) or "-",
             vb["verdict"]["B"]["verdict"], "|".join(vb["verdict"]["B"]["bind"]) or "-"))
    print("  ★结论: C2 不动板框 · 不动承载区 ⇒ V-B 的 4 条判据 (外溢/框边净空/邻近净空/顶条带) 全部逐字不变★")


def print_table5(t_res: dict, rows: list, summ: dict, crit: dict) -> None:
    _hr()
    print("【表 5】闸自检结果 (T1~T9)")
    _hr()
    for k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9"):
        r = t_res.get(k, {})
        mark = "✅ PASS" if r.get("ok") else "❌ RED"
        print("  %-4s %-8s %s" % (k, mark, (r.get("errs") or [""])[0] if not r.get("ok") else ""))


# ==================================================================================================
# ★机器块导出 (★真相页的机器块由本闸生成 ⇒ 页面与闸同源★)★
# ==================================================================================================
def dump_blocks(rows: list, crit: dict, vb: dict, conf: dict, summ: dict) -> str:
    c2 = crit["c2"]
    out = []
    out.append("```json cal:C2_TIERS")
    out.append(json.dumps(gate_tier_block(c2), ensure_ascii=False, indent=1))
    out.append("```")
    out.append("```json cal:CONCLUSION")
    concl = {"schema": "iss429.conclusion.v1", "windows": {}, "rows": []}
    for ax in ("A", "B"):
        concl["windows"][ax] = {
            "va_green_tiers": summ[ax]["va_green_tiers"],
            "total_green_tiers": summ[ax]["total_green_tiers"],
            "clearance_green_tiers": summ[ax]["clearance_green_tiers"],
            "established": summ[ax]["established"],
            "c2_tier": summ[ax]["c2_tier"],
            "c2_va_green_tiers": summ[ax]["c2_va_green_tiers"],
            "c2_total_green_tiers": summ[ax]["c2_total_green_tiers"],
            "c2_clearance_green_tiers": summ[ax]["c2_clearance_green_tiers"],
            "c2_established": summ[ax]["c2_established"],
        }
    for r in rows:
        concl["rows"].append([r.get(f, "") for f in _ROW_FIELDS])
    out.append(json.dumps(concl, ensure_ascii=False, indent=1))
    out.append("```")
    out.append("```json cal:ISS126_LINK")
    log = crit["issue_log_text"]
    mt = re.search(r"title: (★+板厚档位未定.*?)\n", log)
    title = mt.group(1) if mt else ""
    link = {
        "schema": "iss429.iss126_link.v1",
        "issue": "ISS-126",
        "issue_owner": "main",
        "issue_status": "open",
        "title_verbatim": title,
        "title_verbatim_src": "state/issue_log.yaml (ISS-126 title)",
        "desc_verbatim_src": "state/issue_log.yaml (ISS-126 desc)",
        "conflict_registered": True,
        "title_desc_conflict_registered": True,
        "title_desc_conflict": ("★台账标题写「只有 4.90 那一档过」, 但同一条 desc 的逐档数字是 "
                                "0.41→5.29 ✅ / 0.80→4.90 ✅ / 1.00→4.70 ✅ / 1.22→4.48 ❌ "
                                "⇒ 真正不过 4.50 的是 1.22 档 (差 0.02), 不是只有 4.90 那一档 ⇒ "
                                "★台账是 main 地界·本单只登记·一个字没改★"),
        "criterion": "★检修口净空 = 7.30 − (0.80 壳壁 + 0.50 隔热垫 + 0.30 空气隙 + PCB 板厚) = 5.70 − t ; 阈值 4.50 mm★",
        "threshold": 4.50,
        "t_max_for_pass": 1.20,
        "rows": [],
    }
    for r in rows:
        if r["axis"] != "A":
            continue
        link["rows"].append([r["tier"], r["t"], r["clearance"], r["clearance_margin"],
                              r["clearance_ok"], r["src"]])
    out.append(json.dumps(link, ensure_ascii=False, indent=1))
    out.append("```")
    out.append("```json cal:SOM_AREA_CONFLICT")
    blk = {"schema": "iss429.som_area_conflict.v1"}
    blk.update(conf)
    out.append(json.dumps(blk, ensure_ascii=False, indent=1))
    out.append("```")
    # ---- cal:ZERO_COST_ALT ----
    BASE = crit["BASE"]
    clear_offset = round(float(BASE["h_outer_out"]) - float(BASE["wall"])
                         - float(BASE["pad_thermal"]) - float(BASE["air_gap"]), 6)
    clr_now = round(clear_offset - 1.60, 4)
    clr_c2 = round(clear_offset - c2["total_new"], 4)
    alt = {
        "schema": "iss429.zero_cost_alt.v1",
        "option": "★不加内层 + 把那 10 条 SRC 腿换到【现有】内层 (In1..In6) 里★",
        "board_thk": 1.60,
        "board_thk_unchanged": True,
        "outline_unchanged": True,
        "carrier_unchanged": True,
        "struct_geom_cost_mm": 0,
        "struct_geom_cost_note": (
            "★结构侧代价 = 0mm: 板框不动 (160.00×100.00) · 板厚不动 (1.60mm) · 承载区不动 "
            "(J_SOM bbox x 15.10..68.90 / y 7.61..54.39) · 骨架/石墨片是整板 H 向层 ⇒ "
            "所有结构侧判据逐字不变★"),
        "clearance_now": clr_now,
        "clearance_if_c2": clr_c2,
        "clearance_delta": round(clr_c2 - clr_now, 4),
        "c2_established": bool(summ["_c2_established"]),
        "residual": (
            "★残余全在板面侧: 现有 6 个内层 (In1..In6) 能不能铺下那 10 条 SRC 腿 = 布线/DRC 判据 "
            "⇒ 归 hw-lead (ISS-425 / ISS-430 改板那一趟) · 结构侧一句话: 不动★"),
        "disposition": (
            "★结构侧代价 = 0 ⇒ 这是老板那条待拍项的【低成本选项】· 本单只给数·不代拍 "
            "(拍不拍是老板的)★"),
    }
    out.append("```json cal:ZERO_COST_ALT")
    out.append(json.dumps(alt, ensure_ascii=False, indent=1))
    out.append("```")
    return "\n".join(out)


# ==================================================================================================
# ★反向用例 (--selftest) —— 8 条 (a)~(h), 一条不许删★
# ==================================================================================================
SBX_FILES = [
    ("MECH/board_frame_feasibility.py", "copy"),
    ("MECH/service_port_check.py", "copy"),
    ("MECH/check_board_frame_candidate_compat_gate.py", "copy"),
    ("state/read_board_stackup.py", "copy"),
    ("HW/PCB/demo_mainboard.kicad_pcb", "copy"),
    ("HW/PCB/BOARD_FRAME_CALIBER.md", "copy"),
    ("HW/PCB/demo_mainboard_params.json", "copy"),
    ("HW/PCB/STACKUP.md", "copy"),
    ("HW/PCB/LAYOUT_FIX_SPEC.md", "copy"),
    ("state/gen_pcb_netlist_board.py", "copy"),
    ("state/issue_log.yaml", "copy"),
    ("HW/netlist_v1.csv", "copy"),
    ("HW/netlist_v1_pins.csv", "copy"),
    ("HW/BOM_v1.csv", "copy"),
    (GATE_CHECK_REL, "copy"),
    (PAGE_REL, "copy"),
]


def make_sandbox(root: str, case: str) -> str:
    """建一个沙盒根 (★只落项目盘 tmp/iss429/★)。"""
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
    print("[反向用例] ISS-429 check_optionc_c2_layer_cost.py")
    print("  ★目标: 证明本闸【真的在读判据 / 真的在读候选集 / 真的 fail-closed / "
          "真的在对拍 ISS-126 / 真的没写板 / 真的没挂链】★")
    print("=" * 118)

    def ok(cond, msg):
        if cond:
            print("  [OK ] %s" % msg)
        else:
            print("  [NG ] %s" % msg)
            errs.append(msg)
        return bool(cond)

    gate_path = os.path.join(HERE, "check_optionc_c2_layer_cost.py")
    sandbox_root = os.path.join(root, SANDBOX_REL)

    def jrun(sbx, extra=None):
        rc, out = run_gate(gate_path, ["--root", sbx, "--json"] + (extra or []))
        try:
            data = json.loads(out)
        except Exception:                                    # noqa: BLE001
            data = {}
        return rc, out, data

    # ── 基线 ────────────────────────────────────────────────────────────────
    sbx_base = make_sandbox(root, "selftest_base")
    rc0, out0, d0 = jrun(sbx_base)
    ok(rc0 == 1, "基线沙盒 rc=1 (★C2 不成立 = 现状判决, 不是闸坏★) (实测 rc=%d)" % rc0)
    ok("ALL TESTS PASS" not in out0, "基线沙盒输出里没有 ALL TESTS PASS (★--selftest 才是★)")
    ok(bool(d0) and d0.get("verdict") == "NOT_ESTABLISHED",
       "基线沙盒判决 = NOT_ESTABLISHED (★C2 在结构侧不成立★)")
    ok(bool(d0) and not d0.get("self_check_red"),
       "基线沙盒 T1~T8 全绿 (★读数可采信★) self_check_red=%s" % (d0.get("self_check_red") if d0 else "?"))
    base_rows = {r["row_id"]: r for r in (d0.get("rows") or [])}

    # ── (a) 阈值改松 ⇒ 盖板内腔判据必须从红变绿 ─────────────────────────────
    print("\n>>> (a) 把沙盒里 service_port_check.py 的 cavity_req 4.50→4.00 "
          "(⇒ 盖板内腔判据放宽) ⇒ 乙族 C2 下界档 T125 必须从红变绿 (★证明 T2 真在读阈值★)")
    sbx_a = make_sandbox(root, "selftest_a")
    spc = os.path.join(sbx_a, "MECH", "service_port_check.py")
    txt = read_text(spc)
    ok(bool(re.search(r'"cavity_req"\s*:\s*4\.50', txt)), "(a)0 沙盒里找得到 cavity_req = 4.50 这一行")
    txt2 = re.sub(r'("cavity_req"\s*:\s*)4\.50', r'\g<1>4.00', txt, count=1)
    ok(txt2 != txt, "(a)0b 沙盒里的 cavity_req 阈值确实被改松了 (★改的是沙盒副本★)")
    with open(spc, "w", encoding="utf-8") as fh:
        fh.write(txt2)
    rc_a, out_a, d_a = jrun(sbx_a)
    mut_rows = {r["row_id"]: r for r in (d_a.get("rows") or [])}
    key = "B_T125"
    ok(key in base_rows and key in mut_rows, "(a)1 基线与改松后都读得到 %s 那一档" % key)
    if key in base_rows and key in mut_rows:
        ok(base_rows[key]["va"] == "RED" and "盖板内腔" in base_rows[key]["bind"],
           "(a)2 基线: 该档 V-A = RED 且判红原因只有「盖板内腔」(实测 bind=%s)"
           % (base_rows[key]["bind"],))
        ok(mut_rows[key]["va"] == "GREEN",
           "(a)3 改松后: 该档 V-A = GREEN (★判据阈值改松 ⇒ 红变绿 ⇒ 证明 T2 真在读阈值★)")
        ok(abs(base_rows[key]["clearance"] - mut_rows[key]["clearance"]) < 1e-6,
           "(a)4 净空读数本身没变 (★只有阈值变了 ⇒ 改的是判据不是数据★)")
        red_a = d_a.get("self_check_red") or []
        ok("T4" in red_a and "T6" in red_a,
           "(a)5 改松后自检红在 T4/T6 (★两处是把阈值写进了结论表的 ⇒ 阈值改了就对不上, 符合预期★) 实测 %s"
           % (red_a,))
        ok("T1" not in red_a and "T5" not in red_a,
           "(a)6 候选集 (T1) 与叠层派生 (T5) 仍绿 (★阈值改松没碰到它们★) 实测 %s" % (red_a,))
        ok("T7" in red_a,
           "(a)7 T7 也红 (★沙盒里被改的 service_port_check.py 属只读真源 ⇒ T7 必须抓到它★) 实测 %s" % (red_a,))

    # ── (b) 候选集删掉一档 ⇒ T1 判红 ─────────────────────────────────────
    print("\n>>> (b) 把闸的沙盒副本里板厚档列表删掉 T122 ⇒ T1 必须判红 "
          "(★证明 T1 与真相页候选集是真绑定★)")
    sbx_b = make_sandbox(root, "selftest_b")
    gate_copy_b = os.path.join(sandbox_root, "selftest_b_gate.py")
    gtxt = read_text(gate_path)
    oldb = '{"tier": "T122", "t": 1.22, "cu": None, "inner": None, "new": False,'
    ok(oldb in gtxt, "(b)0 闸源码里找得到 T122 档定义")
    gtxt2 = gtxt.replace(oldb, '{"tier": "T122X", "t": 1.22, "cu": None, "inner": None, "new": False,', 1)
    ok(gtxt2 != gtxt, "(b)0b 闸副本里的板厚档确实被改掉一档")
    with open(gate_copy_b, "w", encoding="utf-8") as fh:
        fh.write(gtxt2)
    rc_b, out_b = run_gate(gate_copy_b, ["--root", sbx_b, "--json"])
    try:
        db = json.loads(out_b)
    except Exception:                                        # noqa: BLE001
        db = {}
    ok(bool(db) and db.get("t1") and not db["t1"].get("ok"), "(b)1 T1 判红")
    ok("不一致" in out_b, "(b)2 T1 判红原因点名「不一致」(★不是别的红★)")
    ok(rc_b == 2, "(b)3 rc=2 (★闸自检有红 ⇒ 闸不可信★) (实测 rc=%d)" % rc_b)

    # ── (c) 库路径指到不存在的目录 ⇒ T3 判红 ─────────────────────────────
    print("\n>>> (c) 把判据来源库根指到一个不存在的目录 ⇒ T3 必须判红 "
          "(★证明 fail-closed 真的 fail-closed, 且点名是环境问题★)")
    sbx_c = make_sandbox(root, "selftest_c")
    rc_c, out_c = run_gate(gate_path, ["--root", sbx_c, "--lib-root",
                                       os.path.join(sandbox_root, "__NO_SUCH_LIB_ISS429__")])
    ok("T3" in out_c and "RED" in out_c, "(c)1 输出里出现 T3 RED")
    ok("环境问题" in out_c and "判据问题" in out_c,
       "(c)2 T3 判红原因点名「环境问题不是判据问题」")
    ok(rc_c in (2, 3), "(c)3 rc ∈ {2,3} (★闸不可信 ⇒ 读数不许采信★) (实测 rc=%d)" % rc_c)

    # ── (d) 真相页 cal:CONCLUSION 一格数字改错 ⇒ T4 判红 ────────────────────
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
            idx = _ROW_FIELDS.index("clearance")
            r0[idx] = round(float(r0[idx]) + 1.23, 4)
            cblk["rows"][0] = r0
            newbody = json.dumps(cblk, ensure_ascii=False, indent=1)
            ptxt2 = ptxt[:mb[0].start(1)] + newbody + ptxt[mb[0].end(1):]
            with open(page_d, "w", encoding="utf-8") as fh:
                fh.write(ptxt2)
            rc_d, out_d, d_d = jrun(sbx_d)
            ok(bool(d_d) and d_d.get("t4") and not d_d["t4"].get("ok"), "(d)1 T4 判红")
            ok("T2 实算" in out_d, "(d)2 T4 判红原因点名「T2 实算」(★结论表被改 ⇒ 抓到★)")
            ok(rc_d == 2, "(d)3 rc=2 (实测 rc=%d)" % rc_d)
        else:
            errs.append("(d)1 cal:CONCLUSION 里没有行")

    # ── (e) 真相页 cal:ISS126_LINK 一格改错 ⇒ T6 判红 ─────────────────────
    print("\n>>> (e) 把沙盒里真相页 cal:ISS126_LINK 的一格净空改错 ⇒ T6 必须判红 "
          "(★证明 ISS-126 联动表不是编的★)")
    sbx_e = make_sandbox(root, "selftest_e")
    page_e = os.path.join(sbx_e, PAGE_REL)
    etxt = read_text(page_e)
    me = list(re.finditer(r"```json\s+cal:ISS126_LINK\s*\n(.*?)\n```", etxt, re.S))
    ok(len(me) == 1, "(e)0 真相页里找得到唯一一块 cal:ISS126_LINK")
    if me:
        ebody = me[0].group(1)
        try:
            eblk = json.loads(ebody)
        except Exception as exc:                            # noqa: BLE001
            eblk = None
            ok(False, "(e)0b cal:ISS126_LINK 解析失败: %s" % exc)
        if eblk and eblk.get("rows"):
            eblk["rows"][0][2] = round(float(eblk["rows"][0][2]) + 0.77, 4)
            newbody = json.dumps(eblk, ensure_ascii=False, indent=1)
            etxt2 = etxt[:me[0].start(1)] + newbody + etxt[me[0].end(1):]
            with open(page_e, "w", encoding="utf-8") as fh:
                fh.write(etxt2)
            rc_e, out_e, d_e = jrun(sbx_e)
            ok(bool(d_e) and d_e.get("t6") and not d_e["t6"].get("ok"), "(e)1 T6 判红")
            ok("T2 实算" in out_e, "(e)2 T6 判红原因点名「T2 实算」(★不是别的红★)")
            ok(rc_e == 2, "(e)3 rc=2 (实测 rc=%d)" % rc_e)
        else:
            errs.append("(e)1 cal:ISS126_LINK 里没有行")

    # ── (f) 沙盒板文件 md5 改掉 ⇒ T7 判红 ────────────────────────────────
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

    # ── (g) 闸副本里的叠层派生被改坏 ⇒ T5 判红 ───────────────────────────
    print("\n>>> (g) 把闸的沙盒副本里 C2 派生 (加 2 内层的介质外推) 改坏 ⇒ T5 必须判红 "
          "(★证明「加内层 ⇒ 板厚增」这条口径是活的★)")
    sbx_g = make_sandbox(root, "selftest_g")
    gate_copy_g = os.path.join(sandbox_root, "selftest_g_gate.py")
    gtxt_g = read_text(gate_path)
    oldg = "diel_new_sum = round(di_sum + p_thk + c_thk, 6)"
    ok(oldg in gtxt_g, "(g)0 闸源码里找得到叠层外推那一行")
    gtxt_g2 = gtxt_g.replace(oldg, "diel_new_sum = round(di_sum + p_thk + c_thk - 0.9, 6)", 1)
    ok(gtxt_g2 != gtxt_g, "(g)0b 闸副本里的叠层外推确实被改坏")
    with open(gate_copy_g, "w", encoding="utf-8") as fh:
        fh.write(gtxt_g2)
    rc_g, out_g = run_gate(gate_copy_g, ["--root", sbx_g, "--json"])
    try:
        dg = json.loads(out_g)
    except Exception:                                        # noqa: BLE001
        dg = {}
    ok(bool(dg) and dg.get("t5") and not dg["t5"].get("ok"), "(g)1 T5 判红")
    ok("不一致" in out_g or "单调" in out_g,
       "(g)2 T5 判红原因点名「不一致」或「单调」(★不是别的红★)")
    ok(rc_g == 2, "(g)3 rc=2 (实测 rc=%d)" % rc_g)

    # ── (h) 零挂链自证 ───────────────────────────────────────────────────
    print("\n>>> (h) 零挂链自证: state/gate_check.py 里不许出现本闸")
    gc = read_text(os.path.join(root, GATE_CHECK_REL))
    ok("check_optionc_c2_layer_cost" not in gc,
       "(h)1 state/gate_check.py 里 0 处引用本闸 (★grep -c = 0★)")

    print()
    print("=" * 118)
    if errs:
        print("[反向用例] ❌ 不一致 (⇒ rc=2):")
        for e in errs:
            print("   ❌ %s" % e)
        print("=" * 118)
        return 2
    print("[反向用例] ✅ 一致 —— (a) 阈值改松 ⇒ T2 红→绿 · (b) 候选集改档 ⇒ T1 红 · "
          "(c) 库路径失效 ⇒ T3 红 · (d) 结论表改数 ⇒ T4 红 · (e) ISS-126 表改数 ⇒ T6 红 · "
          "(f) 板 md5 改 ⇒ T7 红 · (g) 叠层派生改坏 ⇒ T5 红 · (h) 零挂链自证过")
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
             "T6": {"ok": False, "errs": []}, "T7": {"ok": False, "errs": []},
             "T8": {"ok": False, "errs": []}, "T9": {"ok": False, "errs": []}}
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
            print("BOARD-OPTIONC-C2-LAYER-COST — ISS-429 (MECH 侧) | mech-lead 2026-11-30")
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
            print(json.dumps({"verdict": "UNTRUSTWORTHY", "rc": 3, "self_check_red": ["T3"],
                              "t3": t_res["T3"]}, ensure_ascii=False, indent=2))
        else:
            _hr()
            print("★❌ RED — 判据来源装载失败 (环境问题): %s" % exc)
            _hr()
        return 3

    crit["c2"] = derive_c2(crit)
    vb = compute_vb(crit)
    rows = compute_rows(crit, vb)
    conf = compute_som_conflict(crit)
    summ = summarize(rows)

    if dump:
        print(dump_blocks(rows, crit, vb, conf, summ))
        return 0

    try:
        page_blocks = read_page_blocks(os.path.join(root, PAGE_REL))
    except GateError as exc:
        page_blocks = {}
        t_res["T1"]["errs"] = [str(exc)]
    t_res["T1"] = check_t1(page_blocks, crit["c2"]) if page_blocks else t_res["T1"]
    t_res["T2"] = {"ok": True, "errs": [], "n_rows": len(rows),
                    "note": "T2 是实算层 (每档每条判据都出数) ⇒ 恒绿; 真伪由 T4 反查"}
    t_res["T4"] = check_t4(page_blocks, rows)
    t_res["T5"] = check_t5(page_blocks, crit, rows)
    t_res["T6"] = check_t6(page_blocks, crit, rows)
    t_res["T8"] = check_t8(page_blocks, crit, vb)
    t_res["T9"] = check_t9(page_blocks, crit, rows, vb)
    after = snapshot_board_and_tables(root)
    t_res["T7"] = check_t7(root, before, after)

    self_red = [k for k in ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9")
                if not t_res.get(k, {}).get("ok")]
    # ★★判决只认【C2 专属新档】的窗口 (★不许拿旧档充数★) ★★
    established = bool(summ["_c2_established"])
    verdict = "ESTABLISHED" if established else "NOT_ESTABLISHED"
    rc = 2 if self_red else (0 if established else 1)

    if as_json:
        print(json.dumps({
            "verdict": verdict, "rc": rc, "self_check_red": self_red,
            "t1": t_res["T1"], "t2": t_res["T2"], "t3": {"ok": t_res["T3"]["ok"]},
            "t4": t_res["T4"], "t5": t_res["T5"], "t6": t_res["T6"],
            "t7": t_res["T7"], "t8": t_res["T8"], "t9": t_res["T9"],
            "summary": summ, "rows": rows, "vb": vb, "som_conflict": conf,
            "c2": crit["c2"],
        }, ensure_ascii=False, indent=2, default=str))
        return rc

    _hr()
    print("BOARD-OPTIONC-C2-LAYER-COST — ISS-429 「板那一趟」方案 C2 (加内层) 结构侧代价 | mech-lead 2026-11-30")
    _hr()
    print_table0(crit)
    print_table_tiers(rows, "A")
    print_table_tiers(rows, "B")
    print_table3(rows, summ)
    print_table4(rows, vb)
    print_table5(t_res, rows, summ, crit)

    if write_logs:
        logdir = os.path.join(root, LOG_REL)
        os.makedirs(logdir, exist_ok=True)
        with open(os.path.join(logdir, "c2_rows.json"), "w", encoding="utf-8") as fh:
            json.dump({"verdict": verdict, "summary": summ, "rows": rows, "vb": vb,
                       "som_conflict": conf, "c2": crit["c2"]}, fh, ensure_ascii=False, indent=1, default=str)
        with open(os.path.join(logdir, "c2_rows.csv"), "w", encoding="utf-8") as fh:
            fh.write(",".join(_ROW_FIELDS) + "\n")
            for r in rows:
                fh.write(",".join(str(r.get(f, "")).replace(",", ";") for f in _ROW_FIELDS) + "\n")
        with open(os.path.join(logdir, "gate_last_run.txt"), "w", encoding="utf-8") as fh:
            fh.write("ISS-429 check_optionc_c2_layer_cost.py\n")
            fh.write("verdict=%s rc=%d self_check_red=%s\n" % (verdict, rc, self_red))
            fh.write("t1=%s t2=%s t3=%s t4=%s t5=%s t6=%s t7=%s t8=%s\n"
                     % (t_res["T1"]["ok"], t_res["T2"]["ok"], t_res["T3"]["ok"], t_res["T4"]["ok"],
                        t_res["T5"]["ok"], t_res["T6"]["ok"], t_res["T7"]["ok"], t_res["T8"]["ok"]))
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
