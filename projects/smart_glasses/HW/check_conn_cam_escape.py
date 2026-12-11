#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ CONN_CAM 出脚区取证闸 (★hw-lead · 2026-12-10 · ISS-449 臂 z 前置取证★)

★★ 本闸回答的三个问题 (★全部由【臂 r 终板实读】给出, 不靠推测★) ★★
  ① ★CONN_CAM 的 8 个 GND 下拉孔【实际落在哪一边 / 落几个】 ★
     ⇒ 落位全表 (x / y / Δy / 属于哪个 GND 脚 / 距每个 CSI 脚与相邻异网铜的净距)
  ② ★`PCB_CONN_GND_ESCAPE=CONN_CAM:4.0` (ANY 方向) 实际把孔放到哪一边? ★
     ⇒ ★**实测: 一个都没被这条规则管住** —— 8 个孔全部落在 **Δy = +0.900**
       (焊盘行 y=51.400 → 孔心 y=52.300), ★**比规则要求的 |Δy| >= 4.0 小 3.100mm** ★
       ⇒ ★**规则被绕过** (★根因: `escape_stub()` 的 anchor 落点不查 `_gnd_drop_esc_ok`★)
     ⇒ 8 个孔全部落在【CSI 逃逸走廊带 y 51.85..56.15】内 ⇒ ★走廊被切成 0.9mm 的缝★
  ③ ★给臂 z 的【唯一变量建议】的【机器可判验收线】★

★**为什么必须写这一闸 (★不是"再看一遍"★)**:
  · main 12-10 08:5x 实读臂 r 终板 ⇒ ★**CONN_CAM 出脚区是臂 r 剩下布不通的网的唯一公共堵点** ★
  · 但 ★**没有任何闸在管"CONN_CAM 的 GND 孔落位"** ⇒ ⇒ ★**臂 z 起跑前必须先把这条线钉死** ★
  · ★**这一闸必须能报红** (★臂 r 实读就是红的★) ⇒ ★**不能是恒绿**★

★**2026-12-10 hw-lead 增补 (★只加严·不放宽★)**: ★**出脚区"异网互压"判据 (③b)★**
  · ★**为什么**: ③ 只查「CONN_CAM 的**脚**被异网铜压住」⇒ ★**臂 r 终板上 = 0 处** ★
    ⇒ 但臂 r 终板的 KiCad DRC (13 条) 里有 ★**2 条落在 CONN_CAM 出脚区** ★
      (① CSI_D0_D0_P 走线 × CSI_D0_D0_N 过孔 @ (85.325,50.325) ⇒ 实际净距 0.1760mm
        ② DSI_D0_CK_N 走线 × DSI_D0_CK_P 过孔 @ (87.700,50.200) ⇒ 实际净距 0.1937mm)
    ⇒ ★**这 2 条是"逃逸走廊被切成 0.9mm 缝"的直接代价** ⇒ ★**闸必须能报出来 (★否则闸对臂 r 是"假绿"★)★**
  · ★**判据**: 出脚区 (x 78..95 · y = 焊盘行 ± min_dy) 内 ★**跨网铜对净距 < 0.20mm** ★
    ⇒ 走线×走线(同层) / 走线×过孔(通孔贯穿所有层) / 过孔×过孔 / CONN_CAM 焊盘×异网铜(层感知) ★
  · ★**判据方向没变** (阈值仍是 DRC_CLEARANCE 0.20mm · 只加严) ★

★**硬边界 (★本闸自己也要守★)**:
  · ★**零写板** —— 只读; 前后双读 `HW/PCB/demo_mainboard.kicad_pcb` 的 md5/size/mtime 并打印
  · ★**零落表** —— 不碰 `state/issue_log.yaml` / `state/fragments/*` / 任何台账
  · ★**零改生成器 / 零改既有闸** —— 本文件是【新增】闸, 不改任何既有文件
  · ★**纯 Python 3 (不 import pcbnew)** ⇒ ⇒ ★**main 用系统 python3 就能跑** ⇒ 不依赖 KiCad 环境
  · ★**只读**: 本闸对被检板【只做解析 + 几何计算】, ★**一个字节都不写** ★

用法:
    python3 HW/check_conn_cam_escape.py                       # 裸跑臂 r 终板 (rc=1 = 有红)
    python3 HW/check_conn_cam_escape.py --selftest            # 反向用例 (rc=0 · 末行 ALL TESTS PASS)
    python3 HW/check_conn_cam_escape.py --board <板>          # 检任意板
    python3 HW/check_conn_cam_escape.py --json <输出.json>     # 落 JSON 读数
    python3 HW/check_conn_cam_escape.py --min-dy 4.0          # 改逃逸走廊阈值

★**末行约定**: `--selftest` 成功时末行逐字打印 `ALL TESTS PASS` ★
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
REAL_BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
# ★臂 r 终板 (★[实测] 出处: logs/iss449/iss449f1g_trip020r/01_arm_route.log 跑的板★)
ARM_R_BOARD = os.path.join(
    PROJ, "tmp", "iss449", "iss449f1g_trip020r",
    "final_clrfix_iss449f1g_trip020r.kicad_pcb")

# ══════════════════════════════════════════════════════════════════════
# 判据常量 (★全部有出处·不在本文件里现编★)
# ══════════════════════════════════════════════════════════════════════
# ★DRC 净空阈值 0.20 mm = 项目规则 (官方 .kicad_pro + 官方板 18092 段全部 >= 0.20)
#   出处: tmp/iss449/run_arm_trip020r.sh 末段「export PCB_W_MIN=0.20 (★与官方板 + FAB 口径一致★)」
#         + state/gen_pcb_routing.py:62 `CLEAR = 0.20  # mm 铜间距 (KiCad 默认)`
DRC_CLEARANCE = 0.20

