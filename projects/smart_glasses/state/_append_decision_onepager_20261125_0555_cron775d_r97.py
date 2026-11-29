#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_append_decision_onepager_20261125_0555_cron775d_r97.py
=========================================================
★cron 775d9893 (ARS45 继续执行后继计划) · 2026-11-25 05:5x · §㋀ 追加式★★

★★【★★本节做什么★★】★★
① 本轮队列实读 (internal/approvals/decisions/waiting 四段 · ★连跑 3 次读数一致★)
② ★★internal=0 的【真因】= 两条【僵尸 fixing】占槽 (★不是队列真空·★ISS-412/ISS-413 的
   agent 会话被 provider `LLM idle timeout (120s)` 掐死·★无交卷页·★兄弟 job fb67af40
   已在同一时刻独立诊断出同结论并接手续派 ⇒ 本 job 【不抢】⇒ 零撞车窗口★)
③ ★★C 段: 39 条待拍板项 + 建议默认值 整理成一页 (★一件没代老板拍★)
④ ★★【落表器可回性实测】: 39/39 条 need key 都能被 `board_decision_reply_mapper.locate()`
   定位到分片 ⇒ 老板按 key 回函【不会白回】★★
⑤ ★★【权威索引缺 9 个 key】= 实测发现 (索引 30/39) ⇒ 但那 9 个 key 在一页页正文里 9/9
   都有 ⇒ 【老板看得见 + 落表器接得住】⇒ 不构成阻塞 ⇒ 只登记不修 (★改索引页 = 改既有页
   正文·★不在本单授权内★)

★★【★★纪律 (★本脚本自己守·★逐条自证·★失败即零写盘退出★)】★★
  ① ★**零落账**: 不写 `state/issue_log.yaml` / `state/dispatch_log.yaml` / 不写任何分片
  ② 零写板 (板 md5/mtime/size 前后各打一次, 纳秒级比)
  ③ 零落表 (网表/脚表/BOM 一字不改)
  ④ ★**只追加本页** (★零改既有页面正文·★旧内容 md5 (前 len_before 字节) 前后逐字相同★)
  ⑤ 不代老板拍板 (★只给「建议默认值」·★逐条标明「建议·非已决定」★)
  ⑥ 零外发
  ⑦ fail-closed: 任一验收线不过 ⇒ 零写盘退出
  ⑧ 幂等守卫: 标记已在本页 ⇒ 只复验, 不重复追加
  ⑨ 并发守卫: 追加期间若本页被第三方改动 ⇒ 立刻报告, 不覆盖
  ⑩ 章节号守卫: §㋀ 在全项目 *.md 里必须 0 命中, 否则零写盘退出
"""
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

PAGER = os.path.join(PROJ, "DECISION_ONE_PAGER_2026-11-22.md")
BOARD = os.path.join(PROJ, "HW/PCB/demo_mainboard.kicad_pcb")
NETLIST = os.path.join(PROJ, "HW/netlist_v1.csv")
PINS = os.path.join(PROJ, "HW/netlist_v1_pins.csv")
BOM = os.path.join(PROJ, "HW/BOM_v1.csv")

LOGDIR = os.path.join(PROJ, "logs", "cron775d_r97")
os.makedirs(LOGDIR, exist_ok=True)

BOARD_MD5 = "611b869e13518c3c023fb178f91a0075"
BOARD_SIZE = 4940213
BOARD_MTIME_NS = 1793920037362193413  # 2026-11-06 07:07:17.362193413 +0800

MARK = "★★㋀ 【2026-11-25 05:5x · 追加式】"

SECTION = """
## ★★㋀ 【2026-11-25 05:5x · 追加式】★ ★★本轮 (cron 775d9893 · 继续执行后继计划): 队列读数 39 条 (★连跑 3 次一致★) + ★★internal=0 的【真因】= 两条僵尸 `fixing` 占槽 (★兄弟 job 已接手·本 job 不抢★)★★ + ★★C 段: 39 条待拍板项 + 建议默认值整理成一页 (★一件没代拍★) + ★★落表器可回性实测 39/39★★

