# ISS-446 · hw-lead · 「板那一趟」HW 侧【人工签核台账缺位 + 14 道闸无人负责 + 挂链台账四口径】三方闭环清账 + 一道【人工签核台账闸】机器闸

★**本单性质**: ★★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发** ★★
★★**⇒ 合「板只改一次」纪律 ① (先派纯分析/作业包类, 不动板) ⇒ 本单绝对不许碰板 / 不许碰网表真源 / 不许建「人工签核台账」那个文件本身** ★★

---

## ★0 · 本单为什么开 (★本 job 本机实读 + 本机实算, 零抄任何 agent 报告★)

★**① 队列现状**: ★`state/advance.py --json` ⇒ internal **0** / approvals **0** / decisions **40** / waiting **0** ⇒ ★**没有一条 `open` 的内部活可派** ★ (★台账 16 条 open 的 owner = boss 5 + main 11 ⇒ 全在可派域之外★) ★
★★**② 槽位**: ★ISS-443 (hw-lead) 已交卷 ⇒ ★**本 job 独立复核签收 (fixing → verified) ⇒ hw-lead 槽位释放** ★ · sw-lead 槽位 = ISS-445 (★本 job 新开并派出★) · mech-lead 槽位 = ISS-444 (★真在飞 ⇒ 本单不碰★) ★
★★★**③ 本单的事实基础 (★全部本 job 本机实跑, ★零抄任何 agent 报告★)★★★ ★

---

## ★1 · 本 job 实跑出来的六条硬事实 (★逐条可复现★)

### ★1-1 · ★★【人工签核台账这个文件, 在盘上【根本不存在】】★★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
ls -la HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md
# ⇒ ★**ls: cannot access '...': No such file or directory** ★
find . -iname "*MANUAL_SIGNOFF*" ! -path "*/.git/*"
# ⇒ ★**零命中** (★MECH 侧同样零命中★) ★
```
★★**⇒ ★★【ISS-443 (你上一单) 已把这件事登记成 needs_from 交 main (`iss443_manual_signoff_ledger_decision`) —— 但那个台账【一个字节都没建】★★ ⇒ ★★【所以今天 14 道闸的「第二条路」= 空 ⇒ 那 14 道闸真的没人跑也没人知道】★★** ★★

### ★1-2 · ★★【HW 元闸今天 rc=1 · 54 条红】★★ (★本 job 实跑逐字★)

```bash
python3 HW/check_onepass_gate_hook_coverage.py    # ⇒ rc=1 (★本 job 实跑★)
```
★★| 读数 | 逐字 |★★
★★| 红项总数 | **54** |★★
★★| **总纲** | ★**「14 道页面点名的闸既不在挂链表、也不在人工签核台账 ⇒ ★「板那一趟」当天漏跑它们 = 没有任何机器会响」** ★ |★★
★★| 逐条点名 (★前 4 条, 本 job 实读★) | ★`HW/check_board_frame_caliber.py` (点 3 页) · ★`HW/check_iss354_manufacturability.py` · ★`HW/check_iss354_mfg_closure.py` · ★`HW/check_netlist_contradiction_r3.py` … |★★

### ★1-3 · ★★【那 14 条里, 有 4 条其实【正在跑】⇒ 真缺口是 10 条, 不是 14 条】★★

★**本 job 实读 `state/gate_check.py` 的 `EXTRA_GATES` + 闸内 subprocess 闭包 ⇒ 链上 19 道 HW 闸 ⇒ 其中 4 道 (`check_netlist_contradiction_r3` / `check_netlist_selfconsistency` / `check_pcb_drc` / `check_pcb_nets`) 是被链上闸**以 subprocess 调用**的 ⇒ ★**它们其实在跑, 但因为【不在挂链表里】而被元闸判成「没人跑」** ★★

★★**⇒ ★★【这条就是元闸自己的口径缺陷 (★ISS-443 已登记为 needs_from `iss443_hook_coverage_caliber_fix_decision`★) ⇒ ★★它把【链上被 subprocess 调用】的闸算成漏跑 ⇒ ⇒ 元闸的红里混着【真缺口 10 条】+【口径假红 4 条】★★** ★★

### ★1-4 · ★★【HW 域闸账: 盘上 58 道 · 链内 8 道 · 链外 50 道】★★ (★本 job 本机实算★)

```bash
for f in $(find HW -name 'check_*.py' ! -name '*bak*'); do b=$(basename "$f")
  grep -q "$b" state/gate_check.py && echo "HOOKED $b"; done | wc -l   # ⇒ 8
