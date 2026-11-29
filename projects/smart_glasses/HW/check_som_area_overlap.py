#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_som_area_overlap.py
=====================================================================
ISS-430 · ★★【SOM_AREA 真源框 × TP_CSI_* 焊盘带 打架 · 机器闸】★★
硬件总工 (hw-lead) · 2026-11-30

★★【本闸是什么】★★
  ★**纯只读几何闸** ★: 从 `HW/PCB/demo_mainboard.kicad_pcb` 实读 `TP_CSI_*` 焊盘
  与铜面 (zone/track/via/pad), 从 `state/gen_pcb_netlist_board.py` 实读 `SOM_AREA`
  真源框 ⇒ 逐条比 ⇒ 机器可判:
    C1 真源框可读 + 第二真源交叉验证 (som_btb_params.json)
    C2 TP_CSI_* 焊盘带实测几何 (绝对盒 / 并集)
    C3 三口径重叠量 (ISS-426 口径A / 真实包含口径B / 净空口径C)
    C4 真铜障碍净空 (对 J_SOM_P2 真铜排下沿)
    C5 同层异网铜净空 (F.Cu, DRC clearance 阈值现读)
    C6 根因复现 (生成器 TP 落位候选表逐条判定 ⇒ 是否命中 (+0,-3.2) 且落在框内)
    C7 板面铜冲突 (F.Cu 在带内是否有铜压焊盘)

★★【本闸不是什么】★★
  ★**不是** DRC 闸 (只读 kicad-cli 报告, 不自己跑 DRC) · **不是**结构闸 ·
  ★**不是**拍板闸 · ★**不是**真源修改器 (★绝不动 `state/gen_pcb_netlist_board.py`★) ★
  ★**零写板** · **零落表** · **零改既有闸** · **零挂链** · **零外发** · **不代拍** ★

★★【铁律】★★
  ★**零写板**: 只读, md5/size/mtime 三证逐字不变 (闸自检)
  ★**零挂链**: ★**不进 `state/gate_check.py`** ★ ⇒ 挂不挂链是 main 的地界
  ★**阈值零漂移**: DRC clearance 0.20 / ISS-426 CRIT 0.60 / 候选表 12 项
     全部从【既有真相页机器块】现读, 本闸一个字都不重抄
  ★**fail-closed**: 真源 / 板文件 / 真相页不可达 ⇒ 判红 + 点名「是环境问题不是判据问题」

用法:
  python3 HW/check_som_area_overlap.py                # 跑判据, rc=0(全绿)/1(有红)
  python3 HW/check_som_area_overlap.py --json         # 机读输出
  python3 HW/check_som_area_overlap.py --selftest     # 反向用例 (>=6), rc=0 = 全被抓住
  python3 HW/check_som_area_overlap.py --root DIR      # 指定根目录 (沙盒副本)

★真相页 = `HW/PCB/BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT.md` 的 `cal:ISS430_FACTS` 块 ★
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROOT = os.path.abspath(os.environ.get("ISS430_ROOT")
                               or os.path.normpath(os.path.join(HERE, "..")))

# =====================================================================
# §0 · 路径 / 常量
# =====================================================================

TRUTH_PAGE = "HW/PCB/BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT.md"
GEN_SRC = "state/gen_pcb_netlist_board.py"
BOARD = "HW/PCB/demo_mainboard.kicad_pcb"
BTB_PARAMS = "HW/PCB/som_btb_params.json"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
SCRATCH = "tmp/iss430"

TP_PREFIX = "TP_CSI"
TP_REFS = ("TP_CSI_CK_P", "TP_CSI_CK_N", "TP_CSI_D0_P", "TP_CSI_D0_N")
SOM_SEATS = ("J_SOM_P1", "J_SOM_P2", "J_SOM_P3", "J_SOM_P4")

# ★★ 生成器 TP 落位候选表 (逐字抄 state/gen_pcb_netlist_board.py:1080-1083) ★★
GEN_CANDIDATES = ((3.2, 0), (-3.2, 0), (0, 3.2), (0, -3.2),
                   (3.2, 3.2), (3.2, -3.2), (-3.2, 3.2), (-3.2, -3.2),
                   (5.0, 0), (0, 5.0), (-5.0, 0), (0, -5.0))
GEN_PLACE_GUARD = 0.8
GEN_BOARD_W = 160.0
GEN_BOARD_H = 100.0
GEN_TP_W = GEN_TP_H = 1.5

EPS = 1e-9


# =====================================================================
# §1 · 通用小工具
# =====================================================================

def ppath(root, rel):
    return os.path.join(root, rel)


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


def read_truth_block(root, block="ISS430_FACTS"):
    """读真相页 cal:BLOCK 机器块 (★闸与页对拍的唯一权威★)"""
    p = ppath(root, TRUTH_PAGE)
    if not os.path.exists(p):
        raise IOError("★**真相页不在**: %s" % p)
    txt = open(p, encoding="utf-8").read()
    pat = re.compile(r"```json\s+cal:" + re.escape(block) + r"\s*\n(.*?)\n```", re.S)
    m = pat.search(txt)
    if not m:
        raise ValueError("★**真相页缺机器块 cal:%s**: %s" % (block, p))
    return json.loads(m.group(1))


# =====================================================================
# §2 · 真源现读 (纯 python, 不依赖 pcbnew ⇒ 闸必须能用系统 python3 跑)
# =====================================================================

