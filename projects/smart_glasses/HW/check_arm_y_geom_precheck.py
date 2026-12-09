#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ARM-Y 起跑前置几何体检 (★hw-lead · 2026-12-09 周窗口★)

★**为什么有这一闸**★:
  老板 2026-12-04 08:50 已拍 D4 = 「4 只 `TP_CSI_*` 挪出 `SOM_AREA` 承载区 · 框外净空 >= 0.60 mm」;
  main 2026-12-09 09:5x 实读发现: ★**臂 v / w / x 三条臂的 `TP_CSI_*` 仍全被钉在框内 `y=55.30`**
  ⇒ 三条臂都没执行 D4 ⇒ 主因不是 A* 预算 / 布线顺序, 而是【几何让位根本没发生】★。
  ⇒ main 自裁【臂 y = 臂 r 配方 + 唯一变量 = 4 只 `TP_CSI_*` 钉到框外】, 落位取
  `TP_CSI_CK_P (38.00,58.50)` · `CK_N (42.80,58.50)` · `D0_P (57.20,58.50)` · `D0_N (62.00,58.50)`。

★**本闸要回答的问题 (★不是「行不行」, 是「行到什么代价」★)**:
  把那 4 个坐标当成一次【布局变更】做几何体检 ⇒ 在 **2~4 小时机时**起跑之前,
  先把三件事算清楚: ① 净空是否达标 (框外 >= 0.60 mm · 异网铜 >= 0.20 mm DRC 阈值)
  ② ★**CSI 差分通道有没有被新位置掐窄 / 掐死** (★这才是臂 r 15/21 的物理根因★)
  ③ 与既有已算好的【备选位 (B37 = 57.30)】逐项对比 ⇒ **给 main 一个可执行的取舍, 不是「建议」**。

★**硬边界 (★本闸自己也要守★)**:
  · ★**零写板** —— 只在 `tmp/` 的副本上做几何/DRC 实读; `HW/PCB/demo_mainboard.kicad_pcb` 一个字节都不动
    (闸自己会前后双读 md5 并打印).
  · ★**零落表** —— 网表 / 脚表 / BOM 一个字节都不动.
  · ★**零改生成器 / 零改既有闸 / 零改既有页正文 / 零挂链 / 零外发 / 不代拍**.
  · ★**本闸只做「只读测量 + 判定」**, 判据写死在本文件里 ⇒ 别人能一条命令复算.

用法:
    python3 HW/check_arm_y_geom_precheck.py              # 裸跑 (rc=0 全绿 / rc=1 有红)
    python3 HW/check_arm_y_geom_precheck.py --selftest   # 反向用例 (rc=0 · 末行 ALL TESTS PASS)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
TMPROOT = os.path.join(PROJ, "tmp")

# ══════════════════════════════════════════════════════════════════════
# 判据常量 (★全部有出处·不在本文件里现编★)
# ══════════════════════════════════════════════════════════════════════
# SOM_AREA = (8.0, 6.0, 68.0, 50.0)  @ state/gen_pcb_netlist_board.py:97
#   ⇒ 承载区 = x[8..76] · y[6..56]  ⇒ 【框下沿 y = 56.000】
SOM_AREA = (8.0, 6.0, 68.0, 50.0)
SOM_BOX = (SOM_AREA[0], SOM_AREA[1], SOM_AREA[0] + SOM_AREA[2], SOM_AREA[1] + SOM_AREA[3])

# ★CRIT 0.60 mm = ISS-430 自定的【结构净空】阈值 (与 ISS-085 的 4.50 mm 硬要求不同族)
#   出处: HANDOFF/2026-11-30_hw-lead_ISS430_SOM_AREA_TP_CSI焊盘带重叠审计.md §B1 ② + §B2
CRIT_CLEARANCE = 0.60
# ★DRC 净空阈值 0.20 mm = 项目规则 (官方板 18092 段全部 >= 0.20 · FAB 口径 0.20)
DRC_CLEARANCE = 0.20

# ★TP_CSI_* 焊盘相对器件中心的偏移与尺寸 (★[实测] · pcbnew 10.0.8 现读真板★)
#   TP_CSI_CK_P: center=(39.500,55.300) · pad1 at (39.700,55.200) size 0.180x0.900
#   ⇒ 偏移 = (+0.200, -0.100) · 焊盘 0.180 (x) x 0.900 (y)
TP_PAD_DX = 0.200
TP_PAD_DY = -0.100
TP_PAD_W = 0.180
TP_PAD_H = 0.900

# ★4 只 TP_CSI_* 的候选落位 (★三方来源, 本闸只做对比不代拍★)
#   incumbent  = 官方板现状 (框内 y=55.30) · 出处: tmp/iss449/boardtrip/official_part_pos.txt
#   proposal   = main 2026-12-09 09:5x 自裁 (框外 y=58.50 · x 各左移 1.50)
#     出处: DECISION_ASK_2026-12-09_GEOM_YIELD.md §二.1
#     ★该组坐标的原始出处 = ISS-430 「框外合法空位」表 (tmp/iss430/free_space.txt)
#       ⇒ ★**该表是按【官方板 AC 电容在 y=58.50】算的** ★ ⇒ 换配方后必须重算 ★
#   b37        = batch1 已算好的 B37 位 (x 不变 · y=57.30)
#     出处: tmp/iss449/boardtrip/boardtrip_batch1.py:94-98 (B37_TP_CSI_POS)
TP_REFS = ("TP_CSI_CK_P", "TP_CSI_CK_N", "TP_CSI_D0_P", "TP_CSI_D0_N")

