# ISS-442 · mech-lead · 「板那一趟」板侧 42 条动作清单 ⇄ 结构侧判据的【跨域差集】审计 (★纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表·零改既有脚本★)

【项目总工派活 · 队列自动推进 · 闭环 ISS-442】你是 **结构总工 (mech-lead)**。

★★【★★★ 本单是什么 / 不是什么 ★★★】★★
★**本单 = 纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★
★**本单【不是】= 动板 / 改结构真源 / 改 `MECH/BOARD_GEOM_30MM.md` / 改 `MECH/service_port_check.py` 等受保护判据脚本 / 改 `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` 的 25 件清单 / 改既有闸判据 / 挂链 / 代老板拍板 / 代拍板框三选一 / 自签 `state/issue_log.yaml`** ★

★**本单要回答的唯一问题**: ★**「今天 (11-30 11:42) 板侧动作清单从 33 条长到 42 条 —— 那 9 条新动作, 有没有哪一条会让结构侧的判据/前提变过期?」** ★

---

## ★0 · 题面基线 (★全部本 job 本机实读 + 本机实算, 零抄任何 agent 报告★) ★

★**① 板侧清单今天 11:42 变了 (★本 job 实读 mtime★)**
★**`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md`** = ★**128,637 B · mtime `2026-11-30 11:42:52`★** ⇒ ★**比本 job 派活时的板侧动作规格页 (`HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md` = 77,736 B · mtime `09:57:39`) 晚 1h45m★**
★**★**⇒ ★**板侧清单今天早上被改过了, 而结构侧的东西【一件都没跟着动】★★**

★**② ★★今天那 9 条新动作 (★本 job 从生成器 `state/_iss277_build_preflight.py` 逐条实读出来的原文, 零抄★)** ★
★**★**这 9 条的 id 与原文逐字 (★`state/_iss277_build_preflight.py` 里 `ITEMS_RAW`★)** ★

| # | id | 原文 (★本机实读★) | 来源单 |
|:--:|---|---|---|
| 1 | ★`B34_ID_DETECT_ENC` ★ | ★ID_DETECT_0 / ID_DETECT_1 编码网络重做: 10k 上拉到 VDD_3V3_IO 打进 1.8V 域 SARADC = 过压 + 只有 2 态 ⇒ 改成 0~1.8V 内分压码★ | ISS-427 |
| 2 | ★`B35_LIGHT_5V_SOURCE` ★ | ★LIGHT_5V 相机 VCC5V 板面无源: 整网只有 3 个焊盘 + 1 段铜 ⇒ 补一颗真 5V 源器件 + 走线重画 + D_ESD_LIGHT 选型★ | ISS-427 |
| 3 | ★`B36_LED_G_ESCAPE` ★ | ★LED_G 逃逸策略: J_SOM_P4 0.40mm 针距把 LED_G 掐到 0.2000mm 边缘净距 (零裕量) ⇒ 换层 / 换过孔 / 让 LED_B 改道; 连带 LED_G_D 铜段数 = 0★ | ISS-427 |
| 4 | ★`B37_TP_CSI_RELOC` ★ | ★TP_CSI_* 四只测试点落位挪出 SOM_AREA 承载区 (框外, 净空 ≥ CRIT 0.60mm) + 3 个已布铜网重布 (CSI_D0_D0_N 自身网 0 铜 ⇒ 零额外代价)★ | ISS-430 |
| 5 | ★`B38_SOM_PIN1_SILK` ★ | ★4 个 SoM 座 (J_SOM_P1..P4) 加 pin-1 极性丝印/缺口标注 (F.SilkS) —— 母座无防呆, 装反 = 101 处 GND 接到带电信号 = 硬短★ | ISS-354 |
| 6 | ★`B39_LOADSW_UQFN4_LAND` ★ | ★两只【必装】负载开关 U_EN_SW / U_PWR_SW 的 land 还是通用模板 (4 pad 0.6x0.9mm 双排 1.27mm · bbox 4.10x5.10mm) ⇒ 换 UQFN-4 (RAA) 真 land (4 脚单排 @0.4mm pitch · 0.85x0.75mm)★ | ISS-354 |
| 7 | ★`B40_FP_5REF_SWAP` ★ | ★5 个 ref 换最终 OPN 的真封装: Q1/Q2 → VSON-8 3.3x3.3 · U_BATPROT → WSON-6 1.5x1.5 (DSE) · U_LDO_S28 → X2SON/DQN 1.0x1.0 · U_SUPV → SOT-23-6 (DBV)★ | ISS-354 |
| 8 | ★`B41_FP_TPS7A20_FAMILY` ★ | ★同族 6 只 TPS7A20 LDO (U_LDO_IO18/U_LDO_L18/U_LDO_S12/U_LDO_IO33/U_LDO_S18B/U_LDO_L33) 的封装几何一并改正 —— 只改 5 个 ref 会留下 100+ 个占位封装 ⇒ 板 md5 变第二次★ | ISS-354 |
| 9 | ★`B42_Q1Q2_PADNET` ★ | ★Q1/Q2 板面 pad→net 按真实脚号重排 (pad2=G/pad3=S/pad4=G/pad5-8=D) + 拆 BAT_GATE 共网 + 符号补 8 脚★ | ISS-412 老账 |

