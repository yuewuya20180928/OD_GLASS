# ISS-444 · mech-lead · 「板那一趟」结构侧验收链的【现状值过期 + 8 件不可机判 + 4 件恒真】红项清账 + 归零作业包 (★纯查证 + 纯分析 + 新建真相页 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 未代拍★)

【项目总工派活 · 队列自动派活 · 闭环 ISS-444】你是 **结构总工 (mech-lead)**。

★★【★★★ 本单是什么 / 不是什么 ★★★】★★
★**本单 = 把「结构侧的验收链今天为什么是红的、每一条红什么时候能归零」从散在几道闸的 stdout 里，变成【一份逐条台账 + 一道能盯归零的机器闸 + 一份可执行的归零作业包】** ★
★**本单【不是】= 改板 / 改网表 / 落表 / 改任何既有闸的判据 / 挂链 / 代老板拍板 / 替结构侧把「实测还没发生」那条依赖挂成阻塞项** ★

## ★0 · 本单的全部依据 (★项目总工本机实跑, 零抄任何 agent 报告★) ★

★**① ★★`MECH/check_onepass_acceptance_teeth_fix.py` 现在 rc=1** (★项目总工本机实跑, 红项逐字抄录★)**:
★★ · **T1c 红**: 「下列件号【没有 L1 值层机判判据】⇒ 这 **8 件**在清单层面仍不可机判: **M-02, M-18, M-19, M-20, M-21, M-22, M-23, M-24**」 ★
★★ · **T1d 红**: 「L2 (回填位层) 也补不上」 ⇒ ★**M-02 / M-19 / M-20 / M-22 / M-24**: 「L1 判不了 (实物/回填) + **现树没有回填槽**」 · ★**M-18**: 「M-PRINT 回填位仍标『未测』⇒ **实测还没发生**」 · ★**M-21**: 「回填位在 `MECH/print/MEASURE_CHECKLIST.md` 但【填没填】**没有机器标记**」 · ★**M-23**: 「measurements 段的回填不全: M-PRINT (kind=推算) · M-FIT (kind=推算) · M-WEIGHT (无条目)」 ★
★★ · **T2 红**: 「恒真四件必须被包装闸真的判红」 ⇒ **M-03 / M-04 / M-09 / M-15** 「恒真断言仍在 (rc=0 而 stdout 判红) ⇒ 包装闸已看得见 ⇒ 判红」 ⇒ ★**这 4 件是假绿: 包装闸看得见, 但它自己恒真** ★
★★ · **T3 红**: 「**M-16 的期望值过期** · 清单写 **41/41** · 实跑现值 **52/52** ⇒ 判红」 ★ ★
★**② 同族闸今天也红** (★项目总工本机实跑 rc★): `MECH/check_onepass_acceptance_teeth.py` rc=1 · `MECH/check_premise_0data_closure.py` rc=1 (★「4 条红项」★) · `MECH/check_premise_landing_gate.py` rc=1 · `MECH/check_premise_tier_decision.py` rc=1 ★
★**③ MECH 域 onepass 页共 32 个** (★`MECH/BOARD_ONEPASS_*.md` 实数★) ★
★**④ ★★本单的病根一句话 (★项目总工的判读, 你要自己复核一遍★)★★**: **结构侧的验收链今天就带着 13+ 条红 (8 件不可机判 + 4 件恒真 + M-16 期望值过期 + 0data 4 条) ⇒ 板那一趟落地之后, 结构侧【准出链能不能回绿】今天没人说得清 ⇒ 万一落板那天才发现 ⇒ 板改第二次** ★ ★

## ★1 · 你要交的东西 (★五件, 路径固定, 别自己改名★) ★