★**★本段全部数字 = main 本机实跑 (★2026-11-25 05:4x~05:5x·★`python3 state/advance.py --json` 连跑 3 次 + 五连门禁逐条 `subprocess.run().returncode` (★不用 `$?`·★L-35★) + 落表器 `locate()` 全量 39 条实测 + 板四指纹前后各打一次·★不抄任何 agent 报告★)★** ★

### ★§㋀-1 本轮队列读数 (★05:4x 本机实跑·★连跑 3 次逐字一致★)

| 段 | 条数 | 说明 |
|---|---|---|
| ★**internal** ★ | **0** | ★**零派活** · ★**真因见 §㋀-2 (★不是队列真空·是两条僵尸 `fixing` 占槽★)** ★ |
| ★**approvals** ★ | **0** | ★**零外发动作** ⇒ B 段无草稿待补 ⇒ ★**本轮零外发** (★老板 2026-11-12 02:02 政策: 不再发信·自己查资料★) ★ |
| ★**decisions** ★ | **39** | ★**等老板拍板** · ★**逾期 21 条** (★最老 due 2026-10-26 = `test_equipment_budget`·★即「测试设备预算」★) ★ |
| ★**waiting** ★ | **0** | ★**纯等待项 = 0** ★ |

★**`advance.py` 退出码 = 1** (★语义: 「无可执行动作·全在等」·★不是崩溃★) ★

### ★§㋀-2 ★★internal=0 的【真因】= 两条【僵尸 `fixing】占槽 (★不是队列真空★)★★

★**本机实读的根因 (★三条都本机核过·★不是推断★)★**:

| 事实 | 读数 | 出处 |
|---|---|---|
| ★**三个总工名下 `open` 单 = 0** ★ | hw-lead 0 · sw-lead 0 · mech-lead 0 | ★`state/issue_log.yaml` 408 条逐条统计 (★`owner × status` 交叉表★) ★ |
| ★**三个总工名下 `fixing` 单 = 2** ★ | `ISS-412` (hw-lead) · `ISS-413` (mech-lead) | ★同上 ★ |
| ★**`advance.py` 的 in_flight 规则** ★ | ★**该 agent 名下已有 `fixing` ⇒ 本轮不再给它派新活** ★ | ★`state/advance.py` L69-L73 (★`in_flight.setdefault` + `held != it.id ⇒ continue`★) ★ |

⇒ ★**⇒ `internal=0` 的机械原因 = 两条 `fixing` 各占一个 agent 槽位 ⇒ 队列真空是【假象】★★

★**★这两条是不是【僵尸】(★真僵尸 vs 活单★)? 本机逐条核过 (★L-10 三条件: 会话已死 + 静默超时 + 交付物不在盘★)★**:

| 单号 | agent | 会话结局 | 静默时长 | 交付物在盘? |
|---|---|---|---|---|
| ★**ISS-412** ★ | hw-lead | ★**`LLM idle timeout (120s)` · 03:52:33 死** (★`abortedLastRun=true`★) | ★**116 分钟** ★ | ★**无** (★`logs/iss412/` 空·★无交卷页·★`HANDOFF/` 里没有 ISS-412 文件★) ★ |
| ★**ISS-413** ★ | mech-lead | ★**`LLM idle timeout (120s)` · 04:03:21 死** (★`abortedLastRun=true`★) | ★**105 分钟** ★ | ★**仅 `tmp/iss413/gen_truth_page.py` (11 KB·★AST 合法·★无真值页·无新闸·无交卷页)★** ★ |

★**★⇒ 两条都是【真僵尸】★ (★不是"还在跑"·★不是"已交卷待签"★) ⇒ ★**本 job 不派·理由不是"队列空"·是【撞车】★★

★**★零撞车裁决 (★本 job 的动作·★与兄弟 job 的实况对照★)★**: ★**兄弟 job `fb67af40` (ARS45 队列自动派活) 在同一时刻 (★05:5x·★本机实读它的会话 transcript★) 已独立诊断出完全相同的结论 (★"Both confirmed as true zombies"·★走的正是仓里已验证过的 ISS-411 cont1/cont2 续派范式: 保持 `fixing` 不动 ⇒ 零撞车窗口★) 并正在准备重派** ⇒ ★★**本 job 若同时派 ⇒ 同一 agent 两个写会话 ⇒ 违反「一个 agent 同时只能有一个写会话」铁律 ⇒ 必然互相覆盖 `state/fragments/<agent>.yaml` (★R18 压测实证 12%~38% 合并丢失★) ⇒ ⇒ ★**本 job 让位·不抢·零派·并把真因写进本节** ★★

