【项目总工派活 · 队列自动推进 · 闭环 ISS-418】你是 **结构总工 (mech-lead)**。

★★【★★★ 本单是什么 / 不是什么 ★★★】★★
★**本单 = 纯查证 + 纯分析 + 新建真相页 + 新建机器闸** ★
★**本单【不是】= 改既有闸 / 改已签收件 / 落表 / 动板** ★ (★「板只改一次」铁律 + 「改已签收件 ⇒ 要重签+留痕」铁律★)
★**本单要回答的唯一问题**: ★**「把 MECH 判决链上的写死常量改成现读」这条路, 现在【真的走得通吗】? 还是说现读的入口本身是坏的?** ★★

★★【★★★ 为什么要问这个问题 (★本机实读 + 本机实算, 零抄任何 agent 报告★)★★★】★★
★**① 【项目里已经三次建议「接上现读」, 但没有一次验证过现读入口本身能不能用】** ★
★`state/issue_log.yaml` 与多份交卷页逐字: ★**「★**该文件里其实已经写好了「从 `.kicad_mod` 现读 pad 算铜箔包络」的 `parse_footprint_copper()` (L187) —— 但它一次都没被调用 ⇒ 【现读的能力有、但没接上】」** ★ ★
★**② 【★但本机实算: 那个「现读的能力」接上也读不出东西★】** ★★
★★`MECH/check_debug_seat_3d_fit.py` L187 `parse_footprint_copper()` 的 pad 过滤条件逐字是: ★**`if "through_hole" not in blk and "smd" not in blk: continue`** ★★★
★★而 KiCad 真实 `.kicad_mod` 里的 pad 类型 token 是 ★**`thru_hole`** ★ (★**不是** `through_hole`★) ⇒ ★**过滤条件永不命中 ⇒ pads 恒为空 ⇒ 函数恒返回 `None`** ★
★★本机实测 (★逐字复制该函数的判据·★对官方真库实跑★): ★**`PinHeader_1x04_P1.27mm_Vertical` / `PinHeader_1x02_P1.27mm_Vertical` / `PinHeader_1x39_P1.27mm_Vertical` 三个官方真 footprint ⇒ 全部返回 `None`** ★
★★同一目录里 `(attr through_hole)` 只出现 1 次 (★是 footprint 属性, 不是 pad 类型·★且它在第 38 行, 远在 pad 块之外·★所以那句 `blk` 里也抓不到★) ⇒ ★**这个 `None` 不是偶然, 是必然** ★
★**③ 【而仓里另有一份【能工作】的同类解析器】** ★
★★`MECH/check_pad_size_coupling_closed.py` 里的 `parse_mod()` (★L173★) ★**读同一个官方真库 ⇒ 实测返回真数据**: ★**`PinHeader_1x04_P1.27mm_Vertical` ⇒ 4 个 pad, `type='thru_hole'`, `sx=1.0`, `drill=0.65`** ★ ★
★★⇒ ★**⇒ 同一个物理量, 仓里两份解析器一份能读一份恒读不出 ⇒ 【现读能力不是【没有】, 是【有两份, 其中一份是坏的, 而且坏的那份正好在要改的 4 道闸里】】** ★
★**④ 【那 4 道闸的写死值, 与现读值对不对得上, 至今没人对过】** ★
★★`MECH/check_debug_seat_3d_fit.py` L683/L686 逐字写死 ★**`"J_DEBUG": {"copper": {"x": 4.81, "y": 1.0}}` / `"J_UART": {"copper": {"x": 2.27, "y": 1.0}}`** ★ (★L491/L746/L753 同源★)
★★`MECH/check_debug_seat_rework_spec.py` L120/L122/L579 同样写死 (★L119 的注释承诺「现读」, 但代码里一行 `.kicad_mod` 都没有★)
★★⇒ ★**⇒ 那 4.81 / 2.27 现在到底是【官网/库真值】还是【某次手抄的错值】? 至今 `[0数据]`** ★
★**⑤ 【库件真源在盘上, 不在仓里 ⇒ 这是第二个「不可复现」的真问题】** ★
★★官方真库在 ★**`/home/yuewuya/kicad/AppDir/share/kicad/footprints/Connector_PinHeader_1.27mm.pretty/`** ★ (★本机实测 278 个 `.kicad_mod` 在盘★) ★
★★⇒ ★**⇒ 仓内 `.kicad_mod` 数量 = 0 (★本机实测★) ⇒ 任何「现读」闸在别的机器 / 别的沙盒上【读不到库 ⇒ 读不出值 ⇒ 闸会怎么判? 必须查清并写死判据★】** ★
★★`HW/check_juart_land_fit.py` L32/L33 与 `HW/check_jdebug_land_fit.py` L35/L36 也是同一条绝对路径 (★`LIBDIR`/`FPNAME` 常量★) ⇒ ★**⇒ 同一族问题的既有先例在本仓 (★HW 侧早就在用绝对路径现读·★MECH 侧是「写死值 + 一个坏的现读函数」★)** ★

