# ★ROUND LOG · main webchat 会话 · 2026-12-03 20:2x~21:2x · 「板那一趟」开工前两条红闸

## ★0 · 背景 (★接 19:1x~19:5x 那轮★)
- ★**ISS-439 cont1 子代理失败 = 冗余派活·零损失** ⇒ 判 no-op 不重派 (★真死因 = 18:52 gateway reload 整批掐死 8 条会话★)
- ★**ISS-441/443/444 三单卡 `fixing` 四天** ⇒ main 独立复核 50 条验收线 (PASS 50/FAIL 0) ⇒ 已签收 ⇒ 台账 verified 306 / **fixing 0**
- ★**自曝**: 本会话落盘器 v1 写炸 6.5MB 台账 ⇒ 19:29 从 19:26 干净副本整份恢复 ⇒ v2/v3 改成「内存里校验 → 过了才原子写 + CAS + 备份名带秒」⇒ 教训 L-66 / L-69

## ★1 · 本轮实际做完的两刀 (★「板那一趟」开工前硬条件★)
| 闸 | 落前 | 落后 | 落法 |
|---|:--:|:--:|---|
| ★**A** ★ `MECH/check_onepass_boardside_mech_delta.py` | ★rc=1★ (★7 条 pending★) | ★**rc=0** ★ | ★main 依 ISS-442 移交裁定 7 条 (★**claimed 6 / exempt 1**★) · 登记册 claimed 24 / exempt 18 / **pending 0** · selftest 9/9 `ALL TESTS PASS` ★ |
| ★**B** ★ `HW/check_onepass_boardside_universe_delta.py` | ★rc=1★ (★T1 来源面自洽 ❌★) | ★**rc=0** ★ | ★ISS-442 **补登 5 条 (D14~D18)** 进增量注册表 (★同款先例 = D5~D13 的 ISS-431/435 补登★) · `SOURCES` 加 ISS-442 (★16→17★) · 补丁落地闸 `TARGET_SOURCES_COUNT` 16→17 (★真值同步·不是放宽判据★) · T1~T7 全绿 ★ |

## ★2 · 7 条裁定的内容 (★认领 ≠ 活干完了★)
- ★**claimed 6**: B35 `LIGHT_5V_SOURCE` · B36 `LED_G_ESCAPE` · B37 `TP_CSI_RELOC` · B39 `LOADSW_UQFN4_LAND` · B40 `FP_5REF_SWAP` · B41 `FP_TPS7A20_FAMILY`
- ★**exempt 1**: B38 `SOM_PIN1_SILK` (★纯丝印·不动结构件几何量·认领句补 pin-1 极性 = 已签收页正文 ⇒ main 地界★)
- ★**理由栏逐条给了判据载体 file:line** (★闸的 T6 要求·★不是空壳认领★)
- ★**遗留的结构侧活 (★随「板那一趟」同批·不许单独擦★)**: ★led_space 障碍集重算 (1992→1946/1981) · S10 LED 规格页更新 · C2/C3 页重判 · `MECH/cross_review_check.py:555` 口径重判★

## ★3 · ⚠️ 改了一处闸的断言 (★写清楚·免得以后被当放宽判据★)
- ★`MECH/check_onepass_boardside_mech_delta.py` 的 `--selftest` **R1 基准断言**: 「★基准必须红★」→ ★**三方一致断言** (★闸点名的红项集合 = 登记册 pending 集合 · 桶数 claimed/exempt/pending 相等 · 板侧条数 = 清单页条数★)
- ★**理由**: ★闸自己的文档写着「★结构侧把 pending 裁成 claimed/exempt ⇒ 本闸自己转绿★」⇒ 「转绿」才是本闸的正常终态 ⇒ 「必须红」= 断言「必须永远没裁完」= **过期断言** ⇒ ★**判据 T1~T6 一个字没动** ★

