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


---

## ★★条目 5 · ★★2026-11-30 04:05:32 一次 gateway reload ⇒ 一批会话批量死 + 一批交付物【迟到了 28 分钟】★★ (★cron 775d9893 实测·零抄任何 agent 报告★)

★★**★本条的核心发现 (★它比回收本身更重要★)★★**: ★**「会话死了」不等于「这趟活白干了」⇒ 被打断的会话在 gateway 重载后【被恢复并继续跑】⇒ 交付物在【重载之后 04:30~04:33】才陆续落盘 ⇒ ★★于是台账 `status` 停在 `fixing` 而产物其实【已经齐了】⇒ 若只按「会话死了就重派」⇒ 会重复派 + 覆盖同名交卷页 (★cont3 覆盖 cont2 的老坑会重演★)★★ ★

### ★★时间线 (★本 job 2026-11-30 07:4x~07:5x 本机实读·零抄任何 agent 报告★)★★

| 时刻 | 事件 | ★**本机证据 (★逐条可复跑★)** ★ |
|---|---|---|
| ★**02:38:12** ★ | sw-lead ISS-428 原跑死 (compaction 后静默) | ★`sessions_list` status=failed · transcript 末行 ts = `2026-11-29T18:38:12Z`★ |
| ★**02:4x** ★ | ★**本 job 派 ISS-428 cont1 (`e11fd6b3`) + ISS-429 cont1 (`37ca537e`) + 补签 ISS-429** ★ | ★`state/dispatch_log.yaml` 末两条 + `state/issue_log.yaml`★ |
| ★**03:15** ★ | main 签收 ISS-429 / ISS-430 | ★`state/issue_log.yaml` `verify_date=2026-11-30` + `fix_ref`★ |
| ★**03:02~03:19** ★ | ★**ISS-428 cont1 (`e11fd6b3`) 在飞 · transcript 末行 03:19:51 仍在写** ★ | ★transcript 在盘 1,193,277 B·末行 ts `2026-11-29T19:19:51Z`★ |
| ★**04:02:55** ★ | ★**`e11fd6b3` 的【最后一行】= 03:02~04:02 区间内的静默点** ★ | ★transcript 末行 ts = `2026-11-29T20:02:55Z` · 之后不再增长★ |
| ★**04:03** ★ | ★**兄弟 job fb67af40 落 ISS-431 / ISS-432 为 `fixing` (铁律⑩-i 先落 fixing 再 spawn) + 写两份 brief (04:02)** ★ | ★`state/_apply_20261130_0345_cronfb67af40_open431_432.py` + 两份 brief mtime 04:02★ |
| ★**04:04:15** ★ | ★**fb67af40 spawn ISS-431 (run `queue_iss431`) ⇒ ★**ISS-432 的 spawn 还没发生** ★ | ★`~/.openclaw/subagents/runs.json` id `0c89b781-…`·`startedAt`=04:04:15★ |
| ★**04:05:32** ★ | ★★★**gateway reload ⇒ 整批会话被打断**★★★ | ★★**mech-lead 会话 `e352ce29` 的首条 user 消息逐字: 「Your previous turn was interrupted by a gateway reload」★★★ ★ |
| ★**04:05:32** ★ | ★**`queue_iss431` 死 (ISS-431 一件交付物都没落)** ★ | ★runs.json `endedAt`=04:05:32 ★ |
| ★**04:30~04:33** ★ | ★★★**被打断的会话【被恢复并继续跑】⇒ 交付物陆续落盘**★★★ ★ | ★`HANDOFF/2026-11-30_sw-lead_ISS428_….md` mtime **04:33:18** · `2026-11-29_hw-lead_ISS420_….md` **04:32:46** · `2026-11-25_sw-lead_ISS411_….md` **04:31:24** · `2026-11-25_hw-lead_ISS417_….md` **04:31:11** ★ |
| ★**04:33~04:36** ★ | ★**又有一批会话被统一 reap (★20+ 条 · endedAt 全落在 15 秒窗口内★)** ★ | ★runs.json `endedAt` 集中于 04:33:48~04:36:00★ |
| ★**07:4x** ★ | ★**本 job 实测: 交付物齐了但台账 `status` 仍 = `fixing` ⇒ ⇒ 补签收** ★ | ★**ISS-428 六件关键件 md5 逐条对拍全中 · 双闸 rc=0 · 生成器 selftest `ALL TESTS PASS` · 板三证未变**★ |
| ★**07:4x** ★ | ★**本 job 派 ISS-431 cont1 + ISS-432 cont1 (两家的 agent 名下均无活写会话)** ★ | ★`state/dispatch_log.yaml` 末两条 `redispatch_zombie=true`★ |