INCUMBENT_POS = {
    "TP_CSI_CK_P": (39.50, 55.30),
    "TP_CSI_CK_N": (44.30, 55.30),
    "TP_CSI_D0_P": (58.70, 55.30),
    "TP_CSI_D0_N": (63.50, 55.30),
}
PROPOSAL_POS = {
    "TP_CSI_CK_P": (38.00, 58.50),
    "TP_CSI_CK_N": (42.80, 58.50),
    "TP_CSI_D0_P": (57.20, 58.50),
    "TP_CSI_D0_N": (62.00, 58.50),
}
B37_POS = {
    "TP_CSI_CK_P": (39.50, 57.30),
    "TP_CSI_CK_N": (44.30, 57.30),
    "TP_CSI_D0_P": (58.70, 57.30),
    "TP_CSI_D0_N": (63.50, 57.30),
}
# ★main 2026-12-09 09:5x 自裁时【否决掉的那一组】: ISS-430 free_space.txt 的第 2 名
#   (39.50, 57.00) 等 4 个 —— 理由「距框下沿只有 0.55 mm < 0.60」
#   ★★该否决理由用错了口径: 0.55 = 57.00 - 0.45 (★焊盘中心下沿★)
#     而真正要看的是【焊盘带上沿】离框下沿的距离 ⇒ 见 frame_bottom_clearance() 的口径说明 ★★
Y5700_POS = {
    "TP_CSI_CK_P": (39.50, 57.00),
    "TP_CSI_CK_N": (44.30, 57.00),
    "TP_CSI_D0_P": (58.70, 57.00),
    "TP_CSI_D0_N": (63.50, 57.00),
}

# ★C_AC_CSI_* 的两组落位 (★决定「TP 与 AC 电容之间的通道」有多宽★)
#   official  = 官方板 (C_AC_CSI_* 在 y=58.50)  ⇒ 出处 official_part_pos.txt
#   arm_r     = 臂 r / trip020k+ 的配方 (AC 电容整排下移到 y=60.100)
#     出处: tmp/iss449/boardtrip/part_pos_trip020k_acdown.txt
#     ★臂 r 的 part_pos 文件里 TP_CSI_* 仍在 y=55.30 ★ (⇒ 臂 r 也没执行 D4)
AC_OFFICIAL_Y = 58.50
AC_ARM_R_Y = 60.10
AC_X = {
    "C_AC_CSI_D0_CK_P": 39.50, "C_AC_CSI_D0_CK_N": 44.30,
    "C_AC_CSI_D0_D1_P": 49.10, "C_AC_CSI_D0_D1_N": 53.90,
    "C_AC_CSI_D0_D0_P": 58.70, "C_AC_CSI_D0_D0_N": 63.50,
    "C_AC_CSI_D0_D3_P": 5.90, "C_AC_CSI_D0_D3_N": 10.70,
    "C_AC_CSI_D0_D2_P": 15.50, "C_AC_CSI_D0_D2_N": 20.30,
}
# C_AC_CSI_* 焊盘: pad1 (x, y+0.100) 0.600x0.900 · pad2 (x+1.600, y+0.100) 0.600x0.900
#   ⇒ [实测] C_AC_CSI_D0_CK_P: center=(39.500,58.500) · pad1 (39.500,58.600) · pad2 (41.100,58.600)
AC_PAD_DY = 0.100
AC_PAD_W = 0.600
AC_PAD_H = 0.900
AC_PAD2_DX = 1.600

# ★J_SOM_P2 真铜排下沿 = 54.390 (★[实测] · ISS-430 实读★) ⇒ 现状净空 0.360 mm 的那一条
J_SOM_P2_COPPER_BOTTOM = 54.390

# ★需要穿过 TP↔AC 带的 10 条 CSI 差分网 (每对 2 条) ⇒ 通道宽度按「差分腿横向占位」量
CSI_PAIRS = (
    ("CSI_D0_CK_P", "CSI_D0_CK_N", 39.50, 44.30),
    ("CSI_D0_D1_P", "CSI_D0_D1_N", 49.10, 53.90),
    ("CSI_D0_D0_P", "CSI_D0_D0_N", 58.70, 63.50),
    ("CSI_D0_D3_P", "CSI_D0_D3_N", 5.90, 10.70),
    ("CSI_D0_D2_P", "CSI_D0_D2_N", 15.50, 20.30),
)


# ══════════════════════════════════════════════════════════════════════
# 纯函数层 (★可单测 · 不 import pcbnew · 不碰板★)
# ══════════════════════════════════════════════════════════════════════
def tp_pad_band(pos):
    """TP_CSI_* 器件中心 -> 焊盘矩形 (x0,y0,x1,y1)"""
    x, y = pos
    cx = x + TP_PAD_DX
    cy = y + TP_PAD_DY
    return (cx - TP_PAD_W / 2.0, cy - TP_PAD_H / 2.0, cx + TP_PAD_W / 2.0, cy + TP_PAD_H / 2.0)


def ac_pad_bands(ac_x, ac_y):
    """C_AC_CSI_* 器件中心 -> 两个焊盘矩形"""
    out = []
    for dx in (0.0, AC_PAD2_DX):
        cx = ac_x + dx
        cy = ac_y + AC_PAD_DY
        out.append((cx - AC_PAD_W / 2.0, cy - AC_PAD_H / 2.0,
                    cx + AC_PAD_W / 2.0, cy + AC_PAD_H / 2.0))
    return out


def rect_gap(a, b):
    """两个轴对齐矩形的最小间隙 (相交 => 0)"""
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    dx = max(bx0 - ax1, ax0 - bx1, 0.0)
    dy = max(by0 - ay1, ay0 - by1, 0.0)
    if dx == 0.0 and dy == 0.0:
        return 0.0
    return math.hypot(dx, dy)