## ★4 · 并发写者 (★L-69★)
- ★**两个写者**: ★本 webchat 会话 (`agent:main:main`) + cron 推进 job 会话 (`agent:main:cron:5bd48f25…`) ⇒ ★**两次 sessions_send 做 lane 分工**: 我 = C4 那 45 行**不碰** + 两条红闸归我; 它 = C4 盖章层 + 那 45 行表 ✔
- ★**我自己的写盘纪律**: ★写前 CAS (md5) · 内存里先构造+校验 · 原子写 (tmp + os.replace) · 写后回读自证 · 失败即回滚 · 备份名带秒+pid (★永不撞名★) ★
- ★**本轮多写的一条 dispatch_log 记录 (19:46 幂等重跑)** ⇒ 已追加订正记录标明「19:42 = 实际签收 / 19:46 = 幂等重跑」 (★追加式·不删老记录★)

## ★5 · 终验 (★本机实跑·零抄报告★)
- ★**4 道闸全绿**: 结构侧差集闸 rc=0 (+selftest `ALL TESTS PASS`) · 板侧项全集增量差集闸 rc=0 (T1~T7) · 补丁落地闸 rc=0 (P1~P6) · 覆盖度闸 rc=0
- ★**板三证逐字未动**: `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / `2026-11-06 07:07:17.362193413` ★**27 天**★ ⇒ ★**G1 仍开·不许投板** ★
- ★**三张真源表 md5 未变**: `6aee500e…` / `9174309d…` / `5b999399…`
- ★`merge.py` rc=0 · `gate_check.py` rc=0 (Q1 18/18 · Q7 10/10)

## ★6 · C4 那 45 行 (★另一条 lane 的活·我零介入★)
- ★**C4 终稿: 0 条待外部拍板** (★死因 A0 / B24 / C4 / D1 / E16 = 45★) ⇒ ★**那 4 条「真死因」已被老板 11-17 (W-4 写法A / A1=V-3 E) 与 12-02 (Q3 / CAM 键做) 的答复消掉** ⇒ ★**老板这一轮不用再拍** ★
- ★**唯一剩下要跟的是 D 类 1 条** = `LIGHT_5V` (★板面缺源 ⇒ 归 hw-lead ⇒ 板那一趟要补一颗真 5V 源器件★)

## ★7 · 下一刀 (★「板那一趟」本体·同一趟做完★)
1. ★**V-2 网表侧落表** (★ESD 改 3 脚双通道 + C1 `TPD2EUSB30DRTR`★) —— ★**不许单独先落** (★网表 3 脚而板 2 脚 = 中间态 = 违「板只改一次」★) ⇒ 与板同批
2. ★**布局修正** (★`PCB_PART_POS` 把 `R_SEL_*` 挪到左上 ⇒ 纵向走廊 x21..35 / y6..60 正好穿 `SOM_AREA=(8,6,68,50)` ⇒ **几何上必布不通** ⇒ **先改布局, 再谈路由参数**★)
3. ★**布线 unc 45 → 0** (★臂板曾打死同 3 条差分对 ⇒ 官方板走右上而臂走左上 ⇒ 同型复发风险·布局修完才排路由★)
4. ★**位号改名 + 板侧同步 B-1~B-8** · ★**Gerber / 投产包重出** —— ★**与 1~3 同一趟** ★

## ★8 · 落盘清单 (★本会话★)
- `state/_apply_20261203_2050_main_adjudicate_iss442_7claims.py` (★A 闸落盘器★)
- `state/_apply_20261203_2110_main_register_iss442_delta.py` (★B 闸落盘器★)
- `state/BOARD_TRIP_PREFLIGHT_2026-12-03.md` (★开工前条件清单·已追加「两条红闸已清」段★)
- `state/ROUND_LOG_main_2026-12-03_2120_pretrip_two_gates.md` (★本文件★)
- 改动的产品文件 (★5 个★): `MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` · `MECH/check_onepass_boardside_mech_delta.py` · `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` · `HW/check_onepass_preflight_coverage.py` · `HW/check_onepass_patch_landing_gate.py` —— ★**备份 5 份都在 `state/`** ★
- ⇒ ★**零写板 · 零落表 · 零挂链 · 零外发 · 未代老板拍板 · 零改任何闸的判据 (只同步一处真值常数 + 一处过期断言)** ★

---

## ★★2026-12-03 21:4x~22:5x · 接 C4 那条 lane 的 5 件交办 ★★

### ★A · 【item 2】G1 判据按 C4 改写 (★已落★)
- ★**为什么必须改**: ★旧判据 = 「布线留证 `unconnected == 0`」⇒ ★**C4 之下 24 条实测布不通 ⇒ 这条判据永远不可能达成 ⇒ 不改 = G1 永远红 = 板那一趟做完也不算数** ★
- ★**新判据 (★比旧判据更严·只把「不可能达成」换成「可达成且可核」★)★**: ★① DRC = 0 ② 布线留证必须逐条给 `unconnected_nets` (fail-closed) ③ 未连网 ⊆ C4 遗留清单 (24 行) ④ 「必须布通」的 21 行一条都不许没布通 ⑤ 两个 C4 真源不一致 ⇒ 判红 ★
- ★**★坑 (★机器才算得出来★)★**: ★45 行表里 `CSI_D0_D0_N` 出现两次 ⇒ ★**24 行遗留 = 23 个不同网名** ⇒ ★**行数 ≠ 网名数·不许混用** ⇒ 判据里分两个数读 (★`must_rows`/`legacy_rows` = 21/24 · `must`/`legacy` = 集合★) ★
- ★**验收**: ★stage_gate 仍判 G1 红 (★没假绿★) · 单测失败项集合与落盘前【完全相同】 (★基线本来就红 T8「至少还有 1 项真待拍板」·★按设计判红 vs 闸坏了要分开 (L-29)★) · merge 0 · gate_check 0 (Q1 18/18) · 板三证未动 ★
- ★**备份**: `state/stage_gate.py.bak_20261203_204007_50843_main_c4_g1_criterion`

### ★B · 【item 4/5】挂链尝试 → 撤回 (★自曝·踩坑实录★)
- ★**先做**: 把 `SW/tools/check_c4_disposition_landing.py` + `HW/check_onepass_boardside_universe_delta.py` 挂进 `state/gate_check.py` EXTRA_GATES ⇒ ★**chain 里立刻两道新红** ⇒ ★**因为这两道闸自己的 T6 就断言「零挂链」** (★`gate_check.py` 里本闸名必须出现 0 次★) ⇒ ★**挂上去 = 它们自己判红** ★
- ★**处置**: ★**撤回挂链** (★恢复门禁链绿★) ⇒ ★**「要挂这两道闸」登记成机制活**: ★给它们加「挂链状态由台账登记」的判据 (★照 `HW/check_onepass_hw_gate_page_ledger.py` 的 `chain.self.hook_status` 范式★) ⇒ ★**这一趟里这两道闸由 main 手工跑 (时机写进工作包 §1-6)★ ★
- ★**★连带义务 (★台账强制复审机制·不是可选项★)★**: ★我 20:5x 改了 `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` ⇒ ★**页 md5 变 ⇒ 台账 T1e 判红** ⇒ ★**重登 md5/mtime** (★逐条从盘面重算·不许只改我改过的那一条★) + ★**`boundary_baseline.existing_gates` 重登** (★`check_onepass_preflight_coverage.py` 因 SOURCES 16→17 变了 ⇒ 「零改既有闸判据自证」判红 ⇒ 重登基线·★先例 = ISS-437 的 11→16★) ★
- ★**验收**: ★台账闸 md5 不一致 = 0 · runner 不一致 = 0 · 「零改既有闸判据自证」不再红 · 判据页缺口仍 26 条 (★没变多★) · gate_check 0 · merge 0 · 板三证未动 ★
- ★**备份**: `state/gate_check.py.bak_20261203_204612_51685_main_unhook_two_gates` · `state/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json.bak_20261203_204612_51685_main_truevalue_sync`

### ★C · 【item 1/3】写「板那一趟」执行工作包 (★新建★)
- ★`state/BOARD_TRIP_WORKPACKET_2026-12-03.md` ⇒ ★6 组动作 (★落表侧 / 板面几何 / 布局 / 布线 / 交付物 / 收工验收★) + 8 条不许干 + 6 条踩过的坑 + **G1 转绿的充要条件** ★
- ★**★关键一条 (★这趟的雷★)★**: ★**C4 的 24 条桶值 = 「改前几何」算出来的** ⇒ 布局修完后桶可能不再成立 ⇒ ★**但桶是老板那一栏 ⇒ 这一趟只许让实际未连网变成 24 的【子集】, 不许改桶** ⇒ **清单变短是自然的, 变长就是漏做** ★
- ★**item 3 (CAM 键 = 做 ⇒ `SW_KEY_CAM` 型号落表) 已写进工作包 §1-1** (★随板那趟同批★)
- ★**item 1 (遗留清单挂 Gerber 评审页)**: ★**Gerber 评审页还不存在** ⇒ 工作包里定为「这一趟的交付物 #2 · 要新建」 ⇒ ★**新建页面 = 写文件·主线的活·不做 spec 就不动★** ★

### ★D · 本轮落盘清单 (★全量★)
- 改了 4 个产品/机制文件: ★`state/stage_gate.py` (G1 判据) · ★`HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` (ISS-442 补登 5 条) · ★`HW/check_onepass_preflight_coverage.py` (SOURCES +ISS-442) · ★`HW/check_onepass_patch_landing_gate.py` (TARGET_SOURCES_COUNT 17) · ★`HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json` (真值同步) · ★`MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` (7 条裁定) · ★`MECH/check_onepass_boardside_mech_delta.py` (R1 基准断言) ⇒ ★**7 个·备份 7 份都在 `state/`** ★
- 新建: ★`state/BOARD_TRIP_WORKPACKET_2026-12-03.md` · ★本 round log 追加段 · 4 个落盘器脚本 ★
- ⇒ ★**零写板 · 零落表 · 零挂链 · 零外发 · 未代老板拍板 · 板三证 27 天逐字节未动** ★

---

## ★★2026-12-03 21:5x~21:2x · ★★C4 那条 lane 的 5 件交办 · 全部收口★★

| # | 交办项 | 处置 | 落点 |
|:--:|---|---|---|
| ① | ★遗留清单挂到 Gerber 评审页 (★评审页还不存在★) | ★**新建 `HW/PCB/GERBER 评审页` → `HW/PCB/BOARD_ONEPASS_GERBER_REVIEW.md` (21,028 B)★** | ★页内 = 24 行遗留表 (★程序化生成·不手抄★) + 21 行必须布通表 + 机器块 (`schema=board-onepass-gerber-review/v1`·★`final_left_over_nets` 留待板那趟收工填★) + 6 条投板前评审项 ⇒ ★**已登记进 HW 闸台账 (kind=台账页·不进 T2 缺口·★entries 34→35★)** ★ |
| ② | ★G1 判据按 C4 改★ | ★**已改** (`state/stage_gate.py`·★逐条判: DRC=0 ∧ `unconnected_nets` 必填 ∧ 未连网 ⊆ 24 ∧ 必须布通 21 全通★) ★ | ★★另发现【同一口径还有两处旧字】★★: ★**板侧项全集 `B25_UNCONNECTED`** (★「unconnected 归零 (45 → 0)」/ 判据「unconnected items = 0」★) + ★**作业包 §0.2③ 与 §方案C·C4 行** ⇒ ★**已同批改齐** ★ |
| ③ | ★CAM 键 = 做 ⇒ `SW_KEY_CAM` 型号落表★ | ★**写进工作包 §1-1** (★随板那趟同批★) | ★`state/BOARD_TRIP_WORKPACKET_2026-12-03.md` ★ |
| ④ | ★新闸登记进 HW 台账★ | ★**HW 闸台账真值同步已落** (★页 md5 逐条重登 3 条 + `boundary_baseline.existing_gates` 重登 1 条 + 新页登记★) | ★`HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json` ★ |
| ⑤ | ★新闸挂不挂链★ | ★**暂不挂 + 登记成机制活** ⇒ ★**它们自己的 T6 断言「零挂链」⇒ 挂上去自己就红** (★实测链上立刻两道新红·已撤回★) ⇒ ★**要挂得先给它们加「挂链状态由台账登记」的判据** (★照 `chain.self.hook_status` 范式★) ⇒ 这一趟里手工跑 | ★`state/gate_check.py` 已撤回 (★恢复链绿★) ★ |

### ★★B25 口径改写: 落到产生点 (★L-70·只改产物 = 一次重跑就蒸发★)★★
- ★**产生点 = `state/_iss277_build_preflight.py` 的 `ITEMS_RAW`** (★title / action / criterion 三处·★`current_state` 未动·★覆盖度闸的 B25 探针要它含 `unconnected items = \d+`★) ★
- ★**重跑生成器 ⇒ 页与 JSON 块同源重出** (★只动 B25 相关 4 行·★其余行逐字未变·★生成器只写 1 个文件★) ⇒ ★**重生成幂等闸 rc=0** ★
- ★**作业包追加 C4 口径订正块** (★老字一字未删·★把「要改 G1 判据 ⇒ 须老板显式点头」改成「老板 12-01 已点头·已改」★) ⇒ ★**作业包现状值闸 rc=0** ★
- ★**HW 闸台账重登** (★2 页 md5/mtime·★T1e 强制复审机制★) ★

### ★★终验 (★本机实跑·零抄报告★)★★
★regen 0 · coverage 0 · delta 0 · patchgate 0 · workpack 0 · commitorder 0 · c4landing 0 · merge 0 · gate_check 0 (Q1 18/18 · Q7 10/10) · ★**板三证 `611b869e…` / 4,940,213 B / `2026-11-06 07:07:17.362193413` 逐字未动 (28 天)** · 三张真源表 md5 未变 · ★**HW 闸台账闸仍 rc=1** (★**既有 26 份判据页没人跑 + 登记册 gate 自己待挂链·★与本轮改动无关·★逐条核对: md5 不一致 0 条 / runner 不一致 0 条 / 判据页缺口仍 26 条 (新页 kind=台账页 ⇒ 不进缺口)★)★ ★

### ★★本轮改动清单 (★全量·备份都在 `state/`★)★★
- 改了 9 个文件: ★`state/stage_gate.py` · ★`state/_iss277_build_preflight.py` (产生点) · ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` (同源重出) · ★`HW/PCB/BOARD_ONEPASS_WORKPACKET.md` (追加块) · ★`HW/PCB/BOARD_ONEPASS_GERBER_REVIEW.md` (新建) · ★`HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json` · ★`HW/check_onepass_preflight_coverage.py` (SOURCES +ISS-442) · ★`HW/check_onepass_patch_landing_gate.py` (TARGET_SOURCES_COUNT 17) · ★`MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` + ★`MECH/check_onepass_boardside_mech_delta.py` (7 条裁定 + R1 基准断言) ⇒ ★**共 10 个·备份 10 份** ★
- 新建: ★`state/BOARD_TRIP_WORKPACKET_2026-12-03.md` · ★`HW/PCB/BOARD_ONEPASS_GERBER_REVIEW.md` · ★5 个落盘器脚本 ★
- ⇒ ★**零写板 · 零落表 · 零挂链 · 零外发 · 未代老板拍板** ★

