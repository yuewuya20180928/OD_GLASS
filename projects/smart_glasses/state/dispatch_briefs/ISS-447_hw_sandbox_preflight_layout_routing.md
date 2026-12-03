# ISS-447 · hw-lead · 「板那一趟」开工前 · ★沙盒臂板【布局修正 → 布线】预跑可行性★

★**本单性质**: ★★**纯沙盒预跑 + 纯分析 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发** ★★
★★**⇒ 合「板只改一次」纪律 ① (★先在沙盒测通, 不拿真板试错★) ⇒ 本单绝对不许碰 `HW/PCB/demo_mainboard.kicad_pcb` / 网表 / 脚表 / BOM** ★★
★**派活时机**: ★**hw-lead 槽位空出时** (★若 ISS-446 (hw-lead) 在飞 ⇒ 本单排队·★一个 agent 同时只允许一个写会话★) ★

---

## ★0 · 本单为什么开 (★main 本机实读 + 本机实算·零抄任何 agent 报告★)
★**主线**: ★老板 11-17 00:43「绘制 PCB 图」· ★**「板只改一次」铁律**: ★位号改名 + 板侧同步 B-1~B-8 + 布局修正 + 布线 + Gerber/投产包重出 = **同一趟做完** ★
★**现状 (★2026-12-03 本机实读★)**: ★板三证 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / `2026-11-06 07:07:17.362193413` = ★**28 天逐字节未动** ⇒ ★`G1` 仍开·不许投板 ★
★**开工前的闸已全绿 (★main 本机实跑★)**: ★`MECH/check_onepass_boardside_mech_delta.py` rc=0 (claimed 24 / exempt 18 / pending 0) · ★`HW/check_onepass_boardside_universe_delta.py` rc=0 (T1~T7) · ★`HW/check_onepass_patch_landing_gate.py` rc=0 · ★`HW/check_onepass_preflight_coverage.py` rc=0 · ★`SW/tools/check_c4_disposition_landing.py` rc=0 · ★`state/gate_check.py` rc=0 (Q1 18/18 · Q7 10/10) ★
★**G1 的新判据 (★2026-12-03 21:4x main 已改写★)**: ★**C4 分级放行** (★老板 12-01 09:19「A组3 = C4」★) ⇒ ★① DRC = 0 ② 布线留证必须逐条给 `unconnected_nets` ③ 未连网 ⊆ C4 遗留清单 (24 行 / 23 网名) ④ 「必须布通」21 行一条都不许未连网 ★
★★**⇒ 本单要回答的唯一问题**: ★**「板那一趟」的工作包 (42 条板侧项 + 45 行处置 + 18 件结构侧同批出) 能不能一次做完?** ⇒ ★**答案必须来自沙盒实测, 不是推理** ★★

---

## ★1 · 已知的根因 (★main 实测教训·★直接抄结论, 不许重新猜★)
★**四个臂 (v44 / v46 / v47 / v48) 全部打死同样三条差分对**: ★`DSI_D0_CK` · `DSI_D0_CK_SRC` · `DSI_D0_D1` ⇒ ★**坐标逐条相同 ⇒ 根因在【布局】, 不在路由算法** ⇒ ★**先改布局, 再谈路由参数** ★
★**布局怎么被改坏的**: ★`PCB_PART_POS` 把 `R_SEL_*` 挪到左上 (★x 5.5..38.35 · y 3.0★) ⇒ ★**纵向走廊 x21..35 / y6..60 正好穿过 `SOM_AREA=(8,6,68,50)`** ⇒ ★**几何上必布不通** ★
★**官方板走右上, 臂走左上** ⇒ ★**臂是从被改过的布局出发的** ⇒ ★**沙盒臂板要回到官方板那版几何 (或把 R_SEL_* 挪回右上), 再测** ★
★**落板后剔违规铜 = 负收益**: ★实测 DRC 12→8, 但剔链中间段会留悬空端 ⇒ 又生新违规 ⇒ ★**要拦就在落线前拦** ★
★**看数字前先看名单**: ★「unconnected 变少」≠ 板子更好 (★把有铜的腿砍成零铜 ⇒ ratsnest 变少·板子更烂★) ⇒ ★**必须同时报【零铜网数】+【差分对单边零铜对数】** ★
★**差分对单边零铜 ⇒ 那条高速通道根本不存在** ⇒ 打死一条差分腿 ⇒ Δ 超差对数会**假性下降** ⇒ ★**不许拿 Δ 超差对数当变好的证据** ★