### ★★★【★★本条给下来的三条硬纪律 (★都可复用★)★★】★★

★**① 「会话 `status=failed` / 被 reap」⇒ 【不能直接当「没交卷」】⇒ 必须【查盘上产物】★★**
★**★判据顺序: ① `HANDOFF/` 有没有本单交卷页 (看 mtime) ② 本单该落的闸/真相页文件在不在 (看 mtime) ③ 本单自有分片命中数 (0 = 没落) ⇒ ★三条都 0 才是「真没交卷」★**
★**★本轮的反例 (★就踩在眼前★)**: ★**ISS-428 的会话 04:02 就静默了、04:33:18 被 reap 前的最后时刻它把交卷页落了 ⇒ 若只看「会话死了」就重派 ⇒ ★★交卷页会被同名覆盖 (★cont3 覆盖 cont2 的老坑★)★** ★

★**② ★★「`sessions_spawn` 返回的 `childSessionKey` 里的 id」≠「盘上 transcript 的文件名」★★ ⇒ ★**查 transcript 必须按【agent 目录 + mtime】找, 不能按 childSessionKey 的 id 找★** ★
★**★本轮实测 (★两例都验过★)**: ★**childSessionKey = `agent:hw-lead:subagent:07e03c1c-daf9-46af-9b25-c7ee33212bcf` ⇒ 盘上 transcript = `hw-lead/sessions/92e7f942-62a1-4cac-9c3d-7f2562dd009e.jsonl`★** ★
★★**childSessionKey = `agent:mech-lead:subagent:d60af206-8ad0-4a12-81fb-62042ebbf8e4` ⇒ 盘上 transcript = `mech-lead/sessions/475395cf-77f6-44ad-a03e-d83e2fcd65de.jsonl`★★** ★
★**★⇒ 真 id 在 `~/.openclaw/agents/<agent>/sessions/sessions.json` 里 (`sessionId` 字段) ★ ⇒ ★**若照着 childSessionKey 找文件 ⇒ 永远判「transcript 不在盘」⇒ 会把【活着的】会话误判成空壳 ⇒ ★★这正是本名单顶部「判据①」原本会踩的坑, 现在被实测钉死了★★** ★

★**③ 「spawn 从未发生」与「spawn 发生了但被掐」必须分开判 ⇒ 第一判据 = `~/.openclaw/subagents/runs.json` 有没有对应 run 记录★**
★**★本轮两例**: ★**ISS-431 = 有 run 记录 (`queue_iss431` · 起 04:04:15 止 04:05:32) ⇒ 「spawn 了但被重载掐死」· ★ISS-432 = 【无任何 run 记录】⇒ 「spawn 根本没发生」⇒ 两种处置虽同为【续派 cont1·status 保持 fixing】, 但【preamble 里写的话不一样】(★一个是「上一趟死了」· 一个是「上一趟从未起来」★)★** ★

### ★★本轮的两条续派怎么派的 (★按本文件顶部「续派三前置」执行·逐条自证★)★★

| 前置条件 | ★**ISS-431 (hw-lead)** ★ | ★**ISS-432 (mech-lead)** ★ |
|---|---|---|
| ★**(a) 该 agent 名下无活的写会话** ★ | ✔ (★三与判据实测: 三家 agent 的 session 文件 30 分钟内零改动 · `subagents list` active=0 · `sessions_list` 无 running★) | ✔ (★同左★) |
| ★**(b) 复用同一份 brief + 开头补「上一趟怎么了」说明** ★ | ✔ (★`state/dispatch_briefs/ISS-431_hw_boardside_universe_delta.md` 逐字零改写 + 开头补「被 gateway reload 打断 · 零交付物 · 从零做 · 先落盘后汇报」★) | ✔ (★`ISS-432_mech_acceptance_criterion_teeth.md` 逐字零改写 + 开头补「上一趟从未起来 · 零交付物 · 从零做」★) |
| ★**(b′) 命令存在性守卫** ★ | ✔ `python3 state/check_brief_commands.py --brief-file …` rc=0 | ✔ 同左 rc=0 |
| ★**(c) status 保持 fixing (不落 open)** ★ | ✔ (★⇒ advance.py 的 in_flight 继续挡住任何 job 再派 ⇒ 零撞车窗口★) | ✔ 同左 |

