# HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER_CLOSURE.md · 「板那一趟」HW 侧【闸 · 页 · 挂链台账】三方闭环真相页 (ISS-443)

> ★**落款**: ISS-443 · hw-lead (硬件总工) · 2026-11-30 · ★**纯查证 + 纯分析 + 新建真相页 + 新建登记册 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发 · 未代拍** ★
> ★**状态**: ★**板一个字节都没动** (三证见 §5) · ★**既有闸一个字节都没改** (5 道既有闸 md5 前后逐字相同·§5) · ★**没有挂链** (`grep -c check_onepass_hw_gate_page_ledger state/gate_check.py` = 0) ★
> ★**证据分级**: `[官网]` / `[实测]` / `[媒体]` / `[推算]` / `[0数据]` · 本文逐条标注 ★
> ★**本单零外网检索**: ★**全部读数来自本机现有盘上件 ⇒ 零外发** ★
> ★**留证目录**: `logs/iss443/` · ★**沙盒**: `tmp/iss443/` (★项目盘内·不写 /tmp★) ★
> ★**配套交付**: 登记册 `HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json` · 新闸 `HW/check_onepass_hw_gate_page_ledger.py` · 交卷页 `HANDOFF/2026-11-30_hw-lead_ISS443_闸页台账三方闭环.md` ★

---

## §0 · 题面基线 (★本 job 本机实读 + 本机实算 · 零抄任何 agent 报告★) ★

### §0-1 · 一句话

★★**HW 域一共 34 份 `BOARD_ONEPASS` 页 (★含本单自己新建的这份真相页·它也是一份 `BOARD_ONEPASS_*.md`·按纪律必须进登记册★); 其中 29 份是判据页; 34 份里只有 4 份被【真的在跑的闸】读过; ⇒ 29 份判据页里有 26 份【没人跑】; ⇒ 「没人跑的闸」这条病 (ISS-388 同款) 在 HW 域至今【没有一张覆盖面清单】⇒ 板那一趟做完, 这 25 页过期了没人知道 ⇒ 板改第二次。** ★

### §0-2 · 盘面实算 (★口径全部在本文里写死·可复核★) ★

| 项 | 实算值 | 口径 | 证据 |
|---|---|---|---|
| ★**HW 域 onepass 页总数** ★ | ★**34** ★ | ★`HW/BOARD_ONEPASS_*.md` = 2 (★含本单新建的真相页★) + `HW/PCB/BOARD_ONEPASS_*.md` = 32 ★ | `[实测]` |
| 分类分布 | ★判据页 29 · 台账页 1 · 过程页 1 · SOP 3★ | ★判定规则见 §1-1★ | `[实测]` |
| ★**门禁链上的闸** ★ | ★**19** ★ | ★AST 读 `state/gate_check.py` 的 `EXTRA_GATES` + `PINNED_MD5_GATES` + `HW_PINOUT_GATE` (★不执行·不 import★) ★ | `[实测]` |
| ★**传递闭包后【在跑】的闸** ★ | ★**24** ★ | ★链上 19 + 被链上闸以 subprocess 调用的 5 道 (`HW/check_netlist_contradiction_r3.py` / `HW/check_netlist_selfconsistency.py` / `SW/tools/check_demo_panel_spec.py` / `state/check_pcb_drc.py` / `state/check_pcb_nets.py`) ★ | `[实测]` |
| ★**有在跑的闸读它的页** ★ | ★**4** ★ | ★`BOARD_ONEPASS_COMMIT_ORDER` / `MD5_LEDGER` / `PREFLIGHT` / `WORKPACKET` ★ | `[实测]` |
| ★**判据页里没人跑的** ★ | ★**26 / 29** ★ | ★T2 双向闭环判定 (★含本单自己这份真相页★) | `[实测]` |
| ★**人工签核台账** ★ | ★**不存在** ★ | ★`HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md` ★(★与 ISS-404 已签收闸的 G1 用的是同一个路径★) ⇒ ★T2 的 (b) 路是空的★ | `[实测]` |
| 板侧动作 id 总数 | ★**42** ★ | ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` (`B01_REF_SUFFIX` ~ `B42_Q1Q2_PADNET`) ★ | `[实测]` |
| 板三证 | md5 `611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime_ns `1793920037362193413` | ★开工前 / 收工前各测一次·逐字相同★ | `[实测]` |
| 三张真源表 | `HW/netlist_v1.csv` `6aee500e…` · `HW/netlist_v1_pins.csv` `9174309d…` · `HW/BOM_v1.csv` `5b999399…` | ★前后 md5 逐字相同★ | `[实测]` |

### §0-3 · ★★病根一句话 (★项目总工的判读 · 我自己复核了一遍·结论一致 + 一处修正★)★★ ★

> ★**项目总工判读**: HW 域长期执行「零挂链」纪律 ⇒ 那 19 页的判据就没有一条会在每天的门禁链里被跑到 ⇒ 「没人跑的闸」这条病在 HW 域至今没有一张覆盖面清单。
> ★**我复核后的结论**: ★**判读成立·但有两个数字要修正**★ ——
> ★**① 缺口不是 19 页, 是 26 份判据页** ★(★19 是「没有任何 HW onepass 闸在源码里引用它」的口径★; ★按本单 T2 的口径 [在跑的闸读它 或 人工签核认领它] ⇒ 26 份判据页没人跑★)
> ★**② 缺口不是「零挂链」这一个原因, 是【零挂链】+ 【人工签核台账不存在】两条原因叠加** ★ (★★本单自己新建的真相页也一样没人跑 —— 这是本单对这条规律的第 26 次自证★★) ★
> ★⇒ ★**所以修法不是一个动作, 是三个动作 (见 §4)**** ★

### §0-4 · ★两个口径的差 (★★必须说清·否则 §2 的缺口会被误读★★) ★

| 口径 | 判据 | 结果 | 谁在用 |
|---|---|---|---|
| ★**口径甲 (ISS-404 已签收闸 G1)** ★ | ★闸在不在**挂链表** 或 在不在人工签核台账★ | ★**14 道闸** 判为「没人跑」★ | ★`HW/check_onepass_gate_hook_coverage.py` ★ |
| ★**口径乙 (本单新闸 T2)** ★ | ★**在跑的闸** (链上 或 被链上闸调用) 读它 或 人工签核认领它★ | ★**26 份判据页** 判为「没人跑」★ | ★`HW/check_onepass_hw_gate_page_ledger.py` ★ |