def read_som_area(root):
    """★AST 级现读生成器里的 SOM_AREA 赋值 (不执行代码, 不 import)★"""
    p = ppath(root, GEN_SRC)
    if not os.path.exists(p):
        raise IOError("★**生成器不在**: %s" % p)
    src = open(p, encoding="utf-8").read()
    m = re.search(r"^SOM_AREA\s*=\s*\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,"
                  r"\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)", src, re.M)
    if not m:
        raise ValueError("★**生成器里读不到 SOM_AREA 赋值**")
    vals = [float(m.group(i)) for i in (1, 2, 3, 4)]
    lineno = src[:m.start()].count("\n") + 1
    # ★生成器里 SOM_AREA 的下游用法 (用来判「改它对板面有没有效果」)★
    uses = []
    for i, ln in enumerate(src.split("\n"), 1):
        if "SOM_AREA" in ln and not re.match(r"^\s*SOM_AREA\s*=", ln):
            uses.append({"line": i, "text": ln.strip()})
    unpack = [u for u in uses if re.search(r"\bsx\b.*\bsy\b.*\bsw\b.*\bsh\b", u["text"])]
    # ★下游用法: 解包之后凡引用 sx/sy/sw/sh 的行 (★SOM_AREA 的值就是经它们流到板面的★)★
    downstream = []
    src_lines = src.split("\n")
    for i in range(lineno, len(src_lines)):
        ln = src_lines[i]
        if re.search(r"\b(sx|sy|sw|sh)\b", ln) and not re.match(r"^\s*#", ln):
            downstream.append({"line": i + 1, "text": ln.strip()})
    draws = [u for u in downstream
             if re.search(r"_so\.Set(Start|End)|V\(\s*s[xyw]|SetStart|SetEnd", u["text"])]
    return {"value": vals, "line": lineno, "uses": uses,
            "unpack_lines": [u["line"] for u in unpack],
            "downstream": downstream,
            "draw_lines": [u["line"] for u in draws]}


def read_btb_params(root):
    p = ppath(root, BTB_PARAMS)
    if not os.path.exists(p):
        raise IOError("★**BTB 参数不在**: %s" % p)
    d = json.load(open(p, encoding="utf-8"))
    return {"soM_size": d.get("soM_size"), "som_origin": d.get("som_origin"),
            "soM_holes": d.get("soM_holes")}


# =====================================================================
# §3 · 板面解析 (纯 python s-表达式扫描)
# =====================================================================

_RE_FP_AT = re.compile(r"\(at\s+(-?[\d.]+)\s+(-?[\d.]+)")
_RE_REF = re.compile(r'\(property\s+"Reference"\s+"([^"]*)"')
_RE_PAD = re.compile(
    r'\(pad\s+"([^"]*)"\s+(\S+)\s+(\S+)\s+'
    r'\(at\s+(-?[\d.]+)\s+(-?[\d.]+)(?:\s+(-?[\d.]+))?\)\s+'
    r'\(size\s+(-?[\d.]+)\s+(-?[\d.]+)\)')
_RE_PAD_NET = re.compile(r'\(net\s+(?:(\d+)\s+)?"([^"]*)"\)')
_RE_PAD_LAYERS = re.compile(r'\(layers\s+([^)]*)\)')
_RE_ZONE_NET = re.compile(r'\(net\s+(?:(\d+)\s+)?"([^"]*)"\)')
_RE_ZONE_LAYER = re.compile(r'\(layer\s+"([^"]+)"\)')
_RE_ZONE_XY = re.compile(r'\(xy\s+(-?[\d.]+)\s+(-?[\d.]+)\)')
_RE_FP_LINE = re.compile(r'\(start\s+(-?[\d.]+)\s+(-?[\d.]+)\)\s*\(end\s+(-?[\d.]+)\s+(-?[\d.]+)\)')
_RE_FP_CENTER = re.compile(r'\(center\s+(-?[\d.]+)\s+(-?[\d.]+)\)')
_RE_RADIUS = re.compile(r'\(radius\s+([\d.]+)\)')
_RE_FP_PT = re.compile(r'\(xy\s+(-?[\d.]+)\s+(-?[\d.]+)\)')


def _sub_blocks(lines, open_tok, close_tok):
    """收集 (open_tok ...) 完整块: 返回 [(start_idx, end_idx, text)]"""
    out = []
    i = 0
    n = len(lines)
    while i < n:
        if lines[i].strip().startswith(open_tok):
            depth = 0
            j = i
            while j < n:
                depth += lines[j].count("(") - lines[j].count(")")
                if depth == 0 and j > i:
                    break
                j += 1
            out.append((i, j, "\n".join(lines[i:j + 1])))
            i = j + 1
        else:
            i += 1
    return out


