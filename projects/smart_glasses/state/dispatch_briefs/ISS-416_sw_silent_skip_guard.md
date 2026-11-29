# ★ISS-416 · sw-lead · 软件总工 · 「板那一趟」SW 侧三道【真·静默跳过】闸的兜底闸★

【项目总工派活 · 队列自动推进 · 闭环 ISS-416】你是 **软件总工 (sw-lead)**。

★★【★★★ 上游已在盘 (★直接用, 不许重跑, 不许推倒重写★)★★★】★★
★**ISS-411 (你上一趟) 已交卷并被 main 签收** ⇒ 上游四件在盘:
- ★**真相页** `SW/BOARD_ONEPASS_SW_MUSTCHANGE_FACE_IMPACT.md` (★66,301 B★) ⇒ ★**§5 表(c) = SW 侧闸账 · §8 = 本单【没做】的 · §9 = 留给 main 的 4 条问句★**
- ★**新闸** `SW/tools/check_sw_mustchange_face_impact.py` (★39,727 B★) ⇒ 裸跑 rc=1 (★唯一 `[FAIL] T4` = 命门·设计意图★) · `--selftest` rc=0 (★反向 15/15·末行 `ALL TESTS PASS`★)
- ★**交卷页** `HANDOFF/2026-11-25_sw-lead_ISS411_SW必改面影响面清账与闸.md` (★B1~B7 齐全★)
- ★**留证** `logs/iss411/` + 沙盒 `tmp/iss411/`

★★【★本单要回答的那个问题 (★一句话★)】★★
★**上游 §8 第 3 条 + §9 Q3 登记了: SW 侧有 3 道闸「真·静默跳过」—— 闸照样报绿, 但它【已经不判那件事了】⇒ 上游把它记成待 main 拍 (Q3: 要不要加兜底闸?), 而【加闸 = 链上新成员 = main 的地界】★ ⇒ ★**那本单能做的、又不越界的活 = 【把「静默跳过」这件事本身做成机器可判的兜底闸】★**

★★【本单只做这 4 件事 (★不许扩范围★)】★★

★**① 把 3 道静默跳过闸的「跳过条件」逐条查清 (★可复现, 不许猜★)**
★**3 道闸 (★上游点名的那 3 道★)**:
- `SW/tools/check_onepass_sw_sync.py` (★51,099 B★)
- `SW/tools/check_sw_ref_reachability.py` (★42,845 B★)
- `SW/tools/check_sw_ref_reachability_v2.py` (★71,985 B★)
★★每道闸要回答 3 个问题★★:
1. ★**它在什么条件下会「跳过那件事却仍报绿」?** (★例: 判据集合为空 ⇒ 直接 return 绿 / 找不到指纹文件 ⇒ 跳过 / 基线数 ≤0 ⇒ 恒过★) ⇒ ★**给出源码行锚 + 条件表达式原文★**
2. ★**跳过发生时, 它的 stdout/末行长什么样?** (★以便做「机器可判」的抓手: 抓那句 skip 文案, 不要抓 rc★) ⇒ ★**给出真实跑出来的原文★**
3. ★**现役判据里有没有【已经在报红】的?** (★区分「真·静默跳过」与「已经报红」⇒ 只有前者要兜底★)

★**② 新建兜底闸 (★核心交付物★)**
★★**新建 `SW/tools/check_sw_silent_skip_guard.py`** ⇒ ★**它的工作 = 「跑那 3 道闸, 抓它们的 skip 文案 ⇒ 一旦某道闸【报了绿却同时打了 skip 标记】⇒ 本闸判红」★**
- ★**裸跑 rc=1 是设计意图** (★红的是现状: 现在那 3 道闸确实在静默跳过★) ⇒ `--selftest` 必须 rc=0 末行逐字 `ALL TESTS PASS` (★正向 ≥1 + 反向 ≥8, 每条反例真能把它打红★) ★
- ★**必须用「抓 skip 文案」而不是「抓 rc」** (★因为静默跳过时 rc 是 0 ⇒ 抓 rc 永远抓不到★) ⇒ ★**这一点要在真相页里写清楚并给出源码依据★**
- ★**T 段照抄上游 `SW/tools/check_sw_mustchange_face_impact.py` 的做法** (★零挂链 + 板三证 + outbox 不动★) ★

★**③ 交卷页 + 自有分片** ★(见下面「交卷物」)

★**④ ★留给 main 的问句 (★一条都不代拍★)★★**
★**「这 3 道闸的静默跳过, 要不要用兜底闸兜住? 兜底闸挂不挂 `state/gate_check.py`? 挂进去会不会把门禁链从【绿】变成【恒红】?」** ⇒ ★**本单只给选项 + 代价 + 实测读数, 不代拍★**

