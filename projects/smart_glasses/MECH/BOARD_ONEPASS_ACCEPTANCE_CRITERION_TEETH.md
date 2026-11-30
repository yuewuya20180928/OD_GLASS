# MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md —— 「板那一趟」MECH 侧 25 件同批出清单的【验收判据有没有牙齿】审计

> ★**单号**: ISS-432 · ★**归属**: mech-lead (结构总工) · ★**日期**: 2026-11-30
> ★**本单性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 给 main 的补丁建议** ★
> ★**本单不做**: ★**零写板 · 零落表 · 零改既有脚本 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍任何一条 (★尤其不代拍板框三选一 `boss_u1_upper_axis_board_trip_physical_product`★)** ★
> ★**权威题面副本**: `state/dispatch_briefs/ISS-432_mech_acceptance_criterion_teeth.md` · ★**工作目录**: `/home/yuewuya/.openclaw/workspace/projects/smart_glasses` ★

---

## ★0 · 一句话结论 + 「哪几条验收判据没有牙齿」的清单 ★

### ★0-1 · 一句话结论 ★

★**「板那一趟」MECH 侧 25 件清单里, 18 件带机器验收命令 —— 其中 4 件 (M-03 / M-04 / M-09 / M-15) 的验收判据是【恒真断言】(脚本默认路径只可能返回 0 ⇒ 期望值 `rc=0` 永远绿 ⇒ 这 4 件的验收【永远不会红】); 而 M-09 / M-15 这两件【现在就是红的】(stdout 印着 8 处 / 5 处 `❌ 判红`) ⇒ 【红看不见】; 另 1 件 (M-16) 的期望值已经过期 (清单写 `41/41`, 实跑 `52/52`); 另 8 件 (M-02 + §3-2 的 M-18~M-24) 清单里【根本没有「验收判据」这一列】⇒ 无机器可判。** ★★**⇒ 25 件里真正「有牙齿」的只有 12 件 (46%)。** ★

### ★0-2 · ★★「没有牙齿」的逐条清单 (★本单的核心交付★) ★

| 类 | 件号 | 产物名 (缩写) | 验收命令 | 为什么没牙齿 (源码实读) | ★**现在是不是红的** ★ | 证据级 |
|---|---|---|---|---|---|---|
| ★**A · 恒真断言 (rc 恒 0)** ★ | ★**M-03** ★ | 骨架截面重做 | `python3 MECH/skeleton_section_check.py` ⇒ 「30mm 口径下全部候选不超预算」 | ★**`main()` 默认路径只有 `return 0`** (L544 json 分支 / L635 正文分支) ⇒ 可达 rc 集合 = **{0}** ⇒ 期望值 `rc=0` 恒真 | ★**是 (但印成 ✅)** ★: stdout `all_candidates_over_budget: ★30mm 板宽下 4 个候选全部超 §2.4 B 的 +1~3g/对 预算 (最好 4.08g/对)` ⇒ **判据「全部候选不超预算」为假** | ★[实测] ★ |
| ★**A · 恒真断言 (rc 恒 0)** ★ | ★**M-04** ★ | 石墨片覆盖方案 | `python3 MECH/skeleton_section_check.py` ⇒ 「石墨 ≤ 2 g/对」 | ★**同上 (同一脚本同一 `main()`)** ★ | ★**是 (印成 ⚠️)** ★: stdout `graphite_in_W11: 石墨 1.08g/片 = 2.16g/对 vs W11 的 1.0-2.0g => ★超上限 +0.16g` ⇒ **判据「石墨 ≤ 2 g/对」为假** | ★[实测] ★ |
| ★**A · 恒真断言 (rc 恒 0)** ★ | ★**M-09** ★ | 开口几何真源 `BOARD_PORT_OPENING_S6_WORKPACKET.md` | `python3 MECH/board_port_opening_s6_check.py` ⇒ `rc=0` | ★**`main()` 默认路径只有 `return 0`** (L607 json 分支 / L618 正文分支) ⇒ 可达 rc 集合 = **{0}** ⇒ 期望值 `rc=0` 恒真 | ★**是 (印成 ❌)** ★: stdout `判定: ❌ 不能开 —— 盖板内腔/探针伸入深度链断 (4.10 < 4.50) + V/L 两条链判红` (8 处 `❌`) | ★[实测] ★ |
| ★**A · 恒真断言 (rc 恒 0)** ★ | ★**M-15** ★ | `jd_y0_feasibility.py` + `board_port_opening_s6_check.py` 的基准 | `python3 MECH/jd_y0_feasibility.py` ⇒ `rc=0` | ★**`main()` 默认路径只有 `return 0`** (L639 json 分支 / L647 正文分支) ⇒ 可达 rc 集合 = **{0}** ⇒ 期望值 `rc=0` 恒真 | ★**是 (印成 ❌)** ★: stdout `2.5 余量 -12.77mm (焊盘上沿 25.77 > 13.00) ⇒ 【判红】` (5 处 `❌`) | ★[实测] ★ |
| ★**B · 期望值过期 (有牙齿但期望值对不上现状)** ★ | ★**M-16** ★ | 打印包改版五件的几何 | `python3 MECH/print/verify_pack_revb.py` ⇒ `rc=0` · 「**41/41 逐项一致**」 | ★**脚本有牙齿** (`return 0 if good else 1` @ L769) ★**但清单写的期望值 `41/41` 已不是现值** —— 实跑是 **「合计: 52/52 点一致」** (fit_coupon 15/15 + temple_cage 18/18 + frame_typec 5/5 + frame_typec_tier3 14/14) ⇒ ★**照清单逐字对 41 反而会对不上** ★ | ★**不是红, 是【期望值漂了】** ★ | ★[实测] ★ |
| ★**C · 无机器验收判据 (清单没这一列)** ★ | ★**M-02** ★ | 板框几何真源 `BOARD_GEOM_30MM.md` §1/§3 | ★**无命令** (写的是条件句: 「若选 ② `F30A` ⇒ 本表零改动」/「若选 ① `B160x100` ⇒ 本表整表作废」) ★ | ★**没有可机判的验收断言** ⇒ 这是一件【靠 main 拍】的件, 但清单形态把它排在了「有验收判据」的那一列 ★ | — | ★[实测] ★ |
| ★**C · 无机器验收判据 (清单没这一列)** ★ | ★**M-18 / M-19 / M-20 / M-21 / M-22 / M-23 / M-24** ★ | §3-2 七件 (打印件实物 / 骨架实物 / 治具实物 / 实测回填 ×4) | ★**§3-2 的表头是「排期口径」, 压根没有「验收判据」列** ★ | ★**无机器可判** ★ (M-22 在「产物」列里写了数字期望「余量对拍 4/4 + MECH_ANCHORS 7/7 + 反向用例 8/8」, 但【没有指定跑哪条命令】 ⇒ 不可机判; 其余 6 件同理) | — | ★[实测] ★ |

### ★0-3 · ★★「有牙齿」的 12 件 (★对照用·不是本单增量★) ★★

★`M-01` · `M-05` · `M-05b` · `M-06` · `M-07` · `M-08` · `M-10` · `M-11` · `M-12` · `M-13` · `M-14` · `M-17` ★ ⇒ ★**12 + 4 (A) + 1 (B) + 8 (C) = 25** ★

### ★0-4 · ★★本单最重要的一个「更狠的一层」★ ★

★**M-09 与 M-15 这两条, 清单上写着的验收判据 (`rc=0`) 【在它们真的判红的时候也永远是绿的】⇒ 而它们【现在就是红的】⇒ 【红的部分结构性不可见】。** ★
★**⇒ 这不是「判据写错了」, 是「判据【问了一个永远不会摇头的问题】」。** ★

---

## ★1 · 题面基线复现 (★本单自己实跑一遍·零抄任何 agent 报告★) ★

### ★1-1 · 清单在哪 (本机实读) ★

| 项 | 本机实读结果 | 证据级 |
|---|---|---|
| 权威页 | `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` (73539 字节) | ★[实测] ★ |
| §3-1 标题行 | `### ★3-1 · 必须与板那一趟【同批】出 (★18 件★)` (第 231 行) | ★[实测] ★ |
| §3-2 标题行 | `### ★3-2 · 【可以】后置到装配验证批 (★7 件 · 只给排期口径与依赖, ★排进哪一批是 main 的地界★)` (第 254 行) | ★[实测] ★ |
| §3-1 行数 | **18 行** (M-01 / M-02 / M-03 / M-04 / M-05 / M-05b / M-06 / M-07 / M-08 / M-09 / M-10 / M-11 / M-12 / M-13 / M-14 / M-15 / M-16 / M-17) | ★[实测] ★ |
| §3-2 行数 | **7 行** (M-18 ~ M-24) | ★[实测] ★ |
| 合计 | **25 件** | ★[实测] ★ |
| §3-1 表头 | `\| # \| 产物名 \| 归属 \| 上游依赖 \| 顺序位 \| **验收判据 (命令 + 期望值)** \| 不出的后果 \|` | ★[实测] ★ |
| §3-2 表头 | `\| # \| 产物 \| 归属 \| 上游依赖 \| 排期口径 \| 不出的后果 \|` ★**⇒ 没有「验收判据」列** ★ | ★[实测] ★ |