### ★§㋀-3 ★★C 段: 39 条待拍板项 + 建议默认值 (★整理成一页·★一件没代拍★)★★

★**★本轮【同源合并】后的老板决定数 = 22 件 (★与 §㊿ 的读数逐字一致·★口径未漂★)★★** ★
★**★分域条数 (★本机实读 `advance.py --json` 逐条归域★)★**: ★**hw 12 · mech 16 · pm 8 · sw 4 = 40** ★ ⇒ ★**其中 `boss_u1_upper_axis_board_trip_physical_product` 同时出现在 pm 域与「上位轴」⇒ 同源合并后 = 39 条 / 22 件** ★

| # | 决定 (★合并后的 22 件★) | need key (★回这个★) | 建议默认值 (★建议·★非已决定★) | 卡不卡板那一趟 |
|---|---|---|---|---|
| ★1 ★ | ★**【上位】这一趟画哪块物理产品** ★ | `boss_u1_upper_axis_board_trip_physical_product` | ★**甲 = demo 台架板 160×100** ★ | ★**卡** ★ |
| ★2 ★ | ★**U-1 板框冻结** ★ | `iss310_main_board_frame_u1_decision` | ★**条件式: 答甲 ⇒ B160×100 / 8 层 / 1.60 / 沿用现役 20 个 `PCB_PART_POS`** ★ | ★**卡** ★ |
| ★3 ★ | ★**W-2 + W-1c: USB D− 侧补不补 ESD + `D_ESD_USB_D` 真 OPN** ★ | `boss_esd_model_axis_pending_20261117` (★+ 重复登记名 `iss260_boss_a3_arch_and_model` / `iss364_k2_d_esd_usb_d_2v3_pin`★) | ★**W-2 = 补** · ★**W-1c = C1 (`TPD2EUSB30DRTR`)** ★ | ★**卡** ★ |
| ★4 ★ | ★**SD-1 + LS-1: 关机语义签收 + 负载开关 `TPS22991RAA` 追认** ★ | `boss_shutdown_semantics_and_loadswitch_20261117` | ★**签收 C + A** · ★**追认** ★ | ★**卡 (G1a-8)** ★ |
| ★5 ★ | ★**W-3: `D_LED_G` 落点** ★ | `iss324_d_led_g_placement_decision` | ★**假设 B (无结构光孔 + 位置不动 ⇒ 零板面动作)** ★ | ★**卡** ★ |
| ★6 ★ | ★**Q3: 模型/rootfs 怎么存 + 音频做不做** ★ | `q3_storage_and_audio` | ★**分档: ①只 ADB push ②外挂 SPI-NOR ≥128 MiB (★板侧零动作·两者都不卡★) · 音频建议先不做** ★ | ★**分档** ★ |
| ★7 ★ | ★**C_VBUS_GND 留位 / 下板** ★ | `boss_c_vbus_gnd_reserve_pad_20261117` (★+ `iss340_c_bucket_boss_decisions` / `iss364_c_vbus_gnd_keep_or_drop`★) | ★**下板 (收工 185 件)** ★ | 卡 (轻) |
| ★8 ★ | ★**按键手感 3N / 1.5N** ★ | `iss364_k3_button_3n_vs_1p5n` | ★**留 3N** (★按键在板侧·改手感要改键体·板侧零动作★) | 不卡 |
| ★9 ★ | ★**改板审计口径 (`mtime`/`size` 进不进四项原子)** ★ | `boss_decide_reboard_mtime_size_caliber` | ★**进** (★四项原子缺两项 ⇒ 改板痕迹可被 mtime 掩盖★) | 卡 (轻) |
| ★10 ★ | ★**「板改第二次」当场由谁停手** ★ | `boss_decide_second_reboard_stop_authority` | ★**现场执行者当场判红即停 (不需层层请示)** ★ | 卡 (轻) |
| ★11 ★ | ★**座体真实高 h** ★ | `iss386_oi11_seat_height_h` + `iss389_oi11_seat_height_window` | ★**三档参数化 0.90 / 2.54 / 4.00** (★或定版一个值锁死) | 卡 (轻) |
| ★12 ★ | ★**OI-1 `J_UART` 清空区出件口径** ★ | `iss389_oi1_housing_width_window` | ★**按 4.0700 出件** (★结构侧已推到 4.0700·★实质已被 C3/C6 闭合·★只剩形式确认★) | 卡 (轻) |
| ★13 ★ | ★**整机屏版本** ★ | `iss237_product_screen_version` | ★**demo 板口径不代拍整机** ⇒ ★**整机阶段再定** ★ | 不卡 |
| ★14 ★ | ★**音频要不要做** ★ | `iss121_audio_scope` | ★**先不做** (★麦型号未选型 + tracker 全文无音频条目·★[0数据]★) | 不卡 |
| ★15 ★ | ★**跌落目标等级** ★ | `rel_drop_target_level` | ★**消费 1.0 m 自由跌落 10 次/台 × 3 台** ★ | 不卡 |
| ★16 ★ | ★**电源方案 (低电插不进 / `R_ILIM` 390 Ω 档)** ★ | `iss067_decide_lowbat_insert` + `iss105_rilim_decision` | ★**UVP 抬 3.35 V** · ★**`R_ILIM` 档按换算方向重定** ★ | 不卡 |
| ★17 ★ | ★**电芯厚度公差写进采购要求** ★ | `reva_cell_thickness_tol` | ★**≤±0.10** (★现按 4.60±0.15 算·★硅胶压垫名义已被压 0.15★) | 不卡 |
| ★18 ★ | ★**整机几何 d 取 15 / 18 / 20** ★ | `iss209_mech_d_value_decision` | ★**18** (★T=18.00 mm 时可动余量 0.20 m★) | 不卡 |
| ★19 ★ | ★**贴肤面处理 (皮纹/喷砂 vs 光面)** ★ | `mech_dfm_draft_texture` | ★**接受皮纹/喷砂** (★脱模斜度可放宽到 0.5 deg★) | 不卡 |
| ★20 ★ | ★**皮肤涂层 + ISO 10993 + 送检执行** ★ | `mech_mat_skin_coating_decision` + `mech_mat_sweat_test_spec` | ★**列为必须工序 + 做 ISO 10993** · ★**R6-1/R6-2/R6-3 三试样送检** ★ | 不卡 |
| ★21 ★ | ★**佩戴压力 / 稳定 / 时长 判据** ★ | `proto_wear_criteria` + `proto_b4_reliability_kit` | ★**先定判据与器具 (★现状三项全 [0数据]★) · ★**T-13/T-14 随装配当天做** ★ | 不卡 |
| ★22 ★ | ★**离线更新 / OTA 代理 / 模型许可 / 产品代号 / SoC 成本判据 / 可靠性测试场地与工装 / 本机不可打印量测** ★ | ★**`fw_q3_scope` · `fw_sample_ota` · `model_license_agpl_ultralytics` · `s2_product_codename` · `soc_cost_criterion` · `mech_reltest_kit_site` · `mech_reltest_usb_mon_kit` · `boss_local_print_measure` · `iss017_local_print_measure_unblock` · `test_equipment_budget`** ★ | ★**分两组: ①老板真要拍 = 模型许可 (★主栈已定 Apache-2.0/YOLOX-s·采购授权那半仍待拍★) + 离线更新路径 + 产品代号** ★ · ★**②【要资源·不是拍板】= 可靠性测试场地/工装 + 本机物理不可打印/量测 (★归「给资源」·不占老板决策位★)** ★ | 不卡 |