★**★**⇒ ★**本 job 已核: ★**这 9 条的 id, 在整个 `MECH/` 目录里命中数 = 0 / 0 / 0 / 0 / 0 / 0 / 0 / 0 / 0 (★九条逐条实跑★) ⇒ ★**结构侧【一条都不知道这 9 件事】★★ ★**

★**③ ★★那 9 条里, 至少 4 条【直接动结构侧的量】—— 这是本单的判据来源 (★本 job 逐条实读原文后判的, 你必须自己复核★)** ★

| 新动作 | 动的是结构侧哪个量 | 结构侧哪个件会因此过期 |
|---|---|---|
| ★`B37_TP_CSI_RELOC` ★ | ★**TP_CSI_* 挪出 SOM_AREA 承载区, 净空 ≥ CRIT 0.60mm** ★ | ★结构侧 4 份文件提到 `TP_CSI` (★`MECH/BOARD_ONEPASS_OPTIONC_C2_INNER_LAYER_COST.md` / `MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md` / `MECH/check_optionc_c2_layer_cost.py`★) ⇒ ★**TP 落位变了 ⇒ 这几份里的坐标还成立吗?** ★ |
| ★`B39_LOADSW_UQFN4_LAND` ★ | ★**land 从「4 pad 0.6x0.9 双排 1.27mm · bbox 4.10×5.10mm」改成「UQFN-4 4 脚单排 @0.4mm pitch · 0.85×0.75mm」** ★ | ★**这是几何变了 ⇒ 结构侧的【座体/占位/courtyard 判据】读的是 bbox ⇒ 旧的 4.10×5.10 还成立吗?** ★ |
| ★`B40_FP_5REF_SWAP` ★ | ★**5 个 ref 换真封装 (VSON-8 3.3×3.3 / WSON-6 1.5×1.5 / X2SON 1.0×1.0 / SOT-23-6)** ★ | ★★**结构侧的 courtyard 前提在 ISS-393 已判过「通用库件 courtyard 当厂件」是前提错误 ⇒ ★**这 5 个 ref 的封装一换, 前提又变了** ★★ |
| ★`B41_FP_TPS7A20_FAMILY` ★ | ★**6 只 TPS7A20 LDO 的封装几何一并改** ★ | ★★**同上 ⇒ ★**这 6 只是不是也在结构侧的「通用库件 vs 厂件」对比面上? ★** ⇒ ★**`MECH/cross_review_check.py` L555 有 `if r["type"] == "IC" and r["ref"].startswith("U_LDO")` ⇒ ★**本 job 实读命中★ ⇒ ★**结构侧【已经】在按 `U_LDO*` 读封装 ⇒ ★**它们的几何一改, 结构侧读到什么?★★ ★**

★**④ ★★结构侧自己的 25 件验收清单 / 8 条座体口径, 是不是也在【同一个早晨】被算出来的? (★这决定它们【有没有可能】知道那 9 条★)** ★

