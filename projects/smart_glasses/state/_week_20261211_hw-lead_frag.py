#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026-12-11 hw-lead 周窗口 · 分片更新助手 (★走 `state/frag_write.py` 的原子写★)
=================================================================================================
★**为什么用 Python API 而不是命令行**: ★**本单要写的 value/note 里含大量引号、括号、
  `=`、`;` ⇒ ★**走 shell 会把参数切碎** ⇒ ★**改用 `frag_write.py` 文档里明确支持的
  「python 调用」入口 `from frag_write import update_fragment` ★ ★
  ⇒ ★**原子写纪律一字不减** (★tmp + fsync + os.replace·★锁的语义在 frag_write 里★) ★

★**纪律**:
  · ★**只写 `state/fragments/hw.yaml`** (★`update_fragment("hw-lead", ...)` 的 FILE_OF
    结构上就只能写自己★) ★
  · ★**不碰 pm.yaml / sw.yaml / mech.yaml** ★
  · ★**不碰 STATE.yaml** (★那是合并器产物★) ★
  · ★**幂等**: ★**同一 key 已存在则【先看旧值】★ ⇒ 同值跳过 · ★**不同值则报冲突并停**
    (★★不许静默覆盖★★) ★
用法: python3 state/_week_20261211_hw-lead_frag.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import yaml  # noqa: E402
from frag_write import load_fragment, update_fragment  # noqa: E402

AGENT = "hw-lead"

ANSWERS = [
    {
        "key": "iss451_dnp_isolation_two_channel_bypass_found",
        "to": "main",
        "value": (
            "★铁律三自查实测抓到: 「网表标 DNP ⇒ 实物不装」这条【全项目唯一的装配隔离语义】"
            "在两条通道上同时失效 — "
            "① 通道① 板文件: 186/186 个 footprint 的 exclude_from_bom / exclude_from_pos_files / "
            "(attr dnp) 全为 0 (连 (attr 块都没有) ⇒ 零标记; "
            "② 通道② 现役投产包: pos/demo_mainboard-pos.csv 186 数据行 + 表头【无 DNP 列】⇒ "
            "BOM 判 DNP 却出现在 CPL 的 = 38 颗; 同一批 38 颗在 IPC-2581 里全部 populate=true ⇒ "
            "装配端拿到两份互相矛盾的指令 (kicad-bom.xml 标 DNP 43 颗); "
            "③ 实测 --exclude-dnp 确实是第二条路 ((attr dnp) 单标: 不加开关 186 行全漏 / 加开关 183 行拦住) "
            "⇒ 但真盘零标记时加不加都 186 ⇒ 它只认板上的标记, 救不了通道① 的缺失; "
            "且 exclude_from_bom 单标加不加都 186 ⇒ 半截修法拦不住; "
            "④ ★更危险的一条: 生成器 dnp_refs_from_rows (逐行ANY ⇒ 51 个位号) 与 gen_bom "
            "(逐器件ALL ⇒ 47 个位号) 语义不一致 ⇒ 差集里在板上的 3 颗 BOM 明写必装 "
            "(U_DCDC_VCORE / U_DCDC_VIO / Q_ENVC) ⇒ 谁去补板面标记, 这 3 颗会被同时误标 ⇒ "
            "装配端少贴必装件 ⇒ 板装出来缺 DC-DC 整板不工作, 而 BOM 上还写着必装 ⇒ "
            "备料齐了坐标里没有 ⇒ 直到上电没电压才发现; "
            "⑤ 与 ISS-190 耦合: R_SUPV_DIV1/DIV2 两颗 0Ω 必装 ⇒ 网表链 RAIL_V_SOC_IO → "
            "R_SUPV_DIV1(0Ω) → R_SUPV_DIV2(0Ω) → GND ⇒ V_SOC_IO 经 0Ω 直通地 (与 U_SUPV 装不装无关) ⇒ "
            "只修 DNP 隔离不动两颗 0Ω, 板照样死 ⇒ 两条必须同批解; "
            "★R3-A4 早就红着但它只读板文件从不读产出包 ⇒ 本闸补的正是产出包这一段★"
        ),
        "ref": "HW/DNP_ISOLATION_BYPASS.md §1~§4 + §B6",
    },
]

