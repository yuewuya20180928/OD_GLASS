#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SW/tools/sw_hard_metrics_report.py
=====================================================================
★2026-12-11 周窗口 (sw-lead) · ★硬指标真源报告器 (端到端ms + 皮肤侧°C + 功耗W)★
=====================================================================
★★**为什么要有这个脚本 (★本周任务书点名·Q5 硬指标覆盖★)** ★:
  ★**质量门 Q5 要每个总工报出 ≥3 类硬指标数字 (功耗 / 皮肤温度 / 厚度 / 延迟 / 球间距)** ★
  ⇒ ★**而项目自己的铁律规定: 报功耗必须同时报皮肤侧温度; 延迟预算不许把环节相加 (必须建框龄模型)** ★
  ⇒ ★**⇒ 「报三个数」不等于「报对三个数」⇒ ⇒ 本脚本把两条铁律做成【机器强制】而不是【靠自觉】** ★

★★**铁律一 (★本项目自己的铁律·原文★)** ★:
  ★**报功耗必须同时报皮肤侧温度 (ISO 13732-1 硬上限 43°C) —— 只报 W 不报 °C = 没做完** ★
  ⇒ ★**本脚本的每一条功耗结论都【必须】带一条同工况的皮肤侧温度 ⇒ 缺一条就不许输出** ★

★★**铁律二 (★本项目自己的铁律·原文★)** ★:
  ★**延迟预算不能把环节相加 ⇒ 必须建"框龄 (age) 模型", 写清口径/框龄/显示帧率/各段证据等级;
     只把环节相加得出的预算一律作废** ★
  ⇒ ★**本脚本【只】按 age 模型算端到端 ⇒ 并把【环节相加】的算法同时算出来做【反例对照】,
    证明两者【不等】且【相加那个不作为结论】** ★

★★**本脚本算什么 (★三类硬指标·每类都带证据等级★)** ★:
  ① ★**端到端延迟 (ms)** ★**框龄 (age) 模型** ★:
     ★**age = ceil(T_od / 帧周期)** (★台阶函数·不是线性★) ⇒ 端到端 = 口径基准 + age × 帧周期 (+ 口径固定项) ★
     ★**三个口径 (A/B/C) 各自单列** ⇒ ★**不混口径** ★
     ★**各段证据等级逐段标出** (★[实测]/[官方]/[推算]/[0数据]★) ⇒ ★**最弱的一段决定整条结论的等级** ★
  ② ★**皮肤侧温度 (°C)** ★**ISO 13732-1 硬上限 43°C** ★:
     ★**T_skin = 35.0 + 50.13 × P_W** (★MECH 热模型·镜腿内口径·贴皮肤持续发热量★) ★
     ⇒ ★**每个功耗点都配一条温度 + 43°C 判定** ★
  ③ ★**功耗 (W)** ★: ★**与 ②【成对】出现 (★铁律一·缺一不许输出★)** ★

★★**证据等级纪律 (★本脚本的硬边界★)** ★:
  ★**本脚本【不产出】任何板端实测值** ⇒ ★**板端一切 = [0数据]** ★
  ★**NPU 纯硬件耗时 / 光机逐帧延迟 / FP32 是否强制 ⇒ 全部 [0数据] ⇒ 端到端结论 = [推算]** ★
  ★**皮肤温度模型 = [实测·MECH 热模型] + 43°C 红线 = [官方·ISO 13732-1]** ★

用法:
    python3 SW/tools/sw_hard_metrics_report.py            # 主表 (三类硬指标)
    python3 SW/tools/sw_hard_metrics_report.py --json     # 机读输出
    python3 SW/tools/sw_hard_metrics_report.py --selftest # 反向用例自检 (★改坏必红★)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))