| 件 | mtime | ★**与板侧清单 11:42 的先后** ★ |
|---|---|---|
| ★`MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md` (★25 件补牙齿页, ISS-436 交卷★) ★ | ★**08:01:33** ★ | ★**早 3h41m ⇒ 【没可能】知道那 9 条** ★ |
| ★`MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` (★座体口径八连问决策包, ISS-439 交卷★) ★ | ★**12:24:16** ★ | ★**晚 42 分钟 ⇒ 【有可能】知道 ★★但本 job 实核: 该页提到 `B33_PIN_LAND_1P27` (1 处), 那 9 条一条没提** ★ |
| ★`MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` (★18 件同批出 + 25 件验收清单★) ★ | ★**2026-11-23 13:46** ★ | ★**早 7 天 ⇒ 【没可能】知道** ★ |
| ★`MECH/BOARD_ONEPASS_PAD_SIZE_COUPLING.md` ★ | ★**2026-11-25 00:57** ★ | ★**早 5 天 ⇒ 【没可能】知道** ★ |

★**★★**⇒ ★**本 job 的判据 (★这是本单的题眼★)**: ★**结构侧【有三份判据页】(★25 件补牙齿 / 座体八连问 / 前提量耦合★) 【全都没有】今天新增的那 9 条板侧动作的记载 ⇒ ★**而其中至少 4 条【明确动结构侧的量】⇒ ⇒ ★**这是一个【跨域差集】, 而不是一个【MECH 内部闭环】★★ ★★**

★**⑤ 本 job 实核: 那 9 条的 id 在 SW 侧也是 0 命中 (★抽了 6 条逐条实跑★)** ⇒ ★**⇒ 差集是【双向的】: 板侧多了 9 条, 结构侧 0 记载, SW 侧 0 记载 ⇒ ★**板那一趟那天, 这 9 条【没有任何一侧的判据覆盖它们】★★**

★**⑥ 差集【不是】从零开始 (★已有两面基础, 你要接上去, 不是重造★)** ★
★**HW 侧已经有**: ★**`HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md`** (★板侧动作规格★) + ★**`HW/check_onepass_boardside_universe_delta.py`** (★板侧项全集的双向差集闸★) + ★**`HW/check_onepass_veto_to_boardside_gap.py`** (★否决项 → 板侧动作的差集闸★) + ★**`HW/check_onepass_patch_landing_gate.py`** (★落地闸★) ★
★**★**⇒ ★**HW 侧【自己那 42 条之间】的差集已经有机闸 ⇒ ★**缺的是【跨到 MECH 侧】的那一刀 ★★**

★**⑦ 本 job 实核: 结构侧自己也有一张【板侧动作的清单】, 但它是【旧的】** ★
★**`MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` 的 §3-1 = 18 件同批出清单 (★mtime 11-23★) ⇒ ★**它是结构侧自认的「板那一趟要一起出的件」, 但它诞生于 11-23 ⇒ ★**那 9 条它一条都没有** ★
★**⇒ ★**本单要问的是: ★**结构侧那 18 件 (★或 25 件★) 【要不要因为那 9 条而增减】? 哪几件? 依据是什么?★★**

---

## ★1 · 你必须做的四件事 (★逐件都要机器读数★) ★

★**① 把那 9 条【逐条】映射到结构侧的判据面** ★
★**你要产出的映射表 (★逐条填满, 不许留空 / 不许写「无影响」而不给依据★)** ★

| 新动作 | 动了哪个结构侧的量 | ★**现读该量** (★现读, 不许抄旧页★) ★ | 结构侧哪个既有判据/前提会因此过期 | ★**过期成什么样** (★仍成立 / 数值已错 / 前提已错 / 需新增件★) ★ | ★**依据 (file:line + 实跑读数)** ★ |
|---|---|---|---|---|---|
| `B34_ID_DETECT_ENC` | | | | | |
| `B35_LIGHT_5V_SOURCE` | | | | | |
| `B36_LED_G_ESCAPE` | | | | | |
| `B37_TP_CSI_RELOC` | | | | | |
| `B38_SOM_PIN1_SILK` | | | | | |
| `B39_LOADSW_UQFN4_LAND` | | | | | |
| `B40_FP_5REF_SWAP` | | | | | |
| `B41_FP_TPS7A20_FAMILY` | | | | | |
| `B42_Q1Q2_PADNET` | | | | | |

