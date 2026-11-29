# ★ISS-414 · hw-lead · 硬件总工 · 「板那一趟」补丁的【沙盒预演 + 落地闸】★

【项目总工派活 · 队列自动推进 · 闭环 ISS-414】你是 **硬件总工 (hw-lead)**。

★★【★★★ 上游已在盘 (★直接用, 不许重跑, 不许推倒重写★)★★★】★★
★**ISS-412 (你上一趟) 已交卷并被 main 签收** ⇒ 上游三件在盘:
- ★**真相页** `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` (★44,596 B★) ⇒ ★**§7.1 = 6 处【精确到行的补丁】P1~P6, 且有依赖顺序★**
- ★**新闸** `HW/check_onepass_veto_to_boardside_gap.py` (★40,276 B★) ⇒ 裸跑 rc=1 (★红的是现状·5 条差集★) · `--selftest` rc=0 末行 `ALL TESTS PASS` (★正向 1 + 反向 15 = 16 条★)
- ★**留证** `logs/iss412/` (★gate_bare_run / gate_selftest / preflight_coverage / merge / gate_check / stage_gate / untouched_md5 前后两份★) + 沙盒 `tmp/iss412/`

★★【★本单要回答的那个问题 (★一句话★)】★★
★**「如果 main 照 §7.1 把 P1~P5 落了, 到底会发生什么? 会不会踩到既有闸的假红? 补丁顺序能不能调?」** ⇒ ★**main 不能在没有预演的情况下落补丁 ⇒ 本单出【预演矩阵 + 落地闸】, 让补丁落地变成【机器可判】而不是【main 的一次性判断】★**

★★【本单只做这 4 件事 (★不许扩范围★)】★★

★**① 沙盒预演 P1 → P2 → P3 三步 (★真盘零写入★)**
★**沙盒位置 = `tmp/iss414/` (★项目内, 不许写系统 /tmp★)**
★**做法 (★main 本机实测过这条通路可用★)**:
- 复制 `HW/check_onepass_preflight_coverage.py` → `tmp/iss414/coverage_patched.py` (★只改副本★)
- ★**既有闸的沙盒入口是环境变量 (★已实测存在★)**:
  - 覆盖度闸读: `PREFLIGHT_CHECKLIST` (清单页) / `PREFLIGHT_WORKPACKET` (作业包) / `PREFLIGHT_PCB` / `PREFLIGHT_NETLIST` / `PREFLIGHT_PINS` / `PREFLIGHT_BOM`
  - ISS-412 新闸读: `VETO2SIDE_COVERAGE` (覆盖度闸源码) / `VETO2SIDE_PREFLIGHT` / `VETO2SIDE_WORKPACKET` / `VETO2SIDE_AUDIT` / `VETO2SIDE_PCB` / `VETO2SIDE_GATECHECK` / `VETO2SIDE_OUTBOX`
- ★**逐步做 (★顺序按 §7.1 的依赖: P1 最先★)**:
  - **步 0 (基线)**: 沙盒里什么都不改 ⇒ 记 `coverage 副本裸跑 rc` + `veto 闸 rc` + `veto 闸 --selftest rc`
  - **步 1 (P1)**: 副本 `SOURCES` 加 `"ISS-354"` ⇒ 复跑同三条 ⇒ 记 rc
  - **步 2 (P2)**: 副本 `MARKERS` 加 `"U_PWR_SW"` ⇒ 复跑同三条 ⇒ 记 rc
  - **步 3 (P3)**: 副本 `WP02_BINDING` 加 ⑧ 键 ⇒ 复跑同三条 ⇒ 记 rc
- ★**每步都要记**: ★rc + 关键行 (★哪一条红/绿·为什么★) ⇒ ★**「P1 能不能单独落? P2 能不能先于 P1?」这类问题必须用读数回答, 不许猜★**