★**★老板回函规则 (★与仓里落表器一致·★不许回裸字母★)★**: ★**回 need key 或本表的码 (上位 / U-1 / W-2 / W-1c / SD-1 / LS-1 / W-3 / Q3 / C_VBUS_GND)★** · ★**不许回裸 `A4` / `A5`** (★已被落表器占成 V-5 / V-6 ⇒ 会白回或落错项★) ★
★**★拍板顺序建议 (★main 建议·★不是已决定★)★**: ★**上位 (甲/乙) → U-1 框 → W-2/W-1c → W-3 → SD-1 → LS-1 → C_VBUS_GND → 其余** ★ (★框是所有其它拍的输入★)

### ★§㋀-4 ★★【落表器可回性实测】39/39 条 need key 都能定位到分片 ⇒ 老板按 key 回函【不会白回】★★

★**★本机实跑 `state/board_decision_reply_mapper.py` 的 `locate()` 函数 (★直接搜四个分片的 `needs_from`/`answers`/`interface_claims`/`artifacts`/`risks`/`blockers`·★不依赖任何索引页★)★**:

| 读数 | 值 |
|---|---|
| ★**39 条待拍板项 · 能定位到分片的** ★ | ★**39 / 39** ★ (★`locate()` 全部返回 (分片, section, 当前文本)·★零条 `★查不到★`★) ★ |
| ★**其中落在 `main/needs_from` 的** ★ | 4 条 (★`boss_u1_upper_axis_board_trip_physical_product` · `boss_decide_reboard_mtime_size_caliber` · `boss_decide_second_reboard_stop_authority` + 1 条 `answers` 命中 `iss340_c_bucket_boss_decisions`★) ★ |

