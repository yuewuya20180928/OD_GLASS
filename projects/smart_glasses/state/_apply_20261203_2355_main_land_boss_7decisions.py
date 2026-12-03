#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261203_2355_main_land_boss_7decisions.py
=================================================================================================
干什么 (★2026-12-03 23:51 老板 webchat 回函 · 项目总工代录★):
  老板原话: 「7条待我拍板的按照建议的默认值走」
  ⇒ 单子 = `state/DECISION_REQUEST_2026-12-03_2315.md` §1 的 7 条 (★每条带建议默认值 + 证据等级 + 不拍的后果★)
  ⇒ 逐条落进【产生点】(★不落产物·只改产物 = 一次重跑就蒸发★):

  落点对照表 (★7 条 → 11 个落点★):
    ① B 组 2 条 (夹持力/配重/鼻托面积/压强/压痕/鼻托法向力/镜腿压力/佩戴稳定+时长)
       → pm.yaml answers ×2 (need.to=main ⇒ 通道按 need.to 选) + 草案页追加裁定段
    ② 波导归属 + FOV 目标 + 眼盒面积 (iss134 + iss208 + ISS-063)
       → pm.yaml answers ×2 + pm.yaml claim ×1 (波导归属 = 跨模块取值) + issue_log ISS-063 closed
    ③ 产品件三条几何 (ISS-060) → 解 A
       → issue_log ISS-060 closed + pm.yaml claim ×1 (解 A 规格 + 打印包 §6 修订清单)
    ④ 要不要加第 4 个总工 (ISS-038) → 不加
       → issue_log ISS-038 closed
    ⑤ demo 板测试条件 (ISS-041) → 只买两样 + 登记授权 (金额待老板给)
       → issue_log ISS-041 (★status 保持 open·真红不许被签核淹没★) + pm.yaml claim ×1 (采购授权登记)
    ⑥ 要不要经酷芯微代理转询件 (ISS-106) → 先不发
       → issue_log ISS-106 closed (★要发需老板另给一句明确授权★)
    ⑦ 整机散热两问 (iss219 集热面面积 / iss222 集热面材质) → 整机阶段再说
       → pm.yaml answers ×2

  另: 决策一页纸 `DECISION_ONE_PAGER_2026-11-22.md` 追加决策记录段 (★追加式·老字一字未删★)

★★**硬边界 (fail-closed · 逐条机器自证)★★:
  ① 零写板 (板三证 md5/size/mtime_ns 跑前跑后逐字比对)
  ② 零外发 · 零采购单 · 零 spawn · 零改闸判据 · 零改既有页正文 (只追加)
  ③ 只改 pm.yaml 的 answers/interface_claims 段 + issue_log 的 5 条 (status/note/fix_ref) + 两页追加
  ④ 零同 key 双答案 (落前查 · 落了再查一遍)
  ⑤ R18 守卫: 落盘前 60 秒内被改过 ⇒ 停手
  ⑥ 追加式证明: 老 note 文本逐字是新 note 的前缀 · 两页老内容逐行是新内容的前缀
  ⑦ 落完复跑: advance.py --json (待拍板面 2 → 0) + 闭环闸 + merge + gate_check + issue_check
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

FRAG_DIR = os.path.join("state", "fragments")
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
ISSUE_LOG = os.path.join("state", "issue_log.yaml")
PM = os.path.join(FRAG_DIR, "pm.yaml")
DRAFT_B = os.path.join("state", "DRAFT_B_PROTO_WEAR_NOSE_PAD_CRITERIA_2026-12-03.md")
ONEPAGER = os.path.join(ROOT, "DECISION_ONE_PAGER_2026-11-22.md")
STAMP = time.strftime("%Y%m%d_%H%M%S") + "_%d" % os.getpid()

BOSS_TS = "2026-12-03T23:51+08:00"
Q = "老板 2026-12-03 23:51 原话「7条待我拍板的按照建议的默认值走」"
REF = "老板 2026-12-03 23:51 webchat 回函 · 项目总工代录 · 依据 state/DECISION_REQUEST_2026-12-03_2315.md §1"

# ══════════════════════════════════════════════════════════════════════
# ① pm.yaml answers (need.to == main ⇒ 通道按 need.to 选 ⇒ 答进 main 自己分片)
# ══════════════════════════════════════════════════════════════════════
B_CRITERIA = (
    "★**夹持力 (单侧) = 3.0–10.0 N 区间 + 工作带 3.0–8.0 N/侧 + 「不低于首台基线 −10%」相对判据** ★ (★[0数据·无标准值] ⇒ 形态必须是区间+基线回归★) · "
    "★**配重分布 = 鼻梁承托占比 p ≤ 40%** + ★**整机 M 必须在 30–40 g 目标带内 (★超重不豁免·直接判需减重★)** ★ (★[推算]★) · "
    "★**鼻托接触面积 ≥ 250 mm² (合计)** ★ (★**[官方] ISO 12870:2016 A.6 (★>25 g 档★)·★同时把 triage 页引错的「ISO 12845」订正掉 (★那两处引用是错的★)★) · "
    "★**鼻梁接触压强 ≤ 15 g/cm² (≈1.47 kPa)** ★ (★[第三方·定性]★) · "
    "★**压痕/压痛 ≤ 2 级 + 佩戴 30 min 后无可见红印、无压痛** ★ (★[工程常识·无标准]★) · "
    "★**鼻托法向力 1.0–2.5 N (可调范围 0.5–3.0 N·★B4 必须记当时的调节档位★)** ★ (★[工程常识·无标准]★) · "
    "★**镜腿压力分布 = 单点峰值占比 ≤ 60% + 左右压痕面积差 ≤ 15% + 单垫压痕面积 ≥ 100 mm²** ★ (★[工程常识·无标准]★) · "
    "★**佩戴稳定 + 可佩戴时长 = 连续 ≥ 2.0 h 不下滑不移位 + 动作后位移 ≤ 5.0 mm + 鼻托不下滑** ★ (★若因热/续航只撑 1.5 h ⇒ 结构侧记「未达 2 h·非结构原因」·不判结构不合格★) ★ (★[工程常识·无标准]★)"
)