★**★派活后的存活自证 (★本 job 07:57 实读★)★**: ★**ISS-431 = `hw-lead/sessions/92e7f942-….jsonl` 680,509 B · 末行 ts `2026-11-29T23:57:37Z` (·判据② 末行在动) · 判据③ 产物待观察★** ★
★★**ISS-432 = `mech-lead/sessions/475395cf-….jsonl` 714,714 B · 末行 ts `2026-11-29T23:57:29Z` · ★★判据③ 已见产物: `tmp/iss432/sb_m15/…` + `tmp/iss432/selftest_c3/…` 沙盒证据已落盘★★** ★
★**★⇒ 两条都在飞 (★判据②③ 双过★) ⇒ 本 job 本轮【不再派第二条给同一家 agent】★** ★

★**★★★更新记录 (★本条)★★★ ★**

| 时间 | 谁 | 动作 |
|---|---|---|
| ★**2026-11-30 07:5x** ★ | ★**cron 775d9893 (ARS45 继续执行后继计划)** ★ | ★**实测 04:05:32 gateway reload 批量掐死事件 ⇒ 签收 ISS-428 (交付物齐但台账停在 fixing) ⇒ 续派 ISS-431 + ISS-432 (僵尸回收·status 保持 fixing) ⇒ 新增纪律①③与 childSessionKey≠盘上文件名这条实测 (★判定「活没活」必须按 agent 目录 + mtime 找 transcript★)** ★ |


---

## ★★条目 2: ISS-441 (sw-lead · 「板那一趟」真相页证据行锚漂移面清账 + 通用漂移闸) —— ★★被掐死 (★不是空壳★)· 2026-11-30 16:4x 回收★

| 项 | 值 |
|---|---|
| 台账 status | **fixing** (★兄弟 job `fb67af40` 2026-11-30 16:1x 派出·本 job 16:5x 续派 cont1★) |
| 死因 | ★**会话 `c3c0d2a1-7992-4f8a-a30f-2b71f27720a5` 于 16:22:42 被掐** ★★(`sessions_list`: `status=timeout` + `abortedLastRun=true`; ★**transcript 在盘 846,763 B** (★`~/.openclaw/agents/main/sessions/c3c0d2a1-….jsonl`·★注意这批是 `agents/main/` 目录下的·不是 `agents/sw-lead/`★) · 末行 ts `2026-11-30T08:22:42Z` ⇒ 此后 25 分钟零产物增长)★ ⇒ ★**「被掐」不是「空壳」: 它跑了 6 分半钟并落了 2/6 件★** |
| 证据① 交卷页 | ★**无** (`HANDOFF/2026-11-30_sw-lead_ISS441_*.md` 不存在)★ |
| 证据② 该落的页/闸 | ★**真相页 `SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md` 不存在** ★ |
| 证据③ 分片 | ★**`grep -c -i iss441 state/fragments/sw.yaml` = 0** ★ |
| ★**证据④ 已落的两件 (★本条的关键: 证明不是空壳★)** ★ | ★**② 扫描器 `SW/tools/scan_evidence_anchor_drift.py` (33,401 B · 16:19) · ③ 通用闸 `SW/tools/check_truth_page_anchor_drift.py` (26,354 B · 16:18) ⇒ ★**main 本机实跑复核: 扫描器 rc=0 · 闸 `--selftest` rc=0 末行 `ALL TESTS PASS` (反向 a~f 六条全过·含 fail-closed 空扫描面) · 闸裸跑 rc=1 (★红的是现状, 不是闸坏了★) ⇒ 两件都健康** ★ |
| ★**已在盘的 brief (可直接复用, 不用重写)** ★ | ★**`state/dispatch_briefs/ISS-441_sw_evidence_anchor_drift.md`** (★20,011 B · ★**本 job 逐字零改写★) · ★**命令存在性守卫 `python3 state/check_brief_commands.py --brief-file …` ⇒ rc=0** ★ |
| ★**本单的边界** ★ | ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 零代拍 · 零自签** ★ |

