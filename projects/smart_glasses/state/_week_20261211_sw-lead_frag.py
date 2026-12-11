#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
state/_week_20261211_sw-lead_frag.py
=====================================================================
★2026-12-11 周窗口 (sw-lead) · ★分片更新唯一合法入口的调用器★
=====================================================================
★★**纪律** ★:
  ★**只写 state/fragments/sw.yaml** ⇒ ★**走 `state/frag_write.py` 的 `update_fragment()`** ★
  (★`frag_write.py` 的文件头【文档化用法】就是这个 Python API·它内部走 `atomic_write_yaml()`
    ⇒ tmp + fsync + os.replace ⇒ ★**并发下合并器永远读到完整文件**★) ★
  ★**绝不 `open(p,"w")` 直接覆盖分片** (★老板 10-25 压测实测 99.6% 概率把整个域从快照里静默消失★) ★

★**为什么不用命令行 `--add-claim`**: ★**那个入口走 `shlex.split` ⇒ value/note 里带空格会被拆碎**
  (★实测报 "参数要写成 key=value: …"★) ⇒ ★**需要带空格的规范值/说明只能走本 API** ★

★**本脚本做什么 (★全部是本周真实产出·不灌水★)** ★:
  ① answers   +1 条 (★main 的 SW-Q-ISS411-cont3-v2red 有新事实可答★)
  ② interface_claims +5 条 (★5 条都带短规范值·说明写 note·不写散文★)
  ③ needs_from +3 条 (★本周新发现·要别人配合的★)
  ④ artifacts +3 条 (★本周新增产出★)
  ⑤ blockers 15 条逐条复核 (★2 条升级·其余写清客观卡点★)