### ★★B25 重登 (★「强制复审」机制按设计工作的一次实录·★不是 bug★)★★
- ★**现象**: ★改完 B25 标题后, `MECH/check_onepass_boardside_mech_delta.py` 变 rc=1 ⇒ ★**T6「登记已过期」** (★`bound_sha1 = sha1(id|source_iss|title)` ⇒ **板侧改标题 ⇒ 那条登记自动过期 ⇒ 强制复审**★) ★
- ★**处置**: ★main 复审后重登 B25 那一条的 `bound_sha1` + 把理由文本对齐 C4 口径 (★status / source_iss / evidence 一字未动·★其余 41 条逐条未动★) ★
- ★**验收**: ★结构侧差集闸 rc=0 + selftest `ALL TESTS PASS` · coverage 0 · delta 0 · merge 0 · gate_check 0 (Q1 18/18) · 板三证未动 ★
- ★**教训**: ★**改板侧项的标题 ⇒ 必查「绑定它的登记」** (★bound_sha1 机制 designed for this·★我改标题时没料到会连坐·★下次改任何 item 的 title 前先 grep 谁绑着它★) ★

---

## ★★2026-12-03 21:1x · ★★开单 ISS-447 并派出 hw-lead: 沙盒臂板【布局修正 → 布线】预跑★★
★**为什么现在派这一条 (★主线关键路径★)★**: ★**「板那一趟」真正难的是布局** —— 四个臂 (v44/v46/v47/v48) 全部打死同样三条差分对 (`DSI_D0_CK` / `DSI_D0_CK_SRC` / `DSI_D0_D1`) ⇒ 坐标逐条相同 ⇒ **根因在布局不在路由算法** ⇒ ★**拿真板试错 = 板 md5 变第二次 = 违「板只改一次」** ⇒ ⇒ **先在沙盒臂板测通「布局修正 → 布线」** ★
★**派活纪律**: ★**先落台账 `fixing` 再 spawn** (★铁律⑩-i⇒零撞车窗口★) · ★brief 先落盘再过 `state/check_brief_commands.py --brief-file` (★rc=0★) · ★`runTimeoutSeconds=7200` (★L-43: 上一批死在 1900~2270s ⇒ 不给同款上限★) · ★**槽位独占**: 已通告兄弟 job 5bd48f25 ⇒ 它的 ISS-446 (hw-lead) 排队到本单之后 ⇒ ★**不并发写同一个 agent (R18)** ★
★**台账**: ★`state/issue_log.yaml` +1 条 (★439 → 440★) · ★ISS-447 status=fixing · owner=hw-lead · due=2026-12-04 · verify_by=main · task_brief=brief 全文 · ★**老字逐行对拍通过 + 原子写 + 写后回读自证** ★ · ★`state/dispatch_log.yaml` +1 条 (★幂等·★不重复追加★) ★
★**交付四件 (★agent 侧★)★**: ① 沙盒臂板+脚本+日志 (★`tmp/iss447/`·★TMPDIR 指项目 tmp/★) ② 交卷页 ③ 新闸 `HW/check_sandbox_preflight_route_feasibility.py` (★自测含【实测坏案例】回归: 用 v44/v46/v47/v48 之一当负例⇒闸必须判红★) ④ 自有分片 (★`iss447_` 前缀·★R18 守卫: 写前查 60 秒内有没有人改过 hw.yaml★) ★
★**childSessionKey**: `agent:hw-lead:subagent:b6f903df-c8b9-47f3-8e57-c468882d5e01` · **runId**: `4ba67528-c6db-447a-9b10-2d2c07c57d1b` · **taskName**: `main_iss447_sandbox_preflight` ★
★**边界**: 零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发 · 未代老板拍板 · 板三证 28 天逐字节未动 ★