★**★★**★**重点盯这 4 条 (★本 job 已判它们明确动结构侧的量★)**: ★**`B37_TP_CSI_RELOC`** (★TP 落位 ⇒ 坐标★) · ★**`B39_LOADSW_UQFN4_LAND`** (★**bbox 4.10×5.10 → 0.85×0.75 ⇒ 几何变了★**) · ★**`B40_FP_5REF_SWAP`** + ★**`B41_FP_TPS7A20_FAMILY`** (★**封装几何 ⇒ courtyard 前提 (★ISS-393 已判过这个前提是错的★) ⇒ 几何一改, 前提再变★**) ★★

★**② 判【结构侧那 18/25 件要不要增减】(★这是老板侧那 13 条待拍的一条输入★)** ★
★**逐件判**: ★**① 这 9 条里有没有哪条【要求结构侧新增一件同批出的件】? (★例: B37 挪 TP ⇒ 结构侧要不要多出一份【挪位后的 TP 落位】? B38 加 pin-1 丝印 ⇒ 要不要多出一份【丝印到位后的人工核验步骤】?★) ② 有没有哪条【让结构侧某件的判据作废】? (★例: 若 B40/B41 换了封装 ⇒ courtyard 前提那条 (★`MECH/BOARD_ONEPASS_FTS_VS_GENERIC_COURTYARD_DELTA.md`★) 的对照物要重取★) ③ 有没有哪条【结构侧今天完全没料到的】?** ★
★**★★**判【要不要新增/作废】是 main 的地界 ⇒ ★**你只给【建议 + 依据】, 一件不许代拍** ★★**

★**③ 审【结构侧那三份判据页】有没有【本单之前就已经过期】的 (★别只盯这 9 条★)** ★
★**本 job 实核的三个可疑点 (★你必须自己验一遍, 别信本 job 的转述★)** ★
★**α** ★**`MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md` 是 08:01 的 ⇒ ★**那时板侧清单还是 33 条 ⇒ ★**它对板侧的引用【可能】已经过期 ⇒ 逐条实读它引了哪些板侧件, 现读板面, 比对 ★
★**β** ★**`MECH/BOARD_ONEPASS_PAD_SIZE_COUPLING.md` (11-25) 的前提量档位是 1.000/1.010/1.110/1.218 ⇒ ★**B39 换 land (1.27 双排 → 0.4 pitch UQFN-4) ⇒ ★**这个前提量表【还管不管 UQFN-4】? ★** ⇒ 若不管 ⇒ ★**B39 要不要把前提量表也扩一档?** ★
★**γ** ★**`MECH/check_onepass_acceptance_teeth_fix.py` 现在 rc=1 (★按设计红★) ⇒ ★**本 job 实跑的红项逐字**: ★**T1c 红 = 8 件 (M-02, M-18~M-24) 没有 L1 值层机判判据** · ★**T1d 红 = L2 回填位也补不上 (M-18 / M-21 / M-23 三处具体原因)** · ★**T3 红 = M-16 期望值过期 (清单写 41/41 · 实跑现值 52/52)** ⇒ ★**★**你的审计要回答: ★**这三条红里, 有没有哪一条的【根因】其实是【板侧动作变了】而不是【结构侧自己没补】? ★★**

★**④ ★★造一道【跨域差集闸】(★本单最有价值的交付物★)** ★
★**★新建★ `MECH/check_onepass_boardside_mech_delta.py`** ★
★**判据 (★本 job 已定方向, 细节你定★)**:
★**T1** ★**跨域差集判据** ⇒ 读板侧动作清单 (★真源 = `state/_iss277_build_preflight.py` 生成的页 / 或直接读生成器★ ⇒ ★**哪个是真源, 你自己判并给理由★) ⇒ 取出全部动作 id ⇒ 与【结构侧自己认领的板侧动作登记】求差集 ⇒ ★**结构侧没认领的 ⇒ 判红** ★
★**★★**★**但要留一道【已登记豁免】的口子 (★不然结构侧每加一条就得改闸★) ⇒ ★**豁免名单放哪 / 谁维护 / 怎么审计, 你自己定, 但必须【登记制 + 可审计】⇒ ★**不许用一个「全都豁免」的空壳豁免糊弄过去** ★★ ★**
★**T2** ★**反向用例** ⇒ ★**在沙盒里往板侧清单加一条动作 ⇒ 闸必须当场判红 (★证明它真在读盘面, 不是写死的清单★)** ★
★**T3** ★**fail-closed** ⇒ 板侧清单读不到 / 结构侧登记读不到 ⇒ 判红, 不许判绿 ★
★**T4** ★**零写板自证** ⇒ 板三证 + 三张真源表 md5 前后逐字未变 ★
★**T5** ★**零挂链自证** ⇒ `state/gate_check.py` 里 grep 本闸名 = 0 ★
★**T6** ★**豁免名单自守** ⇒ 豁免项必须逐条有理由 + 来源单号 ⇒ 空的/无理由的豁免 ⇒ 判红 ★
★**★★**`--selftest` 末行必须逐字 `ALL TESTS PASS`** ★
★**★★**裸跑 rc: ★**现在盘上必然 rc=1 (★那 9 条结构侧一条没认领★) ⇒ ★**红的是现状, 不是闸坏了** ★★** ⇒ ★**且 rc=1 时必须【逐条点名】那 9 条里哪几条没被认领 ★**