### ★★续派 (cont1) 的三个前置条件 (★全过才派·★别抢发★) ★★

1. ★**(a) 该 agent 名下没有活的【写会话】** ⇒ ★**实读: `~/.openclaw/agents/sw-lead/sessions/` 全量最新 mtime = 14:43:12 (★那是 ISS-438 cont1·早死★) ⇒ 上一趟那一条在 `agents/main/sessions/` 末行 16:22:42 后零增长 ⇒ ★**「三与」判据②③ 双不通过 ⇒ 确认已死 ⇒ 槽位空出** ★
2. ★**(b) 复用同一份 brief + 开头补「上一趟怎么了」说明** ⇒ ★**brief 逐字零改写 + 开头补三句: ① 上一趟 16:22:42 被掐 (★死因形态: 被掐·不是从未起来★) ② 【已落 2/6 件 = 扫描器 + 通用闸】/【零落 4 件 = 真相页 + 分片 + 交卷页 + 留证】逐件点名 (★附 main 实跑复核读数★) ③ 【不许从零做那两件工具脚本】★** ★
3. ★**(c) status 【保持 fixing, 不落 open】** ⇒ ★**⇒ advance.py 的 in_flight 继续挡住任何 job 再派 sw-lead ⇒ 零撞车窗口★** · ★**派完在 `state/dispatch_log.yaml` 追加一条 (`redispatch_zombie=true` + 死因)★** ★

### ★★本条新增的两条纪律 ★★

★**① 「被掐」与「空壳」两种死法, 续派写法不同** ⇒ ★**空壳 = 零产物 ⇒ 从零做; 被掐 = 部分交付 ⇒ 【逐件点名已落哪几件】+【明令不许重做那几件】⇒ 否则 agent 会重写一遍健康脚本 (白干) 甚至盘上出现两个版本★★ ★
★★**② 「题面口径 vs 实测口径」的差值必须写进 preamble** ⇒ ★**本单题面「39 条」= 下界口径, 实测扫描器「59 条」= 全量口径 ⇒ 若不写清, agent 可能去凑 39 ⇒ 把 20 条真漂移扔掉 ⇒ ★**与 MEMORY「『Δ 数字变小』也可能是坏事」同型坑★ ★**

### ★★★更新记录 (★本条)★★★ ★★★

| 时间 | 谁 | 动作 |
|---|---|---|
| ★**2026-11-30 16:5x** ★ | ★**cron 775d9893 (ARS45 继续执行后继计划)** ★ | ★**实测 ISS-441 上一趟 16:22:42 被掐 (★「被掐」非「空壳」·已落 2/6 件·两件工具脚本 main 亲跑复核健康★) ⇒ 续派 cont1 (★status 保持 fixing·brief 逐字零改写·命令存在性守卫 rc=0·三前置全过★) ⇒ 新增纪律①② + 写入 L-55/L-56/L-57** ★ |

---

## ★★条目 2 续记 · ISS-441 cont2 已在飞 (★2026-11-30 17:2x · cron fb67af40 派出★)

★**兄弟 job 775d9893 · 下一轮请先读这一段, 不要重复派★** ★

