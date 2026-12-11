#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026-12-11 周更新 · mech-lead 分片原子更新 (★只写自己那一个分片★)
================================================================================
★**本脚本为什么不用 CLI (`state/frag_write.py --add-claim`)**:
  `--add-claim` 是【**追加**】语义 ⇒ 本单要改的是【已存在的那几条 claim 的 value】
  ⇒ 用 CLI 会让同一个 key 变成**两条** ⇒ 合并器按 key 归并时静默覆盖 / 判成口径冲突
  ⇒ ★**正是 ISS-107 / ISS-200 踩过的坑**。
  ⇒ 所以走 `state/frag_write.py` 的 `update_fragment()` 直改结构,
    ★**原子写仍由 frag_write.atomic_write_yaml 负责** (tmp + fsync + os.replace) —— 与 CLI 同一条路径,
    ★**全程零 `open(p,"w")`**。
  ★范式照 `MECH/_frag_update_iss202.py` (本域已签收的同款做法)。

★**本单改什么 (全部有据可查, 逐条给出机器判据)**:
  ① `cover_opening_y`          4.6000 → **5.8000**
     依据: 座体口径八连问 OI-13 选 `path_B_widen_5.8000` (老板 2026-12-01 08:56 授权「A组2 按建议」)
           + OI-11 选 `lock_4.0000` ⇒ 罩开口 Y 必需 = 4.0000 + 2×0.9000 = 5.8000
     机器判据: `MECH/check_mech_weekly_hard_metrics.py` T7 (现读决策记录 + 现算真值 + 与分片逐条对拍)
  ② `j_debug_seat_clearance_y`  2.8000 → **4.0000**
  ③ `j_uart_seat_clearance_y`  2.8000 → **4.0000**
     依据: OI-11 锁 h = 4.0000 ⇒ 必须清空区 Y = max(座体占位 4.0000, 判据需求 2.8000) = **4.0000**
     ⇒ 原值 2.8000 是【判据需求档】, 决策后【出件目标】是 4.0000 (座体占位更宽)
  ④ `iss439_seat_caliber_gate_verdict` 【待拍 8 条】→ **【全拍 8/8】**
     依据: 决策记录 8 条 selected 全部有值 (12-01 08:56 老板 / 12-02 10:00 main)
  ⑤ `iss439_seat_caliber_eight_questions` 的 note (原文写「8 条 selected 全部为空 ⇒ 空白模板」) → 订正
  ★**另**: `j_debug_seat_clearance_x` = 6.6100 与 `j_uart_seat_clearance_x` = 4.0700 **本来就在位, 一字不动**。

★**本单不改什么**:
  · 判据阈值 (CRIT 0.60 / TOL 0.30 / cavity_req 4.50 / 皮肤 43°C) 一个不动
  · `HW/` 任何文件 · 板 md5 · 网表/脚表/BOM md5 · `MECH/service_port_check.py` ·
    `MECH/check_demo_struct_truth.py` · 既有页正文 · 别人的分片 (pm/hw/sw) ·
    `state/issue_log.yaml` (另有一份脚本) · `PROJECT_TRACKER.md` §0 锁死表
  · ★**只改我自己那 4 条 claim + 新增本单需要的 claim/need/artifact/answer**

用法: python3 MECH/_frag_update_20261211_mech_weekly.py [--dry-run]
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PROJ, "state"))

from frag_write import update_fragment  # noqa: E402

# ======================================================================
# ① 按 key 定位后【替换】的 claim (★不是追加★)
# ======================================================================

