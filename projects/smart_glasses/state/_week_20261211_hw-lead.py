#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026-12-11 hw-lead 周窗口 · issue_log.yaml 更新脚本 (★只改 owner == hw-lead 的行★)
=================================================================================================
★**为什么不用 `state/issue_edit.py`**: ★**那支是 main/其他总工的入口, 本单按任务书要求
  「写你自己的脚本 + flock + 锁内重读 + 原子写」⇒ 本脚本独立实现同款纪律** ★
  (★**但刻意复用 `state/issue_edit.py` 的白名单与验证分离判据** ⇒ 口径不漂★)

★**本脚本做的事 (★三件, 全部只碰 owner == hw-lead★)**:
  ① 新登记 ★**ISS-451**★ (★owner=hw-lead · status=fixing · verify_by=main★
    ⇒ ★**verify_result / verify_date 留空**·★**由 verify_by 那一侧写**★)
    ⇒ ★**DNP 装配隔离双通道旁路** (§1 板面 0/186 标记 · §2 CPL 38 颗 · §3 IPC 38 颗 · §4 语义差集 3 颗) ★
  ② ★**ISS-181 / ISS-141 / ISS-154** 三条 deferred (★due 2026-12-22 · ★**本周还没到期, 不顺延**★)
    ⇒ ★**只 append_note 留痕** (★**不改 status / due / verify_*★) ★
  ③ ★**收尾自证**: 条数 + 体积核对 + ★**逐条核验「非目标条目逐字未变」** ★

★**纪律 (★本项目铁律★)**:
  · ★**flock 独占锁 `state/.issue_log.lock`** ⇒ ★**锁内重新读** ⇒ ★**不吃别人的写** ★
  · ★**原子写**: tmp + fsync + os.replace ⇒ ★**任何时刻读到都是完整文件** ★
  · ★**verify_by ≠ owner** ⇒ ★**自己修的必须别人验** ★
  · ★**只改 owner == hw-lead 的行** ⇒ ★**别人的一行都不许碰** ★
  · ★**fixed / verified / closed 时 verify_result / verify_date 留空** ⇒ ★**由 verify_by 那一侧写** ★

用法:
  python3 state/_week_20261211_hw-lead.py            # 写入
  python3 state/_week_20261211_hw-lead.py --dry-run  # 只打印将要改什么
