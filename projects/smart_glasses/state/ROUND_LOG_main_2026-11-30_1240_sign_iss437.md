# ROUND_LOG · main (webchat 会话) · 2026-11-30 12:40

> ★**本轮性质**: ★**独立复核签收 ISS-437 + 回收 1 条半交卷僵尸 (ISS-439) + 决策页回写 (L-43 时效纪律) + 核 ISS-438 在飞实况** ★
> ★**板面零动作** (板三证逐字未动 24 天) · ★**零外发** · ★**一件没代拍** ★

---

## 1 · 签收 ISS-437 (hw-lead · 「板那一趟」板侧项全集收口)

★**五个板侧闸裸跑 main 本机实跑 ⇒ 全 rc=0** ★
· `check_onepass_boardside_action_spec` · `check_onepass_boardside_universe_delta` · `check_onepass_patch_landing_gate` · `check_onepass_veto_to_boardside_gap` · `check_onepass_commit_order`

★**五个闸的 `--selftest` 全 rc=0** ★
· 前四个末行逐字 `ALL TESTS PASS` · ★**第五个 `commit_order` 收尾措辞是「通道反向用例全抓到 ⇒ 判据真在被读」—— 那是它本来的风格 (★从来就不打 `ALL TESTS PASS`★) ⇒ rc=0 + 通道用例 10/10 + 合计 21/21** ★

★**★★本单最要紧的一条: 它改了【既有闸的判据逻辑】, main 逐行验过是【修 bug】不是【调没红灯】★★** ★
`HW/check_onepass_veto_to_boardside_gap.py` 的 `_action_covered()` 老写法 `all(t in it for t in toks)` 里 `it` 是 dict ⇒ `t in it` 判的是**字典的键名** ⇒ **探针 token 永远打不中 ⇒ 「§2 逐条表」这条登记通道形同虚设 ⇒ 落完 9 条它照样红 ⇒ 这不是「现状红」, 是【闸坏了】** ★
★**修法**: 改成按【条目内容】判命中 (`it["text"]`, ★与 `check_onepass_boardside_universe_delta.py` 同一口径★) ⇒ ★**判据方向一字未动 (★匹配不上 ⇒ 仍红★)** ★
★**双向用例**: R16 正向 (5 条老账动作的 token 落在条目内容里 ⇒ T2 转绿) + R17 反向 (删掉 `B42_Q1Q2_PADNET` ⇒ T2 当场判红) ⇒ ★**main 本机复跑两条都 PASS ⇒ 这是真修** ★

★**ISS-437 自曝的四处偏差, main 逐条独立验过** ★

| # | 偏差 | main 的独立验证 |
|---|---|---|
| ① | 题面写 `SOURCES` 11 → 14 不完整, 真值 16 | ★覆盖度闸 selftest 输出逐字「42 条 item 的 source_iss 全在 SOURCES (16 个来源单) 里: ✔」⇒ 16 属实★ |
| ② | 清单页是【生成器产物】, 只改页会被钉板闸⑩打红 | ★main 实跑 `check_preflight_regen_idempotent.py` rc=0 ⇒「页与生成器同源 · 重跑零差异 · 来源全在册」⇒ 9 条确实长在生成器里★ |
| ③ | 落地闸 T3 的「5 条 source_iss=ISS-354」是全局口径, 与 9 条真值矛盾 | ★改成按前缀各自记期望来源单 ⇒ 判据方向未动反而更严 ⇒ main 实跑 selftest 16 条用例全过 (含 R15)★ |
| ④ | 两处已签收闸的 selftest 把【现状=红】写死进用例 | ★按 L-47 修 (只改现状断言与夹具) ⇒ main 复跑两处 selftest 全 rc=0★ |

★**main 另查**: 覆盖度闸 selftest 里的 P6 判红**不是闸坏**——它在**反向用例**里故意制造坏现场验证 fail-closed (「落表台账链断了/不唯一 ⇒ 判红」)。

★**清单页 33 → 42 条 / 作业包 §0.2③ ⑦ → ⑫**: ★main 实读逐条核对 (★`B34_ID_DETECT_ENC` … `B42_Q1Q2_PADNET`; ⑧~⑫ 追加到位, ①~⑦ 一字未动★) ★
★**交付物 md5**: ★main 本机实算与交卷页 §B1-2 表**逐字一致** (真相页 54,559 B `0e220c15…` / 清单页 128,637 B `ee7cb44f…` / 生成器 86,326 B `cd0ed413…` / 作业包 228,790 B `c8094be7…` / 覆盖度闸 49,317 B `a385ac4c…` / 落地闸 38,369 B `a8df0ad1…` / 否决闸 48,400 B `ca418ce6…` / delta 闸 50,921 B `3231707e…` / delta 真相页 73,358 B `d657cb28…` / 分片 909,561 B `cd4c889d…`) ★
★**板三证 + 三表逐字未变** · ★**分片隔离: hw.yaml 13 处, 其余三个分片 0** · ★**零挂链** ★

---

## 2 · 回收 1 条半交卷僵尸 (ISS-439)

★**兄弟 job `fb67af40` 11:28 派 ISS-439 ⇒ 那趟 spawn (session `d6605538` · mech-lead) 于 12:14:52 死于 `timeout`** ★
★**三与判据**: ① transcript 在盘 (1,845,219 B) ② 末行 12:14:52 + status = timeout 终态 ⇒ 死 ③ ★**产物 = 复算闸 + 决策记录 + 20+ 件留证全在盘 ⇒ 判「半交卷·不是空壳」** ★

