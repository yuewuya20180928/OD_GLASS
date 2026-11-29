# ★★[cont1 续派 · ISS-419] sw-lead · 软件总工

【项目总工派活 · 队列自动推进 · 闭环 ISS-419 (cont1)】你是 **软件总工 (sw-lead)**。

★**开工第一件事**: 去 `cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses` 并读本任务全文 (brief 文件: `state/dispatch_briefs/ISS-419_sw_rename_detect_coverage_cont1.md`) ⇒ 原文 brief 全文也在盘: `state/dispatch_briefs/ISS-419_sw_rename_detect_coverage.md` ⇒ **题面/口径以它为准, 本头只说本趟的差量**。

★★【★★★ cont1 · 上一趟被【共因掐死】· 本趟【只剩交卷页】★★★】★★

★**死因 (main 本机实读 `~/.openclaw/subagents/runs.json` + transcript 末条, 零抄任何 agent 报告★)**:
  · 上一趟 `queue_iss419` = runId `186dd04e-909d-4d6f-ac5d-701229cba38b` · childSessionKey `agent:sw-lead:subagent:a9e2dde9-ec6f-4136-a543-8f17dacb5919` · sessionId `f412d63a-ae8e-4695-af77-955c65e0c31f`
  · `runTimeoutSeconds` = **5400 (90 分钟)**, **没到** ⇒ ★**不是你超时** ★
  · 起 **2026-11-25 08:37:44** → 止 **08:53:59**, elapsed **16 分 15 秒** ⇒ ★**同一秒窗里死的还有 hw-lead 的 ISS-417 (08:54:01) 与 mech-lead 的 ISS-418 (08:53:30 交卷) ⇒ 共因中断** ★
  · 末条 `frozenResultText` 逐字: ★**"All four self-checks pass. Now the handoff page — let me gather the final md5s."** ★ ⇒ ★**死在【写交卷页】这一步之前** ★
  · ⇒ ★**本趟 = 从【已在盘的东西】接着做, 不是从零做 ⇒ 已在盘的直接用, 不许重跑** ★

★★**★上一趟实际留下什么 (★main 本机实测 2026-11-25 09:1x★) —— ★★本单【四分之三在盘】★★ ★**

| 项 | main 实测读数 | 结论 |
|---|---|---|
| ★**真相页 `SW/BOARD_ONEPASS_SW_RENAME_DETECT_COVERAGE.md`** ★ | ★**在盘 · 62,187 B · md5 `dc68078b837a5fce72acadd1e0a70a91` · 08:47** ★ | ★**直接用, 不许推倒重写** ★ |
| ★**新闸 `SW/tools/check_sw_rename_detect_coverage.py`** ★ | ★**在盘 · 44,003 B · md5 `7cd6d9bc3f1fea613a9eb58d78e622c4` · 08:44** ★ | ★**直接用** ★ · ★**main 本机亲跑: 裸跑 rc=1 (★红的是现状·设计意图★) · `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` · 反向 11/11 通过** ★ |
| ★**自有分片 `state/fragments/sw.yaml`** ★ | ★**在盘 · 836,030 B · md5 `3eabe25dfeb0511951e9196a629926e5` · 08:49** ★ | ★**已含 ISS-419 三条 artifact 登记 (真相页 / 闸 / 交卷页)★** ★ ★**注意: 交卷页那条登记【已经登记、但那个文件此刻不存在】⇒ 你这趟就是把这个承诺兑现** ★ |
| ★**交卷页 `HANDOFF/2026-11-25_sw-lead_ISS419_改名漂移检测覆盖度闸.md`** ★ | ★**✘ 不存在** ★ | ★**本趟唯一要新建的一件 (★路径与上面那条分片登记逐字一致, 不许改文件名★)★** ★ |
| ★**留证 `logs/iss419/`** ★ | ★**18 个文件在盘** (★`00_prefix_md5.txt` · `01_freeze_registry_stdout.txt` · `02_analysis_stdout.txt` · `02_matrix.json` · `03_caliber_variants.json` · `05_scenarios.json` · `07_gate_bare.txt` · `08_gate_selftest.txt` · `09_matrix_rows.md` · `10_summary.json` · `12_merge.txt` · `13_gate_check.txt` 等★) ★ | ★**直接用, 不许重跑那些扫描** ★ |
| ★**沙盒 `tmp/iss419/`** ★ | ★**5 个文件 + `coverage_sbx/` 在盘** ★ | ★**直接用** ★ |

★★**★本趟的活只有两件 (★按这个顺序, 别乱序★)★** ★

