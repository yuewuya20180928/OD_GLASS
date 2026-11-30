# ISS-436 · mech-lead · 「板那一趟」MECH 侧 25 件验收清单的【补牙齿】 (★方案 A 包装闸·零写板·零落表·零改既有脚本·不代拍★)

【项目总工派活 · 队列自动派活 · 闭环 ISS-436】你是 **结构总工 (mech-lead)**。

★★【★★★ 本单是什么 / 不是什么 ★★★】★★
★**本单 = 纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 交卷页 + 自有分片登记** ★
★**本单【不是】= 动板 / 改 `state/issue_log.yaml` / 改 `HW/netlist_v1.csv` / `HW/netlist_v1_pins.csv` / `HW/BOM_v1.csv` / 改 `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` 正文 / 改 `MECH/skeleton_section_check.py` / `MECH/board_port_opening_s6_check.py` / `MECH/jd_y0_feasibility.py` / `MECH/print/verify_pack_revb.py` 的正文 / 挂链 / 代老板拍板** ★

★**本单要回答的唯一问题**: ★**「ISS-432 实测出 MECH 侧 25 件验收清单里真正有牙齿的只有 12 件 (46%) ⇒ ★4 件恒真 (跑绿即通过) + 1 件期望值过期 + 8 件压根没有判据 ⇒ ★这 25 件能不能【全部变成机器可判】? ★在不碰任何既有脚本正文的前提下 (★方案 A 包装闸★), 缺口能补到什么程度?」** ★

---

## ★0 · 题面基线 (★全部本 job 本机实读 + 本机实算, 零抄任何 agent 报告★)★

★**本 job (cron fb67af40) 于 2026-11-30 09:3x~10:1x 本机实跑, 逐条读数如下** ★

### ★0-1 · 前置单 ISS-432 已签收 (★09:0x 兄弟 job 775d9893 签收·rc=0★)

★**ISS-432 (mech-lead, 07:5x 派) 已签收, 它的结论本 job 已独立复核** ★
★**① 新闸 `MECH/check_onepass_acceptance_teeth.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS` · 反向用例 4/4** ★
★**② 同闸裸跑 rc=1 ⇒ T4/T5/T6 ✅ · T2 红 6 件 (M-03/M-04/M-05/M-05b/M-09/M-15 「stdout 判红但 rc=0」) · T3 红 12 件 (恒真断言 / 缺命令)** ★

### ★0-2 · ★★【本 job 实读: 25 件清单的真源在哪】★★ (★本单的地基★)

★**★25 件验收清单 = `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` 的两张表★** ★
- ★**§3-1 · 18 行**: ★**M-01 / M-02 / M-03 / M-04 / M-05 / M-05b / M-06 / M-07 / M-08 / M-09 / M-10 / M-11 / M-12 / M-13 / M-14 / M-15 / M-16 / M-17** ★
- ★**§3-2 · 7 行**: ★**M-18 / M-19 / M-20 / M-21 / M-22 / M-23 / M-24** ★
- ★**§3-1 表头 (★本 job 实读 L233 逐字★)**: ★**`| # | 产物名 | 归属 | 上游依赖 | 顺序位 | 验收判据 (命令 + 期望值) | 不出的后果 |`** ★
  ★**⇒ ★★注意: §3-1 的表头【承诺】每行都有「验收判据 (命令 + 期望值)」这一列 ★ ⇒ ★★M-02 那行却没给命令 ⇒ ⇒ 【表头承诺 vs 实际填写】不一致, 这就是 ISS-432 判 T3「断言缺失」的依据★★** ★
- ★**§3-2 表头 (★ISS-432 实测: 表头是「排期口径」, 压根没有「验收判据」列★)** ★

### ★0-3 · ★★【本 job 实测: 4 件恒真断言的【源码级】证据】★★ (★你必须自己复算一遍才准写进页★)★