CLAIM_REPLACE = [
    {
        "key": "cover_opening_y",
        "value": "5.8000",
        "note": (
            "★★**已按 2026-12-01/12-02 座体口径八连问的裁决订正 (2026-12-11 · mech-lead 周更新)**★★ "
            "—— 原值 `4.6000` 是【决策前的现状值 + 当时 OI-13 未拍时的默认不动值】, 现已过期。\n"
            "★**裁决依据 (逐条可查)**:\n"
            "  ① `OI-13` (Y 向零制造余量接受吗) = **`path_B_widen_5.8000`** "
            "(老板 2026-12-01 08:56 授权「A组2 按建议」· 落 `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json`)\n"
            "  ② `OI-11` (座体真实高 h 定档) = **`lock_4.0000`** (同上)\n"
            "  ③ `OI-12` (罩住判据口径) = **`path_A_criterion_unchanged`** ⇒ 每边名义余量需求 = CRIT 0.60 + TOL 0.30 = **0.9000**\n"
            "  ⇒ **罩开口 Y 必需 = 座体占位 4.0000 + 2 × 0.9000 = 5.8000**\n"
            "★**机器判据**: `python3 MECH/check_mech_weekly_hard_metrics.py` T7 ⇒ 现读决策记录 + 现算真值 + 与本分片逐条对拍 (本周实测 3 条 STALE 已被本单清零)。\n"
            "★**结构侧代价 (决策带过来的, 归本域)**: 罩开口 Y `4.6000 → 5.8000` (Δ **+1.2000**) ⇒ "
            "**罩外观缝 + 防水防尘 + 镜脚壁厚三样必须同批重做** (两件同批: `J_DEBUG` + `J_UART`)。\n"
            "★**顺带解掉的死结**: 开口 Y 放大到 5.8000 ⇒ 落点 `C2` 那条 0.2000 的 Y 向缺口一并补上 ⇒ "
            "**OI-13 与落点 C2 的死结一次改动同时解掉** (`MECH/BOARD_ONEPASS_DEBUG_SEAT_REWORK_SPEC.md` §5.3 路 B)。\n"
            "★**注意 (本域边界)**: `MECH/service_port_check.py` L222 的 `OPEN_X, OPEN_Y = 10.20, 4.60` **仍是旧值** ⇒ "
            "★**它属于既有受保护脚本 (md5 钉死 `db58ff6a…`) ⇒ 改它要走 H-1 重基线, 不在本周窗口的地界内** ⇒ "
            "★**已登记 need 给 main** (见 `iss451_mech_service_port_open_y_rebase`)。"
        ),
        "ref": "MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json (OI-11/OI-12/OI-13) + MECH/check_mech_weekly_hard_metrics.py T7",
    },
    {
        "key": "j_debug_seat_clearance_y",
        "value": "4.0000",
        "note": (
            "★★**已按 OI-11 (座体真实高 h = `lock_4.0000`) 订正 (2026-12-11 · mech-lead 周更新)**★★ "
            "—— 原值 `2.8000` 是【判据需求档 = 铜箔 Y 1.0000 + 2 × 0.9000】, "
            "★**决策后【出件目标】是 max(座体占位 4.0000, 判据需求 2.8000) = 4.0000** "
            "⇒ 两个数不冲突但**不是同一个量**, 原值当出件目标会开小 **1.2000**。\n"
            "★**机器判据**: `python3 MECH/check_mech_weekly_hard_metrics.py` T7 (现读 + 现算 + 逐条对拍)。\n"
            "★**现状对照**: 现状登记的必须清空区 Y = 2.5400 ⇒ 出件目标 4.0000 ⇒ **Δ +1.4600**。"
        ),
        "ref": "MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json (OI-11) + MECH/check_mech_weekly_hard_metrics.py T7",
    },
    {
        "key": "j_uart_seat_clearance_y",
        "value": "4.0000",
        "note": (
            "★★**已按 OI-11 (座体真实高 h = `lock_4.0000`) 订正 (2026-12-11 · mech-lead 周更新)**★★ "
            "—— 原值 `2.8000` 是【判据需求档】, 决策后【出件目标】= max(座体占位 4.0000, 判据需求 2.8000) = **4.0000**。\n"
            "★**J_UART 的 X 方向本单不动**: `j_uart_seat_clearance_x` = 4.0700 与 OI-1 裁决一致 (已在位, 一字未改)。\n"
            "★**机器判据**: `python3 MECH/check_mech_weekly_hard_metrics.py` T7。\n"
            "★**现状对照**: 现状登记的必须清空区 Y = 2.5400 ⇒ 出件目标 4.0000 ⇒ **Δ +1.4600**。"
        ),
        "ref": "MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json (OI-11) + MECH/check_mech_weekly_hard_metrics.py T7",
    },
    {
        "key": "iss439_seat_caliber_gate_verdict",
        "value": "判决 = 【全拍 (8/8)】 ⇒ 结构侧出件口径已解锁 (★但『可以开工』仍取决于板那一趟的落点/板厚★)",
        "note": (
            "★★**已订正 (2026-12-11 · mech-lead 周更新)**★★ —— 原值写「判决 = 待拍 (8 条中 8 条待拍) ⇒ 结构侧尚未放行」, "
            "★**该状态已于 2026-12-01/12-02 过期**。\n"
            "★**现读证据**: `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` 8 条 question 的 `selected` **全部有值** "
            "(OI-1/OI-11/OI-12/OI-13 = 老板 2026-12-01 08:56 授权「A组2 按建议」· "
            "OI-2/OI-3/OI-5/OI-14 = main 2026-12-01 09:15 / 12-02 10:00 按 PACKET §A-1 建议默认值裁决)。\n"
            "★**机器读数**: `python3 MECH/check_onepass_seat_caliber_decision.py` ⇒ **rc=0** · T2 段显示「✅ 全拍 (8/8) ⇒ "
            "8 条口径全部有值 ⇒ 下游余量已按 selected 重算」。\n"
            "★**★ 边界 (不许夸大) ★**: 「全拍」= **8 条口径已定** ⇒ **下游余量已可算** ⇒ "
            "★**但它【不等于】结构件可以开工** —— 出件仍要等「板那一趟」的落点 (OI-3 已定 C3_rot90 ✓) 与板厚档位 (U-1, 老板级) 落定, "
            "★**本域不得据本条自行开模**。\n"
            "★**决策后的下游真值 (本域周更新实算)**: J_DEBUG 清空区 X = 6.6100 / J_UART = 4.0700 / "
            "必须清空区 Y = 4.0000 / 罩开口 Y = 5.8000 (罩开口 X 10.2000 不动)。"
        ),
        "ref": "MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json + MECH/check_onepass_seat_caliber_decision.py (rc=0)",
    },
    {
        "key": "iss439_seat_caliber_eight_questions",
        "value": "8 问候选集 + 耦合关系 + 答复窗口; 决策记录 spec=board-seat-caliber-decision/v1; ★★8 条已全拍 (12-01/12-02)★★",
        "note": (
            "来源: `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` §A-0/§A-1 (387 行) + "
            "`MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` (questions[].options 逐字取回)。\n"
            "★★**2026-12-11 订正**: 原 note 写「8 条 selected 全部为空 ⇒ 这是空白模板不是决定 ⇒ "
            "复算闸判决 = 【待拍 (8 条中 8 条待拍)】⇒ 结构侧尚未放行」—— ★**该状态已过期** ★\n"
            "★**现状态 (机器读)**: 8 条 `selected` **全部有值** ⇒ 复算闸判决 = **【全拍 (8/8)】** ⇒ "
            "**决策记录从「空白模板」升级为「已生效的决策」**。\n"
            "★**逐条裁决 (供追责)**: OI-1 = 4.0700 / OI-2 = contains_juart / OI-3 = C3_rot90 / OI-5 = 4.8100 / "
            "OI-11 = lock_4.0000 / OI-12 = path_A_criterion_unchanged / OI-13 = path_B_widen_5.8000 / "
            "OI-14 = correct_4.0700_new_page_only。\n"
            "★**谁拍**: OI-1/OI-11/OI-12/OI-13 归老板 (2026-12-01 08:56 授权「A组2 按建议」) · "
            "OI-2/OI-3/OI-5/OI-14 归 main (2026-12-01 09:15 / 12-02 10:00 按建议默认值)。\n"
            "★**耦合纪律仍然成立**: OI-12 与 OI-14 必须一起填 (机器闸 T4 判红) · OI-3 必须最后拍 (落点裁决【先于】结构件出件)。"
        ),
        "ref": "MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md §A + MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json",
    },
]