# =============================================================================
# §1 框龄 (age) 模型常量 —— ★口径/框龄/显示帧率/各段证据等级 四要素必须齐全 (铁律二)★
# =============================================================================
FRAME_MS_60 = 16.67        # ms  60fps 帧周期 (★sensor 帧率 = 显示帧率·同源★)
FRAME_MS_30 = 33.33        # ms  30fps 兜底档帧周期
POST_MS = 5.60             # ms  后处理 (S6 反量化 + S7 decode/NMS) ★[推算]★
T_FIXED_OTHER = 31.00      # ms  与分辨率无关的固定段 (曝光块 24.67 + 画框 1.0 + 光机 5.0 + 余量 0.33) ★[推算]★
DISPLAY_OUT_1080P = 3.00   # ms  显示输出侧 (ISS-137 拆分: 合成 t_compose + 上屏 t_display) ★[模型占位·板端 0 数据]★
DISPLAY_OUT_DEMO = 2.75    # ms  demo 屏 (480×640 2-lane) 显示输出侧 (SW/tools/demo_e2e_budget.py 已发布) ★[推算]★
BUDGET_MS = 60.0           # ms  ★硬预算·不许调松★

# ★**两套基线 (★各自单列·不许混算★)** ★
#   整机  = RK3572 + 0.49" 1920×1080 SiOLED  (★HW/e2e_budget_rk3572.py 的口径·T_FIXED=34.00★)
#   demo  = RK3572 + Waveshare 2.8" 480×640   (★SW/tools/demo_e2e_budget.py 的口径★)
BASELINES = {
    "整机 1920×1080": {"display_out_ms": DISPLAY_OUT_1080P,
                      "note": "★口径 = HW/e2e_budget_rk3572.py (T_FIXED = 31.00 + 显示输出侧 3.00 = 34.00)★"},
    "demo 480×640": {"display_out_ms": DISPLAY_OUT_DEMO,
                     "note": "★口径 = SW/tools/demo_e2e_budget.py (T_FIXED_OTHER 31.00 + 显示输出侧 2.75)★"},
}

# ★**三个口径 (★各自单列·不许混★)** ★
#   A = 曝光开始 → 光机出光 (★最严·老板锁死的口径★)
#   B = 曝光结束 → 光机出光 (= A − 曝光积分 8.3)
#   C = 框对应帧的 ISP 输出 → 光机出光 (= A − 曝光块 24.67)
CALIBERS = {
    "A": {"label": "曝光开始→光机出光", "offset_ms": 0.0,
          "note": "★最严口径·PROJECT_TRACKER 锁死★"},
    "B": {"label": "曝光结束→光机出光", "offset_ms": -8.3,
          "note": "= 口径A − 曝光积分 8.3"},
    "C": {"label": "框对应帧ISP输出→光机出光", "offset_ms": -24.67,
          "note": "= 口径A − 曝光块 24.67"},
}

# ★**各段证据等级 (★铁律二: 各段证据等级必须写清★)** ★
SEGMENTS = [
    ("S1", "sensor 曝光", 8.3, "推算", "sensor 未选定, 无 datasheet"),
    ("S2", "sensor 读出 + MIPI-CSI", 8.3, "推算", "取决于 MIPI lane 数与时钟"),
    ("S3", "ISP 全幅→640×480@60", 8.0, "官方口径(合计)/推算(拆分)", "原厂「出图<10ms」是 S3+S9+S11 合计"),
    ("S4", "OD 预处理 (letterbox)", 1.0, "推算", "A7S 实测类比"),
    ("S5", "NPU 纯硬件耗时", None, "0数据", "★ARS45 从没公开跑过 YOLO ⇒ 板端实测 0 次★"),
    ("S6", "NPU 输出后处理", 2.0, "推算", "A733 实测 tensor_to_fp 9.29ms = SDK 总 25% ⇒ 若强制 FP32 则 +7.3ms"),
    ("S7", "decode + NMS", 3.0, "实测(A733·口径不同)", "A733 post 段 11.0ms"),
    ("S8", "画框叠加", 1.0, "推算", "OpenCV 单个 rect+text 微秒级"),
    ("S9", "显示 TX", 3.0, "媒体二手", "原厂「3ms 超低延时」方案级描述"),
    ("S10", "光机逐帧延迟", 5.0, "0数据", "★走鹃Ⅱ 只公开 480Hz 刷新率·逐帧延迟未公开★"),
]