| # | 本趟要做 | 说明 |
|---|---|---|
| ★**①'** ★ | ★**交卷页 `HANDOFF/2026-11-25_sw-lead_ISS419_改名漂移检测覆盖度闸.md`** ★ | ★**B1~B7 七块全填 (★`state/gate_check.py` Q1 的六块口径★) + 验收自查 6 问逐条回答 (★原文在下面, 逐字抄进页面★) + 证据分级表 + 留给 main 的问句 (★一条都不代拍★)** ★ ★★**★写完【立刻落盘】★** ★ |
| ★**②'** ★ | ★**自有分片补登 `interface_claims`** ★ | ★**B4 那块必须【真的登记进 `state/fragments/sw.yaml` 的 `interface_claims`】: 补 **≥1 条 `iss419_` 前缀的键** · 现在 **380 条** ⇒ 补完 **381+** · ★**老的 380 条一条不许丢 / 不许改 / 不许删** ★ · ★**只走 `state/frag_write.py` (禁止 `open(p,"w")`)★** · ★**四项自检**: 条数只增 / 零丢 key / 零计划外 key / 老条目逐条 md5 未变 ★ ★★**★写完【立刻落盘】★** ★ |
| ★**③'** ★ | ★**终跑 + 交卷回复** ★ | ★**必跑命令逐条 rc 原样贴进交卷页 B6 + 回复正文** ★ |

★★**★★★ 关键闸门 (★main 本机实读判据链, 你必须知道, 否则你这页一落盘会把 Q1 拉低★)★★★ ★★
★★**① `state/gate_check.py` L48~L53 `REQUIRED_BLOCKS` 六块 + 关键词候选 (★逐字★)**: ★
```
B1 结论摘要          → ["结论", "结论摘要", "结论 (给", "一句话"]
B2 验收标准自评      → ["验收标准自评", "自评", "验收标准"]
B3 证据分级          → ["证据分级", "证据等级", "证据"]
B4 接口取值声明      → ["接口取值", "接口声明", "interface_claims", "接口请求"]
B5 未决项与卡点      → ["阻塞", "卡点", "未决", "待办"]
B6 自证复现命令      → ["复现", "复现命令", "自证"]
```
★★**② 评分单的选取规则 (★main 本机实读 `handoff_files()` + `pick_handoff()`★)**: ★**按【文件名倒序】取最新一份 ⇒ 你这份 `..._ISS419_...md` 一落盘, sw-lead 的评分单就会从 `ISS416` 换成你这页 (★`ISS419` > `ISS416` 逐字★) ⇒ ★**你这页缺任何一块 = 【真倒退】(★不回退到老的齐备页★) ⇒ Q1 会从 16/18 掉到 15/18 或更低** ⇒ ★**六块必须齐, 一个关键词都不能少** ★ ★
★★**③ main 本机实跑 `python3 state/gate_check.py` 现在的读数**: ★**【Q1】16/18** · 缺口清单逐字 = ★**`hw-lead: 交接单缺 [B2] 验收标准自评 (逐条 通过/不通过/未验)`** + ★**`hw-lead: 交接单缺 [B4] 接口取值声明 (interface_claims)`** ⇒ ★**sw-lead 现在是 6/6 (按 ISS-416 页算) ⇒ 你这页落盘后 sw-lead 必须仍是 6/6 ⇒ 期望 Q1 = 18/18 (若 hw-lead 那条 cont1 已补上) 或 16/18 (若还没补) ⇒ 两种都算通过, ★但不许低于 16/18⇒ 把你跑到的【实际】数字逐字贴出来, 不许挑着写, 更不许去改别人的文件来凑数** ★
★★**④ Q3 (★`state/gate_check.py` Q3 接口声明率★)**: 全员 1392 条 (hw 563 / sw 380 / mech 449) · 目标 ≥3 条/总工 ⇒ ★**你补的 `iss419_` 条目只增不减, 老 380 条一条不许动** ★