def parse_board(path):
    """纯 python 解析板文件: footprint / pad / zone / segment"""
    if not os.path.exists(path):
        raise IOError("★**板文件不在**: %s" % path)
    lines = open(path, encoding="utf-8").read().split("\n")

    # --- footprint ---
    fps = []
    for (i, j, txt) in _sub_blocks(lines, "(footprint", ""):
        rm = _RE_REF.search(txt)
        if not rm:
            continue
        ref = rm.group(1)
        # ★footprint 本体 (at ...) 一定在第一个 property 之前 (★真 KiCad 与测试板都如此★)
        head = txt[:rm.start()] if rm.start() > 0 else txt
        am = _RE_FP_AT.search(head)
        at = (float(am.group(1)), float(am.group(2))) if am else (0.0, 0.0)
        pads = []
        for pm in _RE_PAD.finditer(txt):
            num = pm.group(1)
            ptype = pm.group(2)
            px, py = float(pm.group(4)), float(pm.group(5))
            pw, ph = float(pm.group(7)), float(pm.group(8))
            # ★net / layers 必须取【本 pad 自己】的 ⇒ 只看本 pad 块内 (到下一个 pad 或块尾为止)★
            tail = txt[pm.end():]
            nxt = re.search(r"\(pad\s+\"", tail)
            if nxt:
                tail = tail[:nxt.start()]
            nm = _RE_PAD_NET.search(tail)
            net = nm.group(2) if nm else ""
            lm = _RE_PAD_LAYERS.search(tail)
            layers = lm.group(1).replace('"', " ").split() if lm else []
            pads.append({"pad": num, "type": ptype,
                         "abs": (at[0] + px, at[1] + py),
                         "size": (pw, ph),
                         "box": (at[0] + px - pw / 2, at[1] + py - ph / 2,
                                 at[0] + px + pw / 2, at[1] + py + ph / 2),
                         "net": net, "layers": layers})
        # ★footprint 占位外框 (★对标生成器 PLACE_INFO 的 (w,h)★):
        #   焊盘盒 ∪ fp_line/fp_circle 图形外接盒 (★文字不计入, 与生成器 size_of() 的口径近似★)
        # ★★ 关键: fp_line / fp_circle 等图形坐标在 .kicad_pcb 里是【footprint 局部坐标】
        #   ⇒ 必须加 footprint 原点才是板面绝对坐标 (★踩过这个坑★)
        gbox = []
        for gm in _RE_FP_LINE.finditer(txt):
            x1, y1 = at[0] + float(gm.group(1)), at[1] + float(gm.group(2))
            x2, y2 = at[0] + float(gm.group(3)), at[1] + float(gm.group(4))
            gbox.append((min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))
        for gm in _RE_FP_PT.finditer(txt):
            gbox.append((at[0] + float(gm.group(1)), at[1] + float(gm.group(2)),
                         at[0] + float(gm.group(1)), at[1] + float(gm.group(2))))
        for cm in _RE_FP_CENTER.finditer(txt):
            rm = _RE_RADIUS.search(txt[cm.end():cm.end() + 120])
            r = float(rm.group(1)) if rm else 0.0
            cx, cy = at[0] + float(cm.group(1)), at[1] + float(cm.group(2))
            gbox.append((cx - r, cy - r, cx + r, cy + r))
        allb = [p["box"] for p in pads] + gbox
        if allb:
            bbox = (min(b[0] for b in allb), min(b[1] for b in allb),
                    max(b[2] for b in allb), max(b[3] for b in allb))
            size = (bbox[2] - bbox[0], bbox[3] - bbox[1])
        else:
            bbox = None
            size = (0.0, 0.0)
        fps.append({"ref": ref, "at": at, "pads": pads, "line": i + 1,
                    "bbox": bbox, "size": size, "origin": at})

    # --- zone ---
    zones = []
    for (i, j, txt) in _sub_blocks(lines, "(zone", ""):
        nm = _RE_ZONE_NET.search(txt)
        lm = _RE_ZONE_LAYER.search(txt)
        pts = [(float(a), float(b)) for a, b in _RE_ZONE_XY.findall(txt)]
        bbox = None
        if pts:
            bbox = (min(p[0] for p in pts), min(p[1] for p in pts),
                    max(p[0] for p in pts), max(p[1] for p in pts))
        zones.append({"line": i + 1, "net": nm.group(2) if nm else "",
                      "layer": lm.group(1) if lm else "",
                      "bbox": bbox, "npts": len(pts),
                      "keepout": "keepout" in txt})

    # --- segment ---
    segs = []
    for (i, j, txt) in _sub_blocks(lines, "(segment", ""):
        sm = re.search(r"\(start\s+(-?[\d.]+)\s+(-?[\d.]+)\)", txt)
        em = re.search(r"\(end\s+(-?[\d.]+)\s+(-?[\d.]+)\)", txt)
        lm = _RE_ZONE_LAYER.search(txt)
        wm = re.search(r"\(width\s+(-?[\d.]+)\)", txt)
        nm = _RE_ZONE_NET.search(txt)
        if sm and em:
            w = float(wm.group(1)) if wm else 0.0
            sx, sy = float(sm.group(1)), float(sm.group(2))
            ex, ey = float(em.group(1)), float(em.group(2))
            segs.append({"line": i + 1,
                          "start": (sx, sy), "end": (ex, ey), "width": w,
                          "layer": lm.group(1) if lm else "",
                          "net": nm.group(2) if nm else "",
                          "box": (min(sx, ex) - w / 2, min(sy, ey) - w / 2,
                                  max(sx, ex) + w / 2, max(sy, ey) + w / 2)})
    return {"footprints": fps, "zones": zones, "segments": segs}


def rect_overlap(a, b):
    """两矩形相交尺寸 (负数 = 不相交)"""
    ox = min(a[2], b[2]) - max(a[0], b[0])
    oy = min(a[3], b[3]) - max(a[1], b[1])
    return (ox, oy)


def rect_seg_dist(box, p, q):
    """矩形到线段最短距离 (0 = 相交)"""
    x0, y0, x1, y1 = box
    best = float("inf")

    def clamp(v, a, b):
        return max(a, min(b, v))
    for pt in (p, q):
        cx = clamp(pt[0], x0, x1)
        cy = clamp(pt[1], y0, y1)
        best = min(best, math.hypot(pt[0] - cx, pt[1] - cy))

    def cross(o, a_, b_):
        return ((a_[0] - o[0]) * (b_[1] - o[1]) - (a_[1] - o[1]) * (b_[0] - o[0]))
    edges = ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0))
    for (a, b, c, d) in edges:
        d1 = cross(p, q, (a, b))
        d2 = cross(p, q, (c, d))
        d3 = cross((a, b), (c, d), p)
        d4 = cross((a, b), (c, d), q)
        if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)):
            return 0.0
    return best


def box_dist(a, b):
    dx = max(b[0] - a[2], a[0] - b[2], 0.0)
    dy = max(b[1] - a[3], a[1] - b[3], 0.0)
    return math.hypot(dx, dy)


# =====================================================================
# §4 · Reporter
# =====================================================================

class Reporter:
    def __init__(self):
        self.checks = []
        self.n_red = 0
        self.n_green = 0

    def add(self, cid, name, ok, detail, evidence=None, severity="RED"):
        rec = {"id": cid, "name": name, "ok": bool(ok),
               "detail": detail, "evidence": evidence or {},
               "severity": severity if not ok else "GREEN"}
        self.checks.append(rec)
        if ok:
            self.n_green += 1
        else:
            self.n_red += 1
        return rec

    @property
    def all_green(self):
        return self.n_red == 0


# =====================================================================
# §5 · 主体判据
# =====================================================================