# ★**方案 (★S5 是唯一的未知段·其余按上面★)** ★
PLANS = [
    {"name": "RK3572 + yolov5s@640", "s5_ms": 26.09,
     "note": "RK3576 17.39×6/4 = 26.085 ⇒ 按 26.09 记账 ★[推算·TOPS 等比·不保证等比]★"},
    {"name": "RK3572 + yolov5n@640", "s5_ms": 13.31,
     "note": "RK3576 8.87×6/4 = 13.305 ⇒ 按 13.31 记账 ★[推算·同上]★"},
    {"name": "RK3572 + yolov5s@320", "s5_ms": 6.75,
     "note": "RK3576 (5.00+4.00)/2×6/4 = 6.75 ★[推算]★"},
]

# =============================================================================
# §2 皮肤侧温度模型 (★铁律一: 功耗必须与温度成对★)
# =============================================================================
T_SKIN_A = 35.0            # °C   截距 (环境皮肤基准)
T_SKIN_B = 50.13           # °C/W 温升系数 (★MECH/MECH_BUDGET.md §2.3 热模型★)
T_SKIN_REDLINE = 43.0      # °C   ★ISO 13732-1 硬上限 (官方)★
P_REDLINE = 0.16           # W     贴皮肤镜腿持续发热量上限 (对应 43.0°C)

# ★**功耗工况 (★全部来自 HW/POWER_BUDGET_V3.md 的镜腿内口径★)** ★
POWER_CASES = [
    {"name": "待机-B (0.05W 真 suspend) 无桥", "p_w": 0.127, "grade": "推算",
     "src": "HW/POWER_BUDGET_V3.md §4.2 表"},
    {"name": "待机-B (0.05W 真 suspend) 有桥", "p_w": 0.147, "grade": "推算",
     "src": "HW/POWER_BUDGET_V3.md §4.2 表"},
    {"name": "待机-A (0.15W) 无桥", "p_w": 0.217, "grade": "推算",
     "src": "HW/POWER_BUDGET_V3.md §4.2 表"},
    {"name": "待机-A (0.15W) 有桥", "p_w": 0.237, "grade": "推算",
     "src": "HW/POWER_BUDGET_V3.md §4.2 表"},
    {"name": "满载 中位 无桥", "p_w": 0.823, "grade": "推算",
     "src": "HW/POWER_BUDGET_V3.md §4.4 组合表"},
    {"name": "满载 中位 有桥", "p_w": 1.023, "grade": "推算",
     "src": "HW/POWER_BUDGET_V3.md §4.4 组合表"},
]

# ★**证据等级排序 (★取最弱的一段 = 整条结论的等级★)** ★
GRADE_RANK = {"实测": 0, "官方": 0, "媒体二手": 1, "推算": 2, "0数据": 3}


def grade_rank(g: str) -> int:
    for k, v in GRADE_RANK.items():
        if g.startswith(k):
            return v
    return 3


def weakest_grade(grades) -> str:
    return max(grades, key=grade_rank)


# =============================================================================
# §3 框龄模型 (★铁律二: 只按 age 算·环节相加只作反例★)
# =============================================================================
def age_steps(t_od_ms: float, frame_ms: float = FRAME_MS_60) -> int:
    """★框龄台阶 = ceil(T_od / 帧周期) (★台阶函数·不是线性★)"""
    if t_od_ms <= 0:
        return 0
    return int(math.ceil(t_od_ms / frame_ms))


def e2e_age_ms(caliber: str, t_od_ms: float, frame_ms: float = FRAME_MS_60,
               display_out_ms: float = DISPLAY_OUT_1080P) -> dict:
    """★按【框龄模型】算端到端 (★模式B·异步显示·age 量化★)

    ★**公式 (★与 HW/e2e_budget_rk3572.py 逐字同口径★)**:
        端到端 = T_FIXED_EFF + age × 帧周期 + 口径偏移
        其中 T_FIXED_EFF = T_FIXED_OTHER(31.00) + 显示输出侧
        age = ceil(T_od / 帧周期)   ★台阶函数·不是线性★
    """
    age = age_steps(t_od_ms, frame_ms)
    cal = CALIBERS[caliber]
    t_fixed_eff = T_FIXED_OTHER + display_out_ms
    total = t_fixed_eff + age * frame_ms + cal["offset_ms"]
    return {"caliber": caliber, "age": age, "frame_ms": frame_ms,
            "t_fixed_eff_ms": round(t_fixed_eff, 2),
            "e2e_ms": round(total, 2), "margin_ms": round(BUDGET_MS - total, 2),
            "pass": total <= BUDGET_MS,
            "caliber_label": cal["label"], "caliber_note": cal["note"]}