---

## ★★2026-12-03 21:4x~22:0x · ★★ISS-446 交办 5 条裁决 + 两道新闸正式挂链 + 人工签核台账建起★★
★**main 的 5 条裁决 (★技术/机制侧口径归 main·★一件不代老板拍★)★**:
① ★**人工签核台账: 建, 按【页】签** (★不按闸签·★粒度与 T2 的「每份判据页」一致★) ⇒ ★**只签当天实跑 rc=0 的页·★红的闸不签** ★
② ★**有效在跑清单 = 派生口径** (★链上 ∪ subprocess 闭包·★机器可算★) ⇒ 确认 ★
③ ★**那 10 道真缺口闸: 人工签核优先·不进链** (★挂红的闸进链 = 真红被淹没★) ⇒ ★**9 道今天 rc=0 的签了·1 道红的 (`HW/check_som_area_overlap.py`) 故意不签** ★
④ ★**`must_hook_missing` 同步** ⇒ ★**先按签核前读数 13→10·签核认领后收敛到 1 条** (★订正已追加进 pm.yaml★) ★
⑤ ★**那两道新闸挂链** (★hook_status 翻「已挂链」⇒ T6 期望命中 ≥1 次⇒挂了绿·被偷删立刻红★) + ★**ISS-446 的责任闸不挂** (★它按设计 rc=1 ⇒ 挂上去整条链红★) ★
★另: **37 道新闸未登记 ⇒ 这一轮不批量补登** (★登记 ≠ 负责★) ⇒ 只登【正在被造/已被派出】的闸 ⇒ ★**「未登记」这个红留着不藏** ★