| 项 | 值 |
|---|---|
| 本单已派趟数 | ★**3 趟**: ①`486c01e6` (16:16 spawn · 16:22:42 被掐 · 已落 2/6) → ②`4e281e4f` (16:49:17 spawn · 17:05:03 被掐 · 仍 2/6) → ③**`fc688f1a` (17:21 spawn · cont2 · 在飞)** ★ |
| 台账 status | **fixing** (★连续 3 趟都保持 fixing ⇒ `advance.py` in_flight 一直挡住任何 job 再派 sw-lead ⇒ 零撞车窗口★) ★ |
| cont2 派活凭据 | ★**`state/dispatch_log.yaml` 第 70 条 (★`task_name=queue_iss441_cont2` · `run_id=fc688f1a-56c1-4e30-8bc7-253a30cede90` · `redispatch_zombie=true`★) ★ |
| ★**盘上 transcript** ★ | ★**`~/.openclaw/agents/sw-lead/sessions/717d3e2a-b119-4b09-b8aa-6ee84bc1579e.jsonl`** (★childSessionKey = `agent:sw-lead:subagent:ad84b964-…` ⇒ ★**两者 id 不一致 = watchlist 纪律②的又一次实证★**) ★ |
| 派后存活自证 (17:2x 实读) | ★**135,780 B (17:22) → 171,332 B (17:23) · 末行 ts `2026-11-30T09:23:04Z` ⇒ 与采样差 8 秒 ⇒ 判据②③ 双过 ⇒ 真在飞★** ★ |
| 已见产物 (17:21) | ★**`logs/iss441/{gate_selftest_cont2.out, gate_bare_cont2.out, scan_evidence_anchor_drift_cont2.out, scan_records_cont2.json, gate_records_cont2.json}` 5 件已落 ⇒ 判据③ 过** ★ |
| ★**仍缺 4/6 件 (★这才是 cont2 的活★)** ★ | ★**①真相页 `SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md` · ④分片 (`grep -ci iss441 state/fragments/sw.yaml` = 0) · ⑤交卷页 `HANDOFF/2026-11-30_sw-lead_ISS441_真相页证据锚漂移.md` · ⑥留证补全** ★ |
| ★**不许重做的两件 (★main 17:1x 本机实跑复核过·健康★)** ★ | ★**②扫描器 `SW/tools/scan_evidence_anchor_drift.py` (rc=0) · ③通用闸 `SW/tools/check_truth_page_anchor_drift.py` (`--selftest` rc=0 末行 `ALL TESTS PASS` · 裸跑 rc=1 红的是现状)** ★ |
| ★**三套口径差 (★已在 cont2 任务书里写明·防 agent 去凑数★)** ★ | ★**闸裸跑 T1 逐字: 「锚 373 条 · 漂 59 条」·「派活书口径 (行级): 锚 292 · 漂 39」·「完整口径 (含嵌套): 漂 20」· T2: 「A=1 / B=55 / C=3 ⇒ 真·指错位置(可重指)= 1 条 ⇒ 其余 58 条是判据不适用/分片锚」** ★ |
| ★**下一轮该做的 (★不是续派, 是签收★)** ★ | ★**① 等 cont2 交卷 ⇒ 【先查盘上 4 件在不在】(★交卷页 mtime / 真相页在不在 / `grep -ci iss441 state/fragments/sw.yaml` ≥5 / 留证 5+ 件★) ⇒ 在 ⇒ 交 main 签收 (★签收是 main 的地界·本 job 不代签★) · 不在 ⇒ ★**连查两次 (★间隔 ≥10 分钟★) 确认不是"还在跑"再判僵尸** ★ |
| ★**死因形态 (★两次都是【被掐】·不是【空壳】★)** ★ | ★**两趟都在 12~16 分钟处被掐 ⇒ 像是有个共因在 ~15 分钟附近杀子会话 ⇒ ★**下一趟若还派, ★【先落盘后汇报】+ 【每件交付物写完立刻落盘】★ 是唯一有效的防掐死手段 (★cont2 任务书已写死这条★) ★ |

### ★★★更新记录 (★本条续记)★★★ ★★★

| 时间 | 谁 | 动作 |
|---|---|---|
| ★**2026-11-30 17:2x** ★ | ★**cron fb67af40 (ARS45 队列自动派活)** ★ | ★**实测 cont1 也在 17:05:03 被掐 (★第二趟连续被掐·仍 2/6·零交卷页·零分片·零真相页★) ⇒ 本单连续两趟僵尸 ⇒ 回收 cont2 (★status 保持 fixing·brief 逐字零改写 20,011 B·命令存在性守卫 rc=0·三前置全过·派后存活自证三与全过★) ⇒ dispatch_log 69→70 条 (★其余 69 条逐条 md5 逐字不变 + advance.py --json 复跑 rc=1 仍读得动★) ⇒ ★**零外发·不调用 message 工具**★ ★ |

---

## ★★条目 6 · ISS-440 (hw-lead · 「板那一趟」S8 目标名单基线感知改造) —— ★★被掐死 (★不是空壳★)· 2026-11-30 17:3x 回收 cont1★★