★**口径甲是【闸的粒度】且只看 3 份作业面页 (PREFLIGHT / WORKPACKET / COMMIT_ORDER); 口径乙是【页的粒度】且覆盖全部 34 页。⇒ 两个数不可直接相加, 也不可互相替代。★★ ★

★**★口径甲自己有一处已知的粗 (★实跑实读·不是猜★)★**: ★**G1 的 14 条缺口闸里, 有 4 条其实【真的在跑】**★ ——
| 闸 | G1 判它 | 实情 | 谁在调它 |
|---|---|---|---|
| `HW/check_netlist_contradiction_r3.py` | 「不在挂链表」 | ★**在跑**★ | ★`HW/check_onepass_preflight_coverage.py` L142 `["python3", "HW/check_netlist_contradiction_r3.py"]` ★ |
| `HW/check_netlist_selfconsistency.py` | 「不在挂链表」 | ★**在跑**★ | ★`SW/tools/check_onepass_sw_sync.py` (★链上闸★) ★ |
| `state/check_pcb_drc.py` | 「不在挂链表」 | ★**在跑**★ | ★`HW/check_onepass_preflight_coverage.py` L145 `["python3", "state/check_pcb_drc.py"]` ★ |
| `state/check_pcb_nets.py` | 「不在挂链表」 | ★**在跑**★ | ★`HW/check_onepass_preflight_coverage.py` L139 `["bash", "state/pcbnew_py.sh", "state/check_pcb_nets.py"]` ★ |

★⇒ ★**这 4 条是 ISS-404 那道已签收闸的口径问题, 本单【不改它的判据】(★硬边界③★) ⇒ 只登记 + 交 main 裁 (见 §4-4)**** ★

---

## §1 · 页级定性 (★34 页逐条★) ★

### §1-1 · ★`kind` 判定规则 (★披露在先·免得有人说我事后挑口径★) ★

| kind | 定义 (★页内主体是什么★) | 本单条数 |
|---|---|---|
| ★**判据页** ★ | ★页内主体是【规范口径 / 契约 / 不变量 / 目标名单】⇒ 可据此判对错 ⇒ **受 T2 双向闭环约束** ★ | ★29 ★ |
| ★**过程页** ★ | ★页内主体是【一次调查或一次审计的经过与读数】★ | ★1 ★ |
| ★**台账页** ★ | ★页内主体是【逐条追加的登记表】★ | ★1 ★ |
| ★**SOP** ★ | ★页内主体是【人按顺序执行的步骤 + 每步期望读数 + 回滚点】★ | ★3 ★ |

★**每条登记都带 `kind_reason` (逐条写清为什么是这一类) ⇒ 分类可被 main 逐条复核。** ★
★**防「改 kind 躲开 T2」**: ★**新闸 T1 每次跑都把 5 份非判据页逐条列出来 (人眼可见) + 另算一个【对 kind 改名免疫】的兜底覆盖率 (`4/33` 份页有人在跑) ⇒ 改 kind 骗不了「有多少页没人跑」这个数。** ★

### §1-2 · ★34 页逐条登记 (★机器可判的完整表在 `HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json`★) ★

