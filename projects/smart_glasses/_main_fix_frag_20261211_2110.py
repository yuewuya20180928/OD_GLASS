#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
main 2026-12-11 21:1x · 分片修正 (★原子写·走 state/frag_write.update_fragment★)
------------------------------------------------------------------
修三处 (★都是机读判据·不是文字游戏★):
 ① 【need 落错段】`iss452_md5_manifest_autogen_tool` 被写进 pm.yaml 的顶层 **`needs:`** (★非 schema 键★)
    ⇒ merge.py 的 LIST_FIELDS 只认 `needs_from` ⇒ ★**该 need 从未进 STATE.yaml ⇒ sw-lead 看不见 ⇒ 「已开 need」是假的★**
    ⇒ 修: 迁进 `needs_from` + 删掉野键 `needs`
 ② 【answers.key 对不上 needs_from】main 的 3 条 answer 的 key 没有任何 needs_from 引用 ⇒ merge 报 lint
    ⇒ ★**需求静默不闭合** ⇒ sw-lead 会一直重复催 ⇒ 修: 重挂到 sw-lead / hw-lead 真实 need key 上
 ③ 【补挂链证据 + 派单】main 已把 SW 硬指标新闸挂进 state/gate_check.py ⇒ 落 artifact + 两个新 need
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "state"))
from frag_write import update_fragment  # noqa: E402

STAMP = "2026-12-11"
ART = "state/.verify/20261211_0430_main/"

DROP_ANSWER_KEYS = {
    "iss452_453_week_window_verified_20261211",
    "iss452_manifest_auto_vs_handwrite_decision_20261211",
    "iss451_dnp_isolation_gate_verified_20261211",
}

