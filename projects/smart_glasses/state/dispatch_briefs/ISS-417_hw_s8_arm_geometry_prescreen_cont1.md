# ★★[cont1 续派 · ISS-417] hw-lead · 硬件总工

【项目总工派活 · 队列自动推进 · 闭环 ISS-417 (cont1)】你是 **硬件总工 (hw-lead)**。

★**开工第一件事**: 去 `cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses` 并读本任务全文 (brief 文件: `state/dispatch_briefs/ISS-417_hw_s8_arm_geometry_prescreen_cont1.md`) ⇒ 原文 brief 全文也在盘: `state/dispatch_briefs/ISS-417_hw_s8_arm_geometry_prescreen.md` ⇒ **题面/口径以它为准, 本头只说本趟的差量**。

★★【★★★ cont1 · 上一趟被【共因掐死】· 本趟【四件都在盘, 只缺交卷页里的两块】★★★】★★

★**死因 (main 本机实读 `~/.openclaw/subagents/runs.json` + transcript 末条, 零抄任何 agent 报告★)**:
  · 上一趟 `queue_iss417` = runId `09ae7b0d-24be-4757-9222-263a24bbfb17` · childSessionKey `agent:hw-lead:subagent:06bdf474-54d8-410f-85e5-acebb46ee51c` · sessionId `3c34c316-76da-49b6-8bfe-c0bf9775d322`
  · `runTimeoutSeconds` = **5400 (90 分钟)**, **没到** ⇒ ★**不是你超时** ★
  · 起 **2026-11-25 08:37:03** → 止 **08:54:01**, elapsed **16 分 59 秒** ⇒ ★**同一秒窗里死的还有 sw-lead 的 ISS-419 (08:53:59) ⇒ 共因中断** ★
  · 末条 `frozenResultText` 逐字: ★**"Now the final full run of all mandatory commands:"** ★ ⇒ ★**死在【终跑 + 交卷回复】之前** ★
  · ⇒ ★**本趟 = 从【已在盘的东西】接着做, 不是从零做 ⇒ 已在盘的直接用, 不许重跑** ★

★★**★上一趟实际留下什么 (★main 本机实测 2026-11-25 09:1x★) —— ★★本单【四分之四在盘, 但交卷页少两块】★★ ★**

| 项 | main 实测读数 | 结论 |
|---|---|---|
| ★**真相页 `HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md`** ★ | ★**在盘 · 32,499 B · md5 `dcbaaab5070f7ba78125583a0f753075` · 08:45** ★ | ★**直接用, 不许推倒重写** ★ |
| ★**作业包 `HW/PCB/BOARD_ONEPASS_S8_ARM_PRESCREEN_SOP.md`** ★ | ★**在盘 · 15,534 B · md5 `671dc0a07024635c4ba0c03272865b04` · 08:45** ★ | ★**直接用** ★ |
| ★**新闸 `HW/check_s8_arm_geometry_prescreen.py`** ★ | ★**在盘 · 45,744 B · md5 `c2c38f7339d63c26178cfd6fca729f92` · 08:44** ★ | ★**直接用** ★ · ★**main 本机亲跑: 裸跑 rc=1 (★红的是现状: 盘上 7 个配方全部有阻塞冲突★) · `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS`** ★ |
| ★**交卷页 `HANDOFF/2026-11-25_hw-lead_ISS417_S8开臂前几何体检闸.md`** ★ | ★**在盘 · 40,014 B · md5 `ffe1a6b614808ff7d8ffcf7ad0d63d4d` · 08:50** ★ | ★**在盘, 但【缺 B2 / B4 两块】⇒ 见下** ★ |
| ★**自有分片 `state/fragments/hw.yaml`** ★ | ★**在盘 · 856,643 B · 08:50** ★ | ★**已含 ISS-419/417 的登记** ★ ★**本趟只补 `interface_claims`** ★ |
| ★**留证 `logs/iss417/`** ★ | ★**在盘 · 7 个文件** (★`01_gate_run.json` · `01_gate_run.txt` · `02_gate_bare.txt` · `03_gate_selftest.txt` · `04_gate_check.txt` · `05_gate_live_check_help.txt` · `frag_before.json`★) ★ | ★**直接用** ★ |