CLAIMS = [
    {
        "key": "dnp_isolation_channel1_board_mark_count",
        "value": "0 of 186",
        "note": (
            "★通道① (工具层) 实测: 板文件 HW/PCB/demo_mainboard.kicad_pcb 的 186/186 个 footprint, "
            "exclude_from_bom = 0 · exclude_from_pos_files = 0 · (attr dnp) = 0 ⇒ "
            "★板面零 DNP 标记 ⇒ 装配隔离规则在通道① 已完全失效★ "
            "(★grep -c 三项均 = 0★) ★与 R3-A4 已有的红项 (零标记 40 颗) 互相印证"
            "★"
        ),
        "ref": "HW/check_dnp_isolation_bypass.py T1",
    },
    {
        "key": "dnp_isolation_channel2_cpl_leak_count",
        "value": "38 of 186",
        "note": (
            "★通道② (CLI/exec 层) 实测: 现役投产包 pos/demo_mainboard-pos.csv = 186 数据行, "
            "表头 Ref,Val,Package,PosX,PosY,Rot,Side 【无 DNP 列】⇒ "
            "★BOM 判 DNP 却出现在 CPL 里的 = 38 颗★ ⇒ ★贴片厂拿到这份坐标无从知道哪 186 颗里有 38 颗不装★ "
            "(★同一批 38 颗在 IPC-2581 里也全部 populate=true ⇒ 装配端会按装上执行★)"
        ),
        "ref": "HW/check_dnp_isolation_bypass.py T2 + T3",
    },
    {
        "key": "dnp_isolation_exclude_dnp_flag_second_path",
        "value": "attr_dnp_only: 186->183; zero_mark: 186->186",
        "note": (
            "★铁律三实测真值表 (沙盒 pcbnew 逐档实跑·CPL 数据行数★): "
            "零标记 (现役真板) 加不加 --exclude-dnp ⇒ 186/186 (都漏); "
            "(attr dnp) 单标 ⇒ 186 (不加, 全漏) / 183 (加, 拦住) ⇒ ★--exclude-dnp 是真的第二条路★; "
            "exclude_from_bom 单标 ⇒ 186/186 (都漏) ⇒ ★「只打 exclude_from_bom」是半截修法★; "
            "exclude_from_pos_files 单标 ⇒ 183/183; 三件套 ⇒ 183/183. "
            "⇒ ★⇒ 零标记时开关也救不了 (它只认板上的标记) ⇒ 三件套必须一起打★"
        ),
        "ref": "HW/DNP_ISOLATION_BYPASS.md §3 真值表",
    },
    {
        "key": "dnp_semantics_generator_vs_gen_bom_delta",
        "value": "generator_ANY=51; gen_bom_ALL=47; on_board_delta=3",
        "note": (
            "★语义差集实测 (★这一条比 §2 的 38 颗更危险★): 生成器 "
            "state/gen_pcb_netlist_board.py::dnp_refs_from_rows 是【逐行 ANY ⇒ 整器 DNP】(51 个位号), "
            "而 state/gen_bom.py 是【逐器件 ALL ⇒ 整器 DNP】(47 个位号) ⇒ "
            "★差集里在板上的 = 3 颗, 而这 3 颗 BOM 明写「必装」: U_DCDC_VCORE (V_CORE 轨 DC-DC) / "
            "U_DCDC_VIO (V_SOC_IO 轨 DC-DC) / Q_ENVC (EN_VCORE 的 AND 门)★ ⇒ "
            "★⇒ 谁去补板面标记, 这 3 颗会被【同时】误标 DNP ⇒ 装配端【少贴必装件】⇒ "
            "板装出来缺 DC-DC ⇒ 整板不工作, 而 BOM 上还写着必装 ⇒ 备料齐了坐标里没有 ⇒ "
            "直到上电没电压才发现 ⇒ ⇒ 修 DNP 隔离必须连语义一起修★"
        ),
        "ref": "HW/check_dnp_isolation_bypass.py T6 + HW/DNP_ISOLATION_BYPASS.md §4",
    },
    {
        "key": "iss451_couples_iss190_v_soc_io_0ohm_short",
        "value": "RAIL_V_SOC_IO -> R_SUPV_DIV1(0R) -> R_SUPV_DIV2(0R) -> GND",
        "note": (
            "★与 ISS-190 的耦合 (★本单实测查出的·交叉登记·不改他人单★): "
            "网表逐行实测 R_SUPV_DIV1 (RAIL_V_SOC_IO→R_SUPV_DIV1, 0Ω, dnp=必装) / "
            "R_SUPV_DIV2 (R_SUPV_DIV1→R_SUPV_DIV2, 0Ω, dnp=必装) / "
            "R_SUPV_DIV2 (R_SUPV_DIV2→GND, 0Ω, dnp=必装) ⇒ "
            "★V_SOC_IO 经两颗 0Ω 直通地 (与 U_SUPV 装不装无关)★ ⇒ "
            "★这正是 hw-lead 上周答复 sw-lead 的 iss190_netlist_supv_divider_0R_short 那一条★ ⇒ "
            "★⇒ 只修 DNP 隔离 (按 ALL 语义 ⇒ U_SUPV 被正确踢出 CPL) 而不动两颗 0Ω ⇒ "
            "V_SOC_IO 照样短路 ⇒ 板照样死 ⇒ ★两条必须同批解★"
        ),
        "ref": "HW/DNP_ISOLATION_BYPASS.md §4-1",
    },
    {
        "key": "hw_week_20261211_board_3proof_zero_write",
        "value": "611b869e13518c3c023fb178f91a0075 / 4940213 B / 2026-11-06 07:07:17.362193413",
        "note": (
            "★本周板三证 (跑前跑后逐字未动·机器闸自证)★ ⇒ "
            "★零写板 · 零落表 · 零改生成器 · 零改既有闸 · 零挂链 (grep -c check_dnp_isolation_bypass "
            "state/gate_check.py = 0) · 零写别人的分片 · 零外发 · 未代拍★"
        ),
        "ref": "HW/check_dnp_isolation_bypass.py (跑前/跑后板三证打印)",
    },
    {
        "key": "hw_week_20261211_gate_readings",
        "value": "dnp_isolation_bypass: selftest 10/10 rc=0; live rc=1 (1/6)",
        "note": (
            "★本周板侧项全集重跑幂等闸 (钉板闸⑩) 与 HW pinout 真源闸的实测进展★: "
            "① HW/check_preflight_regen_idempotent.py ⇒ ★rc=0 · C1 表/JSON 同源 (42 行 == 42 条) · "
            "C2 重跑幂等 (真页 md5 3799970fc5b043ac2ce3321db24882f9 == 沙盒重跑输出 md5, 零行差异) · "
            "C3 来源在册 (42 条 source_iss 全在 17 个来源单里) · C4 必需项在场 (B33_PIN_LAND_1P27) ★; "
            "② HW/check_bq25896_pinout.py ⇒ ★rc=0 · 24 脚逐脚核 (官方允许网 vs 实际网 全部对上)★; "
            "③ ★本闸新增 HW/check_dnp_isolation_bypass.py ⇒ --selftest 10/10 rc=0 ALL TESTS PASS · "
            "裸跑 rc=1 (6 条只过 T5) ⇒ ★闸红 = 真有旁路 (不是环境问题)★"
        ),
        "ref": "HW/check_dnp_isolation_bypass.py + 本窗口实跑日志",
    },
]