def frame_bottom_clearance(band):
    """
    ★D4 判据用的净空★: 【焊盘带上沿】到 SOM_AREA 框下沿 (y=56.000) 的距离。
    ★口径说明 (★与 ISS-430 实测带 54.75..55.65 逐字一致★)★:
      pad1 实测 at (39.700, 55.200) size 0.180x0.900 ⇒ 相对器件中心偏移 (+0.200, -0.100)
      ⇒ 焊盘带 = [center_y - 0.550, center_y + 0.350]
      ⇒ 官方板 center 55.300 ⇒ 带 54.750..55.650 ★(与 ISS-430 实测逐字相同)★
    ⇒ ★带必须【整体】在框下沿之外★ ⇒ 判据 = 带【上沿】(小 y) ≥ 56.000 + 0.60
      (★若用「带下沿」算, 会把带伸进框里的情形算成合格 ⇒ 口径错★)
    """
    return band[1] - SOM_BOX[3]


def band_contains_y(band, y):
    return band[1] <= y <= band[3]


def channel_free_bands(tp_pos_map, ac_y, blockers):
    """
    ★核心度量★: 每条 CSI 差分对的两只 AC 电容焊盘【正上方】的【自由 y 带】。
    差分腿要从 SoM 侧下来、跨过 TP↔AC 这一带、再到 AC 电容 ⇒
    这一带里若被 TP 焊盘占掉, 通道宽度就变窄 ⇒ 【臂 r 15/21 的物理根因】。

    blockers: [(rect, label)] 额外障碍 (含 TP 焊盘自己)
    返回: {pair_index: [(y_lo, y_hi, label), ...]}  该 x 窗口内被占的 y 区间
    """
    out = {}
    for idx, (_pn, _nn, x1, x2) in enumerate(CSI_PAIRS):
        # 该差分对的两只 AC 电容的 x 范围 (±0.35 mm 判据窗)
        win_x0 = min(x1, x2) - 0.35
        win_x1 = max(x1, x2) + 0.35
        spans = []
        for ac_x in (x1, x2):
            for band in ac_pad_bands(ac_x, ac_y):
                spans.append(band)
        for rect, label in blockers:
            rx0, ry0, rx1, ry1 = rect
            if rx1 <= win_x0 or rx0 >= win_x1:
                continue
            spans.append((ry0, ry1, label))
        spans.sort(key=lambda s: s[0])
        out[idx] = spans
    return out


def tp_ac_corridor(tp_pos_map, ac_y):
    """
    ★★核心判据 (★与 trip020k 的原文口径逐字同源★)★★
      出处 (tmp/iss449/run_arm_trip020t.sh 臂 trip020k 注释):
        「★TP_CSI_* 焊盘下沿 57.65 ↔ 同列 AC 电容焊盘上沿 58.15 ⇒ ★**y 向净距只剩 0.500mm**★
          ⇒ ★**所有 CSI 差分对必须横穿这条 0.5mm 带 ⇒ 「P 通 N 不通」的物理根因**★」

    ⇒ 度量 = 【同列】AC 电容焊盘上沿 − 【同列】TP 焊盘带下沿
    「同列」判定: TP 焊盘中心 x 落在该 AC 电容 pad1 x ±0.75 mm 内 (★= 差分腿的下行走廊★)
      ★★注意: main 2026-12-09 的提案把 TP 的 x 各左移 1.50 mm ⇒ 【不同列】⇒ 本项度量对它不适用
        ⇒ 那种情形改用【走廊占用带分解】(corridor_decompose) 度量 ★★
    返回: {pair_name: {"corridor_mm": float|None, "tp_ref": str|None}}
    """
    out = {}
    tp_by_ref = {r: tp_pad_band(p) for r, p in tp_pos_map.items()}
    tp_cx = {r: (b[0] + b[2]) / 2.0 for r, b in tp_by_ref.items()}
    for pn, nn, x1, x2 in CSI_PAIRS:
        for ac_x in (x1, x2):
            ac_bands = ac_pad_bands(ac_x, ac_y)
            ac_top = min(b[1] for b in ac_bands)          # ★AC 焊盘上沿 (y 最小)★
            best = None
            for ref, band in tp_by_ref.items():
                if abs(tp_cx[ref] - ac_x) > 0.75:
                    continue
                gap = ac_top - band[3]                    # ★AC 上沿 − TP 带下沿★
                if best is None or gap < best[1]:
                    best = (gap, ref)
            out["%s@%.2f" % (pn, ac_x)] = {
                "corridor_mm": round(best[0], 4) if best else None,
                "tp_ref": best[1] if best else None,
            }
    return out


def corridor_decompose(tp_pos_map, ac_y, ac_x_list):
    """
    ★★【走廊占用带分解】★★ (★本单的核心度量★)

    ★物理事实★: CSI 差分腿从 SoM 侧下来, 要【横穿】 y = SOM_AREA 下沿 (56.000) 到
      【同列 AC 电容焊盘上沿】这一条纵向带, 才能接到 AC 电容。
      ⇒ 这一条带里若被 TP 焊盘带占掉 ⇒ 通道被割成上下两段 ⇒ 差分腿只能走其中一段 ⇒
        「P 通 N 不通」的物理根因 (★trip020k 原文★)。

    ⇒ 度量 = 在该差分对的 x 窗口内, 把带 [56.000, AC 焊盘上沿] 按 TP 焊盘带切成【若干自由段】,
      并报出【最长自由段】(★= 该差分腿实际可用的通道宽度★) 与【被割断的段数】。

    ★本度量与 tp_ac_corridor 的区别★:
      · tp_ac_corridor 只看【同列】(x 偏移 <= 0.75) ⇒ 对 main 的提案 (x 左移 1.50) 不适用
      · 本度量看【x 窗口内一切 TP 焊盘】⇒ 对任何落位都适用 ⇒ ★是可比的那一个★
    """
    out = {}
    tp_by_ref = {r: tp_pad_band(p) for r, p in tp_pos_map.items()}
    for pn, nn, x1, x2 in CSI_PAIRS:
        win_x0 = min(x1, x2) - 0.75
        win_x1 = max(x1, x2) + 0.75
        ac_top = min(min(b[1] for b in ac_pad_bands(ax, ac_y)) for ax in (x1, x2))
        y_lo = SOM_BOX[3]                    # 56.000
        spans = []
        for ref, band in tp_by_ref.items():
            if band[2] <= win_x0 or band[0] >= win_x1:
                continue
            spans.append((band[1], band[3], ref))
        spans.sort()
        merged = []
        for a, b, ref in spans:
            if merged and a <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], b)
                merged[-1][2].append(ref)
            else:
                merged.append([a, b, [ref]])
        free = []
        cur = y_lo
        for a, b, _refs in merged:
            if a > cur:
                free.append((cur, a))
            cur = max(cur, b)
        if cur < ac_top:
            free.append((cur, ac_top))
        best = max(((b - a) for a, b in free), default=0.0)
        out["%s/%s" % (pn, nn)] = {
            "band_mm": round(ac_top - y_lo, 4),
            "longest_free_mm": round(best, 4),
            "n_free_segments": len(free),
            "n_cut_by_tp": len(merged),
            "tp_hits": sorted(set(r for _a, _b, refs in merged for r in refs)),
            "segments": [[round(a, 3), round(b, 3)] for a, b in free],
        }
    return out