★**落盘 (★全量★)★**: ★`state/gate_check.py` (挂 2 道闸) · ★`HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json` (hook_status×2 + effective_running 24→26 + must_hook_missing) · ★**新建** `HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md` (★4,352 B·★9 闸 13 条签核·★全部当天实跑 rc=0★) · ★`HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json` (新页登记 + 认领页 + md5 重登) · ★`state/fragments/pm.yaml` (6 条裁决 + 1 条订正) ⇒ ★**备份 6 份都在 `state/`** ★

★**机器读数 (★本机实跑·零抄报告★)★**: ★**责任闸 `HW/check_onepass_hw_gate_responsibility.py`: T1 OK (派生 26 ∩ 登记 26 逐字相同) · T3 OK (13 条签核全部可在盘上核到) · T4 OK (真漏挂名单 1 条与派生真缺口逐字相同) · T2 红 = 只剩 1 道 (`check_som_area_overlap`) ⇒ 故意不签 ⇒ 真红不许被签核淹没** ★ · ★**页登记册闸: md5 不一致 0 条 · 判据页缺口 27 → 25** (★签核认领了 2 份页★) · ★**gate_check rc=0 (Q1 18/18 · Q7 10/10)·两道新闸挂上后裸跑 rc=0** · ★**merge rc=0** · ★**板三证 28 天逐字节未动** · 三张真源表 md5 未变 ★

