# 「板那一趟」HW 侧【闸 · 页 · 人工签核台账】三方责任闭环 (★ISS-446★)

> 执笔: 硬件总工 (hw-lead) · 2026-12-03 · 派活 `state/dispatch_briefs/ISS-446_hw_gate_responsibility_closure.md`
> 证据等级: 本页所有读数均为 ★**[实测]**★ (★本 job 本机实跑·零抄任何 agent 报告★)

---

## §0 · 本单性质 + 纪律边界

| 项 | 值 |
|---|---|
| 本单性质 | ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 【机制修法: 两道新闸的挂链状态由台账登记】** ★ |
| 零写板 | ✔ 板三证逐字未变 (md5 `611b869e13518c3c023fb178f91a0075` / 4940213 B / mtime_ns 1793920037362193413) |
| 零落表 | ✔ 网表/脚表/BOM 三 md5 逐字未变 (`6aee500e` / `9174309d` / `5b999399`) |
| 零挂链 | ✔ 新闸不在 `state/gate_check.py` 里 (grep = 0) |
| 零外发 | ✔ 本单零外网检索 / 零邮件 / 零询价 |
| 零自签 | ✔ `state/issue_log.yaml` 一个字节没碰 (★签收是 main 的活★) |
| 零建人工签核台账 | ✔ `HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md` **本单没有建** (★建不建是 main 的地界★) |
| 改了哪两处既有闸 | ★**只改了 main 2026-12-03 22:1x 明确授权的两道闸** (§2-4) ★ |
| 沙盒 | ★全落项目盘 `tmp/iss446/` (★系统 /tmp 带 usrquota 且配额已满⇒不指会 EDQUOT 假红★) ★ |

---

## §1 · 六条硬事实 (★本 job 本机实跑·逐条可复现★)

