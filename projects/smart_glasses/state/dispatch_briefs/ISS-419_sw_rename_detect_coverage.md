【项目总工派活 · 队列自动推进 · 闭环 ISS-419】你是 **软件总工 (sw-lead)**。

★★【★★★ 本单是什么 / 不是什么 ★★★】★★
★**本单 = 纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★
★**本单【不是】= 重建冻结表 / 改闸 / 改名 / 动板** ★ (★「板只改一次」铁律 + 「改已签收件 ⇒ 要重签+留痕」铁律★)
★**本单要回答的唯一问题**: ★**「板那一趟」S1 改名那天, SW 侧那道【改名漂移检测闸】能不能抓到全部 186 个改名? 它现在是不是已经【过期】了?** ★★

★★【★★★ 为什么要问这个问题 (★本机实读 + 本机实算, 零抄任何 agent 报告★)★★★】★★
★**① 【那道闸靠一张【冻结表】认「谁被改名了」, 而这张表已经比盘面落后了 52 条】** ★
★★`SW/tools/check_sw_ref_reachability.py` 的判据链是: ★**L415 `if token in idx["registry"]: return ("DESIGNATOR_DRIFT", "C2", ...)`** ★ ⇒ ★**冻结表 `DESIGNATOR_REGISTRY` (L161, 共 **74** 条) 是 C2「改名漂移」唯一的判据源** ★
★★本机实算 (★用该闸自己的 `--freeze-registry` 跑一遍, ★输出到 stdout, ★源文件一个字没动★): ★**今天跑出来是「★共 126 条★」** ★ ⇒ ★**源文件里的 74 条 vs 盘面真值 126 条 = 差 52 条** ★
★★⇒ ★**⇒ 那道闸的「改名漂移」检测面, 有一半以上已经失守** ★
★**② 【而这 52 条里, 有 48 条正是「板那一趟」要改的 186 个之一】** ★
★★本机实算 (`logs/iss321/rename_sets.json` 的 218 行逐条读, ★`new != old_pins` 的 = 186 条★): ★**186 个待改名里, 只有 58 个在冻结表里 (⇒ C2 能抓到) ⇒ 128 个不在 ⇒ C2 抓不到** ★
★★再交叉: ★**那 52 条「不在冻结表里的 live 位号」中, 48 条就在 186 个待改名名单里** ★ (★样例: `C_AC_CSI_D0_D0_N` / `C_BAT` / `C_KEY_CAM` / `D_ESD_CAM` / `J_DEBUG` / `J_UART` / `R_JTAG_TCK` …★)
★★⇒ ★**⇒ 「板那一趟」改名当天, 这 48 个位号的旧名, 那道闸【认不出来是漂移】** ★
★**③ 【本机实算: 改名后这些 token 会落进哪个桶】** ★
★★本机用该闸自己的 `classify()` 实跑 (★把 186 个旧名从 live 集合里去掉, ★其余判据一个不改★): ★
| 场景 | DESIGNATOR_DRIFT | DESIGNATOR_MISSING | 后果 |
|---|---|---|---|
| ★**冻结表不重建 (现状)** ★ | **58** | **50** | ★**真红淹没** ⇒ 50 条「真隐患」其实是改名漂移被误分类 |
| ★**按 SOP 重建后** ★ | 165 | 0 | ★**反而全判漂移** ⇒ 165 条假红 |
★⇒ ★**⇒ 两个都不是「刚好」⇒ ★**重建这条路的时机与判据今天已经对不上了** ★
★**④ 【SOP 自己写的那条自洽判据, 今天已经是假】** ★
★★`SW/ONETRIP_SW_POSTRENAME_GATE_SOP.md` §2 步 2 与 §4-1 逐字写的是: ★**「★**自洽判据: 冻结表条数 == 重建前 dump 的 OK 条数**★ ★[实测·2026-11-23 真树 OK 92 ⇒ freeze 92 条·逐字相等·★恒等式不是经验值]★」** ★
★★★**本机实算: 源文件冻结表 = **74** 条 · 今天 dump 的 OK = **126** 条 ⇒ ★**74 ≠ 126 ⇒ 这条「恒等式」今天当场不成立** ★** ★
★★⇒ ★**⇒ 而且树还在长: SOP 记的是「2026-11-23 真树已长成 **46** 份 `SW/*.md`」· ★**本机今天实测 `SW/*.md` = 61 份** ★ ⇒ ★**每一次长新页, 这个恒等式就再破一次, 而现在【没有任何闸看它】** ★
★**⑤ 【全仓没有一道闸在盯这件事】** ★
★★`state/gate_check.py` 里 SW 域挂的就是 `SW/tools/check_sw_ref_reachability.py` 这一道 (★L222·★只此一处★) ★
★★而 ISS-416 新建的兜底闸 `SW/tools/check_sw_silent_skip_guard.py` 的 `FROZEN_REGISTRY_SHA256` (★L188★) 对拍的是 ★**真相页机器块里的 `registry` (★那是 skip 文案表, `skip_markers`·★不是位号冻结表★)** ★ ⇒ ★**它压根没看源文件里那张 74 条的位号冻结表** ★
★★⇒ ★**⇒ 冻结表过期这件事, 今天【零闸覆盖】** ★
★**⑥ 【代价账 (★本项目自己的口径·★不是本单编的★)】** ★
★★`SW/ONETRIP_SW_SAMEBATCH_RENAME_LIST.md` L86 逐字: ★**「★**闸误报 **58 条**改名漂移 (★S1 沙盒实测 `DESIGNATOR_DRIFT = 58`★) ⇒ ★**假红淹没真红**★」** ★
★★⇒ ★**⇒ 那 58 条已经实测过了; 剩下 128 条今天没人测过, 而它们正是同一批改名** ★