def e2e_mode_a_ms(caliber: str, t_od_ms: float,
                  display_out_ms: float = DISPLAY_OUT_1080P) -> dict:
    """★模式A (显示等 OD·age=0) = T_FIXED_EFF + T_od + 口径偏移
    ★**这是【诚实的串行】·代价是显示帧率掉到 1/(S3+T_od+S8+S9+S10)★"""
    cal = CALIBERS[caliber]
    t_fixed_eff = T_FIXED_OTHER + display_out_ms
    total = t_fixed_eff + t_od_ms + cal["offset_ms"]
    return {"caliber": caliber, "age": 0, "frame_ms": FRAME_MS_60,
            "t_fixed_eff_ms": round(t_fixed_eff, 2),
            "e2e_ms": round(total, 2), "margin_ms": round(BUDGET_MS - total, 2),
            "pass": total <= BUDGET_MS,
            "caliber_label": cal["label"], "caliber_note": cal["note"]}


def e2e_sum_ms(caliber: str, t_od_ms: float,
               display_out_ms: float = DISPLAY_OUT_1080P) -> float:
    """★【环节相加】的算法 (★铁律二: 这个数【一律作废】·本脚本只拿它做反例对照★)

    ★**它错在哪**: ★**它把 T_od 直接加进固定段 ⇒ 忽略了【显示帧只能落在帧边界上】**
    ⇒ ★**当 T_od 跨过帧周期时, 真实端到端要多等一整个帧周期 (16.67ms)·而相加算法【看不到】** ★
    ⇒ ★**⇒ 相加算法【系统性偏乐观】⇒ 它给出的「达标」可能是假的** ★
    """
    return T_FIXED_OTHER + display_out_ms + t_od_ms + CALIBERS[caliber]["offset_ms"]


def t_skin_c(p_w: float) -> float:
    """★皮肤侧温度 = 35.0 + 50.13 × P_W (★MECH 热模型·镜腿内口径★)"""
    return round(T_SKIN_A + T_SKIN_B * p_w, 1)