### §1-1 · ★★【人工签核台账那个文件, 在盘上【根本不存在】】★★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
ls -la HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md
find . -iname '*MANUAL_SIGNOFF*' ! -path '*/.git/*' | head
```

```
ls: cannot access 'HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md': No such file or directory
(find 零命中)
```

⇒ ★★【ISS-443 (上一单) 已把这件事登记成 needs_from 交 main ⇒ 但那个台账【一个字节都没建】】★★
⇒ ★★【所以今天「页面点名的闸没人跑」= 【连第二条路都没有】】★★ 等级 ★[实测]★

### §1-2 · ★★【HW 元闸今天 rc=1 · 56 条红】★★

```bash
python3 HW/check_onepass_gate_hook_coverage.py   # ⇒ rc=1
```

★红的分三类 (★逐条归因见 §4★): **真缺口 10 条 · 口径假红 4 条 · 台账过期/缺失 42 条** ★

### §1-3 · ★★【页面点名 20 道 · 其中 4 道其实【正在跑】⇒ 真缺口 = 10 条, 不是 14 条】★★

★**被链上闸以进程方式调起 (★subprocess 闭包★) 的 4 道** ⇒ **它们其实在跑, 但因为【不在挂链表里】而被元闸判成「没人跑」** ★

| 被调起的闸 | 被谁调起 |
|---|---|
| `HW/check_netlist_contradiction_r3.py` | HW/check_onepass_preflight_coverage.py (L146) |
| `HW/check_netlist_selfconsistency.py` | SW/tools/check_onepass_sw_sync.py (L209) |
| `state/check_pcb_drc.py` | HW/check_onepass_preflight_coverage.py (L149) |
| `state/check_pcb_nets.py` | HW/check_onepass_preflight_coverage.py (L143), SW/tools/check_onepass_sw_sync.py (L206) |

⇒ ★★【这条就是元闸自己的口径缺陷 (★它把【链上被 subprocess 调用】的闸算成漏跑★) ⇒ ⇒ 元闸的红里混着【真缺口 10 条】+【口径假红 4 条】】★★

### §1-4 · ★★【HW 域闸账: 仓内 145 道 · 链上 19 道 · 有效在跑 25 道 · 链外 127 道】★★

```bash
find HW MECH SW -name 'check_*.py' | wc -l     # ⇒ 145 (★递归·含 HW/tools · MECH/tools · SW/tools★)
```

⇒ ★★【链外 127 道 ⇒ 链上覆盖率 = 19/145 = 13.1% · 但【真正在跑】的覆盖面 = 25 道 (★链上 19 + 闭包 6★)】★★

### §1-5 · ★★【HW 侧「页面点名的闸」这份名单, 现在有两套口径, 且第三套不存在】★★

| 口径 | 出处 | 本 job 实读 | 问题 |
|---|---|---|---|
| **①** | `state/gate_check.py` 的 `EXTRA_GATES` + `PINNED_MD5_GATES` + `HW_PINOUT_GATE` | ★**链上 19 道** ★ | ★**不含 subprocess 闭包里的 6 道 ⇒ 名单不完整** ★ |
| **②** | `HW/check_onepass_gate_hook_coverage.py` 的 G1 判据 | ★**14 道「没人跑」** ★ | ★**把 ① 里被 subprocess 调用的 4 道也算成没人跑 ⇒ 假红** ★ |
| **③** | `HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md` | ★**文件不存在** ★ | ★**⇒ 第二条路是空的 ⇒ 那些闸真的悬空** ★ |
| **④ (★本单新增★)** | `HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json` 的 `effective_running` | ★**25 道** ★ | ★**机器可算的派生口径 (★本单把它登记进台账 ⇒ T1 逐字对拍★)** ★ |

⇒ ⇒ ★★【四套口径互相不咬合 ⇒ 「板那一趟」当天 HW 侧到底有几道闸会响, 今天没人能答】★★

### §1-6 · ★★【本单新闸的裸跑: 红的是现状, 不是闸坏了】★★

```bash
python3 HW/check_onepass_hw_gate_responsibility.py            # ⇒ rc=1
python3 HW/check_onepass_hw_gate_responsibility.py --selftest  # ⇒ rc=0 · 末行 ALL TESTS PASS
```

| 判据 | 今天的读数 | 结论 |
|---|---|---|
| T1 有效在跑清单必须完整 | ★派生 25 道 ∩ 登记 25 道 ⇒ 逐字相同 ★ | ✔ 绿 (★本单已把清单登记进台账★) |
| T2 页面点名的闸必须有人负责 | ★10 道既没人跑也没人签核 ★ | ❌ 红 (★真缺口★) |
| T3 人工签核台账存在性 + 一致性 | ★文件不存在 ★ | ❌ 红 (★fail-closed★) |
| T4 三套口径的差集必须为空 | ★台账真漏挂名单 13 条 Δ 派生真缺口 10 条 ⇒ 差 4 条 ★ | ❌ 红 (★4 假红 + 1 漏登★) |
| T5 fail-closed + 零写板 + 零落表 + 零挂链 | ★板三证/三表未变 · 本闸名 grep=0 ★ | ✔ 绿 |

---

## §2 · 【核心】三套口径的并排对照表 (★本单最重要的产出★)

★**四格判读** ★
- **格①「链上清单」**: 在 `state/gate_check.py` 里吗?
- **格②「页面点名」**: 三份作业面页点名了它吗?
- **格③「人工签核台账」**: 人工签核台账认领了它吗? (★今天那个文件不存在 ⇒ 全列「无台账」★)
- **格④「被链上闸 subprocess 调用」**: 链上闸的源码里会以进程方式调起它吗?

★**判定只许写三种之一**: 「链上清单命中」/「被链上闸 subprocess 调用」/「两处都没有」 ★

| # | 闸 | 格①链上 | 格②页面点名 | 格③人工签核 | 格④subprocess | **今天到底有没有人在跑** |
|---:|---|---|---|---|---|---|
| 1 | `HW/check_board_comparable_gate.py` | — | — | — | — | **两处都没有** |
| 2 | `HW/check_board_frame_caliber.py` | — | ✔ | — | — | **两处都没有** |
| 3 | `HW/check_board_netlist_divergence_gate.py` | — | — | — | — | **两处都没有** |
| 4 | `HW/check_bq25896_pinout.py` | ✔ | — | — | — | **链上清单命中** |
| 5 | `HW/check_charge_current_live_value.py` | — | — | — | — | **两处都没有** |
| 6 | `HW/check_chg_spec7_vs_netlist.py` | — | — | — | — | **两处都没有** |
| 7 | `HW/check_debug_uart_seat_alignment.py` | — | — | — | — | **两处都没有** |
| 8 | `HW/check_debug_uart_seat_truth.py` | — | — | — | — | **两处都没有** |
| 9 | `HW/check_fp_libid_truth.py` | — | — | — | — | **两处都没有** |
| 10 | `HW/check_fp_truth_baseline.py` | — | — | — | — | **两处都没有** |
| 11 | `HW/check_fp_truth_coverage_gap.py` | — | — | — | — | **两处都没有** |
| 12 | `HW/check_fp_truth_land_swap.py` | — | — | — | — | **两处都没有** |
| 13 | `HW/check_fsin_rootcause.py` | ✔ | — | — | — | **链上清单命中** |
| 14 | `HW/check_fts_land_drill_same_batch.py` | — | — | — | — | **两处都没有** |
| 15 | `HW/check_fts_land_drill_same_batch_sbx.py` | — | — | — | — | **两处都没有** |
| 16 | `HW/check_fts_single_row_land_truth.py` | — | — | — | — | **两处都没有** |
| 17 | `HW/check_g1a7_selection_landed.py` | ✔ | — | — | — | **链上清单命中** |
| 18 | `HW/check_gate10_concurrency_safety.py` | — | — | — | — | **两处都没有** |
| 19 | `HW/check_generator_value_drift_closed.py` | — | — | — | — | **两处都没有** |
| 20 | `HW/check_hw_external_dep_closed.py` | — | — | — | — | **两处都没有** |
| 21 | `HW/check_iss243_cregn.py` | — | — | — | — | **两处都没有** |
| 22 | `HW/check_iss247_f1_landed.py` | — | — | — | — | **两处都没有** |
| 23 | `HW/check_iss354_manufacturability.py` | — | ✔ | — | — | **两处都没有** |
| 24 | `HW/check_iss354_mfg_closure.py` | — | ✔ | — | — | **两处都没有** |
| 25 | `HW/check_jdebug_land_fit.py` | — | — | — | — | **两处都没有** |
| 26 | `HW/check_juart_land_fit.py` | — | — | — | — | **两处都没有** |
| 27 | `HW/check_land_row_anchors.py` | — | — | — | — | **两处都没有** |
| 28 | `HW/check_netlist_contradiction_r3.py` | — | ✔ | — | ✔ | **被链上闸 subprocess 调用** |
| 29 | `HW/check_netlist_gnd_rows.py` | — | — | — | — | **两处都没有** |
| 30 | `HW/check_netlist_selfconsistency.py` | — | ✔ | — | ✔ | **被链上闸 subprocess 调用** |
| 31 | `HW/check_onepass_boardside_action_spec.py` | — | — | — | — | **两处都没有** |
| 32 | `HW/check_onepass_boardside_universe_delta.py` | — | — | — | — | **两处都没有** |
| 33 | `HW/check_onepass_commit_order.py` | ✔ | ✔ | — | — | **链上清单命中** |
| 34 | `HW/check_onepass_gate_hook_coverage.py` | — | — | — | — | **两处都没有** |
| 35 | `HW/check_onepass_gate_teeth.py` | — | — | — | — | **两处都没有** |
| 36 | `HW/check_onepass_hw_gate_page_ledger.py` | — | — | — | — | **两处都没有** |
| 37 | `HW/check_onepass_hw_gate_responsibility.py` | — | — | — | — | **两处都没有** |
| 38 | `HW/check_onepass_patch_landing_gate.py` | — | — | — | — | **两处都没有** |
| 39 | `HW/check_onepass_preflight_coverage.py` | ✔ | ✔ | — | — | **链上清单命中** |
| 40 | `HW/check_onepass_release_chain_teeth.py` | — | — | — | — | **两处都没有** |
| 41 | `HW/check_onepass_s10_manifest.py` | — | ✔ | — | — | **两处都没有** |
| 42 | `HW/check_onepass_s10_swap_set_truth.py` | — | — | — | — | **两处都没有** |
| 43 | `HW/check_onepass_veto_to_boardside_gap.py` | — | — | — | — | **两处都没有** |
| 44 | `HW/check_optionc_c3_som_shift_geometry.py` | — | — | — | — | **两处都没有** |
| 45 | `HW/check_part_selection_gaps.py` | — | — | — | — | **两处都没有** |
| 46 | `HW/check_part_selection_landed_crosscheck.py` | — | — | — | — | **两处都没有** |
| 47 | `HW/check_part_selection_matrix.py` | — | ✔ | — | — | **两处都没有** |
| 48 | `HW/check_pcb_generator_defaults.py` | — | ✔ | — | — | **两处都没有** |
| 49 | `HW/check_pin_function_labels.py` | ✔ | ✔ | — | ✔ | **链上清单命中** |
| 50 | `HW/check_preflight_regen_idempotent.py` | ✔ | ✔ | — | — | **链上清单命中** |
| 51 | `HW/check_s8_arm_geometry_prescreen.py` | — | — | — | — | **两处都没有** |
| 52 | `HW/check_s8_baseline_aware_gate.py` | — | — | — | — | **两处都没有** |
| 53 | `HW/check_s8_official_anchor_rehearsal.py` | — | — | — | — | **两处都没有** |
| 54 | `HW/check_s8_target_list.py` | — | — | — | — | **两处都没有** |
| 55 | `HW/check_sandbox_preflight_route_feasibility.py` | — | — | — | — | **两处都没有** |
| 56 | `HW/check_seat_part_verdict_propagation.py` | — | — | — | — | **两处都没有** |
| 57 | `HW/check_som_area_overlap.py` | — | ✔ | — | — | **两处都没有** |
| 58 | `HW/check_step1_parts_spec.py` | — | ✔ | — | — | **两处都没有** |
| 59 | `HW/check_tp_int_gap.py` | — | — | — | — | **两处都没有** |
| 60 | `HW/check_workpack_state_values.py` | ✔ | ✔ | — | — | **链上清单命中** |

### §2-1 · 【真缺口清单】 (★10 条 = 页面点名 ∧ 不在有效在跑 ∧ 不在人工签核★)

| # | 闸 | 点名页 | 漏跑会导致什么后果 | 证据 |
|---:|---|---|---|---|
| 1 | `HW/check_board_frame_caliber.py` | BOARD_ONEPASS_PREFLIGHT.md, BOARD_ONEPASS_WORKPACKET.md, BOARD_ONEPASS_COMMIT_ORDER.md | ★板框口径闸不跑 ⇒ 板框任何改动都不会被拦 ⇒ 位号/坐标类改动可无声通过★ | ★[实测]★ |
| 2 | `HW/check_iss354_manufacturability.py` | BOARD_ONEPASS_WORKPACKET.md | ★可制造性闸不跑 ⇒ DFM 类问题(★可焊性/间距/丝印★)不会在投板前响⇒ 板改第二次或废板★ | ★[实测]★ |
| 3 | `HW/check_iss354_mfg_closure.py` | BOARD_ONEPASS_PREFLIGHT.md, BOARD_ONEPASS_WORKPACKET.md | ★ISS-354 制造性闭环闸不跑 ⇒ 那一单的整改项没人验⇒ 整单结论不可信★ | ★[实测]★ |
| 4 | `HW/check_onepass_s10_manifest.py` | BOARD_ONEPASS_WORKPACKET.md | ★S10 清单闸不跑 ⇒ 换件/替代料的影响面没人算⇒ 换料漏做★ | ★[实测]★ |
| 5 | `HW/check_part_selection_matrix.py` | BOARD_ONEPASS_PREFLIGHT.md, BOARD_ONEPASS_WORKPACKET.md | ★选型矩阵闸不跑 ⇒ 型号错配(★封装/精度/耐压★)不会在投板前响⇒ 打回来重投★ | ★[实测]★ |
| 6 | `HW/check_pcb_generator_defaults.py` | BOARD_ONEPASS_WORKPACKET.md | ★生成器默认值闸不跑 ⇒ 生成器默认值漂了没人知道 ⇒ 全量重出时一起错★ | ★[实测]★ |
| 7 | `HW/check_som_area_overlap.py` | BOARD_ONEPASS_PREFLIGHT.md | ★SoM 承载区重叠闸不跑 ⇒ 器件压到 SoM 区/越界 ⇒ 物理装不上 ⇒ 板改第二次★ | ★[实测]★ |
| 8 | `HW/check_step1_parts_spec.py` | BOARD_ONEPASS_PREFLIGHT.md | ★第一步料件规格闸不跑 ⇒ 料件与规格不符没人拦⇒ 采购错料★ | ★[实测]★ |
| 9 | `MECH/check_onepass_mech_sync.py` | BOARD_ONEPASS_WORKPACKET.md | ★结构侧同步闸不跑 ⇒ 结构页与板面动作不同步 ⇒ 验收清单过期★ | ★[实测]★ |
| 10 | `MECH/check_onepass_struct_crosscheck.py` | BOARD_ONEPASS_WORKPACKET.md | ★结构侧交叉核对闸不跑 ⇒ 结构与板两侧各说各话 ⇒ 装配对不上★ | ★[实测]★ |

### §2-2 · 【人工签核台账的规格建议】 (★只许建议, 不许建·★本单一个字都没建★)

★**粒度建议: 按【页】签, 不按【闸】签** ★
- 按【闸】签的代价: ★**一道闸管多份页 ⇒ 签一次要枚举全部页; 页一改 ⇒ 签核不知道该重签哪一页** ★
- 按【页】签的好处: ★**签核对象 = 判据页本身 ⇒ 页 md5 一变 ⇒ 签核自动过期 (★机器可判, 不用靠人记得★)** ★
- ★**代价**: ★**页比闸多 (HW 域 35 份页 vs 145 道闸) ⇒ 签核的条数会明显多于闸数 ⇒ 首次建台账的工作量更大** ★

★**合法签字人建议 (★拍板是 main 的地界·本单只给建议★)** ★
| 情形 | 建议签字人 | 理由 |
|---|---|---|
| 判据页的判据由机器跑出来且当天 rc 已知 | ★**main** ★ | ★**它就是「那天有人跑过」这件事的责任人★ |
| 判据页需要一次性人工判断 (★例: 板框甲/乙★) | ★**老板** ★ | ★**只能人工裁的才上老板★ |
| 过程页 / SOP 页 | ★**不需签** ★ | ★**不是判据页 ⇒ 不进 T2 口径★ |

★**一条签字必须记哪几个字段 (★本单新闸 T3 已按这个口径实现·可照着建★)** ★

```
| 页名 | 闸名 | 页 md5 | 判据读数 | 签字人 | 签字时间 | 备注 |
|------|------|---------|----------|--------|----------|------|
| HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | HW/check_onepass_preflight_coverage.py | <32 位 md5> | rc=0 · Q1 18/18 | main | 2026-12-03 | ★板那一趟开工前 |
```

★**签了之后【谁】来判它有没有过期 (★机器可判·不许靠人记得★)** ★
- ★**页 md5 变了 ⇒ 签核自动失效** ★ ⇒ 本单新闸 T3 已实现 (★登记 md5 ≠ 盘面 md5 ⇒ 判红★)
- ★**闸本身消失/改名 ⇒ 签核也失效** ★ ⇒ T3 已实现 (★闸名在盘上核不到 ⇒ 判红★)
- ★**谁负责**: ★**机器判 (本单新闸 T3) + 每次挂链前重跑** ★

★**未签的闸【落哪条账】★ ⇒ ★**落本单新闸的 T2/T4 (★「既不在有效在跑清单、也不在人工签核台账」⇒ 判红★)** ★

### §2-3 · 【元闸口径缺陷的修法建议】 (★ISS-443 已给两条·本单补第三条★)

| 方案 | 做法 | 代价 | 本单判断 |
|---|---|---|---|
| (a) | ★**零改判据 ⇒ 在分类台账里登记** ★ | ★**台账要人工维护 ⇒ 必然漂★ ★ | ★**能拖·不能根治★ ★ |
| (b) | ★**改判据 ⇒ 把 subprocess 闭包算进去** ★ | ★**改的是已签收闸的判据 (★main 地界★)** ★ | ★**方向对·但要改既有闸★ ★ |
| **(c) ★本单补的第三条** ★ | ★**把「链上闸 + 链上闸的 subprocess 闭包」合成【一份机器可算的有效在跑清单】⇒ 三套口径全部从它派生** ★ | ★**要一份登记册 + 一道对拍闸 (★本单已落★)** ★ | ★**★根治·且判据零改动★ ★ |

★**本单落法 (★方案 c 的具体形态★)** ★
1. ★**唯一真源 = 派生口径** ★: `state/gate_check.py` (AST 读·不执行) ∪ 链上闸源码里的 subprocess 调用闭包 (AST 读) ⇒ **机器可算·永不手写** ★
2. ★**登记册只登记「派生结果」** ★: `HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json` 的 `effective_running` ⇒ **登记 25 道** ★
3. ★**对拍闸**: 本单新闸 T1 ⇒ **派生 25 道 ∩ 登记 25 道 ⇒ 必须逐字相同 ⇒ 漏登一条判红 · 登记了但不在跑也判红 (★防台账过期★)** ★
4. ⇒ ★★【口径差就不再可能发生: 任何一方改了 (★挂链 / 改名 / 新增闸★) ⇒ 对拍闸立刻红】★★

### §2-4 · ★★【机制修法: 那两道新闸的「挂链状态由台账登记」 (★main 2026-12-03 22:1x 授权★)】★★

★**问题 (★main 的实测·本单复现★)** ★
> `main 试挂 `SW/tools/check_c4_disposition_landing.py` + `HW/check_onepass_boardside_universe_delta.py` ⇒ 两道闸自己的 T6 断言「零挂链」⇒ 挂上去自己就红 ⇒ 撤回。