| # | 页 | kind | runner (谁在跑它) | hook_state | 过期条件对齐 | source_iss |
|--:|---|---|---|---|---|---|
| 0 | `HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER_CLOSURE.md` (★本单自己新建的真相页★) | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链 (★只有本单新闸读它, 而新闸零挂链 ⇒ 按 T2 口径不算「在跑」★)★ | 4 条 id | ISS-443 |
| 1 | `HW/BOARD_ONEPASS_S8_BASELINE_AWARE_TARGET_LIST.md` | 判据页 | ★**无人跑**★ | ★无闸读本页★ | 8 条 id | ISS-440 |
| 2 | `HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | 14 条 id | ISS-435 |
| 3 | `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_CLOSURE.md` | 判据页 | ★**无人跑**★ | ★无闸读本页★ | 10 条 id | ISS-437 |
| 4 | `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | 17 条 id | ISS-431 |
| 5 | `HW/PCB/BOARD_ONEPASS_COMMIT_ORDER.md` | 判据页 | `HW/check_onepass_commit_order.py` | 链上闸在跑 | `[0数据]` | ISS-280 |
| 6 | `HW/PCB/BOARD_ONEPASS_DEBUG_UART_SEAT_ALIGNMENT.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | 1 条 id | ISS-383 |
| 7 | `HW/PCB/BOARD_ONEPASS_DEBUG_UART_SEAT_PART_TRUTH.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-380 |
| 8 | `HW/PCB/BOARD_ONEPASS_FTS_LAND_DRILL_CHANGE.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | 1 条 id | ISS-391 |
| 9 | `HW/PCB/BOARD_ONEPASS_FTS_SINGLE_ROW_LAND_TRUTH.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-387 |
| 10 | `HW/PCB/BOARD_ONEPASS_GATE10_CONCURRENCY_SAFETY.md` | 判据页 | ★**无人跑**★ | ★无闸读本页★ | `[0数据]` | ISS-395 |
| 11 | `HW/PCB/BOARD_ONEPASS_GATE_HOOK_COVERAGE.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-404 |
| 12 | `HW/PCB/BOARD_ONEPASS_GATE_TEETH_AUDIT.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-406 |
| 13 | `HW/PCB/BOARD_ONEPASS_GENERATOR_VALUE_DRIFT.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-402 |
| 14 | `HW/PCB/BOARD_ONEPASS_JDEBUG_LAND_FIT.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-376 |
| 15 | `HW/PCB/BOARD_ONEPASS_JUART_LAND_FIT.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | 1 条 id | ISS-379 |
| 16 | `HW/PCB/BOARD_ONEPASS_MD5_LEDGER.md` | 台账页 | `HW/check_fsin_rootcause.py` + `HW/check_g1a7_selection_landed.py` + `HW/check_onepass_commit_order.py` | 链上闸在跑 | `[0数据]` | ISS-280 |
| 17 | `HW/PCB/BOARD_ONEPASS_NETLIST_ROW_FIX.md` | 判据页 | ★**无人跑**★ | ★无闸读本页★ | `[0数据]` | ISS-366 |
| 18 | `HW/PCB/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_GEOMETRY.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-425 |
| 19 | `HW/PCB/BOARD_ONEPASS_PATCH_SANDBOX_PREFLIGHT.md` | 过程页 | ★**无人跑**★ | ★闸在盘上未挂链★ | 3 条 id | ISS-414 |
| 20 | `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` | 判据页 | `HW/check_onepass_preflight_coverage.py` + `HW/check_preflight_regen_idempotent.py` + `HW/check_workpack_state_values.py` | 链上闸在跑 | ★**42 条 id (全集)**★ | ISS-277 |
| 21 | `HW/PCB/BOARD_ONEPASS_RELEASE_CHAIN_TEETH_AUDIT.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-409 |
| 22 | `HW/PCB/BOARD_ONEPASS_S10_MANIFEST_SPEC.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-281 |
| 23 | `HW/PCB/BOARD_ONEPASS_S10_SWAP_SET_TRUTH.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | 5 条 id | ISS-373 |
| 24 | `HW/PCB/BOARD_ONEPASS_S8_ARM_PRESCREEN_SOP.md` | SOP | ★**无人跑**★ | ★无闸读本页★ | `[0数据]` | ISS-417 |
| 25 | `HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-417 |
| 26 | `HW/PCB/BOARD_ONEPASS_S8_MECHANISM_ACTIONS.md` | SOP | ★**无人跑**★ | ★无闸读本页★ | `[0数据]` | ISS-334 |
| 27 | `HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_REHEARSAL.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-420 |
| 28 | `HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_SOP.md` | SOP | ★**无人跑**★ | ★无闸读本页★ | `[0数据]` | ISS-420 |
| 29 | `HW/PCB/BOARD_ONEPASS_S8_ROUTING_WORKPACKET.md` | 判据页 | ★**无人跑**★ | ★无闸读本页★ | `[0数据]` | ISS-322 |
| 30 | `HW/PCB/BOARD_ONEPASS_SEAT_PART_VERDICT_PROPAGATION.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-394 |
| 31 | `HW/PCB/BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | `[0数据]` | ISS-430 |
| 32 | `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` | 判据页 | ★**无人跑**★ | ★闸在盘上未挂链★ | 33 条 id | ISS-412 |
| 33 | `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` | 判据页 | `HW/check_fsin_rootcause.py` + `HW/check_onepass_commit_order.py` + `HW/check_onepass_preflight_coverage.py` + `HW/check_workpack_state_values.py` | 链上闸在跑 | 27 条 id | ISS-266 |

### §1-3 · ★页清单 vs 「题面说的那 19 页」(★自己复核·有出入·说清★) ★

★**题面给的 19 页 = 「在 `HW/check_onepass_*.py` + `HW/check_s8_*.py` 的源码里 grep 不到 basename」的口径。** ★
★**我本机实算的结果与题面逐字一致 (19 份·名单也一致) ★** `[实测]` ★。
★**但本单用的是更宽的口径 (全仓 HW/MECH/SW/state 的 `check_*.py` + 传递闭包) ⇒ 两者的差是这样的**: ★

| 分层 | 份数 | 含义 |
|---|---|---|
| ★**A 层 · 没有任何闸在源码里读它** ★ | ★**8** ★ | ★含 5 份判据页 + 3 份 SOP (★本单自己那份真相页不在 A 层 —— 它被本单新闸读着, 只是那道闸零挂链★) ★ |
| ★**B 层 · 有闸在源码里读它, 但那道闸不在链上** ★ | ★**22** ★ | ★判据在盘上·闸不跑⇒ 判据不会被执行 (★含本单自己那份真相页★) ★ |
| ★**C 层 · 有在跑的闸读它** ★ | ★**4** ★ | ★COMMIT_ORDER / MD5_LEDGER / PREFLIGHT / WORKPACKET★ |

★**A 层 8 份逐条**: ★`HW/BOARD_ONEPASS_S8_BASELINE_AWARE_TARGET_LIST.md` · `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_CLOSURE.md` · `HW/PCB/BOARD_ONEPASS_GATE10_CONCURRENCY_SAFETY.md` · `HW/PCB/BOARD_ONEPASS_NETLIST_ROW_FIX.md` · `HW/PCB/BOARD_ONEPASS_S8_ARM_PRESCREEN_SOP.md` · `HW/PCB/BOARD_ONEPASS_S8_MECHANISM_ACTIONS.md` · `HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_SOP.md` · `HW/PCB/BOARD_ONEPASS_S8_ROUTING_WORKPACKET.md` ★ `[实测]`

★**★注意 ★`HW/BOARD_ONEPASS_S8_BASELINE_AWARE_TARGET_LIST.md` 这一条**: ★**它自己的配套闸 `HW/check_s8_baseline_aware_gate.py` 在盘上, 但那道闸的源码里【没有出现过这份页的 basename】⇒ 闸不读页 ⇒ 页的判据没有任何机器会验** ★ `[实测]` ★
★**同理 ★`HW/PCB/BOARD_ONEPASS_NETLIST_ROW_FIX.md` ★(★它自称「+ 一条机器闸」· ★但仓内没有闸读这份页★)★ `[实测]` ★

---

## §2 · 三方闭环缺口 (★本单的主判据★) ★

### §2-1 · ★缺口清单 (★26 份判据页·逐条·机器判出来的★) ★

★**T2 判定式**: ★每份 `kind=判据页` 的页 ⇒ (a) 至少有一道【**在跑的闸**】读它 (★在跑 = 链上 或 被链上闸 subprocess 调用★) ★**或** (b) 有一条【人工签核台账】条目认领它 ⇒ ★两者都没有 = 缺口。** ★

★**(b) 路是空的**: ★`HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md` 在本机【不存在】⇒ ★**26 份缺口全部落在 (a) 路也空的一侧** ★ `[实测]` ★

| # | 缺口页 | B 层里谁读它 (★未挂链的闸★) |
|--:|---|---|
| 0 | `HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER_CLOSURE.md` (★本单自己新建的真相页★) | `HW/check_onepass_hw_gate_page_ledger.py` (★★只有本单新闸读它 —— 而新闸零挂链 ⇒ 按 T2 口径不算「在跑」⇒ 连本单自己的真相页都没人跑★★★) |
| 1 | `HW/BOARD_ONEPASS_S8_BASELINE_AWARE_TARGET_LIST.md` | ★**一个都没有** (★A 层★) |
| 2 | `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_CLOSURE.md` | ★**一个都没有** (★A 层★) |
| 3 | `HW/PCB/BOARD_ONEPASS_GATE10_CONCURRENCY_SAFETY.md` | ★**一个都没有** (★A 层★) |
| 4 | `HW/PCB/BOARD_ONEPASS_NETLIST_ROW_FIX.md` | ★**一个都没有** (★A 层★) |
| 5 | `HW/PCB/BOARD_ONEPASS_S8_ROUTING_WORKPACKET.md` | ★**一个都没有** (★A 层★) |
| 6 | `HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md` | `HW/check_onepass_boardside_action_spec.py` |
| 7 | `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` | `HW/check_onepass_boardside_universe_delta.py` |
| 8 | `HW/PCB/BOARD_ONEPASS_DEBUG_UART_SEAT_ALIGNMENT.md` | `HW/check_debug_uart_seat_alignment.py` |
| 9 | `HW/PCB/BOARD_ONEPASS_DEBUG_UART_SEAT_PART_TRUTH.md` | `HW/check_debug_uart_seat_alignment.py` / `HW/check_debug_uart_seat_truth.py` / `HW/check_seat_part_verdict_propagation.py` |
| 10 | `HW/PCB/BOARD_ONEPASS_FTS_LAND_DRILL_CHANGE.md` | `HW/check_fts_land_drill_same_batch.py` / `HW/check_fts_land_drill_same_batch_sbx.py` |
| 11 | `HW/PCB/BOARD_ONEPASS_FTS_SINGLE_ROW_LAND_TRUTH.md` | `HW/check_fts_land_drill_same_batch.py` / `HW/check_fts_single_row_land_truth.py` |
| 12 | `HW/PCB/BOARD_ONEPASS_GATE_HOOK_COVERAGE.md` | `MECH/check_mech_gate_hook_coverage.py` (★MECH 域的闸读 HW 域的页★) |
| 13 | `HW/PCB/BOARD_ONEPASS_GATE_TEETH_AUDIT.md` | `HW/check_onepass_gate_teeth.py` |
| 14 | `HW/PCB/BOARD_ONEPASS_GENERATOR_VALUE_DRIFT.md` | `HW/check_generator_value_drift_closed.py` |
| 15 | `HW/PCB/BOARD_ONEPASS_JDEBUG_LAND_FIT.md` | `HW/check_jdebug_land_fit.py` |
| 16 | `HW/PCB/BOARD_ONEPASS_JUART_LAND_FIT.md` | `HW/check_juart_land_fit.py` / `MECH/check_debug_seat_3d_fit.py` / `MECH/check_debug_seat_rework_spec.py` |
| 17 | `HW/PCB/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_GEOMETRY.md` | `HW/check_optionc_c3_som_shift_geometry.py` |
| 18 | `HW/PCB/BOARD_ONEPASS_RELEASE_CHAIN_TEETH_AUDIT.md` | `HW/check_onepass_release_chain_teeth.py` |
| 19 | `HW/PCB/BOARD_ONEPASS_S10_MANIFEST_SPEC.md` | `HW/check_onepass_s10_manifest.py` |
| 20 | `HW/PCB/BOARD_ONEPASS_S10_SWAP_SET_TRUTH.md` | `HW/check_onepass_s10_swap_set_truth.py` |
| 21 | `HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md` | `HW/check_s8_arm_geometry_prescreen.py` / `HW/check_optionc_c3_som_shift_geometry.py` |
| 22 | `HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_REHEARSAL.md` | `HW/check_s8_official_anchor_rehearsal.py` / `HW/check_optionc_c3_som_shift_geometry.py` |
| 23 | `HW/PCB/BOARD_ONEPASS_SEAT_PART_VERDICT_PROPAGATION.md` | `HW/check_seat_part_verdict_propagation.py` |
| 24 | `HW/PCB/BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT.md` | `HW/check_som_area_overlap.py` |
| 25 | `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` | `HW/check_onepass_veto_to_boardside_gap.py` / `HW/check_onepass_boardside_universe_delta.py` / `HW/check_onepass_patch_landing_gate.py` |

### §2-2 · ★★G1 / G3 两条红项的逐条登记 (★只登记 + 给修法·不改那道已签收闸的判据★) ★★

#### §2-2-1 · ★G1 红项 (★清单↔挂链 双向闭环★) — 14 条 ★

| # | 缺口闸 | 被哪几页点名 | ★本单口径下【它其实在跑吗】★ | 修法建议 (★交 main★) |
|--:|---|---|---|---|
| 1 | `HW/check_board_frame_caliber.py` | PREFLIGHT · WORKPACKET · COMMIT_ORDER | ★没跑★ | 挂链 (★板框坐标闸·投板前命门★) |
| 2 | `HW/check_iss354_manufacturability.py` | WORKPACKET | ★没跑★ | 挂链或并入 `check_iss354_mfg_closure.py` |
| 3 | `HW/check_iss354_mfg_closure.py` | PREFLIGHT · WORKPACKET | ★没跑★ | 挂链 (★可制造性·投板前命门★) |
| 4 | `HW/check_netlist_contradiction_r3.py` | PREFLIGHT · WORKPACKET | ★**在跑** (★`check_onepass_preflight_coverage.py` L142 调它★) | ★**改 G1 口径 (加「被链上闸调用也算在跑」) 或 在台账里登记「已挂链」** ★ |
| 5 | `HW/check_netlist_selfconsistency.py` | PREFLIGHT · WORKPACKET | ★**在跑** (★`SW/tools/check_onepass_sw_sync.py` 调它★) | ★同上★ |
| 6 | `HW/check_onepass_s10_manifest.py` | WORKPACKET | ★没跑★ | 挂链 (★投产包清单·投板后命门★) |
| 7 | `HW/check_part_selection_matrix.py` | PREFLIGHT · WORKPACKET | ★没跑★ | 挂链 (★选型矩阵·落表前命门★) |
| 8 | `HW/check_pcb_generator_defaults.py` | WORKPACKET | ★没跑★ | 挂链 |
| 9 | `HW/check_som_area_overlap.py` | PREFLIGHT | ★没跑★ | 挂链 (★SOM 焊盘带打架·投板前命门★) |
| 10 | `HW/check_step1_parts_spec.py` | PREFLIGHT | ★没跑★ | 挂链 (★选型落表·落表前命门★) |
| 11 | `MECH/check_onepass_mech_sync.py` | WORKPACKET | ★没跑★ | 结构侧挂链 (★MECH 域地界★) |
| 12 | `MECH/check_onepass_struct_crosscheck.py` | WORKPACKET | ★没跑★ | 结构侧挂链 (★MECH 域地界★) |
| 13 | `state/check_pcb_drc.py` | PREFLIGHT · WORKPACKET | ★**在跑** (★`check_onepass_preflight_coverage.py` L145 调它★) | ★**改 G1 口径 或 登记「已挂链」** ★ |
| 14 | `state/check_pcb_nets.py` | PREFLIGHT · WORKPACKET | ★**在跑** (★`check_onepass_preflight_coverage.py` L139 调它★) | ★**改 G1 口径 或 登记「已挂链」** ★ |

★**★G1 的口径差 (★4 条 vs 10 条★)★**: ★**G1 判 14 条「没人跑」, 其中 4 条其实在被链上闸 subprocess 调用 ⇒ 其实在跑 ⇒ G1 的真缺口是 10 条。** ★ `[实测]` ★
★**本单不改那道闸的判据 (★硬边界③★) ⇒ 只在这里逐条点名, 修法交 main (§4-4)。** ★

#### §2-2-2 · ★G3 红项 (★分类台账自洽★) — 2 条 ★

| # | 红项 | 实读逐字 | 根因 | 修法建议 (★交 main★) |
|--:|---|---|---|---|
| G3-1 | ★台账登记的闸集合 ≠ 仓内实际闸集合★ | ★「差 35 条」★ 仓内 142 道闸 · 台账只登记 107 道 · 差集 = 35 条【仓内有 · 台账无】· 反向差集 0 条 ★ | ★自 ISS-404 (11-25) 之后, 仓内新增了 35 道闸 (★★其中 1 道是本单自己新建的 `HW/check_onepass_hw_gate_page_ledger.py`★★; `check_onepass_boardside_action_spec.py` / `check_onepass_boardside_universe_delta.py` / `check_onepass_gate_teeth.py` / `check_onepass_patch_landing_gate.py` / `check_onepass_release_chain_teeth.py` / `check_onepass_veto_to_boardside_gap.py` / `check_optionc_c3_som_shift_geometry.py` / `check_s8_arm_geometry_prescreen.py` / `check_s8_baseline_aware_gate.py` / `check_s8_official_anchor_rehearsal.py` / `check_som_area_overlap.py`·★HW 12 道 + MECH 14 道 + SW 9 道★) ★ | ★**台账补登这 35 条** (★分类规则照它自己的 A>B>C>D>E 优先级派生·不许手填★) ★ |
| G3-2 | ★台账的「真漏挂名单」≠ 盘面派生值★ | ★「盘面派生有 · 台账无: `HW/check_som_area_overlap.py`」★ (★台账 13 条 · 盘面派生 14 条★) | ★`check_som_area_overlap.py` 是 ISS-430 (11-30) 新增的闸, 台账没同步 ★ | ★**台账真漏挂名单补这一条** ★ |

★**★这两条红项 = 【闸侧台账自己已经过期了 33 道闸】⇒ 这就是「零挂链」纪律的代价: 台账不更新, 没人提醒。** ★

### §2-3 · ★G1 ↔ T2 的对账 (★同一件事两处口径·必须同时说清★) ★

★**关键事实**: ★**PREFLIGHT / WORKPACKET / COMMIT_ORDER 这 3 份页, 在 T2 口径下【有人跑】(★它们自己被链上闸读★), 同时在 G1 口径下【它们点名的 14 道闸里有 12 道没挂链】。⇒ 「有人跑」与「闸不全」是两件事, 不许只说一半。** ★

★**新闸 T3c 把这一层做成机器判据**: ★每份页的 `partial_coverage` 字段 = (有人在跑) AND (G1 说它有缺口闸) ⇒ 登记册必须与盘面逐字一致, 不一致判红。** ★
★**当前 3 份页的 `partial_coverage` = true** ★ `[实测]` ★

| 页 | T2: 有人在跑? | G1: 点名的闸里有几条没挂链 | `partial_coverage` |
|---|---|---|---|
| `BOARD_ONEPASS_COMMIT_ORDER.md` | ★是★ | ★1 条 (`check_board_frame_caliber`)★ | ★true★ |
| `BOARD_ONEPASS_PREFLIGHT.md` | ★是★ | ★9 条★ | ★true★ |
| `BOARD_ONEPASS_WORKPACKET.md` | ★是★ | ★12 条★ | ★true★ |
| 其余 30 份 | ★否 (或 台账页 / SOP)★ | ★0 条★ | ★false★ |

---

## §3 · 过期条件 (★板那一趟的哪一步会让它过期★) ★

### §3-1 · 口径

★**对齐口径 = `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 里的 42 条板侧动作 id (`B01_REF_SUFFIX` ~ `B42_Q1Q2_PADNET`)**, ★**唯一来源, 不许另立** ★ `[实测]` ★
★**每份判据页的 `expire_condition` 必须二选一**: ★**(甲)** 引用 ≥1 条该页正文里真实出现的 B-id (★并说明落地哪几条会让它过期★) ★**(乙)** 写 `[0数据]` + 实质理由 (★对齐不上就不许猜★) ★
★**新闸 T4 逐条机器判**: ★引用了 42 条里不存在的 id ⇒ 红; ★页正文含 B-id 但过期条件一条没引用 ⇒ 红; ★页正文含 B-id 却写 `[0数据]` ⇒ 红; ★页正文不含 B-id 却没写 `[0数据]` ⇒ 红; ★`[0数据]` 没实质理由 ⇒ 红。** ★