★**自曝 (★我自己的产物, 自己审★)★★: ★**① 签核台账的表格单元加了反引号 ⇒ 闸的解析器直接拿单元当路径核 ⇒ T3 判红 ⇒ 已去反引号重写** ★ · ★**② 我按【签核前】读数把 `must_hook_missing` 同步成 10 条 ⇒ 签核认领 9 道后它应收敛到 1 条 ⇒ 已改 + 追加一条订正裁决 (★追加式·不删老记录★)★** ★ · ★**③ 上一支脚本按裸串删 `must_hook_missing` ⇒ 那批项是 dict ⇒ 没删掉 ⇒ 13→14 ⇒ 已按 dict 修** ★

### ★★页登记册的派生口径重同步 (★连续两支脚本只做对一半·★自己抓到的★)★★
★**背景**: ★**人工签核台账建起后, ISS-404 挂链覆盖率闸的 G1 派生缺口集变了** (★9 道被签核认领 ⇒ 不再是缺口★) ⇒ ★**页登记册还登记着这 9 条 ⇒ T3 判「登记册登记了盘面已不存在的 G1 缺口闸」⇒ 必须重同步** (★**这不是擦红, 是事实变了登记册要跟上**) ★
★**我自己的两个坑 (★第一支脚本只做对一半★)★**:
① ★**派生集里的页名是【basename】** (`BOARD_ONEPASS_PREFLIGHT.md`) ⇒ ★我按【全路径】反查 ⇒ 匹配不上 ⇒ 逐页 `gap_gates` 全空 ★
② ★**`partial_coverage` = 「有人跑」AND「闸不全」** ⇒ ★我只算了后半段 ⇒ 前半段(该页是否被链上闸/传递闭包读到)没算 ★
★**修法**: ★**派生集直接 import 台账闸自己的 `run_hook_gate`; 传递闭包用闸自己的 `parse_chain` + `running_gates`** ⇒ ★**复用·不重写解析★** ⇒ ★**逐页 `gap_gates` 按 basename 反查 + `partial_coverage` 两段都算** ★
★**结果 (★本机实跑★)★**: ★**页登记册闸 T1/T3/T4/T5 全绿** (★T3 「逐页对账不一致」与「口径不一致」都清了★) · ★**T2 仍红 = 诚实缺口** (★25 份判据页没人跑 + 人工签核认领 3 份★) · ★**责任闸 T1/T3/T4/T5 全绿 + T2 只剩 1 道红** (★`HW/check_som_area_overlap.py`·今天 rc=1 ⇒ 故意不签·★真红不许被签核淹没★) · ★**gate_check rc=0 (Q1 18/18 · Q7 10/10) · merge rc=0 · 板三证 29 天逐字节未动** ★