# ======================================================================
# ② 新增 claim (本窗口新产出的硬指标 + 本域对延迟域的杠杆)
# ======================================================================

CLAIMS_NEW = [
    {
        "key": "mech_weekly_hard_metrics_20261211",
        "value": ("5 类硬指标齐备: ①功耗 0.05-1.22W ②皮肤侧 37.5-96.1°C (ISO13732-1 红线 43°C) "
                  "③镜腿厚 7.30mm ④端到端 50.3/67.0/83.7ms (age 模型) ⑤FCCSP pitch 0.42/0.52/0.65mm"),
        "note": (
            "★**本窗口 (2026-12-04~12-11) 新产出** · 机器闸 `MECH/check_mech_weekly_hard_metrics.py` (rc=0 · T1~T7 全绿)。\n"
            "★**① 功耗 (W) [推算]**: 0.05 / 0.10 / 0.16 / 0.23 / 0.50 / 0.75 / 0.90 / 1.22 W "
            "(MECH_BUDGET §2.3 结果表 A/B, 镜腿内/整机两口径)。\n"
            "★**② 皮肤侧温度 (°C) [推算, 与①成对]**: 37.5 / 40.0 / 43.0 / 46.5 / 60.0 / 72.6 / 80.1 / 96.1 °C "
            "(基准 35°C, k_eff 主模型 50.13 K/W) · ★**ISO 13732-1 硬上限 43°C** (8h+ 接触, 裸金属/涂层金属/陶瓷玻璃/塑料/木材 全部 43°C) "
            "· ★**反解: 皮肤侧 43°C ⇒ 镜腿内可持续功耗上限 = 0.1596 W (主模型) / 0.2038 W (剥离口径 39.25 K/W) · "
            "设计目标 40°C ⇒ 0.0997 W**。\n"
            "★**③ 镜腿-镜脚厚度 (mm) [推算]**: 315 与 387 两档**都 = 7.30 mm** (老板锁死值, 几何一毫米不用改) · "
            "H 链需求 6.35 vs 可用 7.30 ⇒ 余量 0.95 (最坏 0.65 ≥ 0.60 判据) · 对照基准 华为 AI 眼镜 6.25mm [媒体]。\n"
            "★**④ 端到端延迟 (ms) [官方口径 + 推算]**: ★**只认框龄 (age) 模型, 环节相加数 47.6 ms = 作废** (铁律二) ⇒ "
            "age=1 ⇒ 50.3ms ✅ / age=2 ⇒ 67.0ms ❌超 7.0ms / age=3 ⇒ 83.7ms ❌超 23.7ms (口径 A 曝光开始→出光, 显示 60fps, P=16.67ms)。\n"
            "★**⑤ FCCSP 球间距 (pitch) [官方]**: RK3572 FCCSP550L = **0.42 / 0.52 / 0.65 mm 混合** (原厂 datasheet 文本层 L828) · "
            "最小 0.42 ⇒ 落在项目判据「≥0.4 可行」区间 ⇒ **不需要 HDI** · "
            "★**两套 pitch 不许混**: 裸 SoC 0.42mm ≠ demo 板 SoM FET3572-C 的 BTB **0.4mm**。\n"
            "★**口径提醒**: ①②③ = 设计态几何 + 热模型 [推算] · 实物 [实测] = **0 条** (本机无板无量具) · "
            "④ = [官方口径 + 推算] · ⑤ = [官方]。"
        ),
        "ref": "MECH/check_mech_weekly_hard_metrics.py (rc=0, --selftest 9/9)",
    },
    {
        "key": "mech_thermal_lever_to_frame_age_20261211",
        "value": ("散热预算 ⇒ Tj ⇒ DVFS 档 ⇒ NPU 帧率 ⇒ T_od ⇒ age ⇒ 端到端: "
                  "0.90W⇒Tj 84.1°C⇒NPU 30fps⇒age≥2⇒≥67.0ms; 0.16W⇒Tj 43.7°C⇒NPU 60fps⇒age=1⇒50.3ms"),
        "note": (
            "★★**本域对延迟域的唯一可控杠杆 (★跨域新发现 · 2026-12-11 周更新★)**★★\n"
            "★**链条 (每环都有源, 一个数不是编的)**: "
            "① `MECH_BUDGET` §2.3 结温公式 **Tj = 35 + P × 54.5 K/W** → "
            "② `MECH_BUDGET` §2.5 的 **DVFS 四档表** (结温 → NPU 帧率) → "
            "③ NPU 帧率决定 **T_od** → ④ `PROJECT_TRACKER` §3.3 的 **age = ceil(T_od/P)** → "
            "⑤ 端到端 = (age+1)×16.67+17 ms。\n"
            "★**逐档读数 (本机实算)**: P=0.05/0.10/0.16/0.23/0.50 W ⇒ Tj 37.7/40.5/43.7/47.5/62.2 °C ⇒ **DVFS <70 档 ⇒ NPU 60fps** ⇒ "
            "**age 可守 1 ⇒ 端到端 50.3ms 达标**; "
            "P=0.90 W (镜腿内满载) ⇒ Tj **84.1°C** ⇒ 落 **70-85 档** ⇒ **NPU 降到 30fps** ⇒ age ≥2 ⇒ **≥ 67.0ms 超 60ms 预算**; "
            "P=1.22 W ⇒ Tj **101.5°C** ⇒ 落 **>95 档** ⇒ **强制降频最低档 + 关显示背光** ⇒ 显示链断 ⇒ 端到端无意义。\n"
            "★**★ 正面结论 (★结构侧给延迟域的一句话★)**: **降功耗同时降皮肤温度与降 age ⇒ 两个硬指标目标【同向】、不互相打架** ⇒ "
            "★**「降功耗」这一招对【皮肤 43°C 红线】与【端到端 60ms 预算】是同一个动作** ⇒ "
            "**不需要在「戴得住」与「跟得上」之间做取舍**。\n"
            "★**对策 B (热导到非接触面) 的额外红利 [推算]**: 加金属骨架 + 石墨把 R(结→皮肤) 从 54.5 降到 **20 K/W** ⇒ "
            "P=0.90 W 时 Tj 从 84.1 降到 **53.0°C** ⇒ **落回 <70 档 ⇒ NPU 保 60fps ⇒ age 可守 1** ⇒ "
            "★**对策 B 是【只加骨架/石墨、不降功耗】也能救 age 档位的唯一结构手段** (代价 +1~3g 骨架重量)。\n"
            "★**证据等级**: Tj 公式与 DVFS 表 = [推算] (源 `MECH_BUDGET` §2.3/§2.5) · age 公式与 60fps/口径 A = [官方口径] "
            "(源 `PROJECT_TRACKER` §3.3 + 老板 10-25 19:16 拍板) · ★**端到端真值仍 [0数据] (S10 光机逐帧延迟无实测)**。"
        ),
        "ref": "MECH/check_mech_weekly_hard_metrics.py T4 + MECH/MECH_BUDGET.md §2.3/§2.5 + PROJECT_TRACKER.md §3.3",
    },
    {
        "key": "mech_outbound_isolation_blind_spot_20261211",
        "value": "『零外发』隔离在工具层有盲区: banned4 看不见 subprocess→curl (本域实测 0 违规 · 但封法有洞)",
        "note": (
            "★★**铁律三双通道实测结论 (2026-12-11 周更新)**★★\n"
            "★**被测的『禁止/隔离类配置』**: 本域的**零外发**隔离 "
            "(现读 `MECH/check_onepass_seat_caliber_decision.py` 的 `zero_outbound_check()`)。\n"
            "★**通道 A (工具层 · AST)**: banned 集 = {smtplib, requests, urllib, socket} ⇒ 扫 MECH 域 **94 个 .py ⇒ 命中 0**。\n"
            "★**通道 B (CLI/exec 层)**: 执行构造 (subprocess.run/call/Popen/check_output · os.system/popen/spawn · pty.spawn) "
            "× 网络二进制 (curl/wget/nc/ssh/scp/mail/sendmail…) **共现** ⇒ **命中 0**。\n"
            "★**⇒ 本域【实际】没有绕开零外发隔离的第二条路 (两条通道都验过了) ★** —— 这是好消息, 先说。\n"
            "★**★ 但盲区是真的 (★沙盒探针实证★)**: 通道 A 只看 **import 的模块名** ⇒ "
            "★**`import subprocess` + `subprocess.run(['curl', ...])` 这条路它 0 命中 = 判绿** ⇒ "
            "★**工具层看不见它** ⇒ 本域现有 **16 个 .py 引入 `subprocess`** ⇒ "
            "★**只要有人写一行 `subprocess.run(['curl', ...])`, 现行零外发自证【看不见】**。\n"
            "★**★ 铁律三的答案**: **『有没有第二条路能绕开』= 有 (工具层有洞)** ⇒ "
            "★**真正封住的写法 = 把 banned 集扩到执行层** (加 `subprocess`/`os`) —— ★**RT-7 实跑已证明: "
            "扩到含 `subprocess` 后同一探针立刻命中** ⇒ **该改法有效**。\n"
            "★**本单边界**: ★**不改** `MECH/check_onepass_seat_caliber_decision.py` 的 banned4 (★那是既有闸的判据, "
            "改它要走机制地界/main 拍板★) ⇒ ★**已登记 need 给 main** (`iss451_mech_zero_outbound_banned_set_extend`)。"
        ),
        "ref": "MECH/check_mech_weekly_hard_metrics.py T6 (--selftest RT-5/RT-6/RT-7)",
    },
]