ANSWERS = {
    # ── ① B 组 2 条 ──
    "proto_wear_criteria": ("mech.yaml",
        "★**__Q__** ⇒ ★**B 组按草案 v1 落** ★ ⇒ ★**判据定稿 (★8 条原值·★证据等级逐条标★)★**: __BC__ ★\n\n"
        "★**采集顺序 (★B4 当天 1 台 1 次窗口·★6 步必须连着采★)★**: 称重 (M / m_nose / m_ear) → 上架测鼻托力+压感纸 → 下滑临界力 → 动作稳定性 → ★**30 min 复读**★ → 连续佩戴 2 h ★\n\n"
        "★**纪律**: ★**第 3/4 步的原始读数必须原样记录 (★不许只记「合格/不合格」·后续改版靠基线 −10% 回归★)** ★\n\n"
        "★**边界 (★三条随裁定一起落·★不许当标准值引用★)★**: ① ★**只有【鼻托接触面积 ≥250 mm²】有官方标准出处 (ISO 12870:2016 A.6)·其余 7 条是工程常用口径 + 仓内既有目标 (30–40 g) 的推导值** ★ ② ★**仓内 triage 页引的标准号 (ISO 12845) 是错的·正确的是 ISO 12870:2016 ⇒ 那两处引用待 mech-lead 订正** ★ ③ ★**B4 是一次性窗口 ⇒ 这 8 条判据必须在 B4 前定死·否则整项作废** ★\n\n"
        "★**★这条不在板那一趟的范围内 (★结构/佩戴侧·★不阻塞板★)★** ⇒ ★**板那趟照原计划走·本条只锁判据口径** ★ ⇒ 项目总工代录" .replace("__Q__", Q).replace("__BC__", B_CRITERIA)),

    "mech_mat_nose_pad_criteria": ("mech.yaml",
        "★**__Q__** ⇒ ★**B 组按草案 v1 落 (★本条 = 材料侧那半·压力/佩戴侧判据与 `proto_wear_criteria` 同批定稿·两页同值·不许分叉★)** ★ ⇒ ★**判据定稿 (★8 条原值·★证据等级逐条标★)★**: __BC__ ★\n\n"
        "★**本条只定【压力/佩戴侧判据口径】·材料选型 (ISS-024) 的其余部分不受影响** ★ ⇒ ★**鼻托材料侧的具体牌号/送检安排不在本裁定内 (★老板 12-03 01:43「结构相关全部放开·不阻塞主线」仍有效★)** ★\n\n"
        "★**采集顺序 + 原始读数纪律同 `proto_wear_criteria`** ★ ⇒ 项目总工代录" .replace("__Q__", Q).replace("__BC__", B_CRITERIA)),

    # ── ② 波导归属 + FOV + 眼盒 ──
    "iss134_mech_boss_decide_waveguide_vendor_and_fov": ("mech.yaml",
        "★**__Q__** ⇒ ★**波导归属 = 方案 B (★瑞声 × Dispelix·公开几何·做镜框参数化占位: 卡槽 + 可换压框★)** + ★**FOV 目标收到 30° 档** ★ ⇒ "
        "★**依据**: ★**公开波导只有 20–30° (D)·与我们 D3 口径 120° 对角差一个量级 ⇒ 不定 ⇒ 光学舱占位件不能出 (★11-02 方案变了全部重算的历史会重演★)** ★\n\n"
        "★**本裁定的边界 (★三条·不许扩★)★**: ① ★**只定【归属 + 占位形态 + FOV 目标档】·不锁具体厂商型号·不下单·不询价** ★ ② ★**FOV 30° 是整机目标档·不是 demo 板口径·屏幕分辨率口径 (1920×1080 全彩) 与本条互不冲突** ★ ③ ★**眼盒 ≤62 mm² 作为【选型前置条件】写进询价 (★另见 `iss208_mech_waveguide_eyebox_le_62mm2_gate` 的答复★)** ★\n\n"
        "★**★风险仍在 (★不改本条★)★**: ★**公开在售波导标称眼盒全部超限 (★12×10=120 mm² 超 1.94× / 15×10=150 mm² 超 2.42×★) ⇒ 选回来的必然超限 ⇒ 眼盒前置条件必须在询价时写死, 不能等选型回来再判** ★ ⇒ 项目总工代录" .replace("__Q__", Q)),

    "iss208_mech_waveguide_eyebox_le_62mm2_gate": ("mech.yaml",
        "★**__Q__** ⇒ ★**眼盒面积 ≤ 62 mm² (A_e) 作为【选型前置条件】写进询价 (★硬前置·不是选型回来后的结果验收★)** ★ + ★**波导归属 = 方案 B (瑞声 × Dispelix·公开几何·卡槽 + 可换压框)·FOV 目标 30° 档** ★\n\n"
        "★**为什么必须前置 (★实测口径★)★**: ★**公开在售波导标称眼盒全部超限 (★12×10=120 mm² 超 1.94× / 15×10=150 mm² 超 2.42×★) ⇒ "
        "若不把 ≤62 mm² 写进询价, 选回来的必然超限 ⇒ ★**届时只能靠改镜框救 ⇒ 11-02「方案变了全部重算」的历史会重演** ★ ⇒ "
        "★**⇒ 前置条件 = 询价单正文必须出现「眼盒 ≤62 mm² (A_e)」这一句, 且写明超限即判不可选** ★\n\n"
        "★**落点 (★按 §4「写进询价」落地★)★**: ★**询价草稿在 `state/outbox/` (`s2_rk3576_module_vendor_query.md` / `lens_rfq_rgeo2_addendum.md` 等)·★外发一律不做 (★老板 11-11 + 11-12 两条指示「不再发信」★)·"
        "⇒ 本裁定只把前置条件登记进本 need 的答复 + pm.yaml claim (★`iss134_waveguide_route_b_and_fov_30deg`★)·真要发时再由老板授权** ★ ⇒ 项目总工代录" .replace("__Q__", Q)),

    # ── ⑦ 整机散热两问 ──
    "iss219_mech_c7_sink_area_confirm": ("mech.yaml",
        "★**__Q__** ⇒ ★**整机阶段再说 (★本条不拍·★随结构侧一起走·★不卡 demo 板★)** ★ ⇒ ★**依据**: ★**老板 12-03 01:43「结构相关全部放开·不阻塞主线」⇒ "
        "整机散热两问 (★集热面面积能不能做到 3600 mm² + 集热面做什么材质★) 跟着整机结构走** ★ ⇒ ★**且主约束是 43°C 皮肤红线 (★不是 demo 板★)** ★\n\n"
        "★**事实不变 (★不改本条★)★**: ★**demo 板阶段不做集热面尺寸/材质定案; 本条保持待整机阶段** ★ ⇒ ★**⇒ 老板侧【待拍板面】本条已摘掉 (★不再是「等老板拍」·而是「等整机阶段条件齐」★)** ★ ⇒ 项目总工代录" .replace("__Q__", Q)),

    "iss222_mech_c7b_sink_is_metal_not_print": ("mech.yaml",
        "★**__Q__** ⇒ ★**整机阶段再说 (★本条不拍·★随结构侧一起走·★不卡 demo 板★)** ★ ⇒ ★**依据同 `iss219_mech_c7_sink_area_confirm`: 老板 12-03 01:43「结构相关全部放开·不阻塞主线」+ 主约束是 43°C 皮肤红线 (★不是 demo 板★)** ★\n\n"
        "★**事实不变 (★不改本条★)★**: ★**集热面材质 (金属件 vs 打印件) 在 demo 板阶段不定案** ★ ⇒ ★**⇒ 老板侧【待拍板面】本条已摘掉 (★等整机阶段条件齐★)** ★ ⇒ 项目总工代录" .replace("__Q__", Q)),
}