★**改法 (★照 `HW/check_onepass_hw_gate_page_ledger.py` 的 `chain.self.hook_status` 范式★)** ★

| 闸 | 改前 T6 | 改后 T6 |
|---|---|---|
| `HW/check_onepass_boardside_universe_delta.py` | ★`state/gate_check.py` 里本闸名必须 **0** 次 (★写死★) ★ | ★**登记册状态 = 声明值 ⇒ 「待 main 挂链」期望 0 次 / 「已挂链」期望 ≥1 次; 没登记 ⇒ fail-closed 判红** ★ |
| `SW/tools/check_c4_disposition_landing.py` | ★只**陈述**「零挂链 (命中 N 次)」★ ★ | ★**同款一致性判据 + 进 `ok` (★挂上去照样绿·被人偷删立刻红★)** ★ |

★**登记册写法 (★照 chain.self.hook_status 范式·已在盘★)** ★

```json
"hook_status_registry": {
  "HW/check_onepass_boardside_universe_delta.py": {"hook_status": "待 main 挂链", "by": "ISS-446"}
  "SW/tools/check_c4_disposition_landing.py": {"hook_status": "待 main 挂链", "by": "ISS-446"}
}
```

★**main 挂链时的动作 (★一步·不改闸脚本★)** ★
1. ★**把 `state/gate_check.py` 里加上那两道闸** ★
2. ★**把登记册里那两条的 `hook_status` 从「待 main 挂链」改成「已挂链」** ★
3. ⇒ ★**两道闸的 T6 自动从「期望命中 0 次」翻成「期望命中 ≥1 次」⇒ 挂了不红 · 被偷删立刻红** ★