# ======================================================================
# ③ answers (回答别人给本域的 need)
# ======================================================================

ANSWERS = [
    {
        "key": "iss379_q4_mech_opening_and_clearance",
        "to": "main",
        "value": (
            "★★**两问合到一件答 (★按 main 2026-11-24 的要求: J_DEBUG + J_UART 同批给结论, 不分两票★)★★ —— "
            "且答复窗口已在本周【关闭】: 座体口径八连问 8/8 全拍 (12-01 08:56 老板 / 12-02 10:00 main) ⇒ "
            "两问都有确定答案了。\n"
            "**问① J_UART 落点横移会不会挤掉 UART 罩开口或座体必须清空区?** ⇒ **不会**。\n"
            "  · 落点 = **`C3_rot90`** (OI-3) ⇒ 座体清空区中心 X = **18.9350** (现状 18.8900 ⇒ 只移 **+0.0450**)。\n"
            "  · 罩开口 **X 10.2000 一字不动** (三档下 M = max(H,C) 恒取 4.8100 ⇒ 开口 X 余量恒 2.6950/最坏 2.3950)。\n"
            "  · ★**罩开口 Y 必须从 4.6000 放大到 5.8000 (OI-13 选 path_B_widen_5.8000)**, "
            "★**这不是『被落点挤掉』, 是 OI-11 把座体高 h 锁到 4.0000 带来的必然结果**: "
            "罩开口 Y 必需 = 座体占位 4.0000 + 2×0.9000 = 5.8000 ⇒ Δ **+1.2000**。\n"
            "  · ★**顺带**: 开口 Y 放大到 5.8000 ⇒ 落点 `C2` 那条 0.2000 的 Y 向缺口一并补上 ⇒ "
            "**OI-13 与 C2 的死结一次改动同时解掉** (⇒ DP-3『落点避开 C2』这条降级方案可以不用了)。\n"
            "**问② 官方 THT land 铜箔 X 宽 2.2700 vs 座体必须清空区宽 2.5400 ⇒ 每边余量 0.1350 < CRIT 0.60 ⇒ 结构红灯, 那趟的结构件怎么办?** "
            "⇒ **按 main 的倾向办 (从【座体选型/开口尺寸】上找解, 不削板侧铜箔) —— 这正是决策记录拍的那条**:\n"
            "  · ★**座体出件宽 2.5400 → 4.0700** (OI-1 = 4.0700) ⇒ 换官方 THT 后罩住余量 X "
            "**名义 +0.9000 / 最坏 +0.6000 ⇒ 绿** (判据 最坏 ≥ CRIT 0.60) ⇒ **红灯解掉, 且是零铜箔改动**。\n"
            "  · ★**但结构件出件数一栏要写清**: `J_UART` 清空区 **2.5400×2.5400 → 4.0700×4.0000** "
            "(X **+1.5300** · Y **+1.4600**) · 中心随落点移 **+0.0450** (C3)。\n"
            "  · ★**姊妹件同批**: `J_DEBUG` 清空区 X → **6.6100** (OI-5 = 4.8100 档, 铜箔 4.8100 + 2×0.9000) ⇒ "
            "总宽增量 **+1.8000** (现状 4.8100 起算) · Y 同为 **4.0000**。\n"
            "  · ★**两件同批的第三样**: 罩开口 Y **4.6000 → 5.8000** ⇒ ★**罩外观缝 + 防水防尘 + 镜脚壁厚三样必须同批重做**。\n"
            "★**结论一句话**: 结构件**不动板面铜箔**、只改**座体出件宽 + 罩开口 Y**, 两件同批 ⇒ 红灯解掉且不触发板改第二次。\n"
            "★**剩余前提 (★结构侧不代拍★)**: ① 板厚档位 (U-1, 老板级) 未定 ⇒ 检修口净空 = 5.70 − t ⇒ **须 t ≤ 1.20**; "
            "② `MECH/service_port_check.py` L222 的 `OPEN_Y = 4.60` **仍是旧值** (受保护脚本 md5 钉死) ⇒ "
            "★**改它要走 H-1 重基线 ⇒ 已另开 need 给 main**, 不在本答复范围内。"
        ),
        "ref": "HANDOFF/2026-12-11_mech-lead_周更新.md §B1-1 + MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json + MECH/check_mech_weekly_hard_metrics.py T7",
    },
    {
        "key": "iss282_mech_sync_m5_baseline_after_landing",
        "to": "hw-lead",
        "value": (
            "★**这条 need 已被上游机制吸收, 本域不需要再做重锚 ⇒ 答复: 已由 ISS-273 判决源改造收口**。\n"
            "★**理由 (机器读)**: `MECH/check_onepass_mech_sync.py` 的 M5 判据源已从【域侧写死基线】换成"
            "**【落表台账链头】** (`HW/SCHEMATIC_LANDING_V1_LANDED.md`, 与 ISS-286 的 C4 同构口径) ⇒ "
            "★**合法落表自动跟随 ⇒ 不再需要本域手工重锚 ⇒ 本条 need 的动作自然作废**。\n"
            "★**本机实跑 (2026-12-11)**: `python3 MECH/check_onepass_mech_sync.py` ⇒ **rc=0 · M1~M5 全过** · "
            "M5 读数 = **M5a 硬基线 2 件 (板 611b869e… + .kicad_pro 3e504d2b…) + M5b 台账链头 3 件** "
            "(网表 6aee500e… / 脚表 9174309d… / BOM 5b999399…), 台账记录 12 条。\n"
            "★**★ 本域 8 条 md5 重锚 need 一次性答完 (★同一个根因★)**: "
            "`iss232_mech_anchor_after_b1` / `iss233_mech_md5_reanchor` / `iss236_h1_reanchor_mech` / "
            "`iss236_h1_reanchor_mech_v2` / `iss239_h1_reanchor_mech` / `iss249_h1_reanchor_netlist_md5_mech` / "
            "`iss257_h1_reanchor_to_mech_lead` / `iss282_mech_sync_m5_baseline_after_landing` —— "
            "★**全部指向同一件事: 网表/脚表/BOM 的 md5 锚点要不要手工重锚** ⇒ "
            "★**答案 = 不要**: 判决源已是台账链头 (ISS-273), 域侧锚点副本已降级为**历史留痕**。\n"
            "★**第 9 条 `iss249_kicad_sch_md5_not_anchor_mech` 单独答**: **确认** —— "
            "★**本机实读: MECH 域没有任何地方拿 `.kicad_sch` 的 md5 当锚点** "
            "(`grep -rn 'kicad_sch' MECH/*.py | grep -i md5` ⇒ 0 命中) ⇒ "
            "★**hw-lead 的判断 (跑两道闸就会重铸随机 UUID ⇒ md5 不能当锚点) 本域早已是活口径**, 无需改动。\n"
            "★**边界**: 本条**没有改** `MECH/HW_CROSS_REVIEW_TRIAGE.md` §1 的历史留痕块 (★R-02~R-07 一行没删★), "
            "也没改任何受保护脚本 md5 ⇒ ★**板/网表/脚表/BOM 四件 md5 前后逐字节不变**。"
        ),
        "ref": "MECH/check_onepass_mech_sync.py (rc=0, M5a+M5b 全绿) + MECH/HW_CROSS_REVIEW_TRIAGE.md §1 (ISS-273 判决源改造)",
    },
]