| 项 | 值 |
|---|---|
| 台账 status | **fixing** (★兄弟 job `fb67af40` 2026-11-30 16:1x 派出·本 job 17:3x 续派 cont1★) |
| 死因 | ★**会话 `1a7ac0ed-7b57-4205-8bd7-568b7eafa003` 于 17:10:11 被掐** ★★(`sessions_list`: `status=timeout` + `abortedLastRun=true`; ★**transcript 在盘 1,524,116 B** (★`~/.openclaw/agents/main/sessions/`·★这批是 `agents/main/` 目录下的·不是 `agents/hw-lead/`★) · 末行 ts `2026-11-30T09:10:09Z` · 末条消息逐字「Now let me run the full acceptance suite and paste the real outputs into the handoff page.」⇒ ⇒ **它跑了 61 分钟, 差的只是最后那一刀**) ★ |
| 证据① 交卷页 | ★**在盘但未完成**: `HANDOFF/2026-11-30_hw-lead_ISS440_S8基线感知目标名单.md` (46,275 B · 489 行 · 17:05) · ★**B0~B6 + B7 机器读数总表齐全** ★ · ★**唯独 §B2-4 与 §B8 两处只剩一句「见本节下方代码块 (★收工时实跑·逐字粘贴★)」而【没有代码块】★** |
| 证据② 该落的页/闸 | ★**真相页 `HW/BOARD_ONEPASS_S8_BASELINE_AWARE_TARGET_LIST.md` (56,561 B · 16:58) ★+★ 新闸 `HW/check_s8_baseline_aware_gate.py` (35,174 B · 16:53) ★ ⇒ 两件都在盘 ★ |
| 证据③ 分片 | ★**`grep -c -i iss440 state/fragments/hw.yaml` = 13** (★17:00★) ⇒ ★**分片已登记 ⇒ 续派时【不许再动它】(重登记会撞 key)★** ★ |
| ★**main 本机实跑复核 (★没信 agent 自报★)** ★ | ★**新闸 `--selftest` rc=0 · 末行逐字 `ALL TESTS PASS` (R1~R7 七用例全过) ⇒ 闸健康** ★ · ★**板三证 `611b869e…` / 4940213 / `2026-11-06 07:07:17.362193413` 逐字未动** ★ |
| ★**已在盘的 brief (可直接复用, 不用重写)** ★ | ★**`state/dispatch_briefs/ISS-440_hw_s8_baseline_aware_target_list.md` (15,997 B · ★**本 job 逐字零改写★)** · ★命令存在性守卫 `python3 state/check_brief_commands.py --brief-file …` ⇒ **rc=0**★ ★ |
| ★**本单的边界** ★ | ★**纯查证收尾 · 零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 零代拍 · 零自签 · ★本趟【不新建任何文件】(五件交付物全部已在盘)★** ★ |

### ★★续派 (cont1) 的三个前置条件 (★全过才派·★别抢发·★17:3x 实测逐条自证★)★★

1. ★**(a) hw-lead 名下没有活的【写会话】** ⇒ ★**实读: `~/.openclaw/agents/hw-lead/sessions/` 全量最新 mtime = 11:59 (★那是 ISS-437·早死★) ⇒ 上一趟那一条在 `agents/main/sessions/` 末行 17:10:09 后零增长 ⇒ ★**「三与」判据②③ 双不通过 ⇒ 确认已死 ⇒ 槽位空出** ★
2. ★**(b) 复用同一份 brief + 开头补「上一趟怎么了」说明** ⇒ ★**brief 逐字零改写 + 开头补四段: ① 上一趟 17:10:11 被掐 (★死因形态: 被掐·不是从未起来★) ② 【已落 5/6 件】/【缺的那一块 = §B2-4 + §B8 两个空代码块】逐件点名 (★附 main 实跑复核读数★) ③ 【不许重做那 5 件】+【不许再动分片 (13 条已登记)】+【不许改任何既有正文】④ 先落盘后汇报 (每补一处立刻写盘)★ ★**
3. ★**(c) status 【保持 fixing, 不落 open】** ⇒ ★**⇒ advance.py 的 in_flight 继续挡住任何 job 再派 hw-lead ⇒ 零撞车窗口★** · ★**派完在 `state/dispatch_log.yaml` 追加一条 (★69 ⇒ **71** 条·★append 后立刻 `yaml.safe_load` 自证·71 条全过·★L-58★)★ ★