# ★CONN_CAM 的 CSI 逃逸走廊带 = 连接器【焊盘行下沿 → 走廊下沿】的 4.3mm 物理空带
#   ★[实测] 出处: state/.router_src_v50.py:73-77 (v33_S 注释原文)
#     「把连接器下方 4.3mm 的空带 (y 51.85→56.15, x 78..95) 切成一条条 0.75mm 的缝」
#   ★**该带的 y 上下沿由 CONN_CAM 焊盘行实测反推**: 焊盘行 y=51.400, 焊盘高 0.900
#     ⇒ 焊盘下沿 = 51.400 + 0.450 = 51.850  ⇒ 物理空带 = [51.850, 51.850+4.300] = [51.850, 56.150]
#   ★★2026-12-10 hw-lead **走廊带的口径已一分为二 (★见下方「两条口径」块★)★**
#     ★① 判红用「规则保护带」= [51.850, 焊盘行中心 + MIN] (★随 --min-dy 走★)
#     ★② 只报数「物理 4.3mm 空带」= [51.850, 56.150]
#   ★**旧的单一常量 CORRIDOR_Y1 = 56.150 已废 (★它与规则口径不一致 ⇒ 测试 ④/⑦ 自相矛盾★)★
CORRIDOR_Y0 = 51.850
# ★走廊带的 x 范围 (★[实测] 同上注释: x 78..95★)
CORRIDOR_X0 = 78.0
CORRIDOR_X1 = 95.0

# ★逃逸走廊规则阈值 MIN = 4.0mm (★臂 r 实跑值★)
#   ★[实测] 出处: logs/iss449/iss449f1g_trip020r/01_arm_route.log
#     「★连接器逃逸走廊禁放 GND 下拉孔: {'CONN_CAM': 4.0, 'CONN_LIGHT': 2.0}」
#     + tmp/iss449/run_arm_trip020r.sh:173 `export PCB_CONN_GND_ESCAPE="CONN_CAM:4.0;CONN_LIGHT:2.0:DOWN"`
ESC_MIN_DEFAULT = 4.0

# ★★2026-12-10 hw-lead **走廊带的两条口径 (★两者都要报, 不许混用★)** ★★
# ① ★**规则保护带** (★判红用★) = [焊盘行下沿, 焊盘行中心 + MIN]
#    = [51.850, 51.400 + 4.000] = [51.850, 55.400]
#    ★**为什么**: 路由器自己的规则 (`_gnd_drop_esc_ok`) 判的是 **|孔心y - 焊盘行中心y| >= MIN**
#      ⇒ 规则真正保护到 y = 51.400 + MIN 为止 ⇒ ★**规则合规的孔必然落在本带之外**
#      ⇒ ★**这是"判红"的唯一口径 (与路由器规则逐字一致)★**
# ② ★**物理空带** (★只报数, 不单独判红★) = [51.850, 56.150] (4.300mm)
#    ★出处: state/.router_src_v50.py:73-77 注释原文「连接器下方 4.3mm 的空带 (y 51.85→56.15, x 78..95)」
#    ★**注意**: 规则带 (到 55.400) 比物理空带 (到 56.150) **窄 0.750mm**
#      ⇒ ★**即使规则合规 (|Δy|>=4.0) 的孔, 孔盘仍会切进物理空带 0.700mm**
#      ⇒ ★**臂 z 的验收线要比 MIN 更严 (★见交卷页 B4)★**
CORRIDOR_Y0 = 51.850
CORRIDOR_Y1_PHYS = 56.150

# ★CONN_CAM 的封装几何 (★[实测] · 臂 r 终板与官方板逐字一致★)
#   31 脚 · 0.5mm pitch · 焊盘 0.275 x 0.900 · 焊盘行 y=51.400 · x 78.900..93.900
CONN_CAM_REF = "CONN_CAM"
CONN_CAM_PAD_ROW_Y = 51.400
CONN_CAM_PAD_W = 0.275
CONN_CAM_PAD_H = 0.900
CONN_CAM_GND_PADS = ("1", "4", "7", "10", "13", "16", "19", "21")


# ══════════════════════════════════════════════════════════════════════
# S-expression 解析 (★纯 Python · 不 import pcbnew★)
# ══════════════════════════════════════════════════════════════════════
_TOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+')


def _parse_sexp(text):
    stack = [[]]
    for t in _TOK.finditer(text):
        s = t.group(0)
        if s == "(":
            new = []
            stack[-1].append(new)
            stack.append(new)
        elif s == ")":
            if len(stack) > 1:
                stack.pop()
        else:
            if s.startswith('"'):
                s = s[1:-1].replace('\\"', '"').replace('\\\\', '\\')
            stack[-1].append(s)
    return stack[0][0] if stack and stack[0] else []


def _find_all(node, head):
    out = []
    if isinstance(node, list):
        if node and node[0] == head:
            out.append(node)
        for c in node:
            out.extend(_find_all(c, head))
    return out


def _get(node, head):
    if not isinstance(node, list):
        return None
    for c in node:
        if isinstance(c, list) and c and c[0] == head:
            return c
    return None


def _vals(node, head):
    g = _get(node, head)
    if g is None:
        return []
    return [t for t in g[1:] if not isinstance(t, list)]


def load_board(path):
    """读 .kicad_pcb ⇒ (pads, tracks, vias) —— ★只读★"""
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        root = _parse_sexp(fh.read())

    pads = []
    for fp in _find_all(root, "footprint"):
        at = _get(fp, "at")
        if not at:
            continue
        ox, oy = float(at[1]), float(at[2])
        rot = float(at[3]) if len(at) > 3 else 0.0
        ref = None
        for pr in _find_all(fp, "property"):
            if len(pr) > 2 and pr[1] == "Reference":
                ref = pr[2]
        if ref is None:
            continue
        for pd in _find_all(fp, "pad"):
            pat = _get(pd, "at")
            if not pat:
                continue
            px, py = float(pat[1]), float(pat[2])
            prot = float(pat[3]) if len(pat) > 3 else 0.0
            if abs(rot) > 1e-9:
                a = math.radians(rot)
                ca, sa = math.cos(a), math.sin(a)
                px, py = px * ca + py * sa, -px * sa + py * ca
            sz = _get(pd, "size")
            w, h = (float(sz[1]), float(sz[2])) if sz else (0.0, 0.0)
            nv = _vals(pd, "net")
            pads.append(dict(ref=ref, num=pd[1], x=ox + px, y=oy + py,
                             w=w, h=h, net=(nv[0] if nv else ""),
                             layers=_vals(pd, "layers")))

    tracks = []
    for t in _find_all(root, "segment"):
        st, en = _get(t, "start"), _get(t, "end")
        wd, ly = _get(t, "width"), _get(t, "layer")
        nt = _get(t, "net")
        if not (st and en and wd):
            continue
        tracks.append(dict(x1=float(st[1]), y1=float(st[2]),
                           x2=float(en[1]), y2=float(en[2]),
                           w=float(wd[1]),
                           layer=(ly[1] if ly and len(ly) > 1 else ""),
                           net=(nt[1] if nt and len(nt) > 1 else "")))

    vias = []
    for v in _find_all(root, "via"):
        at, sz = _get(v, "at"), _get(v, "size")
        nt, ly = _get(v, "net"), _get(v, "layers")
        if not (at and sz):
            continue
        vias.append(dict(x=float(at[1]), y=float(at[2]), d=float(sz[1]),
                         layers=(_vals(v, "layers")),
                         net=(nt[1] if nt and len(nt) > 1 else "")))
    return pads, tracks, vias


