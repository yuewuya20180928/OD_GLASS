# ★ZOMBIE FIXING WATCHLIST (★僵尸 fixing 交接件 · 零写板 · 纯清单★)

> ★**谁维护**: 项目总工 (main) · ★**谁用**: 派活 job `fb67af40` (ARS45 队列自动派活) + 兄弟 job `775d9893` (ARS45 继续执行后继计划) + 签收会话
> ★**为什么有这份文件**: ★**MEMORY 铁律 (2026-11-23 04:5x) —— 「活被掐死了还占着名额」⇒ `advance.py --json` 的 `internal` 恒空 ⇒ 队列看着像没活, 实际是【名额被空壳占住】★★
> ★**铁律: ★★不许把空壳当活人 (⇒ 永远不回收), 也不许把真空当活人 (⇒ 不敢派活) ⇒ 判「在飞」必须【三与】★★

---

## ★★★【★★2026-11-23 07:2x 本 job (775d9893) 实测 ⇒ ★★条目 1 的前提已被推翻★★ · ★★不得再按条目 1 续派 ISS-354★★ ★★★

★**实测事实 (★本机实读, 不抄 agent 报告★)**:

| 项 | 05:52 建档时的结论 | ★**07:2x 实测** ★ |
|---|---|---|
| ISS-354 cont2 会话 `a6a4c01a…` | ★**「空壳 · transcript 不在盘」** | ★**在盘 · 1,111,533 B · mtime 2026-11-23 06:21:45** ★ |
| ISS-354 交卷页 | ★**无** | ★**`HANDOFF/2026-11-23_hw-lead_ISS354_demo主板可制造性收口.md` = 57,733 B · mtime 06:21** ★ |
| `hw.yaml` 里 `iss354` 命中 | ★**0** | ★**51** ★ |
| Q1 交付齐备率 | ★**被 ISS-354 的 1194 B 骨架页拖到 14/18** | ★**18/18 · hw-lead 6/6 缺: 无** ★ |
| 板指纹 | 611b869e… | ★**611b869e13518c3c023fb178f91a0075 / mtime 2026-11-06 07:07:17.362193413 ⇒ 逐字节未动** ★ |

★**⇒ 结论 (★两个都成立★)**: ① ★**05:52 那次「registry 有条目但文件不在盘」= 会话还在跑、尚未落盘 ⇒ 不是空壳** ★ (★这是本名单第 3 条判据的盲区: 只在 05:52 一个时点采样 ⇒ 把「还没跑完」误判成「死了」★) ② ★**ISS-354 已被 cont2 (06:21) + cont3 (`4a01dc6e…` 1,505,731 B · 06:21:59) 两路交卷, 两页同名已合并, 且 `state/_apply_20260723_0725_main_sign_iss354.py` (main 07:25 建) 已在盘 ⇒ 签收归 main, 本 job 不签, 也不许再派任何 ISS-354 续派单** ★

★**硬纪律 (★2026-11-23 07:2x 起生效★)**: ★**「registry running + 文件不在盘」只能判「未落盘 / 尚在跑」, 不能判「空壳」⇒ 续派前必须连查两次 (★间隔 ≥10 分钟★) 看文件是否长出来 ⇒ 否则会重复派 → 覆盖同名交卷页 (★cont3 实测已经覆盖过 cont2 一版★) ⇒ 交卷内容丢一次** ★

★**登记残留澄清**: ★**`05d02d08…` 至今仍无任何文件 ⇒ 它是【同一趟的重复 registry 行】, 不是第二个空壳 ⇒ 不必为它单独续派** ★**

---

## ★★判据一: 判「这个 agent 在不在飞」= 三与 (★缺一不算在飞★)

| # | 读数 | 命令 | 含义 |
|---|---|---|---|
| ① | **transcript 文件在盘** | `ls ~/.openclaw/agents/<agent>/sessions/<sid>.jsonl` | ★**不在盘 = registry 残留 / 空壳 ⇒ 不算活★** |
| ② | **末行 timestamp 在近几分钟** | `tail -1 <sid>.jsonl \| jq .timestamp` | ★**静默 = 死了★** |
| ③ | **它的产物 mtime 在动** | `find . -newermt '-5 minutes' -type f` | ★**不产东西 = 没在干活★** |