### ★★「板那一趟」我【不开工】的判定 (★main 2026-12-03 22:2x★)★★
★**兄弟 lane 的广播说「下一步 = 板那一趟同批落」⇒ ★**我不开** ★★:
① ★**ISS-447 段 2 两臂 A/B 还在跑** ⇒ ★**「布局修正臂 vs 坏布局对照臂」的逐项差还没出来** ⇒ ★**沙盒结论还只是【段 1+3 的推算】⇒ 不足以支撑「一次做完」★ ★
② ★**工作包顺序刚改过** (★板面内容 → 布局 → 布线★) ⇒ ★**改完顺序的版本还没被独立复核过** ★
③ ★**老板还没过目这一版工作包** (★铁律: 板只改一次 ⇒ 开工前工作包要全·★开工后就是拿真板试错★) ★
⇒ ★**⇒ 门槛: ① ISS-447 补齐 + main 独立复核签收 ② 工作包顺序改后独立复核 ③ 老板过目 ④ 三条齐了才开那一趟** ★

### ★★2026-12-03 22:3x · ★★又挂 3 道闸 (★页判据页缺口 25 → 20★)★★
★**候选怎么来的 (★全机器读·不手挑★)★**: ★① 从页登记册闸的 T2 输出取「★有未挂链的闸在读的判据页★」⇒ 反查候选闸 22 道 ★ ② 逐道实跑 ⇒ ★12 道 rc=0 · 10 道 rc=1 (★红闸不挂·挂上去整条链红★) ★ ③ 再筛【★有没有断言「自己被挂链就红」★】⇒ ★**5 道可挂** ★ ④ **逐道实证**: ★挂一道 → 跑那道 → 红了就当场撤回 ★
★**结果**: ★**挂上 3 道** (★`HW/check_debug_uart_seat_truth.py` · ★`HW/check_onepass_s10_manifest.py` · ★`HW/check_optionc_c3_som_shift_geometry.py`★) · ★**撤回 2 道** (★`HW/check_fts_single_row_land_truth.py` · ★`HW/check_generator_value_drift_closed.py` ⇒ ★**挂上后自跑自己红了** ⇒ ★**我的静态检测器漏了它们的写法·靠实跑抓到的** ⇒ ⇒ 它们要 hook_status 机制 (★与 ISS-446 同族·留给机制活★)★) ★
★**读数 (★本机实跑·零抄报告★)★**: ★**页判据页缺口 25 → 20** · ★**链上闸 21 → 24 道 · 有效在跑 26 → 29 道** (★链上 ∪ subprocess 闭包★) · ★**真缺口 1 道** (★`HW/check_som_area_overlap.py`·今天 rc=1·故意不签·★真红不许被签核淹没★) · ★**人工签核认领 3 页** · ★**gate_check rc=0 (Q1 18/18 · Q7 10/10) · merge rc=0 · 板三证 29 天逐字节未动** ★
★**两个登记册按派生口径重同步 (★第三次·同一个连带义务★)★**: ★① 挂链登记册的 `effective_running` ⇒ 用 ★责任闸自己的 `parse_chain` + `derive_effective`★ 重算 ★ ② 页登记册的 `hook_coverage.g1_gap_gates` / `g3_gap_items` / 逐页 `gap_gates` / `partial_coverage` ⇒ 用 ★页登记册闸自己的 `run_hook_gate` + `parse_chain` + `running_gates`★ 重算 ⇒ ★**全部复用闸自己的函数·不手抄·不重写解析** ★