### §3-2 · ★对齐结果 (★29 份判据页★) ★

| 分档 | 份数 | 逐条 |
|---|--:|---|
| ★**甲档 · 对齐到具体 B-id** ★ | ★**12** ★ | ★`HW_GATE_PAGE_LEDGER_CLOSURE` (★本单自己的真相页·4★) · `S8_BASELINE_AWARE_TARGET_LIST` (8) · `BOARDSIDE_ACTION_SPEC` (14) · `BOARDSIDE_UNIVERSE_CLOSURE` (10) · `BOARDSIDE_UNIVERSE_DELTA` (17) · `DEBUG_UART_SEAT_ALIGNMENT` (1) · `FTS_LAND_DRILL_CHANGE` (1) · `JUART_LAND_FIT` (1) · `PREFLIGHT` (42) · `S10_SWAP_SET_TRUTH` (5) · `VETO_TO_BOARDSIDE_GAP_AUDIT` (33) · `WORKPACKET` (27) ★ |
| ★**乙档 · `[0数据]` + 理由** ★ | ★**17** ★ | ★`COMMIT_ORDER` · `DEBUG_UART_SEAT_PART_TRUTH` · `FTS_SINGLE_ROW_LAND_TRUTH` · `GATE10_CONCURRENCY_SAFETY` · `GATE_HOOK_COVERAGE` · `GATE_TEETH_AUDIT` · `GENERATOR_VALUE_DRIFT` · `JDEBUG_LAND_FIT` · `NETLIST_ROW_FIX` · `OPTIONC_C3_SOM_SHIFT_GEOMETRY` · `RELEASE_CHAIN_TEETH_AUDIT` · `S10_MANIFEST_SPEC` · `S8_GEOMETRY_PRESCREEN` · `S8_OFFICIAL_ANCHOR_REHEARSAL` · `S8_ROUTING_WORKPACKET` · `SEAT_PART_VERDICT_PROPAGATION` · `SOM_AREA_OVERLAP_AUDIT` ★ |