# ======================================================================
# ④ needs_from (本窗口需要别人配合的)
# ======================================================================

NEEDS = [
    {
        "key": "iss451_mech_service_port_open_y_rebase",
        "to": "main",
        "item": (
            "★**座体口径八连问已全拍 (12-01/12-02), 其中 OI-13 = `path_B_widen_5.8000` ⇒ 罩开口 Y 从 4.6000 放大到 5.8000** ⇒ "
            "★**`MECH/service_port_check.py` L222 的 `OPEN_X, OPEN_Y = 10.20, 4.60` 现在是过期值** ⇒ "
            "★**它是本域受保护脚本 (md5 `db58ff6a2afc28b8bf517e3c57c56bc1`, 被 `MECH/check_demo_struct_truth.py` 的 "
            "`MD5_EXPECTED` 钉死) ⇒ 改它要走 H-1 重基线 (改脚本 + 同步 `MD5_EXPECTED` 字典 + §3.1 留痕) ⇒ "
            "★**不在本窗口的地界内 ⇒ 请裁是否授权本周同批做**。\n"
            "★**本域已算清的连带面 (供裁时直接用)**: ① `OPEN_Y` 4.60→5.80 ⇒ 盖板外形 Y = OPEN_Y + 2×flange ⇒ "
            "**4.6 → 5.8 的整条盖板/外观缝/防水链要同批重算** (镜脚壁厚、防水防尘、外观缝三样); "
            "② `MECH/service_port_check.py` L217 那句「J_UART 座体若装 (DNP) 需开口 Y 放大到 5.24 —— 本文取 4.60 ⇒ J_UART 座体一律 DNP」"
            "**在新开口下不再成立** (5.80 > 5.24) ⇒ **J_UART 座体从『一律 DNP』变成『装得下』** ⇒ "
            "★**这条是本域自己查出的连带结论, 请一并裁**; "
            "③ 该脚本 L126-L127 的 `TOL`/`CRIT` **一个字节不许动** (它是全部闸的判据源头) —— "
            "★**H-1 重基线只改 `OPEN_Y` 一个常量 + 留痕, 阈值不动**。\n"
            "★**建议**: **与「板那一趟」同批做** (★判据 = 改它会不会动板 md5? 动 ⇒ 必须同批·背靠背不许拆两趟★ —— "
            "★**本条不动板 md5, 但它改的是【结构件出件口径的源头常量】⇒ 越早落地, 越不会让下游照旧值出件★)。\n"
            "★**本单边界**: 本单**只改了自己分片的 4 条 claim + 新增本窗口的 claim/need/artifact/answer**, "
            "★**没碰** `MECH/service_port_check.py` (一个字节) / 板 / 网表 / 脚表 / BOM / 别人的分片 / 别人的 issue。"
        ),
        "waiting_on": "agent",
        "due": "2026-12-18",
        "since": "2026-12-11",
    },
    {
        "key": "iss451_mech_zero_outbound_banned_set_extend",
        "to": "main",
        "item": (
            "★**铁律三双通道实测结论 (2026-12-11 周更新)**: 本域的**零外发**隔离 "
            "(`MECH/check_onepass_seat_caliber_decision.py` 的 `zero_outbound_check()`) 在**工具层有盲区**。\n"
            "★**实测数据 (机器读, 见 `MECH/check_mech_weekly_hard_metrics.py` T6)**: "
            "通道 A (工具层 AST, banned 集 = {smtplib, requests, urllib, socket}) 扫 MECH 域 94 个 .py ⇒ **命中 0**; "
            "通道 B (CLI/exec 层, 执行构造 × 网络二进制共现) ⇒ **命中 0** ⇒ "
            "★**本域实际没有绕开隔离的第二条路 (好消息, 先说)**。\n"
            "★**★ 但盲区是真的 (沙盒探针实证)**: 通道 A 只看 **import 的模块名** ⇒ "
            "★**`import subprocess` + `subprocess.run(['curl', ...])` 这条路它 0 命中 = 判绿** ⇒ "
            "本域现有 **16 个 .py 引入 `subprocess`** ⇒ **只要有人写一行 curl, 现行零外发自证看不见**。\n"
            "★**★ 铁律三三连问的答案**: ① **有没有第二条路能绕开** = **有 (工具层有洞)**; "
            "② **至少验两条通道** = **已验 (工具层 + CLI/exec 层), 本域两条都实测过**; "
            "③ **封法有效吗** = **有效** ⇒ ★**RT-7 实跑: 通道 A 的 banned 集一旦加上 `subprocess`, 同一探针立刻命中**。\n"
            "★**请裁**: ① 是否授权把 `MECH/check_onepass_seat_caliber_decision.py` 的 banned 集从 banned4 扩到含 "
            "`subprocess`/`os` (★**★ 该脚本是既有闸的判据 ⇒ 改它属机制地界 ⇒ 本单只报不改 ★★); "
            "② 若授权, 是否同时把**通道 B (CLI/exec 层) 一并做成闸内判据** (★本域周更新闸已实现该逻辑, 可直接移植★)。\n"
            "★**本单边界**: 本单**没有改**那个既有闸的 banned4 (一个字节), 也**没有改**任何既有闸的判据阈值。"
        ),
        "waiting_on": "agent",
        "due": "2026-12-18",
        "since": "2026-12-11",
    },
    {
        "key": "iss451_mech_thermal_budget_to_frame_age_crossdomain",
        "to": "main",
        "item": (
            "★**跨域新发现 (★结构侧把延迟域缺的那一环补上·2026-12-11 周更新★)**: "
            "★**散热预算 ⇒ Tj ⇒ DVFS 档 ⇒ NPU 帧率 ⇒ T_od ⇒ 框龄 age ⇒ 端到端** 这条链, "
            "★**SW 域的框龄模型里没有这一环** ⇒ ★**机械域是它的上游**。\n"
            "★**逐档读数 (本机实算, 源 `MECH/MECH_BUDGET.md` §2.3 结温公式 + §2.5 DVFS 四档表 + `PROJECT_TRACKER.md` §3.3 age 模型)**: "
            "P=0.05/0.10/0.16/0.23/0.50 W ⇒ Tj 37.7/40.5/43.7/47.5/62.2 °C ⇒ **DVFS <70 档 ⇒ NPU 60fps ⇒ age 可守 1 ⇒ 端到端 50.3ms 达标**; "
            "P=0.90 W (镜腿内满载) ⇒ Tj **84.1°C** ⇒ 落 **70-85 档 ⇒ NPU 降到 30fps ⇒ age ≥2 ⇒ ≥67.0ms 超 60ms 预算**; "
            "P=1.22 W ⇒ Tj **101.5°C** ⇒ 落 **>95 档 ⇒ 强制降频最低档 + 关显示背光** ⇒ 显示链断。\n"
            "★**★ 正面结论**: **降功耗同时降皮肤温度与降 age ⇒ 两个硬指标目标同向、不互相打架** ⇒ "
            "**「戴得住」与「跟得上」不需要取舍** —— ★**这条应该写进老板那张 60ms 硬指标的决策页**。\n"
            "★**对策 B 的额外红利 [推算]**: 加金属骨架 + 石墨把 R(结→皮肤) 54.5 → **20 K/W** ⇒ P=0.90W 时 Tj 84.1 → **53.0°C** ⇒ "
            "**落回 <70 档 ⇒ NPU 保 60fps ⇒ age 可守 1** ⇒ ★**「只加骨架/石墨、不降功耗」也能救 age 档位** (代价 +1~3g)。\n"
            "★**请裁 / 请转达**: ① 这条要不要**转给 sw-lead** 进它的框龄模型 (★按老板 10-25 铁律, 三个总工之间不做直接沟通 ⇒ 走项目总工★); "
            "② ★**端到端真值仍 [0数据]**: S10 光机逐帧延迟无实测 (需高速摄影/示波器) ⇒ 50.3/67.0/83.7ms 三档全是**模型读数**, "
            "**不许当实测数上报**。\n"
            "★**本单边界**: 本单**没有改** SW/HW 任何文件, 也**没有替老板拍**任何口径。"
        ),
        "waiting_on": "agent",
        "due": "2026-12-18",
        "since": "2026-12-11",
    },
]