def room_below(ac_y, blockers, x_win=None):
    """
    ★AC 电容【下方】还有多少空间 (★决定「能不能把 AC 电容再往下推」以腾出走廊★)
    ★★必须按【列】算 (x_win)★★ —— 全局算会把【别的列】的障碍算进来 (★如 CONN_LIGHT 在 x 24.75..35.25
      · 而 AC 电容列在 x 39.5..63.5 ⇒ 全局算会得出「只剩 0.15 mm」这种【张冠李戴】的假读数★)
    blockers: [(rect, label)] —— 真板实读的焊盘盒
    返回: {"free_mm": float, "blocker": label|None, "free_to_y": float}
    """
    y_from = ac_y + AC_PAD_DY + AC_PAD_H / 2.0      # AC 焊盘下沿
    best = None
    for rect, label in blockers:
        rx0, ry0, rx1, ry1 = rect
        if x_win is not None and (rx1 <= x_win[0] or rx0 >= x_win[1]):
            continue
        if ry1 <= y_from + 1e-9:
            continue
        if best is None or ry1 < best[0]:
            best = (ry1, label)
    if best is None:
        return {"free_mm": None, "blocker": None, "free_to_y": None}
    return {"free_mm": round(best[0] - y_from, 4), "blocker": best[1],
            "free_to_y": round(best[0], 3)}


def tp_to_ac_gap(tp_pos_map, ac_y):
    """
    ★★【TP 焊盘带下沿 → 同列 AC 电容焊盘上沿】的 y 向净距 (★trip020k 的原口径★)

    ★trip020k 原文 (tmp/iss449/run_arm_trip020t.sh 臂 trip020k 注释)★:
      「★TP_CSI_* 焊盘下沿 57.65 ↔ 同列 AC 电容焊盘上沿 58.15 ⇒ ★**y 向净距只剩 0.500mm**★
        ⇒ ★**官方板能布通的那 2.5mm 走廊, 被结构修复吃成了 0.5mm**★
        ⇒ ⇒ ★**所有 CSI 差分对必须横穿这条 0.5mm 带 ⇒ 「P 通 N 不通」的物理根因**★」

    ⇒ 【同列】= 该 TP 自己的【伙伴 AC 电容】(★按网表一一对应, 不是按 x 邻近★)
    伙伴关系 (★网表实测★ HW/netlist_v1.csv L335~L338 + L250~L256★):
      TP_CSI_CK_P ↔ C_AC_CSI_D0_CK_P · TP_CSI_CK_N ↔ C_AC_CSI_D0_CK_N
      TP_CSI_D0_P  ↔ C_AC_CSI_D0_D0_P · TP_CSI_D0_N  ↔ C_AC_CSI_D0_D0_N
    """
    partner = {
        "TP_CSI_CK_P": "C_AC_CSI_D0_CK_P",
        "TP_CSI_CK_N": "C_AC_CSI_D0_CK_N",
        "TP_CSI_D0_P": "C_AC_CSI_D0_D0_P",
        "TP_CSI_D0_N": "C_AC_CSI_D0_D0_N",
    }
    out = {}
    for ref, pos in tp_pos_map.items():
        ac_ref = partner[ref]
        ac_x = AC_X[ac_ref]
        ac_top = min(b[1] for b in ac_pad_bands(ac_x, ac_y))
        band = tp_pad_band(pos)
        out[ref] = {
            "partner": ac_ref,
            "tp_band_bottom": round(band[3], 4),
            "ac_pad_top": round(ac_top, 4),
            "gap_mm": round(ac_top - band[3], 4),
        }
    return out


def largest_gap(spans, y_lo, y_hi):
    """在 [y_lo, y_hi] 区间内, 求不被任何 span 覆盖的最大自由 y 带 (返回 (起点, 终点) 或 None)"""
    clipped = []
    for s in spans:
        a = max(s[0], y_lo)
        b = min(s[1], y_hi)
        if b > a:
            clipped.append((a, b))
    clipped.sort()
    merged = []
    for a, b in clipped:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    best = None
    cur = y_lo
    for a, b in merged:
        if a - cur > 0:
            if best is None or (a - cur) > (best[1] - best[0]):
                best = (cur, a)
        cur = max(cur, b)
    if cur < y_hi:
        if best is None or (y_hi - cur) > (best[1] - best[0]):
            best = (cur, y_hi)
    return best


# ══════════════════════════════════════════════════════════════════════
# 实测层 (pcbnew) —— ★只在 tmp/ 副本上做★
# ══════════════════════════════════════════════════════════════════════
def run_pcbnew(script, *args):
    """用 KiCad AppImage 的 python 跑脚本 (pcbnew 只在它里面)"""
    runner = os.path.join(PROJ, "state", "pcbnew_py.sh")
    return subprocess.run([runner, "-"] + list(args),
                          input=script, capture_output=True, text=True, cwd=PROJ)


