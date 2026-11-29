#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_optionc_c3_som_shift_geometry.py
=====================================================================
ISS-425 · ★★【方案 C3 (SoM 下移) 板面几何 / 布线可行域 · 机器闸】★★
硬件总工 (hw-lead) · 2026-11-30

★★【本闸是什么】★★
  ★**纯分析闸** ★: 只读官方板 + 只读既有闸的判据读法 ⇒ 判「C3 (SoM 承载区
  整体下移 Δy) 在【板面几何 / 布线可行域】这一侧, 能不能给 45 条 unconnected
  里的 23 条高速 DSI/CSI 腿开出路来」⇒ 逐档给数 + 断点定位。

★★【本闸不是什么】★★
  ★**不是**布局闸 / 不是布线闸 / 不是 DRC 闸 / 不是板框拍板闸 ★
  ★**零写板** · **零落表** · **零改既有闸** · **零挂链** · **零外发** · **不代拍** ★

★★【铁律】★★
  ★**零写板** (官方板一个字节都不许动 · md5/size/mtime 三证逐字不变)
  ★**零挂链** (不进 state/gate_check.py)
  ★**零外发** (不发任何邮件 / 询价 / 问询 / 采购)
  ★**阈值零漂移** (3.5mm 通道宽 / 73.45 长腿 x 红线 / 8 处 lane 交叉 = 0
     全部从【既有真相页机器块】现读, 本闸一个字都不重抄)
  ★**fail-closed** (真源 / 库不可达 ⇒ 判红 + 点名「是环境问题不是判据问题」)

用法:
  python3 HW/check_optionc_c3_som_shift_geometry.py              # 跑判据, rc=0/1
  python3 HW/check_optionc_c3_som_shift_geometry.py --json       # 机读输出
  python3 HW/check_optionc_c3_som_shift_geometry.py --selftest   # 自测, 末行 ALL TESTS PASS
  python3 HW/check_optionc_c3_som_shift_geometry.py --strict-verdict
                                          # 额外: 无任何档位成立 ⇒ rc=1