---

## ★2 · 交付物 (★五件, 缺一不可★) ★

★**① ★新建★ 真相页 `MECH/BOARD_ONEPASS_BOARDSIDE_MECH_DELTA.md`** (★§0 题面基线 + §1 九条映射表 + §2 18/25 件增减建议 + §3 三份判据页的过期审计 + §4 跨域差集闸用法 + §5 给 main 的决策输入 + §6 证据分级 + §7 未决项★)
★**② ★新建★ 机器闸 `MECH/check_onepass_boardside_mech_delta.py`** (★T1~T6 + `--selftest` 末行 `ALL TESTS PASS`★)
★**③ 自有分片 `state/fragments/mech.yaml`** (★走 `python3 state/frag_write.py --agent mech-lead` 原子写★)
★**artifacts ≥3** · ★**interface_claims ≥3** (★key 用 `iss442_` 前缀·value 只写短规范值·说明进 note★) · ★**needs_from ≥2** (★`to=main` + ★**`waiting_on=agent`**★ ★**★**写 `waiting_on=main` 会被 merge.py 判成「等外部」⇒ 那几条会落进「等外部(老板/原厂/JBD)」桶·反过来让 main 看着像在等外部——而等的人正是 main 自己 ⇒ 必须写 `agent`★ ★**L-51 教训**) · ★**open_questions ≥1** ★
★**④ ★新建★ 交卷页 `HANDOFF/2026-11-30_mech-lead_ISS442_板侧42条⇄结构侧差集.md`** (★B0~B6 块齐全·★占位符 0★)
★**⑤ 留证目录 `logs/iss442/`** (★映射表实算输出 + 闸 selftest 输出 + 反向用例输出 + 三份判据页的现读对照★)

---

## ★3 · 硬边界 (★违反即本单作废★) ★