find HW -name 'check_*.py' ! -name '*bak*' | wc -l                     # ⇒ 58
```
★★**⇒ 链外 50 道 ⇒ 覆盖率 8/58 = 13.8%** ★★

### ★1-5 · ★★【HW 侧「页面点名的闸」这份名单, 现在有两套口径, 且第三套不存在】★★

★★| 口径 | 出处 | 本 job 实读 | 问题 |★★
★★| **①** | ★`state/gate_check.py` 的 `EXTRA_GATES` + `GATES` 清单 ⇒ ★**链上实际跑的** ★ | **8 道 HW 闸** | ★**不含 subprocess 闭包里的 5 道 ⇒ 名单不完整** ★ |★★
★★| **②** | ★`HW/check_onepass_gate_hook_coverage.py` 的判据 ⇒ ★**「页面点名的闸」应被负责的名单** ★ | **14 道没人跑** | ★**把 ① 里被 subprocess 调用的 4 道也算成没人跑 ⇒ 假红** ★ |★★
★★| **③** | ★`HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md` ⇒ ★**「人工签核台账」** ★ | ★**文件不存在** ★ | ★**⇒ 第二条路是空的 ⇒ 14 道闸真的悬空** ★ |★★
★★**⇒ ⇒ ★★【三套口径互相不咬合 ⇒ 「板那一趟」当天 HW 侧到底有几道闸会响, 今天没人能答】★★** ★★

### ★1-6 · ★★【本 job 实读: 那个「人工签核台账」的路径, 不是某个 agent 编的 —— 已签收闸 ISS-404 早在找它】★★

★★`HW/check_onepass_gate_hook_coverage.py` 的 G1 判据原文 (★本 job 实读★):
★★`★页面点名的闸必须在【挂链表】或【人工签核台账】★`
★★⇒ ★**「人工签核台账」这个概念是【已签收闸自己提的】, 不是某一单临时编的** ⇒ ★★【所以本单要做的不是【建台账】, 而是【把三套口径摆成一张机器可判的表 + 给出建台账的规格建议 (交 main 拍)】★★** ★★

---

## ★2 · 本单要交什么 (★五件交付物★)

### ★2-1 · 真相页 `HW/PCB/BOARD_ONEPASS_HW_GATE_RESPONSIBILITY_CLOSURE.md` (★新建★)

★**§0** 本单性质 + 纪律边界 ★
★**§1** 上面的六条事实 (★每条带 §1-N 的复现命令 + 逐字输出 + 证据等级★)
★★**§2 【核心】三套口径的并排对照表 (★本单最重要的产出★)★★:
★★**每道 HW 闸一行 ⇒ 列出【它在 ①链上清单 / ②页面点名名单 / ③人工签核台账 / ④被链上闸 subprocess 调用】四个格子各是什么 ⇒ ★★然后逐条给出【它今天到底有没有人在跑】的判定 + 判定依据 (★★不许用「大概」「应该」, 只许写【链上清单命中 / 被 subprocess 调用 / 两处都没有】三种之一★★) ★★**
★★**§2-1 给出【真缺口清单】**: ★**把 14 道减掉 4 道被 subprocess 调用的 ⇒ 真缺口 10 道 ⇒ 逐条列名 + 它点名了哪些页 + 漏跑会导致什么后果** ★
★★**§2-2 给出【人工签核台账的规格建议 (★只许建议, 不许建★)】**: ★**粒度 = 按【页】签还是按【闸】签 (★你给建议 + 代价, 拍板是 main 的地界★) · 谁是合法签字人 (★人 / main / 老板?★) · 一条签字要记哪几个字段 (★页名 / 闸名 / 判据读数 / 签字时间 / 签字人 / 备注★) · 签了之后【谁】来判它有没有过期 (★页 md5 变了签核就失效?★) · 未签的闸【落哪条账】⇒ ★★**这一段必须写成【可直接照着建的规格】, 但【本单不许真建那个文件】** ★★**
★★**§2-3 给出【元闸口径缺陷的修法建议】**: ★**ISS-443 已给两条 (★(a) 零改判据 ⇒ 在分类台账里登记 · (b) 改判据 ⇒ 把 subprocess 闭包算进去★) ⇒ ★**你要补的是第三条: 【口径的【唯一真源】应该是哪一份】⇒ 建议把「链上闸 + 链上闸的 subprocess 闭包」合成【一份机器可算的【有效在跑清单】】⇒ 三套口径全部从它派生 ⇒ 【口径差就不可能再发生】★★** ★
★**§3** 50 道链外闸逐条列 (★名字 + 建它的单号 + 是否要点名的页 + 建议: 进链 / 登记为链外 / 该删★)
★**§4** §1-2 的 54 条红逐条归因 (★每条: 现读证据 + 归到「真缺口 / 口径假红 / 台账缺失」哪一类 + 建议改法 + 改完怎么验★)
★**§5** 本单新闸的判据表 (★T1~T5, 每条 fail-closed + 每条有反向用例★)
★**§6** 未决项 (★一件不代拍★)
★**§7** 证据分级总表 + 零写板/零落表/零挂链/零外发自证

### ★2-2 · 新机器闸 `HW/check_onepass_hw_gate_responsibility.py` (★新建★)

★★**本闸要判的 (★每条都要有反向用例★)★★:

| # | 判据 | 判红条件 (★本 job 实读现状★) |
|---|---|---|
| ★**T1** ★ | ★**有效在跑清单必须完整** ★ | ★**凡是被【链上清单】或【链上闸的 subprocess 闭包】跑到的闸 ⇒ 必须被登记为【有效在跑】⇒ 漏登一条就判红** ★★⇒ 本 job 实跑: 4 道被 subprocess 调用却没进链上清单 ⇒ 判红 ★★ |
| ★**T2** ★ | ★**页面点名的闸必须有人负责** ★ | ★**凡是页面点名了某个闸, 该闸必须【在有效在跑清单里】或【在人工签核台账里】⇒ 两个都没有 ⇒ 判红** ★★⇒ 本 job 实跑: 人工签核台账不存在 ⇒ 真缺口 10 道 ⇒ 判红 ★★ |
| ★**T3** ★ | ★**人工签核台账存在性 + 一致性** ★ | ★**台账文件不存在 ⇒ 判红 (★不许因为「文件没有就当没人要签」而判绿★) · 存在则每条签核的【页名 / 闸名 / md5】必须能在盘上核到 ⇒ 核不到 ⇒ 判红** ★★⇒ 本 job 实跑: 文件不存在 ⇒ 判红 ★★ |
| ★**T4** ★ | ★**三套口径的差集必须为空** ★ | ★**「页面点名集合」∩「有效在跑清单」之外的差额, 必须恰好等于【人工签核台账已覆盖的】⇒ 不等就判红** ★★⇒ 本 job 实跑: 差 10 道, 台账缺 ⇒ 判红 ★★ |
| ★**T5** ★ | ★**fail-closed + 零写板 + 零挂链 + 零落表自证** ★ | ★**扫不到任何 HW 闸 ⇒ 判红** · ★**板三证 + 网表/脚表/BOM 三 md5 逐字未变** · ★**本闸自己在 `state/gate_check.py` 里出现 0 次** ★ |

★★**验收标准 (★逐条★)★★:
★★① `--selftest` **rc=0** ⇒ 末行逐字 `ALL TESTS PASS` ⇒ ★**≥6 条反向用例, 每条都真能把它打红**★ ★★
★★② 裸跑 **rc=1** ⇒ ★**红的是现状, 不是闸坏了** ★ ⇒ ★**rc=1 时必须逐条点名它红在哪一格** ★★
★★③ 真相页 §2 的表里【每一道闸的判定都必须能用 §1-N 的命令复现出逐字一致的结论** ★★
★★④ **零改既有闸判据** ⇒ ★**不许改 `HW/check_onepass_gate_hook_coverage.py` / `HW/check_onepass_hw_gate_page_ledger.py` (★你上一单新建的★) / `HW/check_s8_baseline_aware_gate.py` / `HW/check_s8_target_list.py` / `HW/check_onepass_preflight_coverage.py` 一个字节** ⇒ ★**它们今天的红是【现状】, 归 main 裁; 你只负责【把账摆平 + 给出改法建议】** ★
★★⑤ **零写板 / 零落表 / 零挂链 / 零外发 / 不代拍 / 不自签 / 不建人工签核台账文件** ★★

### ★2-3 · 交卷页 `HANDOFF/2026-11-30_hw-lead_ISS446_HW侧闸责任三方闭环.md` (★新建★)

★**B0 交付清单 · B1 结论摘要 · B2 验收标准自评 + 机器读数 · B3 证据分级 · B4 接口取值声明 · B5 需求与未决项 · B6 自证复现命令 + 纪律自评** ★
★★**B0~B6 块齐全 ⇒ `state/gate_check.py` 的 Q1 必须仍是 18/18** ★★

### ★2-4 · 自有分片 `state/fragments/hw.yaml` (★走 `state/frag_write.py`★)

★**artifacts ≥3 · interface_claims ≥4 · needs_from ≥2 (★`to=main` + `waiting_on=agent`★) · open_questions ≥1** ★
★★**`needs_from` 至少要交出这 3 条 (★本 job 实读: 都是 main 的地界, 你只登记不代拍★)★★:
★★① ★**「人工签核台账」要不要建 + 按【页】签还是按【闸】签** (★ISS-443 已登记过一次, 至今未拍; 本单把规格补齐, 请 main 一句话裁完★) ★
★★② ★**【有效在跑清单】的【唯一真源】定在哪一份** (★建议: 链上清单 + subprocess 闭包合成一份机器可算的清单★) ★
★★③ ★**那 10 道真缺口闸: 进链还是登记为链外** (★进链 = main 挂, 登记为链外 = 落账★) ★★

### ★2-5 · 留证 `logs/iss446/` (★新建★)

★**≥15 件: 每条命令的逐字 stdout/stderr + rc · `--selftest` 逐字输出 · 裸跑逐字输出 · 板三证跑前跑后对拍 · 三表 md5 对拍 · 零挂链 grep 自证 · 台账存在性核对 · 沙盒反向用例记录** ★

---

## ★3 · 硬边界 (★违反即本单作废★)

★**① 零写板** ⇒ ★**板三证必须逐字不变**: md5 `611b869e13518c3c023fb178f91a0075` / size `4,940,213` / mtime `2026-11-06 07:07:17.362193413` ⇒ ★**不许跑任何布线臂 / 不许跑任何生成器 / 不许碰 `state/.lastgood/` 里的任何板 (★那里有 50+ 块历史板★)** ★
★**② 零落表** ⇒ ★**`HW/netlist_v1.csv` / `HW/netlist_v1_pins.csv` / `HW/BOM_v1.csv` 三 md5 逐字不变** ⇒ ★**不许改网表真源 / 不许改脚表 / 不许改 BOM** ★
★**③ 零改既有闸判据** ⇒ ★**不许改 `HW/check_onepass_gate_hook_coverage.py` / `HW/check_onepass_hw_gate_page_ledger.py` / `HW/check_s8_baseline_aware_gate.py` / `HW/check_s8_target_list.py` / `HW/check_onepass_preflight_coverage.py` / `HW/check_board_frame_caliber.py` 一个字节** ⇒ ★★**它们今天的红是【现状】, 归 main 裁; 你只负责【把账摆平 + 给出改法建议】★★** ★
★**④ 零改已签收页正文** ⇒ ★**不许改 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` / `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` / `HW/PCB/BOARD_ONEPASS_COMMIT_ORDER.md` / `HW/PCB/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER_CLOSURE.md` (★你上一单的真相页★) 的机器块或正文一个字节** ⇒ ★**你只许【新建自己的页】+ 【给 main 建议】** ★
★**⑤ 零建人工签核台账** ⇒ ★**★不许创建 `HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md` 这个文件 (★建不建是 main 的地界, ★你上一单已登记过一次; 本单只交【规格建议】, 不许先斩后奏★) ⇒ ★**也不许建任何名字类似的替代文件** ★★** ★
★**⑥ 零挂链** ⇒ ★**新闸不许自己进 `state/gate_check.py`** ⇒ ★**挂不挂是 main 的地界** ⇒ ★**自证: `grep -c "check_onepass_hw_gate_responsibility" state/gate_check.py` 必须 = 0** ★
★**⑦ 零代拍** ⇒ ★**不许代 main 决定【台账建不建 / 按页签还是按闸签 / 那 10 道闸进不进链 / 有效在跑清单的真源定在哪】** ★
★**⑧ 零外发** ⇒ ★**不许发任何邮件 / 询价 / 问询 / 采购 (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案** ★
★**⑨ 零自签** ⇒ ★**不许改 `state/issue_log.yaml`** ★
★**⑩ 只写自己那一份分片** ⇒ ★**不许写 `state/fragments/{sw,mech,pm}.yaml`** ★
★**⑪ 沙盒只写项目盘** ⇒ ★**不许往系统 `/tmp` 写 (★本机 `/tmp` 带 usrquota 且配额已满 ⇒ 不指会 EDQUOT 假红★) ⇒ ★**沙盒一律 `tmp/iss446/`** ★
★**⑫ 每做完一件交付物立刻落盘 (★别攒到最后★)** ⇒ ★**交卷页 + 自有分片优先** ★**时间紧就交「交卷页 + 分片 + 短报告」, 剩下的写进交卷页的「未完成」段** ★

---

## ★4 · 交卷前必跑 (★逐字贴进交卷页★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ① 新闸自测 (★rc 必须 0 · 末行必须 ALL TESTS PASS★)
python3 HW/check_onepass_hw_gate_responsibility.py --selftest

# ② 新闸裸跑 (★rc=1 = 红的是现状·逐条点名★)
python3 HW/check_onepass_hw_gate_responsibility.py

# ③ 真相页 §1/§2 的每个数字复现 (★逐条命令 + 逐字输出★)
python3 HW/check_onepass_gate_hook_coverage.py
ls -la HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md

# ④ 合并 + 门禁 (★rc 必须 0 · Q1 必须 18/18★)
python3 state/merge.py
python3 state/gate_check.py

# ⑤ 板三证 + 三表 md5 (★跑前跑后逐字相同★)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv

# ⑥ 零挂链自证 (★必须全 0★)
grep -c "check_onepass_hw_gate_responsibility" state/gate_check.py
```

★★**★交卷页里必须贴上 ★每条命令的逐字输出★ ⇒ 不许只写「已验证」★★** ★

---

## ★5 · 额外纪律 (★派活书统一抬头 + 本单特化★)

★**① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`)** ★
★**② 只写本任务允许的文件, 不碰别人的** ★
★**③ 证据分级 `[官网]`/`[实测]`/`[媒体]`/`[推算]`/`[0数据]` 必须标** ★
★★**④ ★★不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项★★** ★
★**⑤ 主控纪律 (★板只改一次★)**: ★**本单是【纯查证/纯分析/新建真相页+新建闸】类 ⇒ 零写板 ⇒ 合纪律 ①** ★ ⇒ ★**真动板那一趟必须一次做完 (位号改名 + 板侧同步 B-1~B8 + 布局修正 + 布线 45→0 + Gerber/投产包重出 同一趟做完) ⇒ 本单不许碰其中任何一项** ★
★★**⑥ ★★本单【不许】把「建人工签核台账」当成你该顺手做的事 ⇒ ★★ISS-443 已经登记过一次 needs_from, main 至今没拍 ⇒ ★★【本单的贡献是【把规格写到能照着建的程度】, 不是【建出来】】★★** ★
★★**⑦ ★★本单【不许】把「把那 10 道闸挂进链」当成本单交付 ⇒ ★★挂链是 main 的地界, 且本 job 实读已证明【元闸会因口径假红而误判】⇒ ★★正确答案是【先把【有效在跑清单】这个唯一真源定出来】★★** ★
