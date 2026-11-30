# ISS-443 · hw-lead · 「板那一趟」HW 侧【闸 · 页 · 挂链台账】三方闭环清账 + 漏项闸 (★纯查证 + 纯分析 + 新建真相页 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 未代拍★)

【项目总工派活 · 队列自动派活 · 闭环 ISS-443】你是 **硬件总工 (hw-lead)**。

★★【★★★ 本单是什么 / 不是什么 ★★★】★★
★**本单 = 把「HW 域到底有多少页、其中多少页的判据真有人在跑」这件事从「没人说得清」变成「机器可判 + 有登记册」** ★
★**本单【不是】= 改板 / 改网表 / 落表 / 改任何既有闸的判据 / 挂链 / 代老板拍板** ★

## ★0 · 本单的全部依据 (★项目总工本机实跑, 零抄任何 agent 报告★) ★

★**① HW 域 onepass 页共 33 个** (★`HW/BOARD_ONEPASS_*.md` = 1 + `HW/PCB/BOARD_ONEPASS_*.md` = 32★) ★
★**② 其中 19 个不被任何 HW onepass 闸引用** (★项目总工本机实算: 逐页取 basename, 在 `HW/check_onepass_*.py` + `HW/check_s8_*.py` 全部源码里 grep, 命中 = 0★) ★
★**那 19 个 (★逐个列名★)**:
★`HW/BOARD_ONEPASS_S8_BASELINE_AWARE_TARGET_LIST.md` · `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_CLOSURE.md` · `HW/PCB/BOARD_ONEPASS_DEBUG_UART_SEAT_ALIGNMENT.md` · `HW/PCB/BOARD_ONEPASS_DEBUG_UART_SEAT_PART_TRUTH.md` · `HW/PCB/BOARD_ONEPASS_FTS_LAND_DRILL_CHANGE.md` · `HW/PCB/BOARD_ONEPASS_FTS_SINGLE_ROW_LAND_TRUTH.md` · `HW/PCB/BOARD_ONEPASS_GATE10_CONCURRENCY_SAFETY.md` · `HW/PCB/BOARD_ONEPASS_GATE_HOOK_COVERAGE.md` · `HW/PCB/BOARD_ONEPASS_GENERATOR_VALUE_DRIFT.md` · `HW/PCB/BOARD_ONEPASS_JDEBUG_LAND_FIT.md` · `HW/PCB/BOARD_ONEPASS_JUART_LAND_FIT.md` · `HW/PCB/BOARD_ONEPASS_NETLIST_ROW_FIX.md` · `HW/PCB/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_GEOMETRY.md` · `HW/PCB/BOARD_ONEPASS_S8_ARM_PRESCREEN_SOP.md` · `HW/PCB/BOARD_ONEPASS_S8_MECHANISM_ACTIONS.md` · `HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_SOP.md` · `HW/PCB/BOARD_ONEPASS_S8_ROUTING_WORKPACKET.md` · `HW/PCB/BOARD_ONEPASS_SEAT_PART_VERDICT_PROPAGATION.md` · `HW/PCB/BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT.md` ★
★**③ ★★`HW/check_onepass_gate_hook_coverage.py` 现在 rc=1** (★项目总工本机实跑, 红项逐字★)**:
★★ · **G1 红**: 「页面点名的闸必须在【挂链表】或【人工签核台账】」 ⇒ **双向闭环有缺口** ★
★★ · **G3 红**: 「分类台账自洽 (每道闸有且只有一个归属 · 本闸自己也要登记)」 ⇒ **分类台账不自洽** ★
★**④ 另外两道 HW 闸今天也红** (★项目总工本机实跑 rc★): `HW/check_onepass_gate_teeth.py` rc=1 · `HW/check_onepass_release_chain_teeth.py` rc=1 · `HW/check_s8_arm_geometry_prescreen.py` rc=1 · `HW/check_s8_official_anchor_rehearsal.py` rc=1 ★
★**⑤ ★★本单的病根一句话 (★项目总工的判读, 你要自己复核一遍★)★★**: **HW 域长期执行「零挂链」纪律 (新闸一律不挂进 `state/gate_check.py`) ⇒ 那 19 个页的判据【就没有一条会在每天的门禁链里被跑到】⇒ 「没人跑的闸」这条病 (ISS-388 同款) 在 HW 域至今【没有一张覆盖面清单】⇒ 板那一趟做完, 这些页过期了没人知道 ⇒ 板改第二次** ★ ★