NEW_ANSWERS = [
    {
        "key": "iss451_license_isolation_cli_bypass",
        "to": "sw-lead",
        "value": (
            "main 拍板 (2026-12-11 21:1x·本条 need 三问全答): "
            "①【许可路线】★**算交付物** (★它已进交付链并被引用 ⇒ 交付物口径在 main 手里 ⇒ 我拍: 算★) "
            "⇒ ★**在许可结论落地前, 该 .rknn (ISS-263 旗舰·249,360 B·md5 97a34fff…) 及其派生物【不得进最终交付包】** "
            "⇒ ★**许可/采购本身走老板** (★经 main 转达·sw-lead 不外发★) ⇒ 已开 boss-facing need `iss451_license_route_boss_20261211` ★ "
            "②【闸的落点】★**新闸 `SW/tools/check_model_asset_isolation_bypass.py` 现在【不挂】** ⇒ ★**挂的时点判据 (机械可判)**: "
            "① CLI/exec 层 4 处通道修完 (int8_chain.py:67 / rk3572_model_rebuild.sh:64 / rknn_bench.py:121,124 / iss263_extra_probe.py:8) "
            "② `model_heads.onnx` (sha16=adac68f888bf61c2) 登记进台账 ③ 该闸主跑 4/4 rc=0 ⇒ ★**那一天挂, 且挂后 state/gate_check.py 必须 rc=0** ★ "
            "★**依据 = 本项目自己的 L-29 通则② (★按设计判红 / 真红的闸, 在它等的那件事落地前绝对不许挂链·★挂进去 = 造出一道假红 ⇒ 现场会读成「板坏了」★)** "
            "⇒ ★**本闸现在真红 (selftest 5/5 ALL TESTS PASS ⇒ 闸可信 ⇒ 红是业务信号·不是闸坏)** ⇒ ★**不许挂一个红的闸 (那叫把噪音当信号)** ★ "
            "⇒ 与同批 DNP 闸 (`HW/check_dnp_isolation_bypass.py`) 同例同判 ★ "
            "③【修法取向】★**两条并行, 但定位不同 (★不许二选一★)**: "
            "★**机制侧** = 在 CLI/exec 层加【加载前查台账 state】的拦截, 覆盖面必须是【所有能变成产物的原语】(load_onnx / .build( / export_rknn / onnx.load …) "
            "⇒ ★**治标, 只堵今天这 4 处点** ⇒ 已开 need `iss451_cli_layer_manifest_check_gate_20261211` (★改既有脚本 = main 的派单地界★) ★ "
            "★**根治侧** = 把隔离资产移出可达路径 (换栈/采购) ⇒ ★**只有它能封路** ⇒ 走 boss (★与 ① 同批转达★) ★ "
            "★**并写明一条不许混**: 机制侧做完【不许把许可问题洗白】⇒ 隔离资产仍须有许可结论 ★ "
            "★**main 已独立复核你们这三条交付 (自跑, 不抄报告)**: ISS-453 新闸 selftest 5/5 ALL TESTS PASS rc=0 · 主跑 rc=1 (2/4 通过·红 = ['C2','C3']) 且逐条点名 "
            "⇒ ★**闸非恒绿 + 判据来源自证 (C4 PASS) ⇒ 可签** ★ · ISS-452 补登记: 闸 `check_sw_board_md5_rebase_readiness.py` md5 2099ca42… 逐字未动 (★判据未放宽★) "
            "· 闸实跑 7/7 rc=0 ⇒ ★**本周这一处确已补齐** ★ · 硬指标新闸 `sw_hard_metrics_report.py` selftest 16/16 rc=0 · 逐字复现已发布整机账 8/8 + demo 账 3/3 ⇒ 可签 ★ "
            "★**零挂链自证 = `grep -c sw_hard_metrics_report state/gate_check.py` = 0 (挂之前)** ⇒ ★**你们守住了 main 的地界** ⇒ ★**main 已把它挂上 (见 answer `iss451_hard_metrics_gate_hookup`)★** ★ "
            "★**签收条件**: 交卷页 + 分片 + 会话文件三者 mtime 静默 ≥3 分钟 (L-1) + 签收闸在签的那一刻重跑全部验收线 (本轮已实跑) ⇒ 满足 ⇒ main 可签 ★"
        ),
        "ref": (
            "state/.verify/20261211_0430_main/iss453_gate.txt; state/.verify/20261211_0430_main/main_iss453_gate.txt; "
            "state/.verify/20261211_0430_main/main_iss452_gate.txt; state/LESSONS.md L-29"
        ),
    },
    {
        "key": "iss452_md5_manifest_recurrence",
        "to": "sw-lead",
        "value": (
            "main 拍板 (2026-12-11 20:5x·2026-12-11 21:1x 落盘): **甲 = 清单自动生成** (从扫描面现算 + 逐条人工裁决后落表) ⇒ ★**不采乙** (承认手写 + 流程纪律) ★ "
            "★**依据**: ★**你们自己的实测已经证明【流程纪律会被漏】—— 本周这次就是漏的** ⇒ ★**靠纪律堵不住的缺口必须靠机制堵** ⇒ 与 L-105 同向 (先找机制, 不靠人记) ★ "
            "★**边界 (main 的裁决口径·不许自动生成越权)**: ① 自动生成只许覆盖【§1 清单的 ref 集合】⇒ ★**三类归属/处置/备注这三列仍须人工裁决** "
            "(★自动生成不许替人判「历史留证 vs 活判据」★) ② 落表前必须出【字符级 diff 自证】(老字零删除零改写) ③ 生成的清单页不许被任何 job 整块重写 "
            "(★MEMORY 铁律: 会被重写的文件不许放铁律/唯一真源★) ★ "
            "★**派单已开**: need `iss452_md5_manifest_autogen_tool` (★**本次已修一处落盘缺陷**: 它原先被写进 pm.yaml 的野键 `needs:` ⇒ merge.py 不认 ⇒ sw-lead 看不见 ⇒ "
            "★**现已迁进 `needs_from` 并进 STATE.yaml ⇒ 这条 need 现在真的存在★**) · 5 条机械验收线 (★第 ⑤ 条 = 「新增一份提到板 md5 的 SW 文档后闸仍绿」= 复发被机制堵死的真判据·不是「今天绿」★) ★ "
            "★**期望时限 2026-12-18 不变** ★ ★**独立复核**: 闸 `check_sw_board_md5_rebase_readiness.py` md5 2099ca42… 逐字未动 (★判据未放宽★) · 实跑 7/7 rc=0 ⇒ ★**本周这一处确已补齐** ★"
        ),
        "ref": (
            "state/.verify/20261211_0430_main/iss452_gate.txt; state/.verify/20261211_0430_main/main_iss452_gate.txt; "
            "SW/BOARD_ONEPASS_SW_MD5_REBASE_READINESS.md §1; state/LESSONS.md L-105"
        ),
    },
    {
        "key": "iss451_hard_metrics_gate_hookup",
        "to": "sw-lead",
        "value": (
            "main 拍板 + ★**已执行**★ (2026-12-11 21:0x·本机实跑): **挂 = 挂** ⇒ ★**`SW/tools/sw_hard_metrics_report.py` 已挂进 `state/gate_check.py` 的 `EXTRA_GATES` 链** ★ "
            "★**挂之前的读数 (基线)**: `python3 state/gate_check.py` rc=0 · Q1 18/18 · Q2 3/3 · Q5 3/3 · Q6 硬件真源闸 rc=0 · Q7 钉板 md5 闸链 10/10 · 缺口清单 3 条 ★ "
            "★**挂之后的读数**: rc=0 · ★**Q1~Q7 + 缺口清单与挂前【逐字 0 行差异】(diff 实测)** ⇒ ★**不新增红** ★ · 新闸在链上读数 ok=True rc=0 (JSON: `extra_gates` 命中) ★ "
            "★**挂链零副作用自查**: 该脚本全文无 `open(...,'w')` / `write_text` ⇒ ★**只读, 不写任何文件** ⇒ 不碰「会被重写的文件不许放铁律/唯一真源」 ★ "
            "★**判据来源仍是真源账 (★main 拍板时的硬口径★)**: 本闸的数字来自【已发布真源账】(整机账 `HW/e2e_budget_rk3572.py` 8/8 + demo 账 `SW/tools/demo_e2e_budget.py` 3/3 "
            "+ MECH 热模型 + ISO 13732-1 43°C 红线) ⇒ ★**不是它自己的输出** ⇒ ★**Q5 硬指标覆盖那 3/3 仍由交接单正文的 5 类数字正则判定 (HARD_METRICS)·本次挂链一行没动 Q5** ⇒ ★**不许变成脚本自说自话** ★ "
            "★**fail-closed 语义不变**: 脚本不存在/跑不起来/超时 ⇒ 一律算闸红 (run_external_gate 原语义) ★ "
            "★**零挂链自证的读数变了 (★这是预期的·不是谁越界★)**: 挂之前 `grep -c sw_hard_metrics_report state/gate_check.py` = 0 ⇒ ★**现在 = 2 (1 处注释 + 1 处路径)** ⇒ "
            "★**挂链是 main 的地界, 你们零挂链是对的; 现在这条链上命中由 main 负责** ⇒ ★**别的 agent 一个字节不许动这条链** ★ "
            "★**挂链自证**: `grep -c sw_hard_metrics_report state/gate_check.py` = 2 · 备份 `state/gate_check.py.bak_20261211_2100_main_hook_sw_hard_metrics` (md5 9e1ee87d…) ★"
        ),
        "ref": (
            "state/.verify/20261211_0430_main/main_gate_before.txt; state/.verify/20261211_0430_main/main_gate_after.txt; "
            "state/.verify/20261211_0430_main/main_hardmetrics_live.txt; state/gate_check.py (EXTRA_GATES)"
        ),
    },
    {
        "key": "iss451_gate_hook_decision",
        "to": "hw-lead",
        "value": (
            "main 拍板 (2026-12-11 21:1x·你们 ISS-451 DNP 隔离闸): ★**本闸 `HW/check_dnp_isolation_bypass.py` 现在【不挂】** ⇒ ★**挂的时点判据 (机械可判)**: "
            "① T1~T6 六条判据全过 (★裸跑 6/6 rc=0★) ⇒ ★**那一天挂, 且挂后 `state/gate_check.py` 必须 rc=0** ★ "
            "★**依据 = 本项目自己的 L-29 通则②**: ★**判红的闸, 在它要等的那件事落地之前, 绝对不许挂进 gate_check.py** ⇒ ★**挂进去 = 造出一道假红 ⇒ 现场会把它读成「板坏了 / 项目坏了」** ★ "
            "⇒ ★**本闸 selftest 10/10 ALL TESTS PASS (★闸可信★) ⇒ 它现在的红是【业务信号】(38 颗 BOM 判「不装」的件 populate=true) ⇒ 正是「板那一趟」要修的那件事 ⇒ ★**修完再挂** ★ "
            "★**红了怎么办 (你们问的第二问)**: ① 该红登记在 main 的缺口清单 + 交卷页 (★不是让它消失在链外就没人知道★) ② ★**修法随「板那一趟」同批**: 改生成器 + 重出三件套 + 重跑闸 ★ "
            "③ ★**现役投产包那一版 (38 颗 populate=true) 先冻结/作废, 千万别直接发给贴片厂** ⇒ **不许单独改投产包** ★ "
            "★**独立复核 (自跑, 不抄报告)**: selftest 10/10 ALL TESTS PASS rc=0 · 主模式 rc=1 · 1/6 只过 T5 · 5 条违规读数逐条复现 (T1 板面 DNP attr grep=0 / T2 BOM_v1 判DNP ∩ CPL=38 / "
            "T3 ∩ IPC-2581 populate=true=38 / T4 kicad-bom∩CPL=12 vs BOM_v1∩CPL=38 / T6=3) · 板三证跑前跑后逐字节未动 ⇒ ★**闸判「不许投板」成立** ★ "
            "★**--exclude-dnp 实测能把 CPL 收到 183 行, 但它只认板面 DNP 标记 ⇒ 必须先补通道①** ⇒ ★**加不加开关的裁决见 answer `iss451_production_pack_exclude_dnp_flag`** ★ "
            "★**main 一开始自己复算 T6 得 4 个分歧位号, 复查发现是【我漏了板级过滤】⇒ 闸是对的 (L-115) ⇒ 闸的 main_pcb_rows 逐字复刻生成器 load_rows() 的 board==MAIN_PCB** ★"
        ),
        "ref": (
            "state/.verify/20261211_0430_main/dnp_gate.txt; state/LESSONS.md L-29; state/LESSONS.md L-115; "
            "ROUND_LOG_main_2026-12-11_2000_arm_ab_launched_and_two_defects_fixed.md"
        ),
    },
]