NEEDS = [
    {
        "key": "iss451_dnp_isolation_semantics_fix_choice",
        "to": "main",
        "item": (
            "★ISS-451 (hw-lead 自建·DNP 装配隔离双通道旁路) 请 main 拍【语义差集怎么解】: "
            "★生成器 `state/gen_pcb_netlist_board.py::dnp_refs_from_rows` 是【逐行 ANY ⇒ 整器 DNP】"
            "(MAIN_PCB 51 个位号), 而 `state/gen_bom.py` (L225~L234) 是【逐器件 ALL ⇒ 整器 DNP】"
            "(47 个位号) ⇒ ★差集里在板上的 3 颗 BOM 明写「必装」: `U_DCDC_VCORE` / `U_DCDC_VIO` / "
            "`Q_ENVC`★ ⇒ ★**两条路都有代价, hw-lead 不代拍**★: "
            "① ★**改生成器语义** (★改成 ALL·与 gen_bom 对齐★) ⇒ ★**零落表·但生成器是「板那一趟」的"
            "地界·且会改变那 40 颗的标记结果·须 main 批** ★ "
            "② ★**改网表那几行的 `dnp` 列** ⇒ ★**要走落表链 (★板 md5 会变★)·且 `Q_ENVC` 三行"
            "(DNP/必装/必装) 与 `U_DCDC_VCORE`/`U_DCDC_VIO` 两行(必装/DNP) 各自该取哪个值, "
            "是【装配意图】问题★** ★ "
            "★⇒ 请 main 拍【改哪一边】+ 【due】(★建议与 ISS-449「板那一趟」同批·due 2026-12-22★)★ "
            "★**期望时限: 2026-12-14**★"
        ),
        "since": "2026-12-11",
        "due": "2026-12-14",
        "waiting_on": "agent",
    },
    {
        "key": "iss451_production_pack_exclude_dnp_flag",
        "to": "main",
        "item": (
            "★ISS-451 请 main 拍【`state/gen_production_pack.sh` 要不要给 `pcb export pos` 加 "
            "`--exclude-dnp`】(★投产包脚本是 main 的地界·hw-lead 只给实测证据★): "
            "★**实测**: ① 零标记的真盘上加不加开关都是 186 行 ⇒ ★**加了也白加** (它只认板上的 DNP 标记)★; "
            "② 三件套打齐后, 加不加都是 183 行 ⇒ ★**加了是冗余兜底** (通道② 独立于通道①·符合铁律三"
            "「要问有没有第二条路」)★ ⇒ ★**hw-lead 的建议: 加 (作为通道② 的兜底), 但它【代替不了】"
            "板面补标记 (通道①)★ ⇒ ★**期望时限: 2026-12-14**★"
        ),
        "since": "2026-12-11",
        "due": "2026-12-14",
        "waiting_on": "agent",
    },
    {
        "key": "iss451_gate_hook_decision",
        "to": "main",
        "item": (
            "★ISS-451 请 main 拍【本闸要不要挂进门禁链】(★挂链是 main 的机制地界·ISS-446·"
            "hw-lead 零挂链★): 机器闸 `HW/check_dnp_isolation_bypass.py` (★6 条判据 T1~T6 · "
            "`--selftest` 10/10 rc=0 · 裸跑 rc=1 / 1-6 只过 T5·1 条★) ⇒ ★**挂上去会红** ⇒ "
            "★**请 main 同时决定「挂不挂」与「红了怎么办」** (★本闸的红是【真旁路】不是环境问题·"
            "但它的 T5 要跑 kicad-cli·在没装 KiCad 的机器上会判「不可判」⇒ 建议 T5 单独 fail-open "
            "还是整闸 fail-closed·请 main 定★) ⇒ ★**期望时限: 2026-12-14**★"
        ),
        "since": "2026-12-11",
        "due": "2026-12-14",
        "waiting_on": "agent",
    },
    {
        "key": "iss451_current_production_pack_void",
        "to": "main",
        "item": (
            "★★ISS-451 提请 main 立即处理: ★**现役投产包 `HW/PCB/production/` 那一版带着 38 颗 "
            "BOM 判「不装」的件 (populate=true) ⇒ ★★千万别直接发给贴片厂★★** ⇒ "
            "★**请 main 拍: 那一版要不要作废重出 / 还是先冻结等板那一趟一起重出**★ "
            "(★本单【零写投产包】·只读不重出·未代拍★) ⇒ ★**期望时限: 2026-12-14**★"
        ),
        "since": "2026-12-11",
        "due": "2026-12-14",
        "waiting_on": "agent",
    },
    {
        "key": "iss451_dnp_column_is_demo_assembly_truth",
        "to": "main",
        "item": (
            "★ISS-451 顺带查出的【口径问题】请 main 明确: ★**「BOM 的 `dnp` 列」到底是不是 demo 板的"
            "装配真值**★ ⇒ ★**那 38 颗的 memo 多写「方案A/B 二选一或预留位; 板上有位置但首版不贴」** ★ "
            "⇒ ★**「不装」可能指的是【产品首版】, 而 demo 板是 Type-C 供电不装电池 (ISS-169 已定)** ⇒ "
            "★⇒ 「这 38 颗在 demo 板上该不该贴」是个【独立问题】★ ⇒ "
            "★**⇒ 这一条决定 §2 的后果是「占料 + 可能短接」还是「只是坐标冗余」★** ⇒ "
            "★**hw-lead 本单的判据只主张【同一份投产包内部不许自相矛盾】(kicad-bom 说 DNP vs CPL/IPC-2581 "
            "说装), 不主张「这 38 颗在 demo 板上一律不该贴」★ ⇒ ★**期望时限: 2026-12-18**★"
        ),
        "since": "2026-12-11",
        "due": "2026-12-18",
        "waiting_on": "agent",
    },
    {
        "key": "iss451_dnp_isolation_fix_couples_iss190_0ohm_divider",
        "to": "main",
        "item": (
            "★ISS-451 查出一条【与 ISS-190 的耦合】, 请 main 排批时【同批解】(★hw-lead 只登记耦合·"
            "不改 sw-lead 的单·未代拍落表批★): ★**网表逐行实测** `R_SUPV_DIV1` (RAIL_V_SOC_IO→R_SUPV_DIV1, "
            "0Ω, dnp=必装) + `R_SUPV_DIV2` (R_SUPV_DIV1→R_SUPV_DIV2, 0Ω, dnp=必装) + "
            "`R_SUPV_DIV2` (R_SUPV_DIV2→GND, 0Ω, dnp=必装) ⇒ ★**V_SOC_IO 经两颗 0Ω 直通地 "
            "(与 U_SUPV 装不装无关)★** ⇒ ★**这正是 hw-lead 上周答复 sw-lead 的 "
            "`iss190_netlist_supv_divider_0R_short` 那一条 (★verdict: 两颗 0Ω 位随 U_SUPV 改 DNP, "
            "零成本★)** ⇒ ★**⇒ 只修 DNP 隔离 (按 ALL 语义 ⇒ U_SUPV 被正确踢出 CPL) 而不动两颗 0Ω ⇒ "
            "V_SOC_IO 照样短路 ⇒ 板照样死 ⇒ ★★两条必须同批解, 否则「修好装配隔离」这一趟会把板推进一个"
            "【看起来更干净、实际照样死】的状态★★** ⇒ ★**期望时限: 2026-12-14**★"
        ),
        "since": "2026-12-11",
        "due": "2026-12-14",
        "waiting_on": "agent",
    },
]