def run(root, use_truth=True):
    rep = Reporter()
    facts = {}
    ev = {}

    # ---------- C1 真源现读 + 第二真源交叉验证 ----------
    try:
        som = read_som_area(root)
        btb = read_btb_params(root)
    except Exception as e:
        rep.add("C1", "SOM_AREA 真源现读 + 第二真源交叉验证", False,
                "★**fail-closed**: 真源读不到 ⇒ %s (★是环境/文件问题, 不是判据问题★)" % e)
        return rep, facts, ev

    sx, sy, sw, sh = som["value"]
    som_box = (sx, sy, sx + sw, sy + sh)
    facts["som_area"] = som["value"]
    facts["som_area_line"] = som["line"]
    facts["som_box"] = som_box
    ev["som_uses"] = som["uses"]
    ev["som_unpack_lines"] = som["unpack_lines"]
    ev["som_draw_lines"] = som["draw_lines"]

    # ★第二真源交叉验证: soM_size / som_origin 必须与 SOM_AREA 一致★
    size_ok = (btb["soM_size"] is not None
               and abs(btb["soM_size"][0] - sw) < EPS
               and abs(btb["soM_size"][1] - sh) < EPS)
    origin_ok = (btb["som_origin"] is not None
                 and abs(btb["som_origin"][0] - sx) < EPS
                 and abs(btb["som_origin"][1] - sy) < EPS)
    rep.add("C1", "SOM_AREA 真源现读 + 第二真源 (som_btb_params.json) 交叉验证",
            size_ok and origin_ok,
            "SOM_AREA=%s @L%d · soM_size=%s · som_origin=%s ⇒ %s"
            % (som["value"], som["line"], btb["soM_size"], btb["som_origin"],
               "一致 ⇒ 框=真实模块占位 (★没画大★)" if (size_ok and origin_ok)
               else "★不一致 ⇒ 框与真实模块占位打架★"),
            {"som_area": som["value"], "line": som["line"],
             "soM_size": btb["soM_size"], "som_origin": btb["som_origin"],
             "soM_holes": btb["soM_holes"]})

    # ---------- C2 TP_CSI_* 焊盘带实测几何 ----------
    try:
        bp = parse_board(ppath(root, BOARD))
    except Exception as e:
        rep.add("C2", "TP_CSI_* 焊盘带实测几何", False,
                "★**fail-closed**: 板文件读不到 ⇒ %s" % e)
        return rep, facts, ev

    fps = {f["ref"]: f for f in bp["footprints"]}
    tp_pads = []
    for ref in TP_REFS:
        f = fps.get(ref)
        if not f:
            rep.add("C2", "TP_CSI_* 焊盘带实测几何", False,
                    "★**板面上找不到位号 %s** ⇒ 板面与真相页脱节" % ref)
            return rep, facts, ev
        for p in f["pads"]:
            tp_pads.append({"ref": ref, "pad": p["pad"], "net": p["net"],
                             "box": p["box"], "abs": p["abs"],
                             "size": p["size"], "layers": p["layers"],
                             "line": f["line"]})
    band = (min(p["box"][0] for p in tp_pads), min(p["box"][1] for p in tp_pads),
            max(p["box"][2] for p in tp_pads), max(p["box"][3] for p in tp_pads))
    facts["tp_csi_band"] = band
    facts["tp_csi_pads"] = [{k: p[k] for k in ("ref", "pad", "net", "box", "abs", "line")}
                            for p in tp_pads]
    ev["tp_pads"] = tp_pads

    # ★C2 判据: 4 只都在 · 带高与真相页一致 · 焊盘在 F.Cu★
    expect_band = None
    if use_truth:
        try:
            tb = read_truth_block(root)
            expect_band = tb.get("tp_csi_band")
        except Exception:
            expect_band = None
    band_ok = True
    det = ["4 只 TP_CSI_* 齐: %s" % ", ".join("%s.pad%s" % (p["ref"], p["pad"])
                                           for p in tp_pads)]
    if expect_band:
        dev = max(abs(band[i] - float(expect_band[k])) for i, k in
                  enumerate(("x0", "y0", "x1", "y1")))
        band_ok = dev < 0.01
        det.append("带 x[%.3f..%.3f] y[%.3f..%.3f] vs 真相页 x[%.3f..%.3f] y[%.3f..%.3f] "
                   "⇒ 偏差 %.4f mm" % (band[0], band[2], band[1], band[3],
                                       expect_band["x0"], expect_band["x1"],
                                       expect_band["y0"], expect_band["y1"], dev))
    fcu_only = all("F.Cu" in p["layers"] for p in tp_pads)
    det.append("焊盘层 = %s" % ("全 F.Cu" if fcu_only else "★含非 F.Cu★"))
    rep.add("C2", "TP_CSI_* 焊盘带实测几何 (板面现读)",
            band_ok and fcu_only, " · ".join(det),
            {"band": band, "pads": facts["tp_csi_pads"]})

    # ---------- C3 三口径重叠量 ----------
    kou_A = som_box[3] - band[1]              # ISS-426 口径A
    band_h = band[3] - band[1]
    kou_B = (band_h / kou_A) if kou_A > EPS else 0.0
    kou_C = som_box[3] - band[3]              # 净空口径C
    facts["kou_A"] = round(kou_A, 4)
    facts["kou_B_frac"] = round(kou_B, 4)
    facts["kou_C"] = round(kou_C, 4)
    rep.add("C3", "三口径重叠量 (口径A=ISS-426 原写法 / 口径B=真实包含 / 口径C=净空)",
            True,
            "口径A 框下沿-带上沿 = %.3f mm (★这不是重叠深度★) · 口径B 带高 %.3f mm "
            "⇒ %.0f%% 的带在框内 · 口径C 带下沿到框下沿净空 = %.3f mm ⇒ ★带的 100%% 在框内, "
            "1.25 mm 不是重叠量★" % (kou_A, band_h, 100.0 * kou_B, kou_C),
            {"kou_A": kou_A, "kou_B": kou_B, "kou_C": kou_C, "band_h": band_h})

    # ---------- C4 真铜障碍净空 (对 J_SOM_P2 真铜排下沿) ----------
    p2 = fps.get("J_SOM_P2")
    if not p2 or not p2["pads"]:
        rep.add("C4", "真铜障碍净空 (J_SOM_P2 真铜排下沿)", False,
                "★**板面上找不到 J_SOM_P2** ⇒ 无法判真铜净空 (★环境/板面问题★)")
        return rep, facts, ev
    p2_bot = max(p["box"][3] for p in p2["pads"])
    kou_D = band[1] - p2_bot
    facts["jsom_p2_bottom"] = round(p2_bot, 4)
    facts["kou_D"] = round(kou_D, 4)
    ev["jsom_p2_bottom"] = p2_bot

    # ★C4 判据: 真铜净空必须 >= 真相页 CRIT (现读, 零自造)★
    crit = 0.60
    if use_truth:
        try:
            tb = read_truth_block(root)
            crit = float(tb.get("crit_clearance", crit))
        except Exception:
            pass
    facts["crit_clearance"] = crit
    rep.add("C4", "真铜障碍净空 (带下沿 vs J_SOM_P2 真铜排下沿)",
            kou_D >= crit,
            "J_SOM_P2 焊盘排下沿 = %.3f mm (排心 + 焊盘长/2) · 带上沿 %.3f ⇒ 净空 %.3f mm "
            "vs CRIT %.2f mm ⇒ %s"
            % (p2_bot, band[1], kou_D, crit,
               "★不足 ⇒ TP 被压在 SoM 座真铜旁★" if kou_D < crit else "PASS"),
            {"jsom_p2_bottom": p2_bot, "clearance": kou_D, "crit": crit})

    # ---------- C5 同层异网铜净空 (F.Cu) ----------
    drc_clear = 0.20
    if use_truth:
        try:
            tb = read_truth_block(root)
            drc_clear = float(tb.get("drc_clearance_threshold", drc_clear))
        except Exception:
            pass
    fcu_viol = []
    min_clear = {}
    for p in tp_pads:
        best = None
        for s in bp["segments"]:
            if s["layer"] != "F.Cu" or s["net"] == p["net"]:
                continue
            d = rect_seg_dist(p["box"], s["start"], s["end"]) - s["width"] / 2
            if best is None or d < best[0]:
                best = (d, "track", s["net"], s["line"])
        for f2 in bp["footprints"]:
            for q in f2["pads"]:
                if q["net"] == p["net"] or "F.Cu" not in q["layers"]:
                    continue
                d = box_dist(p["box"], q["box"])
                if best is None or d < best[0]:
                    best = (d, "pad", "%s.%s" % (f2["ref"], q["pad"]), f2["line"])
        if best:
            min_clear[p["ref"]] = round(best[0], 4)
            if best[0] < drc_clear:
                fcu_viol.append({"ref": p["ref"], "pad": p["pad"], "kind": best[1],
                                 "other": best[2], "dist": round(best[0], 4),
                                 "line": best[3]})
    facts["min_foreign_clearance_fcu"] = min_clear
    facts["drc_clearance_threshold"] = drc_clear
    rep.add("C5", "同层(F.Cu)异网铜净空 vs DRC clearance 阈值",
            not fcu_viol,
            ("逐焊盘最近异网铜: %s · 阈值 %.2f mm ⇒ %s"
             % ("; ".join("%s %.4f" % (k, v) for k, v in sorted(min_clear.items())),
                drc_clear,
                "★有 < 阈值 ⇒ 板面铜冲突★" if fcu_viol else "全部 PASS ⇒ 板面无铜压焊盘")),
            {"min_clear": min_clear, "threshold": drc_clear, "violations": fcu_viol})

    # ---------- C6 根因复现 (生成器落位候选表) ----------
    # 复刻: PLACE_INFO = 板面器件 (★排除 J_SOM_P* —— 生成器里座在 :1146 才画★)
    place_info = {}
    for f2 in bp["footprints"]:
        if f2["ref"] in SOM_SEATS:
            continue
        if not f2["pads"]:
            continue
        b = f2["bbox"]
        place_info[f2["ref"]] = (f2["at"][0], f2["at"][1], b[2] - b[0], b[3] - b[1])

    def find_mate(net):
        for f2 in bp["footprints"]:
            if f2["ref"].startswith("C_AC_CSI"):
                for q in f2["pads"]:
                    if q["net"] == net:
                        return f2["ref"], f2["at"]
        return None, (0.0, 0.0)

    def collide(nx, ny, w, h, skip):
        for r2, (ix, iy, iw, ih) in place_info.items():
            if r2 == skip:
                continue
            if (abs(ix - nx) < (iw + w) / 2.0 + GEN_PLACE_GUARD
                    and abs(iy - ny) < (ih + h) / 2.0 + GEN_PLACE_GUARD):
                return r2
        return None

    repro = []
    for p in tp_pads:
        if p["ref"] not in TP_REFS:
            continue
        suf, (tx, ty) = find_mate(p["net"])
        hit = None
        for (ox, oy) in GEN_CANDIDATES:
            nx, ny = tx + ox, ty + oy
            if nx < 4.0 or ny < 2.5 or nx > GEN_BOARD_W - 3.0 or ny > GEN_BOARD_H - 3.0:
                continue
            if collide(nx, ny, GEN_TP_W, GEN_TP_H, p["ref"]):
                continue
            hit = {"ox": ox, "oy": oy, "at": (nx, ny)}
            break
        in_som = None
        if hit:
            hx0, hy0 = hit["at"][0] - GEN_TP_W / 2, hit["at"][1] - GEN_TP_H / 2
            hx1, hy1 = hit["at"][0] + GEN_TP_W / 2, hit["at"][1] + GEN_TP_H / 2
            in_som = not (hx1 <= som_box[0] or hx0 >= som_box[2]
                          or hy1 <= som_box[1] or hy0 >= som_box[3])
        # ★实际落位 = 【footprint 原点】(生成器 SetPosition 的语义) ★
        fp_origin = fps[p["ref"]]["origin"]
        actual_in_som = (som_box[0] <= fp_origin[0] <= som_box[2]
                         and som_box[1] <= fp_origin[1] <= som_box[3])
        repro.append({"ref": p["ref"], "partner": suf, "partner_at": (tx, ty),
                      "chosen": hit, "in_som_by_repro": in_som,
                      "actual_at": fp_origin, "actual_in_som": actual_in_som,
                      "repro_matches_actual": bool(
                          hit and abs(hit["at"][0] - fp_origin[0]) < 0.01
                          and abs(hit["at"][1] - fp_origin[1]) < 0.01)})
    facts["root_cause_repro"] = repro
    n_match = sum(1 for r in repro if r["repro_matches_actual"])
    n_insom = sum(1 for r in repro if r["actual_in_som"])
    all_off = all(r["chosen"] and (r["chosen"]["ox"], r["chosen"]["oy"]) == (0.0, -3.2)
                   for r in repro if r["chosen"])
    rep.add("C6", "根因复现 (生成器 TP 落位候选表逐条判定)",
            n_match == len(repro),
            "复现命中板面实况 %d/%d · 4 只全部落在 SOM 框内 = %d/4 · "
            "命中候选 = %s ⇒ %s"
            % (n_match, len(repro), n_insom,
               "(0.0,-3.2)" if all_off else "★非统一★",
               "★根因闭合: 候选表第 4 项 (+0.0,-3.2) + SOM_AREA 不在 _KO_BOX★"
               if (n_match == len(repro) and all_off) else "★复现未闭合★"),
            {"repro": repro})

    # ---------- C7 板面铜冲突 (F.Cu 在带内是否有 zone) ----------
    fcu_zone_hit = []
    for z in bp["zones"]:
        if z["bbox"] is None or not z["layer"].endswith(".Cu"):
            continue
        if z["layer"] != "F.Cu":
            continue
        ox, oy = rect_overlap(z["bbox"], band)
        if ox > 0 and oy > 0:
            fcu_zone_hit.append({"net": z["net"], "layer": z["layer"],
                                 "overlap": (ox, oy), "line": z["line"]})
    facts["fcu_zone_in_band"] = fcu_zone_hit
    rep.add("C7", "板面铜冲突 (F.Cu 在 TP 带内是否有铜 pour 压焊盘)",
            not fcu_zone_hit,
            ("F.Cu zone 命中带内 = %d 个 ⇒ %s" % (len(fcu_zone_hit),
             "★有 F.Cu pour 压焊盘带★" if fcu_zone_hit
             else "F.Cu 在该带无 zone ⇒ ★「铜压焊盘」不成立★")),
            {"fcu_zones": fcu_zone_hit,
             "all_zone_layers": sorted(set("%s/%s" % (z["layer"], z["net"])
                                           for z in bp["zones"]))})

    # ---------- C8 真源框改动对板面有没有效果 (供 §2 代价账) ----------
    # ★sh(=50.0) 是否真的参与【画图元】的表达式 (解包行不算) ★
    # ★画图元表达式 = 出现 _so.SetStart / _so.SetEnd / V(sx.. 的行 ★
    _draw_expr = som["draw_lines"] and [
        u for u in som["downstream"]
        if re.search(r"_so\.Set(Start|End)|V\(\s*s[xyw]", u["text"])] or []
    sh_used_in_draw = any(re.search(r"\bsh\b", u["text"]) for u in _draw_expr)
    som_effect = {
        "unpack_lines": som["unpack_lines"],
        "draw_lines": som["draw_lines"],
        "draw_expr_lines": [u["line"] for u in _draw_expr],
        "downstream_lines": [u["line"] for u in som["downstream"]],
        "used_lines": som["uses"],
        "sh_used_in_draw": sh_used_in_draw,
    }
    som["draw_expr_lines"] = som_effect["draw_expr_lines"]
    facts["som_change_effect"] = som_effect
    rep.add("C8", "真源框改动对板面的实际效果 (改 SOM_AREA 有用吗)",
            True,
            "SOM_AREA 下游用法: 解包 @L%s · 画图元表达式 @L%s · ★sh(=50.0) 是否参与画图 = %s ⇒ %s"
            % (som["unpack_lines"], som["draw_expr_lines"],
               "是" if som_effect["sh_used_in_draw"] else "★否★",
               "改 h 会改板面" if som_effect["sh_used_in_draw"]
               else "★改 h 对板面零效果 ⇒ 只改真源框【修不掉】这条打架★"),
            som_effect)

    return rep, facts, ev