# ══════════════════════════════════════════════════════════════════════
# 几何层 (★可单测·纯函数★)
# ══════════════════════════════════════════════════════════════════════
def _pt_seg_dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 < 1e-12:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def _ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])


def _seg_seg_dist(x1, y1, x2, y2, x3, y3, x4, y4):
    a, b, c, d = (x1, y1), (x2, y2), (x3, y3), (x4, y4)
    if (_ccw(a, c, d) != _ccw(b, c, d)) and (_ccw(a, b, c) != _ccw(a, b, d)):
        return 0.0
    return min(_pt_seg_dist(x1, y1, x3, y3, x4, y4),
               _pt_seg_dist(x2, y2, x3, y3, x4, y4),
               _pt_seg_dist(x3, y3, x1, y1, x2, y2),
               _pt_seg_dist(x4, y4, x1, y1, x2, y2))


def rect_of(pad):
    """焊盘 ⇒ 轴对齐矩形 (x0, y0, x1, y1)"""
    return (pad["x"] - pad["w"] / 2.0, pad["y"] - pad["h"] / 2.0,
            pad["x"] + pad["w"] / 2.0, pad["y"] + pad["h"] / 2.0)


def seg_rect_gap(rect, x1, y1, x2, y2):
    """线段 ⇒ 矩形的净距 (相交 = 0.0)
       ★**2026-12-10 hw-lead 修**: 原实现只做了【单侧】跨线判据
         (`_ccw(a,b,c) != _ccw(a,b,d)`) ⇒ ★**"平行且在线外"的线段被误判成相交 (返回 0.0)** ★
         ⇒ 例: 线段 (2,0.5)->(3,0.5) 对矩形 (0,0,1,1) ⇒ 真值 1.0, 旧实现 0.0
       ★**修法**: 用【双侧】完整相交判据 (与 `_seg_seg_dist` 同一套):
         (a,b) 与 (c,d) 真相交 ⇔ a,b 分居直线 c→d 两侧 【且】 c,d 分居直线 a→b 两侧
       ★**判据方向没变** (相交=0.0 / 相离=距离), ★**只修实现** ★
    """
    rx0, ry0, rx1, ry1 = rect
    edges = (((rx0, ry0), (rx1, ry0)), ((rx1, ry0), (rx1, ry1)),
             ((rx1, ry1), (rx0, ry1)), ((rx0, ry1), (rx0, ry0)))
    a, b = (x1, y1), (x2, y2)
    best = 1e9
    for (ax, ay), (bx, by) in edges:
        # ★双侧相交判据 (★a/b 跨 c→d 两侧 【且】 c/d 跨 a→b 两侧★)
        if (_ccw(a, (ax, ay), (bx, by)) != _ccw(b, (ax, ay), (bx, by))) and \
           (_ccw(a, b, (ax, ay)) != _ccw(a, b, (bx, by))):
            return 0.0
        best = min(best, _seg_seg_dist(x1, y1, x2, y2, ax, ay, bx, by))
    if rx0 <= x1 <= rx1 and ry0 <= y1 <= ry1:
        return 0.0
    return best


def rect_circle_gap(rect, cx, cy, r):
    """圆 ⇒ 矩形的净距 (相交 ⇒ 负值)"""
    rx0, ry0, rx1, ry1 = rect
    dx = max(rx0 - cx, 0.0, cx - rx1)
    dy = max(ry0 - cy, 0.0, cy - ry1)
    return math.hypot(dx, dy) - r


def pad_gap(pad, track):
    """异网走线 ⇒ 焊盘的净距 (★焊盘所在层 vs 走线层·层不同 ⇒ 1e9 = 不冲突★)"""
    if track["layer"] and track["layer"] not in pad["layers"]:
        return 1e9
    return seg_rect_gap(rect_of(pad), track["x1"], track["y1"],
                        track["x2"], track["y2"]) - track["w"] / 2.0


def via_gap(pad, via):
    """异网过孔 ⇒ 焊盘的净距 (★通孔贯穿所有层 ⇒ 任何层都冲突★)"""
    if via["layers"] and not (set(via["layers"]) & set(pad["layers"])):
        return 1e9
    return rect_circle_gap(rect_of(pad), via["x"], via["y"], via["d"] / 2.0)


def zone_box(min_dy=ESC_MIN_DEFAULT):
    """★CONN_CAM 出脚区 (★判"压脚"的区域★) = 走廊 x 范围 × 焊盘行 ± min_dy ★"""
    return (CORRIDOR_X0, CONN_CAM_PAD_ROW_Y - min_dy,
            CORRIDOR_X1, CONN_CAM_PAD_ROW_Y + min_dy)


