# ROUND_LOG · main (webchat 会话) · 2026-11-30 11:15

> ★**本轮性质**: ★**独立复核签收 4 单 (ISS-434 / ISS-436 + 前轮 ISS-435) + 回收 1 条僵尸 fixing + 修 1 道被新产物打红的已签收闸 + 回滚 1 次自己造成的已签收件覆盖** ★
> ★**板面零动作** (板三证逐字未动 24 天) · ★**零外发** · ★**一件没代拍** ★

---

## 1 · 本轮签收 (4 单 · 全部 main 本机实跑复核)

| 单 | agent | 交卷 | 签收 | 状态 |
|---|---|---|---|---|
| ISS-434 | sw-lead | 10:36 | ★**11:10 main**★ | `verified` · verify_by=main |
| ISS-435 | hw-lead | 09:59 | ★**10:35 main**★ | `verified` · verify_by=main |
| ISS-436 | mech-lead | ★**10:5x 补交**★ | ★**11:10 main**★ | `verified` · verify_by=main |
| (ISS-428 / 431 / 432 / 433) | — | — | ★**兄弟 job 775d9893 / fb67af40 签的·本轮 main 全部独立复跑复核·均成立**★ | `verified` |

★**签收依据摘要 (★全部本机实跑·零抄 agent 报告·详签收 note 在 issue_log 里★)** ★

- ★**ISS-434**: ★**新闸 `--selftest` rc=0 末行 `ALL TESTS PASS` (反向 a~j 十条)** · 裸跑 rc=1 (T1/T2 现状红 = 权威表还没加戳) · ★**main 自己 diff 出的数**: ★**① 用 ISS-428 签收时的基线副本 (`f8452c87…`) 逐行 diff 现生成器 ⇒ 改动 12 行 (6 加 6 删) ⇒ 逐字只有 3 处 ⇒ 既有判据逻辑 0 处改动** · ★**② main 自己 diff 改前/改后两份 JSON ⇒ 「45 行既有字段差异 = 0 处」⇒ 新增字段仅 `geometry_version` ⇒ 桶分布逐字 17/24/4 不变 ⇒ `c4_disposition` 前后都 45/45 全空** ★
- ★**ISS-435**: ★**新闸 `--selftest` rc=0 末行 `ALL TESTS PASS` (反向 17/17)** · 裸跑 rc=1 (T2 = 9 条 `source_iss` 不在覆盖度闸 `SOURCES` ⇒ 现状红) · 真相页机器块 `actions` = 9 条 × 16 字段 · 交付物 md5 与交卷页逐字一致 · 分片 12 处 + 跨域污染 0 ★
- ★**ISS-436**: ★**半交卷僵尸的补交** · 新闸 `--selftest` rc=0 末行 `ALL TESTS PASS` (反向 8/8) · 裸跑 rc=1 (T1/T2/T3 现状红) · ★**真相页 + 新闸 md5 与上一趟盘上的逐字一致 ⇒ 证明没重做** · `logs/iss436/` 落 14 件留证 · 分片 artifacts 4 + interface_claims 5 + needs_from 8 + open_questions 1 ★

---

## 2 · 回收 1 条僵尸 fixing (ISS-436)

★**兄弟 job `fb67af40` 10:0x 派出 ISS-436 ⇒ 那趟 spawn (session `b517ac10` · mech-lead) 于 09:54:47 死于 `timeout`** ★
★**⇒ 三与判据实测**: ① transcript 在盘 (635,100 B) ② 末行 09:54:47 静默 40 分钟 ⇒ 死 ③ ★**产物 = 真相页 + 新闸 + 分片 5 处全在盘 ⇒ 判「半交卷·不是空壳」** ★

★**★为什么 main 直接续派 (★不是抢兄弟 job 的地界·★)★**: ★**兄弟 job `fb67af40` 的 payload 全文 0 次「签收」/ 0 次「verified」/ 0 次「issue_log」⇒ 它下一趟只做「看队列 → 派 open 单」⇒ 看不见这条 fixing 单 ⇒ 而 `state/advance.py` 的 internal 段只列 status=open ⇒ fixing 单对它不可见 ⇒ ⇒ 若不收, ISS-436 永远卡 fixing 且交卷页永远补不上** ★
★**⇒ main 10:35 续派 cont1** (★`runTimeoutSeconds=7200` 防重蹈 30 分钟被掐 + brief 加「每做完一件立刻落盘」★) ★
★**⇒ status 保持 fixing (★不落 open★) ⇒ internal 段看不见 ⇒ 零撞车窗口** ★
★**⇒ `state/dispatch_log.yaml` 追加 1 条 (58 → 59) + 追加后立刻 `yaml.safe_load` 自证可解析 (★L-41★)** ★
★**⇒ 11:0x cont1 交卷 (★交卷页 53,376 B `b6e5f0ba…` + `logs/iss436/` 14 件留证 + 分片 18 处★) ⇒ main 11:10 签收** ★