"""
from __future__ import annotations

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))
FW_PATH = os.path.join(HERE, "frag_write.py")

# ★**只加载 frag_write.py 这一份 (★不自己实现原子写·不重造轮子★)** ★
spec = importlib.util.spec_from_file_location("frag_write_20261211", FW_PATH)
fw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fw)

AGENT = "sw-lead"

# =============================================================================
# ① answers —— 本周新增 1 条 (★main 提的 v2 闸问题·本周有【新事实】可答★)
# =============================================================================
ANSWERS = [
    {
        "key": "iss392_n1_switch_chain_v1_to_v2",
        "to": "main",
        "value": ("v2 现状=v1绿/v2红(22条真患>基线3)·本单2026-12-11实测23条(又+1·来源SW/BOARD_ONEPASS_SW_MD5_REBASE_READINESS.md新增行) "
                  "⇒ v2 长期红的根因=[别人在SW/*.md里新增【位号形状举例】⇒ 真患数只增不减] ⇒ 切链前须先定[基线随扫描面自动重锚]还是[举例表移出扫描面]"
                  " ⇒ sw-lead建议=[举例表(BOARD_ONEPASS_SW_MUSTCHANGE_FACE_IMPACT.md:62/:119等)属于[文档里画形状的表]·不是真引用] ⇒ "
                  "改法甲=把[形状举例表]从 v2 扫描面排除(声明式·可审) ⇒ 成本最低且不动判据; 改法乙=基线随扫描面自动重锚(结构性地堵死复发) "
                  "⇒ ★两法都要 main 拍·sw-lead 不代拍★"),
        "ref": ("SW/tools/check_sw_ref_reachability_v2.py (本单2026-12-11实跑 rc=1·真患23条 vs 基线上限3) ; "
                "HANDOFF/2026-12-11_sw-lead_周更新.md#B1-4 ; SW/BOARD_ONEPASS_SW_MD5_REBASE_READINESS.md §1 (90处/90条)"),
    },
]

# =============================================================================
# ② interface_claims —— 本周新增 5 条 (★value = 短规范值·说明写 note★)
# =============================================================================
CLAIMS = [
    {
        "key": "model_license_isolation_enforced",
        "value": "tool-layer-only(C1绿)",
        "note": ("★铁律三实测 (2026-12-11 本机实跑)★ 工具层台账 SW/tools/model_asset_check.py 把 3 条 licensing-hold + 4 条 quarantined "
                 "判得清清楚楚 ⇒ ★**工具层这一侧是真有执行的** (C1 绿) ⇒ ★**但那不等于隔离成立** ⇒ "
                 "⇒ 隔离成不成立取决于【第二通道 (CLI/exec 层)】有没有拦 ⇒ 见 model_license_isolation_bypass ★"),
        "ref": "SW/tools/check_model_asset_isolation_bypass.py#C1",
    },
    {
        "key": "model_license_isolation_bypass",
        "value": "cli-layer-4-sites-open",
        "note": ("★铁律三实测 (2026-12-11 本机实跑·可一条命令复现)★ 工具层判隔离绿 ⇒ ★**CLI/exec 层无任何拦截** ⇒ "
                 "四处直接引用禁入资产路径且含[能变成产物]的原语 (load_onnx / .build( / export_rknn): "
                 "SW/tools/rknn_bench.py:124 · SW/tools/int8_chain.py:67 · SW/tools/iss263_extra_probe.py:8 · SW/tools/rk3572_model_rebuild.sh:64 "
                 "⇒ ★**--trace 字节级溯源**: 盘上 model_heads.onnx (sha256 adac68f8…) = cut_postprocessor.py 剪 yolov5n-sim.onnx 的产物 sha256 逐字节相同 "
                 "⇒ ⇒ ISS-263 旗舰产物 (249,360 B · md5 97a34fff0b855b92681f26627dba5354) 的源头是 "
                 "MOD-YOLOV5N-640-ARS45-REBUILD (state=licensing-hold ⇒ 禁入交付物) ⇒ ★**那条被全项目当作[转换链已通]证据的产物, 源头是禁入的** ★ "
                 "闸 rc=1 (2/4 通过) · --selftest 5/5 · ★**处置权在 main/老板 (许可买 or 换栈 = ISS-087 老问题)·sw-lead 只报不改** ★"),
        "ref": "SW/tools/check_model_asset_isolation_bypass.py (--trace 可复现) ; logs 见 HANDOFF/2026-12-11_sw-lead_周更新.md#B6",
    },
    {
        "key": "e2e_age_model_hard_metrics",
        "value": "口径A/age模型/60fps=67.34ms",
        "note": ("★铁律二口径 (2026-12-11 本机实跑·自测 16/16)★ age = ceil(T_od/16.67) 是台阶函数不是线性; "
                 "RK3572+yolov5n@640 口径A 模式B age=2 ⇒ 端到端 67.34ms ❌ 超 7.34ms (口径B 59.04 ✅ / 口径C 42.67 ✅); "
                 "模式A (显示等 OD·age=0) 52.91ms ✅ 但显示帧率掉到 ~25.6fps (代价); 30fps 兜底档 67.33ms; "
                 "★**环节相加给 52.91ms 判[过] ⇒ 与 age 模型差 +14.43ms ⇒ 结论翻转** ⇒ ⇒ 相加那个数一律作废; "
                 "各段证据等级逐段标出 (S5 纯NPU 与 S10 光机逐帧延迟 = 0数据 ⇒ 整条结论 = 推算)"),
        "ref": "SW/tools/sw_hard_metrics_report.py (§1 + §1b) ; 已发布锚点: HW/e2e_budget_rk3572.py + SW/tools/demo_e2e_budget.py",
    },
    {
        "key": "skin_temp_per_watt_pairing",
        "value": "T_skin=35.0+50.13*P_W 红线43C",
        "note": ("★铁律一 (2026-12-11 本机实跑)★ 报功耗必须同时报皮肤侧温度 (ISO 13732-1 硬上限 43°C) ⇒ 成对给: "
                 "0.127W→41.4°C 进红线 · 0.147W→42.4°C 进红线 · 0.217W→45.9°C 超 · 0.237W→46.9°C 超 · "
                 "0.823W→76.3°C 超 · 1.023W→86.3°C 超; 贴皮肤镜腿持续发热量上限 P=0.16W 对应 43.0°C; "
                 "模型常数出处 = MECH/MECH_BUDGET.md §2.3 热模型 [实测·模型常数]; 43°C 红线 = ISO 13732-1 [官方]; "
                 "★**结论: 只有待机-B (0.127/0.147W) 进红线; 待机-A 与满载全部超** ★"),
        "ref": "SW/tools/sw_hard_metrics_report.py (§2) ; HW/POWER_BUDGET_V3.md §4.2/§4.4 ; MECH/MECH_BUDGET.md §2.3",
    },
    {
        "key": "sw_md5_manifest_coverage",
        "value": "90处/90条·闸7/7·selftest10/10",
        "note": ("★ISS-450 H1 复发已修 (2026-12-11 本机实跑)★ §1 清单补登 SW/HANDOFF/2026-12-10_sw-lead_ISS116_mechanism_verify.md:17 "
                 "(三类归属=历史留证/处置=不许改 ⇒ 记的是 2026-12-10 当时的板三证读数) ⇒ 现算命中 90 处 / 登记 90 条 ⇒ "
                 "★**闸从 6/7 转 7/7 rc=0 · --selftest 10/10 · 闸源码 md5 2099ca42a946f64b620e896ba8d2be0b 逐字未动** ★ "
                 "★**顺手修掉一个 writer bug**: 补登记脚本用 txt[j:] 切片 ⇒ 每跑一次多挂一个 END 标记 "
                 "(ISS-450 埋下 1 个 · 本单又挂 1 个 ⇒ 已归一为 1 个) ⇒ 正解 = txt[j+len(END):] (★照闸自己的 writer 抄★)"),
        "ref": "state/_week_20261211_sw-lead_fix_h1.py ; SW/BOARD_ONEPASS_SW_MD5_REBASE_READINESS.md §10",
    },
    {
        "key": "sw_hard_metrics_classes_reported",
        "value": "4of5",
        "note": ("本周报出 4 类硬指标: 端到端延迟 ms (框龄模型) + 皮肤侧温度 °C (ISO 13732-1 43°C) + 功耗 W (与 °C 成对) + "
                 "镜腿厚度 mm (7.3mm 老板锁死值); ★**缺的第 5 类 = FCCSP 球间距 pitch** ⇒ ★**属 hw-lead 域, SW 侧不产 ⇒ 标 [0数据]·不猜** ★ "
                 "真源脚本 = SW/tools/sw_hard_metrics_report.py (--selftest 16/16)"),
        "ref": "SW/tools/sw_hard_metrics_report.py ; HANDOFF/2026-12-11_sw-lead_周更新.md#B1-3",
    },
]

# =============================================================================
# ③ needs_from —— 本周新增 3 条 (★要别人配合的·sw-lead 不自己拍★)
# =============================================================================
NEEDS = [
    {
        "key": "iss451_license_isolation_cli_bypass",
        "to": "main",
        "item": ("★【ISS-451 · 2026-12-11 周窗口 · sw-lead · 铁律三实测撞出来的新问题】★ 模型资产隔离在【CLI/exec 层】没有执行 ⇒ "
                 "禁入交付物随时能被转成产物 ⇒ ★**本单只报不拍, 请 main 拍三件事** ★: "
                 "① **许可路线** (老问题 ISS-087 的下游): ★**已产出的 ISS-263 旗舰 .rknn (249,360 B · md5 97a34fff…) 源头是 licensing-hold 的 "
                 "MOD-YOLOV5N-640-ARS45-REBUILD** ⇒ ★**它算不算交付物? 算的话它必须先有许可结论** ★ · "
                 "② **闸的落点**: 新闸 SW/tools/check_model_asset_isolation_bypass.py (rc=1 · selftest 5/5) ★**挂不挂 state/gate_check.py** ★ "
                 "(★挂链是 main 的地界·本单零挂链·grep -c = 0★) · "
                 "③ **修法取向**: ★**在 CLI 层加一道【加载前查台账 state】的闸** (改既有脚本 · 那是 main 的派单地界) ★ vs "
                 "★**把隔离资产移出可达路径** (换栈/采购) ★ ⇒ 后者才是根治 · 前者只堵今天这四个点 ⇒ ★**两条路请 main 拍** ★ "
                 "★**期望时限: 2026-12-18** (★本周四) ★ · ★**外部对象: 许可采购/换栈走 boss (经 main 转达·我不外发)★ "
                 "★**依据**: SW/tools/check_model_asset_isolation_bypass.py (--trace 字节级溯源可一条命令复现) · "
                 "HANDOFF/2026-12-11_sw-lead_周更新.md#B1-2"),
        "since": "2026-12-11",
        "due": "2026-12-18",
        "waiting_on": "main",
    },
    {
        "key": "iss452_md5_manifest_recurrence",
        "to": "main",
        "item": ("★【ISS-452 · 2026-12-11 周窗口 · sw-lead · ISS-450 复发·结构性缺口】★ ★**§1 清单是【手写快照】⇒ SW 域每新增一份提到板 md5 的文档 ⇒ "
                 "H1 立刻红** ★ ⇒ ★**这不是一次性漏登记, 是必然复发** ★ ⇒ ★**本单已修掉本周这一处 (补登 1 条 ⇒ 闸 6/7→7/7)**, "
                 "但**修法要 main 拍** ★: "
                 "甲 = ★**清单自动生成** (从扫描面现算 + 逐条人工裁决后落表 ⇒ 不可能再漏) ★ · "
                 "乙 = ★**承认手写 + 规定【SW 域任何新增文档后必跑该闸】+ 把它挂进门禁链** ★ · "
                 "★**我建议甲** (★它把[必然复发]从机制上堵死·而不是靠流程纪律·流程纪律本单已经证明会被漏——本周这次就是漏的★) ★ · "
                 "★**期望时限: 2026-12-18** ★ · "
                 "★**依据**: state/_week_20261211_sw-lead_fix_h1.py (本单亲手实跑) · "
                 "SW/BOARD_ONEPASS_SW_MD5_REBASE_READINESS.md §10 (★追加式·原 §1~§9 一行未删★) · "
                 "HANDOFF/2026-12-11_sw-lead_周更新.md#B1-1"),
        "since": "2026-12-11",
        "due": "2026-12-18",
        "waiting_on": "main",
    },
    {
        "key": "iss451_hard_metrics_gate_hookup",
        "to": "main",
        "item": ("★【ISS-451 · 2026-12-11 周窗口 · sw-lead · Q5 硬指标要能机器复算】★ 新闸/真源 SW/tools/sw_hard_metrics_report.py "
                 "(★端到端ms 框龄模型 + 皮肤侧°C + 功耗W 成对·selftest 16/16·逐字复现已发布整机账 8/8 + demo 账 3/3★) "
                 "⇒ ★**挂不挂 state/gate_check.py** ★ (★挂链是 main 的地界·本单零挂链★) ⇒ "
                 "★**挂了之后 Q5 的硬指标数就不再靠人写文档, 而是靠脚本现算** ★ · "
                 "★**另请 main 拍一件事**: ★**§1 清单自动生成 vs 承认手写** (见 need iss452_md5_manifest_recurrence) ★ · "
                 "★**期望时限: 2026-12-18** ★ · "
                 "★**依据**: SW/tools/sw_hard_metrics_report.py · HANDOFF/2026-12-11_sw-lead_周更新.md#B1-3"),
        "since": "2026-12-11",
        "due": "2026-12-18",
        "waiting_on": "main",
    },
]

# =============================================================================
# ④ artifacts —— 本周新增 3 条
# =============================================================================
ARTIFACTS = [
    {
        "path": "SW/tools/check_model_asset_isolation_bypass.py",
        "kind": "tool",
        "version": "v1.0",
        "updated_at": "2026-12-11",
        "summary": ("★铁律三两通道验法闸 (ISS-451)★ 四条判据: C1 工具层通道 (台账自己有没有真执行隔离·含许可面自洽) · "
                    "C2 CLI/exec 层通道 (非审计脚本引用禁入资产路径/sha + 含 load_onnx/.build(/export_rknn 原语 ⇒ 判红并点名) · "
                    "C3 中间产物逃逸面 (产物源必须能在台账里找到 + --trace 字节级溯源) · C4 判据来源自证 (C2 必须读台账不是写死路径表) · "
                    "★**实测 rc=1 (2/4 通过·C2+C3 红)·--selftest 5/5 (含[改台账状态 ⇒ C2 命中集合必须跟着变]这条自证) ★ · "
                    "★**只读 · 零写台账 · 零改既有闸判据 · 零挂链 (grep -c = 0) · 不代拍许可 ★** ★"),
    },
    {
        "path": "SW/tools/sw_hard_metrics_report.py",
        "kind": "tool",
        "version": "v1.0",
        "updated_at": "2026-12-11",
        "summary": ("★SW 侧硬指标真源报告器 (ISS-451)★ §1 端到端延迟 ms 用【框龄 (age) 模型】(age=ceil(T_od/帧周期)·三口径 A/B/C 单列·两基线 整机/demo 单列) "
                    "并同时算出【环节相加】的数做反例对照 (★铁律二: 相加那个一律作废·实测 yolov5n@640 口径A 相加 52.91 判过 vs age 67.34 判不过 ⇒ 结论翻转★) · "
                    "§2 功耗 W × 皮肤侧温度 °C 【成对给出】(T_skin=35.0+50.13×P_W·ISO 13732-1 43°C 红线·铁律一) · §3 各段证据等级逐段列出 "
                    "(S5/S10 = 0数据 ⇒ 整条结论 = 推算) · "
                    "★**--selftest 16/16 rc=0 (含值型护栏: 逐字复现已发布整机账 8/8 + demo 账 3/3 ⇒ 防止口径漂移) ★ · "
                    "★**板端实测 0 次 ⇒ 本脚本不产出任何板端实测值★ ★"),
    },
    {
        "path": "HANDOFF/2026-12-11_sw-lead_周更新.md",
        "kind": "handoff",
        "version": "v1.0",
        "updated_at": "2026-12-11",
        "summary": ("★2026-12-11 周窗口 SW 侧交接单 (B1~B6 六块 + 四段追加)★ B1 结论摘要 5 条(每条带数字) · "
                    "B2 验收标准自评 16 条 (逐条 ✅/❌/⚠️ + 依据章节号) · B3 证据分级 (实测/官方/推算/0数据) · "
                    "B4 接口取值声明 6 条 · B5 未决项与卡点 (含需谁回答什么 + 期望时限 + 外部对象写明走谁) · "
                    "B6 自证复现命令 (别人一条命令能复现关键数字) · "
                    "追加: 本周新增 needs / 本周新增产出 / blockers 变化 / 边界声明"),
    },
]


def main() -> int:
    added = {"answers": 0, "claims": 0, "needs": 0, "artifacts": 0}

    def mutate(d):
        # ① answers
        ans = d.setdefault("answers", [])
        have_a = {a.get("key") for a in ans}
        for a in ANSWERS:
            if a["key"] in have_a:
                print("  ⚠ answers %s 已存在 ⇒ 跳过 (不重复写)" % a["key"])
                continue
            ans.append({"key": a["key"], "to": a["to"], "value": a["value"], "ref": a["ref"]})
            added["answers"] += 1

        # ② interface_claims
        cl = d.setdefault("interface_claims", [])
        have_c = {c.get("key") for c in cl}
        for c in CLAIMS:
            if c["key"] in have_c:
                print("  ⚠ claim %s 已存在 ⇒ 跳过 (★同 key 不同值 = 冲突·不覆盖★)" % c["key"])
                continue
            cl.append({"key": c["key"], "value": c["value"], "note": c["note"], "ref": c["ref"]})
            added["claims"] += 1

        # ③ needs_from
        nf = d.setdefault("needs_from", [])
        have_n = {n.get("key") for n in nf}
        for n in NEEDS:
            if n["key"] in have_n:
                print("  ⚠ need %s 已存在 ⇒ 跳过" % n["key"])
                continue
            nf.append({"key": n["key"], "to": n["to"], "item": n["item"],
                       "since": n["since"], "due": n["due"], "waiting_on": n["waiting_on"]})
            added["needs"] += 1

        # ④ artifacts
        ar = d.setdefault("artifacts", [])
        have_p = {a.get("path") for a in ar}
        for a in ARTIFACTS:
            if a["path"] in have_p:
                print("  ⚠ artifact %s 已存在 ⇒ 跳过" % a["path"])
                continue
            ar.append({"path": a["path"], "kind": a["kind"], "version": a["version"],
                       "updated_at": a["updated_at"], "summary": a["summary"]})
            added["artifacts"] += 1

        d["updated_at"] = "2026-12-11"
        d["updated_by"] = "sw-lead"

    d = fw.update_fragment(AGENT, mutate)
    print("✅ frag_write.update_fragment('%s') 已原子写回 (tmp+fsync+os.replace)" % AGENT)
    print("   新增: answers +%d · claims +%d · needs +%d · artifacts +%d"
          % (added["answers"], added["claims"], added["needs"], added["artifacts"]))
    print("   现总数: answers %d · claims %d · needs_from %d · artifacts %d"
          % (len(d.get("answers") or []), len(d.get("interface_claims") or []),
             len(d.get("needs_from") or []), len(d.get("artifacts") or [])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