---

## ★2 · 本单要跑的 (★沙盒·只落项目盘★)
★**臂板基线 (★现读, 别手抄★)**: ★`tmp/iss420/clrfix/clrfix_final.kicad_pcb` · ★`tmp/iss420/chain/final_chain.kicad_pcb` · ★`tmp/iss420/iss420_official_anchor_R.kicad_pcb` ⇒ ★**几何指纹全部应等于 `5fa163e25624edab`** (★若不等 ⇒ 说明臂板被谁动过·先查再跑★) ★
★**臂板机器 (★现读·别重造★)**: ★`state/arm_fresh_readings.sh` (★读一条臂的权威读数·★fresh DRC·★别用同名 .drc.json 那份·★它可能是上一步的输入 DRC★) · ★`state/arm_ledger.sh` · ★`state/arm_provenance.py` · ★`state/arm_net_set_diff.py` · ★`HW/check_s8_arm_geometry_prescreen.py` · ★`HW/check_s8_official_anchor_rehearsal.py` · ★`HW/check_s8_baseline_aware_gate.py` ★
★**pcbnew 通道 (★系统 /tmp 是带 userquota 的 tmpfs 且配额已满 ⇒ 不指会 EDQUOT 假红★)**: ★`bash state/pcbnew_py.sh` ★

★**本单要跑的三段 (★按顺序·每段跑完先落盘再往下★)★**:
1. ★**段 1 · 布局修正预跑 (★沙盒★)**: ★把 `R_SEL_*` 挪回右上 / 或把 `SOM_AREA` 走廊让出来 ⇒ ★**目标 = 纵向走廊 x21..35 / y6..60 不再穿 `SOM_AREA`** ⇒ ★**读数**: ★改后每个器件的落位坐标 + 与官方板几何指纹的比对 + ★**受影响的网清单** (★哪些网的逃逸空间被这次移动改变★) ★
2. ★**段 2 · 布线预跑 (★沙盒臂板上真跑一遍布线★)**: ★用现有臂板布线机器跑 ⇒ ★**读数 (★逐条·不许只报总数★)★**: ★**21 条「必须布通」通了几条 (逐条点名)** · ★**12 条「先试布」通了几条 (逐条点名)** · ★**DRC 违规数** · ★**零铜网数** · ★**差分对单边零铜对数** · ★**与基线臂板的逐项差 (★不许只报「变好/变坏」★)** ★
3. ★**段 3 · 结论 (★机器可判·不许拍脑袋★)**: ★**给出「板那一趟」能不能按现工作包一次做完的结论**:
   - ★**绿**: ★21 条必须布通全通 + 12 条先试的也全通 + 差分对单边零铜对数 = 0 + DRC = 0 ⇒ ★**工作包够用, 照它做** ★
   - ★**黄**: ★21 条里差 k 条通不了 / 12 条里通了 j 条 ⇒ ★**逐条给出差在【布局 / 板框 / 层数 / 器件封装】哪一层** + ★**要动哪一层才能通** (★但**不许**在本单改板/改工作包——那是下一单★) ★
   - ★**红**: ★**布局修正也不够 ⇒ 结论 = 必须动板框或层数 ⇒ 那是 C1/C2/C3 ⇒ 与老板 12-01 拍的 C4 冲突 ⇒ 交 main/老板重新拍** ★

---

## ★3 · 交付物 (★四件·每做完一件立刻落盘★)
1. ★**沙盒臂板 + 脚本 + 日志**: ★全部落 `tmp/iss447/` (★★不许写系统 /tmp★·★TMPDIR 指到项目 tmp/★) ★
2. ★**交卷页 (★新建★ `HANDOFF/2026-12-03_hw-lead_ISS447_沙盒预跑布局与布线可行性.md`)** ⇒ ★**B0 一句话 / B1 结论 + 交付物清单 (路径 + 字节 + md5) / B2 机器读数 (逐条命令 + rc + 关键行) / B3 证据分级 ([官网]/[实测]/[媒体]/[推算]/[0数据]) / B4 接口取值声明 + 自有分片登记情况 / B5 未决项与卡点 + 边界自证 / B6 自证复现命令 + 未完成项 (★如实登记★)** ★
3. ★**新机器闸 (★新建★ `HW/check_sandbox_preflight_route_feasibility.py`)** ⇒ ★`--selftest` 末行逐字 `ALL TESTS PASS` + ★★**自测里必须含一条【实测坏案例】回归**: ★**用臂板 v44/v46/v47/v48 之一当负例** ⇒ ★**闸必须把它判红** (★★★不许只测「好例子」·★判据自己也要被审★) ★ + 裸跑 rc 口径自己说清 (★红的是现状还是闸坏了★) ★
4. ★**自有分片** `state/fragments/hw.yaml` ⇒ ★用 `state/frag_write.py --agent hw-lead` 原子写 · ★key 用 `iss447_` 前缀 · artifacts ≥1 · interface_claims ≥3 · needs_from ≥2 (★`to=main`·★`waiting_on=agent`★) · open_questions ≥1 · ★**一件不许代拍** ★