---

## 3 · 修 1 道被新产物打红的已签收闸 (★真问题·不是现状红★)

★**`SW/tools/check_sw_unc45_unjudgeable_closure.py` 在 ISS-428 签收时 (07:5x) 是 rc=0 全绿 ⇒ 08:36 之后变成 rc=1** ★
★**⇒ T1/T2/T3/T4/T6 全绿, 只有 T5 红** ★
★**根因 (★main 逐文件实扫★)**: ★**ISS-433 (sw-lead) 08:36 交卷的真相页 `SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md` 逐条讨论 `LED_G` (7 处) / `ID_DETECT_0` (1 处) / `ID_DETECT_1` (2 处) ⇒ 它是【分析产物】不是【固件引用】⇒ 但它不在扫描排除集里 ⇒ ⇒ T5 假红** ★
★**⇒ 与 2026-11-30 01:5x 那次是【同一个坑】(★`.bak_` 备份副本被当成固件引用★) ⇒ 同一个修法** ★
★**修法 (★在【产生点】修·判据逻辑一字未动★)**: ★**只往 `SELF_PRODUCED` 加 4 件 (ISS-433/434 的真相页 + 新闸) + 注释** ★
★**修后自证**: ★**裸跑 rc=0 + `--selftest` rc=0 末行 `ALL TESTS PASS` + 板三证/三表未变 + ★★反向证据 (沙盒少登记 1 件 ⇒ T5 必红)★★** ★

---

## 4 · 回滚 1 次我自己造成的已签收件覆盖 (★自曝★)

★**main 10:42 为复核 ISS-434 裸跑了 `python3 SW/tools/build_c4_bucket_table.py` (★无 `--out-dir`★) ⇒ ★该生成器默认就落在 `logs/iss428/` ⇒ 它把 ISS-428 已签收的机器产物覆盖了** ★
★**⇒ `c4_bucket_table_45.json` 81,766 B `e44a1db4…` ⇒ 85,861 B `bd14bb16…` ⇒ 【台账登记值与盘上不一致】** ★
★**⇒ 为什么不能「就认了」**: ★**① ISS-434 交卷页 §B2-4 逐字「落表 … 【由 main 拍】」⇒ 那次不是拍板, 是副作用** · ★**② 加几何戳 = 把「桶值算在哪一版几何上」写进权威表, 而甲/乙未拍 ⇒ 拍乙则 45 条全部作废 ⇒ 【提前固化未定的选择】** · ★**③ 已签收件的 md5 变更必须【有决策记录】⇒ 没有 ⇒ 必须回到签收时的字面值** ★
★**⇒ 11:00 已回滚**: ★**三个产物逐字回到 ISS-428 签收登记值 (回滚源 = ISS-434 自己留的 `tmp/iss434/rerun_baseline/` ⇒ 实算 md5 = `e44a1db4…` = 签收值) + 两道旧闸仍绿 + 板三证/三表未变** ★
★**⇒ 本轮明确不落表**: ★**给权威表加几何戳 = main 的拍板动作 ⇒ 等老板那一问 (甲/乙) ⇒ 新闸继续红在 T1/T2 = 现状红, 是【如实】的状态** ★

---

## 5 · 一处 agent 改对了 main 派活书的缺陷 (★采纳它的判法★)

★**ISS-436 的 mech-lead 把 needs_from 的 `waiting_on` 落成 `agent` 而不是派活书写的 `main` ⇒ ★main 实读 `state/merge.py` L310/L324 逐字核实了它的理由 (★`waiting_on != "agent"` 会被判成「等外部」⇒ 那 8 条会落进「等外部」桶·反过来让 main 看着像在等外部——而等的人正是 main 自己★) ⇒ ★派活书那一格是 main 写错的 ⇒ 采纳 agent 的判法** ★