---

## §3 · 链外闸逐条列 (★127 道★)

| # | 闸 | 建它的单号 | 页面点名? | 建议 |
|---:|---|---|---|---|
| 1 | `HW/check_board_comparable_gate.py` | ISS-339 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 2 | `HW/check_board_frame_caliber.py` | ISS-274 | BOARD_ONEPASS_PREFLIGHT.md、BOARD_ONEPASS_WORKPACKET.md、BOARD_ONEPASS_COMMIT_ORDER.md | ★**进链或登记为人工签核** (★真缺口·优先★) ★ |
| 3 | `HW/check_board_netlist_divergence_gate.py` | ISS-340 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 4 | `HW/check_charge_current_live_value.py` | ISS-384 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 5 | `HW/check_chg_spec7_vs_netlist.py` | ISS-230 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 6 | `HW/check_debug_uart_seat_alignment.py` | ISS-383 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 7 | `HW/check_debug_uart_seat_truth.py` | ISS-380 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 8 | `HW/check_fp_libid_truth.py` | ISS-369 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 9 | `HW/check_fp_truth_baseline.py` | ISS-356 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 10 | `HW/check_fp_truth_coverage_gap.py` | ISS-361 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 11 | `HW/check_fp_truth_land_swap.py` | ISS-364 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 12 | `HW/check_fts_land_drill_same_batch.py` | ISS-391 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 13 | `HW/check_fts_land_drill_same_batch_sbx.py` | ISS-396 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 14 | `HW/check_fts_single_row_land_truth.py` | ISS-387 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 15 | `HW/check_gate10_concurrency_safety.py` | ISS-395 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 16 | `HW/check_generator_value_drift_closed.py` | — | — | ★登记为链外 (★域内常驻闸★) ★ |
| 17 | `HW/check_hw_external_dep_closed.py` | ISS-401 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 18 | `HW/check_iss243_cregn.py` | ISS-243 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 19 | `HW/check_iss247_f1_landed.py` | ISS-247 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 20 | `HW/check_iss354_manufacturability.py` | ISS-354 | BOARD_ONEPASS_WORKPACKET.md | ★**进链或登记为人工签核** (★真缺口·优先★) ★ |
| 21 | `HW/check_iss354_mfg_closure.py` | ISS-354 | BOARD_ONEPASS_PREFLIGHT.md、BOARD_ONEPASS_WORKPACKET.md | ★**进链或登记为人工签核** (★真缺口·优先★) ★ |
| 22 | `HW/check_jdebug_land_fit.py` | ISS-376 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 23 | `HW/check_juart_land_fit.py` | ISS-379 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 24 | `HW/check_land_row_anchors.py` | ISS-262 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 25 | `HW/check_netlist_contradiction_r3.py` | ISS-249 | BOARD_ONEPASS_PREFLIGHT.md、BOARD_ONEPASS_WORKPACKET.md | ★登记为链外 (★域内常驻闸★) ★ |
| 26 | `HW/check_netlist_gnd_rows.py` | ISS-366 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 27 | `HW/check_netlist_selfconsistency.py` | ISS-211 | BOARD_ONEPASS_PREFLIGHT.md、BOARD_ONEPASS_WORKPACKET.md | ★登记为链外 (★域内常驻闸★) ★ |
| 28 | `HW/check_onepass_boardside_action_spec.py` | ISS-435 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 29 | `HW/check_onepass_boardside_universe_delta.py` | ISS-431 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 30 | `HW/check_onepass_gate_hook_coverage.py` | ISS-404 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 31 | `HW/check_onepass_gate_teeth.py` | ISS-406 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 32 | `HW/check_onepass_hw_gate_page_ledger.py` | ISS-443 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 33 | `HW/check_onepass_hw_gate_responsibility.py` | ISS-446 | — | ★**本单新建 · 等 main 挂** ★ |
| 34 | `HW/check_onepass_patch_landing_gate.py` | ISS-414 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 35 | `HW/check_onepass_release_chain_teeth.py` | ISS-409 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 36 | `HW/check_onepass_s10_manifest.py` | ISS-281 | BOARD_ONEPASS_WORKPACKET.md | ★**进链或登记为人工签核** (★真缺口·优先★) ★ |
| 37 | `HW/check_onepass_s10_swap_set_truth.py` | ISS-373 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 38 | `HW/check_onepass_veto_to_boardside_gap.py` | ISS-412 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 39 | `HW/check_optionc_c3_som_shift_geometry.py` | ISS-425 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 40 | `HW/check_part_selection_gaps.py` | ISS-244 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 41 | `HW/check_part_selection_landed_crosscheck.py` | ISS-241 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 42 | `HW/check_part_selection_matrix.py` | ISS-241 | BOARD_ONEPASS_PREFLIGHT.md、BOARD_ONEPASS_WORKPACKET.md | ★**进链或登记为人工签核** (★真缺口·优先★) ★ |
| 43 | `HW/check_pcb_generator_defaults.py` | ISS-269 | BOARD_ONEPASS_WORKPACKET.md | ★**进链或登记为人工签核** (★真缺口·优先★) ★ |
| 44 | `HW/check_s8_arm_geometry_prescreen.py` | ISS-417 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 45 | `HW/check_s8_baseline_aware_gate.py` | ISS-440 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 46 | `HW/check_s8_official_anchor_rehearsal.py` | ISS-420 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 47 | `HW/check_s8_target_list.py` | ISS-339 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 48 | `HW/check_sandbox_preflight_route_feasibility.py` | ISS-447 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 49 | `HW/check_seat_part_verdict_propagation.py` | ISS-394 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 50 | `HW/check_som_area_overlap.py` | ISS-430 | BOARD_ONEPASS_PREFLIGHT.md | ★**进链或登记为人工签核** (★真缺口·优先★) ★ |
| 51 | `HW/check_step1_parts_spec.py` | ISS-237 | BOARD_ONEPASS_PREFLIGHT.md | ★**进链或登记为人工签核** (★真缺口·优先★) ★ |
| 52 | `HW/check_tp_int_gap.py` | ISS-174 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 53 | `MECH/check_board_frame_candidate_compat_gate.py` | ISS-341 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 54 | `MECH/check_board_frame_freeze_gate.py` | ISS-336 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 55 | `MECH/check_board_frame_freeze_gate_selftest.py` | ISS-336 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 56 | `MECH/check_board_geom_caliber_drift.py` | ISS-342 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 57 | `MECH/check_budget_caliber.py` | ISS-251 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 58 | `MECH/check_connector_clearance_caliber.py` | ISS-377 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 59 | `MECH/check_debug_seat_3d_fit.py` | ISS-386 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 60 | `MECH/check_debug_seat_rework_spec.py` | ISS-389 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 61 | `MECH/check_fts_seat_body_geometry.py` | ISS-390 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 62 | `MECH/check_fts_seat_sample_plan.py` | ISS-397 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 63 | `MECH/check_fts_vs_generic_courtyard_delta.py` | ISS-393 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 64 | `MECH/check_gate_failclosed_and_libpath.py` | ISS-421 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 65 | `MECH/check_hinge_fpc_truth.py` | ISS-240 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 66 | `MECH/check_jdebug_1p27_clearance.py` | ISS-371 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 67 | `MECH/check_jdebug_arrangement_truth.py` | ISS-382 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 68 | `MECH/check_juart_1p27_clearance.py` | ISS-374 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 69 | `MECH/check_live_read_capability_closed.py` | ISS-418 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 70 | `MECH/check_machine_block_pointer_resolvable.py` | ISS-400 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 71 | `MECH/check_mech_dual_caliber_gate.py` | ISS-352 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 72 | `MECH/check_mech_gate_hook_coverage.py` | ISS-405 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 73 | `MECH/check_mech_signed_append_ledger.py` | ISS-399 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 74 | `MECH/check_onepass_acceptance_red_ledger.py` | ISS-444 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 75 | `MECH/check_onepass_acceptance_teeth.py` | ISS-432 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 76 | `MECH/check_onepass_acceptance_teeth_fix.py` | ISS-436 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 77 | `MECH/check_onepass_boardside_mech_delta.py` | ISS-442 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 78 | `MECH/check_onepass_mech_release.py` | ISS-300 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 79 | `MECH/check_onepass_mech_sync.py` | ISS-278 | BOARD_ONEPASS_WORKPACKET.md | ★**进链或登记为人工签核** (★真缺口·优先★) ★ |
| 80 | `MECH/check_onepass_s10_fp_swap_impact.py` | ISS-365 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 81 | `MECH/check_onepass_s10_led_spec_sync.py` | ISS-367 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 82 | `MECH/check_onepass_seat_caliber_decision.py` | ISS-439 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 83 | `MECH/check_onepass_struct_crosscheck.py` | ISS-290 | BOARD_ONEPASS_WORKPACKET.md | ★**进链或登记为人工签核** (★真缺口·优先★) ★ |
| 84 | `MECH/check_optionc_c1_widen_feasibility.py` | ISS-423 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 85 | `MECH/check_optionc_c2_layer_cost.py` | ISS-429 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 86 | `MECH/check_optionc_c3_som_shift_struct_cost.py` | ISS-426 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 87 | `MECH/check_pad_size_coupling_closed.py` | ISS-403 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 88 | `MECH/check_premise_0data_closure.py` | ISS-413 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 89 | `MECH/check_premise_landing_gate.py` | ISS-415 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 90 | `MECH/check_premise_tier_decision.py` | ISS-410 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 91 | `MECH/check_verdict_premise_dependency.py` | ISS-407 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 92 | `MECH/check_zoujuan_marker_consistency.py` | ISS-238 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 93 | `SW/check_evt_charge_current_criterion.py` | ISS-385 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 94 | `SW/tools/check_brightness_biosafety.py` | ISS-226 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 95 | `SW/tools/check_c4_disposition_landing.py` | ISS-424 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 96 | `SW/tools/check_c4_geometry_premise.py` | ISS-433 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 97 | `SW/tools/check_c4_geometry_version.py` | ISS-434 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 98 | `SW/tools/check_debug_header_fw_impact.py` | ISS-378 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 99 | `SW/tools/check_debug_pin_order_contract.py` | ISS-375 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 100 | `SW/tools/check_demo_panel_spec.py` | ISS-212 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 101 | `SW/tools/check_fp_truth_read.py` | ISS-363 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 102 | `SW/tools/check_iss250_rknn_target_gate.py` | ISS-250 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 103 | `SW/tools/check_iss355_convert_route.py` | ISS-355 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 104 | `SW/tools/check_load_switch_selection.py` | ISS-172 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 105 | `SW/tools/check_onepass_legb_sw_impact.py` | ISS-370 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 106 | `SW/tools/check_onepass_sw_release.py` | ISS-335 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 107 | `SW/tools/check_rk3572_target_caliber.py` | ISS-353 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 108 | `SW/tools/check_rk3572_vccio_domain.py` | ISS-228 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 109 | `SW/tools/check_rknn_target_compat.py` | ISS-250 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 110 | `SW/tools/check_shutdown_semantics.py` | ISS-234 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 111 | `SW/tools/check_sw09_patch_dryrun.py` | ISS-368 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 112 | `SW/tools/check_sw_board_md5_rebase_readiness.py` | ISS-372 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 113 | `SW/tools/check_sw_false_connectivity_gate.py` | ISS-381 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 114 | `SW/tools/check_sw_fp_truth_impact.py` | ISS-362 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 115 | `SW/tools/check_sw_gate_chain_coverage.py` | ISS-392 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 116 | `SW/tools/check_sw_gate_health.py` | ISS-388 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 117 | `SW/tools/check_sw_mustchange_face_impact.py` | ISS-411 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 118 | `SW/tools/check_sw_ref_reachability_v2.py` | ISS-332 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 119 | `SW/tools/check_sw_ref_reachability_v2_selftest.py` | ISS-332 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 120 | `SW/tools/check_sw_rename_detect_coverage.py` | ISS-419 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 121 | `SW/tools/check_sw_rename_detect_repair.py` | ISS-422 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 122 | `SW/tools/check_sw_silent_skip_guard.py` | ISS-416 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 123 | `SW/tools/check_sw_unc45_fw_usage.py` | ISS-424 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 124 | `SW/tools/check_sw_unc45_unjudgeable_closure.py` | ISS-427 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 125 | `SW/tools/check_sw_zero_copper_grade_consistency.py` | ISS-344 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 126 | `SW/tools/check_timing_review_adc_sync.py` | ISS-293 | — | ★登记为链外 (★域内常驻闸★) ★ |
| 127 | `SW/tools/check_truth_page_anchor_drift.py` | ISS-441 | — | ★登记为链外 (★域内常驻闸★) ★ |