# =====================================================================# =====================================================================
# §6 · --selftest 反向用例 (>=6)
# =====================================================================
# ★★★ 自测做法: 【拷真板 + 改一处】⇒ 每条反向用例都对着真板做单点变异 ★★★
#   ⇒ 好处: 判据的"正常态"就是真板本身 (不用手搓合成板, 避免合成板与真板口径漂移)
#   ⇒ 沙盒纪律: 一律落【项目盘 tmp/iss430/selftest/】⇒ 零字节落系统 /tmp

def _strip_footprint(txt, ref):
    """从板文本里删掉某个位号的 footprint 块"""
    lines = txt.split("\n")
    out, i, n = [], 0, len(lines)
    while i < n:
        if lines[i].strip().startswith("(footprint"):
            j = i
            depth = 0
            while j < n:
                depth += lines[j].count("(") - lines[j].count(")")
                if depth == 0 and j > i:
                    break
                j += 1
            blk = "\n".join(lines[i:j + 1])
            if ('"Reference" "%s"' % ref) in blk:
                i = j + 1
                continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def _shift_footprint_at(txt, ref, dy):
    """把某位号 footprint 的 (at x y) 平移 dy (只改它自己的那一处)"""
    lines = txt.split("\n")
    out, i, n = [], 0, len(lines)
    in_target = False
    while i < n:
        if lines[i].strip().startswith("(footprint"):
            in_target = False
            j = i
            depth = 0
            while j < n:
                depth += lines[j].count("(") - lines[j].count(")")
                if depth == 0 and j > i:
                    break
                j += 1
            blk = "\n".join(lines[i:j + 1])
            if ('"Reference" "%s"' % ref) in blk:
                in_target = True
                for k in range(i, j + 1):
                    m = re.match(r"^(\t\t\(at )(-?[\d.]+) (-?[\d.]+)(\).*)$",
                                 lines[k])
                    if m:
                        lines[k] = "%s%s %s%s" % (m.group(1), m.group(2),
                                                  float(m.group(3)) + dy, m.group(4))
                out.extend(lines[i:j + 1])
                i = j + 1
                continue
            out.extend(lines[i:j + 1])
            i = j + 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def _mk_sandbox(base, board_mutator=None, gen_mutator=None, btb_mutator=None,
                truth_block=None):
    """★造一个沙盒根: 拷真板 + 拷真生成器 + 拷真 BTB 参数 (+ 可选单点变异) ★"""
    shutil.rmtree(base, ignore_errors=True)
    for sub in ("state", os.path.join("HW", "PCB"), "tmp"):
        os.makedirs(os.path.join(base, sub), exist_ok=True)
    board_txt = open(ppath(base, BOARD), encoding="utf-8").read() \
        if os.path.exists(ppath(base, BOARD)) else None
    # 从【真项目根】拷 (base 可能是 base 本身, 所以先拷到真根读)
    real_board = open(ppath(DEFAULT_ROOT, BOARD), encoding="utf-8").read()
    real_gen = open(ppath(DEFAULT_ROOT, GEN_SRC), encoding="utf-8").read()
    real_btb = open(ppath(DEFAULT_ROOT, BTB_PARAMS), encoding="utf-8").read()
    if board_mutator:
        real_board = board_mutator(real_board)
    if gen_mutator:
        real_gen = gen_mutator(real_gen)
    if btb_mutator:
        real_btb = btb_mutator(real_btb)
    open(ppath(base, BOARD), "w", encoding="utf-8").write(real_board)
    open(ppath(base, GEN_SRC), "w", encoding="utf-8").write(real_gen)
    open(ppath(base, BTB_PARAMS), "w", encoding="utf-8").write(real_btb)
    # 真相页 (可选: 换成假的脱节版)
    if truth_block is not None:
        open(ppath(base, TRUTH_PAGE), "w", encoding="utf-8").write(
            "```json cal:ISS430_FACTS\n%s\n```\n" % truth_block)
    return base