| 件号 | 验收命令 | ★**源码里的 `return` 路径** ★ | 可达 rc 集合 | 期望值 | ★**现状 stdout** ★ |
|---|---|---|:--:|:--:|---|
| ★**M-03** ★ | `python3 MECH/skeleton_section_check.py` ⇒ 「30mm 口径下全部候选不超预算」 | ★**L544 `return 0` (json 分支) · L635 `return 0` (正文分支) · ★只有这两处, 没有第三处★** ★ | **{0}** | 0 | ★**`all_candidates_over_budget: 30mm 板宽下 4 个候选全部超 §2.4 B 的 +1~3g/对 预算 (最好 4.08g/对)` ⇒ 判据「全部候选不超预算」为假 ⇒ 但印成 ✅** ★ |
| ★**M-04** ★ | `python3 MECH/skeleton_section_check.py` ⇒ 「石墨 ≤ 2 g/对」 | ★**同上 (同一脚本同一 `main()`)** ★ | **{0}** | 0 | ★**`graphite_in_W11: 石墨 1.08g/片 = 2.16g/对 vs W11 的 1.0-2.0g => 超上限 +0.16g` ⇒ 判据为假 ⇒ 但印成 ⚠️** ★ |
| ★**M-09** ★ | `python3 MECH/board_port_opening_s6_check.py` ⇒ rc=0 | ★**L604 `return selftest()` · L607 `return 0` (json 分支) · ★L618 `return 0` (正文分支)★** ★ | **{0}** | 0 | ★**8 处 ❌ · `判定: ❌ 不能开 —— 盖板内腔/探针伸入深度链断 (4.10 < 4.50) + V/L 两条链判红` ⇒ ★【它现在就是红的, 而验收判据结构性地看不见】★** ★ |
| ★**M-15** ★ | `python3 MECH/jd_y0_feasibility.py` ⇒ rc=0 | ★**L634 `return selftest()` · L639 `return 0` (json 分支) · L647 `return 0` (正文分支)** ★ | **{0}** | 0 | ★**13 行红 · `【判红】: 2.5 余量 -12.77mm (焊盘上沿 25.77 > 13.00)`** ★ |

★**★⇒ ★★这 4 件的共同病: 【脚本在 stdout 里说「判红」, 但它的 rc 恒为 0 ⇒ 验收命令「跑绿即通过」⇒ ⇒ 红的部分结构性不可见】★★** ★
★**★⇒ 4 件里 M-09 / M-15 【现在就是红的】⇒ ⇒ 它们是【真红被吞】, 不是【现状已知的设计态数据】★★** ★

### ★0-4 · ★★【本 job 实测: M-16 的期望值过期了】★★

| 项 | 清单写的 | ★**实跑现值** ★ | 来源 |
|---|---|---|---|
| ★**M-16** ★ | ★**`41/41 逐项一致`** ★ | ★**`合计: 52/52 点一致`** ★ (★fit_coupon 15/15 + temple_cage 18/18 + frame_typec 5/5 + frame_typec_tier3 14/14★) | `python3 MECH/print/verify_pack_revb.py` (★L769 `return 0 if good else 1` ⇒ rc 有牙齿{0,1}★) ⇒ ★**它【不是红, 是期望值漂了】★★ |

### ★0-5 · ★★【本 job 实读: 8 件压根没有机器判据】★★

| 件号 | 现状 | ★**性质** ★ |
|---|---|---|
| ★**M-02** ★ | 板框几何真源 `BOARD_GEOM_30MM.md` §1/§3 ⇒ ★**无命令** (写的是条件句: 「若选 ② `F30A` ⇒ 本表零改动」/「若选 ① `B160x100` ⇒ 本表整表作废」) ★ | ★**靠 main 拍板框的件, 但清单形态把它排在了「有验收判据」那一列** ★ |
| ★**M-18 / M-19 / M-20 / M-21 / M-22 / M-23 / M-24** ★ | §3-2 七件 (打印件实物 / 骨架实物 / 治具实物 / 实测回填 ×4) ⇒ ★**表头是「排期口径」, 没有「验收判据」列** ★ | ★**无机器可判** ★ (★M-22 在「产物」列里写了数字期望「余量对拍 4/4 + MECH_ANCHORS 7/7 + 反向用例 8/8」, 但【没有指定跑哪条命令】⇒ 不可机判★) ★ |