### §3-3 · ★★乙档里最要紧的两条 (★判读·[推算]·已标★) ★★

★**① `HW/PCB/BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT.md`**: ★它通篇不写 B-id, 但它判的正是 `TP_CSI_*` 焊盘带 × `SOM_AREA` 真源框的打架 ⇒ ★**板那一趟落地 `B37_TP_CSI_RELOC` ⇒ 本页实算的 overlap 读数就过期** ★ `[推算]` ★
★⇒ ★**它不是「不过期」, 是「过期了机器不会响」** ⇒ ★**这是本单最该被优先挂上/签核的一条 (★见 §4-3 建议甲★) ★**

★**② `HW/PCB/BOARD_ONEPASS_S8_ROUTING_WORKPACKET.md`**: ★它判 S8 布线归零 (unc 45 → 0) ⇒ ★**板那一趟落地 `B25_UNCONNECTED` 一族 ⇒ 本页的死因登记与可布性判定就要重出** ★ `[推算]` ★
★⇒ ★**它同时是 A 层 (没有任何闸读它) ⇒ 双重危险: 没人跑 + 没人知道它过期** ★

---

## §4 · 修法建议 (★全部交 main · 一件不代拍★) ★

★**★以下全部是【建议】, 不是决定。挂不挂链 / 签不签核 / 拍哪一条, 都是 main 与老板的地界。** ★