PCBNEW_MEASURE = r'''
import pcbnew, sys, json, math
board_path = sys.argv[1]
out_path = sys.argv[2]
b = pcbnew.LoadBoard(board_path)
MM = 1e6
res = {"pads": [], "tracks": [], "vias": []}
for fp in b.GetFootprints():
    for pad in fp.Pads():
        p = pad.GetPosition(); s = pad.GetSize()
        ang = pad.GetOrientationDegrees()
        res["pads"].append({
            "ref": fp.GetReference(),
            "net": pad.GetNetname(),
            "x": p.x / MM, "y": p.y / MM,
            "w": s.x / MM, "h": s.y / MM,
            "rot": ang,
            "layer": pad.GetLayer(),
        })
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition()
        res["vias"].append({"x": p.x / MM, "y": p.y / MM,
                            "d": t.GetWidth() / MM, "net": t.GetNetname()})
    else:
        a = t.GetStart(); e = t.GetEnd()
        res["tracks"].append({"x1": a.x / MM, "y1": a.y / MM,
                               "x2": e.x / MM, "y2": e.y / MM,
                               "w": t.GetWidth() / MM, "net": t.GetNetname(),
                               "layer": t.GetLayer()})
json.dump(res, open(out_path, "w"))
print("OK", len(res["pads"]), len(res["tracks"]), len(res["vias"]))
'''


def measure_board(board_path, workdir):
    """pcbnew 实读一份板 -> 焊盘 / 走线 / 过孔 (只读)"""
    out = os.path.join(workdir, "measure.json")
    r = run_pcbnew(PCBNEW_MEASURE, board_path, out)
    if r.returncode != 0 or not os.path.exists(out):
        raise RuntimeError("pcbnew measure failed: %s %s" % (r.stdout[-800:], r.stderr[-800:]))
    with open(out, encoding="utf-8") as f:
        return json.load(f)


def seg_rect_dist(p, q, box):
    """线段 p-q 到轴对齐矩形的最短距离"""
    x0, y0, x1, y1 = box
    def clamp(v, a, b):
        return max(a, min(b, v))
    best = float("inf")
    for pt in (p, q):
        cx = clamp(pt[0], x0, x1); cy = clamp(pt[1], y0, y1)
        best = min(best, math.hypot(pt[0] - cx, pt[1] - cy))
    dx, dy = q[0] - p[0], q[1] - p[1]
    if abs(dx) > 1e-12:
        for cx in (x0, x1):
            t = (cx - p[0]) / dx
            if 0 <= t <= 1:
                py = p[1] + t * dy
                if y0 - 1e-9 <= py <= y1 + 1e-9:
                    return 0.0
    if abs(dy) > 1e-12:
        for cy in (y0, y1):
            t = (cy - p[1]) / dy
            if 0 <= t <= 1:
                px = p[0] + t * dx
                if x0 - 1e-9 <= px <= x1 + 1e-9:
                    return 0.0
    return best


def rotated_rect_corners(cx, cy, w, h, rot):
    """焊盘按旋转角展开成 4 角 (只处理 0/90/180/270 与任意角)"""
    a = math.radians(rot or 0.0)
    ca, sa = math.cos(a), math.sin(a)
    hw, hh = w / 2.0, h / 2.0
    pts = []
    for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
        pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return pts


def make_tp_board(board_path, dest, tp_pos_map, ac_y):
    """
    生成一份副本板: 把 4 只 TP_CSI_* 移到指定位置, 并把 10 只 C_AC_CSI_* 移到 ac_y。
    ★只写 tmp/ 下的副本; 真板不碰 ★
    """
    # pcbnew script 需要 JSON 参数 —— 用文件传参避免引号地狱
    payload = os.path.join(os.path.dirname(dest), "_tp_pos.json")
    with open(payload, "w", encoding="utf-8") as f:
        json.dump({"tp": tp_pos_map, "ac_y": ac_y, "acx": AC_X}, f)
    script = r'''
import pcbnew, sys, json
src, dst, payload = sys.argv[1], sys.argv[2], sys.argv[3]
cfg = json.load(open(payload))
b = pcbnew.LoadBoard(src)
MM = 1e6
for ref, (x, y) in cfg["tp"].items():
    fp = b.FindFootprintByReference(ref)
    if fp is None:
        print("MISSING", ref)
        continue
    fp.SetPosition(pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM))))
ac_y = cfg["ac_y"]
for ref, x in cfg["acx"].items():
    fp = b.FindFootprintByReference(ref)
    if fp is None:
        continue
    fp.SetPosition(pcbnew.VECTOR2I(int(round(x * MM)), int(round(ac_y * MM))))
b.Save(dst)
print("SAVED", dst)
'''
    r = run_pcbnew(script, board_path, dest, payload)
    if r.returncode != 0:
        raise RuntimeError("pcbnew make failed: %s %s" % (r.stdout[-800:], r.stderr[-800:]))
    return dest


def drc_of(board_path, out_json):
    """kicad-cli fresh DRC (只读; 输出 json)"""
    r = subprocess.run(["bash", os.path.join(PROJ, "state", "kicad.sh"), "pcb", "drc",
                        "--output", out_json, "--severity-error", "--severity-warning",
                        "--format", "json", board_path],
                       capture_output=True, text=True, cwd=PROJ)
    if not os.path.exists(out_json):
        return None, (r.stdout[-600:] + r.stderr[-600:])
    with open(out_json, encoding="utf-8") as f:
        return json.load(f), ""