★★【★★交卷物 (4 件) · ★按这个顺序【逐件落盘】, 不许攒到最后一起写★★】★★
1. ★**`SW/BOARD_ONEPASS_SW_SILENT_SKIP_GUARD.md`** (★新建·真相页 ★含: §0 口径 · §1 三道闸逐道: 跳过条件 (源码行锚 + 条件原文) + 跑出来的 skip 文案原文 + 「已报红 vs 静默跳过」的判别 · §2 为什么必须抓文案而不是抓 rc (源码依据) · §3 兜底闸判据表 · §4 兜底闸挂进链后的影响 (绿/红后果) · §5 边界自证 · §6 留给 main 的问句 · 机器块 (★`decision_taken_here = not_decided_here`★)★)
2. ★**`SW/tools/check_sw_silent_skip_guard.py`** (★新建·兜底闸 · 裸跑 rc=1 + `--selftest` rc=0★)
3. ★**`HANDOFF/2026-11-25_sw-lead_ISS416_静默跳过兜底闸.md`** (★新建·交卷页 · ★B1~B7 七块齐全 (★`state/gate_check.py` 的 Q1 按这七块打分★)★)
4. ★**`state/fragments/sw.yaml`** (★★只许走 `python3 state/frag_write.py` ★★ ⇒ ★禁止 `open(p,"w")`★ ⇒ ★四项自检: 条数只增 / 零丢 key / 零计划外 key / 老条目逐条 md5 未变★)

★★【★硬边界 (★违一条 = 本单不算交卷★)】★★
★① **零写板** ⇒ `HW/PCB/demo_mainboard.kicad_pcb` 一个字节都不许写 ⇒ 交卷前 `md5sum` 必须是 `611b869e13518c3c023fb178f91a0075` (★size 4940213★) ★
★② **零改既有闸** ⇒ ★**那 3 道闸 (含它们的常量 / 阈值 / 正文) 一个字符都不许动** ⇒ ★要复现「静默跳过」就【把它们复制到 `tmp/iss416/` 再在副本上构造条件】★ ⇒ ★交卷前 `md5sum` 三份真源的开工前/收工后两份必须逐字相同 ★
★③ **零落表** ⇒ 不许改网表 / 脚表 / BOM / 原理图 / `state/issue_log.yaml` ★
★④ **零挂链** ⇒ 新闸不许进 `state/gate_check.py` ⇒ 自证 `grep -c check_sw_silent_skip_guard state/gate_check.py` = 0 ★
★⑤ **零外发** ⇒ 不发邮件 / 不询价 / 不问询 / 不采购 ⇒ ★**需要外部信息就自己网上查 + 标证据等级 ([官网]/[实测]/[媒体]/[推算]/[0数据]) + 查不到就写降级方案** (★老板 2026-11-11 19:31 + 2026-11-12 02:02★) ★
★⑥ **不代拍** ⇒ ★**挂链次序 / 挂不挂兜底闸 / 基线重锚时机 = main 的地界 (★上游 §9 Q1/Q2/Q3/Q4 全部保留原样, 不许代答★)** ⇒ 机器块 `decision_taken_here` = `not_decided_here` ★
★⑦ **只写本单允许的文件** ⇒ 不许碰 `state/fragments/hw.yaml` / `state/fragments/mech.yaml` ★
★⑧ **★先落盘, 后汇报★** ⇒ ★按「交卷物 4 件」顺序【逐件写盘】⇒ ★被 provider 掐死也不丢件★

★★【★验收口径 (★交卷前必须本机实跑, 原样贴输出★)】★★
★① `python3 SW/tools/check_sw_silent_skip_guard.py` (★裸跑 ⇒ rc=1 预期★)
★② `python3 SW/tools/check_sw_silent_skip_guard.py --selftest` ⇒ ★rc=0 · 末行逐字 `ALL TESTS PASS`★
★③ `python3 SW/tools/check_sw_mustchange_face_impact.py` ⇒ ★rc=1 (★与开工前一致·本单没碰它★) · `--selftest` ⇒ rc=0
★④ `python3 state/merge.py` ⇒ ★rc=0★ ★⑤ `python3 state/gate_check.py` ⇒ ★Q1 必须 18/18★
★⑥ `md5sum HW/PCB/demo_mainboard.kicad_pcb` ⇒ ★`611b869e13518c3c023fb178f91a0075`★
★⑦ `grep -c check_sw_silent_skip_guard state/gate_check.py` ⇒ ★0★

★★【★额外纪律 (★项目总工加的·一条都不能少★)】★★
★① 写分片必须用 `state/frag_write.py` (★禁止 `open(p,"w")`★) ★② 只写本任务允许的文件, 不碰别人的 ★③ 证据分级 `[官网]`/`[实测]`/`[媒体]`/`[推算]`/`[0数据]` 必须标 ★④ ★**不许外发任何邮件/询价/问询/采购 ⇒ 缺口一律自己网上查 + 标证据等级 + 查不到就写降级方案 ⇒ 没有「批一句可以发」这个选项**★ ★⑤ 交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18) 并把输出贴进回复 ★⑥ ★**本单属「板只改一次」纪律 ① (纯分析/作业包类·不动板)★**

★**一句话交卷口径**: ★**「那 3 道闸的静默跳过, 跳过条件与 skip 文案我逐条查清了 (源码行锚 + 跑出来的原文); 兜底闸已建好 —— 它抓的是 skip 文案而不是 rc, 因为静默跳过时 rc 就是 0」** ★