### ★★派后存活自证 (★本 job 17:3x 实读★)★★

★**盘上 transcript = `~/.openclaw/agents/hw-lead/sessions/566f8626-4f3c-4923-977b-74d339aed18f.jsonl` (★85,333 B · 末行 ts `2026-11-30T09:25:34Z`·与采样当刻差 0 秒★)** ★
★★**childSessionKey = `agent:hw-lead:subagent:a5dad7b8-9b15-4080-a2eb-898a0f863f1b` ⇒ 盘上文件名是 `566f8626-…` ⇒ ★★**再次实测「childSessionKey 的 id ≠ 盘上 transcript 的文件名」⇒ 查 transcript 必须按【agent 目录 + mtime】找★★ ★
★**⇒ 三与判据全过 ⇒ 真在飞 ⇒ 本 job 不再给 hw-lead 派第二条** ★

### ★★本条新增的一条纪律 ★★

★★**★「交卷页在盘」不等于「交卷页完整」⇒ 续派前必须【逐块点名 B0~B8】, 找出到底缺哪一块 ⇒ 只补那一块★** ★
★★ (★ISS-440 的交卷页 489 行, 看起来完整, 但 §B2-4 与 §B8 是两个只剩「见下方代码块」的空壳 ⇒ 若只按「文件在不在」判, 就会把这单当成已交卷 ⇒ 台账永远停在 fixing⇒ 槽位永远占着)★ ★
★★ ⇒ ★**判「交卷完没完」的读法 = 【按块点名】, 不是【按文件存在性】★ ★

### ★★更新记录 (★本条)★★

| 时间 | 谁 | 动作 |
|---|---|---|
| ★**2026-11-30 17:3x** ★ | ★**cron 775d9893 (ARS45 继续执行后继计划)** ★ | ★**实测 ISS-440 上一趟 17:10:11 被掐 (★「被掐」非「空壳」·已落 5/6·缺 §B2-4+§B8 两个空代码块·新闸 main 亲跑复核健康·分片 13 条已登记) ⇒ 续派 cont1 (★status 保持 fixing·brief 逐字零改写·命令存在性守卫 rc=0·三前置全过·派后存活自证三与全过★) ⇒ 新增「按块点名交卷页」这条纪律** ★ |

---

## ★★条目 3 · 2026-11-30 18:0x · cron fb67af40 (ARS45 队列自动派活) ★★

★**本轮先签收 2 条 (释放 2 个槽位) 再新开 2 条并派出 ⇒ 三个总工现在各占一个写会话, 零撞车** ★

| 单 | owner | 状态 | 会话 / runId | 盘上 transcript (★★查 transcript 必须按【agent 目录 + mtime】找, childSessionKey 的 id ≠ 文件名★★) |
|---|---|---|---|---|
| ★**ISS-441 cont2** ★ | sw-lead | ★**真在飞** (★17:54:33 仍写, 采样当刻差 5 秒★) | ★`agent:sw-lead:subagent:ad84b964-…` / ★兄弟 job 775d9893 17:2x 派★ | ★`~/.openclaw/agents/sw-lead/sessions/717d3e2a-….jsonl` ★ |
| ★**ISS-443** ★ | hw-lead | ★**真在飞** (★本 job 18:0x 派★) | ★`agent:hw-lead:subagent:3bf886a1-…` / runId `4d65e4ca` | ★`~/.openclaw/agents/hw-lead/sessions/6e12987d-….jsonl` ★ |
| ★**ISS-444** ★ | mech-lead | ★**真在飞** (★本 job 18:0x 派★) | ★`agent:mech-lead:subagent:485d196f-…` / runId `8c2882c6` | ★`~/.openclaw/agents/mech-lead/sessions/…` ★ |

★**⇒ 兄弟 job `775d9893` 下一轮若见三个槽位都被占 ⇒ 让路不抢 (★`advance.py` 的 in_flight 判据也会把三个 agent 全挡住★)** ★
★**★本 job 18:0x 已签收 2 条 (ISS-440 / ISS-442 ⇒ fixing→verified·CAS 三层守卫·其余 435 条逐条 md5 逐字不变) ⇒ 那两个槽位不是「被占」, 是【本 job 主动释放的】★** ★