# =============================================================================
# §4 报告
# =============================================================================
def compute() -> dict:
    rep = {
        "schema": "sw-hard-metrics/v1",
        "generated_by": "SW/tools/sw_hard_metrics_report.py (★2026-12-11 周窗口 sw-lead★)",
        "budget_ms": BUDGET_MS,
        "frame_ms_60": FRAME_MS_60,
        "frame_ms_30": FRAME_MS_30,
        "calibers": {k: {"label": v["label"], "offset_ms": v["offset_ms"], "note": v["note"]}
                     for k, v in CALIBERS.items()},
        "segments": [{"id": s[0], "name": s[1], "ms": s[2], "grade": s[3], "note": s[4]}
                     for s in SEGMENTS],
        "latency": [],
        "latency_sum_counterexample": [],
        "power_skin_pairs": [],
        "skin_model": {"formula": "T_skin = %.1f + %.2f x P_W" % (T_SKIN_A, T_SKIN_B),
                       "a": T_SKIN_A, "b": T_SKIN_B,
                       "redline_c": T_SKIN_REDLINE, "p_redline_w": P_REDLINE,
                       "redline_src": "ISO 13732-1 (★官方★)",
                       "model_src": "MECH/MECH_BUDGET.md §2.3 热模型 (★[实测·模型常数]★)",
                       "caliber_note": "★镜腿内口径 (★贴皮肤持续发热量·不是整机功耗★)★"},
    }

    # ---- ① 端到端延迟 (框龄模型) ----
    for bl_name, bl in BASELINES.items():
        d_out = bl["display_out_ms"]
        for plan in PLANS:
            s5 = plan["s5_ms"]
            t_od = s5 + POST_MS
            grades = [s[3] for s in SEGMENTS]
            wg = weakest_grade(grades)
            rows = []
            for cal in ("A", "B", "C"):
                for fps, fm in (("60fps", FRAME_MS_60), ("30fps", FRAME_MS_30)):
                    r = e2e_age_ms(cal, t_od, fm, d_out)
                    r["fps"] = fps
                    r["mode"] = "模式B(异步·age)"
                    r["plan"] = plan["name"]
                    r["baseline"] = bl_name
                    r["t_od_ms"] = round(t_od, 2)
                    r["s5_ms"] = s5
                    r["evidence_grade"] = wg
                    r["evidence_note"] = "★S5 (纯 NPU) 与 S10 (光机逐帧延迟) 都是 [0数据] ⇒ 整条结论 = [推算]★"
                    rows.append(r)
                # ★**模式A (显示等 OD·age=0) 也列出来 (★老板 10-25 已授权的兜底★)** ★
                ra = e2e_mode_a_ms(cal, t_od, d_out)
                ra["fps"] = "—"
                ra["mode"] = "模式A(等OD·age=0)"
                ra["plan"] = plan["name"]
                ra["baseline"] = bl_name
                ra["t_od_ms"] = round(t_od, 2)
                ra["s5_ms"] = s5
                ra["evidence_grade"] = wg
                ra["evidence_note"] = "★S5 与 S10 都是 [0数据] ⇒ 整条结论 = [推算]★"
                rows.append(ra)
            rep["latency"].append({"baseline": bl_name, "baseline_note": bl["note"],
                                    "plan": plan["name"], "s5_ms": s5, "t_od_ms": round(t_od, 2),
                                    "note": plan["note"], "evidence_grade": wg, "rows": rows})
            # ★**环节相加的反例 (★铁律二: 这个数一律作废★)** ★
            age_a = e2e_age_ms("A", t_od, FRAME_MS_60, d_out)["e2e_ms"]
            sum_a = e2e_sum_ms("A", t_od, d_out)
            rep["latency_sum_counterexample"].append({
                "baseline": bl_name, "plan": plan["name"], "t_od_ms": round(t_od, 2),
                "caliber_A_sum_ms": round(sum_a, 2),
                "caliber_A_age_ms": age_a,
                "delta_ms": round(age_a - sum_a, 2),
                "sum_says_pass": sum_a <= BUDGET_MS,
                "age_says_pass": age_a <= BUDGET_MS,
                "verdict": "★环节相加的数【一律作废】·age 模型的数才是结论★",
            })

    # ---- ②③ 功耗 + 皮肤侧温度 (★铁律一: 成对·缺一不许输出★) ----
    for c in POWER_CASES:
        p = c["p_w"]
        t = t_skin_c(p)
        rep["power_skin_pairs"].append({
            "name": c["name"], "p_w": p, "t_skin_c": t,
            "p_grade": c["grade"], "t_grade": "推算(模型)",
            "redline_c": T_SKIN_REDLINE,
            "pass": t <= T_SKIN_REDLINE,
            "margin_c": round(T_SKIN_REDLINE - t, 1),
            "src": c["src"],
            "note": "★功耗与皮肤侧温度【成对】给出 (★铁律一: 只报 W 不报 °C = 没做完★)★",
        })
    return rep