★★【★★★ 本单要交的三件 (★三件都要落盘★)★★★】★★
★**① 真相页 (新建) `SW/BOARD_ONEPASS_SW_RENAME_DETECT_COVERAGE.md`** ★
★§0 口径与边界自证 · §1 ★**冻结表现状表: ★**源文件 `DESIGNATOR_REGISTRY` 条数 (★现读★) / `--freeze-registry` 今天会产出多少条 (★实跑, ★输出到 stdout 不写盘★) / 差几条 / 差的是哪些 (★逐个列出★)** ★ · §2 ★**186 个待改名 × C2 可抓性矩阵: ★**逐个 ref 一行 ⇒ 「在不在冻结表」/「在不在 SW 文档里」/「改完名后落哪个桶 (DRIFT / MISSING / 别的)」/「**那一趟有没有闸能抓到它**」** ★ · §3 ★**两个场景 (重建 / 不重建) 的分类分布实跑表 (★用该闸自己的 `classify()`·★不许改判据★)** ★ · §4 ★**「SOP 那条恒等式今天不成立」的逐字证据 + 树从 46 → 61 份 `SW/*.md` 的事实 + 「每一次长新页就再破一次」这条机制** ★ · §5 ★**机器块 (JSON 可解析) + 交 main 的问句 (★一条都不代拍·★机器块 `decision_taken_here` = `not_decided_here`★)** ★
★**② 新闸 (新建) `SW/tools/check_sw_rename_detect_coverage.py`** ★
★**判据 (★只判【改名漂移检测面是否覆盖得住】, 不判【文档里有没有位号】·★不许越权成质量闸★)**: ★
★★**T1** ★ **冻结表新鲜度**: ★**源文件 `DESIGNATOR_REGISTRY` 条数 == 现跑 `--freeze-registry` 的条数** ★ (★必须现跑, 不许写死 74 或 126★) ⇒ ★**不等 ⇒ 判红 + 逐条点名差的那几条** ★
★★**T2** ★ **改名清单覆盖度**: ★**现读改名清单 (★218 行那一份·★逐行取 `new != old_pins` 的 = 186★) ⇒ 逐个 ref 查它在不在冻结表里** ★ ⇒ ★**任一不在 ⇒ 判红 + 点名 (★"C2 抓不到它"★)** ★
★★**T3** ★ **C2 桶可判性实跑**: ★**用闸自己的 `classify()` 实跑改名后场景 ⇒ 统计落进 DRIFT / MISSING / 其他 的分布** ★ ⇒ ★**任一 token 改名后【不落进 `FAIL_CLASSES` 里的任何一桶】⇒ 判红 + 点名 (★那就是「改了名没人抓」★)** ★ (★`FAIL_CLASSES` 必须现读源文件, 不许写死★) ★
★★**T4** ★ **覆盖闸自证**: ★**本闸自己有没有覆盖到「冻结表过期」这件事 ⇒ 自证 (★不许自己漏自己·★抄 ISS-416 兜底闸的自证写法作参照★)** ★
★★**T5** ★ **fail-closed**: ★**源文件读不到 / 改名清单读不到 / `classify()` 调不起来 ⇒ 判红 + 明说【是输入问题不是判据问题】** ★
★★**T6** ★ **零挂链 + 零写板/零落表自证**: ★**AST 扫 import (不用 grep) + 板三项指纹与三张真源表 md5 前后逐字相同 + ★**源文件 `check_sw_ref_reachability.py` 的 md5 前后逐字相同 (★本单不许改它★)** ★
★**③ 交卷页 (新建) `HANDOFF/2026-11-25_sw-lead_ISS419_改名漂移检测覆盖度闸.md`** ★
★**B1~B7 七块全填** (★B1 目标 / B2 交付物清单 + md5 / B3 判据逐条 + rc 实跑输出 / B4 自证逐条 / B5 边界自证 / B6 ★**证据分级表 (★[官网]/[实测]/[媒体]/[推算]/[0数据] 五级·★本单零外发 ⇒ [官网]/[媒体] 应为零条, 若非零必须逐条说明·★不许藏★) ★** / B7 ★**留给 main 的问句 (★一条都不代拍★)★) ★
★**④ 自有分片**: ★**只走 `state/frag_write.py` 写 `state/fragments/sw.yaml`** ★ (★**禁止 `open(p,"w")`**) ★ · ★**四项自检**: 条数只增 / 零丢 key / 零计划外 key / 老条目逐条 md5 未变 ★