# ══════════════════════════════════════════════════════════════════════
# ② pm.yaml interface_claims (跨模块取值/授权登记 · 不是 need 的答复)
# ══════════════════════════════════════════════════════════════════════
CLAIMS = {
    "iss134_waveguide_route_b_and_fov_30deg": {
        "value": "波导归属 = B (瑞声×Dispelix·公开几何) · 镜框参数化占位 = 卡槽 + 可换压框 · FOV 目标 = 30° 档 · 眼盒 A_e ≤ 62 mm² 作选型硬前置 (超限即判不可选)",
        "note": "★老板 2026-12-03 23:51「7条按建议默认值走」⇒ 单子 = state/DECISION_REQUEST_2026-12-03_2315.md §1 第 2 条 · "
                "★[推算] 依据 = 公开波导 20–30°(D) vs D3 口径 120° 对角差一个量级 + 公开在售眼盒全部超限 (120 mm² 超 1.94× / 150 mm² 超 2.42×) · "
                "★**边界: 只定归属/占位形态/FOV 档, 不锁型号·不下单·不询价·外发一律不做** ★",
    },
    "iss060_sol_a_pack_revision_v1": {
        "value": "解 A 收口 = 隔热层局部化 + 电池段单件箱形 (前后名义 0.95mm / 最坏 0.65mm · 三条全部 ≥ 2×公差 0.60) · 镜腿仍 7.30mm 不动 · "
                 "打印包按 §6 修订清单重出 (电池槽 4.90→4.75 非对称 + 加 0.8 顶板 + 配作孔 ⌀2.0→2.4 + 走线槽移到电芯上方) · 非对称方向 = 厚度向",
        "note": "★老板 2026-12-03 23:51「7条按建议默认值走」⇒ 单子 = DECISION_REQUEST §1 第 3 条 (ISS-060) · "
                "★[推算] 依据 = 解 A 名义/最坏厚度余量算 (0.95/0.65 ≥ 2×0.60 公差) + 7.30mm 镜腿净空链 · "
                "★**动作方 = mech-lead (打印包重出)·不在板那一趟范围·不在本裁定内做** ★ · "
                "★**与 pm.yaml 既有答案 `reva_stl_regen`(46/46) 与 `reva_asym_direction`(厚度Y向) 一致·不冲突** ★",
    },
    "iss041_demo_test_equipment_authorization": {
        "value": "授权登记 (仅登记·不落采购单): ① 数显卡尺 + 千分尺 (解锁 M-PRINT/M-FIT/M-WEIGHT 三格 ⇒ G2 少 3 项) ② 一块 RK3572 板/模组 (FET3572-C 在售) + 电源表/电流探头 (解锁 M-NPU/M-E2E/M-POWER/M-BATT) · "
                 "光机主观验收 M-DIZZY 走 0 成本方案 · 热电偶/假皮肤不采购 (老板 11-04 已定 demo 板不考虑温度) · 金额待老板给",
        "note": "★老板 2026-12-03 23:51「7条按建议默认值走」⇒ 单子 = DECISION_REQUEST §1 第 5 条 (ISS-041) · "
                "★**边界: 零采购单·零外发 (★老板 11-11 19:31 + 11-12 02:02「不再发信·全靠自己查资料」★)·金额待老板给·执行由老板本人或另行授权** ★ · "
                "★**ISS-041 的 status 保持 open (★真红不许被签核淹没: G3 那一关在东西到手前仍不可判通过·剩余阻塞 = 金额 + 执行★)** ★",
    },
}