# ======================================================================
# ⑤ artifacts (本窗口新增产出)
# ======================================================================

ARTIFACTS = [
    {
        "path": "MECH/check_mech_weekly_hard_metrics.py",
        "kind": "script",
        "version": "1.0",
        "updated_at": "2026-12-11",
        "summary": (
            "★**周更新硬指标自证闸 (★Q5 硬指标覆盖 0/3 ⇒ 本域本周补到 5/5 类★)** · "
            "T1 源页 + 受保护 6 件 md5 零变化 (fail-closed) · "
            "T2 功耗↔皮肤侧温度逐行成对 + ISO 13732-1 43°C 红线反解 (★铁律一: 只报 W 不报 °C = 没做完★) · "
            "T3 镜腿-镜脚厚度两档一致 (7.30mm) · "
            "T4 端到端**框龄 (age) 模型** + 环节相加数标作废 (★铁律二★) + **结构域杠杆: 散热预算⇒Tj⇒DVFS⇒NPU 帧率⇒age** · "
            "T5 FCCSP 球间距 (0.42/0.52/0.65mm 混合) + 两套 pitch 不许混 · "
            "T6 零外发**双通道实测** (工具层 AST + CLI/exec 层) + **subprocess→curl 盲区实证** (★铁律三★) · "
            "T7 座体口径决策落地核对 (现读 JSON + 现算真值 + 与本分片 claim 逐条对拍 ⇒ **实测抓出本域 3 条过期 claim**) · "
            "★rc=0 · `--selftest` **9/9 反向用例全抓到** (含 RT-6/RT-7 盲区双向实证) · "
            "★**零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发**"
        ),
    },
    {
        "path": "MECH/_frag_update_20261211_mech_weekly.py",
        "kind": "script",
        "version": "1.0",
        "updated_at": "2026-12-11",
        "summary": (
            "周更新分片原子写脚本 (走 state/frag_write.py 的 update_fragment ⇒ tmp+fsync+os.replace, 禁 open(p,\"w\")): "
            "★**按 key 定位后替换** interface_claims 里 5 条过期 claim (cover_opening_y 4.6000→5.8000 / "
            "j_debug|j_uart_seat_clearance_y 2.8000→4.0000 / iss439_seat_caliber_gate_verdict 待拍→全拍8/8 / "
            "iss439_seat_caliber_eight_questions note 订正) + 新增 3 条 claim (硬指标 5 类 / 散热→age 杠杆 / 零外发盲区) "
            "+ 2 条 answer + 3 条 need + 3 条 artifact; ★**一条别人的分片都没碰**"
        ),
    },
    {
        "path": "HANDOFF/2026-12-11_mech-lead_周更新.md",
        "kind": "handoff",
        "version": "1.0",
        "updated_at": "2026-12-11",
        "summary": (
            "周更新交卷单 (B1~B6 六块齐): ① 硬指标 5 类齐备 (功耗/皮肤温度/厚度/端到端age模型/FCCSP pitch) "
            "② 座体口径八连问 12-01/12-02 决策落地 ⇒ 本域分片 3 条过期 claim 实测抓出并订正 "
            "③ 铁律一/二/三 三条各配机器判据 (双通道实测 + subprocess→curl 盲区实证) "
            "④ 结构侧对延迟域的杠杆 (散热预算⇒Tj⇒DVFS⇒NPU 帧率⇒age⇒端到端) "
            "⑤ 三闸 (座体口径拍板闸/板框坐标闸/结构真值闸) 本周实测全绿 "
            "⑥ issue_log 清理 (C3 四条全过的 verified 单关单 + 逾期 deferred 单写新 due)"
        ),
    },
]