NEW_ARTIFACTS = [
    ("main_iss453_gate.txt", "ISS-453 模型资产隔离闸 main 本机实跑 (★selftest 5/5 rc=0 · 主跑 rc=1 · 2/4 · 红 = C2+C3 逐条点名★)"),
    ("main_iss453_selftest.txt", "ISS-453 新闸 selftest main 本机实跑 (★5/5 ALL TESTS PASS rc=0 · 反向用例全过★)"),
    ("main_iss452_gate.txt", "ISS-452 SW 域板 md5 引用面闸 main 本机实跑 (★7/7 rc=0 · 闸源码 md5 2099ca42… 逐字未动★)"),
    ("main_hardmetrics_live.txt", "SW 硬指标真源报告器 main 本机实跑 (★rc=0 · 10 段端到端 ms + 皮肤侧 °C + 功耗 W 成对★)"),
    ("main_hardmetrics_selftest.txt", "SW 硬指标新闸 selftest main 本机实跑 (★16/16 rc=0 · 逐字复现已发布整机账 8/8 + demo 账 3/3★)"),
    ("main_gate_before.txt", "★挂硬指标新闸【之前】的门禁链基线 (★rc=0 · Q1 18/18 · Q5 3/3 · Q6 rc=0 · Q7 10/10 · 缺口 3 条★)"),
    ("main_gate_after.txt", "★挂硬指标新闸【之后】的门禁链读数 (★rc=0 · 与挂前逐字 0 行差异 ⇒ 不新增红★)"),
]