★**★⇒ ★★25 件里真正「有牙齿」的只有 12 件 (46%) ⇒ ⇒ 「板那一趟」的验收清单【目前不能当关卡用】★★** ★

### ★0-6 · ★★【本 job 定的方案口径: 方案 A (包装闸) ★】★★

★**ISS-432 问了 main: 4 件恒真走方案 A (包装闸·零改既有脚本) 还是方案 B (给既有脚本加 `--strict`) ★** ★
★★**⇒ 本 job 定: ★★走【方案 A】★★ ⇒ 理由: ★★① 改既有脚本 = main 的地界 (★ISS-432 实读 `MD5_EXPECTED` 6 条后确认那 4 个脚本【一个都不在】⇒ 方案 B 的 md5 成本 = 0, 但真成本是「改既有脚本 = main 地界」★★) · ② 方案 A 零改既有脚本 ⇒ 零跨域风险 · ③ 方案 A 的产出 (包装闸) 本身就是 main 后面挂链的对象 ⇒ 一次性把「补牙齿」和「挂不挂」两件事分开★** ★
★**★⇒ ★★你交的是【方案 A 的实现】; 方案 B (给既有脚本加 `--strict`) ★你只出规格不实施★ (★留给 main 拍★)★★** ★

---

## ★1 · 本单要交的东西 (★四件, 缺一件不算交卷★)★

### ★★① 真相页 (★新建·★不碰任何既有页正文★)★★

★**路径: `MECH/BOARD_ONEPASS_ACCEPTANCE_TEETH_FIX.md`** ★

★**必须包含 (★每条都要有本机实跑读数 + 出处★)★**
1. ★**§0 题面基线** (★照抄 §0 的读数表, 但★每条都要能自己复跑出来★ —★不许只引本 brief★)★
2. ★**★§1 「25 件逐件牙齿现状表」 (★本单的核心·逐件列出, 不许只给汇总数★)★★** ★
   ★**★每件必须给满这 6 个字段 (★25 件一件都不许少★)★** ★
   | 字段 | ★你要写的★ |
   |---|---|
   | ① 件号 | ★M-01 ~ M-24 (★含 M-05b★) ★ |
   | ② 现状类 | ★**有牙齿 / 恒真断言 / 期望值过期 / 无机器判据** ★ (★四选一, 不许留空★) ★ |
   | ③ 验收命令 | ★**逐件给可复跑命令 (★无命令的写「无」并说明为什么机判不了·★不许编一条不存在的命令★)★** ★ |
   | ④ 期望值 | ★**逐件给 (★包括 rc 与 stdout 关键行, 不许只给 rc★) ★** ★ |
   | ⑤ ★**包装闸怎么判它** ★ | ★**方案 A 下: 新闸怎么把「stdout 判红但 rc=0」这件事变成真红 (★逐件给判据·★恒真件必须给到「哪个 stdout 关键行 ⇒ 判红」这一级★)★** ★ |
   | ⑥ 补完后能不能机判 | ★**能 / 不能 + 为什么 (★实物件只能靠实测 ⇒ 要写清【实测回填位】在哪★) ★** ★ |
   ★**★★⇒ 特别地: ★M-18~M-24 七件是【实物/回填】⇒ 你必须诚实写【机器判不了】, 并给出【实测回填的字段位置】⇒ 不许硬凑一条假命令★★** ★