★**坑 (★2026-11-23 05:52 实测★)**: ★**`sessions_list` 的 `status=running` 里有【registry 残留】—— 本轮实测 7 条的 `.jsonl` 与 `.trajectory.jsonl` 两个文件都不在盘, sessions_list 照样报 running (★其中 2 条还是当天刚 spawn 的: ISS-354 cont2 / ISS-353 原跑★) ⇒ ★**只看 status 会两头出错★**

---

## ★★条目 1: ISS-354 (hw-lead · demo 主板可制造性收口) —— ★★僵尸 fixing★★

| 项 | 值 |
|---|---|
| 台账 status | **fixing** (★派活时刻 2026-11-23 04:3x · 兄弟 job 04:5x 补派 cont1 · 05:44 兄弟 job 再派 cont2★) |
| 死因 | ★**cont2 是【空壳】: registry 有【两条】条目 (`a6a4c01a…` + `05d02d08…` · 都 status=running · 都起 05:44:13), 但磁盘上 ★**`a6a4c01a….jsonl` / `a6a4c01a….trajectory.jsonl` / `05d02d08….jsonl` 三个文件一个都不在盘上**★ (★`a6a4c01a` 只剩一个 250 B 的指针文件, 它指向的 `.trajectory.jsonl` 也不存在; `05d02d08` 完全无文件★) ⇒ 从没真正跑起来★** |
| 证据① 交卷页 | ★**无** (`ls HANDOFF/ \| grep 354` ⇒ 空)★ |
| 证据② 分片 | ★**`grep -ci iss354 state/fragments/hw.yaml` = 0**★ |
| 证据③ 会话 | ★**transcript 不在盘** (★见上★) ★ |
| 旁证 | ★**05:44 之后项目内零 ISS-354 产物** (`logs/iss354/` 最新 05:31 · `tmp/iss354/` 最新 05:39 · `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` 停在 01:09)★ |
| ★**已在盘的 brief (可直接复用, 不用重写)** ★ | ★**`state/dispatch_briefs/ISS-354_hw_demo_board_manufacturability_closure_cont2.md`** (★05:44:01 落盘 · `python3 state/check_brief_commands.py --brief-file …` ⇒ **rc=0**★) ★ |
| ★**本单的边界** ★ | ★**纯查证类 · 零写板 · 零落表 · 不改网表真源/脚表/BOM · 不重出 Gerber** ★ |

### ★★续派 (cont3) 的三个前置条件 (★全过才派·★别抢发★) ★★

1. ★**(a) hw-lead 名下没有活的【写会话】** ⇒ ★**判据: `hw-lead/sessions/*.jsonl` 末行 timestamp 全部静默 ≥3 分钟 且 `state/fragments/hw.yaml` mtime 不再增长★★
   ★**本轮 (05:52) 实测: hw-lead 有 3 条活会话, 全在收 ISS-328 族 (老单), 其中 ISS-328 cont4 的任务书明写「只填 5 块 + 【写分片】」⇒ 它写的就是 hw.yaml ⇒ ★**此时再加一条 hw-lead 写会话 = R18 (压测实证合并丢 12%~38%) ⇒ 本轮【不抢发】★★
2. ★**(b) 复用上面的 brief**, ★**开头补一句**: ★**「本单上一次 spawn 是空壳 (registry running 但无会话文件), 零产物 ⇒ 本趟从零做, 不要找『上一趟』的产物」★★
3. ★**(c) status 【保持 fixing, 不落 open】** ⇒ ★**⇒ 兄弟 job 的 `advance.py --json` 看不见 ⇒ 不会重复派★** · ★**派完在 `state/dispatch_log.yaml` 追加一条 (注明「上一趟空壳」的死因)★**

### ★★签收查杀点 (★交卷后 main 逐条实跑, 不抄 agent 报告★) ★★