def zone_presses(pads, tracks, vias, min_dy=ESC_MIN_DEFAULT):
    """★出脚区内的【跨网铜互压】(★净距 < DRC_CLEARANCE★) ⇒ 机器可判的"压脚"清单 ★
       ★**层感知**: 走线×走线只比同层; 过孔是通孔 ⇒ 贯穿所有层 ⇒ 与任何层都冲突 ★
       ★**同网不算** (同网铜本来就该挨着) ★
       ★**只加严, 不放宽** (阈值 = DRC_CLEARANCE 0.20mm) ★"""
    x0, y0, x1, y1 = zone_box(min_dy)

    def _inbox(x, y):
        return x0 <= x <= x1 and y0 <= y <= y1

    def _thit(t):
        return not (max(t["x1"], t["x2"]) < x0 or min(t["x1"], t["x2"]) > x1
                    or max(t["y1"], t["y2"]) < y0 or min(t["y1"], t["y2"]) > y1)

    tz = [t for t in tracks if _thit(t)]
    vz = [v for v in vias if _inbox(v["x"], v["y"])]
    pz = [p for p in pads if p.get("ref") == CONN_CAM_REF and _inbox(p["x"], p["y"])]
    out = []

    def _add(g, kind, a_net, b_net, layer, geom):
        out.append(dict(gap=round(g, 4), kind=kind, net=a_net, other=b_net,
                        layer=layer, geom=geom))

    # ① 走线 × 走线 (同层)
    for i in range(len(tz)):
        a = tz[i]
        for j in range(i + 1, len(tz)):
            b = tz[j]
            if a["layer"] != b["layer"] or not a["net"] or a["net"] == b["net"]:
                continue
            g = _seg_seg_dist(a["x1"], a["y1"], a["x2"], a["y2"],
                              b["x1"], b["y1"], b["x2"], b["y2"]) \
                - a["w"] / 2.0 - b["w"] / 2.0
            if g < DRC_CLEARANCE:
                _add(g, "track-track", a["net"], b["net"], a["layer"],
                     "(%.3f,%.3f)->(%.3f,%.3f) vs (%.3f,%.3f)->(%.3f,%.3f)"
                     % (a["x1"], a["y1"], a["x2"], a["y2"],
                        b["x1"], b["y1"], b["x2"], b["y2"]))
    # ② 走线 × 过孔 (过孔贯穿所有层)
    for t in tz:
        for v in vz:
            if not t["net"] or t["net"] == v["net"]:
                continue
            g = _pt_seg_dist(v["x"], v["y"], t["x1"], t["y1"], t["x2"], t["y2"]) \
                - v["d"] / 2.0 - t["w"] / 2.0
            if g < DRC_CLEARANCE:
                _add(g, "track-via", t["net"], v["net"], t["layer"],
                     "(%.3f,%.3f)->(%.3f,%.3f) vs via(%.3f,%.3f) d=%.2f"
                     % (t["x1"], t["y1"], t["x2"], t["y2"], v["x"], v["y"], v["d"]))
    # ③ 过孔 × 过孔
    for i in range(len(vz)):
        a = vz[i]
        for j in range(i + 1, len(vz)):
            b = vz[j]
            if not a["net"] or a["net"] == b["net"]:
                continue
            g = math.hypot(a["x"] - b["x"], a["y"] - b["y"]) \
                - a["d"] / 2.0 - b["d"] / 2.0
            if g < DRC_CLEARANCE:
                _add(g, "via-via", a["net"], b["net"], "/".join(a["layers"]),
                     "via(%.3f,%.3f) vs via(%.3f,%.3f)"
                     % (a["x"], a["y"], b["x"], b["y"]))
    # ④ CONN_CAM 焊盘 × 异网铜 (层感知)
    for p in pz:
        for t in tz:
            if not t["net"] or t["net"] == p["net"]:
                continue
            g = pad_gap(p, t)
            if g < 1e8 and g < DRC_CLEARANCE:
                _add(g, "pad-track", p["net"], t["net"], t["layer"],
                     "CONN_CAM.%s @(%.3f,%.3f) vs (%.3f,%.3f)->(%.3f,%.3f)"
                     % (p["num"], p["x"], p["y"], t["x1"], t["y1"], t["x2"], t["y2"]))
        for v in vz:
            if not v["net"] or v["net"] == p["net"]:
                continue
            g = via_gap(p, v)
            if g < 1e8 and g < DRC_CLEARANCE:
                _add(g, "pad-via", p["net"], v["net"], "/".join(v["layers"]),
                     "CONN_CAM.%s @(%.3f,%.3f) vs via(%.3f,%.3f) d=%.2f"
                     % (p["num"], p["x"], p["y"], v["x"], v["y"], v["d"]))
    out.sort(key=lambda z: z["gap"])
    return out


def esc_ok(pad_y, via_y, minimum, direction="ANY"):
    """★复刻 `state/.router_src_v50.py` 的 `_gnd_drop_esc_ok` 语义★
       ★UP = 往 y 减小方向躲 · DOWN = 往 y 增大方向躲 · ANY = 对称 ★"""
    if direction == "DOWN":
        return (via_y - pad_y) >= minimum
    if direction == "UP":
        return (pad_y - via_y) >= minimum
    return abs(via_y - pad_y) >= minimum