★★【★★★ 本单要交的三件 (★三件都要落盘★)★★★】★★
★**① 真相页 (新建) `MECH/BOARD_ONEPASS_LIVE_READ_CAPABILITY.md`** ★
★§0 口径与边界自证 · §1 ★**「现读能力现状表」: ★**仓里每一处 `.kicad_mod` 读取入口逐个列出 (★函数名 / 文件:行 / 用的哪个 pad 类型 token / 实跑返回值 / 对官方真库是否工作★)** ★ (★`MECH/check_debug_seat_3d_fit.py` L187 · `MECH/check_pad_size_coupling_closed.py` L173 · `HW/check_juart_land_fit.py` L85 · `HW/check_jdebug_land_fit.py` L32-33·★自己扫盘找全, 别只列这几个★) · §2 ★**坏在哪一行: 逐字引 `parse_footprint_copper()` 的过滤条件 + 逐字引官方真库里的真实 pad 行 (★`thru_hole` vs `through_hole`·★行号锚★) + 本机实算三行 `None` 输出** ★ · §3 ★**写死值 vs 现读值逐个对拍表: ★**`4.81` / `2.27` / 其余写死点, 每格填「现读算出来的值」+「差多少」+「差 = 0 还是差 ≠ 0」+ 证据等级** ★ (★★**这是本单最要紧的一张表★** ★) · §4 ★**「库件真源不在仓内」这一条的可复现性账: 绝对路径清单 / 库缺失时每道闸会怎么判 (★逐个现读它自己的判据, 不许推测★) / 仓内 0 个 `.kicad_mod` 的事实** ★ · §5 ★**机器块 (JSON 可解析) + 交 main 的问句 (★一条都不代拍★·★机器块 `decision_taken_here` = `not_decided_here`★)** ★
★**② 新闸 (新建) `MECH/check_live_read_capability_closed.py`** ★
★**判据 (★只判【现读能力本身可不可信】, 不判【座体尺寸合不合规】·★不许越权成质量闸★)**: ★
★★**T1** ★ **现读入口逐个点名**: ★**扫出仓里每一处 `.kicad_mod` 读取入口 ⇒ 逐个登记 (★函数 / 文件:行 / 是否被调用 / 是否【被调用】而非只是被定义★)** ★ · ★**★**只被定义、零调用点的 ⇒ 逐条点名 (★`parse_footprint_copper()` 就是这样一条, 必须被抓出来★)** ★
★★**T2** ★ **pad 类型 token 实跑**: ★**对官方真库里的每个相关 footprint 现跑该入口 ⇒ 输出真值或 `None`; ★**`None` 一律判红并点名是哪个入口返回了 `None`** ★ (★★**必须现跑, 不许静态推断**★) ★
★★**T3** ★ **写死常量 vs 现读值逐格对拍**: ★**真相页 §3 的每一格都必须有「现读实算值」; ★**缺一格 ⇒ 判红 (★不许留空当默认值★)** ★
★★**T4** ★ **库缺失时的行为**: ★**把库路径指向一个不存在的目录 ⇒ 逐道闸实跑 ⇒ 记录每道的 rc 与末行原文 ⇒ ★**任一道闸在缺库时判绿 ⇒ 判红 + 点名 (★这就是「假绿」★)** ★
★★**T5** ★ **fail-closed**: ★**真相页机器块 / 官方库 / 目标 footprint 任一读不到 ⇒ 判红 + 明说【是输入问题不是判据问题】** ★
★★**T6** ★ **零挂链 + 零写板/零落表自证**: ★**AST 扫 import (不用 grep) + 板三项指纹与三张真源表 md5 前后逐字相同** ★
★**③ 交卷页 (新建) `HANDOFF/2026-11-25_mech-lead_ISS418_现读能力可用性体检闸.md`** ★
★**B1~B7 七块全填** (★B1 目标 / B2 交付物清单 + md5 / B3 判据逐条 + rc 实跑输出 / B4 自证逐条 / B5 边界自证 / B6 ★**证据分级表 (★[官网]/[实测]/[媒体]/[推算]/[0数据] 五级·★本单零外发 ⇒ [官网]/[媒体] 应为零条, 若非零必须逐条说明·★不许藏★) ★** / B7 ★**留给 main 的问句 (★一条都不代拍★)★) ★
★**④ 自有分片**: ★**只走 `state/frag_write.py` 写 `state/fragments/mech.yaml`** ★ (★**禁止 `open(p,"w")`**) ★ · ★**四项自检**: 条数只增 / 零丢 key / 零计划外 key / 老条目逐条 md5 未变 ★