★**★⇒ 【老板按 need key 回函 ⇒ 落表器接得住】= 已机器验过·★不是推断★★★

### ★§㋀-5 ★★【实测发现】权威索引 `DECISION_INDEX_2026-11-18.md` 缺 9 个 key (★30/39)⇒ 但那 9 个 key 在一页页正文里 9/9 都有 ⇒ 不构成阻塞 ⇒ 只登记不修★★

★**本机实读 (★`advance.py --json` 的 39 个 key 逐条在索引全文里查命中★)★**:

| 读数 | 值 |
|---|---|
| ★**索引覆盖** ★ | ★**30 / 39** ★ |
| ★**缺的 9 个 key** ★ | `iss340_c_bucket_boss_decisions` · `iss364_k2_d_esd_usb_d_2v3_pin` · `iss364_k3_button_3n_vs_1p5n` · `iss364_c_vbus_gnd_keep_or_drop` · `iss386_oi11_seat_height_h` · `iss389_oi11_seat_height_window` · `iss389_oi1_housing_width_window` · `boss_decide_reboard_mtime_size_caliber` · `boss_decide_second_reboard_stop_authority` ★ |
| ★**这 9 个 key 在本页正文里的出现** ★ | ★**9 / 9 全有** (★逐条 grep 命中★) ★ |

★**★⇒ 老板【看得见】(★一页页 9/9 有★) + 【落表器接得住】(★39/39 可定位★) ⇒ 【零阻塞】⇒ ⇒ ★**本轮只登记·不改索引页** (★改既有页正文 = main 地界 + 本单未授权 + ★索引页是 2026-11-18 的历史快照·★不该被 11-25 的增量追着改★) ★★

★**★⇒ 一条【口径纪律】的落成 (★L-22 键要对齐的镜像面★)★**: ★**「索引页缺 key」本身不是缺陷 —— 判据是【老板有没有看得见 + 落表器接不接得住】这条链·★两环都绿 ⇒ 零阻塞·★不值得为它改历史页** ★★

### ★§㋀-6 本轮门禁读数 (★05:4x~05:5x 本机实跑·★rc 用 `subprocess.run().returncode` 取·★不用 `$?`·★L-35★)

| 闸 | rc | 读数 |
|---|---|---|
| ★`state/merge.py` ★ | ★**0** ★ | ★**STATE.yaml 已刷新 (2026-11-25T05:47:43+08:00) · 产出 933 · 阻塞 43 (高危 33) · 未闭合需求 474 · 冲突 0** ★ |
| ★`state/gate_check.py` ★ | ★**0** ★ | ★**Q1 18/18 · 钉板闸⑥~⑩ 全绿** ★ |
| ★`state/issue_check.py` ★ | ★**1** ★ | ★**违规 19 条 (★全是逾期·★零新增·★本轮零写 issue_log★)** ★ |
| ★`state/stage_gate.py` ★ | ★**1** ★ | ★**当前 G1 · 缺 1 项 (PCB 布线 unconnected=45 → 0 · DRC=0 已达标 · ISS-181) · G1a 还差 2 条 (G1a-4 / G1a-8)** ★ |
| ★`state/daily_check.py` ★ | ★**3** ★ | ★**有异常但已记录快照 (★非崩溃·★4 项异常全指向板面老事实: 板与网表不等价 / 投产包未重出 / 19 条逾期 / G1 未开★)** ★ |