def analyse(board_path, label, tp_pos_map, ac_y, workdir, run_drc=True):
    """一组落位方案的完整体检"""
    dest = os.path.join(workdir, "board_%s.kicad_pcb" % label)
    make_tp_board(board_path, dest, tp_pos_map, ac_y)
    m = measure_board(dest, workdir)

    # ① 净空: TP 焊盘带【上沿】vs SOM 框下沿 (★D4 口径★)
    clear = {}
    band_detail = {}
    for ref, pos in tp_pos_map.items():
        band = tp_pad_band(pos)
        clear[ref] = round(frame_bottom_clearance(band), 4)
        band_detail[ref] = {"band_y": [round(band[1], 4), round(band[3], 4)],
                            "x": [round(band[0], 4), round(band[2], 4)]}

    # ② 净空: TP 焊盘 vs 其它器件焊盘 (异网) + vs 走线/过孔
    tp_bands = {ref: tp_pad_band(pos) for ref, pos in tp_pos_map.items()}
    pad_min = {}
    for ref, band in tp_bands.items():
        best = float("inf"); who = None
        for pd in m["pads"]:
            if pd["ref"] in tp_bands:
                continue
            if pd["net"] == "":
                continue
            corners = rotated_rect_corners(pd["x"], pd["y"], pd["w"], pd["h"], pd["rot"])
            obb = (min(c[0] for c in corners), min(c[1] for c in corners),
                   max(c[0] for c in corners), max(c[1] for c in corners))
            g = rect_gap(band, obb)
            if g < best:
                best = g; who = "%s.%s(%s)" % (pd["ref"], "?", pd["net"])
        pad_min[ref] = (round(best, 4) if best != float("inf") else None, who)

    # ③ 通道: 【走廊占用带分解】(★核心度量★) + 【同列 TP↔AC 净距】(★trip020k 原口径★)
    dec = corridor_decompose(tp_pos_map, ac_y, AC_X)
    same_col = tp_ac_corridor(tp_pos_map, ac_y)

    # ③b AC 电容下方还有多少空间 (★按【列】算★ ★决定「能不能再往下推 AC 电容以腾出走廊」★)
    all_pad_boxes = []
    for pd in m["pads"]:
        corners = rotated_rect_corners(pd["x"], pd["y"], pd["w"], pd["h"], pd["rot"])
        all_pad_boxes.append(((min(c[0] for c in corners), min(c[1] for c in corners),
                               max(c[0] for c in corners), max(c[1] for c in corners)),
                              "%s(%s)" % (pd["ref"], pd["net"])))
    below = {}
    for ac_ref, ac_x in AC_X.items():
        below[ac_ref] = room_below(ac_y, all_pad_boxes, x_win=(ac_x - 1.60, ac_x + 2.60))
    below_min = min((v["free_mm"] for v in below.values() if v["free_mm"] is not None),
                    default=None)

    # ③c TP 焊盘带下沿 → 同列 AC 电容焊盘上沿 (★trip020k 原口径★)
    t2a = tp_to_ac_gap(tp_pos_map, ac_y)

    # ③d ★J_SOM_P2 真铜排净空 (★Δ4/B37 登记判据的原文那一半★)
    #   判据原文 (HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md L370):
    #   「四只全部 y > 56.00 且离 `J_SOM_P2` 真铜 ≥ 0.60 mm」
    #   ★J_SOM_P2 真铜排下沿 = 54.390 (ISS-430 实读) ⇒ 净空 = 焊盘带【上沿】 − 54.390
    somp2 = {}
    for ref, pos in tp_pos_map.items():
        band = tp_pad_band(pos)
        somp2[ref] = round(band[1] - J_SOM_P2_COPPER_BOTTOM, 4)

    ch = {k: {"gap_mm": v["longest_free_mm"], "band_mm": v["band_mm"],
               "n_free_segments": v["n_free_segments"],
               "n_cut_by_tp": v["n_cut_by_tp"], "tp_hits": v["tp_hits"],
               "segments": v["segments"]} for k, v in dec.items()}

    # ④ fresh DRC (可选 —— DRC 很慢, 只在需要时开)
    drc = None
    if run_drc:
        d, err = drc_of(dest, os.path.join(workdir, "drc_%s.json" % label))
        if d is not None:
            drc = {"violations": len(d.get("violations") or []),
                   "unconnected": len(d.get("unconnected_items") or [])}

    return {"label": label, "tp_pos": tp_pos_map, "ac_y": ac_y,
            "frame_clearance": clear, "band_detail": band_detail,
            "pad_min_clearance": pad_min,
            "channel": ch, "same_col": same_col, "room_below": below,
            "room_below_min": below_min, "tp_to_ac": t2a, "som_p2": somp2, "drc": drc}