# ══════════════════════════════════════════════════════════════════════
# 核心分析 (★纯函数 · 可单测★)
# ══════════════════════════════════════════════════════════════════════
def analyse(pads, tracks, vias, min_dy=ESC_MIN_DEFAULT):
    cc = sorted([p for p in pads if p["ref"] == CONN_CAM_REF],
                key=lambda z: int(z["num"]) if z["num"].isdigit() else 0)
    gnd_pads = [p for p in cc if p["net"] == "GND"]
    csi_pads = [p for p in cc if p["net"].startswith("CSI_")]
    # ★规则保护带上沿 = 焊盘行中心 + MIN (★与 `_gnd_drop_esc_ok` 逐字一致★)
    corr_y1 = CONN_CAM_PAD_ROW_Y + min_dy

    # ---------- ① GND 下拉孔落位全表 ----------
    drop_rows = []
    for p in gnd_pads:
        cands = [v for v in vias
                 if v["net"] == "GND"
                 and abs(v["x"] - p["x"]) <= 1.2
                 and abs(v["y"] - p["y"]) <= 8.0]
        cands.sort(key=lambda v: (abs(v["y"] - p["y"]) + abs(v["x"] - p["x"])))
        if not cands:
            drop_rows.append(dict(pad=p["num"], pad_x=p["x"], pad_y=p["y"],
                                  via=None))
            continue
        v = cands[0]
        # 该孔到每个 CSI 脚 / 每个相邻异网铜的净距
        csi_gaps = []
        for c in csi_pads:
            g = via_gap(c, v)
            if g < 1e8:
                csi_gaps.append(dict(pad=c["num"], net=c["net"],
                                     x=c["x"], y=c["y"], gap=round(g, 4)))
        csi_gaps.sort(key=lambda z: z["gap"])
        other_gaps = []
        for t in tracks:
            if t["net"] == "GND":
                continue
            g = seg_rect_gap(rect_of(p), t["x1"], t["y1"], t["x2"], t["y2"]) - t["w"] / 2.0
            if g < 1e8 and g < DRC_CLEARANCE + 0.5:
                other_gaps.append(dict(kind="track", net=t["net"],
                                       layer=t["layer"], gap=round(g, 4)))
        for ov in vias:
            if ov["net"] == "GND":
                continue
            g = rect_circle_gap(rect_of(p), ov["x"], ov["y"], ov["d"] / 2.0)
            if g < 1e8 and g < DRC_CLEARANCE + 0.5:
                other_gaps.append(dict(kind="via", net=ov["net"],
                                       layer="/".join(ov["layers"]),
                                       gap=round(g, 4)))
        other_gaps.sort(key=lambda z: z["gap"])
        drop_rows.append(dict(
            pad=p["num"], pad_x=p["x"], pad_y=p["y"],
            via=dict(x=v["x"], y=v["y"], d=v["d"],
                     layers="/".join(v["layers"])),
            dy=round(v["y"] - p["y"], 4),
            in_corridor=bool(CORRIDOR_X0 <= v["x"] <= CORRIDOR_X1
                              and CORRIDOR_Y0 <= v["y"] <= corr_y1),
            in_phys_band=bool(CORRIDOR_X0 <= v["x"] <= CORRIDOR_X1
                               and CORRIDOR_Y0 <= v["y"] <= CORRIDOR_Y1_PHYS),
            esc_ok_any=esc_ok(p["y"], v["y"], min_dy, "ANY"),
            esc_ok_up=esc_ok(p["y"], v["y"], min_dy, "UP"),
            esc_ok_down=esc_ok(p["y"], v["y"], min_dy, "DOWN"),
            nearest_csi=csi_gaps[:3],
            nearest_foreign=other_gaps[:3]))

    # ---------- ② 走廊带内的 GND 孔 ----------
    #   ★① 规则保护带 (判红口径) = [CORRIDOR_Y0, 焊盘行中心+MIN] ★
    corridor_vias = [v for v in vias
                     if v["net"] == "GND"
                     and CORRIDOR_X0 <= v["x"] <= CORRIDOR_X1
                     and CORRIDOR_Y0 <= v["y"] <= corr_y1]
    #   ★② 物理 4.3mm 空带 (只报数) = [CORRIDOR_Y0, CORRIDOR_Y1_PHYS] ★
    phys_vias = [v for v in vias
                 if v["net"] == "GND"
                 and CORRIDOR_X0 <= v["x"] <= CORRIDOR_X1
                 and CORRIDOR_Y0 <= v["y"] <= CORRIDOR_Y1_PHYS]

    # ---------- ③ CONN_CAM 每个脚的异网铜压脚 (层感知) ----------
    pressed = []
    for p in cc:
        hits = []
        for t in tracks:
            if t["net"] == p["net"] or not p["net"]:
                continue
            g = pad_gap(p, t)
            if g < DRC_CLEARANCE:
                hits.append(dict(gap=round(g, 4), kind="track", net=t["net"],
                                 layer=t["layer"],
                                 geom="(%.3f,%.3f)->(%.3f,%.3f)" % (
                                     t["x1"], t["y1"], t["x2"], t["y2"])))
        for v in vias:
            if v["net"] == p["net"] or not p["net"]:
                continue
            g = via_gap(p, v)
            if g < DRC_CLEARANCE:
                hits.append(dict(gap=round(g, 4), kind="via", net=v["net"],
                                 layer="/".join(v["layers"]),
                                 geom="(%.3f,%.3f)" % (v["x"], v["y"])))
        hits.sort(key=lambda z: z["gap"])
        if hits:
            pressed.append(dict(pad=p["num"], net=p["net"], x=p["x"], y=p["y"],
                                hits=hits[:6]))

    # ---------- ③b 出脚区"异网互压" (★机器可判的压脚清单★) ----------
    zp = zone_presses(pads, tracks, vias, min_dy)

    # ---------- ④ 汇总 ----------
    n_viol = sum(1 for r in drop_rows
                 if r["via"] is not None and not r["esc_ok_any"])
    n_in_corridor = sum(1 for r in drop_rows
                        if r["via"] is not None and r["in_corridor"])
    n_in_phys = sum(1 for r in drop_rows
                     if r["via"] is not None and r["in_phys_band"])
    dys = [r["dy"] for r in drop_rows if r["via"] is not None]
    return dict(
        conn_cam=dict(
            n_pads=len(cc), n_gnd=len(gnd_pads), n_csi=len(csi_pads),
            pad_row_y=cc[0]["y"] if cc else None,
            x0=cc[0]["x"] if cc else None, x1=cc[-1]["x"] if cc else None,
            gnd_pad_xs=[round(p["x"], 3) for p in gnd_pads]),
        drops=drop_rows,
        corridor=dict(y0=CORRIDOR_Y0, y1=corr_y1, y1_phys=CORRIDOR_Y1_PHYS,
                      x0=CORRIDOR_X0, x1=CORRIDOR_X1,
                      n_gnd_vias=len(corridor_vias),
                      n_gnd_vias_phys=len(phys_vias),
                      vias=[dict(x=v["x"], y=v["y"], d=v["d"],
                                 dy=round(v["y"] - CONN_CAM_PAD_ROW_Y, 4))
                            for v in sorted(corridor_vias,
                                            key=lambda z: (z["y"], z["x"]))]),
        summary=dict(min_dy=min_dy,
                     n_drop=len([r for r in drop_rows if r["via"]]),
                     n_drop_esc_violation=n_viol,
                     n_drop_in_corridor=n_in_corridor,
                     n_drop_in_phys_band=n_in_phys,
                     dy_min=(min(dys) if dys else None),
                     dy_max=(max(dys) if dys else None),
                     n_pressed_pads=len(pressed),
                     n_zone_press=len(zp)),
        pressed=pressed,
        zone_press=zp,
    )