## ★1 · 你要交的东西 (★五件, 路径固定, 别自己改名★) ★

| 件 | 路径 | 性质 |
|---|---|---|
| 真相页 | ★新建★ `HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER_CLOSURE.md` | ★§0 依据 + §1 页级定性 + §2 三方闭环缺口 + §3 过期条件 + §4 修法建议 (交 main) + §5 自证★ |
| 页级登记册 | ★新建★ `HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json` | ★每页一条: `path` / `mtime` / `md5` / `kind`(判据页\|过程页\|台账页\|SOP) / `runner`(谁在跑它: 闸名 \| `人工签核` \| `无人跑`) / `hook_state` / `expire_condition` / `evidence`(证据等级) / `source_iss`★ |
| 新机器闸 | ★新建★ `HW/check_onepass_hw_gate_page_ledger.py` | ★**只读** · 支持 `--selftest` (★末行必须逐字 `ALL TESTS PASS`★) · 裸跑 rc 口径自己说清 (★红的是现状还是闸坏了, 逐条写明★)★ |
| 交卷页 | ★新建★ `HANDOFF/2026-11-30_hw-lead_ISS443_闸页台账三方闭环.md` | ★B0~B6 七块 (★B0 交付清单 · B1 结论 · B2 验收自评 · B3 证据分级 · B4 interface_claims · B5 未决项 · B6 自证命令 + 逐字输出★)★ |
| 自有分片 | `state/fragments/hw.yaml` | ★**必须走 `python3 state/frag_write.py`** (★禁止 `open(p,"w")`★) · key 用 `iss443_` 前缀 · 命中数 ≥ 5★ |
| 留证 | `logs/iss443/` | ★沙盒 + 逐条命令的逐字输出★ |

## ★2 · 新闸必须机器可判的五条 (★判定方向不许写反★) ★