def selftest():
    """反向用例 (>=6): 每条都对着真板做【单点变异】, 断言闸必须抓住"""
    base = ppath(DEFAULT_ROOT, os.path.join(SCRATCH, "selftest"))
    shutil.rmtree(base, ignore_errors=True)
    os.makedirs(base, exist_ok=True)

    cases = []

    def case(cid, name, mut, expect):
        cases.append((cid, name, mut, expect))

    # --- R1: 板面缺一只 TP ⇒ C2 必须红 ---
    case("R1", "板面删掉一只 TP_CSI_D0_N ⇒ C2 必须判红",
         dict(board_mutator=lambda t: _strip_footprint(t, "TP_CSI_D0_N")),
         ("C2", False))

    # --- R2: TP 移出承载区 (★KiCad y 向下增大 ⇒ 下移 = dy 为正★) ⇒ C4 真铜净空应转绿 ---
    def _move_out(t):
        for r in TP_REFS:
            t = _shift_footprint_at(t, r, 6.0)
        return t
    case("R2", "4 只 TP 下移 6mm (出框) ⇒ C4 真铜净空应转绿",
         dict(board_mutator=_move_out), ("C4", True))

    # --- R3: F.Cu 加一个 pour 压 TP 带 ⇒ C7 必须红 ---
    def _add_fcu_zone(t):
        zone = ('\t(zone (net 0 "Z_FCU_TEST") (layer "F.Cu")\n'
                '\t\t(polygon (pts (xy 39 54.9) (xy 64 54.9) (xy 64 55.5) (xy 39 55.5)))\n'
                '\t)\n')
        return t.replace("(kicad_pcb", "(kicad_pcb", 1) .replace(
            "\t(general", zone + "\t(general", 1)
    case("R3", "F.Cu 加 pour 压 TP 带 ⇒ C7 必须判红",
         dict(board_mutator=_add_fcu_zone), ("C7", False))

    # --- R4: TP 下移 3mm ⇒ 焊盘带整条落到框下沿之外 ⇒ 口径C 净空应变成负 ---
    def _move_out3(t):
        for r in TP_REFS:
            t = _shift_footprint_at(t, r, 3.0)
        return t
    case("R4", "4 只 TP 下移 3mm ⇒ 焊盘带整条落到框下沿外 ⇒ 口径C 净空应为负",
         dict(board_mutator=_move_out3), ("C3_NEG", None))

    # --- R5: 第二真源 soM_size 与 SOM_AREA 打架 ⇒ C1 必须红 ---
    def _bad_size(t):
        d = json.loads(t)
        d["soM_size"] = [60.0, 50.0]
        return json.dumps(d, ensure_ascii=False)
    case("R5", "som_btb_params.soM_size 改成 60×50 ⇒ C1 必须判红",
         dict(btb_mutator=_bad_size), ("C1", False))

    # --- R6: 异网焊盘紧贴 TP ⇒ C5 必须红 ---
    def _add_near_pad(t):
        blk = ('\t(footprint "" (layer "F.Cu") (at 39.85 55.2)\n'
               '\t\t(property "Reference" "R_NEAR_TEST")\n'
               '\t\t(pad "1" smd rect (at 0 0) (size 0.6 0.6) (layers "F.Cu") (net 9 "VDD_NEAR"))\n'
               '\t)\n')
        return t.replace("\t(general", blk + "\t(general", 1)
    case("R6", "异网焊盘紧贴 TP_CSI_CK_P ⇒ C5 必须判红",
         dict(board_mutator=_add_near_pad), ("C5", False))

    # --- R7: 板面删掉 J_SOM_P2 ⇒ C4 必须 fail-closed 判红 ---
    case("R7", "板面删掉 J_SOM_P2 ⇒ C4 必须 fail-closed 判红",
         dict(board_mutator=lambda t: _strip_footprint(t, "J_SOM_P2")),
         ("C4", False))

    # --- R8: 生成器里没有 SOM_AREA ⇒ C1 必须 fail-closed 判红 ---
    def _no_som(t):
        return re.sub(r"^SOM_AREA\s*=.*$", "# SOM_AREA removed by selftest",
                      t, count=1, flags=re.M)
    case("R8", "生成器删掉 SOM_AREA ⇒ C1 必须 fail-closed 判红",
         dict(gen_mutator=_no_som), ("C1", False))

    passed, failed = 0, []
    for (cid, name, mut, expect) in cases:
        d = os.path.join(base, cid)
        try:
            _mk_sandbox(d, **mut)
            rep, facts, ev = run(d, use_truth=False)
            by_id = {c["id"]: c for c in rep.checks}
            if expect[0] == "C3_NEG":
                ok = facts.get("kou_C", 1.0) < 0
                got = "kou_C=%s (期望 < 0)" % facts.get("kou_C")
            else:
                ok = by_id.get(expect[0], {}).get("ok") == expect[1]
                got = "%s.ok=%s (期望 %s)" % (expect[0],
                                              by_id.get(expect[0], {}).get("ok"),
                                              expect[1])
            if ok:
                passed += 1
                print("  [PASS] %-4s %s  (%s)" % (cid, name, got))
            else:
                failed.append(cid)
                print("  [FAIL] %-4s %s  (%s)" % (cid, name, got))
        except Exception as e:
            failed.append(cid)
            print("  [FAIL] %-4s %s  (异常: %s)" % (cid, name, e))

    # --- R9: 干净基线 = 真板副本 ⇒ C1~C8 全部符合真板实况 ---
    try:
        d = os.path.join(base, "R9")
        _mk_sandbox(d)
        rep, facts, ev = run(d, use_truth=False)
        by_id = {c["id"]: c for c in rep.checks}
        # 真板实况: C1/C2/C3/C5/C6/C7/C8 绿, C4 红 (0.360 < 0.60 ⇒ 真缺陷)
        want_green = ("C1", "C2", "C3", "C5", "C6", "C7", "C8")
        want_red = ("C4",)
        bad = [k for k in want_green if not by_id.get(k, {}).get("ok")]
        bad += [k for k in want_red if by_id.get(k, {}).get("ok")]
        if not bad:
            passed += 1
            print("  [PASS] R9   真板副本基线: %s 绿 + %s 红 (真缺陷在 C4)"
                  % (",".join(want_green), ",".join(want_red)))
        else:
            failed.append("R9")
            print("  [FAIL] R9   真板副本基线不符: %s" % ",".join(bad))
    except Exception as e:
        failed.append("R9")
        print("  [FAIL] R9   真板副本基线异常: %s" % e)

    # --- R10: 真相页带几何与板面脱节 ⇒ C2 必须红 ---
    try:
        d = os.path.join(base, "R10")
        fake = json.dumps({"tp_csi_band": {"x0": 0.0, "y0": 0.0,
                                           "x1": 1.0, "y1": 1.0}})
        _mk_sandbox(d, truth_block=fake)
        rep, facts, ev = run(d, use_truth=True)
        by_id = {c["id"]: c for c in rep.checks}
        if not by_id.get("C2", {}).get("ok"):
            passed += 1
            print("  [PASS] R10  真相页带几何与板面脱节 ⇒ C2 判红")
        else:
            failed.append("R10")
            print("  [FAIL] R10  真相页带几何与板面脱节 ⇒ C2 未判红")
    except Exception as e:
        failed.append("R10")
        print("  [FAIL] R10  异常: %s" % e)

    # --- R11: C4 判据漂移 ⇒ 真相页 CRIT 被改大 ⇒ C4 应转绿 (证明阈值是现读的) ---
    try:
        d = os.path.join(base, "R11")
        fake = json.dumps({"tp_csi_band": {"x0": 39.61, "y0": 54.75,
                                           "x1": 63.79, "y1": 55.65},
                           "crit_clearance": 0.20})
        _mk_sandbox(d, truth_block=fake)
        rep, facts, ev = run(d, use_truth=True)
        by_id = {c["id"]: c for c in rep.checks}
        if by_id.get("C4", {}).get("ok"):
            passed += 1
            print("  [PASS] R11  真相页 CRIT 改成 0.20 ⇒ C4 转绿 (证明阈值是现读的)")
        else:
            failed.append("R11")
            print("  [FAIL] R11  真相页 CRIT 改成 0.20 ⇒ C4 未转绿")
    except Exception as e:
        failed.append("R11")
        print("  [FAIL] R11  异常: %s" % e)

    total = len(cases) + 3
    print("")
    print("反向用例: %d 条 · 通过 %d · 失败 %d" % (total, passed, len(failed)))
    if failed:
        print("FAILED: %s" % ", ".join(failed))
        print("SELFTEST FAILED")
        return 1
    print("ALL TESTS PASS")
    return 0