---

## 6 · 本轮自己踩的三个坑 (★已全部落进 `state/LESSONS.md` L-47 / L-48 / L-49 / L-50★)

| 坑 | 铁律 |
|---|---|
| ★**新产物把【已签收的闸】打红** ★ | **L-47** ⇒ 假红修在【产生点】(登记排除集), 不许改判据逻辑去迁就新产物 |
| ★**复核一个生成器 ⇒ 那个生成器有【写盘副作用】** ★ | **L-48** ⇒ 复核前先读它的【默认落盘位】; 要跑就在沙盒副本上跑; 复核 = 独立重算, 不是重跑 agent 的命令 |
| ★**按 key 前缀搜分片 ⇒ 误判缺件** ★ | **L-49** ⇒ 缺件判断必须以【交卷页 §B4-1 自己声明的 key 表】逐条实读为准 |
| ★**已签收件被覆盖 ⇒ 先查「落表是不是待拍板动作」** ★ | **L-50** ⇒ 「桶值没变」不等于「可以认账」; 没决定就改了的 = 事故, 要回滚 |

---

## 7 · 落盘清单 (★本轮 main 写的★)

| 件 | 性质 |
|---|---|
| `state/_apply_20261130_1035_main_sign_iss435.py` + `state/issue_log.yaml.bak_20261130_1032_main_sign_iss435` | ★签收 ISS-435★ |
| `state/_append_dispatch_log_20261130_1035_main_iss436_cont1.py` + `state/dispatch_log.yaml.bak_20261130_1035_main_iss436_cont1` | ★续派 ISS-436 的凭据 (58 → 59)★ |
| `state/_apply_20261130_1045_main_fix_iss427_gate_t5_scope.py` + `SW/tools/check_sw_unc45_unjudgeable_closure.py.bak_20261130_1047_main_fix_iss427_t5_scope` | ★修 ISS-427 闸 T5 假红 (★只加排除集 4 件 + 注释·判据一字未动★)★ |
| `state/_apply_20261130_1055_main_rollback_iss428_table.json.py` + `logs/iss428/c4_bucket_table_45.json.bak_20261130_1055_main_rollback` | ★回滚我误覆盖的 ISS-428 产物★ |
| `state/_apply_20261130_1110_main_sign_iss434_436.py` + `state/issue_log.yaml.bak_20261130_1054_main_sign_iss434_436` | ★签收 ISS-434 + ISS-436 (★其余 429 条逐字不变★)★ |
| `state/_append_lessons_l47_l48_20261130_1115_main.py` + `state/LESSONS.md.bak_20261130_1115_main_l47_l48_l49` | ★L-47 / L-48 / L-49 / L-50★ |

---

## 8 · 本轮结束时的机器读数 (★main 本机实跑★)

| 项 | 读数 |
|---|---|
| 板三证 | md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime `2026-11-06 07:07:17.362193413` (★24 天未动★) |
| 三张真源表 | 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ 零落表 |
| `merge.py` | rc=0 (★产出 1019 · 阻塞 43 (高危 33) · 未闭合需求 539 · 冲突 0★) |
| `gate_check.py` | rc=0 (★Q1 18/18 · Q2 3/3 · Q7 10/10 绿·缺口 3 条全是「等另一个总工」★) |
| `check_boss_decision_onepager_closure.py` | rc=0 ★全绿★ |
| `issue_check.py` | rc=1 (★24 条违规·全是既有逾期老账·本轮零新增★) |
| `stage_gate.py` | rc=1 (★当前 **G1** · 还差 **1** 项 = PCB 布线 unconnected 45→0 (DRC 0 已达标) · **G1a 还差 2 条** = G1a-4 / G1a-8★) |
| `daily_check.py` | rc=3 (★三条老账: 问题闭环门 24 条 / `check_pcb_nets` rc=1 (板是旧网表的板) / `chain_gate` rc=1 (投板用的是旧 Gerber) ⇒ ★**后两条就是板那一趟本体·不许单擦**★★) |
| 三槽位 | ★hw-lead / sw-lead / mech-lead 本轮全部交卷并签收 ⇒ 三槽位空出 (★下一轮由兄弟 job 按 L-37 开新单★)★ |

★**⇒ G1 仍开, 不许投板** ★