# ══════════════════════════════════════════════════════════════════════
# 报告
# ══════════════════════════════════════════════════════════════════════
def report(pads, tracks, vias, res, board, min_dy):
    cc = res["conn_cam"]
    s = res["summary"]
    print("=" * 78)
    print("★ CONN_CAM 出脚区取证闸 · 板 = %s" % board)
    print("=" * 78)
    print("★ CONN_CAM: %d 脚 (GND %d / CSI %d) · 焊盘行 y=%.3f · x %.3f..%.3f"
          % (cc["n_pads"], cc["n_gnd"], cc["n_csi"], cc["pad_row_y"],
             cc["x0"], cc["x1"]))
    print("★ GND 焊盘 x = %s" % cc["gnd_pad_xs"])
    print("★ 逃逸走廊带(规则保护口径) = x %.1f..%.1f · y %.3f..%.3f · 规则阈值 |Δy| >= %.3f"
          % (CORRIDOR_X0, CORRIDOR_X1, res["corridor"]["y0"],
             res["corridor"]["y1"], min_dy))
    print("★ 物理 4.3mm 空带(只报数) = x %.1f..%.1f · y %.3f..%.3f"
          % (CORRIDOR_X0, CORRIDOR_X1, res["corridor"]["y0"],
             res["corridor"]["y1_phys"]))
    print()
    print("─" * 78)
    print("① GND 下拉孔落位全表 (★每孔: 属于哪个 GND 脚 / 落哪 / 距最近 CSI 脚 / 距最近异网铜★)")
    print("─" * 78)
    for r in res["drops"]:
        if r["via"] is None:
            print("  CONN_CAM.%-3s (GND) @ (%.3f,%.3f)  ★无 GND 下拉孔★"
                  % (r["pad"], r["pad_x"], r["pad_y"]))
            continue
        v = r["via"]
        print("  CONN_CAM.%-3s (GND) @ (%.3f,%.3f) -> via @ (%.3f,%.3f) dia=%.2f  Δy=%+.3f"
              % (r["pad"], r["pad_x"], r["pad_y"], v["x"], v["y"], v["d"], r["dy"]))
        flags = []
        flags.append("走廊内" if r["in_corridor"] else "走廊外")
        flags.append("物理空带内" if r["in_phys_band"] else "物理空带外")
        flags.append("合规" if r["esc_ok_any"] else "★违反 |Δy|>=%.1f★" % min_dy)
        print("        判定: %s · %s"
              % (" · ".join(flags),
                 ("★满足 UP 方向" if r["esc_ok_up"] else
                  ("★满足 DOWN 方向" if r["esc_ok_down"] else "★UP/DOWN 均不满足"))))
        for c in r["nearest_csi"]:
            print("        距 CSI 脚 CONN_CAM.%-3s (%s) @ (%.3f,%.3f)  净距 %+.4f mm"
                  % (c["pad"], c["net"], c["x"], c["y"], c["gap"]))
        if not r["nearest_csi"]:
            print("        距 CSI 脚: (无 <%.2fmm 的)"
                  % (DRC_CLEARANCE + 0.5))
        for o in r["nearest_foreign"]:
            print("        距相邻异网%s %-16s [%s]  净距 %+.4f mm"
                  % (o["kind"], o["net"], o["layer"], o["gap"]))
        if not r["nearest_foreign"]:
            print("        距相邻异网铜: (无 <%.2fmm 的)"
                  % (DRC_CLEARANCE + 0.5))
    print()
    print("─" * 78)
    print("② 走廊带 (规则保护口径 y %.3f..%.3f) 内的 GND 孔"
          % (res["corridor"]["y0"], res["corridor"]["y1"]))
    print("─" * 78)
    if not res["corridor"]["vias"]:
        print("  (无)")
    for v in res["corridor"]["vias"]:
        print("  ★ via GND @ (%.3f,%.3f) dia=%.2f  Δy=%+.3f"
              % (v["x"], v["y"], v["d"], v["dy"]))
    print()
    print("─" * 78)
    print("③ CONN_CAM 被异网铜压住的脚 (层感知 · 阈值 %.2fmm)" % DRC_CLEARANCE)
    print("─" * 78)
    if not res["pressed"]:
        print("  (无)")
    for p in res["pressed"]:
        print("  CONN_CAM.%-3s (%s) @ (%.3f,%.3f)"
              % (p["pad"], p["net"], p["x"], p["y"]))
        for h in p["hits"]:
            print("      %+0.4fmm  %-6s %-18s [%s] %s"
                  % (h["gap"], h["kind"], h["net"], h["layer"], h["geom"]))
    print()
    print("─" * 78)
    print("③b CONN_CAM 出脚区压脚 (★跨网铜净距 < %.2fmm · 区 = x %.1f..%.1f · y %.3f..%.3f★)"
          % (DRC_CLEARANCE, CORRIDOR_X0, CORRIDOR_X1,
             CONN_CAM_PAD_ROW_Y - min_dy, CONN_CAM_PAD_ROW_Y + min_dy))
    print("─" * 78)
    if not res.get("zone_press"):
        print("  (无)")
    for z in res.get("zone_press", [])[:20]:
        print("  ★ %+0.4fmm  %-11s %-16s × %-16s [%s]  %s"
              % (z["gap"], z["kind"], z["net"], z["other"], z["layer"], z["geom"]))
    if len(res.get("zone_press", [])) > 20:
        print("  ... (共 %d 处)" % len(res["zone_press"]))
    print()
    print("─" * 78)
    print("④ 汇总读数 (★机器可判★)")
    print("─" * 78)
    print("  GND 下拉孔数                        = %d" % s["n_drop"])
    print("  违反 |Δy| >= %.3f 的孔数            = %d" % (min_dy, s["n_drop_esc_violation"]))
    print("  落在规则保护走廊带内的孔数          = %d" % s["n_drop_in_corridor"])
    print("  落在物理 4.3mm 空带内的孔数          = %d" % s["n_drop_in_phys_band"])
    print("  Δy 范围                             = %s .. %s"
          % (s["dy_min"], s["dy_max"]))
    print("  被异网铜压住的 CONN_CAM 脚数        = %d / %d"
          % (s["n_pressed_pads"], cc["n_pads"]))
    print("  出脚区跨网铜互压处数 (★压脚★)      = %d"
          % s.get("n_zone_press", 0))
    print()
    red = (s["n_drop_esc_violation"] > 0) or (s["n_drop_in_corridor"] > 0) \
        or (s["n_pressed_pads"] > 0) or (s.get("n_zone_press", 0) > 0)
    print("=== %s ===" % ("RED (有红)" if red else "ALL GREEN"))
    return red