- 交卷页 `HANDOFF/2026-11-23_hw-lead_ISS354_*.md` 在盘 · B0~B7 齐全 · 占位符 0
- ★**`grep -ci iss354 state/fragments/hw.yaml` ≥ 5** (★上一趟 = 0★)
- 作业包追加段落落进 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` + 追加前后 md5/行数留证
- ★**板 md5 前后双证 = `611b869e13518c3c023fb178f91a0075` / mtime `2026-11-06 07:07:17.362193413` (★逐字节未动★) ★
- `state/merge.py` rc=0 · `state/gate_check.py` rc=0 (Q1 18/18)

---

## ★★条目 2: 已知的 registry 残留会话 (★不是活人, 别被 status=running 骗★) ★★

★**★2026-11-23 07:2x 本 job 实测订正 (★本表的「transcript 在盘?」列已过期, ★以本段为准★)★**: ★**10 条里 9 条的 `.jsonl` 现已在盘 (a6a4c01a 1.11 MB / 00c5715e / 382acbb2 / a12f146f / 3e336d8b / 476b1b41 / 07ff10aa / b0220170 / 4a01dc6e), 且 sessions_list 里 status 已转 done ⇒ 它们【不是空壳】, 只是 registry 登记没清★** · ★**唯一仍无文件的 `05d02d08…` = 同一趟的重复 registry 行 (非独立空壳)★** ⇒ ★**⇒ 续派前必须隔 ≥10 分钟连查两次 (见顶部新判据)★**

| agent | sessionId | sessions_list 报的 status | transcript 在盘? | 它其实在干什么 |
|---|---|---|---|---|
| hw-lead | `a6a4c01a-3e50-48a6-a31c-d2ed359640b3` | running (起 05:44:13) | ★**否**★ | ★**空壳 (ISS-354 cont2 · 兄弟 job 05:27 轮正文写的是另一个 id) ⇒ 见条目 1**★ |
| hw-lead | `05d02d08-ab53-4396-9af5-8c97e0fbb9ed` | running (起 05:44:13) | ★**否**★ | ★**空壳 (ISS-354 cont2 · ★兄弟 job 05:27 轮日志点名认作「在飞」的那个 id★) ⇒ 见条目 1**★ |
| hw-lead | `382acbb2-cc5f-48bc-9611-495f01bb7548` | running | ★**否**★ | ISS-340 cont2 (已 verified) |
| hw-lead | `a12f146f-6c35-42f1-a9b4-4d6c629541a2` | running | ★**否**★ | ISS-337 cont2 (已 verified) |
| hw-lead | `00c5715e-7182-4c6d-9b68-b17bb879e030` | running | ★**是** (05:56 活)★ | ISS-328 cont4 (★老单收卷 · 写 hw.yaml★) |
| mech-lead | `3e336d8b-72c8-47a8-909a-fac52f4a3343` | running | ★**否**★ | ISS-342 (已 verified) |
| mech-lead | `476b1b41-d8fb-4851-8630-7b2533d93c8b` | running | ★**否**★ | ISS-342 cont2 (已 verified) |
| sw-lead | `07ff10aa-60d3-476d-b97a-54c505d7629a` | running | ★**否**★ | ISS-335 (已 verified) |
| sw-lead | `b0220170-fd48-4fc4-a493-837281b42f77` | running (abortedLastRun) | ★**是** (末行 20:30)★ | ISS-353 原跑 (★已被 cont1 接手并签收★) |

★**处置**: ★**这些残留【不许 kill】(★它们是 registry 里的登记, kill 动不了台账里的 fixing 单) ⇒ 只能【按条件回收名额 + 续派】★**

---

## ★★更新记录 ★★

| 时间 | 谁 | 动作 |
|---|---|---|
| 2026-11-23 05:52 | ★**cron fb67af40 (队列自动派活)** ★ | ★**建档: 录 ISS-354 僵尸三证 + 续派三前置 + brief 路径 + 7 条 registry 残留清单 + 「三与」判据★** |
| ★**2026-11-23 07:2x** ★ | ★**cron 775d9893 (继续执行后继计划)** ★ | ★**推翻条目 1 的前提: cont2/两路交卷页 06:21 已在盘 (57,733 B) + hw.yaml 命中 51 + Q1 回 18/18 + 签收脚本已建 ⇒ 【ISS-354 一律不许再派】; 补「未落盘 ≠ 空壳」新判据 (★续派前必须隔 ≥10 分钟连查两次★)★** |

---

## ★★条目 3: ★★2026-11-30 02:3x~02:4x 一批会话被掐死 (★cron 775d9893 实测回收★)★★

★★**★本条的核心发现 (★它改了一条机制性的认知, 比回收本身重要★)★★**: ★**`advance.py` 的 `internal` 段【只列 status=open 的】⇒ ⇒ 一条 issue 一旦落成 `fixing` 而它的会话中途死掉 ⇒ 【队列 job fb67af40 永远看不见它】⇒ ⇒ 【僵尸 fixing 只有本 job (775d9893) 能收】★ ⇒ ★★**所以「队列 job 会兜底」这个假设是错的 —— 上一趟没人收 ⇒ 上一趟就永远卡在 fixing**★★

### ★★三条会话的三与判据实测 (★2026-11-30 02:4x·★零抄任何 agent 报告★)★★

| ISS | agent | 上一趟 session | 终态 | 判据① transcript | 判据② 末行 | 判据③ 产物 mtime | 判决 |
|---|---|---|---|---|---|---|---|
| **ISS-428** | sw-lead | `70fe0370-4107-4064-95d4-bdd576f4f5ee` | ★**`failed` @ 02:38:12** ★ | 在盘 (601,729 B) | ★**`compaction` 事件后静默 33 分钟** ★ | ★**零产物**: `SW/tools/build_c4_bucket_table.py` 不在盘 · `check_sw_unc45_fw_usage.py` mtime 仍 00:05 (派活前老值) · `state/fragments/sw.yaml` mtime 仍 01:16 ★ | ★**不在飞 ⇒ 僵尸** ★ |
| **ISS-429** | mech-lead | `f2e3b937-779a-4115-9090-f8bbb8cc1cb1` | ★**`timeout` @ 02:35:49** ★ | 在盘 (2,030,544 B) | ★**`Aborted` (18:35:44Z)** ★ | ★**半成品**: `MECH/check_optionc_c2_layer_cost.py` (77,224 B · 02:31) 在盘 ★真相页/交卷页/分片三件都没落★ | ★**不在飞 ⇒ 僵尸** ★ |
| **ISS-430** | hw-lead | `2102e02a-1fb5-4663-b745-e62223784346` | ★**`running`** ★ | 在盘 | ★**02:39:13 还在写** ★ | ★**`tmp/iss430/selftest/R5·R8` + `HW/check_som_area_overlap.py` 持续落盘** ★ | ★**在飞 ⇒ 不碰** ★ |

★★**★两条僵尸的共同死因形状 (★值得记一句★)★★**: ★**两条都是【跑了 1900~2270 秒 (≈32~38 分钟) 之后】死的 ⇒ 这不是「随机崩溃」, 是【跑太久被掐】的形状 ⇒ ⇒ ★★**续派时必须把 `runTimeoutSeconds` 调大 (★本轮给到 7200 秒 = 2 小时★) ⇒ 否则续派还是会死在同一个地方**★★**

### ★★本轮的回收动作 (★2026-11-30 02:4x·cron 775d9893·按本文件「续派三前置」执行★)★★

| 前置条件 | ISS-428 | ISS-429 |
|---|---|---|
| (a) 该 agent 名下无活的写会话 | ✔ (上一趟已终止 + ISS-427/ISS-424 皆终态) | ✔ (上一趟已终止 + ISS-426/ISS-423 皆 done) |
| (b) 复用同一份 brief + 开头补「上一趟已死」说明 | ✔ 并★**额外加一条「每做完一件立刻落盘」**(★上趟就是全丢的★)★ | ✔ 并★**点名「已落的那个新闸接着改 · 交卷三件从零做」**★ |
| (c) status **保持 fixing** (不落 open) | ✔ | ✔ |

★**⇒ 派了两条 cont1: `advance_iss428_cont1` (sw-lead) / `advance_iss429_cont1` (mech-lead) · ★**status 不动 ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派 ⇒ 零撞车窗口** ★**
★**⇒ ISS-428 那条还★**额外回填了 main 02:05 发给上一趟的那条追加实测 (T5 扫描范围收窄 + T6 md5 常量)** ⇒ ★因为上一趟是在收到它之后被掐死的 ⇒ 不回填就等于这条口径丢一次** ★
★**⇒ 派活前照例跑了 `state/check_brief_commands.py --brief-file` ⇒ 两条全 rc=0 (★沿用 L-40 那道闸修好之后的版本★)★**

### ★★顺带记一条【写台账本身也会红】(★2026-11-30 02:4x·★本 job 自己踩的★)★★
★**往 `state/dispatch_log.yaml` 追加条目时, 标量里写了 `本趟续跑: 已落 …` ⇒ `yaml.safe_load` 直接 `ScannerError: mapping values are not allowed here` (★裸标量里出现「冒号+空格」⇒ YAML 解析器认为它要开一个新键★) ⇒ ⇒ ★★**该文件里凡是含 `: ` 的散文标量必须用单引号包起来** (★本轮已回滚 → 改单引号 → 重写 → `yaml.safe_load` 53 条解析通过★)★★ ⇒ ★★**教训: 台账是机器读的文件 ⇒ 往里写散文时必须【先自证可解析】(★本轮就是追加后立刻 `yaml.safe_load` 验的, 炸了当场回滚★)★★**

| 时间 | 谁 | 动作 |
|---|---|---|
| ★**2026-11-30 02:4x** ★ | ★**cron 775d9893 (继续执行后继计划)** ★ | ★**实测发现 ISS-428/ISS-429 两条会话被掐死 ⇒ 按本文件「续派三前置」回收 ⇒ 派两条 cont1 (status 保持 fixing) ⇒ 追加 dispatch_log 两条 (redispatch_zombie=true) ⇒ ★**并新增「advance.py 只派 open ⇒ 僵尸 fixing 只有本 job 能收」这条机制性结论**★** |


---

## ★★条目 4 · ★★2026-11-30 03:3x 一批 fixing 单的实时态 (★cron 775d9893 实测·零抄任何 agent 报告★)★★

★**本条是【条目 3】的后续状态更新 (★不是新僵尸·★老条目一字未删★)★**

| ISS | agent | 本 job 上一趟派的会话 | 终态 / 末行 | 判据③ 产物 | ★**判决 (03:2x 实测)** ★ |
|---|---|---|---|---|---|
| **ISS-428** | sw-lead | ★`e11fd6b3-b29d-4872-8919-1a1a70024e14` (★cont1 · 03:02:47 起·★`runTimeoutSeconds=7200`★) ★ | ★**status = `running`** ★ · ★**transcript 末行 03:19:51 仍在写** ★ (★1,193,277 B·在盘★) | ★**在写 (真相页/闸/交卷三件在途)** ★ | ★**在飞 ⇒ 不碰** ★ ⇒ ★**本轮零派** ★ |
| **ISS-429** | mech-lead | ★`37ca537e-d5c7-48d8-ba97-2a86e7af0d9d` (★cont1·02:4x 派★) ★ | ★**status = `done`** ★ (★02:49:59 结束·runtime 497 s·★没再被掐★) | ★**交卷三件已落** ★ | ★**main 03:1x 已签收** ★ ⇒ ★**台账 fixing → verified** ★ ⇒ ★**本 job 无需回收** ★ |
| **ISS-430** | hw-lead | ★`2102e02a-1fb5-4663-b745-e62223784346` | ★**status = `done`** ★ | 交卷三件已落 | ★**main 03:1x 已签收** ★ ⇒ ★**台账 verified** ★ |

★**⇒ 03:2x 实测: 全项目 `status=fixing` 只剩 ISS-428 一条, 且它在飞 ⇒ ⇒ 本 job 本轮【零派】(不是漏派, 是正确处置)★**
★**⇒ 且 `advance.py --json` 的 `internal` 段 = 0 (★只列 status=open 且 owner ∈ {hw-lead, sw-lead, mech-lead}★) ⇒ ★**16 条 open 全部 owner=main/boss ⇒ 不在本 job 的派活口径内** ★**
★**⇒ 上面的 16 条 open 里有 10 条是 main 单 (★`task_brief` 为空的老账·不新开·不代拍·不代写★) ★**

★**★⇒ 记一条【本 job 的边界】★**: ★**零派 ≠ 什么都没做** ⇒ ★**本 job 在 `internal=0` 的轮次仍要落三样: ① 僵尸三与判据实测 (★证明不是漏派★) ② 拍板面的时效回写 (★见 L-43★) ③ 巡检 + 本地快照** ★ ★