def main() -> int:
    dry = "--dry-run" in sys.argv

    def mutate(d: dict):
        # ---------- ① 按 key 定位后【替换】5 条过期 claim ----------
        claims = d.setdefault("interface_claims", [])
        bykey = {}
        for i, c in enumerate(claims):
            if isinstance(c, dict):
                bykey.setdefault(c.get("key"), []).append(i)
        replaced = 0
        for nc in CLAIM_REPLACE:
            hit = bykey.get(nc["key"], [])
            if len(hit) != 1:
                raise SystemExit(
                    f"[week20261211] claim `{nc['key']}` 命中 {len(hit)} 条 (期望恰好 1 条) —— "
                    f"★不许新增, 只许替换既有那一条★; 请人工查 state/fragments/mech.yaml")
            i = hit[0]
            old = claims[i]
            claims[i] = {"key": nc["key"], "value": nc["value"], "note": nc["note"], "ref": nc["ref"]}
            bykey[nc["key"]] = []
            replaced += 1
            print(f"  [claim 替换] {nc['key']}: {str(old.get('value'))[:50]!r} → {nc['value'][:50]!r}")
        print(f"  [claim 替换] 共 {replaced} 条 (★key 不重复★)")

        # ---------- ② 新增 claim (按 key 去重) ----------
        nclaims = d.setdefault("interface_claims", [])
        existing = {c.get("key") for c in nclaims if isinstance(c, dict)}
        added = 0
        for nc in CLAIMS_NEW:
            if nc["key"] in existing:
                print(f"  [claim] `{nc['key']}` 已存在 ⇒ 跳过 (幂等)")
                continue
            nclaims.append({"key": nc["key"], "value": nc["value"], "note": nc["note"], "ref": nc["ref"]})
            existing.add(nc["key"])
            added += 1
        print(f"  [claim 新增] {added} 条 (共 {len(nclaims)})")

        # ---------- ③ answers (按 key 去重) ----------
        ans = d.setdefault("answers", [])
        akeys = {(a.get("key"), a.get("to")) for a in ans if isinstance(a, dict)}
        addeda = 0
        for a in ANSWERS:
            if (a["key"], a["to"]) in akeys:
                print(f"  [answer] `{a['key']}` → {a['to']} 已存在 ⇒ 跳过 (幂等)")
                continue
            ans.append({"key": a["key"], "to": a["to"], "value": a["value"], "ref": a["ref"]})
            akeys.add((a["key"], a["to"]))
            addeda += 1
        print(f"  [answer 新增] {addeda} 条 (共 {len(ans)})")

        # ---------- ④ needs_from (按 key 去重) ----------
        needs = d.setdefault("needs_from", [])
        nkeys = {n.get("key") for n in needs if isinstance(n, dict)}
        addedn = 0
        for n in NEEDS:
            if n["key"] in nkeys:
                print(f"  [need] `{n['key']}` 已存在 ⇒ 跳过 (幂等)")
                continue
            needs.append({"key": n["key"], "to": n["to"], "item": n["item"],
                          "waiting_on": n["waiting_on"], "due": n["due"], "since": n["since"]})
            nkeys.add(n["key"])
            addedn += 1
        print(f"  [need 新增] {addedn} 条 (共 {len(needs)}; ★既有 need 一条未动★)")

        # ---------- ⑤ artifacts (按 path 去重, 已存在则刷新 summary) ----------
        arts = d.setdefault("artifacts", [])
        bypath = {a.get("path"): a for a in arts if isinstance(a, dict)}
        addedart = 0
        for a in ARTIFACTS:
            cur = bypath.get(a["path"])
            if cur is None:
                arts.append(dict(a))
                bypath[a["path"]] = arts[-1]
                addedart += 1
            else:
                for k in ("kind", "version", "updated_at", "summary"):
                    if k in a and cur.get(k) != a[k]:
                        cur[k] = a[k]
        print(f"  [artifact 新增] {addedart} 条 / 刷新已存在条目 (共 {len(arts)})")

        # ---------- ⑥ status ----------
        st = d.setdefault("status", {})
        st["phase"] = "weekly_20261211_hard_metrics_delivered"
        st["progress_pct"] = 100
        st["health"] = "yellow"
        st["summary"] = (
            "★2026-12-11 周更新: 硬指标 5 类齐备 (功耗/皮肤温度/厚度/端到端age模型/FCCSP pitch, 机器闸 rc=0, selftest 9/9); "
            "座体口径八连问 12-01/12-02 决策落地 ⇒ 实测抓出并订正本域 3 条过期 claim; "
            "铁律一/二/三 各配机器判据 (含零外发 subprocess→curl 盲区双通道实证); "
            "★仍黄: 结构件出件还差 板厚档位(U-1 老板级) + service_port_check.py OPEN_Y 的 H-1 重基线; "
            "★实物 [实测] 仍 0 件 (本机无板无量具)"
        )
        d["updated_at"] = "2026-12-11"
        d["updated_by"] = "mech-lead · 周更新 2026-12-11 · 窗口 2026-12-04 ~ 2026-12-11"
        print(f"  [status] phase={st['phase']} progress={st['progress_pct']} health={st['health']}")

    if dry:
        from frag_write import load_fragment
        d = load_fragment("mech-lead")
        print("[dry-run] 将写入: claim 替换 5 / claim 新增 3 / answer 2 / need 3 / artifact 3 / status 更新")
        return 0

    d = update_fragment("mech-lead", mutate)
    print("✅ mech.yaml 已原子更新 "
          f"(claims={len(d.get('interface_claims') or [])} answers={len(d.get('answers') or [])} "
          f"needs={len(d.get('needs_from') or [])} artifacts={len(d.get('artifacts') or [])} "
          f"blockers={len(d.get('blockers') or [])})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