★★**★★★ 本趟真正的问题 (★main 本机实跑 `state/gate_check.py` 拿到的读数, 零抄任何 agent 报告★)★★★ ★★
★**main 本机亲跑 `python3 state/gate_check.py` (09:1x) ⇒ 【Q1 交付齐备率】16/18 个必填验收块齐全, 缺口清单逐字:** ★
```
· hw-lead: 交接单缺 [B2] 验收标准自评 (逐条 通过/不通过/未验)
· hw-lead: 交接单缺 [B4] 接口取值声明 (interface_claims)
```
★**⇒ 【Q1 掉的 2 分全在你这份交卷页上】⇒ main 签收被卡在这两条上 ⇒ 本趟就是把这两块补齐** ★
★**★为什么判据认的是这两块 (★main 本机实读 `state/gate_check.py` L48~L53 `REQUIRED_BLOCKS`, 逐字★)★**:
```
B1 结论摘要          → ["结论", "结论摘要", "结论 (给", "一句话"]
B2 验收标准自评      → ["验收标准自评", "自评", "验收标准"]
B3 证据分级          → ["证据分级", "证据等级", "证据"]
B4 接口取值声明      → ["接口取值", "接口声明", "interface_claims", "接口请求"]
B5 未决项与卡点      → ["阻塞", "卡点", "未决", "待办"]
B6 自证复现命令      → ["复现", "复现命令", "自证"]
```
★**★你那份页现在的标题是 `## B2 · 交付物清单 + md5` 与 `## B4 · 自证逐条` ⇒ 它们的【内容】跟闸认的 B2/B4 不是一回事 (★闸是全文关键词匹配★) ⇒ 你的 B4-1~B4-7 里写的是「验收自查点①~⑤」, 那个词是『验收【自查】』不是『验收【标准】自评』 ⇒ 命中不了** ★
★★**★怎么补 (★main 本机实读判据链, 照做即可★)★★** ★
★**① 只许【追加】两块, 标题里必须含上列关键词逐字 (★名字自选, 但关键词一个不能少★)**:
  · `## B2A · 验收标准自评 (逐条 通过 / 不通过 / 未验)` ⇒ ★**把原 brief 的 5 条验收自查点 + 4 件交付物 + 新闸裸跑/自测 rc 逐条逐条自评 (★每条三选一: 通过 / 不通过 / 未验, 不许含糊★)** ★
  · `## B4A · 接口取值声明 (interface_claims)` ⇒ ★**列出你这条闸/作业面【对外声明的接口取值】(★键名 / 取值 / 出处 / 证据等级★)** ★
★**② B4A 里声明的接口取值必须【真的登记进自有分片】**: `state/fragments/hw.yaml` 的 `interface_claims` 现在 **563 条** ⇒ 补 **≥1 条 `iss417_` 前缀的键** ⇒ 补完 **564+** · ★**老的 563 条一条不许丢 / 不许改 / 不许删** ★ · ★**只走 `state/frag_write.py` (禁止 `open(p,"w")`)★** · ★**四项自检**: 条数只增 / 零丢 key / 零计划外 key / 老条目逐条 md5 未变 ★
★**③ 只许追加, 不许改你已写的任何一段** (★B1 / B3 / B5 / B6 / B7 / B8 / B9 逐字不动★) ⇒ ★**补之前先记下这份页现在的 md5 (`ffe1a6b614808ff7d8ffcf7ad0d63d4d`) 与字节数 (40,014), 补完再记一次, 两组数字都写进补块里 (★给你自己留痕★)** ★
★**④ 补完之后 `state/gate_check.py` 的 Q1 必须回到 18/18** ⇒ ★**若此刻 sw-lead 那条 cont1 还没把 ISS-419 交卷页落盘 ⇒ Q1 可能仍是 16/18 ⇒ 把你跑到的【实际】数字逐字贴出来, 不许挑着写, 更不许去改别人的文件来凑数** ★

★★**★★必跑命令 (★交卷时把输出原样贴进回复·★rc 必须逐条对上★)★★** ★
```
python3 state/check_brief_commands.py --brief-file state/dispatch_briefs/ISS-417_hw_s8_arm_geometry_prescreen_cont1.md   # rc=0
python3 HW/check_s8_arm_geometry_prescreen.py                            # rc=1 (★红的是现状·设计意图★)
python3 HW/check_s8_arm_geometry_prescreen.py --selftest                 # rc=0 · 末行逐字 ALL TESTS PASS
python3 state/merge.py                                                   # rc=0
python3 state/gate_check.py                                              # rc=0 · 【Q1】18/18 (★贴实际数★)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md HW/PCB/BOARD_ONEPASS_S8_ARM_PRESCREEN_SOP.md HW/check_s8_arm_geometry_prescreen.py
grep -c check_s8_arm_geometry_prescreen state/gate_check.py             # 必须 = 0 (★零挂链★)
```
★★**板三证 (★收工时必须仍是这三项逐字相同★)**: md5 `611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime `2026-11-06 07:07:17.362193413` ★

★★**★三条硬纪律 (★因为【你随时可能被共因掐死】★★)★★**:
  ① ★**先落盘, 后汇报**★ —— ★**B2A / B4A 两块 + 分片补登, 每完成一件【立刻写盘】, 千万别攒到最后一起写** ★
  ② ★**交卷页 + 自有分片 优先**★ —— 这两个是 main 签收的凭据 ⇒ ★**哪怕时间紧, 也要先把 B2A / B4A 写出来, 剩下的写进交卷页的「未完成」段 ⇒ 不许交半份然后什么都不留** ★
  ③ ★**"已在盘的读数直接用, 不要重跑"**★ —— ★**真相页 / 作业包 / 新闸 / 留证全在盘 ⇒ 照抄进补块即可 ⇒ 【不许】重跑新闸的那些扫描** ★

★★**★本单【不许】做的事 (★与原 brief 一致, 本头不放松★)★** ★
★**零写板 · 零落表 (除自有分片) · 零改既有闸判据 · 零改既有脚本 · 零改既有页正文 (★除了【你自己这份还没被签收的 ISS-417 交卷页】加两块★) · 零挂链 · 零外发 · 不代拍 · 不自签 `state/issue_log.yaml`★** ★
★**★本单属「板只改一次」纪律 ① (纯分析/作业包类, 不动板) ⇒ 本单【绝对不许动板】★** ★
★**★不许把外部依赖挂着当阻塞项 (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项** ★

★★**★额外纪律★**★: ① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`) ② 只写本任务允许的文件, 不碰别人的 ③ 证据分级 [官网]/[实测]/[媒体]/[推算]/[0数据] 必须标 ④ ★**不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项** ⑤ 交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18, 贴实际数) 并把输出贴进回复