3. ★**§2 方案 A 包装闸的判据设计** (★T1~Tn 逐条: 输入从哪读 / 期望值是什么 / 红了说明什么★)★ ★
4. ★**§3 方案 B (加 `--strict`) 的规格 (★只出规格, 不实施·留给 main 拍★)** ★
5. ★**§4 「补判据不许改既有脚本」的机器判据** (★4 个既有脚本 md5 前后逐字未变★)★ ★
6. ★**§5 证据分级表** (★`[官网]`/`[实测]`/`[媒体]`/`[推算]`/`[0数据]` 逐条标★)★ ★
7. ★**§6 边界自证** (★见 §3★)★ ★
8. ★**§7 留给 main 的问句** (★★一条都不代拍★)★ ★

### ★★② 新机器闸 (★新建·零挂链·★不许改既有脚本★)★★

★**★新建★ `MECH/check_onepass_acceptance_teeth_fix.py` (★交卷时它才存在·交卷前必然不存在★)** ★

★**判据要求 (★T1~T6·每条都必须能被打红★)★**
| # | 判据 | 期望 |
|---|---|---|
| **T1** | ★**25 件每件都必须有【包装闸判据】(★按 §1 的 ⑤ 字段逐件查, 缺一件就红 + 点名是哪件★)** ★ | ★**★今天实测 = 缺 ⇒ 本闸【现在就红】(★红的是现状·不是闸坏了·裸跑 rc=1 是设计意图★)★** ★ |
| **T2** | ★**★恒真四件 (M-03/M-04/M-09/M-15) 必须被包装闸真的判红** (★= 新闸自己跑那 4 个既有脚本, 判 stdout 真伪, 而不是判它们的 rc★) ★ | ★**★今天实测: M-09 / M-15 【真红】(★stdout 明确说「判红」/「不能开」★) ⇒ 必红★ · M-03 / M-04 (★stdout 说「超预算」但印成 ✅/⚠️★) ⇒ ★你要定义清楚「诊断命中」到底算不算红 (★给判据 + 理由 + 标 [推算] 或 [实测]★)★** ★ |
| **T3** | ★**M-16 的期望值必须是【现读值】而不是清单里的 `41/41`** (★新闸自己跑 `MECH/print/verify_pack_revb.py` 现读 ⇒ 比对清单页写的值★) ★ | ★**★今天实测 = 清单写 `41/41` · 实跑 `52/52` ⇒ 必红 (★红的是【期望值过期】这个现状·不是闸坏了★)★** ★ |
| **T4** | ★**反向: 若有人把某个包装闸判据删掉 / 改成一句空话 ⇒ 必须能把它打红** (★不许只抓「缺字段」这一个方向★) ★ | ★**★必须真能抓 (★自测里要证★)★** ★ |
| **T5** | ★**4 个既有脚本 md5 前后逐字未变** (★`MECH/skeleton_section_check.py` · `MECH/board_port_opening_s6_check.py` · `MECH/jd_y0_feasibility.py` · `MECH/print/verify_pack_revb.py`★) ★ | ★**绿** ★ |
| **T6** | ★**边界: 板三证 + 三张真源表 md5 前后逐字未变 · 零挂链 (★`grep -c` = 0★) · 沙盒只落项目盘 (★★真树零写·不许在 `MECH/` 真目录里造临时文件★)★** ★ | ★**绿** ★ |