### ★1-2 · ★★本单自己实跑的读数 (★12 个脚本逐条·rc 用 `> out 2>&1; echo $?` 捕获★) ★

★**复现命令模板 (★逐字·本单全部读数都由它产出★)**:
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 MECH/<script>.py > tmp/iss432/out/<name>.out 2>&1; echo "rc=$?"
```
★**★注意 (★本单踩过的坑★)**: ★**绝不许用 `cmd | tail -N` 后面那个 `$?`** —— 那是管道尾巴的 rc, 不是脚本的 rc。★

| # | 脚本 | ★**`main()` 的返回路径 (源码实读·含行号)** ★ | ★**默认路径可达 judge_rc 集合** ★ | ★**裸跑 rc** ★ | ★**stdout 判红计数** ★ |
|---|---|---|---|---|---|
| M-01 | `MECH/check_board_frame_freeze_gate.py` | L660 `return 0` (print-c7-source 分支) · L681/L684 `return 0 if all(r[1] for r in rep["results"]) else 2` | **{0, 2}** | ★**2** ★ | ❌×1 · 「判红」×4 · 末行 `★结论: 1 条判红 ⇒ C7` |
| — | `MECH/skeleton_section_check.py` (M-03/M-04 的验收命令) | L544 `return 0` (json 分支) · L635 `return 0` (正文分支) ★**只有这两处, 没有第三处** ★ | ★**{0}** ★ | ★**0** ★ | ❌×1 · ⚠️×3 |
| M-05 | `MECH/verify_budget.py` | L795 `return selftest()` · L802 `return 2` · L804 `return 0` | **{0, 2}** | **0** | ❌×13 · ⚠️×5 · 末行 `✅ 门禁绿: 全部数值对拍一致 + 充电耗散口径 = buck (非线性 0.8W)` |
| M-05b | 同上 (同一命令) | 同上 | **{0, 2}** | **0** | 同上 |
| M-06 | `MECH/check_onepass_mech_sync.py` | L1108 `return selftest(root)` · L1119 `return 0 if ok else 1` | **{0, 1}** | **0** | 0 · 末行 `【绿】M1~M5 全过` |
| M-07 | `MECH/check_onepass_struct_crosscheck.py` | L1480 `return selftest(PROJ)` · L1489 `return 0 if not errs else 1` | **{0, 1}** | **0** | 0 · 末行 `【绿】N1~N6 全过` |
| M-08 | 同上 (同一命令) | 同上 | **{0, 1}** | **0** | 0 |
| M-09 | `MECH/board_port_opening_s6_check.py` | L604 `return selftest()` · L607 `return 0` (json 分支) · ★**L618 `return 0` (正文分支)** ★ | ★**{0}** ★ | ★**0** ★ | ★**❌×8** ★ · 「判红」×4 · 「不能开」×2 |
| M-10 | `MECH/check_board_frame_coords.py` | L1748 `return selftest(root)` · L1756 `return 0` (json 分支) · L1771 `return 0 if all(res[k]["ok"] for k in ("C1","C2","C3","C4")) else 2` | **{0, 2}** | **0** | 0 · 末行 `【结论】✅ 四项全过` |
| M-11 | `MECH/service_port_check.py` | L525 `return selftest()` · L527 `return 0 if not fails else 1` | **{0, 1}** | **0** | 0 · 末行 `【结论】57/57 项一致 \| FAIL 0 项` |
| M-12 | `MECH/check_onepass_struct_crosscheck.py` (同一命令) | 同 M-07 | **{0, 1}** | **0** | 0 |
| M-13 | `MECH/check_onepass_mech_sync.py` (同一命令) | 同 M-06 | **{0, 1}** | **0** | 0 |
| M-14 | `MECH/check_mech_verdict_freshness.py` | L434 `return selftest(PROJ)` · L462 `return 0 if res["ok"] else 1` | **{0, 1}** | **0** | 0 · 末行 `⇒ 全绿 (F1~F6) rc=0` |
| M-15 | `MECH/jd_y0_feasibility.py` | L634 `return selftest()` · L639 `return 0` (json 分支) · ★**L647 `return 0` (正文分支)** ★ | ★**{0}** ★ | ★**0** ★ | ★**❌×5** ★ · 「判红」×11 |
| M-16 | `MECH/print/verify_pack_revb.py` | L769 `return 0 if good else 1` | **{0, 1}** | **0** | 0 · ★**但实测行是「合计: 52/52 点一致」, 清单写的是「41/41」** ★ |
| M-17 | `MECH/pinset2_mech_check.py` | L912 `return self_test()` · L984 `return 1 if fail else 0` | **{0, 1}** | **0** | 「FAIL」×1 (即 `FAIL 0`) · ⚠️×1 · 末行 `复算项 38 \| FAIL 0 \| WARN 1` |

### ★1-3 · ★★「判红是不是真的」 vs 「判红是现状已知且已被 main 裁过」 —— ★两类必须分开★ ★

★**任务书 §4-2 明令**: ★**「红」不等于「有缺陷」** ⇒ ★**本单把 stdout 里的判红分成两类, 不许混★ ★

| 类 | 定义 | 本单命中 | 处置 |
|---|---|---|---|
| ★**① 类 · 判据真判红, 只是 rc 没带出来 (⇒ 该补传播)** ★ | 脚本自己在 stdout 里说「判定: ❌ / 判红 / 不能开」 ⇒ 它认为判据不成立 | ★**M-09** (8 处 ❌, 含 `判定: ❌ 不能开`) · ★**M-15** (13 行红, 含 `【判红】: 2.5 余量 -12.77mm`) · ★**M-03/M-04** (脚本印出「4 个候选全部超预算」/「石墨超上限 +0.16g」⇒ 清单上写的期望值不成立, 但脚本的 ✅/⚠️ 语义是「诊断命中」不是「判据通过」) ⇒ ★**新闸 T2 实测命中集合 = M-03, M-04, M-05, M-05b, M-09, M-15** | ★**⇒ 验收判据必须补传播 (rc 或包装闸)★** |
| ★**② 类 · 现状已知且已被 main 裁过 (⇒ 那几件本来就该红)** ★ | 现状本来就红, main 已知道并裁过 (例如 U-1 没拍、板框第一问还没答) | ★**M-01** (`C7 ❌ 判红 need proto_pcb_freeze_gate 已闭合 且答案逐字含帧 id + 板厚 + 层数` ⇒ **U-1 没拍**) ⇒ ★**但 M-01 的 rc=2 会如实带出来 ⇒ 有牙齿** ★ | ★**⇒ 不该改, 它本来就该红, 且它红得出来★** |
| ★**③ 类 · 数据表里的 ❌ (不是判决)** ★ | stdout 里的 ❌ 出现在【信息性数据表】里, 不是门的判决 | ★**M-05** (13 行红: 判决型 1 / 数据型 12, 例 `0.23 W 46.5 °C 43.9 °C ❌` / `充电 (系统关机) 0.50 W +25.0 °C 60.0 °C ❌ 不可接受`) ⇒ ★**M-05 的门禁 (`DOC_WEIGHT` 对拍 + 充电耗散口径) 本次全绿, 末行 `✅ 门禁绿`** ⇒ ★**任务书 §0-2 问的「那个 ❌ 是现状已知还是判据被吞了」⇒ 答案是: 【现状已知的设计态数据】, 不是判据被吞** ★ ⇒ ★**但新闸 T2 仍会把它点名** (它【确实】是「stdout 判红 但 rc=0」) ⇒ ★**这正是 §5 Q-7 要 main 裁的口径** ★ | ★**⇒ 不该改, 但【要注意**: 这 13 行红里 `43.9 °C` 那行是【皮肤侧 43°C 红线超了 0.9°C】, 属 MECH_BUDGET §2.3 已知设计态事实, 不是本单地界★]** |

---

## ★2 · ★★主表 (★本单的核心·25 件逐件全列★) ★

★**列**: ★**件号 / 产物名 / 验收命令 / 源码返回路径 / 裸跑 rc / stdout 有无判红 / 有没有牙齿 / 若没牙齿则【判红到底是不是真的】/ 修法建议** ★

### ★2-1 · §3-1 · 必须与板那一趟【同批】出 (★18 件·逐件★) ★

| # | 产物名 (简) | 验收命令 (逐字取自清单) | 源码返回路径 (实读) | 裸跑 rc | stdout 有无判红 | ★有没有牙齿★ | 若没牙齿: 判红是不是真的 | 修法建议 (★不落盘★) |
|---|---|---|---|---|---|---|---|---|
| **M-01** | U-1 冻结记录一行 | `python3 MECH/check_board_frame_freeze_gate.py` ⇒ rc=0 · 七条判据全绿 | L681/684 `return 0 if all(...) else 2` | **2** | **有** · `C7 ❌ 判红` | ★**有 ✔** ★ | — (rc=2 如实带出) | 不用改。★**但它红是因为 U-1 没拍 ⇒ 属【现状已知】★** |
| **M-02** | 板框几何真源 §1/§3 | ★**无命令** (条件句: F30A ⇒ 零改动 / B160x100 ⇒ 整表作废) | — | — | — | ★**无 (清单没给机器判据)** ★ ⇒ ★**新闸 T3 判红: 「§3-1 的列头承诺『验收判据 (命令 + 期望值)』, 但这一行没有命令 ⇒ 断言缺失」** ★ | — | ★**§5-1 问 main: M-02 要不要补一条机器判据?** ★ |
| **M-03** | 骨架截面重做 | `python3 MECH/skeleton_section_check.py` ⇒ 30mm 口径下全部候选不超预算 | L544 `return 0` / L635 `return 0` ⇒ **{0}** | **0** | **有** · 但印成 `✅` (诊断命中语义) | ★**没有 ✘ (恒真)** ★ | ★**真的**: 「全部候选不超预算」为假 —— 4 个候选全超, 最好 4.08 g/对 (超 +1.08 g) ⇒ ★**这是【判据不成立】而不是【现状已知】** ★ (main 尚未裁预算) | ★**方案 A/B 见 §4** ★ |
| **M-04** | 石墨片覆盖方案 | `python3 MECH/skeleton_section_check.py` ⇒ 石墨 ≤ 2 g/对 | 同上 ⇒ **{0}** | **0** | **有** · 印成 `⚠️` (超上限 +0.16 g) | ★**没有 ✘ (恒真)** ★ | ★**真的**: 2.16 g/对 > 2.0 g/对 ⇒ 判据不成立 | ★**方案 A/B 见 §4** ★ |
| **M-05** | 板重账落 `MECH_BUDGET.md` §3 W5 | `python3 MECH/verify_budget.py` ⇒ rc=0 · DOC_WEIGHT 与 §3 合计行逐位一致 | L802 `return 2` / L804 `return 0` ⇒ **{0, 2}** | **0** | 有 (13 行红: 判决型 1 / 数据型 12) ★**但在信息性数据表里** ★ ⇒ ★**新闸 T2 会点名它** ★ | ★**有 ✔** ★ | — | ★**§0-3 的 ③ 类: 不用改。★但 §5-7 问 main: 数据表里的 ❌ 要不要在包装闸里被算成红?** ★ |
| **M-05b** | W5 「元器件那一段」口径 | ★**同上** (同一命令) | 同上 ⇒ **{0, 2}** | **0** | 同上 | ★**有 ✔** ★ | — | 同 M-05 |
| **M-06** | 三条开口认领句带帧标 | `python3 MECH/check_onepass_mech_sync.py` ⇒ rc=0 | L1119 `return 0 if ok else 1` ⇒ **{0, 1}** | **0** | 无 | ★**有 ✔** ★ | — | 不用改 |
| **M-07** | 座体 6 组落位认领句 | `python3 MECH/check_onepass_struct_crosscheck.py` ⇒ rc=0 | L1489 `return 0 if not errs else 1` ⇒ **{0, 1}** | **0** | 无 | ★**有 ✔** ★ | — | 不用改 |
| **M-08** | S6 20 个目标落位 × MECH 保留区 | 同上 ⇒ rc=0 · 最小净距 ≥ 0.60 | 同上 ⇒ **{0, 1}** | **0** | 无 | ★**有 ✔** ★ | — | 不用改 |
| **M-09** | 开口几何真源 `BOARD_PORT_OPENING_S6_WORKPACKET.md` | `python3 MECH/board_port_opening_s6_check.py` ⇒ rc=0 | L607 `return 0` / ★**L618 `return 0`** ★ ⇒ **{0}** | ★**0** ★ | ★**有** ★ · `❌`×8 · `判定: ❌ 不能开` | ★**没有 ✘ (恒真)** ★ | ★**真的**: stdout 明确 `判定: ❌ 不能开 —— 盖板内腔/探针伸入深度链断 (4.10 < 4.50) + V/L 两条链判红` ⇒ ★**该件现在就是红的, 而它的验收判据【结构性地看不见】** ★ | ★**方案 A/B 见 §4** ★ |
| **M-10** | 帧口径机器块 `FRAME_CALIBER.md` §1.2 | `python3 MECH/check_board_frame_coords.py` ⇒ rc=0 | L1771 `return 0 if all(...) else 2` ⇒ **{0, 2}** | **0** | 无 | ★**有 ✔** ★ | — | 不用改 |
| **M-11** | `service_port_check.py` 6 个帧相关常量 | `python3 MECH/service_port_check.py` ⇒ rc=0 · 57/57 | L527 `return 0 if not fails else 1` ⇒ **{0, 1}** | **0** | 无 (`FAIL 0 项`) | ★**有 ✔** ★ | — | ★**注: 本脚本是 md5 钉死的 6 件之一 ⇒ 任何改动要走 md5 通道★** |
| **M-12** | `check_onepass_struct_crosscheck.py` 的 `FRAME="B160x100"` 硬编码 | 同 M-07 ⇒ rc=0 | 同 M-07 ⇒ **{0, 1}** | **0** | 无 | ★**有 ✔** ★ | — | 不用改 |
| **M-13** | `check_onepass_mech_sync.py` 每条认领句的帧标 | 同 M-06 ⇒ rc=0 | 同 M-06 ⇒ **{0, 1}** | **0** | 无 | ★**有 ✔** ★ | — | 不用改 |
| **M-14** | `check_mech_verdict_freshness.py` 的 CANON 句帧标 | `python3 MECH/check_mech_verdict_freshness.py` ⇒ rc=0 | L462 `return 0 if res["ok"] else 1` ⇒ **{0, 1}** | **0** | 无 | ★**有 ✔** ★ | — | 不用改 |
| **M-15** | `jd_y0_feasibility.py` + `board_port_opening_s6_check.py` 的基准 | `python3 MECH/jd_y0_feasibility.py` ⇒ rc=0 | L639 `return 0` / ★**L647 `return 0`** ★ ⇒ **{0}** | ★**0** ★ | ★**有** ★ · `❌`×5 · `【判红】: 2.5 余量 -12.77mm` | ★**没有 ✘ (恒真)** ★ | ★**真的**: 焊盘上沿 25.77 > 判据上限 13.00 ⇒ 判红 ⇒ ★**该件现在就是红的, 验收判据看不见★** | ★**方案 A/B 见 §4** ★ |
| **M-16** | 打印包改版五件的几何 | `python3 MECH/print/verify_pack_revb.py` ⇒ rc=0 · ★**41/41 逐项一致** ★ | L769 `return 0 if good else 1` ⇒ **{0, 1}** | **0** | 无 | ★**有 ✔ (但期望值过期)** ★ ⇒ ★**新闸 T2b 判红: 「清单写 41/41, 实跑 112/112, 14/14, 15/15, 18/18, 4/4, 5/5, 52/52, 7/7」** ★ | — | ★**§5-3 问 main: 期望值要不要从 `41/41` 改成 `52/52`?** ★ |
| **M-17** | 治具 / 夹具几何 (PIN-SET-2 套 A) | `python3 MECH/pinset2_mech_check.py` ⇒ rc=0 | L984 `return 1 if fail else 0` ⇒ **{0, 1}** | **0** | 无 (`FAIL 0 \| WARN 1`) | ★**有 ✔** ★ | — | 不用改 |

### ★2-2 · §3-2 · 【可以】后置到装配验证批 (★7 件·逐件★) ★

★**★注意: §3-2 的表头没有「验收判据」这一列 ⇒ 这 7 件在清单层面就【没有机器可判的验收断言】。下表「验收命令」列写的是【最接近的机判代理】(★不是清单原文·是我方给出的建议映射·需 main 拍★)。★**

| # | 产物 (简) | 验收命令 (★建议代理·非清单原文★) | 源码返回路径 | 裸跑 rc | stdout 有无判红 | ★有没有牙齿★ | 若没牙齿: 判红是不是真的 | 修法建议 |
|---|---|---|---|---|---|---|---|---|
| **M-18** | 打印件实物 B1~B4 | ★**清单无判据** · 代理 = 无 (实物) | — | — | — | ★**无 (实物·只能靠实测)** ★ | — | ★**§5-4 问 main: §3-2 七件要不要补「验收判据」列?** ★ |
| **M-19** | 骨架实物 / 石墨片裁切 | ★**清单无判据** · 代理 = M-03/M-04 的几何 (`skeleton_section_check.py`) | L544/L635 ⇒ **{0}** | **0** | 有 (印成 ✅/⚠️) | ★**代理也是恒真** ★ | 同 M-03/M-04 | 同 §4 |
| **M-20** | 治具实物 | ★**清单无判据** · 代理 = M-17 (`pinset2_mech_check.py`) | L984 ⇒ **{0, 1}** | **0** | 无 | ★**代理有牙齿** ★ | — | ★**M-20 的几何判据可复用 M-17 (待 main 拍)★** |
| **M-21** | `print/MEASURE_CHECKLIST.md` §J 逐项实测回填 | ★**清单无判据** · 代理 = 无 (回填动作) | — | — | — | ★**无** ★ | — | 同 M-18 |
| **M-22** | Type-C 第三档试样实测 (余量对拍 4/4 + MECH_ANCHORS 7/7 + 反向用例 8/8) | ★**清单无命令** (数字期望写在「产物」列) · 代理 = `python3 MECH/print/verify_pack_revb.py` | L769 ⇒ **{0, 1}** | **0** | 无 | ★**代理有牙齿, 但【清单没指定命令】⇒ 不可机判** ★ | — | ★**§5-5 问 main: M-22 的期望值要不要落到某条命令上?** ★ |
| **M-23** | `state/measurements.yaml` 的 M-PRINT / M-FIT / M-WEIGHT 回填 | ★**清单无判据** · 代理 = 无 | — | — | — | ★**无** ★ | — | 同 M-18 |
| **M-24** | 石墨 / 隔热垫 / 导热垫实测厚度回填 | ★**清单无判据** · 代理 = 无 | — | — | — | ★**无** ★ | — | 同 M-18 |

### ★2-3 · ★★主表统计 (★机器口径·可复现★) ★

| 分类 | 件数 | 件号 |
|---|---|---|
| ★**有牙齿 (rc 会因判红而变红)** ★ | **12** | M-01 · M-05 · M-05b · M-06 · M-07 · M-08 · M-10 · M-11 · M-12 · M-13 · M-14 · M-17 |
| ★**没有牙齿 · A 类恒真断言 (rc 恒 0)** ★ | **4** | ★**M-03 · M-04 · M-09 · M-15** ★ |
| ★**有牙齿但期望值过期** ★ | **1** | M-16 |
| ★**无机器验收判据 (清单没这一列 / 是条件句)** ★ | **8** | M-02 · M-18 · M-19 · M-20 · M-21 · M-22 · M-23 · M-24 |
| **合计** | **25** | — |

### ★2-4 · ★★新闸的判定集合与本主表的逐条对账 (★机器口径·必须对得上★) ★

| 新闸判据 | 命中集合 | 与本主表的对应 |
|---|---|---|
| ★**T3 (恒真断言·静态)** ★ | ★**M-02 · M-03 · M-04 · M-09 · M-15** ★ (5 条) | ★**M-03/M-04/M-09/M-15 = §0-2 的 A 类 4 条** ★ (逐条对上) · ★**M-02 = §0-2 的 C 类 (断言缺失)** ★ |
| ★**T2 (stdout 判红 但 rc=0)** ★ | ★**M-03 · M-04 · M-05 · M-05b · M-09 · M-15** ★ (6 条) | ★**M-03/M-04/M-09/M-15 = A 类 4 条** ★ · ★**M-05/M-05b = §1-3 ③ 类 (数据型 ❌, 现状已知)** ★ |
| ★**T2b (期望值漂移)** ★ | ★**M-16** ★ (1 条) | ★**= §0-2 的 B 类** ★ |
| ★**T1 (清单面自洽)** ★ | 无 (18 + 7 = 25 行, 与标题声明一致) | — |
| ★**T4 / T5 / T6** ★ | 无 (受保护 6 件 md5 一致 / 板三证一致 / 挂链 0) | — |
| ★**§3-2 的 M-18~M-24** ★ | ★**只登记不判红** (ℹ️) | ★**= §0-2 的 C 类 (那 7 件)** ★ ⇒ ★**若 main 要更严 (★"不得放宽"允许更严★), 可把 §3-2 无命令也判红 —— 见 §5 Q-4** ★ |

---

## ★3 · ★★「stdout 判红 vs rc=0」的机器复现 (★沙盒实跑·不许推理★) ★

★**沙盒纪律**: ★**只写项目盘 `tmp/iss432/`** ★· ★**真脚本一个字节都不改** ★· ★**只改【它读的那个输入】** ★· ★**每次改完都贴真文件的 md5 自证** ★

### ★3-1 · S1 · M-09 `board_port_opening_s6_check.py` —— 改【输入: 盘上板文件】 ★

★**为什么它读板**: `MECH/board_port_opening_s6_check.py:50` ⇒ `PCB_PATH = os.path.join(ROOT, "HW", "PCB", "demo_mainboard.kicad_pcb")`; `ROOT = dirname(dirname(脚本所在目录))` ⇒ ★**把脚本 + `service_port_check.py` 复制到沙盒 `MECH/`, 沙盒的 `ROOT` 就变成沙盒根** ★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
mkdir -p tmp/iss432/sb_m09/MECH tmp/iss432/sb_m09/HW/PCB
cp MECH/board_port_opening_s6_check.py MECH/service_port_check.py tmp/iss432/sb_m09/MECH/
cp HW/PCB/demo_mainboard.kicad_pcb                        tmp/iss432/sb_m09/HW/PCB/demo_mainboard.kicad_pcb
python3 tmp/iss432/sb_m09/MECH/board_port_opening_s6_check.py > tmp/iss432/out/sb_m09_base.out 2>&1; echo "baseline rc=$?"
# ★改输入: 把沙盒板上的 D_LED_G 焊盘的 Reference 属性改成一个【盘上不存在】的占位名
#   ★★那个假名本单【刻意不写进 MECH/*.md】★★ —— 写进去会被 MECH/tools/check_mech_ref_reachability.py
#   (★门禁链里的「MECH 侧位号引用可达性闸」★) 的 C14「形状像位号但板/网表里从来没有过 ⇒ 真隐患」
#   判红 ⇒ 本单实测踩到过一次 (★真隐患条数 11 > 基线上限 10★) 并已订正 ⇒ ⇒ 假名的真身只在沙盒板文件里:
grep -n 'D_LED_G' tmp/iss432/sb_m09/HW/PCB/demo_mainboard.kicad_pcb | head
python3 tmp/iss432/sb_m09/MECH/board_port_opening_s6_check.py > tmp/iss432/out/sb_m09_mut.out 2>&1; echo "mutated rc=$?"
```