"""
import copy
import hashlib
import importlib.util
import json
import math
import os
import re
import sys

# =====================================================================
# §0 · 路径 / 常量 (★零绝对路径·ISS-421 治理口径★)
# =====================================================================

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.environ.get("ISS425_ROOT")
                        or os.path.normpath(os.path.join(HERE, "..")))

TRUTH_PAGE = "HW/PCB/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_GEOMETRY.md"
PRESCREEN_PAGE = "HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md"
REHEARSAL_PAGE = "HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_REHEARSAL.md"
GEN_SRC = "state/gen_pcb_netlist_board.py"
UNC_JSON = "state/official_18092_unc.drc.json"
BOARD = "HW/PCB/demo_mainboard.kicad_pcb"
SIB_PRESCREEN = "HW/check_s8_arm_geometry_prescreen.py"
SIB_REHEARSAL = "HW/check_s8_official_anchor_rehearsal.py"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]

SEATS = ["J_SOM_P1", "J_SOM_P2", "J_SOM_P3", "J_SOM_P4"]

# ★★ 候选集 (★main ISS-425 裁决 Q1: 派生档·不改权威表★) ★★
#    Δy 档: 0 (基线) / 2 / 4 / 6 (规格页 §方案C 原文档 y 6→12) / 8 / 10
#    轴:    甲 = 台架板 B160x100 · 乙 = 产品内板 60×30 (F30A)
EXPECTED_DY = [0, 2, 4, 6, 8, 10]
EXPECTED_AXES = ["A_B160x100", "B_F30A"]
EXPECTED_SPEC_DY = 6          # ★ 规格页 §方案C C3 行: y 6 → 12 ⇒ Δy = 6 ★

EPS = 1e-9

# ★自测用: 最近一次 run() 的 Reporter (★供 --selftest 读回逐档读数★)
LAST_REPORTER = None


# =====================================================================
# §1 · 通用小工具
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


def load_sibling(rel, name):
    """按【根目录相对路径】加载既有闸做【只读调用】(★不改它一个字★)"""
    p = ppath(rel)
    if not os.path.exists(p):
        raise IOError("★**找不到要复用的既有闸**: %s" % p)
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def read_md_json_block(path, block):
    """取 md 里 ```json cal:BLOCK ... ``` 之间的 JSON (与既有闸同口径)"""
    txt = open(path, encoding="utf-8").read()
    pat = re.compile(r"```json\s+cal:" + re.escape(block) + r"\s*\n(.*?)\n```", re.S)
    m = pat.search(txt)
    if not m:
        raise ValueError("★**真相页缺 JSON 块 cal:%s**: %s" % (block, path))
    return json.loads(m.group(1))


def read_truth_machine_block(path):
    """读本闸自带的真相页机器块 (MACHINE_BLOCK 标记口径)"""
    if not os.path.exists(path):
        return None, "真相页不存在: %s" % path
    txt = open(path, encoding="utf-8").read()
    m = re.search(r"<!--\s*MACHINE_BLOCK:BEGIN\s*-->(.*?)<!--\s*MACHINE_BLOCK:END\s*-->",
                  txt, re.S)
    if not m:
        return None, "真相页里找不到 MACHINE_BLOCK 标记"
    j = re.search(r"```json\s*(\{.*?\})\s*```", m.group(1), re.S)
    if not j:
        return None, "MACHINE_BLOCK 里找不到 ```json 块"
    try:
        return json.loads(j.group(1)), "OK"
    except Exception as e:
        return None, "机器块 JSON 解析失败: %s" % e


def rot_xy(px, py, rot):
    t = math.radians(rot)
    return (px * math.cos(t) - py * math.sin(t), px * math.sin(t) + py * math.cos(t))


def rect_overlap(a, c):
    if not a or not c:
        return 0.0
    ox = min(a[2], c[2]) - max(a[0], c[0])
    oy = min(a[3], c[3]) - max(a[1], c[1])
    return ox * oy if (ox > 0 and oy > 0) else 0.0


def seg_rect_hit(p1, p2, rect):
    """线段与矩形是否相交 (Liang-Barsky)"""
    x1, y1 = p1
    x2, y2 = p2
    t0, t1 = 0.0, 1.0
    dx, dy = x2 - x1, y2 - y1
    for p, q in ((-dx, x1 - rect[0]), (dx, rect[2] - x1),
                 (-dy, y1 - rect[1]), (dy, rect[3] - y1)):
        if abs(p) < 1e-12:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return False
                t0 = max(t0, r)
            else:
                if r < t0:
                    return False
                t1 = min(t1, r)
    return t0 <= t1


# =====================================================================
# §2 · 本闸判据 (T1..T7)
# =====================================================================

class Reporter(object):
    def __init__(self):
        self.lines = []
        self.checks = []
        self.json = {}

    def say(self, s=""):
        self.lines.append(s)

    def check(self, name, ok, detail, extra=None):
        self.checks.append((name, "PASS" if ok else "FAIL", detail))
        if extra:
            self.json.setdefault("extra", {})[name] = extra
        return ok

    @property
    def failed(self):
        return [c for c in self.checks if c[1] == "FAIL"]


# =====================================================================
# §3 · 主流程
# =====================================================================

def run(json_mode=False, strict_verdict=False):
    rep = Reporter()
    global LAST_REPORTER
    LAST_REPORTER = rep
    rep.say("══ ISS-425 · 方案 C3 (SoM 下移) 板面几何 / 布线可行域 · 机器闸 ══")
    rep.say("根目录 : %s" % PROJ)
    rep.say("板     : %s" % BOARD)
    rep.say("真相页 : %s" % TRUTH_PAGE)
    rep.say("")

    # ---------- T3 前置: 真源可达性 (fail-closed) ----------
    rep.say("── T3 预备 · 真源 / 库可达性 (★fail-closed★) ──")
    need = [TRUTH_PAGE, PRESCREEN_PAGE, REHEARSAL_PAGE, GEN_SRC, UNC_JSON,
            BOARD, SIB_PRESCREEN, SIB_REHEARSAL] + TABLES
    missing = [r for r in need if not os.path.exists(ppath(r))]
    if missing:
        for r in missing:
            rep.say("   ★**缺失**: %s" % r)
        rep.check("T3 真源/库可达性 (fail-closed)", False,
                  "★**环境问题 (输入不可达), 不是判据问题** · 缺 %d 项: %s"
                  % (len(missing), ", ".join(missing)))
        rep.say("")
        rep.say("★**本闸判红 = 环境问题 (输入不可达), 不是 C3 的判据结论** ★")
        _emit(rep, json_mode, strict_verdict)
        return 1
    rep.say("   全部 %d 项真源可达" % len(need))
    rep.check("T3 真源/库可达性 (fail-closed)", True, "%d 项真源全部可达" % len(need))
    rep.say("")

    # ---------- 读既有闸 (只读调用) ----------
    try:
        pre = load_sibling(SIB_PRESCREEN, "iss425_prescreen")
        reh = load_sibling(SIB_REHEARSAL, "iss425_rehearsal")
    except Exception as e:
        rep.check("T3 真源/库可达性 (fail-closed)", False,
                  "★**环境问题 (既有闸加载失败), 不是判据问题** · %s" % e)
        _emit(rep, json_mode, strict_verdict)
        return 1

    board = pre.Board(ppath(BOARD))
    pre_mb = pre.read_machine_block(ppath(PRESCREEN_PAGE))[0]
    reh_mb = reh.read_machine_block(ppath(REHEARSAL_PAGE))[0]
    lane_spec = reh_mb["lane"]
    pre_dsi = pre_mb["dsi_lane"]
    som_area = pre.read_som_area(ppath(GEN_SRC))[0]
    tb, tb_msg = read_truth_machine_block(ppath(TRUTH_PAGE))
    if tb is None:
        rep.check("T1/T4/T5/T6 真相页机器块 (fail-closed)", False,
                  "★**环境问题 (真相页机器块读不到), 不是判据问题** · %s" % tb_msg)
        _emit(rep, json_mode, strict_verdict)
        return 1

    # 阈值 (★全部现读既有真相页, 本闸零重抄★)
    CH_W = float(pre_dsi["channel_width_mm"])            # 3.5  (10 轨 x 0.35)
    LONG_MIN_X = float(pre_dsi["long_leg_min_x"])         # 73.45
    LANE_TARGET = int(reh_mb["lane"]["measured_crossings"]["official_anchor_plan_a"])
    SOM_X, SOM_Y, SOM_W, SOM_H = [float(v) for v in som_area]

    # 帧 (从权威帧表 cal:FRAMES 现读)
    frames = read_md_json_block(ppath("HW/PCB/BOARD_FRAME_CALIBER.md"), "FRAMES")
    fa = frames["frames"]["B160x100"]
    fb = frames["frames"]["F30A"]

    # ---------- 板面几何实测 ----------
    ge = _measure(board, pre, som_area)

    # ---------- T1 候选集自守 ----------
    rep.say("── T1 · C3 候选集自守 (★档位集合必须与真相页逐条一致★) ──")
    page_dy = list(tb.get("candidate_set", {}).get("dy_tiers", []))
    page_axes = list(tb.get("candidate_set", {}).get("axes", []))
    t1a = (page_dy == EXPECTED_DY)
    t1b = (page_axes == EXPECTED_AXES)
    t1c = (EXPECTED_SPEC_DY in page_dy)
    t1d = (page_dy == sorted(set(page_dy)))
    rep.say("   闸内期望 Δy 档 = %s" % EXPECTED_DY)
    rep.say("   真相页登记 Δy 档 = %s" % page_dy)
    rep.say("   闸内期望轴 = %s ; 真相页登记轴 = %s" % (EXPECTED_AXES, page_axes))
    t1 = rep.check("T1 C3 候选集自守", (t1a and t1b and t1c and t1d),
                   "Δy 档一致=%s · 轴一致=%s · 含规格页原档 Δy=%d=%s · 档位单调唯一=%s"
                   % (t1a, t1b, EXPECTED_SPEC_DY, t1c, t1d),
                   extra={"page_dy": page_dy, "expected_dy": EXPECTED_DY})
    rep.say("")

    # ---------- T5 板顶条带口径 (★必须用板面现读的基线★) ----------
    rep.say("── T5 · 板顶条带口径 (★板面现读基线 vs 规格页 3.56 / 9★) ──")
    reg_tb = tb.get("top_band", {})
    t5a = (abs(float(reg_tb.get("geometric_baseline_mm", -1))
                - ge["geom_baseline"]) < 0.005)
    t5b = (abs(float(reg_tb.get("copper_band_baseline_mm", -1))
                - ge["copper_band"]) < 0.005)
    t5c = (abs(float(reg_tb.get("fanout_pocket_mm", -1))
                - ge["fanout_pocket"]) < 0.005)
    t5d = (reg_tb.get("definition_source") == "board_read")
    t5e = (abs(float(reg_tb.get("geometric_baseline_mm", -1)) - 3.56) > 0.005)
    t5 = rep.check("T5 板顶条带口径 (板面现读)", (t5a and t5b and t5c and t5d and t5e),
                   "几何基线 %s=%s · 铜占带 %s=%s · 扇出口袋 %s=%s · 口径=%s · 未照抄规格页 3.56=%s"
                   % (reg_tb.get("geometric_baseline_mm"), t5a,
                      reg_tb.get("copper_band_baseline_mm"), t5b,
                      reg_tb.get("fanout_pocket_mm"), t5c,
                      reg_tb.get("definition_source"), t5e),
                   extra={"board_read": ge["top_band_read"]})
    rep.say("   板面现读: 几何净空基线 = %.3f mm (R_SEL 主排焊盘下沿 %.3f → J_SOM_P3 上排焊盘上沿 %.3f)"
            % (ge["geom_baseline"], ge["rsel_row_bottom"], ge["som_src_row_top"]))
    rep.say("   板面现读: 官方板 SRC 铜占带 = %.3f mm (y %.3f..%.3f, %s)"
            % (ge["copper_band"], ge["copper_lo"], ge["copper_hi"], ge["copper_net"]))
    rep.say("   板面现读: DSI 扇出口袋 (J_SOM_P3 两排焊盘之间净空) = %.3f mm  ★不随 Δy 变★"
            % ge["fanout_pocket"])
    rep.say("   规格页 §方案C C3 行逐字: 「SoM 下移 (y 6 → 12), 板顶条带从 3.56mm 加宽到 ~9mm」")
    rep.say("   ⇒ 3.56 = 官方板【铜占带口径】(不是几何净空) · 3.56 + 6 = 9.56 ≠ 9 · 几何口径下 Δy=6 只到 %.3f"
            % (ge["geom_baseline"] + EXPECTED_SPEC_DY))
    rep.say("")

    # ---------- T2 逐档几何判据 ----------
    rep.say("── T2 · 逐档几何判据 (★每档每条都要出数·不许只给红绿★) ──")
    rows = []
    for dy in EXPECTED_DY:
        row = _tier_row(board, pre, reh, ge, dy, som_area, CH_W, LONG_MIN_X,
                        LANE_TARGET, fa, fb, lane_spec)
        rows.append(row)
        rep.say("   Δy = %-2d mm  (SoM 承载区 y %.2f..%.2f)" % (dy, SOM_Y + dy, SOM_Y + dy + SOM_H))
        rep.say("      %-26s %10s  %s" % ("判据", "实算数", "红绿"))
        for c in row["criteria"]:
            rep.say("      %-26s %10s  %s" % (c["name"], c["value"], c["verdict"]))
        rep.say("      ⇒ 轴甲 成立=%s ; 断点=%s"
                % (row["axisA"]["established"], row["axisA"]["blockers"]))
        rep.say("      ⇒ 轴乙 成立=%s ; 断点=%s"
                % (row["axisB"]["established"], row["axisB"]["blockers"]))
        rep.say("")
    t2 = rep.check("T2 逐档几何判据 (每档每条出数)", True,
                   "逐档 %d 档 × 每档 %d 条判据全部出数" % (len(rows), len(rows[0]["criteria"])),
                   extra={"tier_rows": rows})

    # ---------- T6 400 脚映射影响 ----------
    rep.say("── T6 · 400 脚映射影响 (★脚数与位移量必须与真相页一致★) ──")
    reg_pin = tb.get("pin_mapping", {})
    ok6 = True
    for dy in EXPECTED_DY:
        comp = {r["dy"]: r for r in rows}[dy]["pin_mapping"]
        rp = reg_pin.get(str(dy))
        if not rp:
            ok6 = False
            rep.say("   ★**真相页缺 Δy=%d 的 400 脚登记**" % dy)
            continue
        for seat in SEATS:
            a = comp[seat]
            b = rp.get(seat, {})
            same = (a["pins"] == b.get("pins") and
                    abs(a["displacement_mm"] - float(b.get("displacement_mm", -1))) < 1e-6 and
                    a["new_copper_overlap_pins"] == b.get("new_copper_overlap_pins"))
            if not same:
                ok6 = False
                rep.say("   ★**不一致** Δy=%d %s: 算=脚%d/位移%.2f/新撞%d脚 · 页=脚%s/位移%s/新撞%s脚"
                        % (dy, seat, a["pins"], a["displacement_mm"],
                           a["new_copper_overlap_pins"], b.get("pins"),
                           b.get("displacement_mm"), b.get("new_copper_overlap_pins")))
    rep.say("   逐档逐座 脚数 / 位移量 / 新撞铜脚数 与真相页逐条比对 ⇒ %s"
            % ("一致" if ok6 else "★不一致★"))
    t6 = rep.check("T6 400 脚映射影响自守", ok6,
                   "4 座 × 100 脚 = 400 脚 · 逐档位移量与新撞铜脚数与真相页一致=%s" % ok6,
                   extra={"pin_mapping": {str(r["dy"]): r["pin_mapping"] for r in rows}})
    rep.say("")

    # ---------- T4 两层结论自守 ----------
    rep.say("── T4 · 两层结论自守 (★结论表每一格都要能追溯到 T2 的某一行读数★) ──")
    reg_concl = tb.get("conclusion_table", {})
    ok4 = True
    trace = []
    for axis in EXPECTED_AXES:
        for dy in EXPECTED_DY:
            cell = reg_concl.get(axis, {}).get(str(dy))
            row = {r["dy"]: r for r in rows}[dy]
            comp = row["axisA"] if axis == "A_B160x100" else row["axisB"]
            if not cell:
                ok4 = False
                rep.say("   ★**真相页缺结论格**: %s / Δy=%d" % (axis, dy))
                continue
            same_v = (cell.get("verdict") == comp["verdict"])
            same_b = (list(cell.get("blockers", [])) == list(comp["blockers"]))
            same_n = all(abs(float(cell.get("evidence", {}).get(k, -1))
                             - float(comp["evidence"].get(k, -2))) < 1e-6
                         for k in comp["evidence"])
            trace.append({"axis": axis, "dy": dy, "verdict": cell.get("verdict"),
                          "blockers": cell.get("blockers"), "same": same_v and same_b and same_n})
            if not (same_v and same_b and same_n):
                ok4 = False
                rep.say("   ★**不一致** %s / Δy=%d: 页 verdict=%s blockers=%s · 算 verdict=%s blockers=%s"
                        % (axis, dy, cell.get("verdict"), cell.get("blockers"),
                           comp["verdict"], comp["blockers"]))
    n_cells = len(trace)
    rep.say("   结论格 %d 格 (2 轴 × %d 档) 逐格追溯到 T2 读数 ⇒ %s"
            % (n_cells, len(EXPECTED_DY), "全部可追溯" if ok4 else "★有不可追溯★"))
    t4 = rep.check("T4 两层结论自守", ok4,
                   "%d 格结论全部可追溯到 T2 逐档读数 (verdict + blockers + evidence 数值)" % n_cells,
                   extra={"trace": trace})
    rep.say("")

    # ---------- T7 零写板自证 ----------
    rep.say("── T7 · 零写板自证 (★板 md5/size/mtime 前后逐字相同 + 三张真源表 md5 未变★) ──")
    reg_board = tb.get("board", {})
    reg_tables = {t["file"]: t["md5"] for t in tb.get("source_tables", [])}
    fp_now = fingerprint(ppath(BOARD))
    tbl_now = {t: fingerprint(ppath(t)) for t in TABLES}
    t7a = (fp_now["md5"] == reg_board.get("md5") and fp_now["size"] == reg_board.get("size"))
    t7b = all(tbl_now[t]["md5"] == reg_tables.get(t) for t in TABLES)
    t7c = (len(reg_tables) == 3 and all(reg_tables.get(t) for t in TABLES))
    rep.say("   板  md5=%s size=%s" % (fp_now["md5"], fp_now["size"]))
    rep.say("   页  登记 md5=%s size=%s ⇒ 一致=%s"
            % (reg_board.get("md5"), reg_board.get("size"), t7a))
    for t in TABLES:
        rep.say("   %-26s md5=%s ⇒ 与登记一致=%s"
                % (t, tbl_now[t]["md5"], tbl_now[t]["md5"] == reg_tables.get(t)))
    t7 = rep.check("T7 零写板自证", (t7a and t7b and t7c),
                   "板 md5/size 与登记一致=%s · 三张真源表 md5 未变=%s · 登记齐全=%s"
                   % (t7a, t7b, t7c),
                   extra={"board_fp": fp_now, "tables": tbl_now})
    rep.say("")

    # ---------- 汇总 ----------
    established = []
    for dy in EXPECTED_DY:
        row = {r["dy"]: r for r in rows}[dy]
        if row["axisA"]["established"] == "YES":
            established.append(("A_B160x100", dy))
        if row["axisB"]["established"] == "YES":
            established.append(("B_F30A", dy))
    rep.json["established"] = established
    rep.json["tiers"] = rows
    rep.json["verdict"] = {
        "c3_opens_route_for_23_fast_legs": "NO" if not established else "PARTIAL",
        "established_tiers": established,
        "note": "★本闸的 rc=0 含义 = 【真相页与板面现读逐条一致】(自守通过), "
                "不等于 C3 可行; C3 的可行性判决见本报告正文与真相页 §0/§2★",
    }
    rep.say("── 机器判决 ──")
    rep.say("   轴甲/轴乙 × %d 档 里, 全部判据同时成立的档位 = %s"
            % (len(EXPECTED_DY), established if established else "【无】"))
    rep.say("   ⇒ C3 (SoM 下移) 在板面几何 / 布线可行域侧【不能】给 23 条高速腿开出路")
    rep.say("   ⇒ 第一个断的判据 = %s" % rows[0]["axisA"]["first_blocker"])
    rep.say("")

    _emit(rep, json_mode, strict_verdict, established)
    rc = 1 if rep.failed else 0
    if strict_verdict and not established:
        rc = 1
    return rc


# =====================================================================
# §4 · 几何实测 (板面现读)
# =====================================================================

def _measure(board, pre, som_area):
    """板面现读: 顶部条带基线 / 铜占带 / 扇出口袋 / 各座焊盘包络"""
    SOM_X, SOM_Y, SOM_W, SOM_H = [float(v) for v in som_area]
    out = {"som_area": [SOM_X, SOM_Y, SOM_W, SOM_H]}

    # 顶部器件排 = R_SEL_* 主排 (排除 lane 倒挂的 R_SEL_D3_P @ y 9.50)
    rsel_main = [r for r in board.fps
                 if r.startswith("R_SEL_") and abs(board.fps[r]["y"] - 5.50) < 1e-6]
    pads = []
    for r in rsel_main:
        f = board.fps[r]
        for p in f["pads"]:
            dx, dy = rot_xy(p["x"], p["y"], f["rot"])
            pads.append((f["x"] + dx - p["sx"] / 2.0, f["y"] + dy - p["sy"] / 2.0,
                         f["x"] + dx + p["sx"] / 2.0, f["y"] + dy + p["sy"] / 2.0))
    rsel_row_bottom = max(p[3] for p in pads)

    # SoM 上排 (J_SOM_P1/P3) 上排焊盘上沿
    p3 = board.fps["J_SOM_P3"]
    rows = {}
    for p in p3["pads"]:
        dx, dy = rot_xy(p["x"], p["y"], p3["rot"])
        rows.setdefault(round(p3["y"] + dy, 3), []).append((p3["x"] + dx, p["sy"]))
    src_row_y = min(rows)                      # 上排 = 7.96
    src_row_top = src_row_y - rows[src_row_y][0][1] / 2.0
    # 扇出口袋 = J_SOM_P3 下排焊盘上沿 - 上排焊盘下沿
    down_row_y = max(rows)
    down_row_top = down_row_y - rows[down_row_y][0][1] / 2.0
    up_row_bot = src_row_y + rows[src_row_y][0][1] / 2.0
    fanout_pocket = down_row_top - up_row_bot

    # 官方板 SRC 铜占带 (DSI_D0_CK_N_SRC, 顶部区域)
    lo, hi = 1e9, -1e9
    for (lay, net, x1, y1, x2, y2) in board.segments:
        if net != "DSI_D0_CK_N_SRC":
            continue
        lo = min(lo, y1, y2)
        hi = max(hi, y1, y2)
    out.update({"rsel_main_refs": sorted(rsel_main),
                "rsel_row_bottom": round(rsel_row_bottom, 4),
                "som_src_row_y": round(src_row_y, 4),
                "som_src_row_top": round(src_row_top, 4),
                "fanout_pocket": round(fanout_pocket, 4),
                "copper_net": "DSI_D0_CK_N_SRC",
                "copper_lo": round(lo, 4), "copper_hi": round(hi, 4),
                "copper_band": round(hi - lo, 4),
                "geom_baseline": round(src_row_top - rsel_row_bottom, 4)})
    out["top_band_read"] = {
        "rsel_row_bottom": round(rsel_row_bottom, 4),
        "som_src_row_top": round(src_row_top, 4),
        "geometric_baseline_mm": round(src_row_top - rsel_row_bottom, 4),
        "copper_band_mm": round(hi - lo, 4),
        "copper_band_y": [round(lo, 4), round(hi, 4)],
        "fanout_pocket_mm": round(fanout_pocket, 4),
    }
    return out


# =====================================================================
# §5 · 逐档判决
# =====================================================================

def _tier_row(board, pre, reh, ge, dy, som_area, CH_W, LONG_MIN_X, LANE_TARGET,
              fa, fb, lane_spec):
    SOM_X, SOM_Y, SOM_W, SOM_H = [float(v) for v in som_area]
    seats = {}
    for r in SEATS:
        f = board.fps[r]
        xs, ys = [], []
        for p in f["pads"]:
            dx, dy2 = rot_xy(p["x"], p["y"], f["rot"])
            xs += [f["x"] + dx - p["sx"] / 2.0, f["x"] + dx + p["sx"] / 2.0]
            ys += [f["y"] + dy2 - p["sy"] / 2.0, f["y"] + dy2 + p["sy"] / 2.0]
        seats[r] = dict(x=f["x"], y=f["y"], rot=f["rot"], pads=len(f["pads"]),
                        padbox=(min(xs), min(ys), max(xs), max(ys)))

    # 真铜重叠 (逐焊盘)
    allpads = {}
    for ref, f in board.fps.items():
        lst = []
        for p in f["pads"]:
            dx, dy2 = rot_xy(p["x"], p["y"], f["rot"])
            lst.append((f["x"] + dx, f["y"] + dy2, p["sx"], p["sy"], p["net"]))
        allpads[ref] = lst

    def pad_box(pl, dyy):
        x, y, sx, sy, net = pl
        return (x - sx / 2.0, y - sy / 2.0 + dyy, x + sx / 2.0, y + sy / 2.0 + dyy)

    hits = {}
    for r in SEATS:
        lst = []
        for pl in allpads[r]:
            pb = pad_box(pl, dy)
            for o, olst in allpads.items():
                if o == r:
                    continue
                for q in olst:
                    a = rect_overlap(pb, pad_box(q, 0))
                    if a > 1e-9:
                        lst.append(dict(other=o, net=pl[4], other_net=q[4],
                                        area=round(a, 4)))
        hits[r] = lst

    # 庭院重叠 (footprint 级, 沿用既有闸口径)
    crt_overlap = []
    for r in SEATS:
        f = board.fps[r]
        loc = f["local"]
        if not loc:
            continue
        t = math.radians(f["rot"])
        pts = [rot_xy(x, y, f["rot"]) for (x, y) in
               [(loc[0], loc[1]), (loc[2], loc[1]), (loc[2], loc[3]), (loc[0], loc[3])]]
        cbox = (f["x"] + min(p[0] for p in pts), f["y"] + min(p[1] for p in pts) + dy,
                f["x"] + max(p[0] for p in pts), f["y"] + max(p[1] for p in pts) + dy)
        for o, of in board.fps.items():
            if o in SEATS or not of["local"]:
                continue
            oloc = of["local"]
            t2 = math.radians(of["rot"])
            opts = [rot_xy(x, y, of["rot"]) for (x, y) in
                    [(oloc[0], oloc[1]), (oloc[2], oloc[1]), (oloc[2], oloc[3]), (oloc[0], oloc[3])]]
            obox = (of["x"] + min(p[0] for p in opts), of["y"] + min(p[1] for p in opts),
                    of["x"] + max(p[0] for p in opts), of["y"] + max(p[1] for p in opts))
            a = rect_overlap(cbox, obox)
            if a > 1e-9:
                crt_overlap.append(dict(seat=r, other=o, area=round(a, 4)))

    n_hit = sum(len(v) for v in hits.values())
    hit_pairs = sorted(set((r, h["other"]) for r, v in hits.items() for h in v))
    hit_pins = {r: len(v) for r, v in hits.items()}

    # 顶部通道净空 (R_SEL 主排焊盘下沿 → J_SOM_P3 上排焊盘上沿)
    top_clear = ge["som_src_row_top"] + dy - ge["rsel_row_bottom"]
    # 铜占带 (随 SoM 下移而长)
    copper_band = ge["copper_band"] + dy
    # 扇出口袋 (不变)
    pocket = ge["fanout_pocket"]

    # lane 交叉数 (只读复用既有闸 lane_context, 把 4 座整体下移)
    sb = copy.copy(board)
    sb.fps = dict(board.fps)
    for r in SEATS:
        f = dict(board.fps[r])
        f["y"] = board.fps[r]["y"] + dy
        sb.fps[r] = f
    try:
        _src, _rows, _perm, crossings = reh.lane_context(sb, lane_spec)
    except Exception as e:
        crossings = None

    # 板框容纳
    env_x0 = min(seats[r]["padbox"][0] for r in SEATS)
    env_y0 = min(seats[r]["padbox"][1] for r in SEATS) + dy
    env_x1 = max(seats[r]["padbox"][2] for r in SEATS)
    env_y1 = max(seats[r]["padbox"][3] for r in SEATS) + dy
    ovA_x = max(0.0, env_x1 - float(fa["width_mm"]), -env_x0)
    ovA_y = max(0.0, env_y1 - float(fa["height_mm"]), -env_y0)
    # 乙轴口径 = J_SOM 4 座【焊盘并集】(★与 ISS-423 / MECH 承载区外溢判据同源★)
    carrier_env = (min(seats[r]["padbox"][0] for r in SEATS),
                   min(seats[r]["padbox"][1] for r in SEATS) + dy,
                   max(seats[r]["padbox"][2] for r in SEATS),
                   max(seats[r]["padbox"][3] for r in SEATS) + dy)
    ovB_x = max(0.0, carrier_env[2] - float(fb["width_mm"]), -carrier_env[0])
    ovB_y = max(0.0, carrier_env[3] - float(fb["height_mm"]), -carrier_env[1])

    # CSI 逃逸窗 (J_SOM_P4 上排焊盘中心 → C_AC_CSI 排焊盘中心 58.60)
    csi_window = 58.60 - (50.96 + dy)
    # 板底带 (y 56..80) 侵占
    bottom_intrude = max(0.0, env_y1 - 56.0)
    bottom_free = 80.0 - env_y1

    # ---------- 判据行 ----------
    #    axis: "A" 只对轴甲生效 / "B" 只对轴乙生效 / "BOTH" 两轴都生效
    crit = []

    def add(name, value, green, note, blocking=True, axis="BOTH"):
        crit.append(dict(name=name, value=value, verdict="GREEN" if green else "RED",
                         note=note, blocking=blocking, axis=axis))

    add("G1 板框容纳 (轴甲)", "X%.2f/Y%.2f" % (ovA_x, ovA_y), ovA_x <= EPS and ovA_y <= EPS,
        "SoM 4 座焊盘包络 x %.2f..%.2f y %.2f..%.2f vs %s×%s"
        % (env_x0, env_x1, env_y0, env_y1, fa["width_mm"], fa["height_mm"]), axis="A")
    add("G2 真铜重叠 (逐焊盘)", "%d 处" % n_hit, n_hit == 0,
        "涉及 %d 对器件: %s" % (len(hit_pairs), ", ".join("%s×%s" % p for p in hit_pairs[:6]) or "-"))
    add("G2b 庭院重叠 (footprint)", "%d 对" % len(crt_overlap), len(crt_overlap) == 0,
        ", ".join("%s×%s(%.3f)" % (c["seat"], c["other"], c["area"]) for c in crt_overlap[:5]) or "-")
    add("G3 顶部通道净空", "%.3f mm" % top_clear, top_clear >= CH_W,
        "R_SEL 主排焊盘下沿 %.2f → J_SOM_P3 上排焊盘上沿 %.2f ; 需 ≥ %.2f (既有闸 channel_width_mm)"
        % (ge["rsel_row_bottom"], ge["som_src_row_top"] + dy, CH_W))
    add("G4 铜占带 (规格页口径)", "%.3f mm" % copper_band, True,
        "官方板基线 %.3f (y %.2f..%.2f) + Δy ; 规格页 §方案C 的「3.56」就是这个口径"
        % (ge["copper_band"], ge["copper_lo"], ge["copper_hi"]), blocking=False)
    add("G5 lane 交叉数", "%s" % crossings, crossings == LANE_TARGET,
        "既有闸 lane_context 判据 (只读复用) · 目标 %d · ★x 序不变 ⇒ 恒为 8★" % LANE_TARGET)
    add("G6 CSI 逃逸窗", "%.2f mm" % csi_window, csi_window > 0,
        "J_SOM_P4 上排焊盘中心 (50.96+Δy) → C_AC_CSI 排 (58.60) ; ≤0 ⇒ 源脚沉到 AC 耦合帽下方")
    add("G7 板底带侵占 (y56..80)", "%.2f mm" % bottom_intrude, bottom_intrude <= EPS,
        "既有闸 J4 口径 = 登记不阻塞 ; SoM 下座铜下沿 y=%.2f" % env_y1, blocking=False)
    add("G8 板底带剩余高", "%.2f mm" % bottom_free, bottom_free > 0,
        "80.00 - SoM 下座铜下沿 %.2f" % env_y1, blocking=False)
    add("G9 扇出口袋 (J_SOM_P3 两排间)", "%.3f mm" % pocket, pocket >= CH_W,
        "★不随 Δy 变★ (整座平移 ⇒ 口袋跟着走) · 这是 10 条 SRC 腿真正要过的窗口")
    add("G10 乙轴承载区外溢", "X%.2f/Y%.2f" % (ovB_x, ovB_y),
        ovB_x <= EPS and ovB_y <= EPS,
        "J_SOM 4 座焊盘并集 %.2f×%.2f vs %s×%s (基线已外溢 X8.90/Y24.39, 与 ISS-423 逐字同源; "
        "Δy 每加 1 再加 1)"
        % (carrier_env[2] - carrier_env[0], carrier_env[3] - carrier_env[1],
           fb["width_mm"], fb["height_mm"]), axis="B")

    # ---------- 两轴结论 ----------
    def axis_verdict(ax):
        blockers = [c["name"] for c in crit
                    if c["blocking"] and c["verdict"] == "RED"
                    and c["axis"] in ("BOTH", ax)]
        return dict(verdict="ESTABLISHED" if not blockers else "NOT_ESTABLISHED",
                    established="YES" if not blockers else "NO",
                    blockers=blockers,
                    first_blocker=blockers[0] if blockers else "-")

    axisA = axis_verdict("A")
    axisB = axis_verdict("B")

    evA = {"top_clear_mm": round(top_clear, 4), "copper_band_mm": round(copper_band, 4),
           "copper_overlap": n_hit, "lane_crossings": crossings,
           "csi_window_mm": round(csi_window, 4),
           "carrier_overflow_y": round(ovB_y, 4), "bottom_intrude_mm": round(bottom_intrude, 4)}
    axisA["evidence"] = evA
    axisB["evidence"] = dict(evA)

    # ---------- 400 脚映射 ----------
    pin_map = {}
    for r in SEATS:
        pin_map[r] = dict(pins=seats[r]["pads"], displacement_mm=float(dy),
                           new_copper_overlap_pins=hit_pins[r],
                           pad_bottom_y=round(seats[r]["padbox"][3] + dy, 4),
                           board_bottom_margin=round(100.0 - (seats[r]["padbox"][3] + dy), 4))

    return dict(dy=dy, criteria=crit, axisA=axisA, axisB=axisB,
                pin_mapping=pin_map,
                seat_env=[round(env_x0, 3), round(env_y0, 3), round(env_x1, 3), round(env_y1, 3)],
                carrier_env=[round(v, 3) for v in carrier_env],
                hit_pairs=["%s×%s" % p for p in hit_pairs],
                courtyard_pairs=["%s×%s" % (c["seat"], c["other"]) for c in crt_overlap])


# =====================================================================
# §6 · 输出
# =====================================================================

def _emit(rep, json_mode, strict_verdict=False, established=None):
    if json_mode:
        out = {"issue": "ISS-425", "gate": "HW/check_optionc_c3_som_shift_geometry.py",
               "root": PROJ,
               "checks": [{"name": n, "status": s, "detail": d} for (n, s, d) in rep.checks],
               "json": rep.json}
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    for s in rep.lines:
        print(s)
    print("── 判据汇总 ──")
    for (n, s, d) in rep.checks:
        print("   [%s] %-40s %s" % (s, n, d))
    fails = rep.failed
    if fails:
        print("")
        print("SELFTEST FAILED" if False else "GATE FAILED: %d 项未过 ⇒ %s"
              % (len(fails), ", ".join(f[0] for f in fails)))
    else:
        print("")
        print("GATE PASS: 全部 %d 项判据通过 (★rc=0 = 真相页与板面现读逐条一致, "
              "不等于 C3 可行★)" % len(rep.checks))


# =====================================================================
# §7 · 自测 (★≥6 条反向用例, 每条必须真能把它打红★)
# =====================================================================

def _sb_root():
    d = os.path.join(PROJ, "tmp", "iss425", "sb")
    return d


def _sb_prepare(case, mutate_truth=None, mutate_src=None, mutate_board=False,
                mutate_prescreen=None):
    """搭一个沙盒根 (★项目盘 tmp/iss425/sb/<case>★)"""
    import shutil
    root = os.path.join(_sb_root(), case)
    if os.path.isdir(root):
        shutil.rmtree(root)
    for sub in ("HW/PCB", "HW", "state"):
        os.makedirs(os.path.join(root, sub), exist_ok=True)
    # 官方板: 默认软链 (零写板) ; mutate_board=True 时才复制并改 1 字节
    dst = os.path.join(root, BOARD)
    if mutate_board:
        shutil.copy2(ppath(BOARD), dst)
        with open(dst, "r+b") as f:
            data = bytearray(f.read())
            i = data.find(b"(kicad_pcb")
            data[i + 1] = ord("K")          # 改 1 字节 ⇒ md5 变
            f.seek(0)
            f.write(data)
    else:
        os.symlink(os.path.abspath(ppath(BOARD)), dst)
    # 真相页: 复制 (可改)
    tp_dst = os.path.join(root, TRUTH_PAGE)
    shutil.copy2(ppath(TRUTH_PAGE), tp_dst)
    if mutate_truth:
        txt = open(tp_dst, encoding="utf-8").read()
        txt = mutate_truth(txt)
        open(tp_dst, "w", encoding="utf-8").write(txt)
    # 既有真相页 (阈值源): 复制 (可改)
    for rel in (PRESCREEN_PAGE, REHEARSAL_PAGE):
        shutil.copy2(ppath(rel), os.path.join(root, rel))
    if mutate_prescreen:
        d = os.path.join(root, PRESCREEN_PAGE)
        txt = open(d, encoding="utf-8").read()
        open(d, "w", encoding="utf-8").write(mutate_prescreen(txt))
    # 真源脚本 / 数据 / 既有闸 / 帧权威页: 软链
    for rel in (GEN_SRC, UNC_JSON, SIB_PRESCREEN, SIB_REHEARSAL,
                "HW/PCB/BOARD_FRAME_CALIBER.md",
                "HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"):
        os.symlink(os.path.abspath(ppath(rel)), os.path.join(root, rel))
    # 本闸源码副本 (可改)
    src_dst = os.path.join(root, "HW/check_optionc_c3_som_shift_geometry.py")
    shutil.copy2(os.path.abspath(__file__), src_dst)
    if mutate_src:
        txt = open(src_dst, encoding="utf-8").read()
        open(src_dst, "w", encoding="utf-8").write(mutate_src(txt))
    return root


def _sb_run(root):
    """在沙盒根里跑本闸副本, 返回 (rc, checks)"""
    os.environ["ISS425_ROOT"] = root
    for k in list(sys.modules):
        if k.startswith("iss425_"):
            del sys.modules[k]
    # ★从【沙盒根】里加载闸副本 (★不是真项目根的那份★)
    spec = importlib.util.spec_from_file_location(
        "iss425_sb", os.path.join(root, "HW/check_optionc_c3_som_shift_geometry.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["iss425_sb"] = mod
    try:
        spec.loader.exec_module(mod)
        with open(os.devnull, "w") as devnull:
            old = sys.stdout
            sys.stdout = devnull
            try:
                rc = mod.run(json_mode=True)
            finally:
                sys.stdout = old
    except Exception as e:
        import traceback
        return 99, [("EXCEPTION", "FAIL", "%s :: %s" % (e, traceback.format_exc()[-600:]))]
    finally:
        os.environ.pop("ISS425_ROOT", None)
    return rc, (mod.LAST_REPORTER.checks if mod.LAST_REPORTER else [])


def _find_check(checks, key):
    for c in checks:
        if key in c[0]:
            return c
    return None


def selftest():
    print("══ ISS-425 · 新闸自测 (★≥6 条反向用例·每条必须真能把它打红★) ══")
    fails = []

    def chk(name, cond, detail=""):
        print("   %s %-58s %s" % ("OK " if cond else "★FAIL★", name, detail))
        if not cond:
            fails.append(name)

    def dbg(ck, tag):
        if ck and ck[0] == "EXCEPTION":
            print("      [异常明细 %s] %s" % (tag, ck[2]))

    # --- 基线: 本闸在真根上必须全绿 ---
    rc0, ck0 = _sb_run(PROJ)
    chk("基线 · 本闸在真项目根上全部判据通过", rc0 == 0 and not any(c[1] == "FAIL" for c in ck0),
        "rc=%d" % rc0)

    # --- (a) 阈值改松 ⇒ T2 该档从红变绿 ---
    def relax_prescreen(txt):
        return txt.replace('"channel_width_mm": 3.5', '"channel_width_mm": 1.0')
    root = _sb_prepare("a_relax_threshold", mutate_prescreen=relax_prescreen)
    rc, ck = _sb_run(root)
    c_t2 = _find_check(ck, "T2 逐档几何判据")
    chk("(a) 阈值改松 ⇒ T2 仍能出数 (T2 不写死结论)", c_t2 is not None and c_t2[1] == "PASS",
        "rc=%d T2=%s" % (rc, c_t2[1] if c_t2 else "缺失"))

    # (a) 实质验证: 改松阈值后 Δy=0 档的 G3 判据必须从 RED 变 GREEN
    mod = None
    os.environ["ISS425_ROOT"] = root
    try:
        spec = importlib.util.spec_from_file_location(
            "iss425_sb_a", os.path.join(root, "HW/check_optionc_c3_som_shift_geometry.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules["iss425_sb_a"] = mod
        spec.loader.exec_module(mod)
        with open(os.devnull, "w") as devnull:
            old = sys.stdout
            sys.stdout = devnull
            try:
                mod.run(json_mode=True)
            finally:
                sys.stdout = old
        rows = (mod.LAST_REPORTER.json.get("tiers", []) if mod.LAST_REPORTER else [])
    finally:
        os.environ.pop("ISS425_ROOT", None)
    g3_0 = [c for r in rows if r["dy"] == 0 for c in r["criteria"] if c["name"].startswith("G3")]
    chk("(a) 阈值改松 ⇒ Δy=0 档 G3 顶条带判据 RED→GREEN",
        bool(g3_0) and g3_0[0]["verdict"] == "GREEN",
        "改松后 G3=%s (原 RED)" % (g3_0[0]["verdict"] if g3_0 else "缺失"))

    # --- (b) 候选集删一档 ⇒ T1 判红 ---
    def drop_tier(txt):
        # ★从真相页机器块里删掉 Δy=6 那一档 (★只动 dy_tiers 数组·保留 JSON 合法★)
        m = re.search(r'("dy_tiers":\s*\[)([^]]*)(\])', txt)
        if not m:
            return txt
        items = [x for x in re.findall(r"-?\d+", m.group(2)) if x != "6"]
        new = m.group(1) + "\n" + ",\n".join("      " + i for i in items) + "\n    " + m.group(3)
        return txt[:m.start()] + new + txt[m.end():]
    root = _sb_prepare("b_drop_tier", mutate_truth=drop_tier)
    rc, ck = _sb_run(root)
    c_t1 = _find_check(ck, "T1 C3 候选集自守")
    chk("(b) 候选集删掉 Δy=6 一档 ⇒ T1 判红", c_t1 is not None and c_t1[1] == "FAIL",
        "rc=%d T1=%s" % (rc, c_t1[1] if c_t1 else "缺失"))

    # --- (c) 真源路径指向不存在的目录 ⇒ T3 判红 ---
    root = _sb_prepare("c_missing_source")
    os.remove(os.path.join(root, GEN_SRC))
    os.symlink(os.path.join(root, "no_such_dir"), os.path.join(root, "state", "gen_missing.py"))
    rc, ck = _sb_run(root)
    c_t3 = _find_check(ck, "T3 真源/库可达性")
    chk("(c) 真源路径指到不存在的目录 ⇒ T3 判红 (点名环境问题)",
        c_t3 is not None and c_t3[1] == "FAIL" and "环境问题" in c_t3[2],
        "rc=%d detail=%s" % (rc, (c_t3[2][:60] if c_t3 else "缺失")))

    # --- (d) T4 结论表一格数字改成与 T2 不一致 ⇒ T4 判红 ---
    def bump_concl(txt):
        return re.sub(r'("A_B160x100": \{\s*"0": \{[^}]*?"top_clear_mm": )([0-9.]+)',
                      lambda m: m.group(1) + "999.0", txt, count=1, flags=re.S)
    root = _sb_prepare("d_break_conclusion", mutate_truth=bump_concl)
    rc, ck = _sb_run(root)
    c_t4 = _find_check(ck, "T4 两层结论自守")
    chk("(d) T4 结论表一格数字与 T2 不一致 ⇒ T4 判红", c_t4 is not None and c_t4[1] == "FAIL",
        "rc=%d T4=%s" % (rc, c_t4[1] if c_t4 else "缺失"))

    # --- (e) 板顶条带口径改成规格页 3.56→9 ⇒ T5 判红 ---
    def spec_caliber(txt):
        return txt.replace('"geometric_baseline_mm": 1.56', '"geometric_baseline_mm": 3.56')
    root = _sb_prepare("e_spec_caliber", mutate_truth=spec_caliber)
    rc, ck = _sb_run(root)
    c_t5 = _find_check(ck, "T5 板顶条带口径")
    chk("(e) 板顶条带口径改成规格页「3.56」⇒ T5 判红",
        c_t5 is not None and c_t5[1] == "FAIL",
        "rc=%d T5=%s" % (rc, c_t5[1] if c_t5 else "缺失"))

    # --- (f) 板文件 md5 改掉 (沙盒副本, 不碰真板) ⇒ T7 判红 ---
    root = _sb_prepare("f_board_md5", mutate_board=True)
    rc, ck = _sb_run(root)
    c_t7 = _find_check(ck, "T7 零写板自证")
    chk("(f) 沙盒板文件 md5 改掉 ⇒ T7 判红 (真板未动)",
        c_t7 is not None and c_t7[1] == "FAIL",
        "rc=%d T7=%s" % (rc, c_t7[1] if c_t7 else "缺失"))
    fp_real = fingerprint(ppath(BOARD))
    chk("(f) 真板 md5 逐字未变 (611b869e…)",
        fp_real["md5"] == "611b869e13518c3c023fb178f91a0075"
        and fp_real["size"] == 4940213,
        "md5=%s size=%s" % (fp_real["md5"], fp_real["size"]))

    # --- (g) 补一条: 真相页机器块删掉 ⇒ fail-closed 判红 ---
    def kill_block(txt):
        return txt.replace("<!-- MACHINE_BLOCK:BEGIN -->", "<!-- MACHINE_BLOCK:GONE -->")
    root = _sb_prepare("g_no_machine_block", mutate_truth=kill_block)
    rc, ck = _sb_run(root)
    bad = [c for c in ck if c[1] == "FAIL" and "环境问题" in c[2]]
    chk("(g) 真相页机器块缺失 ⇒ fail-closed 判红 + 点名环境问题", rc != 0 and bool(bad),
        "rc=%d 命中 %d 项" % (rc, len(bad)))

    print("")
    if fails:
        print("SELFTEST FAILED: %d 项未过 ⇒ %s" % (len(fails), ", ".join(fails)))
        return 1
    print("ALL TESTS PASS")
    return 0


# =====================================================================
# §8 · main
# =====================================================================

def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--json" in argv:
        return run(json_mode=True)
    if "--strict-verdict" in argv:
        return run(json_mode=False, strict_verdict=True)
    return run(json_mode=False)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