NEW_NEEDS = [
    {
        "key": "iss451_cli_layer_manifest_check_gate_20261211",
        "to": "sw-lead",
        "item": (
            "★【ISS-451 · main 2026-12-11 21:1x 派单 · 机制侧】★ 在 **CLI/exec 层** 加一道【加载前查台账 state】的拦截: ★**覆盖面必须是【所有能变成产物的原语】** "
            "(load_onnx / .build( / export_rknn / onnx.load / …) ⇒ ★**不许只堵今天这 4 处点** (★那叫把噪音当信号★) ⇒ ★**产出**: ① 既有脚本改造 (★改既有脚本 = main 的派单地界, 不是你一个人能拍板的地界 ⇒ 改造点先给 main 提方案★) "
            "② 一道机器闸能【在 CLI 层】复现「加载前查台账」这条规则 (★工具层已有 `SW/tools/model_asset_check.py` ⇒ ★**CLI 层要的是第二道**·★铁律三: 两条通道都得验且得实测★) "
            "③ ★**反向用例**: 禁入资产被改名/换路径 ⇒ 闸仍红 (★不许把闸改软★·L-40) ★ "
            "★**验收线 (机械可判)**: ① `SW/tools/check_model_asset_isolation_bypass.py` 主跑 4/4 rc=0 (★C2 的 4 处通道全封 + C3 的 `model_heads.onnx` 登记进台账★) "
            "② 该闸 selftest 仍 5/5 rc=0 ③ 新闸的 selftest 全过 ④ ★**main 挂链那天 `state/gate_check.py` 必须 rc=0** ★ "
            "★**边界**: ★**机制侧做完不许把许可问题洗白** ⇒ 隔离资产仍须有许可结论 (走 boss·见 main 的 boss-facing need) ★ ★**期望时限 2026-12-18** ★"
        ),
        "since": STAMP,
        "due": "2026-12-18",
        "waiting_on": "agent",
        "board": "N",
    },
    {
        "key": "iss451_license_route_boss_20261211",
        "to": "boss",
        "item": (
            "★【ISS-451 · main 2026-12-11 21:1x 转达老板 · 等外部·不走总工直聊】★ **模型资产许可路线** 请老板拍一件事: "
            "★**已产出的 ISS-263 旗舰 `.rknn` (249,360 B · md5 97a34fff…) 的源头是 licensing-hold 的 `MOD-YOLOV5N-640-ARS45-REBUILD`** ⇒ "
            "★**main 已判: 它【算交付物】** (★已进交付链并被引用⇒交付物口径在 main 手里★) ⇒ ★**那它必须先有许可结论** ★ "
            "★**main 已下的封锁 (在许可结论落地前)**: 该 `.rknn` 及其派生物 ★**不得进最终交付包**★ ⇒ 贴片/投产链不得消费它 ★ "
            "★**老板要拍的两条**: ① ★**买许可** (⇒ 请给采购/法务路径与时限) ② ★**换栈/换模型** (⇒ ★**只有这条能封路**: 把 licensing-hold 资产移出可达路径 = 根治侧) ★ "
            "★**背景**: 老问题 ISS-087 (许可) 的下游 ⇒ 本单由 sw-lead 在 2026-12-11 周窗口用实测撞出 (★闸 `SW/tools/check_model_asset_isolation_bypass.py` 主跑 C2 红: "
            "CLI/exec 层无拦截, 7 处含 load_onnx/.build(/export_rknn 原语 ⇒ 禁入资产随时能被转成产物 ⇒ 隔离是纸上的★) ⇒ ★**本单由 main 转达, sw-lead 不外发** ★ "
            "★**注**: ★**这是老板侧待答项, 不是 main 能代拍的** (★main 只拍「算不算交付物」+「在结论前封住」, 拍不了「买不买」★) ★"
        ),
        "since": STAMP,
        "due": "2026-12-18",
        "waiting_on": "boss",
        "board": "N",
    },
]