# ══════════════════════════════════════════════════════════════════════
# 自证 (--selftest)
# ══════════════════════════════════════════════════════════════════════
def run_selftest():
    cases = []

    def add(name, fn):
        cases.append((name, fn))

    # ① 几何: 矩形与圆的净距 (相交 => 负)
    def c1():
        g = rect_circle_gap((0, 0, 1, 1), 0.5, 0.5, 0.2)
        assert g < 0, g                      # 圆心在矩形内 ⇒ 负
        g2 = rect_circle_gap((0, 0, 1, 1), 2.0, 0.5, 0.2)
        assert abs(g2 - (1.0 - 0.2)) < 1e-9, g2
        return True
    add("★反向①· 矩形-圆净距 (相交<0 / 相离=1.0-0.2)", c1)

    # ② 几何: 线段-矩形净距 (相交=0 / 相离=距离)
    def c2():
        assert seg_rect_gap((0, 0, 1, 1), 2, 0.5, 3, 0.5) == 1.0
        assert seg_rect_gap((0, 0, 1, 1), 0.5, 0.5, 2.0, 0.5) == 0.0
        return True
    add("★反向②· 线段-矩形净距 (相离=1.0 / 穿过=0.0)", c2)

    # ③ 逃逸规则语义 (★复刻 _gnd_drop_esc_ok★)
    def c3():
        assert esc_ok(51.4, 55.45, 4.0, "ANY") is True
        assert esc_ok(51.4, 52.30, 4.0, "ANY") is False   # ★臂 r 实测落点★
        assert esc_ok(51.4, 52.30, 4.0, "UP") is False
        assert esc_ok(51.4, 52.30, 4.0, "DOWN") is False
        assert esc_ok(51.4, 47.35, 4.0, "UP") is True
        assert esc_ok(51.4, 55.45, 4.0, "DOWN") is True
        return True
    add("★反向③· 逃逸规则语义 (ANY/UP/DOWN 三向各自判)", c3)

    # ④ ★反向用例: 造一块"合规"的假板 ⇒ 必须判绿 (★证明闸不是恒红★)
    #   ★★2026-12-10 hw-lead: ★**口径一分为二** (★判据方向没变, 只把两个口径对齐★)
    #     · 「规则保护带」= [焊盘下沿 51.850, 焊盘行中心 51.400 + MIN 4.000 = 55.400] (★判红用★)
    #       ⇒ 规则合规 (|Δy|>=4.0) 的孔**必然**落在本带之外 ⇒ 「0 违规 + 0 走廊内」自洽 ★
    #     · 「物理 4.3mm 空带」= [51.850, 56.150] (★只报数★)
    #       ⇒ Δy=+4.05 的孔 (y=55.450) **仍在物理空带内** ⇒ 本测试把这条**也钉死** (不许糊过去) ★
    def c4():
        pads = [
            dict(ref="CONN_CAM", num="1", x=78.9, y=51.4, w=0.275, h=0.9,
                 net="GND", layers=["F.Cu"]),
            dict(ref="CONN_CAM", num="2", x=79.4, y=51.4, w=0.275, h=0.9,
                 net="CSI_D0_D3_N", layers=["F.Cu"]),
        ]
        vias = [dict(x=78.9, y=55.45, d=0.6, layers=["F.Cu", "B.Cu"], net="GND")]
        r = analyse(pads, [], vias, 4.0)
        assert r["summary"]["n_drop_esc_violation"] == 0, r["summary"]
        assert r["summary"]["n_drop_in_corridor"] == 0, r["summary"]
        # ★**物理空带口径必须仍报「在带内」** (★不许为了好看把这条改成 0★)
        assert r["summary"]["n_drop_in_phys_band"] == 1, r["summary"]
        return True
    add("★反向④· 合规假板 (Δy=+4.05) ⇒ 0 违规 0 规则走廊内 (物理空带内 1)", c4)

    # ⑤ ★反向用例: 造一块"臂 r 同款"的假板 ⇒ 必须判红 (★证明闸不是恒绿★)
    def c5():
        pads = [
            dict(ref="CONN_CAM", num="1", x=78.9, y=51.4, w=0.275, h=0.9,
                 net="GND", layers=["F.Cu"]),
            dict(ref="CONN_CAM", num="2", x=79.4, y=51.4, w=0.275, h=0.9,
                 net="CSI_D0_D3_N", layers=["F.Cu"]),
        ]
        vias = [dict(x=78.9, y=52.30, d=0.6, layers=["F.Cu", "B.Cu"], net="GND")]
        r = analyse(pads, [], vias, 4.0)
        assert r["summary"]["n_drop_esc_violation"] == 1, r["summary"]
        assert r["summary"]["n_drop_in_corridor"] == 1, r["summary"]
        return True
    add("★反向⑤· 臂 r 同款假板 (Δy=+0.90) ⇒ 1 违规 1 走廊内", c5)

    # ⑥ ★反向: 压脚判定必须【层感知】 (In2.Cu 走线压 F.Cu 焊盘 ⇒ 不算压脚)
    def c6():
        pads = [dict(ref="CONN_CAM", num="2", x=79.4, y=51.4, w=0.275, h=0.9,
                     net="CSI_D0_D3_N", layers=["F.Cu"])]
        t_in = dict(x1=79.4, y1=51.4, x2=79.4, y2=52.0, w=0.25,
                    layer="In2.Cu", net="OTHER")
        r = analyse(pads, [t_in], [], 4.0)
        assert r["summary"]["n_pressed_pads"] == 0, r["summary"]
        t_f = dict(t_in, layer="F.Cu")
        r2 = analyse(pads, [t_f], [], 4.0)
        assert r2["summary"]["n_pressed_pads"] == 1, r2["summary"]
        # ★★2026-12-10 hw-lead 增补: ★**出脚区"跨网互压"必须可判 (★层感知 + 同网不算★) ★★
        _p = [dict(ref="CONN_CAM", num="1", x=78.9, y=51.4, w=0.275, h=0.9,
                   net="GND", layers=["F.Cu"])]
        _ta = dict(x1=80.0, y1=50.0, x2=81.0, y2=50.0, w=0.25,
                   layer="F.Cu", net="NET_A")
        _tb = dict(x1=80.0, y1=50.3, x2=81.0, y2=50.3, w=0.25,
                   layer="F.Cu", net="NET_B")
        rz = analyse(_p, [_ta, _tb], [], 4.0)
        assert rz["summary"]["n_zone_press"] >= 1, rz["summary"]
        # ★同网 ⇒ 不算压脚
        rz2 = analyse(_p, [_ta, dict(_tb, net="NET_A")], [], 4.0)
        assert rz2["summary"]["n_zone_press"] == 0, rz2["summary"]
        # ★异层 ⇒ 不算压脚 (层感知)
        rz3 = analyse(_p, [_ta, dict(_tb, layer="In2.Cu")], [], 4.0)
        assert rz3["summary"]["n_zone_press"] == 0, rz3["summary"]
        return True
    add("★反向⑥· 压脚判定层感知 + 出脚区跨网互压可判", c6)

    # ⑦ ★反向: 走廊带边界必须按【实测的 51.850..55.400 (规则保护口径)】判定
    #   ★★2026-12-10 hw-lead: 旧版用单一走廊带 [51.850..56.150] ⇒ 「55.45 算带内」
    #     ⇒ 与测试 ④ (「55.45 算带外」) **自相矛盾** ⇒ 旧版 ④/⑦ 不可能同时通过 ★
    #     ⇒ ★**现在两个口径分开钉死** (★判据方向没变★) ★
    def c7():
        pads = [dict(ref="CONN_CAM", num="1", x=78.9, y=51.4, w=0.275, h=0.9,
                     net="GND", layers=["F.Cu"])]
        # ★规则保护带 = [51.850, 55.400] (边界值 55.35 在内 / 55.45 在外)
        for y, want in ((52.30, 1), (55.35, 1), (55.45, 0), (56.20, 0),
                        (51.80, 0)):
            v = dict(x=78.9, y=y, d=0.6, layers=["F.Cu", "B.Cu"], net="GND")
            r = analyse(pads, [], [v], 4.0)
            assert r["summary"]["n_drop_in_corridor"] == want, (y, r["summary"])
        # ★物理 4.3mm 空带 = [51.850, 56.150] (边界值 55.45 在内 / 56.20 在外)
        for y, want in ((55.45, 1), (56.15, 1), (56.20, 0)):
            v = dict(x=78.9, y=y, d=0.6, layers=["F.Cu", "B.Cu"], net="GND")
            r = analyse(pads, [], [v], 4.0)
            assert r["summary"]["n_drop_in_phys_band"] == want, (y, r["summary"])
        return True
    add("★反向⑦· 走廊带双口径边界 (规则带 51.850..55.400 / 物理带 ..56.150)", c7)

    # ⑧ ★反向: Δy 汇总必须取真实 min/max
    def c8():
        pads = [dict(ref="CONN_CAM", num=n, x=78.9 + 1.5 * i, y=51.4,
                     w=0.275, h=0.9, net="GND", layers=["F.Cu"])
                for i, n in enumerate(("1", "4", "7"))]
        vias = [dict(x=78.9 + 1.5 * i, y=y, d=0.6, layers=["F.Cu", "B.Cu"],
                     net="GND")
                for i, y in enumerate((52.30, 55.45, 47.35))]
        r = analyse(pads, [], vias, 4.0)
        assert r["summary"]["dy_min"] == -4.05, r["summary"]
        assert r["summary"]["dy_max"] == 4.05, r["summary"]
        return True
    add("★反向⑧· Δy min/max 汇总 (±4.05 三孔)", c8)

    passed = 0
    for name, fn in cases:
        try:
            fn()
            print("  ✔ %s" % name)
            passed += 1
        except Exception as e:
            print("  ❌ %s  ⇒ %s" % (name, e))
    print("\n%d/%d 通过" % (passed, len(cases)))
    if passed == len(cases):
        print("ALL TESTS PASS")
        return 0
    return 1