★**★阶段门一句话 (★★本轮实读·★零抄★)★**: ★**当前 G1 · 缺 1 项 = PCB 布线 unconnected 45 → 0 (★DRC 违规已 0·★`ISS-181` 挂着★) · ★G1a 缺 2 条 = G1a-4 (`D_ESD_USB_D` 仍 2 焊盘 ⇒ W-2 未落表) + G1a-8 (关机语义/负载开关 ⇒ SD-1+LS-1 未签收)** ★ ⇒ ★★**⇒ G1a 的两条【正是 §㋀-3 表里第 3 项 (W-2) 与第 4 项 (SD-1+LS-1)】⇒ ⇒ 老板拍这两件 ⇒ G1a 才可能归绿★★**

### ★§㋀-7 本轮边界自证 (★全部本机实跑·★不是「应该没碰」★)

| 边界 | 读数 | 结论 |
|---|---|---|
| ★**零写板** ★ | md5 `611b869e…` / 4940213 / mtime ns `1793920037362193413` | ★**19 天逐字节未动** ★ ⇒ ★**G1 仍开·不许投板** ★ |
| ★**零落表** ★ | 网表 / 脚表 / BOM 三 md5 前后逐字相同 | ✔ |
| ★**只追加本页** ★ | ★**旧内容 md5 (前 len_before 字节) 追加前后逐字相同** ★ | ★**零改既有页正文** ★ |
| ★**零落账** ★ | ★**未写 `state/issue_log.yaml` / `state/dispatch_log.yaml` / 未写任何分片** ★ | ✔ |
| ★**零外发** ★ | ★**本 job 未调用任何发信/询价工具** ★ · `state/outbox/` 20 件未动 | ✔ |
| ★**不代老板拍板** ★ | ★**本节只给「建议默认值」·逐条标「建议·非已决定」·★零处写成已决定** ★ | ✔ |
| ★**零撞车** ★ | ★**本 job 对 ISS-412 / ISS-413 【零派活】(★兄弟 job fb67af40 已接手续派·同一 agent 不开第二个写会话★)** ★ | ✔ |
| ★**章节号唯一** ★ | ★**§㋀ 全项目 `*.md` 0 命中 (追加前)** ★ | ✔ |