# ══════════════════════════════════════════════════════════════════════
# ③ issue_log 更新 (★只许动 status/note/fix_ref 三个字段★)
# ══════════════════════════════════════════════════════════════════════
ISSUE_UPDATES = {
    "ISS-038": {
        "status": "closed",
        "fix_ref": "老板 2026-12-03 23:51 裁定 (DECISION_REQUEST_2026-12-03_2315.md §1 第 4 条) + pm.yaml claims/iss134_waveguide_route_b_and_fov_30deg 同批落",
        "note": (
            "\n\n★2026-12-03 23:51 老板拍板 (★原话「7条待我拍板的按照建议的默认值走」·★建议默认值 = 【不加第 4 个总工】·项目总工代录★)★:\n"
            "★**工业设计 (ID/CMF/佩戴舒适度) 第 4 个总工 = 不加** ★ ⇒ ★**首个样机的 ID/CMF 用现成件 + 结构侧给佩戴尺寸约束即可** ★ "
            "⇒ ★**第 4 个 agent 会稀释三个总工的产能 ⇒ 不设** ★ ⇒ ★**佩戴舒适度的【可测判据】已同批在 B 组 8 条定稿 (★见 `proto_wear_criteria` / `mech_mat_nose_pad_criteria` 两条答复·★B4 一次性窗口·★6 步采集顺序已定★)** ★ ⇒ "
            "★**事实不变 (★不改本条★)★**: ★**整机阶段若需要 CMF/ID 单独立项, 到时再开** ★ ⇒ ★**本条自此不再占老板待办位** ★"
        ),
    },
    "ISS-060": {
        "status": "closed",
        "fix_ref": "老板 2026-12-03 23:51 裁定 (DECISION_REQUEST_2026-12-03_2315.md §1 第 3 条) + pm.yaml claims/iss060_sol_a_pack_revision_v1",
        "note": (
            "\n\n★2026-12-03 23:51 老板拍板 (★原话「7条待我拍板的按照建议的默认值走」·★建议默认值 = 【走解 A】·项目总工代录★)★:\n"
            "★**产品件三条几何 = 走解 A** ★ ⇒ ★**① 压垫吸收量零余量 ⇒ 隔热层局部化 + 电池段单件箱形 (★前后名义 0.95mm / 最坏 0.65mm·★三条全部 ≥ 2×公差 0.60 ✅★)** ★ "
            "⇒ ★**② 非对称方向 ⇒ 厚度向 (★与 pm.yaml 既有答案 `reva_asym_direction` = 厚度Y向 一致★)** ★ ⇒ ★**③ 压垫槽区板厚 < FDM 最小壁 ⇒ 由电池段单件箱形消除 (★镜腿仍 7.30mm 不动★)** ★ ⇒ "
            "★**打印包按 §6 修订清单重出: 电池槽 4.90→4.75 非对称 + 加 0.8 顶板 + 配作孔 ⌀2.0→2.4 + 走线槽移到电芯上方** ★ ⇒ "
            "★**动作方 = mech-lead (打印包重出·★不在板那一趟范围·★本裁定只定规格口径·不代做★)** ★ ⇒ "
            "★**★「打印包转绿 ≠ 解 A 收口」·解 A 以本条为准** ★"
        ),
    },
    "ISS-063": {
        "status": "closed",
        "fix_ref": "老板 2026-12-03 23:51 裁定 (DECISION_REQUEST_2026-12-03_2315.md §1 第 2 条) + pm.yaml claims/iss134_waveguide_route_b_and_fov_30deg",
        "note": (
            "\n\n★2026-12-03 23:51 老板拍板 (★原话「7条待我拍板的按照建议的默认值走」·★建议默认值 = 【FOV 目标收到 30° 档】·项目总工代录★)★:\n"
            "★**显示端 120° → 30° 的映射口径 = 走 30° 档** ★ ⇒ ★**120° 这个卖点对用户【不可见】(★公开波导只有 20–30° (D)·与我们 D3 口径 120° 对角差一个量级★) ⇒ 整机目标 FOV 收到 30°** ★ ⇒ "
            "★**波导归属 = 方案 B (瑞声×Dispelix·公开几何·卡槽 + 可换压框做镜框参数化占位)·眼盒 A_e ≤ 62 mm² 作选型硬前置** ★ ⇒ "
            "★**★边界: 只定口径·不锁型号·不下单·不询价·外发一律不做** ★ ⇒ ★**⇒ 光学舱占位件可以按 30° 档出了 (★11-02「方案变了全部重算」的历史不再重演★)** ★"
        ),
    },
    "ISS-106": {
        "status": "closed",
        "fix_ref": "老板 2026-12-03 23:51 裁定 (DECISION_REQUEST_2026-12-03_2315.md §1 第 6 条) · 老板 11-11 19:31 + 11-12 02:02 指示",
        "note": (
            "\n\n★2026-12-03 23:51 老板拍板 (★原话「7条待我拍板的按照建议的默认值走」·★建议默认值 = 【先不发】·项目总工代录★)★:\n"
            "★**经酷芯微代理转达询件 = 先不发** ★ ⇒ ★**理由: 老板 11-11 19:31 + 11-12 02:02 两条指示「不再发信·全靠自己查资料」⇒ 代理转达属外发** ★ ⇒ "
            "★**代理信 + 3 份可转发附件仍在盘 (`state/outbox/` + `state/outbox/attach/`)·附件里的数字全部实时读网表/BOM·★抬头「待批准」保留·真要发时我先摘掉抬头** ★ ⇒ "
            "★**★要发需老板另给一句明确授权 (★本条不构成授权★)·本轮零外发** ★ ⇒ ★**⇒ 本条自此不再占老板待办位** ★"
        ),
    },
    "ISS-041": {
        "status": "open",   # ★保持 open: G3 在东西到手前仍不可判通过 (★真红不许被签核淹没★)
        "fix_ref": "老板 2026-12-03 23:51 裁定 (DECISION_REQUEST_2026-12-03_2315.md §1 第 5 条) + pm.yaml claims/iss041_demo_test_equipment_authorization",
        "note": (
            "\n\n★2026-12-03 23:51 老板拍板 (★原话「7条待我拍板的按照建议的默认值走」·★建议默认值 = 【只买两样】·项目总工代录★)★:\n"
            "★**demo 板测试条件 = 只买两样**: ★**① 数显卡尺 + 千分尺 (★唯一必买·解锁 M-PRINT/M-FIT/M-WEIGHT 三格 ⇒ G2 少 3 项★)·② 一块 RK3572 板/模组 (FET3572-C 在售) + 电源表/电流探头 (★解锁 M-NPU/M-E2E/M-POWER/M-BATT★)** ★ "
            "⇒ ★**光机主观验收 M-DIZZY 走 0 成本方案** ★ ⇒ ★**热电偶/假皮肤不采购 (★老板 11-04 已定 demo 板不考虑温度·不再提★)** ★\n\n"
            "★**★只登记授权·不落采购单·不外发 (★老板 11-11 + 11-12「不再发信」·金额待老板给·执行由老板本人或另行授权★)** ★ ⇒ "
            "★**★status 保持 open (★真红不许被签核淹没: 东西没到手 ⇒ G3 那一关仍不可判通过·剩余阻塞 = ① 金额 ② 执行·★只差这两步·★已从「拍板面」摘掉·变成「执行面」★)** ★"
        ),
    },
}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def r18_guard(paths):
    """★R18 守卫: 60 秒内被改过 ⇒ 停手 (★并发写者会互相覆盖★)★"""
    now = time.time()
    for p in paths:
        if not os.path.exists(p):
            continue
        age = now - os.stat(p).st_mtime
        if age < 60:
            raise SystemExit("★R18 守卫命中: %s 在 %.0f 秒前被改过 ⇒ 停手" % (p, age))