★★【★★★ 边界 (★一条都不许破★)★★★】★★
★★**零写板** ★ (★`HW/PCB/demo_mainboard.kicad_pcb` 三项指纹 md5/size/mtime 前后逐字相同★) ★
★★**零落表** ★ (★网表 `HW/netlist_v1.csv` / 脚表 `HW/netlist_v1_pins.csv` / BOM `HW/BOM_v1.csv` 三 md5 未变★) ★
★★**零改既有闸** ★ (★★**本单【不许】去修 `MECH/check_debug_seat_3d_fit.py` L187 的那个 `through_hole` —— 它是已签收件, 改它要重签+留痕, 那是 main 的地界★** ★ ★★**★本单只【如实报出】它坏了 + 给出逐字修法建议, 落不落由 main 拍★ ★★) ★
★★**零改既有脚本** ★ (★`MECH/check_pad_size_coupling_closed.py` / `HW/check_juart_land_fit.py` / `HW/check_jdebug_land_fit.py` 一律只**现读**, 不许改★) ★
★★**零改既有页面正文** ★ (★只**新建**页★) ★
★★**零挂链** ★ (★新闸写死零挂链 ⇒ `grep -c check_live_read_capability_closed state/gate_check.py` 必须 = 0★) ★
★★**零外发** ★ ★
★★**不代拍** ★ (★不许替 main 拍「4.81 / 2.27 改不改」「库路径怎么治理」「坏函数修不修」★) ★
★★**不自签** ★ (★不许写 `state/issue_log.yaml`★) ★
★★**沙盒只落项目盘** ★ (★`tmp/iss418/` + `logs/iss418/`·★★**零系统 `/tmp` 写入**★) ★
★★**★不许把官方库拷进仓★** ★ (★拷进来 = 把 KiCad 官方件变成仓内容 ⇒ 体积/授权/版本三个问题全来★ ⇒ 只现读 + 只报路径 + 写清「别的机器上这条会怎么判」★) ★

★★【★★★ 必跑命令 (★交卷时把输出原样贴进回复·★rc 必须逐条对上★)★★★】★★
```
python3 state/check_brief_commands.py --brief-file state/dispatch_briefs/ISS-418_mech_live_read_capability.md   # rc=0
python3 MECH/check_live_read_capability_closed.py                             # rc=1 (★红的是现状·设计意图★)
python3 MECH/check_live_read_capability_closed.py --selftest                  # rc=0 · 末行逐字 ALL TESTS PASS
python3 state/merge.py                                                        # rc=0
python3 state/gate_check.py                                                   # rc=0 · 【Q1】18/18
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
grep -c check_live_read_capability_closed state/gate_check.py                # 必须 = 0
```
★★**验收自查点 (★每一条都要在交卷页里逐字回答★)★★**:
★**①** ★**§3 那张对拍表里, `4.81` 与 `2.27` 的现读实算值到底是多少? 差 0 还是差 ≠ 0?** (★★**这是老板/拍板层最需要的一个数, 不许含糊·★算不出来就标 `[0数据]` + 写降级方案, 不许编★) ★
★**②** ★**现读算出来的铜箔包络, 用的是哪几行代码算的? 逐字贴出来** ★
★**③** ★**库路径指到不存在的目录时, 那 4 道闸各自的 rc 与末行原文是什么? 有没有哪一道判绿?** (★★**判绿的那一道 = 假绿, 必须点名★) ★
★**④** ★**反向用例: 造一个 pad 类型 token 写错的副本 ⇒ 新闸必须真的红 (★每条反向用例都真能把它打红★)** ★
★**⑤** ★**新闸的裸跑 rc 必须是 1 还是 0?** (★自己说清为什么, 不许含糊★) ★

★★**★额外纪律★**★: ① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`) ② 只写本任务允许的文件, 不碰别人的 ③ 证据分级 [官网]/[实测]/[媒体]/[推算]/[0数据] 必须标 ④ ★**不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项** ⑤ 交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18) 并把输出贴进回复