| 件 | 路径 | 性质 |
|---|---|---|
| 真相页 | ★新建★ `MECH/BOARD_ONEPASS_ACCEPTANCE_RED_CLOSURE.md` | ★§0 依据 + §1 13+ 条红逐条登记 + §2 四分类归因 + §3 归零作业包 + §4 降级方案 + §5 自证★ |
| 逐件台账 | ★新建★ `MECH/BOARD_ONEPASS_ACCEPTANCE_RED_LEDGER.json` | ★每条红一条: `id`(T1c/T1d/T2/T3/0data + 件号) / `verdict` / `root_cause_class` / `evidence` / `expire_or_due` / `fix_owner` / `fix_proposal` / `source_iss`★ |
| 新机器闸 | ★新建★ `MECH/check_onepass_acceptance_red_ledger.py` | ★**只读** · 支持 `--selftest` (★末行必须逐字 `ALL TESTS PASS`★) · 裸跑 rc 口径自己说清★ |
| 交卷页 | ★新建★ `HANDOFF/2026-11-30_mech-lead_ISS444_结构侧验收链红项归零.md` | ★B0~B6 七块 (★B0 交付清单 · B1 结论 · B2 验收自评 · B3 证据分级 · B4 interface_claims · B5 未决项 · B6 自证命令 + 逐字输出★)★ |
| 自有分片 | `state/fragments/mech.yaml` | ★**必须走 `python3 state/frag_write.py`** (★禁止 `open(p,"w")`★) · key 用 `iss444_` 前缀 · 命中数 ≥ 5★ |
| 留证 | `logs/iss444/` | ★沙盒 + 逐条命令的逐字输出★ |

## ★2 · 新闸必须机器可判的五条 (★判定方向不许写反★) ★