★★【★★★ 边界 (★一条都不许破★)★★★】★★
★★**零写板** ★ (★`HW/PCB/demo_mainboard.kicad_pcb` 三项指纹 md5/size/mtime 前后逐字相同★) ★
★★**零落表** ★ (★网表 `HW/netlist_v1.csv` / 脚表 `HW/netlist_v1_pins.csv` / BOM `HW/BOM_v1.csv` 三 md5 未变★) ★
★★**零改既有闸** ★ (★★**本单【不许】跑 `--freeze-registry` 去重建 `SW/tools/check_sw_ref_reachability.py` 里的冻结表 —— 那是已签收件, 改它要重签+留痕, 那是 main 的地界★** ★ ★★**★本单只【如实报出】它落后了多少 + 给出逐字重建建议, 落不落由 main 拍★ ★★) ★
★★**零改既有脚本** ★ (★`SW/tools/check_sw_ref_reachability.py` / `SW/tools/check_sw_ref_reachability_v2.py` / `SW/tools/check_sw_silent_skip_guard.py` 一律只**现读**, 不许改★) ★
★★**零改既有页面正文** ★ (★`SW/ONETRIP_SW_POSTRENAME_GATE_SOP.md` / `SW/ONETRIP_SW_SAMEBATCH_RENAME_LIST.md` / `SW/BOARD_ONEPASS_SW_SYNC.md` 都一个字不许动 ⇒ 只**新建**页★) ★
★★**零挂链** ★ (★新闸写死零挂链 ⇒ `grep -c check_sw_rename_detect_coverage state/gate_check.py` 必须 = 0★) ★
★★**零外发** ★ ★
★★**不代拍** ★ (★不许替 main 拍「冻结表什么时候重建」「重建前还是重建后」「SOP 那条恒等式改成什么」★) ★
★★**不自签** ★ (★不许写 `state/issue_log.yaml`★) ★
★★**沙盒只落项目盘** ★ (★`tmp/iss419/` + `logs/iss419/`·★★**零系统 `/tmp` 写入**★) ★
★★**★不许拷改名清单进仓★** ★ (★`logs/iss321/rename_sets.json` 是留证目录里的产物 ⇒ 只**现读**, 不许复制成新的仓内文件★) ★

★★【★★★ 必跑命令 (★交卷时把输出原样贴进回复·★rc 必须逐条对上★)★★★】★★
```
python3 state/check_brief_commands.py --brief-file state/dispatch_briefs/ISS-419_sw_rename_detect_coverage.md   # rc=0
python3 SW/tools/check_sw_rename_detect_coverage.py                           # rc=1 (★红的是现状·设计意图★)
python3 SW/tools/check_sw_rename_detect_coverage.py --selftest                # rc=0 · 末行逐字 ALL TESTS PASS
python3 state/merge.py                                                        # rc=0
python3 state/gate_check.py                                                   # rc=0 · 【Q1】18/18
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv SW/tools/check_sw_ref_reachability.py
grep -c check_sw_rename_detect_coverage state/gate_check.py                   # 必须 = 0
```
★★**验收自查点 (★每一条都要在交卷页里逐字回答★)★★**:
★**①** ★**源文件冻结表今天到底几条? `--freeze-registry` 今天会产出几条? 差的那几条逐个列出来** ★
★**②** ★**186 个待改名里, C2 抓得到几个、抓不到几个?** (★给两个数 + 抓不到的那几个逐个列出★) ★
★**③** ★**改名后这 186 个旧名, 各自落进哪个桶? 有没有哪个【落不进任何 FAIL 桶 ⇒ 改了名没人抓】?** (★逐条给判据 + 实跑输出★) ★
★**④** ★**SOP 那条「冻结表条数 == dump 的 OK 条数」的恒等式, 今天成立吗?** (★把两个数写出来★) ★
★**⑤** ★**反向用例: 造一份【条数对得上但少了一条真位号】的假表 ⇒ 新闸必须真的红 (★每条反向用例都真能把它打红★)** ★
★**⑥** ★**新闸的裸跑 rc 必须是 1 还是 0?** (★自己说清为什么, 不许含糊★) ★

★★**★额外纪律★**★: ① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`) ② 只写本任务允许的文件, 不碰别人的 ③ 证据分级 [官网]/[实测]/[媒体]/[推算]/[0数据] 必须标 ④ ★**不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项** ⑤ 交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18) 并把输出贴进回复