### §4-1 · 建议甲 (★性价比最高·建议 main 第一件就裁★): 建「人工签核台账」页

★**动作**: ★新建 `HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md` (★路径【不是我编的】—— ★**ISS-404 那道已签收闸的 G1 早就在找这个文件**, 它当前不存在 ⇒ G1 现在打「人工签核台账不存在 ⇒ 那一路为空」★) ★
★**为什么这一件顶两件**: ★**① 它把本单 T2 的 (b) 路打开 ⇒ 26 份缺口里, 只要有一份被签核, 那份就从缺口变成「有人认领」; ② 它同时把 ISS-404 那道闸的 G1 也救了 (它认这个路径) ⇒ 两道闸同时受益** ★
★**成本**: ★**一份表格页 + 谁签 / 什么时候签 / 读数多少** ★
★**建议 main 裁的点**: ★**签核台账的粒度 = 按【页】签还是按【闸】签? (★建议按页签, 因为本单的判据是页级★)** ★

### §4-2 · 建议乙: 把「B 层 22 份」的闸挂链 (★分级·建议先挂投板命门那几道★)

★**建议挂链顺序 (★按投板前/后命门分档·建议不是结论★)**:

| 档 | 闸 | 覆盖的判据页 | 建议 |
|---|---|---|---|
| ★投板前命门★ | `HW/check_board_frame_caliber.py` | PREFLIGHT · WORKPACKET · COMMIT_ORDER | ★建议挂★ |
| ★投板前命门★ | `HW/check_iss354_mfg_closure.py` | PREFLIGHT · WORKPACKET | ★建议挂★ |
| ★投板前命门★ | `HW/check_som_area_overlap.py` | PREFLIGHT | ★建议挂★ (★同时补进 ISS-404 台账的真漏挂名单·解 G3-2★) ★ |
| ★落表前命门★ | `HW/check_part_selection_matrix.py` · `HW/check_step1_parts_spec.py` | PREFLIGHT · WORKPACKET | ★建议挂★ |
| ★投板后命门★ | `HW/check_onepass_s10_manifest.py` | WORKPACKET | ★建议挂★ |
| ★其余 B 层闸★ | 15 道 | 各自覆盖的页 | ★**逐道实跑一遍看 rc, 红的先修红再挂** (★红线: 挂一条红的进链 ⇒ 门禁链当场红 ⇒ 真红被淹没 ⇒ 这是 ISS-388 教训的反面★) ★ |

### §4-3 · 建议丙: A 层 8 份 (★5 判据页 + 3 SOP★) 怎么办 —— 三选一, 建议 main 逐条裁