---

## ★4 · 纪律 (★逐条★)
① ★**零写板**: 官方板 `HW/PCB/demo_mainboard.kicad_pcb` md5/size/mtime_ns 跑前跑后逐字比对 (★`611b869e13518c3c023fb178f91a0075` / 4,940,213 / 1793920037362193413★)
② ★**零落表**: 三张真源表 md5 一字不许变 (`6aee500e…` / `9174309d…` / `5b999399…`)
③ ★**零改既有闸判据 / 零改既有页正文 / 零挂链 / 零外发 / 不许自签 `state/issue_log.yaml`** (★签收是 main 的活★)
④ ★**沙盒只落项目盘** (`tmp/iss447/`·★不许写系统 /tmp★·★`TMPDIR` 指到项目 tmp/★)
⑤ ★**每做完一件交付物立刻落盘** (★★上一趟就是死之前没写完交卷页才丢的·★这趟别攒到最后★)
⑥ ★**证据分级** [官网]/[实测]/[媒体]/[推算]/[0数据] 必须标
⑦ ★**占位符扫描 = 0**
⑧ ★**R18 守卫**: ★写 `state/fragments/hw.yaml` 之前先看它最近 60 秒有没有被别处改过 (★有 ⇒ 停手并汇报·★并发写分片会丢字段★)
⑨ ★**不许把「unconnected 变少」当成变好** (★必须同时报零铜网数 + 差分对单边零铜对数★)
⑩ ★**不许落板后剔违规铜** (★负收益·★要拦就在落线前拦★)

---

## ★5 · 交卷前必须跑 (★输出贴进交卷页 B2·机器读数栏★)
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 HW/check_sandbox_preflight_route_feasibility.py --selftest ; echo "rc=$?"
python3 HW/check_sandbox_preflight_route_feasibility.py ; echo "rc=$?"
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
stat -c "size=%s mtime=%y" HW/PCB/demo_mainboard.kicad_pcb
python3 state/merge.py ; echo "rc=$?"
python3 state/gate_check.py ; echo "rc=$?"
python3 state/check_report_placeholders.py HANDOFF/2026-12-03_hw-lead_ISS447_沙盒预跑布局与布线可行性.md ; echo "rc=$?"
```
★**判据**: ★`--selftest` 必须 rc=0 且末行逐字 `ALL TESTS PASS` 且★**负例回归用例必须真的把坏臂板判红**★ · 板三证与三表 md5 跑前跑后逐字未变 · `merge` rc=0 · `gate_check` rc=0 (Q1 18/18) · 占位符 0 ★

---

## ★★开工第一件事★★
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
cat state/dispatch_briefs/ISS-447_hw_sandbox_preflight_layout_routing.md   # ★本任务书全文★
```
★同时实读: ★`state/BOARD_TRIP_WORKPACKET_2026-12-03.md` (★「板那一趟」执行工作包·★本单是它 §4 那个「先在沙盒臂板预跑」的一步★) · ★`HW/PCB/BOARD_ONEPASS_GERBER_REVIEW.md` (★C4 的 24 条遗留清单 + 21 条必须布通★) · ★`state/ZOMBIE_FIXING_WATCHLIST.md` (★死法与复活判据★) ★
★★**交卷后 (★本单到此为止·不要签收自己★)★**: ★回复里逐条写: 沙盒臂板路径 + 字节 + md5 · 21 条必须布通逐条通/不通 · 12 条先试逐条通/不通 · 差分对单边零铜对数 · 零铜网数 · DRC 数 · 三段结论 (绿/黄/红) · 板三证 md5 · 新闸 --selftest rc 与末行 ★