退出码: 0=成功 · 1=失败
"""
from __future__ import annotations

import fcntl
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "issue_log.yaml")
LOCK = os.path.join(HERE, ".issue_log.lock")
RUN_ID = "2026-12-11_weekly_hw_dnp_isolation"
AGENT = "hw-lead"

# ★**本项目允许被本脚本改的字段 (★白名单 ⇒ 不许顺手改 id / owner / raised / severity★) ★
ALLOWED_FIELDS = {
    "status", "verify_by", "verify_date", "verify_result", "fix_ref",
    "due", "note", "need_keys", "external", "email_draft", "source_blocker",
}

# ────────────────────────────────────────────────────────────── 本单内容
NOTE_451 = (
    "★2026-12-11 hw-lead 周窗口 (DNP 装配隔离双通道旁路审计 · ISS-451 自建单) 登记。★"
    "**本单是 hw-lead 自查铁律三 ('禁止/隔离'类配置要问有没有第二条路能绕开 ⇒ 至少验两条通道 + 实测)"
    "时实测抓到的, 不是 main 派的活** ★\n\n"
    "★**一句话**: ★**「网表标 DNP ⇒ 实物不装」这条装配隔离规则, 在【板文件】和【贴片坐标导出器】"
    "两条通道上【同时失效】** ★ ⇒ ★**现役投产包 `HW/PCB/production/` 会把 38 颗 BOM 判「不装」的件, "
    "按 `populate=\"true\"` 发给贴片厂** ★ ⇒ ★**这一条 R3-A4 抓不到 (它只读板文件, 从不读产出包)** ★\n\n"
    "★**实测读数 (★全部 [实测]·本机实跑★)**:\n"
    "  ① 通道① (工具层·板文件): ★**186/186 个 footprint, `exclude_from_bom` = 0 · "
    "`exclude_from_pos_files` = 0 · `(attr dnp)` = 0 · 连 `(attr` 块都没有** ★ ⇒ "
    "★**板面零标记** ★\n"
    "  ② 通道② (CLI/exec 层·现役产出包读数): ★**贴片坐标 `pos/demo_mainboard-pos.csv` = 186 数据行, "
    "表头【只有 Ref,Val,Package,PosX,PosY,Rot,Side】⇒ 【没有 DNP 列】** ★ ⇒ "
    "★**BOM 判 DNP 却出现在 CPL 里的 = 38 颗** ★\n"
    "  ③ ★**IPC-2581 里同一批 38 颗全部 `populate=\"true\"`** ★ ⇒ ★**装配端会按「装上」执行** ★\n"
    "  ④ ★**同一份包里三件套互相矛盾**: `doc/demo_mainboard-kicad-bom.xml` 标 DNP 43 颗 ★ vs ★ "
    "CPL/IPC-2581 把其中 38 颗当必装 ⇒ ★**装配端拿到两份矛盾指令** ★\n"
    "  ⑤ ★**`--exclude-dnp` 确实是第二条路 (★沙盒 pcbnew 实测真值表★)**: "
    "`(attr dnp)` 单标 ⇒ 不加开关 CPL 186 行(全漏) / 加开关 183 行(拦住) ⇒ ★**开关不是摆设** ★; "
    "★**但真盘零标记时, 加不加开关都是 186 行 ⇒ 它只认板上的 DNP 标记, 救不了通道① 的缺失** ★; "
    "★**`exclude_from_bom` 单标 ⇒ 加不加开关都 186 行 ⇒ 「只打 exclude_from_bom」是半截修法** ★\n"
    "  ⑥ ★**语义差集 (★更危险的一条★)**: ★**生成器 `state/gen_pcb_netlist_board.py::dnp_refs_from_rows` "
    "是【逐行 ANY ⇒ 整器 DNP】(51 个位号), 而 `state/gen_bom.py` 是【逐器件 ALL ⇒ 整器 DNP】(47 个位号) "
    "⇒ 差集里在板上的 = 3 颗, 而这 3 颗 BOM 明写「必装」: `U_DCDC_VCORE` (V_CORE 轨 DC-DC) / "
    "`U_DCDC_VIO` (V_SOC_IO 轨 DC-DC) / `Q_ENVC` (EN_VCORE 的 AND 门)** ★ ⇒ "
    "★**⇒ 一旦按 §3 补板面标记, 这 3 颗会被【同时】误标 DNP ⇒ 装配端【少贴必装件】⇒ 板装出来缺 DC-DC "
    "⇒ 整板不工作, 而 BOM 上还写着「必装」⇒ 备料齐了、坐标里没有 ⇒ 谁都不会发现, 直到上电没电压** ★\n\n"
    "★**★与 ISS-190 的耦合 (★本单实测查出的·交叉登记·不改他人单★)★**: ★**两颗 `R_SUPV_DIV1/DIV2` 都是 0Ω "
    "且 BOM 标「必装」⇒ 网表链 `RAIL_V_SOC_IO → R_SUPV_DIV1(0Ω) → R_SUPV_DIV2(0Ω) → GND` ⇒ "
    "V_SOC_IO 经 0Ω 直通地 (★与 U_SUPV 装不装无关★)** ★ ⇒ ★**这正是 hw-lead 上周答复 sw-lead 的 "
    "`iss190_netlist_supv_divider_0R_short` 那一条** ★ ⇒ ★**★⇒ 只修 DNP 隔离 (不动两颗 0Ω) ⇒ "
    "V_SOC_IO 照样短路 ⇒ 板照样死 ⇒ 两条必须同批解** ★\n\n"
    "★**交付物 (★本单只读盘 + 只写项目盘沙盒 ⇒ 零写板 / 零落表 / 零改既有闸 / 零挂链★)**:\n"
    "  · 机器闸 ★**`HW/check_dnp_isolation_bypass.py`** ★ (★6 条判据 T1~T6 · `--selftest` 10/10 rc=0 · "
    "主模式 rc=1 / 1/6 通过★) ★\n"
    "  · 真相页 ★**`HW/DNP_ISOLATION_BYPASS.md`** ★\n"
    "  · 交卷页 ★**`HANDOFF/2026-12-11_hw-lead_周更新.md`** ★\n"
    "  · 闸读数自证: ★**板三证 611b869e13518c3c023fb178f91a0075 / 4940213 B / "
    "2026-11-06 07:07:17.362193413 跑前跑后逐字未动** ★\n\n"
    "★**未决项 (★全部交 main 裁决·hw-lead 不代拍·已写进 needs_from★)**:\n"
    "  ① ★**§4 那 3 颗的语义差集怎么解** (★改 `dnp_refs_from_rows` 成 ALL 语义 · ★还是改网表那 6 行的 dnp 列★) "
    "⇒ ★**`state/gen_pcb_netlist_board.py` 是板那一趟的地界 ⇒ 交 main** ★\n"
    "  ② ★**`state/gen_production_pack.sh` L39 要不要加 `--exclude-dnp`** ⇒ ★**投产包脚本是 main 的地界** ★\n"
    "  ③ ★**本闸要不要挂门禁链** ⇒ ★**挂链是 main 的机制地界 (ISS-446)** ★ ⇒ ★**hw-lead 零挂链** ★\n"
    "  ④ ★**现役 `HW/PCB/production/` 那一版要不要作废重出** ⇒ ★**★它已经带着 38 颗 populate=true, "
    "千万别直接发给贴片厂★★** ★\n"
    "  ⑤ ★**「BOM 的 dnp 列」到底是不是 demo 板的装配真值** (★那 38 颗的 memo 多写「首版不贴」· "
    "而 demo 板 Type-C 供电不装电池 ⇒ 「该不该贴」是独立问题★) ⇒ ★**决定 §2 的后果是「占料+可能短接」"
    "还是「只是坐标冗余」** ★\n"
    "  ⑥ ★**与 ISS-190 的两颗 0Ω 同批解** ⇒ ★**已在 needs_from 登记** ★\n\n"
    "★**★为什么 status = fixing 而不是 fixed**: ★**本单交的是【诊断 + 闸 + 真相页】, "
    "缺陷本身【还没修】** ⇒ ★**板面仍是 0/186 标记, 产出包仍是 38 颗 populate=true** ⇒ "
    "★**⇒ 按项目铁律「fixed ≠ closed」, 且 §4 的修法要 main 拍 ⇒ 本单停在 fixing, "
    "由 main 拍完修法 + 落表批落地后再转 fixed** ★ ⇒ ★**★verify_by = main, "
    "verify_result / verify_date 本单一律留空 (★由 verify_by 那一侧写★)** ★\n\n"
    "★**边界**: ★**零写板 · 零落表 · 零改生成器 · 零改既有闸 · 零挂链 · 零写别人的分片 · "
    "零外发 · 未代拍** ★"
)

NOTE_181 = (
    "\n\n★2026-12-11 hw-lead 周窗口 追加留痕 (★**不改 status / due / verify_* · "
    "due 2026-12-22 本周还没到期, 不顺延**★): ★**本单 (自研 demo 主板 从骨架布到可下单) "
    "在本周实测里被一条【新的板侧前置】击中** ★ ⇒ ★**ISS-451 (★本单自建·DNP 装配隔离双通道旁路★) "
    "实测出: 现役投产包 `HW/PCB/production/` 会把 38 颗 BOM 判「不装」的件按 `populate=\"true\"` "
    "发给贴片厂 (★CPL 186 行 / IPC-2581 186 颗 populate=true / 板面 0/186 DNP 标记★)** ★ "
    "⇒ ★**★⇒ 本单的 S10 (全套重出) 那一趟, 必须把「板面 DNP 三件套标记」和「产出包三件套口径」"
    "一并解决, 否则重出出来的还是同一版 (★而这一版千万别发给贴片厂★)** ★ "
    "⇒ ★**★且本单与 ISS-181 的落表批耦合: 修 DNP 隔离时, 必须同时处理 `R_SUPV_DIV1/DIV2` 两颗 0Ω "
    "(★V_SOC_IO 经 0Ω 直通地★·详见 ISS-451 §4-1★) ⇒ 两条同批解, 否则「修好隔离」这一趟"
    "会把板推进一个【看起来更干净、实际照样死】的状态** ★ "
    "⇒ ★**hw-lead 已把这条耦合登记进 needs_from (key `iss451_dnp_isolation_fix_couples_iss190_0ohm_divider`) "
    "· 未代拍落表批 · 本单不改 main 的 ISS-449** ★. "
    "★**边界**: 零写板 (★板三证 611b869e13518c3c023fb178f91a0075 / 4940213 B / "
    "2026-11-06 07:07:17.362193413 前后逐字未动★) · 零落表 · 零改生成器 · 零改既有闸 · "
    "零挂链 · 零写别人的分片 · 零外发 · 未代拍★"
)

NOTE_141 = (
    "\n\n★2026-12-11 hw-lead 周窗口 追加留痕 (★**不改 status / due / verify_* · "
    "due 2026-12-22 本周还没到期, 不顺延**★): ★**本单 (整机功耗账重算 · AR0234CS 裸片功耗 [0数据] "
    "⇒ 皮肤 43°C 结论要重判) 本周【与本单无关】· 本周 hw-lead 的板侧交付是 ISS-451 (DNP 装配隔离"
    "双通道旁路), 与整机功耗账不同事** ★ ⇒ ★**本单仍 deferred, 触发条件照旧逐字保留 (整机阶段再开)** ★ "
    "⇒ ★**外部依赖仍未解除**: ★**onsemi 官方裸片功耗值 [0数据] (★老板 11-12「不再发信, 全靠自己查资料」"
    "⇒ 走公开资料口径★) ⇒ ★**查不到不许用 0.92W 模组数顶替, 按 [0数据] 留空并给上下界区间 + 标 [推算]** ★ "
    "⇒ ★**新 due 2026-12-22 的依据不变**: ★**整机阶段未开工 ⇒ 本单不占用 demo 侧机时; "
    "12-22 为整机阶段开工前的兜底复核点** ★ ⇒ ★**整机阶段开工前本单必须回来 (不许丢)** ★. "
    "★**边界**: 零写板 · 零落表 · 零改生成器 · 零改既有闸 · 零挂链 · 零写别人的分片 · "
    "零外发 · 未代拍★"
)

NOTE_154 = (
    "\n\n★2026-12-11 hw-lead 周窗口 追加留痕 (★**不改 status / due / verify_* · "
    "due 2026-12-22 本周还没到期, 不顺延**★): ★**本单 (AR0234CS VDDIO_PHY 1.8V 轨缺失) 本周【与本单无关】· "
    "本周 hw-lead 的板侧交付是 ISS-451 (DNP 装配隔离双通道旁路), 与整机 sensor 供电轨不同事** ★ "
    "⇒ ★**本单仍 deferred, 触发条件照旧逐字保留 (① 整机阶段改上裸 AR0234CS ⇒ 本单立刻 open; "
    "② 老板拍板 demo 相机路线回到 AR0234CS ⇒ 本单立刻 open; ③ 「按 24p 留余量」已由 CONN_CAM "
    "现役 31p/0.3mm 自然满足 ⇒ 无需另做)** ★ ⇒ ★**★本周新增一条交叉观察 (★不属本单触发条件·"
    "只登记不处置★)**: ★**ISS-451 实测发现 `U_DCDC_VIO` / `U_DCDC_VCORE` 这两颗 DC-DC 的 "
    "`dnp` 列在网表里【同一颗器件两行不一致】(★一行「必装」一行「DNP」·⇒ 生成器 ANY 语义会整器标 DNP★) "
    "⇒ 这正是 ISS-190 那类「同一颗器件 dnp 列自相矛盾」的同型病 (★Q_ENVC 三行同型★) ⇒ "
    "⇒ ★**本单的地界 (AR0234CS 供电轨) 与 ISS-451 查出的 dnp 列语义分叉【不是同一件事】, "
    "但【同型】⇒ 建议 main 落表批顺手把全网表的 dnp 列一致性一起过一遍 (★hw-lead 只登记, 不代拍)** ★. "
    "★**新 due 2026-12-22 的依据不变**: 与 BUY-1 的 due 12-15 串接 (★12-15 拍完 ⇒ 12-22 前正式收口或重开★) "
    "⇒ ★**整机阶段开工前本单必须回来 (不许丢)** ★. "
    "★**边界**: 零写板 · 零落表 · 零改生成器 · 零改既有闸 · 零挂链 · 零写别人的分片 · "
    "零外发 · 未代拍★"
)

ISS451 = {
    "id": "ISS-451",
    "title": ("★★★[自建 · 2026-12-11 hw-lead 周窗口] ★★★「DNP 装配隔离」双通道旁路: "
              "板面 0/186 标记 + 现役投产包把 38 颗 BOM 判「不装」的件按 populate=\"true\" 发给贴片厂 "
              "★ + 生成器/gen_bom 的 DNP 语义差集会让 3 颗「必装」件被误标 (★少贴必装件·比多贴不装件更危险★) ★"),
    "severity": "blocker",
    "source_blocker": None,
    "source_agent": "hw-lead",
    "desc": (
        "★**hw-lead 2026-12-11 周窗口按铁律三自查 ('禁止/隔离'类配置要问有没有第二条路能绕开 "
        "⇒ 至少验两条通道 + 实测) 时实测抓到** ★\n\n"
        "★**DNP 是本项目唯一一个【装配隔离】语义** (网表 dnp 列写 DNP ⇒ 该件实物不装) ⇒ "
        "★**它是板侧唯一一条「禁止装配」的配置** ★\n\n"
        "★**实测读数 (全部 [实测], 本机实跑)**:\n"
        "  ① 通道① (工具层·板文件): 186/186 个 footprint 的 exclude_from_bom = 0 · "
        "exclude_from_pos_files = 0 · (attr dnp) = 0 ⇒ 板面零 DNP 标记\n"
        "  ② 通道② (CLI/exec 层): 贴片坐标 pos/demo_mainboard-pos.csv = 186 数据行, "
        "表头无 DNP 列 ⇒ BOM 判 DNP 却出现在 CPL 里的 = 38 颗\n"
        "  ③ IPC-2581 里同一批 38 颗全部 populate=\"true\"\n"
        "  ④ 同一份投产包里 kicad-bom.xml (标 DNP 43 颗) vs CPL/IPC-2581 (当必装) ⇒ 互相矛盾\n"
        "  ⑤ --exclude-dnp 确实是第二条路 (沙盒 pcbnew 实测: (attr dnp) 单标 ⇒ 不加开关 186 行 / "
        "加开关 183 行), 但真盘零标记时加不加都 186 ⇒ 它只认板上的标记, 救不了通道① 的缺失; "
        "且 exclude_from_bom 单标加不加都 186 ⇒ 半截修法拦不住\n"
        "  ⑥ 生成器 dnp_refs_from_rows (逐行 ANY ⇒ 51 个位号) 与 gen_bom (逐器件 ALL ⇒ 47 个位号) "
        "语义不一致 ⇒ 差集里在板上的 3 颗 BOM 明写「必装」: U_DCDC_VCORE / U_DCDC_VIO / Q_ENVC\n\n"
        "★**★为什么 R3-A4 抓不到**: R3-A4 (HW/check_netlist_contradiction_r3.py::rule_A4) 判的是"
        "「板文件里有没有标记」, 它【从不读产出包】⇒ 它红着的时候, 投产包照样是「38 颗当必装」那一版 "
        "⇒ 本单补的正是【产出包这一段】★\n\n"
        "★**★为什么这条比 R3-A4 已有的 F3 更危险 (★新增量★)**: ① 后果面: F3 只说「板面零标记」, "
        "本单给出的是【贴片厂真正吃的两个文件里有什么】; ② 方向: F3 是「多贴不装件」, "
        "本单第 ⑥ 条是「【少贴必装件】」⇒ 板装出来缺 DC-DC ⇒ 整板不工作, 而 BOM 上还写着「必装」 "
        "⇒ 备料齐了、坐标里没有 ⇒ 谁都不会发现, 直到上电没电压\n\n"
        "★**★与 ISS-190 的耦合 (★本单实测查出的★)**: 两颗 R_SUPV_DIV1/DIV2 都是 0Ω 且 BOM 标「必装」 "
        "⇒ 网表链 RAIL_V_SOC_IO → R_SUPV_DIV1(0Ω) → R_SUPV_DIV2(0Ω) → GND ⇒ V_SOC_IO 经 0Ω 直通地 "
        "(与 U_SUPV 装不装无关) ⇒ 这正是 hw-lead 上周答复 sw-lead 的 iss190_netlist_supv_divider_0R_short "
        "⇒ ⇒ 只修 DNP 隔离而不动两颗 0Ω, 板照样死 ⇒ 两条必须同批解\n\n"
        "★**修法要 main 拍 (★hw-lead 不代拍★)**: ① 板面补齐 DNP 三件套标记 (通道①) "
        "② gen_production_pack.sh 的 pcb export pos 加 --exclude-dnp (通道② 兜底) "
        "③ 生成器与 gen_bom 的 DNP 语义对齐 (★改生成器 or 改网表那几行·两条都有代价★) "
        "④ 与 ISS-190 的两颗 0Ω 同批解\n\n"
        "★**交付**: 机器闸 HW/check_dnp_isolation_bypass.py (6 条判据 · --selftest 10/10 rc=0 · "
        "主模式 rc=1 / 1/6 通过) + 真相页 HW/DNP_ISOLATION_BYPASS.md + "
        "HANDOFF/2026-12-11_hw-lead_周更新.md"),
    "owner": "hw-lead",
    "reporter": "hw-lead",
    "raised": "2026-12-11",
    "due": "2026-12-22",
    "status": "fixing",
    "external": False,
    "need_keys": ["iss451_dnp_isolation_semantics_fix_choice",
                  "iss451_production_pack_exclude_dnp_flag",
                  "iss451_gate_hook_decision",
                  "iss451_current_production_pack_void",
                  "iss451_dnp_column_is_demo_assembly_truth",
                  "iss451_dnp_isolation_fix_couples_iss190_0ohm_divider"],
    "fix_ref": ("HW/DNP_ISOLATION_BYPASS.md §1~§4 + HW/check_dnp_isolation_bypass.py "
                "(T1~T6 · --selftest 10/10 rc=0 · 主模式 rc=1 1/6) + "
                "HANDOFF/2026-12-11_hw-lead_周更新.md §B1~§B6"),
    "verify_by": "main",
    "verify_result": None,
    "verify_date": None,
    "note": NOTE_451,
    "dispatched_at": None,
}


# ────────────────────────────────────────────────────────────── 原子写
def atomic_write_yaml(path: str, data) -> None:
    text = yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=4096)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path),
                               prefix=".issue_log.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main() -> int:
    dry = "--dry-run" in sys.argv
    with open(LOCK, "a+") as lk:
        try:
            fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("✗ 另一个写会话正在改 issue_log.yaml ⇒ 本次不写")
            return 1

        # ★**锁内重新读 ⇒ 绝不吃别人的写** ★
        with open(LOG, encoding="utf-8") as f:
            doc = yaml.safe_load(f)
        if not isinstance(doc, dict) or not isinstance(doc.get("issues"), list):
            print("✗ issue_log.yaml 结构不对 ⇒ 拒写")
            return 1
        issues = doc["issues"]
        before_n = len(issues)
        before_bytes = os.path.getsize(LOG)
        before = {i.get("id"): yaml.safe_dump(i, allow_unicode=True, sort_keys=True)
                  for i in issues if isinstance(i, dict) and i.get("id")}

        by_id = {i.get("id"): i for i in issues if isinstance(i, dict)}
        changed: list[str] = []

        # ── ① 新登记 ISS-451 ────────────────────────────────────
        if "ISS-451" in by_id:
            print("⚠️ ISS-451 已存在 ⇒ 不重复登记 (只留痕)")
            row = by_id["ISS-451"]
            row["note"] = (row.get("note") or "") + "\n\n" + NOTE_451
            changed.append("ISS-451")
        else:
            for k, v in ISS451.items():
                if k not in ALLOWED_FIELDS and k not in (
                        "id", "title", "severity", "source_blocker", "source_agent",
                        "desc", "owner", "reporter", "raised", "due", "status",
                        "external", "need_keys", "fix_ref", "verify_by",
                        "verify_result", "verify_date", "note", "dispatched_at"):
                    raise SystemExit("✗ 未知字段 %s ⇒ 拒写" % k)
            issues.append(ISS451)
            changed.append("ISS-451")
            print("✅ 新登记 ISS-451")

        # ── ② 三条 deferred 只 append_note ──────────────────────
        for iid, note in (("ISS-181", NOTE_181), ("ISS-141", NOTE_141),
                          ("ISS-154", NOTE_154)):
            row = by_id.get(iid)
            if row is None:
                print("⚠️ 找不到 %s ⇒ 跳过" % iid)
                continue
            if row.get("owner") != AGENT:
                print("⚠️ %s 的 owner 不是 %s ⇒ 不碰 (★只改 owner==hw-lead★)" % (iid, AGENT))
                continue
            row["note"] = ((row.get("note") or "") + "\n" + note).strip()
            changed.append(iid)
            print("✅ %s 追加留痕 (★status/due/verify_* 一律未动★)" % iid)

        # ── ③ 自证: 非目标条目逐字未变 + 条数 + 体积 ────────────
        after = {i.get("id"): yaml.safe_dump(i, allow_unicode=True, sort_keys=True)
                 for i in issues if isinstance(i, dict) and i.get("id")}
        errs = []
        for iid, dump in before.items():
            if iid in changed:
                continue
            if after.get(iid) != dump:
                errs.append("★非目标条目被改了: %s" % iid)
        for iid in changed:
            if iid not in after:
                errs.append("目标条目丢了: %s" % iid)
        for iid in changed:
            row = by_id.get(iid)
            if row is None:
                continue
            if row.get("owner") != AGENT:
                errs.append("★改了 owner != %s 的单: %s" % (AGENT, iid))
            st = row.get("status")
            if st in ("fixed", "verified", "closed"):
                vb = row.get("verify_by")
                if not vb:
                    errs.append("%s: status=%s 必须有 verify_by" % (iid, st))
                elif vb == row.get("owner"):
                    errs.append("★%s: verify_by == owner ⇒ 违反验证分离" % iid)
                if st == "fixed" and (row.get("verify_result") or row.get("verify_date")):
                    errs.append("%s: fixed 时 verify_result/verify_date 必须留空"
                                " (★由 verify_by 那一侧写★)" % iid)
        if errs:
            print("❌ 自证失败:")
            for e in errs:
                print("   ", e)
            return 1

        if dry:
            print("[dry-run] 将要改: %s" % changed)
            print("[dry-run] 条数 %d → %d" % (before_n, before_n + (1 if "ISS-451" not in before else 0)))
            return 0

        # ── 备份 → 原子写 ───────────────────────────────────────
        bak = "%s.bak_%s_%s" % (LOG, RUN_ID, AGENT)
        shutil.copy2(LOG, bak)
        atomic_write_yaml(LOG, doc)

        # ── 回读自证 ────────────────────────────────────────────
        with open(LOG, encoding="utf-8") as f:
            doc2 = yaml.safe_load(f)
        after2 = {i.get("id"): yaml.safe_dump(i, allow_unicode=True, sort_keys=True)
                  for i in doc2["issues"] if isinstance(i, dict) and i.get("id")}
        errs2 = []
        if len(doc2["issues"]) != len(issues):
            errs2.append("条目数变了: %d → %d" % (len(issues), len(doc2["issues"])))
        for iid, dump in before.items():
            if iid in changed:
                continue
            if after2.get(iid) != dump:
                errs2.append("★非目标条目被改了: %s" % iid)
        for iid in changed:
            if after2.get(iid) != after.get(iid):
                errs2.append("目标条目回读不一致: %s" % iid)
        if errs2:
            print("❌ 回读自证失败 (已备份 %s):" % bak)
            for e in errs2:
                print("   ", e)
            return 1

        after_n = len(doc2["issues"])
        after_bytes = os.path.getsize(LOG)
        print("✅ 落盘完成 (rc=0)")
        print("   改了 %d 条: %s" % (len(changed), changed))
        print("   条数 %d → %d" % (before_n, after_n))
        print("   体积 %d → %d B (%.1f%%)" % (before_bytes, after_bytes,
                                             100.0 * after_bytes / before_bytes))
        print("   备份: %s" % os.path.basename(bak))
        print("   ★非目标条目逐字未变 (自证通过) · ★verify_by=main ≠ owner=hw-lead · "
              "★fixed 时 verify_result/verify_date 留空")
        return 0


if __name__ == "__main__":
    sys.exit(main())