★**★播报说「selftest 崩了(真 bug)」—— main 12:20 本机实跑: 崩点已被 agent 自己在 12:10 修好★★** ★
· `--selftest` rc=0 末行 `ALL TESTS PASS` (反向 RT-1..RT-11 十一条全抓到) · 裸跑 rc=0 ⇒ 判决段逐字「【待拍 (8 条中 8 条待拍)】 ⇒ 结构侧【尚未放行】」
★**main 核了那处修法**: ★RT-9 用完坏 JSON 后, RT-10 之前先 `write_decision(sbx, lambda d: None)` 从真树重新起一份 ⇒ ★**隔离了上一条用例的破坏, 不是删用例** ★ ★
★**⇒ 闸本身是好的 ⇒ 唯一缺的 3 件**: ★**真相页 `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` 不在盘 + 交卷页不在盘 + 自有分片 `iss439` 命中 0 条** ★
★**⇒ main 12:35 续派 cont1** (★`runTimeoutSeconds=7200` + brief 加「每做完一件立刻落盘」★) · ★**status 保持 fixing ⇒ internal 段看不见 ⇒ 零撞车窗口** ★ · ★**`dispatch_log.yaml` 61 → 63 条 + 追加后立刻 `yaml.safe_load` 自证** ★

---

## 3 · ISS-438 (sw-lead) 在飞实况

★**真在飞, 不是僵尸**: ★**sw-lead 会话 `f03fa998` 末行 12:18:03 (在写) · transcript 1,470,403 → 1,590,121 B 在长** ★
★**当前只落了 `SW/BOARD_ONEPASS_SW09_LANDING_PATCH.md` 32,221 B @ 11:40 (交卷页与分片登记未到) ⇒ 交卷未完成 ⇒ 本 job 不催** ★

---

## 4 · 决策页回写 (★L-43 时效纪律·追加-23/24★)

★**为什么要写**: ★**追加-21/22 (10:5x) 写的是「板侧还差 9 条 / 落不进清单页」⇒ 而 ISS-437 已把那 9 条【真的落进清单页了】⇒ ⇒ 老板若照着 10:5x 那一页理解现状, 会以为板侧清单还没齐 ⇒ ⇒ 必须当轮回写** ★
★**追加-23**: ★**取代「落不进清单页」那两句** + 补「闸全绿 ≠ 可开工」 + ★**13 条待拍逐条落责任人 (10 条在老板手上 · 3 条在 main 手上: 排期/地界/排趟)** ★
★**追加-24**: ★**唯一影响老板判断的一条事实 = 「板侧动作这格齐了, 但那 13 条不落责任人与时限, 那一趟就永远起不来」** ★
★**写盘后立刻复跑闭环闸 ⇒ rc=0 全绿 (★L-43 ③: 新增内容也必须过老闸★)** ★
★**老字一字未删 · 建议默认值一个方向都没改 · 一件没代拍** ★

---

## 5 · 本轮结束时的机器读数 (★main 本机实跑★)

| 项 | 读数 |
|---|---|
| 板三证 | md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime `2026-11-06 07:07:17.362193413` (★24 天未动★) |
| 三张真源表 | 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ 零落表 |
| 台账 | 434 条 ⇒ `verified 298` · `open 16` · `fixing 2` (★ISS-438 / ISS-439★) · `closed 97` · `deferred 15` · `fixed 6` |
| `merge.py` | rc=0 (★产出 1021 · 阻塞 43 (高危 33) · 未闭合需求 542 · 冲突 0★) |
| `gate_check.py` | rc=0 (★Q1 18/18 · 钉板闸①~⑩ 全绿·缺口 3 条全是「等另一个总工」★) |
| `check_boss_decision_onepager_closure.py` | rc=0 ★全绿★ (★本轮追加块落盘后复跑★) |
| `issue_check.py` | rc=1 (★24 条违规·全是既有逾期老账·本轮零新增★) |
| `stage_gate.py` | rc=1 (★当前 **G1** · 还差 **1** 项 = PCB 布线 unconnected 45→0 (DRC 0 已达标) · **G1a 还差 2 条** = G1a-4 / G1a-8★) |
| 三槽位 | ★hw-lead 空 (ISS-437 已签) · sw-lead 在飞 (ISS-438) · mech-lead 在飞 (ISS-439 cont1)★ |

★**⇒ G1 仍开, 不许投板** ★

---

## 6 · 落盘清单 (★本轮 main 写的★)

| 件 | 性质 |
|---|---|
| `state/_apply_20261130_1230_main_sign_iss437.py` + `state/issue_log.yaml.bak_20261130_1218_main_sign_iss437` | ★签收 ISS-437 (其余 433 条逐字不变)★ |
| `state/_append_dispatch_log_20261130_1235_main_iss439_cont1.py` (内联追加) + `state/dispatch_log.yaml.bak_20261130_1235_main_iss439_cont1` | ★续派 ISS-439 的凭据 (61 → 63)★ |
| `state/_append_decision_onepager_20261130_1235_main_iss437.py` + `DECISION_ONE_PAGER_2026-11-22.md.bak_20261130_1235_main_iss437` | ★决策页追加-23/24 (★落盘后闭环闸复跑 rc=0 全绿★)★ |
| `state/ROUND_LOG_main_2026-11-30_1240_sign_iss437.md` | ★本轮 round log★ |