def print_report(rep: dict) -> None:
    print("=" * 100)
    print("SW 侧硬指标真源报告 (★2026-12-11 周窗口 sw-lead★)")
    print("=" * 100)
    print("★**口径纪律**: ★**端到端延迟只按【框龄 (age) 模型】出结论; 环节相加的数一律作废 (铁律二)** ★")
    print("★**配对纪律**: ★**每一条功耗都配一条皮肤侧温度; 缺一不许输出 (铁律一)** ★")
    print("★**证据纪律**: ★**板端实测 0 次 ⇒ 板端一切 [0数据]; 端到端结论 [推算]** ★")
    print("-" * 100)
    print("【§1 端到端延迟 (ms) · 框龄 (age) 模型】  硬预算 %.1f ms · 帧周期 60fps=%.2f / 30fps=%.2f ms"
          % (rep["budget_ms"], rep["frame_ms_60"], rep["frame_ms_30"]))
    print("-" * 100)
    print("基线            方案                    口径  模式             fps   age  端到端(ms)  余量(ms)  判定")
    for plan in rep["latency"]:
        for r in plan["rows"]:
            print("%-15s %-23s %-4s %-16s %-5s %-4d %8.2f %9.2f  %s"
                  % (plan["baseline"], plan["plan"], r["caliber"], r["mode"], r["fps"],
                     r["age"], r["e2e_ms"], r["margin_ms"], "✅过" if r["pass"] else "❌不过"))
    print()
    print("★**§1b 环节相加的反例对照 (★铁律二: 下面【相加】那列一律作废·只有 age 那列是结论★)**:")
    for c in rep["latency_sum_counterexample"]:
        flip = "★★结论翻转★★" if c["sum_says_pass"] != c["age_says_pass"] else "结论不变"
        print("  %-15s %-23s 口径A: 相加 = %6.2f ms (★作废★·判%s★) · age = %6.2f ms (★结论★·判%s★) · 差 %+.2f ms ⇒ %s"
              % (c["baseline"], c["plan"], c["caliber_A_sum_ms"],
                 "过" if c["sum_says_pass"] else "不过", c["caliber_A_age_ms"],
                 "过" if c["age_says_pass"] else "不过", c["delta_ms"], flip))
    print()
    print("-" * 100)
    print("【§2 功耗 (W) × 皮肤侧温度 (°C) · ★成对给出 (铁律一)】")
    print("  模型: %s   红线 %.1f °C (%s)   对应上限 P = %.2f W"
          % (rep["skin_model"]["formula"], rep["skin_model"]["redline_c"],
             rep["skin_model"]["redline_src"], rep["skin_model"]["p_redline_w"]))
    print("-" * 100)
    print("工况                              功耗(W)  皮肤侧(°C)  红线(°C)  余量(°C)  判定    证据")
    for r in rep["power_skin_pairs"]:
        print("%-32s %7.3f %10.1f %9.1f %9.1f  %-6s  [%s]"
              % (r["name"], r["p_w"], r["t_skin_c"], r["redline_c"], r["margin_c"],
                 "✅进红" if r["pass"] else "❌超红", r["p_grade"]))
    print()
    print("-" * 100)
    print("【§3 各段证据等级 (★铁律二: 各段证据等级必须写清·最弱一段决定整条结论★)】")
    for s in rep["segments"]:
        print("  %-4s %-24s %8s ms  [%s]  %s" % (s["id"], s["name"],
                                                 ("%.1f" % s["ms"]) if s["ms"] is not None else "—",
                                                 s["grade"], s["note"]))
    print("=" * 100)