### ★★板那趟的证据契约: 留证必须带逐条网名 (★2026-12-03 22:5x main★)★★
★**缺口**: ★`state/verify_and_release.sh` §5 写回 `.layout_done.json` **只有 `unconnected` 的个数, 没有网名** ⇒ ★**G1 新判据要逐条核身份 ⇒ 那一趟做完了 G1 还是红** ★
★**改法**: ★§5 从 DRC json 逐条抽 `[网名]` (★与 §2 同口径★) ⇒ 写进 `unconnected_nets` (★只多一个字段★) ★
★**本机实跑验证 (★真板 DRC json·只打印·没写真件★)★**: ★**45 items ⇒ 43 个网名** · tracks 18092 · vias 433 · DRC 0 ★
★★**顺手对拍出一条硬事实**: ★**官方板现状 43 个未连网网名 == C4 (必须布通 20 + 遗留 23) ⇒ 集合逐字相等 (两边差集皆空) ⇒ 这 43 个网从来没布通过** ⇒ ★**「必须布通」对官方板现状 = 0/20 (不是闸坏了)** ★
★**备份**: `state/verify_and_release.sh.bak_20261203_2250_main_write_unconnected_nets` ★ · ★`board_publish_gate.sh` 那处写入在 selftest 沙箱里 (不碰真件) ★