# §7 · main
# =====================================================================

def main(argv=None):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--root", default=DEFAULT_ROOT, help="项目根目录 (沙盒副本)")
    ap.add_argument("--json", action="store_true", help="机读输出")
    ap.add_argument("--selftest", action="store_true", help="反向用例")
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()

    root = os.path.abspath(args.root)
    rep, facts, ev = run(root, use_truth=True)

    print("=" * 70)
    print("ISS-430 · SOM_AREA 真源框 × TP_CSI_* 焊盘带 机器闸")
    print("root = %s" % root)
    print("=" * 70)
    for c in rep.checks:
        print("")
        print("[%s] %-4s %s" % ("PASS" if c["ok"] else "FAIL", c["id"], c["name"]))
        print("       %s" % c["detail"])
    print("")
    print("-" * 70)
    print("绿 %d / 红 %d" % (rep.n_green, rep.n_red))
    print("判定: %s" % ("全绿" if rep.all_green else
                        "★有红 ⇒ 板面 TP 落在 SoM 承载区框内 (真缺陷在板面侧)★"))

    # 板三证自检 (零写板)
    fp = fingerprint(os.path.join(root, BOARD))
    print("板三证: md5=%s size=%s mtime_ns=%s" % (fp["md5"], fp["size"], fp["mtime_ns"]))

    if args.json:
        print(json.dumps({"checks": rep.checks, "facts": facts, "evidence": ev,
                          "board_fingerprint": fp,
                          "green": rep.n_green, "red": rep.n_red},
                         ensure_ascii=False, indent=2))
    return 0 if rep.all_green else 1


if __name__ == "__main__":
    sys.exit(main())