★**★硬要求★★** ★
- ★**裸跑 rc 的口径必须自己写清** (★是「红=现状」还是「绿=现状」★) ⇒ ★★**T1/T2/T3 今天实测就是红的 ⇒ 你的裸跑 rc 一定是 1 ⇒ 必须写清「红的是现状, 不是闸坏了」★★ ★
- ★**`--selftest` 必须有【反向用例】**: ★每条反向用例都要真能把它打红 (★参照 `MECH/check_onepass_acceptance_teeth.py` 的 `--selftest` 写法★) ⇒ 末行逐字 `ALL TESTS PASS` ★
- ★**零挂链**: ★**不许把本闸加进 `state/gate_check.py` 的 `EXTRA_GATES`** (★挂不挂是 main 的地界★) ⇒ ★★**但你必须在交卷页写清「建议挂/建议不挂 + 理由 + 挂上去要多久」★★ ★**
- ★**★不许改 `MECH/skeleton_section_check.py` / `MECH/board_port_opening_s6_check.py` / `MECH/jd_y0_feasibility.py` / `MECH/print/verify_pack_revb.py` 的正文一个字节 (★方案 A 的定义就是【零改既有脚本】★) ★** ★
- ★**★不许改 `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` 正文 (★那 25 件清单是既有页, 改它 = main 地界★) ⇒ ★本单的规格写在【你自己的新页】里★** ★

### ★★③ 交卷页 (★`HANDOFF/2026-11-30_mech-lead_ISS436_验收清单补牙齿.md`★)★

★**标题必须逐字用 Q1 六关键词 (★否则门禁 Q1 回退到旧交接单·这一单白交★)★** ★
```
## ★B1 · 结论摘要 + 交付物清单 (★逐条路径 + 字节数★)★
## ★B2 · 验收标准自评 (★逐条 通过/不通过/未验★) + 机器读数 (★逐条命令+rc+关键行★)★
## ★B3 · 证据分级 (★[官网]/[实测]/[媒体]/[推算]/[0数据]★) + §0 结论 + 给 main 的问句★
## ★B4 · 接口取值声明 (interface_claims) + 自有分片登记情况★
## ★B5 · 未决项与卡点 (★需要谁回答什么★) + 边界自证★
## ★B6 · 自证复现命令 + 未完成项 (★如实登记★)★
```
★**★B2 必须逐条写【新闸 `--selftest` rc / 裸跑 rc 及其含义 / 25 件逐件覆盖读数 / 真相页字节数 / 分片命中数 / 板三证 / 4 个既有脚本 md5 / merge rc / gate_check rc·Q1 18/18】★★ ★**

### ★★④ 自有分片 (★走 `state/frag_write.py --agent mech-lead`★)★

★**必须登记**: ★**产出物 ≥1 条 (`MECH/BOARD_ONEPASS_ACCEPTANCE_TEETH_FIX.md` · `MECH/check_onepass_acceptance_teeth_fix.py` · 交卷页) · interface_claims ≥3 条 · needs_from ≥2 条 (★`to=main`·★一件不代拍★) · open_questions ≥1 条** ★

---

## ★2 · 机器判据 (★本单交卷时的验收命令★)★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ① 新闸自测 (★末行必须逐字 ALL TESTS PASS★)
python3 MECH/check_onepass_acceptance_teeth_fix.py --selftest ; echo "rc=$?"

# ② 新闸裸跑 (★今天 T1/T2/T3 实测就是红的 ⇒ rc 必须是 1★)
python3 MECH/check_onepass_acceptance_teeth_fix.py > /tmp/_iss436_gate.txt 2>&1 ; echo "rc=$?" ; tail -30 /tmp/_iss436_gate.txt

# ③ 25 件清单真源 (★自己实读, 不许只引本 brief★)
grep -n "M-01\|M-05b\|M-17\|M-18\|M-24" MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md | head -12

# ④ 4 件恒真的源码级证据 (★自己复算一遍才准写进页★)
grep -n "return 0\|return selftest()\|return 0 if good else 1" MECH/skeleton_section_check.py | head -8
grep -n "return 0\|return selftest()" MECH/board_port_opening_s6_check.py | head -8
grep -n "return 0\|return selftest()" MECH/jd_y0_feasibility.py | head -8
grep -n "return 0 if good else 1" MECH/print/verify_pack_revb.py | head -4