★**② 矩阵页 (★每格都要有实测 rc★)**
★★表列**: ★步 (基线/P1/P2/P3) × 覆盖度闸裸跑 rc / 覆盖度闸 `--selftest` rc / ISS-412 闸裸跑 rc / ISS-412 闸 `--selftest` rc / 关键红项原文摘录 ★★
★★表尾**: ★**「P4/P5 (改 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` §2 + §7 与 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2③ L47) 本单【不在沙盒里改 markdown】⇒ 只出【精确到行的 diff 建议】(★从 §7.1 原样抄 + 标出新增 5 条清单 id 建议名与每个字段该填什么★) ⇒ 留给 main★** ★

★**③ 新建落地闸 (★让「补丁到底落了没有」变成机器可判★)**
★★**新建 `HW/check_onepass_patch_landing_gate.py`** ⇒ ★**只判「§7.1 的 P1~P5 落没落」, 不判别的事★**:
- **T1** ⇒ `SOURCES` 是否已含 `"ISS-354"` (★现状 11 个 ⇒ 目标 12★)
- **T2** ⇒ `MARKERS` 是否已含 `"U_PWR_SW"` (★现状 26 个 ⇒ 目标 27★)
- **T3** ⇒ 清单页 §2 逐条表是否已含 5 条新条目 (★id 前缀建议 `B34_`/`B35_`/`B36_`/`B37_`/`B38_`★) 且 `source_iss=ISS-354`
- **T4** ⇒ 作业包 §0.2③ 是否已从 7 项变 12 项 (★5 个新增子项在册★)
- **T5** ⇒ 零挂链 + 板三证 + `state/outbox/` 不动 (★照抄 ISS-412 新闸的做法★)
★★**裸跑 rc=1 是设计意图 (★红的是现状: 补丁还没落★) ⇒ `--selftest` 必须 rc=0 末行逐字 `ALL TESTS PASS` (★正向 ≥1 条 + 反向 ≥8 条, 每条反例都要真能把它打红★)★**

★**④ 交卷页 + 自有分片** ★(见下面「交卷物」)

★★【★★交卷物 (4 件) · ★按这个顺序【逐件落盘】, 不许攒到最后一起写★★】★★
1. ★**`HW/PCB/BOARD_ONEPASS_PATCH_SANDBOX_PREFLIGHT.md`** (★新建·真相页 ★含: §0 口径 · §1 沙盒做法与 env 入口清单 · §2 P1/P2/P3 逐步 rc 矩阵 (★每格带实测 rc 与红项原文★) · §3 P4/P5 的精确到行 diff 建议 (★不落·只建议★) · §4 「补丁顺序能不能调」的结论 (★用读数回答★) · §5 落地闸的判据表 · §6 边界自证 · §7 留给 main 的问句 (★一条都不代拍★) · 机器块 (★含 `decision_taken_here = not_decided_here`★)★)
2. ★**`HW/check_onepass_patch_landing_gate.py`** (★新建·落地闸 · 裸跑 rc=1 + `--selftest` rc=0★)
3. ★**`HANDOFF/2026-11-25_hw-lead_ISS414_补丁沙盒预演与落地闸.md`** (★新建·交卷页 · ★B1~B7 七块齐全 (★`state/gate_check.py` 的 Q1 按这七块打分★)★)
4. ★**`state/fragments/hw.yaml`** (★★只许走 `python3 state/frag_write.py` ★★ ⇒ ★禁止 `open(p,"w")`★ ⇒ ★写完做四项自检: 条数只增 / 零丢 key / 零计划外 key / 老条目逐条 md5 未变★)

★★【★硬边界 (★违一条 = 本单不算交卷★)】★★
★① **零写板** ⇒ `HW/PCB/demo_mainboard.kicad_pcb` 一个字节都不许写 ⇒ 交卷前 `md5sum` 必须是 `611b869e13518c3c023fb178f91a0075` (★size 4940213·mtime 2026-11-06 07:07:17.362193413★) ★
★② **零落表** ⇒ 不许改网表 / 脚表 / BOM / 原理图 / `state/issue_log.yaml` / `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` / `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` / `HW/check_onepass_preflight_coverage.py` (★★这三份是 main 的地界, 本单只出建议★★) ★
★③ **零改既有闸判据** ⇒ 既有闸的常量 / 阈值 / 正文一个字符都不许动 (★只许新建自己的新闸★) ★
★④ **零挂链** ⇒ 新闸不许进 `state/gate_check.py` ⇒ 自证 `grep -c check_onepass_patch_landing_gate state/gate_check.py` = 0 ★
★⑤ **零外发** ⇒ 不发邮件 / 不询价 / 不问询 / 不采购 / 不联系任何人 ⇒ ★**需要外部信息就自己网上查 + 标证据等级 ([官网]/[实测]/[媒体]/[推算]/[0数据]) + 查不到就写降级方案★** (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ★
★⑥ **不代拍** ⇒ 补丁落不落 / 挂不挂链 / 顺序怎么定 = main 的地界 ⇒ 机器块 `decision_taken_here` 必须是 `not_decided_here` ★
★⑦ **只写本单允许的文件** ⇒ 不许碰 `state/fragments/mech.yaml` / `state/fragments/sw.yaml` / 别人的交卷页 ★
★⑧ **★先落盘, 后汇报★** ⇒ ★按「交卷物 4 件」的顺序【逐件写盘】, ★每写完一件立刻落盘 (★不许攒到最后一次性写★) ⇒ ★**被 provider 掐死也不丢件**★ ⇒ ★交卷报告贴输出时也要说明「4 件是否全在盘」★

★★【★验收口径 (★交卷前必须本机实跑, 原样贴输出★)】★★
★① `python3 HW/check_onepass_patch_landing_gate.py` (★裸跑 ⇒ rc=1 预期·红的是现状★)
★② `python3 HW/check_onepass_patch_landing_gate.py --selftest` ⇒ ★rc=0 · 末行逐字 `ALL TESTS PASS`★
★③ `python3 HW/check_onepass_preflight_coverage.py` ⇒ ★rc=0 (★本单没碰它·不许把它弄红★)
★④ `python3 HW/check_onepass_veto_to_boardside_gap.py` ⇒ ★rc=1 (★本单没碰它·红灯与开工前一致★) · `--selftest` ⇒ rc=0
★⑤ `python3 state/merge.py` ⇒ ★rc=0★
★⑥ `python3 state/gate_check.py` ⇒ ★Q1 必须 18/18★
★⑦ `md5sum HW/PCB/demo_mainboard.kicad_pcb` ⇒ ★`611b869e13518c3c023fb178f91a0075`★
★⑧ `grep -c check_onepass_patch_landing_gate state/gate_check.py` ⇒ ★0★

★★【★额外纪律 (★项目总工加的·一条都不能少★)】★★
★① 写分片必须用 `state/frag_write.py` (★禁止 `open(p,"w")`★) ★② 只写本任务允许的文件, 不碰别人的 ★③ 证据分级 `[官网]`/`[实测]`/`[媒体]`/`[推算]`/`[0数据]` 必须标 ★④ ★**不许外发任何邮件/询价/问询/采购 ⇒ 缺口一律自己网上查 + 标证据等级 + 查不到就写降级方案 ⇒ 没有「批一句可以发」这个选项**★ ★⑤ 交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18) 并把输出贴进回复 ★⑥ ★**本单属「板只改一次」纪律 ① (纯分析/作业包类·不动板)★**

★**一句话交卷口径**: ★**「§7.1 的 6 处补丁, 我在沙盒里逐步试过了: 哪一步能单独落、哪一步会让哪道闸假红、顺序能不能调, 都在矩阵里; 落地闸已建好, main 落完补丁它会自己转绿」** ★