def section_end(lines, sec):
    """段尾 = 下一个顶层键行"""
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith(sec + ":"):
            start = i
            break
    if start is None:
        raise SystemExit("★找不到段 %s ⇒ 中止" % sec)
    end = start + 1
    while end < len(lines) and not re.match(r"^[A-Za-z_][A-Za-z0-9_]*:", lines[end]):
        end += 1
    if end == start + 1:
        raise SystemExit("★段 %s 是空的 ⇒ 中止" % sec)
    return start, end


def insert_into_section(lines, sec, entry):
    start, end = section_end(lines, sec)
    last = max(i for i in range(start + 1, end) if lines[i].strip())
    return lines[:last + 1] + [entry] + lines[last + 1:]


def main():
    import yaml
    print("=" * 96)
    print("★ main 代录 · 老板 2026-12-03 23:51「7条待我拍板的按照建议的默认值走」")
    print("=" * 96)
    fp_before = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    print("[0] 板三证 (前) = md5 %s · size %d · mtime_ns %d" % fp_before)

    targets = [PM, ISSUE_LOG, DRAFT_B, ONEPAGER]
    r18_guard(targets)
    print("[1] R18 守卫通过 (★4 个落点 60 秒内均未被改★)")

    for p in targets:
        shutil.copy2(p, "%s.bak_%s_main_land_boss_7" % (p, STAMP))
    print("[2] 备份 4 个落点 (★名字带秒+pid★)")

    # ────────── ③ pm.yaml: answers + claims (行级插入·不重排·不重排版) ──────────
    pml = open(PM, encoding="utf-8").read().splitlines(keepends=True)
    pm_before = yaml.safe_load("".join(pml))
    dup = [a.get("key") for a in (pm_before.get("answers") or [])
           if a.get("key") in ANSWERS]
    if dup:
        raise SystemExit("★pm.yaml answers 已有同 key %s ⇒ 同 key 双答案 ⇒ 中止" % dup)
    dupc = [c.get("key") for c in (pm_before.get("interface_claims") or [])
            if c.get("key") in CLAIMS]
    if dupc:
        raise SystemExit("★pm.yaml interface_claims 已有同 key %s ⇒ 中止" % dupc)

    for key, (req_frag, text) in ANSWERS.items():
        entry = ("- key: %s\n  to: %s\n  value: %s\n  ref: %s\n"
                 % (key, req_frag[:-5], json.dumps(text, ensure_ascii=False),
                    json.dumps(REF, ensure_ascii=False)))
        pml = insert_into_section(pml, "answers", entry)
    print("[3] pm.yaml answers 插 %d 条 (★need.to == main ⇒ 通道按 need.to 选★)" % len(ANSWERS))

    for key, cv in CLAIMS.items():
        entry = ("- key: %s\n  value: %s\n  note: %s\n"
                 % (key, json.dumps(cv["value"], ensure_ascii=False),
                    json.dumps(cv["note"], ensure_ascii=False)))
        pml = insert_into_section(pml, "interface_claims", entry)
    print("[4] pm.yaml interface_claims 插 %d 条 (★跨模块取值 + 采购授权登记★)" % len(CLAIMS))

    pm_after = yaml.safe_load("".join(pml))
    if set(pm_before.keys()) != set(pm_after.keys()):
        raise SystemExit("★pm.yaml 顶层键变了 ⇒ 中止")
    for sec in set(list(pm_before.keys()) + list(pm_after.keys())):
        if sec in ("answers", "interface_claims"):
            continue
        if pm_before.get(sec) != pm_after.get(sec):
            raise SystemExit("★pm.yaml 的 %s 段被改 (只许改 answers/interface_claims) ⇒ 中止" % sec)
    for sec, new_keys in (("answers", set(ANSWERS)), ("interface_claims", set(CLAIMS))):
        bl = {(x.get("key")): x for x in (pm_before.get(sec) or []) if isinstance(x, dict)}
        al = {(x.get("key")): x for x in (pm_after.get(sec) or []) if isinstance(x, dict)}
        if set(al) - set(bl) != new_keys:
            raise SystemExit("★pm.yaml[%s] 新增 key 集合不符 ⇒ 中止" % sec)
        if set(bl) - set(al):
            raise SystemExit("★pm.yaml[%s] 有 key 消失 ⇒ 中止" % sec)
        for k in bl:
            if bl[k] != al[k]:
                raise SystemExit("★pm.yaml[%s] 既有条目 %s 被改 ⇒ 中止" % (sec, k))
    print("[5] pm.yaml 自证: 只有本轮 %d 条答案 + %d 条 claim 是新的·其余逐条未变" % (len(ANSWERS), len(CLAIMS)))

    # ────────── ④ issue_log: 5 条 (yaml round-trip + 语义对拍) ──────────
    il_old_text = open(ISSUE_LOG, encoding="utf-8").read()
    il_old = yaml.safe_load(il_old_text)
    il = yaml.safe_load(il_old_text)
    items = il["issues"] if isinstance(il, dict) and "issues" in il else il
    # ★★自证必须拿【改动前的快照】比 (★★踩过: 拿已改过的 items 比 ⇒ 恒等于 ⇒ 变了一个字都测不出来★★)★
    import copy
    orig_items = copy.deepcopy(items)
    by = {x.get("id"): x for x in items if isinstance(x, dict)}
    missing = [k for k in ISSUE_UPDATES if k not in by]
    if missing:
        raise SystemExit("★issue_log 里找不到 %s ⇒ 中止" % missing)
    for iid, upd in ISSUE_UPDATES.items():
        it = by[iid]
        old_note = str(it.get("note") or "")
        new_note = old_note + upd["note"]
        if not new_note.startswith(old_note):
            raise SystemExit("★%s 的 note 不是追加式 ⇒ 中止" % iid)
        if "status" in upd:
            it["status"] = upd["status"]
        if "fix_ref" in upd:
            it["fix_ref"] = upd["fix_ref"]
        it["note"] = new_note
    il_out = yaml.safe_dump(il, allow_unicode=True, sort_keys=False, width=100000)
    il_check = yaml.safe_load(il_out)
    new_items = il_check["issues"] if isinstance(il_check, dict) and "issues" in il_check else il_check
    if len(new_items) != len(items):
        raise SystemExit("★issue_log 条数变了 (%d → %d) ⇒ 中止" % (len(items), len(new_items)))
    changed = set()
    for o_, n_ in zip(orig_items, new_items):
        if o_ == n_:
            continue
        changed.add(o_.get("id"))
        diff = {k for k in set(list(o_.keys()) + list(n_.keys()))
                if o_.get(k) != n_.get(k)}
        if not diff <= {"status", "note", "fix_ref"}:
            raise SystemExit("★%s 多了不该改的字段 %s ⇒ 中止" % (o_.get("id"), diff))
        if not str(n_.get("note") or "").startswith(str(o_.get("note") or "")):
            raise SystemExit("★%s 的 note 不是追加式 ⇒ 中止" % o_.get("id"))
    if changed != set(ISSUE_UPDATES):
        raise SystemExit("★issue_log 变的条目集合不符: %s ⇒ 中止" % sorted(changed))
    print("[6] issue_log 自证: 只有 %s 5 条变了 (★且只动 status/note/fix_ref·note 追加式★)" % sorted(changed))

    # ────────── ⑤ 两页追加 (老内容逐行是新内容的前缀) ──────────
    draft_old = open(DRAFT_B, encoding="utf-8").read()
    draft_add = (
        "\n\n---\n\n## ★★§5 · 【2026-12-03 23:51 老板已拍板】B 组按草案 v1 落 (★追加式·★上面 §1~§4 老字一字未删★)★★\n\n"
        "> ★**老板原话 (★逐字★)**: 「7条待我拍板的按照建议的默认值走」 ⇒ ★**本组 (B 组 2 条) = 按草案 v1 落** ★\n"
        "> ★**落点**: ★`state/fragments/pm.yaml` answers ×2 (`proto_wear_criteria` / `mech_mat_nose_pad_criteria`) · ★"
        "台账 ISS-038 / ISS-041 / ISS-060 / ISS-063 / ISS-106 同批落 · ★一页纸 `DECISION_ONE_PAGER_2026-11-22.md` 追加决策记录 ★\n\n"
        "★**判据定稿 (★8 条·★证据等级逐条标★)★**:\n\n"
        "| # | 判据 | 定稿值 | 证据等级 |\n|---|---|---|---|\n"
        "| 1 | 夹持力 (单侧) | 3.0–10.0 N 区间 + 工作带 3.0–8.0 N/侧 + 「不低于首台基线 −10%」相对判据 | [0数据·无标准值] |\n"
        "| 2 | 配重分布 | 鼻梁承托占比 p ≤ 40% + 整机 M 必须在 30–40 g 目标带内 (超重不豁免) | [推算] |\n"
        "| 3 | 鼻托接触面积 | ≥ 250 mm² (合计) | **[官方] ISO 12870:2016 A.6** |\n"
        "| 4 | 鼻梁接触压强 | ≤ 15 g/cm² (≈1.47 kPa) | [第三方·定性] |\n"
        "| 5 | 压痕/压痛 | ≤ 2 级 + 佩戴 30 min 后无可见红印、无压痛 | [工程常识·无标准] |\n"
        "| 6 | 鼻托法向力 | 1.0–2.5 N (可调范围 0.5–3.0 N·B4 必须记调节档位) | [工程常识·无标准] |\n"
        "| 7 | 镜腿压力分布 | 单点峰值占比 ≤ 60% + 左右压痕面积差 ≤ 15% + 单垫压痕面积 ≥ 100 mm² | [工程常识·无标准] |\n"
        "| 8 | 佩戴稳定 + 可佩戴时长 | 连续 ≥ 2.0 h 不下滑不移位 + 动作后位移 ≤ 5.0 mm + 鼻托不下滑 | [工程常识·无标准] |\n\n"
        "★**采集顺序 (★B4 当天 1 台 1 次窗口·6 步必须连着采★)★**: 称重 (M / m_nose / m_ear) → 上架测鼻托力+压感纸 → 下滑临界力 → 动作稳定性 → "
        "★**30 min 复读**★ → 连续佩戴 2 h ★\n\n"
        "★**纪律**: ★**第 3/4 步的原始读数必须原样记录 (不许只记「合格/不合格」·后续改版靠基线 −10% 回归)** ★\n\n"
        "★**边界三条 (★随裁定一起落★)★**: ① ★**只有【鼻托接触面积 ≥250 mm²】有官方标准出处·其余 7 条是工程常用口径 + 仓内既有目标 (30–40 g) 的推导值** ★ "
        "② ★**仓内 triage 页引的标准号 (ISO 12845) 是错的·正确的是 ISO 12870:2016 ⇒ 那两处引用待 mech-lead 订正** ★ "
        "③ ★**B4 是一次性窗口 ⇒ 这 8 条判据必须在 B4 前定死·否则整项作废** ★\n"
    )
    draft_new = draft_old + draft_add
    if not draft_new.startswith(draft_old):
        raise SystemExit("★DRAFT_B 不是追加式 ⇒ 中止")

    one_old = open(ONEPAGER, encoding="utf-8").read()
    one_add = (
        "\n\n---\n\n## ★★㉝ 【2026-12-03 23:51 老板拍板】7 条待拍板项全部按建议默认值落 (★追加式·★老字一字未删★)★★\n\n"
        "> ★**老板原话 (★逐字★)**: 「7条待我拍板的按照建议的默认值走」 ⇒ ★**单子 = `state/DECISION_REQUEST_2026-12-03_2315.md` §1 (★每条带建议默认值 + 证据等级 + 不拍的后果★)** ★\n\n"
        "| # | 事项 | 裁定 | 落点 | 证据等级 |\n|---|---|---|---|---|\n"
        "| ① | B 组 2 条 (夹持力/配重/鼻托面积/压强/压痕/鼻托法向力/镜腿压力/佩戴稳定+时长) | ★**按草案 v1 落 (8 条原值)** ★ | pm.yaml answers ×2 · 草案页 §5 · ISS-038 | [官方] ISO 12870:2016 A.6 (面积) + 其余 7 条 [推算]/[第三方]/[工程常识] |\n"
        "| ② | 波导归属 + FOV 目标 + 眼盒面积 | ★**波导 B (瑞声×Dispelix·卡槽+可换压框占位) + FOV 30° 档 + 眼盒 A_e ≤ 62 mm² 作选型硬前置** ★ | pm.yaml answers ×2 + claim `iss134_waveguide_route_b_and_fov_30deg` · ISS-063 | [推算] (公开波导 20–30°(D) vs D3 120° 对角差一个量级; 公开在售眼盒全部超限 1.94×/2.42×) |\n"
        "| ③ | 产品件三条几何 (ISS-060) | ★**走解 A** (隔热层局部化 + 电池段单件箱形 0.95/0.65mm; 镜腿仍 7.30mm; 打印包按 §6 修订清单重出) ★ | claim `iss060_sol_a_pack_revision_v1` · ISS-060 | [推算] (余量 ≥ 2×公差 0.60) |\n"
        "| ④ | 要不要加第 4 个总工 (ID/CMF) (ISS-038) | ★**不加** (首个样机 ID/CMF 用现成件 + 结构侧给佩戴尺寸约束) ★ | ISS-038 closed · 佩戴判据已由 B 组 8 条定稿 | [推算] |\n"
        "| ⑤ | demo 板测试条件 (ISS-041) | ★**只买两样: 卡尺+千分尺 / RK3572 板+电源表·电流探头; M-DIZZY 走 0 成本; 热电偶/假皮肤不采购** ★ | claim `iss041_demo_test_equipment_authorization` · ISS-041 (★status 保持 open·剩余阻塞 = 金额 + 执行★) | [官方] (FET3572-C 在售) + [推算] (解锁格映射) |\n"
        "| ⑥ | 要不要经酷芯微代理转询件 (ISS-106) | ★**先不发** (11-11 + 11-12「不再发信」⇒ 代理转达属外发) ★ | ISS-106 closed (★要发需老板另给一句明确授权★) | [官方] (老板 11-11 19:31 + 11-12 02:02 指示) |\n"
        "| ⑦ | 整机散热两问 (iss219 集热面面积 3600 mm² / iss222 集热面材质) | ★**整机阶段再说** (12-03「结构相关全部放开」⇒ 随整机走; 主约束是 43°C 皮肤红线) ★ | pm.yaml answers ×2 | [官方] (老板 12-03 01:43 指示) |\n\n"
        "★**★这一拍之后的待拍板面 = 0 (★机器读数: `state/advance.py --json` 的 decisions 段 2 → 0·★闭环闸 `check_boss_decision_onepager_closure.py` 复刻同口径★)** ★\n\n"
        "★**★边界 (★随这一拍一起记下★)★**: ★**零外发 (★代理信抬头「待批准」保留·真要发再摘·要发需老板另给一句明确授权★)·零采购单 (★ISS-041 只登记授权·金额待老板给·执行由老板本人或另行授权★)·"
        "零写板 (★板三证跑前跑后逐字未变★)·未代老板拍任何桶值 (★C4 的 45 行桶值仍是老板 12-01 09:19 那一栏·本拍只摘这 7 条★)** ★"
    )
    one_new = one_old + one_add
    if not one_new.startswith(one_old):
        raise SystemExit("★一页纸不是追加式 ⇒ 中止")
    print("[7] 两页追加内容已构造 (★老内容逐行是新内容的前缀·追加式自证待写后复核★)")

    # ────────── ⑥ 落盘 (原子写) ──────────
    tmp_pm = PM + ".tmp_main"
    with open(tmp_pm, "w", encoding="utf-8") as f:
        f.writelines(pml)
    os.replace(tmp_pm, PM)
    tmp_il = ISSUE_LOG + ".tmp_main"
    with open(tmp_il, "w", encoding="utf-8") as f:
        f.write(il_out)
    os.replace(tmp_il, ISSUE_LOG)
    for path, newtext in ((DRAFT_B, draft_new), (ONEPAGER, one_new)):
        tmp = path + ".tmp_main"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(newtext)
        os.replace(tmp, path)
    print("[8] 4 个落点已原子落盘 (★tmp + os.replace★)")

    # ────────── ⑦ 写后回读自证 ──────────
    pm_read = yaml.safe_load(open(PM, encoding="utf-8"))
    ans_keys = {a.get("key") for a in (pm_read.get("answers") or [])}
    clm_keys = {c.get("key") for c in (pm_read.get("interface_claims") or [])}
    if not set(ANSWERS) <= ans_keys:
        raise SystemExit("★写后 pm.yaml answers 缺 key ⇒ 中止")
    if not set(CLAIMS) <= clm_keys:
        raise SystemExit("★写后 pm.yaml claims 缺 key ⇒ 中止")
    for k in set(ANSWERS) & ans_keys:
        pass
    # 同 key 双答案检查 (★落后再查一遍★)
    for k in ANSWERS:
        n = len([a for a in pm_read["answers"] if a.get("key") == k])
        if n != 1:
            raise SystemExit("★%s 写后有 %d 条答案 ⇒ 同 key 双答案 ⇒ 中止" % (k, n))
    il_read = yaml.safe_load(open(ISSUE_LOG, encoding="utf-8"))
    r_items = il_read["issues"] if isinstance(il_read, dict) and "issues" in il_read else il_read
    for iid, upd in ISSUE_UPDATES.items():
        got = next(x for x in r_items if x.get("id") == iid)
        if upd.get("status") and got.get("status") != upd["status"]:
            raise SystemExit("★%s 写后 status 不符 ⇒ 中止" % iid)
        if not str(got.get("note") or "").endswith(upd["note"]):
            raise SystemExit("★%s 写后 note 不符 ⇒ 中止" % iid)
    if not open(DRAFT_B, encoding="utf-8").read().startswith(draft_old):
        raise SystemExit("★DRAFT_B 写后老内容不在前缀 ⇒ 中止")
    if not open(ONEPAGER, encoding="utf-8").read().startswith(one_old):
        raise SystemExit("★一页纸写后老内容不在前缀 ⇒ 中止")
    print("[9] 写后回读自证全过 (★6 答案 + 3 claim + 5 issue + 2 页追加★)")

    fp_after = (md5(BOARD_REL), os.stat(BOARD_REL).st_size, os.stat(BOARD_REL).st_mtime_ns)
    if fp_after != fp_before:
        raise SystemExit("★板三证变了 ⇒ 中止")
    print("[10] 板三证逐字未变 (%s)" % fp_after[0])

    # ────────── ⑧ 复跑验收线 ──────────
    def run(cmd, t=900):
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=t)
        return p.returncode, (p.stdout or "") + (p.stderr or "")

    rc, o = run("python3 state/advance.py --json")
    try:
        dj = json.loads(o)
        dec = len(dj.get("decisions") or [])
    except Exception:
        dec = -1
    print("[11] advance.py --json ⇒ 待拍板 %s 条 (★期望 0·★落表前是 2★)" % dec)
    if dec != 0:
        raise SystemExit("★待拍板面不是 0 条 ⇒ 复盘 (★不签收本次落表★)")

    rc, o = run("python3 state/check_boss_decision_onepager_closure.py")
    last = [x for x in o.strip().splitlines() if x.strip()][-1] if o.strip() else ""
    print("[12] 闭环闸 rc=%s · %s" % (rc, last[:120]))
    if rc != 0:
        raise SystemExit("★闭环闸红 ⇒ 复盘")

    rc, o = run("python3 state/merge.py")
    print("[13] merge.py rc=%s" % rc)
    if rc != 0:
        raise SystemExit("★merge 红 ⇒ 复盘")
    rc, o = run("python3 state/gate_check.py")
    m = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", o)
    print("[14] gate_check.py rc=%s %s" % (rc, m.group(0) if m else ""))
    if rc != 0:
        raise SystemExit("★gate_check 红 ⇒ 复盘")
    rc, o = run("python3 state/issue_check.py")
    tail = [x for x in o.strip().splitlines() if x.strip()][-3:]
    print("[15] issue_check.py rc=%s · %s" % (rc, " | ".join(t.strip()[:70] for t in tail)))
    print("[16] 备份: *.bak_%s_main_land_boss_7" % STAMP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