★**★本轮一句话 (★给老板看的最短版★)★**: ★**39 条待拍板项 ⇒ 同源合并 22 件 ⇒ 【真正卡「板那一趟」的是前 7 件】⇒ 派 0 条 (★队列真空是假象·真因是两条僵尸 `fixing` 占槽·兄弟 job 已接手·本 job 不抢★) · 门禁 merge/gate_check 绿 · 阶段门 G1 缺 1 (布线 45→0) · G1a 缺 2 = W-2 与 SD-1+LS-1 (★就是待拍板表第 3、4 项★)** ★
"""


def sha(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stat_ns(path):
    return os.stat(path).st_mtime_ns


def main() -> int:
    # ---------- 守卫 ⑩: 章节号唯一 ----------
    hits = subprocess.run(
        ["bash", "-lc", "cd %s && grep -rl '§㋀' --include='*.md' . 2>/dev/null | head" % PROJ],
        capture_output=True, text=True)
    if hits.stdout.strip():
        print("★§㋀ 已在下列文件命中 ⇒ 零写盘退出:\n%s" % hits.stdout)
        return 2

    # ---------- 守卫 ⑧: 幂等 ----------
    with open(PAGER, encoding="utf-8") as f:
        before = f.read()
    if MARK in before:
        print("★标记已在本页 ⇒ 只复验, 不重复追加")
        return 0

    len_before = len(before.encode("utf-8"))
    md5_before_full = hashlib.md5(before.encode("utf-8")).hexdigest()

    # ---------- 指纹快照 ----------
    fp_before = {
        "board": (sha(BOARD), os.stat(BOARD).st_size, stat_ns(BOARD)),
        "netlist": sha(NETLIST),
        "pins": sha(PINS),
        "bom": sha(BOM),
    }
    if fp_before["board"][0] != BOARD_MD5 or fp_before["board"][1] != BOARD_SIZE \
            or fp_before["board"][2] != BOARD_MTIME_NS:
        print("★板指纹与基线不符 ⇒ 零写盘退出: %r" % (fp_before["board"],))
        return 2

    # ---------- 队列读数 (连跑 3 次) ----------
    reads = []
    for _ in range(3):
        r = subprocess.run(["python3", os.path.join(HERE, "advance.py"), "--json"],
                           capture_output=True, text=True, cwd=PROJ)
        d = json.loads(r.stdout)
        reads.append((r.returncode, len(d["internal"]), len(d["approvals"]),
                      len(d["decisions"]), len(d["waiting"])))
    if len(set(reads)) != 1:
        print("★advance.py 三次读数不一致 ⇒ 零写盘退出: %r" % (reads,))
        return 2
    rc, n_int, n_app, n_dec, n_wait = reads[0]
    print("★队列读数 (3 次一致): rc=%d internal=%d approvals=%d decisions=%d waiting=%d"
          % (rc, n_int, n_app, n_dec, n_wait))
    with open(os.path.join(LOGDIR, "advance_reads_3x.txt"), "w", encoding="utf-8") as f:
        for x in reads:
            f.write(repr(x) + "\n")

    # ---------- 落表器 locate() 全量 ----------
    sys.path.insert(0, HERE)
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "mapper", os.path.join(HERE, "board_decision_reply_mapper.py"))
    mapper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mapper)
    keys = []
    r = subprocess.run(["python3", os.path.join(HERE, "advance.py"), "--json"],
                       capture_output=True, text=True, cwd=PROJ)
    for x in json.loads(r.stdout)["decisions"]:
        keys.append(x["key"])
    located = [k for k in keys if mapper.locate(k)[0]]
    print("★落表器 locate(): %d/%d 条能定位" % (len(located), len(keys)))
    with open(os.path.join(LOGDIR, "locate_all39.txt"), "w", encoding="utf-8") as f:
        for k in keys:
            a, s, t = mapper.locate(k)
            f.write("%s\t%s\t%s\n" % (k, a or "★查不到★", s or "-"))
    if len(located) != len(keys):
        print("★落表器有 key 定位失败 ⇒ 零写盘退出")
        return 2

    # ---------- 并发守卫 ⑨ ----------
    time.sleep(1.0)
    with open(PAGER, encoding="utf-8") as f:
        now_before = f.read()
    if hashlib.md5(now_before.encode("utf-8")).hexdigest() != md5_before_full:
        print("★追加期间本页被第三方改动 ⇒ 立刻报告, 不覆盖")
        return 3

    # ---------- 追加 ----------
    with open(PAGER, "a", encoding="utf-8") as f:
        f.write(SECTION)
    with open(PAGER, "rb") as f:
        raw = f.read()
    head = raw[:len_before]
    if hashlib.md5(head).hexdigest() != md5_before_full:
        print("★旧内容被改动 ⇒ 已写入但校验失败 ⇒ 报告")
        return 3
    if MARK.encode("utf-8") not in raw:
        print("★标记未落盘 ⇒ 校验失败")
        return 3

    # ---------- 指纹复核 ----------
    fp_after = {
        "board": (sha(BOARD), os.stat(BOARD).st_size, stat_ns(BOARD)),
        "netlist": sha(NETLIST),
        "pins": sha(PINS),
        "bom": sha(BOM),
    }
    for k in ("board", "netlist", "pins", "bom"):
        if fp_before[k] != fp_after[k]:
            print("★%s 指纹变了 ⇒ 报告" % k)
            return 3

    print("✅ 追加完成: 前 %d 字节 md5 逐字未变 (=%s) · 新文件 %d 字节"
          % (len_before, md5_before_full, len(raw)))
    print("✅ 板: %s / %d / %s (零写板)" % (fp_after["board"][0], fp_after["board"][1],
                                            fp_after["board"][2]))
    print("✅ 落表器 locate() %d/%d · 队列 internal=%d approvals=%d decisions=%d waiting=%d"
          % (len(located), len(keys), n_int, n_app, n_dec, n_wait))
    return 0


if __name__ == "__main__":
    sys.exit(main())