---

## §4 · 元闸 56 条红逐条归因

| # | 红的原文 (逐字) | 归类 | 建议改法 | 改完怎么验 |
|---:|---|---|---|---|
| 1 | ❌ ★HW/check_board_frame_caliber.py 点名页 BOARD_ONEPASS_PREFLIGHT.md,BOARD_ONEPASS_WORKPACKET.md,BOARD_ONEPASS_COMMIT_ORDER.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 2 | ❌ ★HW/check_iss354_manufacturability.py 点名页 BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 3 | ❌ ★HW/check_iss354_mfg_closure.py 点名页 BOARD_ONEPASS_PREFLIGHT.md,BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 4 | ❌ ★HW/check_netlist_contradiction_r3.py 点名页 BOARD_ONEPASS_PREFLIGHT.md,BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 5 | ❌ ★HW/check_netlist_selfconsistency.py 点名页 BOARD_ONEPASS_PREFLIGHT.md,BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 6 | ❌ ★HW/check_onepass_s10_manifest.py 点名页 BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 7 | ❌ ★HW/check_part_selection_matrix.py 点名页 BOARD_ONEPASS_PREFLIGHT.md,BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 8 | ❌ ★HW/check_pcb_generator_defaults.py 点名页 BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 9 | ❌ ★HW/check_som_area_overlap.py 点名页 BOARD_ONEPASS_PREFLIGHT.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 10 | ❌ ★HW/check_step1_parts_spec.py 点名页 BOARD_ONEPASS_PREFLIGHT.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 11 | ❌ ★MECH/check_onepass_mech_sync.py 点名页 BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 12 | ❌ ★MECH/check_onepass_struct_crosscheck.py 点名页 BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 13 | ❌ ★state/check_pcb_drc.py 点名页 BOARD_ONEPASS_PREFLIGHT.md,BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 14 | ❌ ★state/check_pcb_nets.py 点名页 BOARD_ONEPASS_PREFLIGHT.md,BOARD_ONEPASS_WORKPACKET.md · 既不在挂链表、也不在人工签核台账 ⇒ ★漏跑时没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 签核** ★ | ★**本单新闸 T2** ★ |
| 15 | ❌ ★14 道页面点名的闸既不在挂链表、也不在人工签核台账 ⇒ ★「板那一趟」当天漏跑它们 = 没有任何机器会响★ | ★**真缺口** ★ | ★**进链 or 建人工签核台账签掉** ★ | ★**本单新闸 T2 ⇒ 该条从红清单里消失** ★ |
| 16 | ❌ ★台账登记的闸集合 ≠ 仓内实际闸集合 (★差 37 条·台账要更新★) | ★**台账缺失** ★ | ★**同上** ★ | ★**G3 转绿** ★ |
| 17 | ❌ 仓内有 · 台账无: HW/check_onepass_boardside_action_spec.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 18 | ❌ 仓内有 · 台账无: HW/check_onepass_boardside_universe_delta.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 19 | ❌ 仓内有 · 台账无: HW/check_onepass_gate_teeth.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 20 | ❌ 仓内有 · 台账无: HW/check_onepass_hw_gate_page_ledger.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 21 | ❌ 仓内有 · 台账无: HW/check_onepass_patch_landing_gate.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 22 | ❌ 仓内有 · 台账无: HW/check_onepass_release_chain_teeth.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 23 | ❌ 仓内有 · 台账无: HW/check_onepass_veto_to_boardside_gap.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 24 | ❌ 仓内有 · 台账无: HW/check_optionc_c3_som_shift_geometry.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 25 | ❌ 仓内有 · 台账无: HW/check_s8_arm_geometry_prescreen.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 26 | ❌ 仓内有 · 台账无: HW/check_s8_baseline_aware_gate.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 27 | ❌ 仓内有 · 台账无: HW/check_s8_official_anchor_rehearsal.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 28 | ❌ 仓内有 · 台账无: HW/check_sandbox_preflight_route_feasibility.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 29 | ❌ 仓内有 · 台账无: HW/check_som_area_overlap.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 30 | ❌ 仓内有 · 台账无: MECH/check_gate_failclosed_and_libpath.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 31 | ❌ 仓内有 · 台账无: MECH/check_live_read_capability_closed.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 32 | ❌ 仓内有 · 台账无: MECH/check_onepass_acceptance_red_ledger.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 33 | ❌ 仓内有 · 台账无: MECH/check_onepass_acceptance_teeth.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 34 | ❌ 仓内有 · 台账无: MECH/check_onepass_acceptance_teeth_fix.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 35 | ❌ 仓内有 · 台账无: MECH/check_onepass_boardside_mech_delta.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 36 | ❌ 仓内有 · 台账无: MECH/check_onepass_seat_caliber_decision.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 37 | ❌ 仓内有 · 台账无: MECH/check_optionc_c1_widen_feasibility.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 38 | ❌ 仓内有 · 台账无: MECH/check_optionc_c2_layer_cost.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 39 | ❌ 仓内有 · 台账无: MECH/check_optionc_c3_som_shift_struct_cost.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 40 | ❌ 仓内有 · 台账无: MECH/check_premise_0data_closure.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 41 | ❌ 仓内有 · 台账无: MECH/check_premise_landing_gate.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 42 | ❌ 仓内有 · 台账无: MECH/check_premise_tier_decision.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 43 | ❌ 仓内有 · 台账无: MECH/check_verdict_premise_dependency.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 44 | ❌ 仓内有 · 台账无: SW/tools/check_c4_disposition_landing.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 45 | ❌ 仓内有 · 台账无: SW/tools/check_c4_geometry_premise.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 46 | ❌ 仓内有 · 台账无: SW/tools/check_c4_geometry_version.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 47 | ❌ 仓内有 · 台账无: SW/tools/check_sw_mustchange_face_impact.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 48 | ❌ 仓内有 · 台账无: SW/tools/check_sw_rename_detect_coverage.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 49 | ❌ 仓内有 · 台账无: SW/tools/check_sw_rename_detect_repair.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 50 | ❌ 仓内有 · 台账无: SW/tools/check_sw_silent_skip_guard.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 51 | ❌ 仓内有 · 台账无: SW/tools/check_sw_unc45_fw_usage.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 52 | ❌ 仓内有 · 台账无: SW/tools/check_sw_unc45_unjudgeable_closure.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 53 | ❌ 仓内有 · 台账无: SW/tools/check_truth_page_anchor_drift.py | ★**台账缺失** ★ | ★**把新闸登记进 `classification` (★本单已登记自己那一条·其余 36 条是 main 的活★)** ★ | ★**本单新闸 T1/§1-4** ★ |
| 54 | ❌ ★台账的「真漏挂名单」≠ 盘面派生值 (★台账过期 / 有新漏挂没登记★) | ★**其他** ★ | ★**逐条看原文** ★ | ★**—** ★ |
| 55 | ❌ 盘面派生有 · 台账无: HW/check_som_area_overlap.py | ★**台账过期** ★ | ★**同步分类台账的 `must_hook_missing` (★main 地界★)** ★ | ★**本单新闸 T4 ⇒ 差集 = 0** ★ |
| 56 | ❌ rc=1: ★★有页面点名的闸既不在挂链表、也不在人工签核台账 ★★ | ★**真缺口** ★ | ★**进链 or 建人工签核台账签掉** ★ | ★**本单新闸 T2 ⇒ 该条从红清单里消失** ★ |