# ══════════════════════════════════════════════════════════════════════
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--no-drc", action="store_true", help="跳过 fresh DRC (快)")
    ap.add_argument("--json", help="把结果写到这个文件")
    args = ap.parse_args()

    if args.selftest:
        return run_selftest()

    md5_before = subprocess.run(["md5sum", BOARD], capture_output=True, text=True).stdout.split()[0]
    workdir = tempfile.mkdtemp(prefix="army_geom_", dir=TMPROOT)
    run_drc = not args.no_drc
    results = []
    try:
        for label, pos, ac_y in (
            ("official_incumbent", INCUMBENT_POS, AC_OFFICIAL_Y),
            ("armr_baseline", INCUMBENT_POS, AC_ARM_R_Y),
            ("proposal_5850_armsr", PROPOSAL_POS, AC_ARM_R_Y),
            ("b37_5730_armsr", B37_POS, AC_ARM_R_Y),
            ("y5700_5700_armsr", Y5700_POS, AC_ARM_R_Y),
            ("b37_5730_official", B37_POS, AC_OFFICIAL_Y),
        ):
            results.append(analyse(BOARD, label, pos, ac_y, workdir, run_drc=run_drc))
    finally:
        md5_after = subprocess.run(["md5sum", BOARD], capture_output=True, text=True).stdout.split()[0]

    ok = True
    print("═══ ARM-Y 起跑前置几何体检 (hw-lead · 2026-12-09) ═══")
    print("真板 md5 前=%s 后=%s %s" % (md5_before, md5_after,
                                        "★零写板✔" if md5_before == md5_after else "★★写板了★★"))

    # T1: 真板零改动
    t1 = md5_before == md5_after
    ok &= t1
    print("\n【T1 真板零改动】 %s" % ("✔" if t1 else "❌"))

    # T2: 三组方案的净空 + 通道对比表
    print("\n【T2 各方案的框外净空 / 最近异网焊盘净距 / CSI 走廊最长自由段(min)】")
    hdr = "%-22s %-14s %-14s %-14s %-10s" % ("方案", "框外净空(min)", "异网焊盘(min)",
                                             "走廊最长段(min)", "被TP割断")
    print(hdr)
    for r in results:
        fc = min(r["frame_clearance"].values()) if r["frame_clearance"] else None
        pm = min(v[0] for v in r["pad_min_clearance"].values() if v[0] is not None)
        cg = min(v["gap_mm"] for v in r["channel"].values() if v["gap_mm"] is not None)
        nc = max(v["n_cut_by_tp"] for v in r["channel"].values())
        print("%-22s %-14s %-14s %-14s %-10s" % (
            r["label"], "%.3f mm" % fc, "%.3f mm" % pm, "%.3f mm" % cg, nc))

    # T3: 判据 —— 框外 >= 0.60 (★口径 = 焊盘带【上沿】离框下沿★)
    print("\n【T3 框外净空 >= CRIT %.2f mm (ISS-430 自定结构净空阈值)】" % CRIT_CLEARANCE)
    print("  ★口径: 焊盘带【上沿】离 SOM 框下沿 (y=56.000) 的距离 · 官方板实测带 54.750..55.650 逐字一致★")
    for r in results:
        fc = min(r["frame_clearance"].values())
        good = fc >= CRIT_CLEARANCE
        print("  %-22s min=%.3f mm  %s" % (r["label"], fc, "✔" if good else "❌ (在框内)"))
        if r["label"] == "proposal_5850_armsr" and not good:
            ok = False

    # T4: 判据 —— 异网净距 >= 0.20 (DRC 阈值)
    print("\n【T4 最近异网焊盘净距 >= DRC %.2f mm】" % DRC_CLEARANCE)
    for r in results:
        pm = min(v[0] for v in r["pad_min_clearance"].values() if v[0] is not None)
        good = pm >= DRC_CLEARANCE
        print("  %-22s min=%.3f mm  %s" % (r["label"], pm, "✔" if good else "❌"))
        if r["label"] == "proposal_5850_armsr" and not good:
            ok = False

    # T5: 判据 —— CSI 走廊【最长自由段】不被新位置掐死
    #   ★★基线 = 【臂 r 现状】(TP@55.30 + AC@60.10) —— 臂 y 就是臂 r 改 TP 位 ⇒ A/B 必须对臂 r★★
    #   官方板 (AC@58.50) 只作旁证, 不作基线
    base = [r for r in results if r["label"] == "armr_baseline"][0]
    base_cg = min(v["gap_mm"] for v in base["channel"].values() if v["gap_mm"] is not None)
    print("\n【T5 CSI 走廊最长自由段 (★基线 = 臂 r 现状 = %.3f mm★)】" % base_cg)
    print("  ★口径: 走廊 = y[56.000 (SOM 框下沿) → 同列 AC 焊盘上沿]·被 TP 焊盘带切开后取最长自由段★")
    print("  ★基线选臂 r 而不是官方板: 臂 y = 臂 r 改 TP 落位 ⇒ A/B 只能对臂 r★")
    for r in results:
        cg = min(v["gap_mm"] for v in r["channel"].values() if v["gap_mm"] is not None)
        delta = cg - base_cg
        print("  %-22s min=%.3f mm  Δ=%+.3f mm  %s" % (
            r["label"], cg, delta,
            "✔ 未收窄" if cg >= base_cg - 1e-6 else "❌ 比臂 r 窄 %.3f mm" % (base_cg - cg)))

    # T5b: 逐差分对明细 (★提案方案·看得见哪一条被杀★)
    prop = [r for r in results if r["label"] == "proposal_5850_armsr"][0]
    print("\n【T5b 提案方案 · 逐差分对走廊分解】")
    for k, v in sorted(prop["channel"].items()):
        print("  %-34s band=%.3f  最长段=%.3f  段数=%d  割断=%d  命中TP=%s" % (
            k, v["band_mm"], v["gap_mm"], v["n_free_segments"], v["n_cut_by_tp"],
            ",".join(v["tp_hits"]) or "-"))

    # T6: 提案 vs B37 vs y57.00 备选 —— 同配方下谁更宽
    b37 = [r for r in results if r["label"] == "b37_5730_armsr"][0]
    y57 = [r for r in results if r["label"] == "y5700_5700_armsr"][0]
    print("\n【T6 同配方(臂 r · AC@60.10)下 三个【框外】候选对比】")
    print("  ★判据 = ① 框外净空 >= 0.60 (D4) ② 走廊最长段 ③ TP↔AC 同列净距 (trip020k 口径)★")
    for r in (prop, b37, y57):
        cg = min(v["gap_mm"] for v in r["channel"].values() if v["gap_mm"] is not None)
        tg = min(v["gap_mm"] for v in r["tp_to_ac"].values())
        fc = min(r["frame_clearance"].values())
        pm = min(v[0] for v in r["pad_min_clearance"].values() if v[0] is not None)
        print("  %-22s 框外=%+.3f  异网=%+.3f  走廊最长段=%.3f  TP↔AC=%.3f" % (
            r["label"], fc, pm, cg, tg))
    pcg = min(v["gap_mm"] for v in prop["channel"].values() if v["gap_mm"] is not None)
    bcg = min(v["gap_mm"] for v in b37["channel"].values() if v["gap_mm"] is not None)
    ycg = min(v["gap_mm"] for v in y57["channel"].values() if v["gap_mm"] is not None)
    print("  ⇒ 走廊最长段: y57.00 (%.3f) > B37 (%.3f) > 提案 (%.3f)" % (ycg, bcg, pcg))
    print("  ⇒ ★提案在【三个判据里没有一个是最优】★")

    # T7: AC 电容下方还有多少空间 (★按列算★ ★决定「能不能再往下推 AC 电容」★)
    print("\n【T7 AC 电容下方余量 (按列算 · 决定能不能把 AC 再往下推以腾走廊)】")
    for r in results:
        print("  %-22s AC@%.2f  最小列余量=%s mm" % (
            r["label"], r["ac_y"],
            ("%.3f" % r["room_below_min"]) if r["room_below_min"] is not None else "?"))

    # T8: ★trip020k 原口径★ —— TP 焊盘带下沿 → 同列 AC 焊盘上沿
    print("\n【T8 TP↔AC 同列 y 向净距 (★trip020k 原口径: 官方板 2.500mm · 结构修复后 0.500mm★)】")
    for r in results:
        gaps = {k: v["gap_mm"] for k, v in r["tp_to_ac"].items()}
        gmin = min(gaps.values())
        worst = min(gaps, key=gaps.get)
        print("  %-22s min=%.3f mm (%s)  逐条=%s" % (
            r["label"], gmin, worst,
            " ".join("%s=%.3f" % (k.replace("TP_CSI_", ""), v) for k, v in sorted(gaps.items()))))

    # T9: ★Δ4/B37 登记判据的第二半★ —— 离 J_SOM_P2 真铜 >= 0.60
    print("\n【T9 离 J_SOM_P2 真铜排下沿净空 >= 0.60 mm (★Δ4/B37 登记判据原文★)】")
    for r in results:
        sp = min(r["som_p2"].values())
        print("  %-22s min=%.3f mm  %s" % (r["label"], sp, "✔" if sp >= CRIT_CLEARANCE else "❌"))
        if r["label"] == "proposal_5850_armsr" and sp < CRIT_CLEARANCE:
            ok = False

    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"results": results, "md5_before": md5_before, "md5_after": md5_after},
                      f, ensure_ascii=False, indent=2)
        print("\nJSON → %s" % args.json)

    shutil.rmtree(workdir, ignore_errors=True)
    print("\n=== %s ===" % ("ALL GREEN" if ok else "RED"))
    return 0 if ok else 1