# ⑤ 4 个既有脚本的现状 stdout (★红在哪一行★)
python3 MECH/skeleton_section_check.py > /tmp/_m03.txt 2>&1 ; echo "M-03 rc=$?" ; grep -n "over_budget\|graphite" /tmp/_m03.txt | head -5
python3 MECH/board_port_opening_s6_check.py > /tmp/_m09.txt 2>&1 ; echo "M-09 rc=$?" ; grep -n "不能开\|❌" /tmp/_m09.txt | head -8
python3 MECH/jd_y0_feasibility.py > /tmp/_m15.txt 2>&1 ; echo "M-15 rc=$?" ; grep -n "判红\|❌" /tmp/_m15.txt | head -8
python3 MECH/print/verify_pack_revb.py > /tmp/_m16.txt 2>&1 ; echo "M-16 rc=$?" ; grep -n "合计" /tmp/_m16.txt | head -4

# ⑥ 4 个既有脚本 + 板 + 三张真源表 md5 (★必须逐字未变★)
md5sum MECH/skeleton_section_check.py MECH/board_port_opening_s6_check.py MECH/jd_y0_feasibility.py MECH/print/verify_pack_revb.py
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv

# ⑦ 门禁
python3 state/merge.py ; echo "merge rc=$?"
python3 state/gate_check.py ; echo "gate rc=$?"
```

★**★rc 捕获纪律 (★本 job 自己就差点被坑★)★**: ★**必须用 `cmd > out 2>&1; echo $?` 捕获, 不许用 `cmd | tail -N` 后面那个 `$?` (★那是管道尾巴的 rc, 不是脚本的 rc★)★** ★

---

## ★3 · 硬边界 (★违反任一条 = 本单不算交卷★)★

| # | 边界 | 自证方式 |
|---|---|---|
| 1 | ★**零写板** ★ | 板 md5 = `611b869e13518c3c023fb178f91a0075` · size 4940213 · mtime `2026-11-06 07:07:17.362193413` · ★**跑完闸后逐字复核** ★ |
| 2 | ★**零落表** ★ | 三张真源表 md5 跑前跑后逐字相同 ★ |
| 3 | ★**零改既有脚本正文** ★ | `MECH/skeleton_section_check.py` · `MECH/board_port_opening_s6_check.py` · `MECH/jd_y0_feasibility.py` · `MECH/print/verify_pack_revb.py` 四个文件 md5 跑前跑后逐字相同 ★ |
| 4 | ★**零改既有页正文** ★ | `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` · `MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md` md5 逐字相同 (★只允许新建页·不许改老页★)★ |
| 5 | ★**零挂链** ★ | ★**`grep -c` 本闸路径在 `state/gate_check.py` 里 = 0** ★ |
| 6 | ★**零外发** ★ | ★**不发邮件 / 不询价 / 不问询 / 不采购** ★ ⇒ ★**缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案** ★ (★老板 2026-11-11 19:31 + 2026-11-12 02:02★) ★ |
| 7 | ★**不代拍** ★ | 一切 `to=main` · ★**「M-02 要不要补判据 / M-16 期望值改不改 / §3-2 七件要不要补判据列 / M-03 的「超预算」算不算红 / 板框三选一 / 新闸挂不挂」全是 main + 老板的事, 你只交【选项 + 建议 + 条件式】** ★ |
| 8 | ★**不自签台账** ★ | `state/issue_log.yaml` 一个字节都不许你碰 (★签收是 main 的地界★)★ |
| 9 | ★**只写本任务允许的文件** ★ | 只许写: ①`MECH/BOARD_ONEPASS_ACCEPTANCE_TEETH_FIX.md` (新) ②`MECH/check_onepass_acceptance_teeth_fix.py` (新) ③`HANDOFF/2026-11-30_mech-lead_ISS436_*.md` (新) ④`state/fragments/mech.yaml` (★走 `frag_write.py`★) ⑤`logs/iss436/` + `tmp/iss436/` (★留证/沙盒·★沙盒只落项目盘, 零系统 `/tmp` 写入★) ★ |
| 10 | ★**先落盘, 后汇报** ★ | ★**每做完一件交付物立刻落盘** ★ (★子会话随时可能被 provider 共因掐死, 攒到最后 = 全丢★) ★ |

---

## ★4 · 特别提醒 (★本 job 实测踩到的坑★)★

1. ★**★rc 必须用 `cmd > out 2>&1; echo $?` 捕获, 不许用 `cmd | tail -N` 后面那个 `$?` (★那是管道尾巴的 rc, 不是脚本的 rc★)★** ⇒ ★★本 job 自己就差点被 `python3 state/check_brief_commands.py | tail -20` 骗过去 (★管道 rc=0, 脚本真 rc=1★)★★ ★
2. ★**★方案 A 的定义就是【零改既有脚本】⇒ ★你的新闸必须【自己跑那 4 个既有脚本并判 stdout 真伪】⇒ ★不许用「改脚本加 --strict」偷懒 (★那是方案 B, 本 job 只让你出规格★)★★** ★
3. ★**★M-03 / M-04 这两件要特别小心: 它们的 stdout 【印成 ✅ / ⚠️】但内容说的是「超预算」⇒ ★脚本的 ✅ 语义是「诊断命中」不是「判据通过」⇒ ★你必须把这个语义差别在判据里说清楚 (★否则会把真红说成绿★)⇒ ★★这是 ISS-432 专门点名的一处, 别糊过去★★** ★
4. ★**★M-18~M-24 七件是实物/回填 ⇒ ★机器判不了 ⇒ ★你必须诚实写【不能机判】并给出【实测回填的字段位置】⇒ ★不许硬凑一条不存在的命令来让自己显得完成了★** ★
5. ★**★ISS-432 自己踩过的坑你也要避开: ★它第一稿真相页里写出了沙盒用的【假位号名】⇒ 门禁链的 `MECH/tools/check_mech_ref_reachability.py` 判成真隐患 (11 > 基线 10) ⇒ `gate_check` rc=1 ⇒ ★★你的真相页/交卷页里出现的每一个位号, 都必须是【真树上真实存在的位号】⇒ 不许拿沙盒里的假名字★** ★
6. ★**★写分片必须走 `state/frag_write.py --agent mech-lead` (★禁止 `open(p,"w")`★)★** ★
7. ★**★交卷页 + 自有分片 优先 (★这两个才是 main 签收的凭据, 先写完★) ★** ⇒ ★**时间紧就交「交卷页 + 分片 + 短报告」, 剩下的写进交卷页「未完成项」段, 不许交半份然后什么都不留★** ★
8. ★**★每做完一件交付物立刻落盘 (★先落盘, 后汇报★) ★** ⇒ ★**子会话随时可能被 provider 共因掐死, 攒到最后 = 全丢★** ★
9. ★**★占位符扫描 = 0 (★真相页 + 交卷页都要扫★)★** ★

---

## ★5 · 本单【不是】什么 (★再说一遍, 免得跑偏★)★

★**本单【不是】= 改那 4 个既有脚本 (★方案 A = 零改既有脚本·改脚本是 main 的地界★) ★**
★**本单【不是】= 把新判据写进 `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` 那 25 件清单里 (★那是既有页正文 = main 地界·本单只在新页出规格★) ★**
★**本单【不是】= 动板 (★板只改一次·★MECH 侧本单零写板★) ★**
★**本单【不是】= 拍板框 / 拍 M-16 期望值 / 拍 §3-2 七件要不要补列 (★全是 main + 老板的活★) ★**
★**本单【不是】= 发任何信 (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ ★★缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有「批一句可以发」这个选项★★ ★

★**★额外纪律★** ★
★**① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`) ② 只写本任务允许的文件, 不碰别人的 ③ 证据分级 [官网]/[实测]/[媒体]/[推算]/[0数据] 必须标 ④ ★不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项 ⑤ 交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18) 并把输出贴进回复★** ★