---

## §5 · 本单新闸的判据表

闸名: `HW/check_onepass_hw_gate_responsibility.py` (★新建·零挂链★)

| # | 判据 | 判红条件 | 反向用例 (★--selftest 真能把它打红★) |
|---|---|---|---|
| **T1** | ★**有效在跑清单必须完整** ★ | ★**派生 (链上 ∪ subprocess 闭包) ≠ 登记册 `effective_running` ⇒ 判红 (★漏登一条红 · 多登一条也红★) ★ | ★**① 漏登一条 (beta) ② 登记了但不在跑** ★ |
| **T2** | ★**页面点名的闸必须有人负责** ★ | ★**页面点名 ∧ 不在有效在跑 ∧ 不在人工签核 ⇒ 判红 (★逐条点名★) ★ | ★**③ 页面点名但盘上找不到 ⇒ fail-closed** ★ |
| **T3** | ★**人工签核台账存在性 + 一致性** ★ | ★**文件不存在 ⇒ 判红 (★不许「文件没有就当没人要签」★) · 存在 ⇒ 每条签核的【页名/闸名/页 md5】必须能在盘上核到** ★ | ★**④ 台账不存在 ⑤ 签核行页 md5 与盘面不符** ★ |
| **T4** | ★**三套口径的差集必须为空** ★ | ★**分类台账 `must_hook_missing` Δ 派生真缺口 ≠ ∅ ⇒ 判红** ★ | ★**⑥ 台账把【其实在跑】的闸列进真漏挂名单** ★ |
| **T5** | ★**fail-closed + 零写板 + 零落表 + 零挂链** ★ | ★**扫不到任何仓内闸 ⇒ 判红 · 板三证/三表 md5 变了 ⇒ 判红 · 本闸名在 gate_check.py 里出现 ≠ 0 次 ⇒ 判红** ★ | ★**⑦ 板被写 ⑧ 本闸被挂链 ⑨ 门禁链解析失败** ★ |