★**① 零写板** ⇒ 板 `HW/PCB/demo_mainboard.kicad_pcb` 三证 (★md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime ns `1793920037362193413`★) 前后逐字未变 ★
★**② 零落表** ⇒ 网表 / 脚表 / BOM 三张真源表 md5 逐字未变 ★
★**③ 零改既有脚本** ⇒ ★**不许改 `MECH/service_port_check.py` / `MECH/check_jdebug_1p27_clearance.py` / `MECH/check_juart_1p27_clearance.py` / `MECH/check_debug_seat_3d_fit.py` / `MECH/check_onepass_acceptance_teeth_fix.py` / `MECH/check_onepass_seat_caliber_decision.py` 一个字节** ⇒ ★**★**它们全是已签收闸 (★ISS-436/439 的交付物★) ⇒ ★**本单只许【新建自己的闸】+ 【给 main 建议】★ ★**
★**④ 零改既有页正文** ⇒ ★**不许改 `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` 的 25 件清单 / 不许改 `MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md` / 不许改 `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` / 不许改 `MECH/BOARD_ONEPASS_PAD_SIZE_COUPLING.md` / 不许改 `MECH/BOARD_GEOM_30MM.md`** ⇒ ★**★**它们全是已签收件 ⇒ ★**本单只许新建自己的页** ★ ★**
★**⑤ 零改既有闸判据** ⇒ ★**`MECH/check_onepass_acceptance_teeth_fix.py` 现在【按设计红】(★T1c/T1d/T3★) ⇒ ★**本单【不许】把它改绿, 也不许把它改得更红 ⇒ ★**红的是现状★ ★**
★**⑥ 零挂链** ⇒ ★**`state/gate_check.py` 里 grep 本闸名 = 0** ★
★**⑦ 零代拍** ⇒ ★**不许代拍板框三选一 (★甲 B160×100 / 乙 F30A 60×30★) / 不许代拍那 8 条座体口径 / 不许替老板改任何建议默认值** ★
★**⑧ 零外发** ⇒ ★**不许发任何邮件 / 询价 / 问询 (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案** ★
★**⑨ 零自签** ⇒ ★**不许改 `state/issue_log.yaml`** ★
★**⑩ 只写自己那一份分片** ⇒ ★**不许写 `state/fragments/{hw,sw,pm}.yaml`** ★
★**⑪ 沙盒只写项目盘** ⇒ ★**不许往系统 `/tmp` 写 (★本机 `/tmp` 带 usrquota 且配额已满 ⇒ 不指会 EDQUOT 假红★)** ★

---

## ★4 · 交卷前必跑 (★rc 必须全对★) ★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 MECH/check_onepass_boardside_mech_delta.py --selftest   # rc=0 · 末行 ALL TESTS PASS
python3 MECH/check_onepass_boardside_mech_delta.py                # rc=1 (★现状有差集⇒红的是现状★) · 逐条点名
python3 state/check_report_placeholders.py MECH/BOARD_ONEPASS_BOARDSIDE_MECH_DELTA.md HANDOFF/2026-11-30_mech-lead_ISS442_板侧42条⇄结构侧差集.md   # rc=0
python3 state/merge.py     # rc=0
python3 state/gate_check.py # rc=0 · Q1 18/18
```

★**★**交卷页里必须贴上 ★**每条命令的逐字输出**★ ⇒ ★**不许只写「已验证」** ★★**

★**★**纪律: ★**① 每做完一件交付物立刻落盘 (别攒到最后) ② 交卷页 + 自有分片优先 (这两个才是 main 签收的凭据) ③ 时间紧就交「交卷页 + 分片 + 短报告」, 剩下的写进交卷页的「未完成」段, 不许交半份然后什么都不留** ★★**
★**★**理由: ★**子会话随时可能被共因掐死 ⇒ 产物必须先落盘才活得下来** ★★**

---

## ★5 · 额外纪律 (★与本题面一体★) ★

★**① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`)** ★
★**② 只写本任务允许的文件, 不碰别人的** ★
★**③ 证据分级 `[官网]`/`[实测]`/`[媒体]`/`[推算]`/`[0数据]` 必须标** ★
★**④ ★**不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项** ★
★**⑤ ★**主控纪律 (★板只改一次★)**: ★**本单是【纯查证/纯分析/新建闸】类 ⇒ 零写板 ⇒ 合纪律 ①** ★ ⇒ ★**真动板那一趟必须一次做完 (位号改名 + 板侧同步 B-1~B8 + 布局修正 + 布线 45→0 + Gerber/投产包重出 同一趟做完) ⇒ 本单不许碰其中任何一项** ★
★**⑥ ★**主线口径**: ★**当前主线 = 绘制 PCB 图 ⇒ PCB 布线/布局类 ISS 现在【可派】⇒ 本单正属此类** ★
★**⑦ ★**★**不许代老板拍板框三选一 (★甲 B160×100 / 乙 F30A 60×30·回函先跑 `python3 state/board_decision_reply_mapper.py --reply "<原文>"` 撞码当场拒收★) ⇒ 也不许代拍那 8 条座体口径 ⇒ ★**本单的产出只是【给那 13 条待拍补一份跨域输入】★★ ★**
★**⑧ ★**★**结构侧那 9 条的映射表, 【不许】用「本单读到的原文」直接当结论 ⇒ 每个判定都要有【现读读数 + file:line】⇒ ★**本 job 给的表是【题面线索】, 不是【答案】★★ ★**
★**⑨ ★**★**你的跨域差集闸【不许】只做「HW↔MECH 差集」的一个空壳 ⇒ ★**它必须【真读盘面 + 真读结构侧登记 + 逐条点名】+ 【反向用例真能打红】⇒ ★**否则它就是又一道没人跑没人信的闸** ★★ ★**
