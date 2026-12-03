# ★ROUND LOG · main (boss webchat lane) · 2026-12-04 06:5x

> ★**本轮主题**: ★**台账三口径对齐 (★不是擦红·★是「事实变了·登记册跟上」★)** ★
> ★**板三证逐字节未动**: ★md5 `611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime `2026-11-06 07:07:17.362193413` ★
> ★**三张真源表逐字节未动**: ★`6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8` ★

---

## ★0 · 本轮起点 (★lane 卡片给我的活 + 我实读后的订正★)

★lane 卡片 (来自 cron `5bd48f25`) 说: ★「另 3 道闸现状红已定位: `som_area_overlap` rc=1 · 责任闸 rc=1 (T2 真缺口 1 道 + **T4 台账派生口径未含 HANDOFF 页 ⇒ 假红**) · FTS 改孔闸 rc=1 (D1~D7 只有 D6 红 = 三个页 md5 基线在 01:46 页订正后过期)」★

★**我实读后的订正 (★三条与卡片不一致的地方★)**: ★
| # | 卡片的说法 | ★**我实读出的真相** ★ |
|---|---|---|
| ① | ★T4 红是「假红」⇒ 「删登记」 ★ | ★**错**★ ⇒ ★**T4 红是真的口径差, 但解法不是删登记**★: ★`HW/check_sandbox_preflight_route_feasibility.py` **根本没被任何链上闸以进程方式调起** (★`parents` 为空·`chain=False`·`eff=False`·`manual=False`★) ⇒ ★**它本来就该在「真漏挂」名单里**★ ⇒ ★**真问题是: 那份名单的派生规则只认「3 份作业面页点名」·而这道闸是由【ISS-447 交卷页】点名的 ⇒ 它永远派生不出来 ⇒ 永久红**★ ⇒ ★**解法 = 把它换到台账的【另一格】(classification + hook_status_registry), 不是把它删掉**★ |
| ② | ★FTS 闸 D6 红 = 「三个页 md5 基线过期」 ★ | ★**对, 但只列了 2 个页** ★ ⇒ ★**实测过期的是 3 枚键: `workpacket_md5` + `preflight_md5` + **`coverage_gate_md5`** (★覆盖度闸的 SOURCES 16→17 在 12-03 21:5x 就合法改过了★)★ ⇒ ★**真相页 §8 自己写明了「基线随合法落地刷新」口径 ⇒ 照它刷 3 枚 + 追加式 §9 块 (老字一字未删)★** |
| ③ | ★FTS 闸 rc=1 是现状红 ★ | ★**对, 但它的 selftest 也一起红了 (4/19)** ★ ⇒ ★**基线刷完后闸 rc=0 且 selftest 19/19 ALL TESTS PASS**★ |

---

## ★1 · 三处落盘 (★每处都先 CAS + 快照 + 备份 + 原子写 + 回读自证★)★

### ★① FTS 真相页零扰动基线刷 3 枚 (★`HW/PCB/BOARD_ONEPASS_FTS_LAND_DRILL_CHANGE.md`★)★
- ★**产生点**: ★真相页机器块 `zero_perturbation_baseline` (★闸 D6 就是拿真文件 md5 与它逐字比★)★
- ★**刷的 3 枚 + 为什么变** ★:
  | 键 | 旧 → 新 | 为什么变 |
  |---|---|---|
  | `workpacket_md5` | `00b0ea5b…` → `7ef7f969…` | ★第 0 步 O1/O2 订正追加了作业包 §0.2 ⑫ (追加式)★ |
  | `preflight_md5` | `192873f6…` → `3799970f…` | ★第 0 步改【产生点】生成器 ⇒ 重跑生成器 ⇒ 页自己重出★ |
  | `coverage_gate_md5` | `fc37ea0e…` → `64415e2c…` | ★ISS-442 补登 ⇒ 覆盖度闸 SOURCES 16→17 (真值同步·不是放宽判据)★ |
- ★**6 枚冻键一个字节不许动** (★板/网表/脚表/BOM/ISS-387闸/ISS-387真相页★) ⇒ ★脚本里逐键断言★
- ★**闸的判据源码一个字没动** ★: ★`check_fts_land_drill_same_batch.py` md5 `131f7edd…` 不变 · `…_sbx.py` md5 `60e0b87e…` 不变 ⇒ ★**闸仍然是同一道闸, 仍然是【把基线改回旧值就红】**★
- ★**追加式自证**: ★换回旧值后与老文逐字相同 (★首版我自曝写错了自证口径: 把「3 行被替换」和「老字一字未删」混在一个前缀检查里 ⇒ 断言失败 ⇒ 修的是脚本的验证段, 没动产生点★)★
- ★**读数**: ★`check_fts_land_drill_same_batch.py` **rc=0 (7/7 全绿)** + ★**selftest 19/19 ALL TESTS PASS (刷新前 4/19)**★ · ★`…_sbx.py` **rc=0 (9/9 全绿)** + selftest 11/11 ALL TESTS PASS★

### ★② 分类台账口径对齐 (★`HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json`★)★
- ★**台账自己的两格语义不同, 必须各归各位** (★读 notes 第 1/3 条 + 两道元闸的判据★): ★
  - `classification` = ★每道仓内闸【有且只有一个归属】★
  - `must_hook_missing` = ★**3 份作业面页**点名 ∧ 未挂链 ∧ 未签核 的【严格镜像】★
- ★**动作**: ★`HW/check_sandbox_preflight_route_feasibility.py` 从 ② 移到 ① (★cat B_必挂但漏挂·★blocks/consequence/severity 全部搬过来★)★ + ★③ `hook_status_registry` 登记 `hook_status = 待 main 挂链` (★机器可读的待办状态★) + ★④ `must_hook_missing` 剩下的 `HW/check_som_area_overlap.py` 补 `evidence = [实测]` (★G6 证据分级★) + ★⑤ notes/main_decision_note 追加式各一条★
- ★**「待挂链」承诺一个字没少**: ★① 分类行的 cat/blocks/consequence/severity ② hook_status_registry 的「待 main 挂链」③ 板那一趟工作包 §G-8 ④ 沙盒臂任务书 §7 (★「挂之前必须先给它加【挂链状态由登记册判定】的分支」★)★
- ★**读数**: ★**责任闸 T4 由红转绿** (★「分类台账真漏挂名单 1 条与派生真缺口逐字相同」★) · ★**覆盖闸 G6 由红转绿** (★「台账 2 条结论全部带证据等级标签 + 拦什么/拦不住会怎样」★)

### ★③ 页登记册强制复审 (★`HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json`★)★
- ★**T1e 页 md5 重登 4 条** (★FTS 真相页 + PREFLIGHT + WORKPACKET + 人工签核台账★) ⇒ ★逐条从盘面重算, 不许只改我改过的那一条★
- ★**T3 派生口径重同步** (★G1 缺口 5 道 + G3 红项 2 条 + G3 计数★) ⇒ ★**解析直接 import 台账闸自己的 `run_hook_gate` ⇒ 不手抄·不重写解析★**
- ★**T3b 逐页 gap_gates 重算 2 页** ⇒ ★**自曝**: ★首版我用【页相对路径】反查, 而台账闸的 T3b 用【页 basename】反查 ⇒ 两条页的 gap_gates 被写成 `[]` ⇒ ★**当场抓住并修 (修的是我的脚本·没动闸★)**★
- ★**T5 既有闸基线重登 1 条** (★`check_onepass_boardside_uniqueness_delta.py`→ `check_onepass_boardside_universe_delta.py` md5 `6550fb62…`→`5ecfdc75…`·★02:3x 只修过 selftest 夹具·判据侧零改动·先例 = ISS-437 的 11→16★)★
- ★**注记幂等**: ★`boundary_baseline.note` 首版被我追加了两次 ⇒ ★加「追加前先去掉同一条」守卫 (★L-87 幂等纪律的应用★)★
- ★**读数**: ★**T1 / T3 / T4 / T5 全绿** (★T1 37 条 md5 逐字相同 · T3 逐字对拍 · T4 30 份过期条件对齐 42 条 id · T5 板三证+三表+5 条既有闸 md5 全部未变★) ⇒ ★**只剩 T2 (20 份判据页没人跑/没人签核) 的诚实红**

---

## ★2 · 全链回归 (★零回退★)★

| 项 | 读数 |
|---|---|
| ★`state/gate_check.py` ★ | ★**rc=0** (★Q6 pinout 通过 · Q7 钉板 md5 闸链 **10/10 全绿**·Q1 18/18 ★)★ |
| ★9 道 onepass 闸 ★ | ★**全 rc=0** (★preflight_coverage / boardside_universe_delta / mech_boardside_mech_delta / veto_to_boardside_gap / patch_landing_gate / commit_order / preflight_regen_idempotent / iss354_mfg_closure / boardside_action_spec★)★ |
| ★`state/merge.py` ★ | ★rc=0 ★ |
| ★`state/issue_check.py` ★ | ★rc=1 · ★违规 **24 条** (★全既有老账·本轮零新增·实测读数没变★)★ |
| ★`state/stage_gate.py` ★ | ★rc=1 · ★当前在 **G1** · 还差 **1 项** (★G1a-4 落表已清零⇒rc=1: D_ESD_USB_D 仍只有 2 个焊盘★)★ |
| ★`state/advance.py --json` ★ | ★**decisions=7** (★D1~D7 仍全空·due 2026-12-05·★本轮零代拍★)★ |
| ★板三证 + 三表 ★ | ★**逐字节未动** ★ |

---

## ★3 · 剩余诚实红 (★机器可见·不藏·不擦★)★

1. ★`HW/check_som_area_overlap.py` rc=1 (★绿7/红1: 板面 TP 落在 SoM 承载区框内·★布局命门·★它今天 rc=1 ⇒ 故意不签核 (★台账规矩: 现状红不签·★真红不许被签核淹没★)★)★
2. ★`HW/check_onepass_hw_gate_responsibility.py` rc=1 ⇒ ★**只剩 T2** (★1 道页面点名的闸既没人跑也没人签核 = som_area_overlap★)★
3. ★`HW/check_onepass_gate_hook_coverage.py` rc=1 ⇒ ★G1 (★5 道页面点名的闸既不在挂链表也不在签核台账·其中 **4 道其实被链上闸以进程方式调起** ⇒ 这条闸用的是【chain-only】口径, 责任闸用的是【chain∪closure】口径 ⇒ 两条元闸口径不同·★这是 ISS-446 建闸时的历史口径差, 不是本轮引入★)★ + G3 (★仓内 35 道闸未登记进分类台账·★「登记 ≠ 负责」·本轮不批量补登★)★
4. ★`HW/check_onepass_hw_gate_page_ledger.py` rc=1 ⇒ ★**只剩 T2** (★20 份判据页没人跑也没人签核★)
5. ★`HW/check_sandbox_preflight_route_feasibility.py` rc=1 (★现状红: 沙盒臂板达不到 C4 判据·★它现在既不能挂链也不能签核 ⇒ 等第 0.5 步臂跑绿★)★

---

## ★4 · 待办 (★按依赖排序★)★

1. ★**7 条 D1~D7 仍挂 boss 名下** (★`advance.py --json` 实读 decisions=7 · decision 全空 · due 2026-12-05 剩 1 天★) ⇒ ★合法出路 2 条: ① 按建议默认值落值 (★逐条默认值在 `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md`★) ② 改 C4 桶值/「必须布通」清单 (★只许减不能加★)★ ⇒ ★**本轮零代拍**★
2. ★**第 0.5 步零写板沙盒臂** (★任务书 `state/BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md` 已备好·判据载体 = `HW/check_sandbox_preflight_route_feasibility.py`·★不许自建闸·不许自选标准★) ⇒ ★**等 boss 拍完 D1~D7 后派**★ ⇒ ★**它跑绿之后**: ★main 给它加【挂链状态由登记册判定】的分支 (★照 universe_delta T6 / seat_caliber T5 范式★) → ★正式挂上 ⇒ ★**那条红自动闭合**★
3. ★**板那一趟本体** (★位号改名 + B-1~B-8 板侧同步 + 布局修正 + 布线 45→0 + Gerber/投产包重出·同一趟做完★) ⇒ ★G1 只差这 1 项★
4. ★**机制活 (不卡开工)**: ★挂链登记册 `hook_status_registry` 已 4 条 · ★剩余: 37 道新闸未登记 (★「登记 ≠ 负责」·不批量补登★) · 20 份判据页没人跑 · 两条元闸口径差 (★chain-only vs chain∪closure★) · MECH [0数据] (★座体真实高度 / LED 光孔★)★

---

## ★5 · 本轮自曝 (★3 处脚本 bug + 1 处事实订正·全部当场抓住并修★)★

| # | 自曝 | 处置 |
|---|---|---|
| ① | ★FTS 脚本的「追加式自证」口径写错 (★把「3 行被替换」与「老字一字未删」混在一个前缀检查里★) ⇒ 断言失败 | ★**改的是验证段 (脚本)·不是产生点**★ ⇒ 重跑通过 |
| ② | ★台账脚本的 TABLE_BASE 键名写成 basename (★`BOM_v1.csv` vs `HW/BOM_v1.csv`★) ⇒ 三表基线比对误判 | ★**改的是脚本键名·三表实际逐字未变 (实测 3 枚 md5 与基线相同)★**★ |
| ③ | ★页登记册脚本的逐页 gap_gates 反查用了【页相对路径】, 而台账闸的 T3b 用【页 basename】⇒ 两条页被写成 `[]` | ★**当场抓住·改的是我的脚本·没动闸★** ⇒ T3 转绿 |
| ④ | ★页登记册脚本的 note 追加不幂等 ⇒ 同一条注记追加两次 | ★加「追加前先去掉同一条」守卫 ⇒ 去重后 1 次 |
| ⑤ | ★**事实订正**: ★lane 卡片说 T4 红是「假红·删登记」⇒ **实读证明它是真口径差 + 另一格归位** | ★**不删登记·换格 + 补 hook_status + 承诺四重留痕**★ |