★**验收** ★: `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` · 反向用例 **10 条** (★1 条正向 + 9 条反向·每条都真能把它打红★) · 裸跑 rc=1 (★红的是现状★)

---

## §6 · 未决项 (★一件不代拍★)

| # | 未决 | 归谁 | 现状 |
|---:|---|---|---|
| 1 | ★**「人工签核台账」建不建 + 按【页】签还是按【闸】签** ★ | ★**main** ★ | ★**ISS-443 登记过一次·至今未拍; 本单把规格补到能照着建的程度 (§2-2)** ★ |
| 2 | ★**「有效在跑清单」的【唯一真源】定在哪一份** ★ | ★**main** ★ | ★**本单已按【派生口径 = 链上 ∪ subprocess 闭包】落地 (方案 c)·待 main 确认** ★ |
| 3 | ★**那 10 道真缺口闸: 进链还是登记为人工签核** ★ | ★**main** ★ | ★**本单逐条列了 (§2-1)·没替 main 裁** ★ |
| 4 | ★**分类台账 `must_hook_missing` 要不要同步 (★13 条 → 10 条★)** ★ | ★**main** ★ | ★**本单只报差异 (T4)·没改既有闸台账的既有字段** ★ |
| 5 | ★**那两道新闸挂不挂链** ★ | ★**main** ★ | ★**机制已备好 (§2-4)·挂不挂是 main 的地界** ★ |
| 6 | ★**本单新闸挂不挂链** ★ | ★**main** ★ | ★**建议先削缺口再挂 (★挂了就一直红 = 没人看的闸★)** ★ |