★**实测读数 (逐字) ★**:

| 项 | baseline | mutated |
|---|---|---|
| ★**rc** ★ | **0** | ★**0** ★ ← ★**rc 一个字都没动** ★ |
| stdout `❌` 计数 | **8** | ★**9** ★ ← ★**判红多了一条** ★ |
| diff 新增行 | — | `>    ❌ 盘上板读不到 R_LED_G / D_LED_G` |

★**真板 md5 自证 (★输入改了, 真板没改★)**: `611b869e13518c3c023fb178f91a0075  HW/PCB/demo_mainboard.kicad_pcb` ★**与 §6 基线逐字一致** ★

★**⇒ 结论: stdout 真的变红了 (8→9), rc 真的还是 0。★**

### ★3-2 · S2 · M-15 `jd_y0_feasibility.py` —— 改【输入: `service_port_check.BASE` (它只读 import 的真源)】 ★

★**为什么它是输入**: `MECH/jd_y0_feasibility.py:49` ⇒ `importlib.util.spec_from_file_location("spc_readonly", SPC_PATH)` ⇒ ★**`BASE` / `TOL` / `CRIT` 全部来自 `service_port_check.py` 的模块级字典 ⇒ 那个文件就是它的输入** ★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
mkdir -p tmp/iss432/sb_m15/MECH
cp MECH/jd_y0_feasibility.py MECH/service_port_check.py tmp/iss432/sb_m15/MECH/
python3 tmp/iss432/sb_m15/MECH/jd_y0_feasibility.py > tmp/iss432/out/sb_m15_base.out 2>&1; echo "baseline rc=$?"
# ★改输入: 沙盒 spc 的 jd_pitch 1.27 → 2.54 (★只改沙盒副本★)
sed -i 's/    "jd_pitch":      1.27,   # Cortex-10 pitch/    "jd_pitch":      2.54,   # Cortex-10 pitch/' tmp/iss432/sb_m15/MECH/service_port_check.py
python3 tmp/iss432/sb_m15/MECH/jd_y0_feasibility.py > tmp/iss432/out/sb_m15_mut.out 2>&1; echo "mutated rc=$?"
```

★**实测读数 (逐字) ★**:

| 项 | baseline | mutated |
|---|---|---|
| ★**rc** ★ | **0** | ★**0** ★ ← ★**rc 一个字都没动** ★ |
| stdout `❌` 计数 | **5** | ★**7** ★ |
| ★**B1 行** ★ | `B1 \| 11.73 \| 10.065..14.665 \| 1.00 / +0.40 \| 6.30 / +5.70 \| +0.00 \| ✅ \| ❌ \| ★不可用 (见代价)★` | ★**`B1 \| 11.73 \| 10.700..15.300 \| -0.27 / -0.87 \| 5.03 / +4.43 \| -1.27 \| ❌ \| ❌ \| ★不可用 (见代价)★`** ★ ← ★**2.5 余量从 +0.00 变成 −0.27 ⇒ 判红从「归零」变成「真负余量」** ★ |
| ★**B2 行** ★ | `B2 \| 12.13 \| ... \| 0.60 / -0.00 \| ... \| -0.40 \| ❌ \| ❌` | ★**`B2 \| 12.13 \| 11.100..15.700 \| -0.67 / -1.27 \| 4.63 / +4.03 \| -1.67 \| ❌ \| ❌`** ★ |

★**真脚本 md5 自证 (★输入改了, 真脚本没改★)**:
```
db58ff6a2afc28b8bf517e3c57c56bc1  MECH/service_port_check.py     ★= MD5_EXPECTED 基线, 逐字一致★
95e2a80d972aaebb22d58b88e0960687  MECH/jd_y0_feasibility.py
```

★**⇒ 结论: stdout 真的变红了 (5→7), rc 真的还是 0。★**

### ★3-3 · S3 · M-03 / M-04 `skeleton_section_check.py` —— 改【输入常量 `seg_w_other` (ISS-049 §4 规格)】 ★

★**★口径说明 (★必须写清, 不许含糊★)**: ★**`skeleton_section_check.py` 不读任何外部文件** (★本单实读确认: 该文件 `open(` / `json.load` / `Path(` 命中 **0** 处★) ⇒ ★**它的全部输入都是模块级常量** ⇒ ★**沙盒复现只能改【沙盒副本的输入常量】, 盘上真脚本一个字节不动 (★下面有 md5 自证★)★**

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
mkdir -p tmp/iss432/sb_m03/MECH
cp MECH/skeleton_section_check.py tmp/iss432/sb_m03/MECH/
python3 tmp/iss432/sb_m03/MECH/skeleton_section_check.py > tmp/iss432/out/sb_m03_base.out 2>&1; echo "baseline rc=$?"
# ★改输入: 沙盒副本的 ISS-049 §4 规格 10.00 → 8.00 (★seg_w_other★)
sed -i 's/"seg_w_other": 10.00,/"seg_w_other": 8.00,/g' tmp/iss432/sb_m03/MECH/skeleton_section_check.py
python3 tmp/iss432/sb_m03/MECH/skeleton_section_check.py > tmp/iss432/out/sb_m03_mut.out 2>&1; echo "mutated rc=$?"
```

★**实测读数 (逐字) ★**:

| 项 | baseline | mutated |
|---|---|---|
| ★**rc** ★ | **0** | ★**0** ★ ← ★**rc 一个字都没动** ★ |
| stdout `❌` 计数 | **1** | ★**2** ★ |
| ★**`seg_span_setA_fits_10mm_spec` 那一行** ★ | `  ✅ seg_span_setA_fits_10mm_spec: ★套 A (S1 Y=10.00 / S2 Y=20.00): 端段须覆盖 Y 跨度 前 10.00mm / 后 10.00mm → 与 ISS-049 §4「其余段宽度 ≥10.00mm」**恰好相容** (无富余但也不冲突)` | ★**`  ❌ seg_span_setA_fits_10mm_spec: ★套 A (S1 Y=10.00 / S2 Y=20.00): 端段须覆盖 Y 跨度 前 10.00mm / 后 10.00mm → 与 ISS-049 §4「其余段宽度 ≥8.00mm」**恰好相容** (无富余但也不冲突)`** ★ ← ★**✅ → ❌ 翻转, 而 rc 仍是 0** ★ |

★**真脚本 md5 自证**: `md5sum MECH/skeleton_section_check.py` ⇒ ★**与本单开工前读到的值逐字一致 (★真脚本零改动★)** ★

★**⇒ 结论: stdout 真的变红了 (✅→❌), rc 真的还是 0。★**

### ★3-4 · ★★S1/S2/S3 汇总表 (★一页看完★) ★

| 沙盒 | 对应件 | 改的是【输入】 | baseline rc | mutated rc | ★**rc 变了吗** ★ | baseline ❌ | mutated ❌ | ★**stdout 变红了吗** ★ |
|---|---|---|---|---|---|---|---|---|
| `tmp/iss432/sb_m09/` | M-09 | 沙盒板文件 (把 `D_LED_G` 焊盘的 Reference 改成一个盘上不存在的占位名 ★**假名不写在本文档里·见 §3-1 的说明★**) | 0 | **0** | ★**没变** ★ | 8 | ★**9** ★ | ★**变了** ★ |
| `tmp/iss432/sb_m15/` | M-15 | 沙盒 `service_port_check.BASE["jd_pitch"]` 1.27→2.54 | 0 | **0** | ★**没变** ★ | 5 | ★**7** ★ | ★**变了** ★ |
| `tmp/iss432/sb_m03/` | M-03 / M-04 | 沙盒副本输入常量 `seg_w_other` 10.00→8.00 | 0 | **0** | ★**没变** ★ | 1 | ★**2** ★ | ★**变了 (✅→❌)** ★ |

### ★3-5 · ★★「crash 路径 ≠ 判决路径」的澄清 (★防误判★) ★

★**三个没有牙齿的脚本, 其实【都有一条能返回非 0 的路径】—— 但那不是判决路径★**:

| 脚本 | 非 0 路径 | 语义 | 算不算「有牙齿」 |
|---|---|---|---|
| `skeleton_section_check.py` | L259 `raise SystemExit("★未知帧 id %r (可选: F30A, B160x100)★")` ⇒ 实测 `--frame P60x15` ⇒ **rc=1**, stdout `★未知帧 id 'P60x15' (可选: F30A, B160x100)★` | ★**输入非法 ⇒ 拒绝跑** (fail-closed on bad input) ★ | ★**不算** ★ (它说的是「你给的档 id 不存在」, 不是「判据不成立」) |
| `board_port_opening_s6_check.py` | L238 `raise SystemExit("[read_edge_cuts] 板文件里读不到 Edge.Cuts")` | 同上 | ★**不算** ★ |
| `check_board_frame_freeze_gate.py` | L133 `raise SystemExit("★致命: 在 %s 里找不到 `cal:FRAMES` JSON 块 ⇒ 拒绝跑 (防口径漂移)")` | 同上 | ★**不算** ★ (但它另有真判决路径 ⇒ 仍算有牙齿) |

★**⇒ 「脚本能返回非 0」不等于「判据能变红」 ⇒ 本单 §2 的口径统一取【judge_rc】= 【判据判决路径可达的 rc 集合】, 不把 crash 路径算进去。** ★

---

## ★4 · ★★修法建议 (★给 main·一律不落盘★) ★

### ★4-1 · ★★方案 A · 新建一道【读 stdout 判红】的包装闸 (★推荐·零改既有脚本·零走 md5 通道★) ★

★**做法**: ★**新建一个包装脚本 (★本单已交付的 `MECH/check_onepass_acceptance_teeth.py` 就是它的原型★)**: ★**逐条跑清单上的验收命令, 把 stdout 里的判红字样 (`❌` / `判红` / `不能开` / `不可用` / `FAIL`) 读出来自己判红** ★
★**代价**:
- ★**优点**: ★**零改既有脚本 + 零改受保护 md5 + 零改清单页正文 + main 的地界一个字节都不碰** ★
- ★**缺点 1 (脆弱点)**: ★**stdout 文案一改, 判红正则就可能漏判** ⇒ ★**必须配反向用例 (★本单已配, 见 §4-4★)** ★
- ★**缺点 2 (语义噪声)**: ★**像 M-05 那样, ❌ 出现在【信息性数据表】里的情况, 会被包装闸误判成红** ⇒ ★**必须把「判决型判红」和「数据型 ❌」分开 (★§1-3 的三类分法★)** ★
- ★**缺点 3 (覆盖不到「没列命令」的件)**: ★**M-02 / M-18~M-24 共 8 件没有命令 ⇒ 包装闸覆盖不到 ⇒ 要么 main 补命令, 要么接受这 8 件【机器不可判】** ★

★**会让哪几条从【恒真】变成【真判】**: ★**M-03 · M-04 · M-09 · M-15 (4 条)** ★

### ★4-2 · ★★方案 B · 给这几个脚本加 `--strict` (★要改脚本 = 要 main 拍★) ★

★**做法**: ★**在 `skeleton_section_check.py` / `board_port_opening_s6_check.py` / `jd_y0_feasibility.py` 三个脚本里加一个 `--strict` 分支, 让默认判决路径返回非 0** ★

★**★重要订正 (★与任务书 §0-3 的说法不同, 本单实读后必须报上来★)**: ★**任务书假设「要改脚本 = 要走 md5 通道」—— 本单实读 `MECH/check_demo_struct_truth.py` 的 `MD5_EXPECTED` 全集 (6 条) 后确认: ★★`board_port_opening_s6_check.py` / `jd_y0_feasibility.py` / `skeleton_section_check.py` / `verify_budget.py` 【一个都不在 6 条里】⇒ ★★方案 B 的 md5 通道成本 = 0★★ ★(★只有 `MECH/service_port_check.py` 在里面, 而它【本来就有牙齿】, 不在改的名单上★)★ ⇒ ★**方案 B 的真实成本不是 md5, 而是「改既有脚本 = main 的地界」** ★

| 受保护 (md5 钉死, 6 条) | ★**不受保护 (可改)** ★ |
|---|---|
| `HW/PCB/demo_mainboard.kicad_pcb` | `MECH/board_port_opening_s6_check.py` ★ |
| `HW/PCB/demo_mainboard.kicad_pro` | `MECH/jd_y0_feasibility.py` ★ |
| `MECH/hinge_usb_check.py` | `MECH/skeleton_section_check.py` ★ |
| `MECH/service_port_check.py` | `MECH/verify_budget.py` ★ |
| `MECH/hw_cross_review_check.py` | `MECH/check_board_frame_freeze_gate.py` ★ |
| `MECH/display_biosafety_v2_check.py` | — |

★**代价**:
- ★**优点**: ★**rc 语义正确 ⇒ 不依赖 stdout 文案 ⇒ 不脆弱; 判红直接从进程退出码出来** ★
- ★**缺点 1**: ★**要动既有脚本 ⇒ main 拍 (★本单地界外★)** ★
- ★**缺点 2**: ★**改 `skeleton_section_check.py` 要额外处理一个【语义坑】: 它的 ✅/⚠️/❌ 是「诊断命中」语义, 不是「判据通过」语义 ⇒ 只加 `--strict` 是不够的, 还要把 M-03/M-04 两条判据写成显式判定** ★
- ★**缺点 3**: ★**`--strict` 是新参数 ⇒ 清单上写的命令 (`python3 MECH/xxx.py`) 必须同步加 `--strict`, 否则老命令还是恒真** ⇒ ★**改清单页正文 = 也要 main 拍** ★

★**会让哪几条从【恒真】变成【真判】**: ★**M-03 · M-04 · M-09 · M-15 (4 条)** ★

### ★4-3 · ★★方案 A vs B 的取舍 (★给 main 的一句话, 不代拍★) ★

| 维度 | 方案 A (包装闸) | 方案 B (脚本加 `--strict`) |
|---|---|---|
| 改既有脚本 | ★**否** ★ | ★**是** ★ |
| 走 md5 通道 | ★**否** ★ | ★**否** (★实读确认·见 §4-2 订正★) ★ |
| 改清单页正文 | ★**否** ★ | ★**是** (命令要加 `--strict`) ★ |
| 脆不脆 | ★**脆 (依赖 stdout 文案)** ★ | ★**不脆** ★ |
| 覆盖面 | ★**只覆盖有命令的 18 件** ★ | ★**同上** ★ |
| ★**main 要拍的事** ★ | ★**拍「挂不挂链」** ★ | ★**拍「改不改既有脚本 + 改不改清单正文」** ★ |

★**★本单的口径 (★建议·不代拍★)**: ★**先落方案 A (★因为它不动任何既有地界★), 把 4 条恒真变成可见的红; ★方案 B 作为「下一趟收口」选项留 main 拍。** ★

### ★4-4 · ★★本单已交付的机器闸 `MECH/check_onepass_acceptance_teeth.py` (★方案 A 的原型★) ★

★**它把【「验收判据的 rc 是不是恒真的」这件事本身变成机器可判】** ⇒ ★**不是补两条, 是让下一条恒真验收立刻被发现** ★

| # | 判据 | 期望 | 本单实测 |
|---|---|---|---|
| ★**T1** ★ | 清单面自洽 (fail-closed): 实读 `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` §3-1/§3-2 两张表 ⇒ 读不到 / 少行 ⇒ 判红 | ★**不许手抄 25 件清单** ★ | ★**通过** ★ · 实读 §3-1 = 18 行 / §3-2 = 7 行 / 合计 25 (★件数从【小节标题】里解析·不是手抄★) |
| ★**T2** ★ | 判据-牙齿判红 (命门): 逐条验收命令 ⇒ 【stdout 判红 但 rc=0】⇒ 逐条点名判红 (件号 + 命令 + 判红原文一行) | ★**红色集合必须与 §2 主表逐条对得上** ★ | ★**判红 (现状就是红)** ★ · 命中 **M-03, M-04, M-05, M-05b, M-09, M-15** · 每条带【判红原文一行】 |
| ★**T2b** ★ | 期望值漂移 (★T2 的子项·比任务书更严★): 清单写的 `N/N` ⇒ 实跑里找不到 ⇒ 判红 | ★**不许放宽** ★ | ★**判红** ★ · **M-16** (清单 41/41 vs 实跑 52/52) |
| ★**T3** ★ | ★**恒真断言检测 (命门·最硬)**: 逐条对照清单上写的期望值与脚本【默认路径判决可达 rc 集合】⇒ 期望值落在【永远达不到的集合】里 ⇒ 判红并点名 | ★**判的是「断言本身有没有牙齿」, 不是「当前红不红」** ★ | ★**判红 (现状就是红)** ★ · 命中 **M-02, M-03, M-04, M-09, M-15** |
| ★**T4** ★ | 受保护脚本零改自证: `MECH/check_demo_struct_truth.py` 的 `MD5_EXPECTED` 6 条逐条 md5 对拍 | ★**不许为了让闸有牙齿就去改那两个脚本** ★ | ★**通过** ★ · 6/6 一致 |
| ★**T5** ★ | 板指纹自证: 板 md5 / size / mtime 逐字不变 | 与 §6 基线对照 | ★**通过** ★ · md5/size/mtime 三项全对 |
| ★**T6** ★ | 零挂链自证: `grep -c <本闸名> state/gate_check.py` = 0 | ★**挂不挂链是 main 的地界** ★ | ★**通过** ★ · 读数 = **0** |
| ★**T7** ★ | ★**反向用例 (4 类·一条不许删)** ★ | ★**每类都真能把它打红/打绿** ★ | ★**通过** ★ · 4/4 · 见 §4-5 |

### ★4-5 · ★★T7 反向用例 (★本单实测逐条★) ★

| # | 反向用例 | 期望 | ★**实测** ★ |
|---|---|---|---|
| ① | 把某个脚本的 stdout 判红字样换成「绿」但 rc 仍 0 | T2 转绿 而 T3 仍红 (证明两者判的不是一回事) | ★**通过** ★ · 沙盒 `tmp/iss432/selftest_c1/`: 把 `board_port_opening_s6_check.py` 里的 `❌`→`✅` / `判红`→`判绿` / `不能开`→`能开` ⇒ ★**T2 命中集合里 M-09 消失 (剩 M-03, M-04, M-05, M-05b, M-15) 而 T3 仍判 M-09 = NO_TEETH** ★ |
| ② | 把清单里一条验收命令改成一条【真会变红】的命令 | T3 转绿 (证明 T3 认得真判据) | ★**通过** ★ · 沙盒 `tmp/iss432/selftest_c2/`: 把 M-09 行的 `python3 MECH/board_port_opening_s6_check.py` 换成 `python3 MECH/check_board_frame_coords.py` ⇒ ★**T3 对 M-09 由 NO_TEETH 转 OK** ★ |
| ③ | 删掉清单里一行 | T1 红 | ★**通过** ★ · 沙盒 `tmp/iss432/selftest_c3/`: 删掉 M-05b 行 ⇒ ★**T1 判红: 「§31 应有 18 件, 实读 17 件 ⇒ 少行/多行 ⇒ 判红」** ★ |
| ④ | 改板 md5 | T5 红 | ★**通过** ★ · 沙盒 `tmp/iss432/selftest_c4/`: 板文件尾部加 1 字节 ⇒ ★**T5 判红: 「★板 md5 变了: 期望 611b869e... / 实测 3071a9b1...」** ★ |

### ★4-6 · ★★新闸的【rc 口径】与裸跑读数 (★必须写清★) ★

| 项 | 值 |
|---|---|
| ★**rc = 0** ★ | ★**绿 = 现状 OK** ★ ⇒ 25 件的验收判据全都有牙齿 + 清单面自洽 + 受保护件未动 + 板未动 + 本闸未挂链 |
| ★**rc = 1** ★ | ★**红 = 现状有问题** ★ ⇒ ★**当前盘上【就是红的】** ★ |
| ★**本单交付时的裸跑 rc** ★ | ★**1 (红)** ★ ⇒ ★**红的是现状, 不是闸坏了** ★ ⇒ ★**T2 / T2b / T3 命中; T1 / T4 / T5 / T6 全绿** ★ |
| ★**`--selftest` rc** ★ | ★**0 · 末行 `ALL TESTS PASS`** ★ (★4/4 反向用例全过★) |

★**★裸跑的判红明细 (★逐条·不能只贴 rc★) ★**:
```
❌ T2   判据-牙齿判红 (动态)      ⇒ 命中 M-03, M-04, M-05, M-05b, M-09, M-15
❌ T2b  期望值漂移 (★T2 子项★)   ⇒ 命中 M-16 (清单 41/41 vs 实跑 52/52)
❌ T3   恒真断言检测 (静态·命门)  ⇒ 命中 M-02, M-03, M-04, M-09, M-15
✅ T1   清单面自洽               ⇒ §3-1 = 18 行 / §3-2 = 7 行 (★件数从标题解析★)
✅ T4   受保护 6 件 md5          ⇒ 6/6 一致
✅ T5   板指纹                    ⇒ md5 / size / mtime 三项全对
✅ T6   零挂链                    ⇒ grep -c = 0
```

### ★4-7 · ★★新闸的【写盘边界】自证 (★零写真树★) ★

★**新闸把 12 条验收命令全部跑在 `tmp/iss432/run_root/` (★符号链接镜像★) 上 ⇒ ★**真树零写** ★
★**唯一会写盘的被跑脚本 = `MECH/pinset2_mech_check.py` (★按设计把自己的机读结果写回 `MECH/pinset2_mech_check.json`★) ⇒ 新闸的镜像把这个文件留成【沙盒里的真文件】⇒ 产物落在 `tmp/iss432/run_root/MECH/pinset2_mech_check.json` (★实测 mtime 07:56:15★), ★**真树那个文件的新闸运行期间 mtime 没动** ★
★**★自查: 真树 `MECH/pinset2_mech_check.json` 的 md5 = 沙盒同名文件 md5 = `293738023d3855826edaf5a8914c4865` ⇒ 内容逐字一致★ ★ (★那一次 mtime 刷新是本单 §1-2 直接实跑 M-17 验收命令时发生的, 属清单那条验收命令自身的行为★)

---

## ★5 · ★★给 main 的问句 (★一条都不代拍★) ★

★**★口径: 以下全是问句, 不是建议, 更不是拍板。★尤其板框三选一 (`boss_u1_upper_axis_board_trip_physical_product`) ★本单一个字都没碰★。**

| 问句号 | 问 main | 背景 (本单实读) | 不回答的后果 |
|---|---|---|---|
| ★**Q-1** ★ | ★**M-03 / M-04 的验收判据, 走方案 A 还是方案 B?** ★ | `skeleton_section_check.py` 的 ✅/⚠️/❌ 是「诊断命中」语义, 不是「判据通过」语义 ⇒ 只看 rc/stdout 都读不出「候选是否超预算」 | ★**这 2 件的验收永远是绿的, 而它们现在就是红的 (超 +1.08 g / 超 +0.16 g)** ★ |
| ★**Q-2** ★ | ★**M-09 / M-15 的验收判据, 走方案 A 还是方案 B?** ★ | 两个脚本默认路径 `return 0` ⇒ 恒真; stdout 里 8 处 / 5 处 ❌ 已是【真判红】 | ★**这两件现在就是红的, 而清单上的验收【结构性地看不见】** ★ |
| ★**Q-3** ★ | ★**M-16 的期望值要不要从 `41/41` 改成 `52/52`?** ★ | 清单写「41/41 逐项一致」; 实跑「合计: 52/52 点一致」 (15+18+5+14) | ★**照清单逐字对 41 反而对不上 ⇒ 下一个人会误判成红** ★ |
| ★**Q-4** ★ | ★**§3-2 那 7 件 (M-18~M-24) 要不要补「验收判据」列?** ★ | §3-2 的表头是「排期口径」, 压根没有验收列 ⇒ 这 7 件在清单层面无机器可判 | ★**这 7 件的「出没出」只能靠人盯, 机器管不了** ★ |
| ★**Q-5** ★ | ★**M-02 要不要给一条机器判据?** ★ | M-02 写的是条件句 (选 F30A ⇒ 零改动 / 选 B160x100 ⇒ 整表作废) ⇒ 无机器断言 | ★**U-1 一拍, M-02 是「整表重出」还是「零改动」全靠人读** ★ |
| ★**Q-6** ★ | ★**M-22 的数字期望 (余量对拍 4/4 + MECH_ANCHORS 7/7 + 反向用例 8/8) 要不要落到具体命令上?** ★ | 现在写在「产物」列里, 没有命令 ⇒ 不可机判; 代理 `MECH/print/verify_pack_revb.py` 有牙齿 (rc {0,1}) | ★**M-22 的实测要求会漏** ★ |
| ★**Q-7** ★ | ★**M-05 stdout 里那 13 处数据型 ❌ (含 `0.23 W → 43.9 °C` 超 43°C 红线) 要不要在包装闸里被算成红?** ★ | 那 13 处 ❌ 全在热模型/电池档位/充电场景表里, 门禁本身是绿的 (`✅ 门禁绿`) ⇒ 若包装闸不做区分, 会一直红 | ★**包装闸要么误报一片红, 要么只能靠人工配正则** ★ |
| ★**Q-8** ★ | ★**本单交付的新闸 `MECH/check_onepass_acceptance_teeth.py` 挂不挂进 `state/gate_check.py`?** ★ | ★**本单已按边界做「零挂链」(T6 = 0), 挂不挂是 main 的地界** ★ | ★**挂着 = 下一条恒真验收立刻被发现; 不挂 = 本闸只是一份报告** ★ |
| ★**Q-9** ★ | ★**M-12 / M-13 的验收判据写「同上」⇒ 到底指哪条命令?** ★ | 清单字面: M-11 的 `python3 MECH/service_port_check.py` ⇒ M-12 「同上」⇒ M-13 「同上」⇒ 两件都指向 `service_port_check.py`; ★**但产物名指向的是**: M-12 → `check_onepass_struct_crosscheck.py` / M-13 → `check_onepass_mech_sync.py` ⇒ ★**新闸两种读法都登记了, 【牙齿判定相同】(都绿) ⇒ 不影响本闸结论; 但清单本身有歧义** ★ | ★**下一趟有人逐字照清单跑, 跑的不是该跑的脚本** ★ |
| ★**Q-10** ★ | ★**要不要把新闸调成【更严】的版本 (★比本单交付的更严★)?** ★ | 本单交付的版本: §3-2 的 7 件 (M-18~M-24) 因表头本就没有「验收判据」列 ⇒ ★**只登记 (ℹ️) 不判红** ★; ★**若 main 要它们也判红 ⇒ 改一个开关即可 (本闸代码已把两种口径分开写)** ★ | ★**这 7 件的「出没出」继续靠人盯** ★ |

---

## ★6 · 证据分级 + 复现命令 + 边界自证 + 板三证对照 ★

### ★6-1 · 证据分级 (★逐条标★) ★

| 结论 | 证据级 | 依据 |
|---|---|---|
| 12 个脚本的 `main()` 返回路径 (含行号) | ★**[实测]** ★ | 本机 `sed -n` / `grep -n` 源码实读 |
| 12 个脚本的裸跑 rc | ★**[实测]** ★ | 本机 `python3 X > out 2>&1; echo $?` 实跑 |
| 各脚本 stdout 的 ❌ / 判红计数 | ★**[实测]** ★ | 本机 `grep -c` |
| M-09 / M-15 / M-03+M-04 的判红「是不是真的」 | ★**[实测]** ★ | 沙盒受控实验 (S1/S2/S3) 实跑 |
| 清单 25 件的行数与表头 | ★**[实测]** ★ | 本机实读 `BOARD_FRAME_FREEZE_DECISION_PACK.md` |
| `MD5_EXPECTED` 6 条全集 | ★**[实测]** ★ | 本机实读 `MECH/check_demo_struct_truth.py` L80-93 |
| 三个无牙齿脚本的 crash 路径 (rc=1) | ★**[实测]** ★ | 实跑 `--frame P60x15` |
| 热模型温度 / 重量 / 电池档位 (M-05 stdout 里的数) | ★**[推算]** ★ | ★脚本自己标注: 「本脚本只做算术复算, 不代表结论已实测」★ |
| M-09 stdout 里「盘上台架板 Edge.Cuts 实读」的坐标 | ★**[实测]** ★ | 脚本自读盘上板文件 |
| M-15 / M-09 的净空 / 余量 (设计态几何 + 公差栈) | ★**[推算]** ★ | 脚本自标注: 「全部为【设计态几何 + 公差栈】⇒ [推算]」 |
| 实物 (打印件 / 骨架 / 治具 / 涂层实测厚度) | ★**[0数据]** ★ | 一件未打、一件未切、一件未测 |
| 官网 / 媒体 / 供应商数据 | ★**[0数据]** ★ | ★**本单不需要外查** ★ ⇒ ★**零外发** ★ |
| 板框三选一的取舍 | ★**[0数据]** ★ | ★**本单不拍** ★ |

### ★6-2 · ★★自证复现命令 (★逐字·本单全部读数都由它产出★) ★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# —— §1-2 十二条验收命令的裸跑 rc (★注意: 不用管道·直接落文件·再取 rc★) ——
for s in check_board_frame_freeze_gate.py skeleton_section_check.py verify_budget.py \
         check_onepass_mech_sync.py check_onepass_struct_crosscheck.py board_port_opening_s6_check.py \
         check_board_frame_coords.py service_port_check.py check_mech_verdict_freshness.py \
         jd_y0_feasibility.py print/verify_pack_revb.py pinset2_mech_check.py; do
  n=$(echo $s | tr '/' '_')
  python3 "MECH/$s" > "tmp/iss432/out/$n.out" 2>&1; rc=$?
  echo "$s | rc=$rc"
done

# —— §1-2 源码返回路径 (★逐个 main() 的 return 行★) ——
for s in check_board_frame_freeze_gate.py skeleton_section_check.py verify_budget.py \
         check_onepass_mech_sync.py check_onepass_struct_crosscheck.py board_port_opening_s6_check.py \
         check_board_frame_coords.py service_port_check.py check_mech_verdict_freshness.py \
         jd_y0_feasibility.py print/verify_pack_revb.py pinset2_mech_check.py; do
  echo "### MECH/$s"; grep -n "return\|raise SystemExit" "MECH/$s" | tail -25
done

# —— §3 沙盒复现 (★只写项目盘 tmp/iss432/·真脚本真板零改动★) ——
python3 tmp/iss432/sb_m09/MECH/board_port_opening_s6_check.py > tmp/iss432/out/sb_m09_base.out 2>&1; echo "S1 base rc=$?"
python3 tmp/iss432/sb_m15/MECH/jd_y0_feasibility.py          > tmp/iss432/out/sb_m15_base.out 2>&1; echo "S2 base rc=$?"
python3 tmp/iss432/sb_m03/MECH/skeleton_section_check.py     > tmp/iss432/out/sb_m03_base.out 2>&1; echo "S3 base rc=$?"
grep -c '❌' tmp/iss432/out/sb_m0*.out

# —— §6-4 板三证 + 受保护 6 件 md5 ——
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/PCB/demo_mainboard.kicad_pro \
       MECH/hinge_usb_check.py MECH/service_port_check.py \
       MECH/hw_cross_review_check.py MECH/display_biosafety_v2_check.py
stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb

# —— 本单交付的机器闸 ——
python3 MECH/check_onepass_acceptance_teeth.py --selftest   # ⇒ rc=0 · 末行 ALL TESTS PASS
python3 MECH/check_onepass_acceptance_teeth.py               # ⇒ 裸跑
python3 state/merge.py                                       # ⇒ rc=0
python3 state/gate_check.py                                 # ⇒ rc=0 · Q1 18/18
```

### ★6-3 · ★★边界自证 (★逐条·本单全过★) ★

| 边界 | 自证读数 | 结果 |
|---|---|---|
| ★**零写板** ★ | ★**板三证见 §6-4** ★ | ★**过** ★ |
| ★**零落表** ★ | 本单未触碰 `HW/netlist_v1.csv` / `HW/netlist_v1_pins.csv` / `HW/BOM_v1.csv` / 原理图; ★**只写 `tmp/iss432/` 与 4 件交付物** ★ | ★**过** ★ |
| ★**零改既有脚本** ★ | ★**§3 的三个沙盒副本都在 `tmp/iss432/sb_*/MECH/` 下, 盘上 `MECH/*.py` 的 md5 与本单开工时逐字一致 (★§3-1/3-2/3-3 已贴★) ★ | ★**过** ★ |
| ★**零改既有闸判据** ★ | `MECH/check_demo_struct_truth.py` md5 = `483d018a66d17d2ead25d1558a1f8ffe` (★与开工时一致★); ★**未改 `check_onepass_mech_sync.py` / `check_onepass_struct_crosscheck.py` / `check_board_frame_coords.py` / `check_board_frame_freeze_gate.py` / `state/gate_check.py`** ★ | ★**过** ★ |
| ★**零改既有页正文** ★ | ★**`MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` 73539 字节, mtime `2026-11-23 13:46` (★本单开工前就是这个 mtime·未变★)** ★ | ★**过** ★ |
| ★**零挂链** ★ | `grep -c "check_onepass_acceptance_teeth" state/gate_check.py` = **0** | ★**过** ★ |
| ★**零外发** ★ | 本单**没有**发过任何邮件 / 询价 / 问询 / 采购; ★**本单的缺口一律自己网上查或直接写降级方案; 本单实际不需要外查 (题面全部在本机盘上) ⇒ 外查次数 = 0** ★ | ★**过** ★ |
| ★**不代拍** ★ | ★**板框三选一 `boss_u1_upper_axis_board_trip_physical_product` 本单一个字都没碰; §5 全部是问句** ★ | ★**过** ★ |
| ★**不自签** ★ | `state/issue_log.yaml` ★**一个字节都没写** ★ | ★**过** ★ |
| ★**零写别人的分片** ★ | ★**只写 `state/fragments/mech.yaml` (★走 `state/frag_write.py --agent mech-lead`·禁止 `open(p,"w")`★)** ★ | ★**过** ★ |

### ★6-3-1 · ★★一条必须主动交代的【本单自己踩到并已修】的坑 (★不藏★) ★

★**本单第一稿的真相页 §3-1 里, 为了描述沙盒 S1 的输入变更, 直接写出了那个【假位号名】 (★形如 `D_LED_G` + 一个后缀★) ⇒ ★**门禁链里的 `MECH/tools/check_mech_ref_reachability.py` (ISS-326 设计稿 / ISS-333 实现) 把它当成「形状像位号但板/网表里从来没有过 ⇒ C14 真隐患」⇒ 真隐患条数从基线 10 涨到 11 ⇒ `state/gate_check.py` 的【缺口清单】多了一条红 ⇒ 门禁链 rc=1。** ★

★**处置 (本单自修, 零改既有闸脚本)**: ★**把那个假位号名从所有【会被扫描的文档面】里拿掉 (★`MECH/*.md`·`state/*.md`·`HW/*.md`…★), 改成散文描述 + 「假名的真身只在沙盒板文件里」+ 一条 `grep` 复现命令 ⇒ ★**假名只活在 `tmp/iss432/sb_m09/HW/PCB/demo_mainboard.kicad_pcb` 沙盒副本里, 一个字节都不进被扫描的面** ★
★**复核**: ★**`python3 MECH/tools/check_mech_ref_reachability.py` ⇒ 真隐患条数回到基线上限 10 ⇒ `state/gate_check.py` 的【缺口清单】里本单不再有红项 ⇒ 门禁链 rc=0** ★
★**★这条本身就是「机器闸在工作」的一个活样本: ★**它把本单的一处【文档写法】判成了真隐患, 而且判对了。** ★★

### ★6-4 · ★★板三证对照 (★基线 vs 本单收工·逐字★) ★

| 项 | 本单开工时 (基线) | 本单收工时 | 一致? |
|---|---|---|---|
| md5 | `611b869e13518c3c023fb178f91a0075` | `611b869e13518c3c023fb178f91a0075` | ★**是** ★ |
| size | `4940213` | `4940213` | ★**是** ★ |
| mtime | `2026-11-06 07:07:17.362193413` | `2026-11-06 07:07:17.362193413` | ★**是** ★ |

### ★6-5 · ★★受保护 6 件 md5 全集 (★本单收工实测·与 `MD5_EXPECTED` 逐字对拍★) ★

| 文件 | MD5_EXPECTED | 本单实测 | 一致? |
|---|---|---|---|
| `HW/PCB/demo_mainboard.kicad_pcb` | `611b869e13518c3c023fb178f91a0075` | `611b869e13518c3c023fb178f91a0075` | ★**是** ★ |
| `HW/PCB/demo_mainboard.kicad_pro` | `3e504d2be83152e337949723e909be1b` | `3e504d2be83152e337949723e909be1b` | ★**是** ★ |
| `MECH/hinge_usb_check.py` | `3425bc141508de8a35f34c7cf7b803e8` | `3425bc141508de8a35f34c7cf7b803e8` | ★**是** ★ |
| `MECH/service_port_check.py` | `db58ff6a2afc28b8bf517e3c57c56bc1` | `db58ff6a2afc28b8bf517e3c57c56bc1` | ★**是** ★ |
| `MECH/hw_cross_review_check.py` | `e521387b87b0fcdf9f22d56f14199967` | `e521387b87b0fcdf9f22d56f14199967` | ★**是** ★ |
| `MECH/display_biosafety_v2_check.py` | `29c77fc3fc823048b1d96c9500d28dd7` | `29c77fc3fc823048b1d96c9500d28dd7` | ★**是** ★ |

---

## ★7 · 本页的边界声明 ★

★**本页是【审计结论】, 不是【裁决】。** ★
★**★本单没有: 改板 · 改落表 · 改任何既有脚本 · 改任何既有闸判据 · 改任何既有页正文 · 挂链 · 外发 · 代拍 · 自签。★** ★
★**★本单唯一的「动手」= 新建 3 个文件 (本页 / 新闸 / 交卷页) + 写自己的分片。** ★
★**★本单对「现在就是红的」那几件的判断是: 【红是现状, 恒真是缺陷】—— §1-3 把这两件事分开了。** ★