# ══════════════════════════════════════════════════════════════════════
def _fingerprint(path):
    try:
        st = os.stat(path)
        import hashlib
        h = hashlib.md5()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return dict(md5=h.hexdigest(), size=st.st_size, mtime=st.st_mtime)
    except Exception as e:
        return dict(error=repr(e))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", default=ARM_R_BOARD)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json", default=None)
    ap.add_argument("--min-dy", type=float, default=ESC_MIN_DEFAULT)
    a = ap.parse_args()

    if a.selftest:
        return run_selftest()

    if not os.path.exists(a.board):
        print("❌ 找不到板: %s" % a.board)
        return 2

    fp_before = _fingerprint(REAL_BOARD)
    pads, tracks, vias = load_board(a.board)
    res = analyse(pads, tracks, vias, a.min_dy)
    red = report(pads, tracks, vias, res, a.board, a.min_dy)

    fp_after = _fingerprint(REAL_BOARD)
    print()
    print("─" * 78)
    print("⑤ 真板三证 (★只读自证·闸不许写板★)")
    print("─" * 78)
    print("  before: md5=%s size=%s mtime=%s"
          % (fp_before.get("md5"), fp_before.get("size"),
             fp_before.get("mtime")))
    print("  after : md5=%s size=%s mtime=%s"
          % (fp_after.get("md5"), fp_after.get("size"),
             fp_after.get("mtime")))
    unchanged = (fp_before.get("md5") == fp_after.get("md5")
                 and fp_before.get("size") == fp_after.get("size")
                 and fp_before.get("mtime") == fp_after.get("mtime"))
    print("  ⇒ 真板逐字节未动 = %s" % ("YES ✔" if unchanged else "NO ✘"))
    if not unchanged:
        red = True

    if a.json:
        out = dict(
            tool="HW/check_conn_cam_escape.py",
            board=a.board,
            min_dy=a.min_dy,
            real_board_fingerprint=dict(before=fp_before, after=fp_after,
                                        unchanged=unchanged),
            result=res,
            verdict=("RED" if red else "ALL GREEN"),
        )
        d = os.path.dirname(os.path.abspath(a.json))
        if d and not os.path.isdir(d):
            os.makedirs(d, exist_ok=True)
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=2)
        print("  ⇒ JSON 已落: %s" % a.json)

    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main())