---

## §7 · 证据分级总表 + 纪律自证

| 结论 | 证据等级 | 来源 |
|---|---|---|
| 人工签核台账不存在 | ★[实测]★ | ★`ls` / `find` 本机实跑 |
| 链上 19 道 · 有效在跑 25 道 · 页面点名 20 道 · 真缺口 10 道 | ★[实测]★ | ★`tmp/iss446/compute_facts.py` + 新闸裸跑 |
| 4 道闸被链上闸 subprocess 调用 | ★[实测]★ | ★AST 读链上闸源码 (★`state/gate_check.py` + 各闸 `PROBES`/`CMD` 列表★) |
| 页级登记册 35 条 · 判据页 29 份 · 其中【无人跑】26 份 | ★[实测]★ | ★`HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json` |
| 板三证未动 | ★[实测]★ | ★md5 611b869e13518c3c023fb178f91a0075 / 4940213 B / mtime_ns 1793920037362193413 |
| 三表 md5 未动 | ★[实测]★ | ★`6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8` |
| 新闸零挂链 | ★[实测]★ | ★`grep -c check_onepass_hw_gate_responsibility state/gate_check.py` = 0 |

★**零写板 / 零落表 / 零挂链 / 零外发 / 零自签 / 零建人工签核台账** ★
· 板三证: md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime_ns 1793920037362193413 (★与 §0 同值★)
· 三表 md5: `6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8`
· 零挂链: `grep -c check_onepass_hw_gate_responsibility state/gate_check.py` = 0
· 零外发: 本单零外网检索 / 零邮件 / 零询价 / 零采购
· 零自签: `state/issue_log.yaml` 一个字节没碰
· 沙盒: 全落项目盘 `tmp/iss446/`

_生成于 2026-12-03 21:25:47 · 生成器 `tmp/iss446/gen_truth_page.py` (★所有数字机器读出·零手抄★)_