ARTIFACTS = [
    {
        "path": "HW/check_dnp_isolation_bypass.py",
        "kind": "script",
        "version": "1.0",
        "updated_at": "2026-12-11",
        "summary": (
            "ISS-451 机器闸: 「DNP 装配隔离」双通道旁路审计 (T1~T6 六条判据 · "
            "--selftest 10/10 rc=0 ALL TESTS PASS · 裸跑 rc=1 / 6 条只过 T5) ⇒ "
            "T1 板面 DNP 标记数 (通道① 工具层) · T2 CPL 漏装数 (通道②) · T3 IPC-2581 误装数 (通道②) · "
            "T4 产出包三件套口径一致 · T5 通道② 独立可判 (沙盒 pcbnew 实测 --exclude-dnp 真值表) · "
            "T6 生成器/gen_bom 的 DNP 语义差集 · ★零写板 (跑前跑后板三证) · 零落表 · 零改既有闸 · 零挂链★"
        ),
    },
    {
        "path": "HW/DNP_ISOLATION_BYPASS.md",
        "kind": "truth-page",
        "version": "1.0",
        "updated_at": "2026-12-11",
        "summary": (
            "ISS-451 真相页: §0 为什么值得单开 · §1 通道① 实测 (板面 0/186 标记) · "
            "§2 通道② 实测 (CPL 38 颗漏装 / IPC-2581 38 颗 populate=true / 三件套互相矛盾) · "
            "§3 ★铁律三实测真值表 (--exclude-dnp 确是第二条路·但零标记时也救不了·半截修法拦不住)· "
            "§4 ★语义差集 3 颗必装件会被误标 (比多贴不装件更危险) + §4-1 与 ISS-190 的耦合 · "
            "§5 病根 (R3-A4 只读板文件不读产出包 + 产出包无闸 + 标记从未落盘) · "
            "§6 自证复现命令 + 15 条关键读数 · §7 未决 6 条 (全部交 main) · §8 边界声明 (改了什么/没改什么/未代拍)"
        ),
    },
    {
        "path": "HANDOFF/2026-12-11_hw-lead_周更新.md",
        "kind": "handoff",
        "version": "1.0",
        "updated_at": "2026-12-11",
        "summary": (
            "2026-12-11 hw-lead 周交付交卷页 (B1~B6 六块齐 + §本周新增 needs / §本周新增产出 / "
            "§blockers 变化 / §边界声明 四节追加) · 硬指标报 5 类 (功耗 W / 皮肤侧温度 °C / "
            "镜腿-镜脚厚度 mm / 端到端延迟 ms (框龄 age 模型·不把环节相加) / FCCSP 球间距 pitch) 带证据分级"
        ),
    },
    {
        "path": "state/_week_20261211_hw-lead.py",
        "kind": "script",
        "version": "1.0",
        "updated_at": "2026-12-11",
        "summary": (
            "2026-12-11 周窗口 issue_log 台账更新脚本 (★只改 owner==hw-lead 的行★): "
            "flock 独占锁 + 锁内重读 + 原子写 (tmp+fsync+os.replace) + 回读自证 + 备份 + "
            "字段白名单 + verify_by≠owner + fixed 时 verify_result/verify_date 留空 ⇒ "
            "★实际改 4 条: 新登记 ISS-451 (status=fixing · verify_by=main) + ISS-181/141/154 追加留痕; "
            "条数 443→444 · 体积 6665229→6513625 B (97.7%) · 非目标条目逐字未变 (自证通过) ★"
        ),
    },
]