★**① `HW/PCB/BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT.md`** (★判据页 · A 层 · 绑 `B37`★) ⇒ ★**建议: 优先挂 `check_som_area_overlap.py` (它已经在盘上·它读的是本页) ⇒ 一挂就闭环** ★
★**② `HW/PCB/BOARD_ONEPASS_S8_ROUTING_WORKPACKET.md`** (★判据页 · A 层 · 绑 unc 归零★) ⇒ ★**建议: 要么配一道新闸读它, 要么把它的判据并进 `BOARD_ONEPASS_WORKPACKET.md` (已在跑) ★**
★**③ `HW/BOARD_ONEPASS_S8_BASELINE_AWARE_TARGET_LIST.md`** (★判据页 · A 层★) ⇒ ★**建议: 让 `HW/check_s8_baseline_aware_gate.py` 在源码里显式引用这份页 (★现在它不引用★) ⇒ 判据页与闸对上** ★
★**④ `HW/PCB/BOARD_ONEPASS_NETLIST_ROW_FIX.md`** (★判据页 · A 层★) ⇒ ★**建议: 同上, 找一道网表闸引用它 (★它自称「+ 一条机器闸」, 但仓内没有闸读它★) ★**
★**⑤ `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_CLOSURE.md`** (★判据页 · A 层★) ⇒ ★**建议: 让 `HW/check_onepass_boardside_universe_delta.py` 引用它 (★该闸已读同族的 DELTA 页★) ★**
★**⑥ `HW/PCB/BOARD_ONEPASS_GATE10_CONCURRENCY_SAFETY.md`** (★判据页 · A 层★) ⇒ ★**建议: 签核 (★它讲的是「并发假红」这件事本身, 不是板面判据 ⇒ 人工签核更合适★) ★**
★**⑦⑧ 三份 SOP** ⇒ ★**建议: 归到人工签核台账 (★SOP 本来就是人按顺序执行的东西, 不必配机器闸★) ★**

### §4-4 · 建议丁: ISS-404 那道已签收闸的口径差 (★本单只登记·不改它★)

★**事实**: ★G1 判 14 条「没人跑」, 其中 ★**4 条其实在被链上闸 subprocess 调用**★ (§0-4) ★
★**两条修法 (★建议 main 选一条·本单不代拍★)**:
- ★**修法 1 (推荐·不动已签收闸的判据)**: ★**在 ISS-404 的分类台账里把这 4 条登记进 `must_hook_missing` 之外的状态 / 或登记成「已挂链」** ⇒ ★**零改判据·只改台账⇒ 那道闸的 G5 语义 (「本闸自身」行) 也天然支持这种翻面★ ★
- ★**修法 2 (动判据·要 main 批)**: ★**在 G1 的口径里加一条「被链上闸以 subprocess 调用 ⇒ 算在跑」** ⇒ ★**这是改一道已签收闸的判据 ⇒ 本单硬边界③不许干 ⇒ 交 main** ★

### §4-5 · 建议戊: 本单这道新闸挂不挂链 (★★建议: 先裁 §4-1 再挂★)

★**新闸 `HW/check_onepass_hw_gate_page_ledger.py` 的形态**: ★**裸跑 rc=1 并逐条点名 26 份缺口页** (★红的是现状·不是闸坏了★); ★`--selftest` rc=0 末行 `ALL TESTS PASS` (★13 条反向用例全抓到★) ★
★**★建议 main: 【先建人工签核台账 + 先挂 §4-2 那几道命门闸, 再考虑挂本闸】★★**
★**理由 (★ISS-388 的教训要反过来用★)**: ★**零挂链的闸 = 没人跑的闸; 挂了就一直红的闸 = 没人看的闸。⇒ 现在挂上去, 门禁链当场红 25 条 ⇒ 真红被淹没 ⇒ 反而更没人看。⇒ 先把缺口削到能看, 再挂。** ★
★**★若 main 决定挂**: ★**只需两处, 闸脚本一个字节都不用改** ★ —— ★**① 把登记册 `chain.self.hook_status` 改成「已挂链」; ② 把本闸加进 `state/gate_check.py`** ⇒ ★**本闸的 T5 会自动从「期望 grep=0」翻成「期望 grep≥1」** ★

### §4-6 · ★本单【没做】的 (按纪律写清·不留半份) ★

★**没有替 main 挂链** · ★**没有替 main 建人工签核台账页** (★只建议·不代建·因为签核台账要谁来签是 main 的事★) · ★**没有替 main 裁那 26 份缺口页是「挂链」还是「签核」还是「并页」** · ★**没有改任何既有闸的判据** · ★**没有改任何既有页的正文** · ★**没有拍板框三选一 / optionC 四杠杆 / 那 8 条座体口径 / 18-25 件增删** (★登记册 `open_decisions` 四条全部标「待 main 拍」·新闸 T5 机器校验「不许出现已拍」★) · ★**没有自签** (★`state/issue_log.yaml` 一个字节没动★) · ★**没有外发** (★零邮件·零询价·零问询★) ★

---

## §5 · 自证 (★命令 + 逐字输出·全量在 `logs/iss443/`★) ★

### §5-1 · 零写板 / 零落表 (★开工前与收工前各测一次·逐字相同★) ★

```
$ python3 HW/check_onepass_hw_gate_page_ledger.py
...
  OK   T5 边界自证 (★零写板 · 零落表 · 零挂链 · 零改既有闸 · 未代拍★)
     ✔ 板三证逐字未变 (md5=611b869e13518c3c023fb178f91a0075 size=4940213 mtime_ns=1793920037362193413)
     ✔ HW/BOM_v1.csv md5 未变 (5b9993992405904a60ac96a020b375d8)
     ✔ HW/netlist_v1.csv md5 未变 (6aee500e60ba0732f83a9cf557ba90ab)
     ✔ HW/netlist_v1_pins.csv md5 未变 (9174309df1ec9411ac8e8d9e80ee386a)
     ✔ 本闸名在 gate_check.py 里的行数 = 0 (★零挂链·登记册状态 = 待 main 挂链★)
     ✔ 既有闸 HW/check_onepass_boardside_universe_delta.py md5 未变
     ✔ 既有闸 HW/check_onepass_gate_hook_coverage.py md5 未变
     ✔ 既有闸 HW/check_onepass_gate_teeth.py md5 未变
     ✔ 既有闸 HW/check_onepass_preflight_coverage.py md5 未变
     ✔ 既有闸 HW/check_onepass_release_chain_teeth.py md5 未变
     ✔ 4 条待拍项 (板框三选一 / optionC 四杠杆 / 8 条座体口径 / 18-25 件增删) 全部登记为待拍 ⇒ 未代拍
```

### §5-2 · 新闸的裸跑口径 (★红的是现状·不是闸坏了★) ★

★**裸跑 rc=1**, ★**红的是现状, 不是闸故障** ★ —— ★**T1 / T3 / T4 / T5 全绿; 只有 T2 红**, ★T2 红的内容 = ★**HW 域 26 份判据页【既没有在跑的闸读它, 也没有人工签核台账认领它】** ★ `[实测]` ★
★**T1 额外含一条【强制复审】机制**: ★**登记册里每页记的 md5 必须与盘面逐字相同 ⇒ 页一被改, 本闸立刻转红 ⇒ 登记册不可能静默过期**★ ★`[实测]`★
★**⇒ 这 26 条就是「没人跑的闸」在 HW 域的覆盖面版 ⇒ 板那一趟做完, 它们过期了没有任何机器会响。** ★