★★**★★交卷页必须逐条回答的 6 问 (★原 brief 的验收自查点, 逐字抄进页面★)★★**
★**①** ★**源文件冻结表今天到底几条? `--freeze-registry` 今天会产出几条? 差的那几条逐个列出来** ★
★**②** ★**186 个待改名里, C2 抓得到几个、抓不到几个?** (★给两个数 + 抓不到的那几个逐个列出★) ★
★**③** ★**改名后这 186 个旧名, 各自落进哪个桶? 有没有哪个【落不进任何 FAIL 桶 ⇒ 改了名没人抓】?** (★逐条给判据 + 实跑输出★) ★
★**④** ★**SOP 那条「冻结表条数 == dump 的 OK 条数」的恒等式, 今天成立吗?** (★把两个数写出来★) ★
★**⑤** ★**反向用例: 造一份【条数对得上但少了一条真位号】的假表 ⇒ 新闸必须真的红 (★每条反向用例都真能把它打红★)** ★
★**⑥** ★**新闸的裸跑 rc 必须是 1 还是 0?** (★自己说清为什么, 不许含糊★) ★
★**★这 6 问的答案 main 已经有现成读数在盘上 (★`logs/iss419/02_matrix.json` · `logs/iss419/09_matrix_rows.md` · `logs/iss419/10_summary.json` · `logs/iss419/07_gate_bare.txt` · `logs/iss419/08_gate_selftest.txt`★) ⇒ ★**直接取用, 不许重跑那些扫描** ★

★★**★三条硬纪律 (★因为【你随时可能被共因掐死】★★)★★**:
  ① ★**先落盘, 后汇报**★ —— ★**①' ②' 每完成一件【立刻写盘】, 千万别攒到最后一起写** ★
  ② ★**交卷页 + 自有分片 优先**★ —— 这两个是 main 签收的凭据 ⇒ ★**哪怕 B3/B5/B7 想不全, 也要先把 B1/B2/B4/B6 这四块写出来 (★闸认的就是这四块 + B3/B5★)**, 把没做完的写进交卷页的「未完成」段 ⇒ ★**不许交半份然后什么都不留** ★
  ③ ★**"已在盘的读数直接用, 不要重跑"**★ —— ★**真相页 / 新闸 / 留证 / 沙盒全在盘 ⇒ 照抄进交卷页即可 ⇒ 【不许】重跑 `--freeze-registry` / 重跑那 186 条矩阵扫描** ★

★★**★★必跑命令 (★交卷时把输出原样贴进回复·★rc 必须逐条对上★)★★** ★
```
python3 state/check_brief_commands.py --brief-file state/dispatch_briefs/ISS-419_sw_rename_detect_coverage_cont1.md   # rc=0
python3 SW/tools/check_sw_rename_detect_coverage.py                            # rc=1 (★红的是现状·设计意图★)
python3 SW/tools/check_sw_rename_detect_coverage.py --selftest                 # rc=0 · 末行逐字 ALL TESTS PASS
python3 state/merge.py                                                         # rc=0
python3 state/gate_check.py                                                    # rc=0 · 【Q1】≥16/18 (★贴实际数★)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv SW/tools/check_sw_ref_reachability.py SW/BOARD_ONEPASS_SW_RENAME_DETECT_COVERAGE.md SW/tools/check_sw_rename_detect_coverage.py
grep -c check_sw_rename_detect_coverage state/gate_check.py                   # 必须 = 0 (★零挂链★)
```
★★**板三证 (★收工时必须仍是这三项逐字相同★)**: md5 `611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime `2026-11-06 07:07:17.362193413` ★

★★**★本单【不许】做的事 (★与原 brief 一致, 本头不放松★)★** ★
★**零写板 · 零落表 (除自有分片) · 零改既有闸判据 · 零改既有脚本 (★含 `SW/tools/check_sw_ref_reachability.py` 一个字节★) · 零改既有页正文 (★含 `SW/BOARD_ONEPASS_SW_MUSTCHANGE_FACE_IMPACT.md` / `SW/BOARD_ONEPASS_SW_SILENT_SKIP_GUARD.md` 一个字节★) · 零挂链 · 零外发 · 不代拍 · 不自签 `state/issue_log.yaml`★** ★
★**★特别提醒**: ★**不许跑 `--freeze-registry` 去【重建】`SW/tools/check_sw_ref_reachability.py` 里那张冻结表 (★那是已签收件, 改它要重签+留痕, 那是 main 的地界★) ⇒ 只【现读】它的输出当数据可以, 【写回源文件】不行** ★
★**★本单属「板只改一次」纪律 ① (纯分析/作业包类, 不动板) ⇒ 本单【绝对不许动板】★** ★
★**★不许把外部依赖挂着当阻塞项 (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项** ★

★★**★额外纪律★**★: ① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`) ② 只写本任务允许的文件, 不碰别人的 ③ 证据分级 [官网]/[实测]/[媒体]/[推算]/[0数据] 必须标 (★本单零外发 ⇒ [官网]/[媒体] 应为零条, 若非零必须逐条说明, 不许藏★) ④ ★**不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项** ⑤ 交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 ≥16/18) 并把输出贴进回复