def _key_set(field: str) -> dict:
    d = load_fragment(AGENT)
    out = {}
    for row in (d.get(field) or []):
        if isinstance(row, dict) and row.get("key"):
            out[row["key"]] = row
    return out


def main() -> int:
    d = load_fragment(AGENT)
    before = {
        "answers": len(d.get("answers") or []),
        "interface_claims": len(d.get("interface_claims") or []),
        "needs_from": len(d.get("needs_from") or []),
        "artifacts": len(d.get("artifacts") or []),
    }
    print("【跑前】answers %d · claims %d · needs_from %d · artifacts %d"
          % (before["answers"], before["interface_claims"],
             before["needs_from"], before["artifacts"]))

    # ★**幂等 + 冲突检测: 同 key 不同值 ⇒ 停 (★不许静默覆盖★) ★
    conflicts = []
    for field, items in (("answers", ANSWERS), ("interface_claims", CLAIMS),
                         ("needs_from", NEEDS)):
        existing = _key_set(field)
        for it in items:
            old = existing.get(it["key"])
            if old is None:
                continue
            if field == "answers":
                same = old.get("value") == it.get("value")
            elif field == "interface_claims":
                same = old.get("value") == it.get("value")
            else:
                same = old.get("item") == it.get("item")
            if not same:
                conflicts.append("%s: %s" % (field, it["key"]))
    if conflicts:
        print("❌ 同 key 不同值 (★冲突·不许静默覆盖★):")
        for c in conflicts:
            print("   ", c)
        return 1
    print("✅ 冲突检测: 无同 key 不同值 (★全部为新增★)")

    # ★**★只追加, 不改既有行★ ★
    def mutate(dd):
        for field, items in (("answers", ANSWERS), ("interface_claims", CLAIMS),
                             ("needs_from", NEEDS)):
            have = {r.get("key") for r in (dd.get(field) or []) if isinstance(r, dict)}
            for it in items:
                if it["key"] in have:
                    continue
                dd.setdefault(field, []).append(dict(it))
        for it in ARTIFACTS:
            have = {r.get("path") for r in (dd.get("artifacts") or []) if isinstance(r, dict)}
            if it["path"] not in have:
                dd.setdefault("artifacts", []).append(dict(it))

    update_fragment(AGENT, mutate)

    d2 = load_fragment(AGENT)
    after = {
        "answers": len(d2.get("answers") or []),
        "interface_claims": len(d2.get("interface_claims") or []),
        "needs_from": len(d2.get("needs_from") or []),
        "artifacts": len(d2.get("artifacts") or []),
    }
    print("【跑后】answers %d · claims %d · needs_from %d · artifacts %d"
          % (after["answers"], after["interface_claims"],
             after["needs_from"], after["artifacts"]))
    expect = {"answers": 1, "interface_claims": len(CLAIMS), "needs_from": len(NEEDS),
              "artifacts": len(ARTIFACTS)}
    bad = []
    for k in expect:
        if after[k] - before[k] != expect[k]:
            bad.append("%s 增量 %d ≠ 预期 %d" % (k, after[k] - before[k], expect[k]))
    if bad:
        print("❌ 增量不对:")
        for b in bad:
            print("   ", b)
        return 1
    print("✅ 原子写完成 (★tmp+fsync+os.replace·★只写 hw.yaml·★零碰 pm/sw/mech★)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