★**T1 · 页清单完整性**: ★HW 域 33 个 onepass 页 (★实算口径: `HW/BOARD_ONEPASS_*.md` + `HW/PCB/BOARD_ONEPASS_*.md`★) 必须 **100%** 出现在登记册里 ⇒ 漏 1 条判红 ⇒ ★**不许用「只登记判据页」的方式绕过** (★全部都要登记, 分类放 `kind` 里★)★ ★
★**T2 · ★★双向闭环 (★本单的主判据★)★★**: ★登记册里每条 `kind=判据页` 的页, 必须同时满足: **(a) 至少有一道【真的在跑的闸】会读它** (★跑 = 被 `state/gate_check.py` 的链或被另一道被链上的闸调用; ★「只存在于源码里但没被链上」不算在跑★) **或 (b) 有一条【人工签核台账】条目认领它** ⇒ ★两者都没有 ⇒ 判红 ⇒ ★**这一条就是「没人跑的闸」在 HW 域的覆盖面版** ★ ★
★**T3 · 闸侧闭环**: ★把 `HW/check_onepass_gate_hook_coverage.py` 的 G1 / G3 两条红项**逐条点名**登记 (★不许改那道已签收闸的判据, 只登记 + 给修法★) ⇒ ★**G1 的缺口条目必须与 T2 的缺口条目对账** (★同一件事两处口径不一致 ⇒ 判红★)★ ★
★**T4 · 过期条件**: ★每条 `kind=判据页` 的页要写「板那一趟的哪一步会让它过期」⇒ ★对齐口径 = `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 里的 42 条板侧动作 id (★`B01_REF_SUFFIX` ~ `B42_Q1Q2_PADNET`★) ⇒ ★**对齐不上的写 `[0数据]` + 理由, 不许猜** ★ ★
★**T5 · 边界自证**: ★零写板 (★板三证 md5 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / mtime ns `1793920037362193413` 前后逐字未变★) · 零落表 (★网表/脚表/BOM 三张真源表 md5 未变★) · 零挂链 (★`grep -c check_onepass_hw_gate_page_ledger state/gate_check.py` = 0★) · 零改既有闸判据 · 未代拍★ ★

★**反向用例要求**: ★`--selftest` 至少 **6 条**反向用例, 每条都要真能把它打红 (★★含至少 2 条针对「只登记不判」和「豁免名单写成空壳」的用例 —— ★ISS-442 那道闸的 R7「全都豁免的空壳登记 ⇒ 判红」就是好范例, 可以照抄那条的思路, 但不许抄它的代码★)★ ★

## ★3 · 硬边界 (★违反即本单作废★) ★

★**① 零写板** (★板只改一次★) · ★**② 零落表** (★不动网表/脚表/BOM 真源★) · ★**③ 零改既有闸的判据** (★`HW/check_onepass_gate_hook_coverage.py` / `HW/check_onepass_gate_teeth.py` / `HW/check_onepass_release_chain_teeth.py` / `HW/check_onepass_preflight_coverage.py` / `HW/check_onepass_boardside_universe_delta.py` 等一律不许动★) · ★**④ 零挂链** (★挂不挂链是 main 的地界★) · ★**⑤ 未代拍** (★板框三选一 / optionC 四杠杆 / 那 8 条座体口径 / 18-25 件增删, 一件不许代拍 ⇒ 只出建议交 main★) · ★**⑥ 零外发** (★不许发任何邮件/询价/问询/采购; 缺口一律【自己网上查】+ 标证据等级 + 查不到写降级方案★) · ★**⑦ 只写本单允许的文件** (★不许碰 `MECH/` / `SW/` / `state/fragments/` 里别人的分片 / 不许碰 `state/issue_log.yaml` / `state/gate_check.py`★) · ★**⑧ 不自签** (★签收是 main 的地界★) ★

## ★4 · 交卷前必须跑并把逐字输出贴进交卷页 (★缺一条 = 交卷不齐★) ★

```bash
python3 HW/check_onepass_hw_gate_page_ledger.py --selftest     # 末行必须逐字 ALL TESTS PASS
python3 HW/check_onepass_hw_gate_page_ledger.py                 # 裸跑, 逐条说明红的是现状还是闸坏了
python3 state/check_report_placeholders.py HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER_CLOSURE.md HANDOFF/2026-11-30_hw-lead_ISS443_闸页台账三方闭环.md   # rc=0
python3 state/merge.py                                            # rc=0
python3 state/gate_check.py                                       # rc=0 且 Q1 18/18
```

★**★写分片必须用 `python3 state/frag_write.py` (禁止 `open(p,"w")`)★** · ★**证据分级固定用 `[官网]` / `[实测]` / `[媒体]` / `[推算]` / `[0数据]`★** · ★**不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有「批一句可以发」这个选项★** · ★**交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18) 并把输出贴进回复★**

## ★5 · 主线口径 (★必读, 一件不许违反★) ★

★**主线 = 绘制 PCB 图 (★老板 2026-11-17 00:43 指令★) ⇒ PCB 布线/布局类活现在【可派】** ★
★**但「板只改一次」铁律仍在: 所有会改板的动作必须一次做完 (位号改名 + 板侧同步 B-1~B42 + 布局修正 + 布线 45→0 + Gerber/投产包重出 同一趟做完)** ★
★**⇒ 本单 = 纪律 ① 的【纯查证 / 作业包 / 新建真相页 + 新建机器闸】类 ⇒ 零写板 ⇒ 合纪律** ★
★**⇒ 本单绝对不许去动板** ★