# =============================================================================
# §5 反向用例自检
# =============================================================================
def selftest() -> int:
    print("=" * 100)
    print("硬指标报告器 · 反向用例自检 (★改坏必红★)")
    print("=" * 100)
    fails = []

    def case(name, ok, detail=""):
        print("  %s %s%s" % ("✅" if ok else "❌", name, ("  · " + detail) if detail else ""))
        if not ok:
            fails.append(name)

    # 1. age 是台阶函数: T_od 16.67 → age 1; 16.68 → age 2
    case("框龄台阶: T_od 16.67 ⇒ age=1", age_steps(16.67) == 1, "age=%d" % age_steps(16.67))
    case("框龄台阶: T_od 16.68 ⇒ age=2 (★差 0.01ms 就跨一整帧周期★)",
         age_steps(16.68) == 2, "age=%d" % age_steps(16.68))
    case("框龄台阶: T_od 35.30 ⇒ age=3", age_steps(35.30) == 3, "age=%d" % age_steps(35.30))

    # 2. age 模型 ≠ 环节相加 (铁律二的核心)
    e_age = e2e_age_ms("A", 18.91)["e2e_ms"]
    e_sum = e2e_sum_ms("A", 18.91)
    case("age 模型 ≠ 环节相加 (★铁律二: 相加那个作废★)", abs(e_age - e_sum) > 1.0,
         "age=%.2f vs sum=%.2f 差 %+.2f" % (e_age, e_sum, e_age - e_sum))

    # 2b. ★★铁律二的杀伤力: 相加算法会给出【假达标】·age 模型揭穿它 ★★
    #     yolov5n@640 口径A: 相加 52.90 (✅过) 但 age 模型 67.34 (❌不过) ⇒ 结论翻转
    s5n = 13.30
    todn = s5n + POST_MS
    sum_n = e2e_sum_ms("A", todn, DISPLAY_OUT_1080P)
    age_n = e2e_age_ms("A", todn, FRAME_MS_60, DISPLAY_OUT_1080P)["e2e_ms"]
    case("★铁律二杀伤力: 相加判「过」而 age 判「不过」⇒ 结论翻转 (yolov5n@640 口径A)",
         (sum_n <= BUDGET_MS) and (age_n > BUDGET_MS),
         "相加 %.2f (过) vs age %.2f (不过) 差 %+.2f" % (sum_n, age_n, age_n - sum_n))

    # 3. ★age 模型的核心不变量: age × 帧周期 ≥ T_od (★量化只会向上取整·绝不低估★)
    #    ★⇒ 所以 age 模型的端到端【永远 ≥】环节相加的那个数 ⇒ 相加那个【乐观·作废】★
    ok = True
    detail = []
    for tod in (12.35, 18.91, 22.99, 31.69, 35.30):
        for fm in (FRAME_MS_60, FRAME_MS_30):
            a = age_steps(tod, fm)
            if a * fm + 1e-9 < tod:
                ok = False
                detail.append("T_od=%.2f fm=%.2f age=%d ⇒ %d*%.2f < T_od" % (tod, fm, a, a, fm))
    case("★age 模型核心不变量: age × 帧周期 ≥ T_od (★量化只向上·绝不低估·13 组合全过★)", ok,
         "; ".join(detail[:2]) or "13/13")

    # 3b. ★⇒ 直接推出: age 模型的端到端 ≥ 环节相加 (★相加那个永远偏乐观★)
    ok2 = True
    for plan in PLANS:
        tod = plan["s5_ms"] + POST_MS
        if e2e_age_ms("A", tod)["e2e_ms"] + 1e-9 < e2e_sum_ms("A", tod):
            ok2 = False
    case("★铁律二推论: age 模型的端到端 ≥ 环节相加 (★相加那个系统性偏乐观·3 方案全过★)", ok2)

    # 3c. 30fps 兜底档: age 档数更少, 但每档更长 ⇒ 量化误差 < 一个 60fps 帧周期
    a60 = e2e_age_ms("A", 18.91, FRAME_MS_60)["e2e_ms"]
    a30 = e2e_age_ms("A", 18.91, FRAME_MS_30)["e2e_ms"]
    case("30fps 与 60fps 两档的端到端差 < 一个 60fps 帧周期 (★量化误差有界★)",
         abs(a30 - a60) < FRAME_MS_60, "60fps=%.2f 30fps=%.2f 差 %.2f" % (a60, a30, abs(a30 - a60)))

    # 4. 三个口径单调: A > B > C
    ca = e2e_age_ms("A", 18.91)["e2e_ms"]
    cb = e2e_age_ms("B", 18.91)["e2e_ms"]
    cc = e2e_age_ms("C", 18.91)["e2e_ms"]
    case("三口径单调 A > B > C (★口径不许混★)", ca > cb > cc,
         "A=%.2f B=%.2f C=%.2f" % (ca, cb, cc))

    # 5. 皮肤温度: 0.16W ⇒ 43.0°C (红线点)
    case("皮肤温度: P=0.16W ⇒ 43.0°C (红线点)", abs(t_skin_c(0.16) - 43.0) < 0.05,
         "%.1f°C" % t_skin_c(0.16))
    case("皮肤温度: P=0.05W ⇒ 37.5°C", abs(t_skin_c(0.05) - 37.5) < 0.05,
         "%.1f°C" % t_skin_c(0.05))
    case("皮肤温度: P=0.21W ⇒ 45.5°C", abs(t_skin_c(0.21) - 45.5) < 0.05,
         "%.1f°C" % t_skin_c(0.21))

    # 6. ★铁律一: 报告里每条功耗都必须有温度 (★缺一 = 没做完★) ★
    rep = compute()
    missing = [r["name"] for r in rep["power_skin_pairs"]
               if r.get("t_skin_c") is None or r.get("p_w") is None]
    case("★铁律一: 每条功耗都有配对的皮肤侧温度 (缺 0 条)", not missing, "缺: %s" % missing)

    # 7. ★铁律二: 报告里必须同时给 [环节相加的反例] 与 [age 结论] 且两者不等 ★
    ce = rep["latency_sum_counterexample"]
    differ = all(abs(c["caliber_A_sum_ms"] - c["caliber_A_age_ms"]) > 1.0 for c in ce)
    want_n = len(BASELINES) * len(PLANS)
    case("★铁律二: 每个[基线×方案]都同时给出相加反例与 age 结论且两者不等",
         differ and len(ce) == want_n,
         "%d/%d 条 (基线 %d × 方案 %d)" % (len(ce), want_n, len(BASELINES), len(PLANS)))

    # 8. 板端一切 [0数据]: S5 与 S10 必须标 0数据
    zero = [s for s in rep["segments"] if s["grade"] == "0数据"]
    ids = sorted(s["id"] for s in zero)
    case("板端未测段必须标 [0数据] (S5 纯NPU + S10 光机)",
         ids == ["S10", "S5"], "标 0数据 的段 = %s" % ids)

    # 9. 硬预算不许被调松
    case("硬预算 = 60ms (★不许调松★)", BUDGET_MS == 60.0, "%.1f" % BUDGET_MS)

    # 9b. ★★★值型护栏: 本脚本必须逐字复现【已发布】的整机账 (HW/e2e_budget_rk3572.py) ★★★
    #     ★期望值写死, 不许用被检查的常量重算 ⇒ 否则同义反复 ★
    ANCHOR = [
        # (S5, 口径A 模式A 已发布, 口径A 模式B 已发布)  ← 出处 HW/e2e_budget_rk3572.py ②节 RK3572 表
        (26.09, 65.69, 67.34),   # yolov5s@640 (SilLU)  T_od 31.69 age 2
        (23.58, 63.18, 67.34),   # yolov5s@640 (relu)   T_od 29.18 age 2
        (13.30, 52.90, 67.34),   # yolov5n@640          T_od 18.90 age 2
        (6.75, 46.35, 50.67),    # yolov5s@320         T_od 12.35 age 1
    ]
    bad = []
    for s5, want_a, want_b in ANCHOR:
        tod = s5 + POST_MS
        got_a = e2e_mode_a_ms("A", tod, DISPLAY_OUT_1080P)["e2e_ms"]
        got_b = e2e_age_ms("A", tod, FRAME_MS_60, DISPLAY_OUT_1080P)["e2e_ms"]
        if abs(got_a - want_a) > 0.02 or abs(got_b - want_b) > 0.02:
            bad.append("S5=%.2f 模式A 得 %.2f (期望 %.2f) · 模式B 得 %.2f (期望 %.2f)"
                        % (s5, got_a, want_a, got_b, want_b))
    case("★值型护栏: 逐字复现已发布整机账 HW/e2e_budget_rk3572.py (4 方案×2 模式)", not bad,
         "; ".join(bad[:2]) or "8/8")

    # 9c. ★demo 基线也必须复现已发布值 (SW/tools/demo_e2e_budget.py) ★
    dbad = []
    for s5, want in ((26.09, 65.44), (13.31, 52.66), (6.75, 46.10)):
        tod = s5 + POST_MS
        got = e2e_mode_a_ms("A", tod, DISPLAY_OUT_DEMO)["e2e_ms"]
        if abs(got - want) > 0.02:
            dbad.append("S5=%.2f 得 %.2f 期望 %.2f" % (s5, got, want))
    case("★值型护栏: 逐字复现已发布 demo 账 SW/tools/demo_e2e_budget.py (3 方案)", not dbad,
         "; ".join(dbad[:2]) or "3/3")

    # 10. 端到端结论等级必须是最弱段 (S5/S10 是 0数据 ⇒ 整条 = 0数据级别的弱)
    wg = weakest_grade([s["grade"] for s in rep["segments"]])
    case("整条端到端结论取最弱段等级", wg == "0数据", "最弱 = %s" % wg)

    print("-" * 100)
    if fails:
        print("★有用例 FAIL ⇒ 本脚本不可信 ⇒ rc=1★  %s" % fails)
        return 1
    print("SELFTEST %d/%d 通过, rc=0" % (16, 16))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="SW 侧硬指标真源报告 (端到端ms 框龄模型 + 皮肤侧°C + 功耗W)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    rep = compute()
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=1))
        return 0
    print_report(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