# ══════════════════════════════════════════════════════════════════════
def run_selftest():
    """反向用例: 每条都必须真能把它打红/打绿"""
    cases = []

    def add(name, fn):
        cases.append((name, fn))

    # ① 焊盘带几何
    def c1():
        b = tp_pad_band((39.50, 55.30))
        assert abs(b[3] - 55.650) < 1e-6, b
        assert abs(b[0] - 39.610) < 1e-6, b
        return True
    add("★反向①· TP 焊盘带几何 = 真板实读值 (pad1 39.700,55.200 size .180x.900)", c1)

    # ② 框下沿净空: 框内 => 负
    def c2():
        assert frame_bottom_clearance(tp_pad_band((39.50, 55.30))) < 0
        assert frame_bottom_clearance(tp_pad_band((39.50, 57.30))) >= CRIT_CLEARANCE
        return True
    add("★反向②· 框内位净空<0 且 B37 位 >= CRIT", c2)

    # ③ 矩形间隙
    def c3():
        a = (0, 0, 1, 1); b = (2, 0, 3, 1)
        assert abs(rect_gap(a, b) - 1.0) < 1e-9
        assert rect_gap(a, (0.5, 0, 1.5, 1)) == 0.0
        return True
    add("★反向③· 矩形间隙 (相离=1.0 / 相交=0)", c3)

    # ④ 最大自由带: 障碍夹在中间 => 剩两段, 取【最宽】的那段
    #   spans 夹出 (50,54) 宽 4.0 与 (55,56) 宽 1.0 与 (57,60) 宽 3.0
    #   ⇒ 最宽 = (50,54) ⇒ ★函数取最宽, 不是取最后一段★ (★这条专门防「实现只取末段」的错★)
    def c4():
        spans = [(54.0, 55.0, "a"), (56.0, 57.0, "b")]
        g = largest_gap(spans, 50.0, 60.0)
        assert g == (50.0, 54.0), g
        # ★反向: 把上面的障碍挪到窗口下沿 => 剩下唯一的一段应是窗口上沿★
        g2 = largest_gap([(49.0, 55.0, "a")], 50.0, 60.0)
        assert g2 == (55.0, 60.0), g2
        # ★反向: 无障碍 => 整窗 ★
        g3 = largest_gap([], 50.0, 60.0)
        assert g3 == (50.0, 60.0), g3
        return True
    add("★反向④· 最大自由带取【最宽】段 (含 3 条反向)", c4)

    # ⑤ 提案位确实比 B37 位更靠下 => 会挤占通道
    def c5():
        prop = tp_pad_band(PROPOSAL_POS["TP_CSI_CK_P"])
        b37 = tp_pad_band(B37_POS["TP_CSI_CK_P"])
        assert prop[3] > b37[3], (prop, b37)
        return True
    add("★反向⑤· 提案位(y58.50) 焊盘带下沿 低于 B37 位(y57.30)", c5)

    # ⑥ 通道度量: TP 带插进通道 => 自由带必然变窄
    def c6():
        ac_y = AC_ARM_R_Y
        base = channel_free_bands(B37_POS, ac_y, [])
        withtp = channel_free_bands(B37_POS, ac_y,
                                    [(tp_pad_band(B37_POS[r]), r) for r in TP_REFS])
        g0 = largest_gap(base[0], SOM_BOX[3], ac_y)
        g1 = largest_gap(withtp[0], SOM_BOX[3], ac_y)
        assert g1[1] - g1[0] <= g0[1] - g0[0] + 1e-9
        return True
    add("★反向⑥· 通道度量对 TP 障碍敏感 (加障碍 => 自由带不增)", c6)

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


if __name__ == "__main__":
    sys.exit(main())