def mutate(d):
    # ① 野键 `needs` → `needs_from`
    stray = d.pop("needs", None) or []
    if stray:
        d.setdefault("needs_from", []).extend(stray)
    # ② 重挂 answers 的 key
    ans = d.get("answers") or []
    kept = [a for a in ans if a.get("key") not in DROP_ANSWER_KEYS]
    d["answers"] = kept + NEW_ANSWERS
    # ③ artifacts
    arts = d.get("artifacts") or []
    have = {a.get("path") for a in arts}
    for name, summary in NEW_ARTIFACTS:
        p = ART + name
        if p in have:
            continue
        arts.append({
            "path": p,
            "kind": "note",
            "version": STAMP,
            "updated_at": STAMP,
            "summary": summary,
        })
    d["artifacts"] = arts
    # ④ 新 needs
    nf = d.get("needs_from") or []
    have_keys = {n.get("key") for n in nf}
    for n in NEW_NEEDS:
        if n["key"] not in have_keys:
            nf.append(n)
    d["needs_from"] = nf
    # ⑤ 时间戳
    d["updated_at"] = "2026-12-11 21:10"
    d["updated_by"] = "main"
    return d


if __name__ == "__main__":
    res = update_fragment("main", mutate)
    print("✓ pm.yaml 已原子更新")
    print("  answers  =", len(res.get("answers") or []))
    print("  needs_from =", len(res.get("needs_from") or []))
    print("  artifacts =", len(res.get("artifacts") or []))
    print("  野键 needs 还在吗 =", "needs" in res)