### §5-3 · 反向用例 (★正向 1 条 + 反向 14 条 = 15 条·末行 `ALL TESTS PASS`★)

| # | 用例 | 判据 |
|--:|---|---|
| ① | 登记册漏登记一份判据页 | T1 红 |
| ② | ★**「只登记判据页」: 把台账页 + SOP 页从登记册里删掉** ★ | ★T1 红★ |
| ③ | ★**「只登记不判」: runner 写一道【并不读本页】的闸** ★ | ★T2 红★ |
| ④ | ★**「全都豁免」的空壳登记 (照 ISS-442 R7 的思路·不抄它代码)** ★ | ★T2 红★ |
| ⑤ | 过期条件写成空壳 `[0数据]` (没理由) | T4 红 |
| ⑥ | 过期条件引用 42 条里【不存在】的 id | T4 红 |
| ⑦ | 闸侧 G1 缺口漏登记一条 | T3 红 |
| ⑧ | 逐页 `gap_gates` 与 G1 派生对不上 | T3 红 |
| ⑨ | 板被改一个字节 | T5 红 |
| ⑩ | 本闸被挂进链但登记册仍写「待 main 挂链」 | T5 红 |
| ⑪ | 登记册把待拍项写成「已拍」 | T5 红 |
| ⑫ | 登记册有【空壳登记】(缺必填字段) | T1 红 |
| ⑬ | 把判据页标成「人工签核」但签核台账不存在 | T2 红 |
| ⑭ | ★**在册的那份页被改了一个字节** ★ | ★T1 红 (★登记的 md5 与盘面逐字对不上 ⇒ 强制复审·防静默过期★) ★ |

★**沙盒在 `tmp/iss443/` (★项目盘内·不写 /tmp★); 真件一个字节都没碰 (★§5-1 双证★)。** ★

### §5-4 · 留证清单 (`logs/iss443/`)

| 文件 | 内容 |
|---|---|
| `before_baseline.txt` | ★开工前: 板三证 + 三张真源表 md5 + 5 道既有闸 md5 + 零挂链 grep★ |
| `baseline_hook_coverage.txt` | ★ISS-404 已签收闸的裸跑逐字输出 (★G1 14 条 + G3 2 条的原始出处★) ★ |
| `gate_bare_run.txt` | ★本单新闸的裸跑逐字输出 (★rc=1·T2 红 25 条★) ★ |
| `gate_selftest.txt` | ★本单新闸 `--selftest` 的逐字输出 (★末行 `ALL TESTS PASS`★) ★ |
| `gate_selftest_rc.txt` / `gate_bare_rc.txt` | ★两条命令的 rc ★ |
| `after_baseline.txt` | ★收工前: 与开工前逐字对照★ |
| `baseline_diff.txt` | ★开工前 vs 收工前逐字 diff (★diff 无输出 = 前后逐字相同★) ★ |
| `merge_and_gate_check.txt` | ★`state/merge.py` + `state/gate_check.py` 的逐字输出★ |
| `merge_out.txt` / `gate_check_out.txt` | ★上面那条的拆件 (★交卷页 §B6-4 / §B6-5 引用★) ★ |
| `placeholders.txt` | ★占位符自检的逐字输出★ |
| `baseline_diff.txt` | ★开工前 vs 收工前的指纹逐字 diff (★diff 无输出 = 前后逐字相同★) ★ |
| `existing_gates_rc.txt` | ★4 道既有红闸的 rc (★本单【没有】把它们调绿·也没有调得更红★) ★ |

### §5-5 · 证据分级总表

| 结论 | 等级 | 出处 |
|---|---|---|
| HW 域 34 份 onepass 页 · 判据页 29 份 | `[实测]` | `HW/check_onepass_hw_gate_page_ledger.py` T1 · `logs/iss443/gate_bare_run.txt` |
| ★**26 份判据页既没有在跑的闸读它, 也没有人工签核认领它** ★ | ★`[实测]`★ | ★同上 T2 · `logs/iss443/gate_bare_run.txt` ★ |
| 链上 19 道闸 + 传递闭包 24 道 | `[实测]` | 同上 T2 的「盘面」行 |
| 人工签核台账不存在 | `[实测]` | 同上 T2 的「盘面」行 · ISS-404 闸的「ℹ️ 人工签核台账 … 不存在」 |
| G1 的 14 条缺口闸 (含点名页) | `[实测]` | `logs/iss443/baseline_hook_coverage.txt` |
| G3 的 2 条红项 + 33 条差集 | `[实测]` | 同上 |
| ★**G1 的 14 条里有 4 条其实在被链上闸调用** ★ | ★`[实测]`★ | ★`HW/check_onepass_preflight_coverage.py` L139/L142/L145 逐字 + `SW/tools/check_onepass_sw_sync.py` ★ |
| 42 条板侧动作 id | `[实测]` | `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` |
| 12 份判据页对齐到 B-id / 17 份写 `[0数据]`+理由 | `[实测]` | 登记册 `entries[].expire_condition` |
| ★**`SOM_AREA_OVERLAP_AUDIT` 过期条件绑 `B37_TP_CSI_RELOC`** ★ | ★`[推算]`★ | ★页正文无 B-id ⇒ 按内容推定 ★ |
| ★**`S8_ROUTING_WORKPACKET` 过期条件绑 `B25_UNCONNECTED` 一族** ★ | ★`[推算]`★ | ★同上 ★ |
| 板三证 / 三表 md5 / 5 道既有闸 md5 前后逐字相同 | `[实测]` | `logs/iss443/before_baseline.txt` vs `logs/iss443/after_baseline.txt` |
| ★**外部数据 (原厂 land 绝对尺寸 / 板厂工艺 / 原厂件图)** ★ | ★`[0数据]`★ | ★**本单零外网检索·这些数据本单不需要 ⇒ 不编** ★ |
| ★板框三选一 / optionC 四杠杆 / 8 条座体口径 / 18-25 件增删 ★ | ★**不代拍**★ | ★登记册 `open_decisions` 四条「待 main 拍」·新闸 T5 机器校验★ |