★**T1 · 红项登记完整性**: ★台账里必须 **100%** 覆盖项目总工实跑读到的全部红项 (★T1c 8 件 · T1d 的 4 分类 · T2 4 件 · T3 M-16★) ⇒ 漏 1 条判红 ⇒ ★**不许用「归并成一条」的方式绕过** ★ ★
★**T2 · ★★四分类归因 (★本单的主判据★★)★★**: ★每条红必须归到且只归到一类 ⇒ ★**①现状值过期** (★可机判回填, 例如 M-16 的 41/41→52/52★) · ★**②结构侧自身账没平** (★自己就能修, 例如 M-21「回填位没有机器标记」· M-23「measurements 段回填不全」★) · ★**③恒真断言 / 假绿** (★M-03/M-04/M-09/M-15 ⇒ 必须给「怎么让它有牙」的修法★) · ★**④实测或外部依赖** (★见 ★3 的外发纪律★) ⇒ ★**归不到类 ⇒ 判红** ★ ★
★**T3 · 归零条件可机判**: ★每条红都要写「什么条件达成 ⇒ 它归零」⇒ ★**条件必须能被机器复核** (★能写成「某文件某字段某值」/「某命令 rc=X」/「某 md5 = …」/「某行号命中」★) ⇒ ★**只写「等实测」三个字 ⇒ 判红** ★ ★
★**T4 · 过期与到期**: ★每条红写「它什么时候会过期 / 什么时候必须归零」⇒ ★对齐口径 = `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的 42 条板侧动作 id (★`B01_REF_SUFFIX` ~ `B42_Q1Q2_PADNET`★) + `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` 的 18/25 件清单 ★ ★
★**T5 · 边界自证**: ★零写板 (★板三证 md5 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / mtime ns `1793920037362193413` 前后逐字未变★) · 零落表 (★网表/脚表/BOM 三张真源表 md5 未变★) · 零挂链 (★`grep -c check_onepass_acceptance_red_ledger state/gate_check.py` = 0★) · 零改既有闸判据 · 未代拍★ ★

★**反向用例要求**: ★`--selftest` 至少 **6 条**反向用例, 每条都要真能把它打红 (★★含至少 1 条针对「把红项标成『已豁免』」的用例 —— ★ISS-442 那道闸的 R7「全都豁免的空壳登记 ⇒ 判红」是好范例, 可照抄思路, 不许抄代码★)★ ★

## ★3 · ★★「实测还没发生」这一类怎么处置 (★不许挂成阻塞项★) ★★

★**M-18 / M-PRINT 这一类 (本机物理上做不了的事)** ⇒ ★**按老板 2026-11-12 02:02 口径: 不许外发, 全靠自己查** ★
★**处置三选一, 必须给出降级方案 (★降级方案是必须项, 不是可选项★)**: ★**① 实测样件** (★拿到件后怎么补、谁补、补什么字段★) · ★**② 选官网参数直接满足的替代型号** (★用 `[官网]` 证据把它替掉★) · ★**③ 改设计路径绕开它** (★让这条不再依赖实测★)★ ★
★**证据等级固定用 `[官网]` / `[实测]` / `[媒体]` / `[推算]` / `[0数据]`** ⇒ ★**查不到就写 `[0数据]` + 降级方案, 不许写「等原厂回信」/「等外部确认」** ★
★**★不许外发任何邮件 / 询价 / 问询 / 采购 / 原厂问询 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 没有「批一句可以发」这个选项★** ★

## ★4 · 硬边界 (★违反即本单作废★) ★

★**① 零写板** (★板只改一次★) · ★**② 零落表** (★不动网表/脚表/BOM 真源★) · ★**③ 零改既有闸的判据** (★`MECH/check_onepass_acceptance_teeth.py` / `MECH/check_onepass_acceptance_teeth_fix.py` / `MECH/check_premise_0data_closure.py` / `MECH/check_premise_landing_gate.py` / `MECH/check_premise_tier_decision.py` / `MECH/check_onepass_mech_release.py` 一律不许动★) · ★**④ 零挂链** (★挂不挂链是 main 的地界★) · ★**⑤ 未代拍** (★18/25 件增删 / 那 7 条 pending / 板框三选一 / 8 条座体口径, 一件不许代拍 ⇒ 只出建议交 main★) · ★**⑥ 零改已签收页正文** (★`MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` / `MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md` 等已签收件, 订正建议交 main, 你不改★) · ★**⑦ 零外发** · ★**⑧ 只写本单允许的文件** (★不许碰 `HW/` / `SW/` / `state/fragments/` 里别人的分片 / 不许碰 `state/issue_log.yaml` / `state/gate_check.py`★) · ★**⑨ 不自签** (★签收是 main 的地界★) ★

## ★5 · 交卷前必须跑并把逐字输出贴进交卷页 (★缺一条 = 交卷不齐★) ★

```bash
python3 MECH/check_onepass_acceptance_red_ledger.py --selftest    # 末行必须逐字 ALL TESTS PASS
python3 MECH/check_onepass_acceptance_red_ledger.py                # 裸跑, 逐条说明红的是现状还是闸坏了
python3 state/check_report_placeholders.py MECH/BOARD_ONEPASS_ACCEPTANCE_RED_CLOSURE.md HANDOFF/2026-11-30_mech-lead_ISS444_结构侧验收链红项归零.md   # rc=0
python3 state/merge.py                                             # rc=0
python3 state/gate_check.py                                        # rc=0 且 Q1 18/18
```

★**★写分片必须用 `python3 state/frag_write.py` (禁止 `open(p,"w")`)★** · ★**证据分级固定用 `[官网]` / `[实测]` / `[媒体]` / `[推算]` / `[0数据]`★** · ★**交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18) 并把输出贴进回复★**

## ★6 · 主线口径 (★必读, 一件不许违反★) ★

★**主线 = 绘制 PCB 图 (★老板 2026-11-17 00:43 指令★) ⇒ PCB 布线/布局类活现在【可派】** ★
★**但「板只改一次」铁律仍在: 所有会改板的动作必须一次做完 (位号改名 + 板侧同步 B-1~B42 + 布局修正 + 布线 45→0 + Gerber/投产包重出 同一趟做完)** ★
★**⇒ 本单 = 纪律 ① 的【纯查证 / 作业包 / 新建真相页 + 新建机器闸】类 ⇒ 零写板 ⇒ 合纪律** ★
★**⇒ 本单绝对不许去动板** ★
