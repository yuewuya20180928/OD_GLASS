# ISS-435 · hw-lead · 「板那一趟」板侧动作的【可执行规格化 + 老账销账核】 (★零写板·零落表·零改既有闸判据·不代拍★)

【项目总工派活 · 队列自动派活 · 闭环 ISS-435】你是 **硬件总工 (hw-lead)**。

★★【★★★ 本单是什么 / 不是什么 ★★★】★★
★**本单 = 纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 交卷页 + 自有分片登记** ★
★**本单【不是】= 动板 / 改 `state/issue_log.yaml` / 改 `HW/netlist_v1.csv` / `HW/netlist_v1_pins.csv` / `HW/BOM_v1.csv` / 改 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 正文 / 改 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` 正文 / 改 `HW/check_onepass_preflight_coverage.py` 的 `SOURCES` / `MARKERS` / `WP02_BINDING` / 改任何既有页正文 / 挂链 / 代老板拍板** ★

★**本单要回答的唯一问题**: ★**「ISS-431 实测出『板侧项全集』还差 9 条 (4 条新板侧动作 Δ1~Δ4 + 5 条老账至今一条未销) ⇒ ★这 9 条能不能被写成【板那一趟可以直接照着做的动作规格】? ★每一条的落进步 / 判据命令 / 会不会让板 md5 变 / 前置依赖是什么 —— 全部机器可判?」** ★

---

## ★0 · 题面基线 (★全部本 job 本机实读 + 本机实算, 零抄任何 agent 报告★)★

★**本 job (cron fb67af40) 于 2026-11-30 09:3x~10:1x 本机实跑, 逐条读数如下** ★

### ★0-1 · 前置单 ISS-431 已签收 (★09:0x 兄弟 job 775d9893 签收·rc=0★)

★**ISS-431 (hw-lead, 07:5x 派) 已签收, 它的结论本 job 已独立复核** ★
★**① 新闸 `HW/check_onepass_boardside_universe_delta.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS` · 反向用例 15/15** ★
★**② 同闸裸跑 rc=1 ⇒ T1/T5/T6/T7 ✅ · T2/T3/T4 ❌ (★红的是现状★)** ★
★**③ ISS-431 自曝: 题面说 ISS-427 只带出 1 条板侧动作 ⇒ ★它实读 ISS-427 交卷页 §5 死因归属表, 发现 ISS-427 带出的是 3 条 (Δ1/Δ2/Δ3) ⇒ ★题面少算了 Δ2 / Δ3 两条★** ★
★**⇒ ⇒ 本单是 ISS-431 的【直接后继】: 它把 9 条差集【点出来了】, ★本单要把这 9 条【写成能照着做的规格】★★** ★

### ★0-2 · ★★【本 job 实读: 「板侧项全集」今天到底由哪两处定义】★★ (★这是本单的地基★)

★**本 job 本机实读 `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` §1.1 (★ISS-412 的原话★)** ★

| # | 组成 | 读数 |
|---|---|---|
| ① | ★**清单页 §2 逐条表 (B01~B33)** ★ | ★**= `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` §2** ★ (★本 job 实测: 该文件含 `B0x_`/`B1x_`/`B2x_`/`B3x_` 标识 **106 处**★) ★ |
| ② | ★**作业包 §0.2 ③ 的 7 个板侧改动子项** ★ | ★**= `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 (★该文件 L41 逐字: 「§0.2 · ★★「板只改一次」那一趟 (S1~S13) 开工前置清单 (★main 2026-11-17 23:2x 汇总·★★下面每一条勾掉才允许动板★★)」★)★** ★ |
| ③ | ★**覆盖度闸 = `HW/check_onepass_preflight_coverage.py`** ★ | ★**`MARKERS` L87~L96 (26 个) · `SOURCES` L98~L100 (11 个) · `WP02_BINDING` L251★** ★ |

★**★本 job 实读 `SOURCES` 全量 (★逐字★)** ★
```python
SOURCES = {"ISS-239", "ISS-241", "ISS-244", "ISS-247", "ISS-266",
           "ISS-269", "ISS-271", "ISS-274", "ISS-276", "ISS-283",
           "ISS-290"}
```
★★⇒ **★`SOURCES` 里【没有 ISS-354】/【没有 ISS-427】/【没有 ISS-430】⇒ ⇒ 任何 `source_iss` 写这三条的单子, 落进清单页会被 P4「来源不明」直接判红 ⇒ ⇒ 这就是 ISS-431 说的「前置依赖」★** ★★

★**★本 job 实读 `MARKERS` 全量 (★26 个·逐字★)** ★
```python
MARKERS = ["D_ESD_CAM", "Q_AND", "Q_PG", "D_ESD_TC", "U_LDO_S28", "J_CHG",
           "D_CHG_LED", "D_LED_G", "D_LED_R", "SW_BOOT", "SW_KEY_PWR",
           "SW_KEY_VM", "SW_KEY_VP", "SW_RST", "R_SEL_D3_P", "J_DEBUG",
           "J_UART", "R_SUPV_DIV", "U_SUPV", "TPS7A20", "Q_ENVC",
           "D_ESD_USB_D", "C_REGN", "C_VBUS_GND", "U_EN_SW", "R_BAT_DET_1"]
```
★★⇒ **★`MARKERS` 里【没有 `R_PU_ID0`】(★Δ1 的载体★) · 【没有 `LIGHT_5V`】(★Δ2 的载体·那不是位号★) · 【没有 `U_PWR_SW`】(★老账 V-3c 的载体·只有 `U_EN_SW`★) ⇒ ⇒ 覆盖度闸对这几条【零敏感】★★** ★

### ★0-3 · ★★【本 job 实读: 那 9 条差集, 逐条是什么】★★ (★ISS-431 已签收页 `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` 的内容, 本 job 现读★)★

★**★A · 4 条新板侧动作 (Δ1~Δ4) —— 全部来自 ISS-427 / ISS-430★★** ★

| # | 动作 | 来源单 | 落进步 | ★**板 md5 会变?** ★ |
|---|---|---|---|---|
| ★**Δ1** ★ | ★**`ID_DETECT_0`/`ID_DETECT_1` 编码网络重做**: 现状 `R_PU_ID0`/`R_PU_ID1` = 10k 上拉到 `VDD_3V3_IO` (3.3V) ⇒ 打进 1.8V 域 SARADC = 过压; 且「上拉 + 0Ω 跳线到 GND」只有 2 态 ⇒ 要改成 0~1.8V 内的分压码 (网表语义从「GPIO 编码 (2 位) / 电平 3.3V」改成「ADC 电压码 / 1.8V 域」) ★ | ★**ISS-427** ★ | ★**S2** (网表/BOM 落表) + ★**S6** (板侧同步) ★ | ★**会变** ★ |
| ★**Δ2** ★ | ★**`LIGHT_5V` 相机 VCC5V 板面【无源】**: 整网只有 3 个焊盘 (`D_ESD_LIGHT.1` / `CONN_CAM.30` / `CONN_CAM.31`) + 1 段铜 ⇒ 5V 源没落成器件 ⇒ 要在板面补一颗真 5V 源器件 + 走线重画; 连带 `D_ESD_LIGHT` 现为「ESD 阵列 [待选型]」2 脚 DNP 件 ★ | ★**ISS-427** ★ | ★**S2** (落表: 补 5V 源器件) + ★**S6** (落位 + 走线) ★ | ★**会变** ★ (★新器件 ⇒ 封装数 +1 ⇒ 重出板★) ★ |
| ★**Δ3** ★ | ★**`LED_G` 逃逸策略**: `J_SOM_P4` 0.40 mm 针距把 `LED_G` 掐到 0.200 mm 边缘净距 ⇒ 挪 `D_LED_G` 解不了 ⇒ 要换层 / 换过孔 / 让 `LED_B` 改道; 连带 `LED_G_D` 段长 93.492727 mm (且 `LED_G_D` 铜段数 = 0) ★ | ★**ISS-427** ★ | ★**S6** (落位/层分配) + ★**S8** (布线归零 45→0) ★ | ★**会变** ★ |
| ★**Δ4** ★ | ★**`TP_CSI_*` 四只 TP 落位挪出 `SOM_AREA` 承载区** (框外净空 ≥ 0.60 mm) + 3 个已布铜网重布: `CSI_D0_CK_P` 229 段 / `CSI_D0_CK_N` 198 段 / `CSI_D0_D0_P` 165 段; `CSI_D0_D0_N` 自身网 0 铜 ⇒ 挪它零额外代价 ★ | ★**ISS-430** ★ | ★**S6** (落位) + ★**S8** (重布) + ★**S9/S10** (基线 + Gerber 重出) ★ | ★**会变** ★ (★4 个封装位置变 ⇒ Gerber/钻孔/CPL/装配/3D/D356 全套重出★) ★ |

★**★B · 5 条老账 (ISS-354 的下料前一票否决项 V-1 / V-2 / V-3 / V-3b / V-3c 的板侧动作) —— 至今【一条未销】★★** ★
★**★ISS-431 实测结论: ★5 条差集【至今一条都没进全集】⇒ 与 ISS-412 签收时完全一致 (★没有任何一条被 main 或任何人补进去★)★★** ★
★**★你必须自己逐条实读 `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` §1.1 的 ⑥ / ⑦ 两段, 把那 5 条的【板侧动作】逐条抠出来 (★本 job 不替你抄·★你必须自己读·★见 §1-① 第 3 条★)★★** ★

### ★0-4 · ★★【本 job 实测: 这 9 条现在【落不进清单页】, 卡在同一个前置】★★

★**ISS-431 实测: ★沙盒加一条 `source_iss=ISS-427` 的 item ⇒ 覆盖度闸 P4 rc=1「来源不明」⇒ ⇒ 就算 main 现在把 item 加进清单页, 也会被 P4 挡回来 ⇒ ⇒ `SOURCES` 加成员是【前置依赖】★★** ★
★**★⇒ 本单的定位就清楚了: ★本单【不改】`SOURCES` (★那是 main 的地界·★改既有闸判据 = main 地界★)⇒ ★本单只出【规格 + 新闸】⇒ ★把「这 9 条各自的前置依赖是什么」写清楚, 让 main 一次性落★** ★

### ★0-5 · ★★【本 job 实测: 板面读数 (★板三证 + 关键网铜段数·供你交叉核对★)】★★

★**板三证 (签收基线)**: ★**md5 `611b869e13518c3c023fb178f91a0075` · size 4940213 · mtime `2026-11-06 07:07:17.362193413`** ★
★**三张真源表**: ★**网表 `6aee500e60ba0732f83a9cf557ba90ab` · 脚表 `9174309df1ec9411ac8e8d9e80ee386a` · BOM `5b9993992405904a60ac96a020b375d8`** ★
★**★本 job 实测 `LED_G_D` 铜段数 = 0 · `CSI_D0_CK_P` = 229 段 · `CSI_D0_CK_N` = 198 段 · `CSI_D0_D0_P` = 165 段 · `CSI_D0_D0_N` = 0 段 ⇒ 与 ISS-431 逐字吻合 (★你必须自己复算一遍才准写进页★)** ★

---

## ★1 · 本单要交的东西 (★四件, 缺一件不算交卷★)★

### ★★① 真相页 (★新建·★不碰任何既有页正文★)★★

★**路径: `HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md`** ★

★**必须包含 (★每条都要有本机实跑读数 + 出处★)★**
1. ★**§0 题面基线** (★照抄 §0 的读数表, 但★每条都要能自己复跑出来★ —★不许只引本 brief★)★
2. ★**★§1 「9 条差集」的逐条动作规格表 (★本单的核心·逐条列出, 不许只给汇总数★)★★** ★
   ★**★每条必须给满这 8 个字段 (★缺一个字段 = 这一条不合格★)★** ★
   | 字段 | ★你要写的★ |
   |---|---|
   | ① 动作名 | ★一个稳定的标识 (★建议 `B34_*`~`B37_*` + 老账 5 条的命名, ★但【命名由你定, 由 main 落】★)★ |
   | ② 载体 | ★**器件位号 + 网名** (★逐个列, 不许只写「某些」★)★ |
   | ③ `source_iss` | ★**这一条的来源单号 (★`SOURCES` 里现在没有 ⇒ 必须标出来★)★** ★ |
   | ④ 落进步 | ★**S2 / S6 / S8 / S9 / S10 里具体哪一步 (★逐条·★不许只写「S6」两个字了事★)★** ★ |
   | ⑤ ★**板 md5 会不会变** ★ | ★**会 / 不会 + 为什么 (★不变的要给出理由: 只改 Value 属性? 只改 BOM?★)★** ★ |
   | ⑥ ★**判据命令** ★ | ★**一条可复跑的 `bash state/pcbnew_py.sh -c "..."` 或 `python3 ...` + 期望读数 (★不许写「检查一下」★)★** ★ |
   | ⑦ 前置依赖 | ★**例如「`SOURCES` 必须先加 ISS-427」/「`MARKERS` 必须先加 `R_PU_ID0`」/「`C_VBUS_GND` 留位还是下板未拍」★★** ★ |
   | ⑧ 验收判据 | ★**板那一趟做完之后, 用什么机器判据确认这一条真的做完了 (★回读命令 + 期望读数★)★** ★ |
   ★**★★⇒ 9 条一条都不许少, 也不许合并成「4+5 条」两行汇总 ★★★** ★
3. ★**§2 「前置依赖链」的机器判据** (★`SOURCES` / `MARKERS` 各自缺哪几个, 以及「加成员后 P4 会转绿」这条【可复现的验证步骤】, ★★写成机器可判的形式★)★ ★
4. ★**§3 「加这 9 条不许偷改别的」的保护判据** (★★45 行 C4 表 / 33 条 B 项的既有字段必须逐字未变 ★⇒ 给出机器判据★)★ ★
5. ★**§4 证据分级表** (★`[官网]`/`[实测]`/`[媒体]`/`[推算]`/`[0数据]` 逐条标★)★ ★
6. ★**§5 边界自证** (★见 §3★)★ ★
7. ★**§6 留给 main 的问句** (★★一条都不代拍★)★ ★
8. ★**★§7 老账 5 条的逐条销账结论 (★每条: 仍在不在全集里 / 为什么没销 / 销掉它需要谁做什么 / 是不是被别的单覆盖了★)★★** ★

### ★★② 新机器闸 (★新建·零挂链·★不许改既有闸判据★)★★

★**★新建★ `HW/check_onepass_boardside_action_spec.py` (★交卷时它才存在·交卷前必然不存在★)** ★

★**判据要求 (★T1~T5·每条都必须能被打红★)★**
| # | 判据 | 期望 |
|---|---|---|
| **T1** | ★**9 条差集 (Δ1~Δ4 + 老账 5 条) 每一条都必须在本单规格页里有完整记录** (★按 ①~⑧ 八个字段逐条查, 缺字段就红★) ★ | ★**★今天实测 = 9 条全部缺 (★规格页还不存在★) ⇒ 本闸【现在就红】(★红的是现状·不是闸坏了·裸跑 rc=1 是设计意图★)★** ★ |
| **T2** | ★**每条必须写明 `source_iss`, 且该 `source_iss` 必须在覆盖度闸的 `SOURCES` 里** (★不在 ⇒ 红 + 点名是哪一条★) ★ | ★**★今天实测 = 9 条里有 9 条的 `source_iss` 不在 `SOURCES` ⇒ 红 (★这正是【前置依赖】的机器读数★)★** ★ |
| **T3** | ★**每条必须写明「板 md5 会不会变」+ 判据命令 + 验收判据** (★三样缺一 ⇒ 红★) ★ | ★**★今天实测 = 缺 ⇒ 红★** ★ |
| **T4** | ★**反向: 若有人在规格页里写一条【没有对应载体 (器件位号/网名)】的空壳条 ⇒ 必须能把它打红** (★不许只抓「缺字段」这一个方向★) ★ | ★**★必须真能抓 (★自测里要证★)★** ★ |
| **T5** | ★**边界: 板三证 + 三张真源表 md5 前后逐字未变 · 零挂链 (★`grep -c` = 0★) · 沙盒只落项目盘** ★ | ★**绿** ★ |

★**★硬要求★★** ★
- ★**裸跑 rc 的口径必须自己写清** (★是「红=现状」还是「绿=现状」★) ⇒ ★★**T1/T2/T3 今天实测就是红的 ⇒ 你的裸跑 rc 一定是 1 ⇒ 必须写清「红的是现状, 不是闸坏了」★★ ★
- ★**`--selftest` 必须有【反向用例】**: ★每条反向用例都要真能把它打红 (★参照 `HW/check_onepass_boardside_universe_delta.py` 的 `--selftest` 写法★) ⇒ 末行逐字 `ALL TESTS PASS` ★
- ★**零挂链**: ★**不许把本闸加进 `state/gate_check.py` 的 `EXTRA_GATES`** (★挂不挂是 main 的地界★) ⇒ ★★**但你必须在交卷页写清「建议挂/建议不挂 + 理由 + 挂上去要多久」★★ ★**
- ★**★不许改 `HW/check_onepass_preflight_coverage.py` 一个字节 (★含 `SOURCES` / `MARKERS` / `WP02_BINDING`★) ★** ★
- ★**★不许改 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` / `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` 的正文 (★只允许在【你的新规格页】里写规格★)★** ★

### ★★③ 交卷页 (★`HANDOFF/2026-11-30_hw-lead_ISS435_板侧动作可执行规格化.md`★)★

★**标题必须逐字用 Q1 六关键词 (★否则门禁 Q1 回退到旧交接单·这一单白交★)★** ★
```
## ★B1 · 结论摘要 + 交付物清单 (★逐条路径 + 字节数★)★
## ★B2 · 验收标准自评 (★逐条 通过/不通过/未验★) + 机器读数 (★逐条命令+rc+关键行★)★
## ★B3 · 证据分级 (★[官网]/[实测]/[媒体]/[推算]/[0数据]★) + §0 结论 + 给 main 的问句★
## ★B4 · 接口取值声明 (interface_claims) + 自有分片登记情况★
## ★B5 · 未决项与卡点 (★需要谁回答什么★) + 边界自证★
## ★B6 · 自证复现命令 + 未完成项 (★如实登记★)★
```
★**★B2 必须逐条写【新闸 `--selftest` rc / 裸跑 rc 及其含义 / 真相页字节数 / 交卷页占位符数 / 分片命中数 / 板三证 / merge rc / gate_check rc·Q1 18/18】★★ ★**

### ★★④ 自有分片 (★走 `state/frag_write.py --agent hw-lead`★)★

★**必须登记**: ★**产出物 ≥1 条 (`HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md` · `HW/check_onepass_boardside_action_spec.py` · 交卷页) · interface_claims ≥3 条 · needs_from ≥2 条 (★`to=main`·★一件不代拍★) · open_questions ≥1 条** ★

---

## ★2 · 机器判据 (★本单交卷时的验收命令★)★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ① 新闸自测 (★末行必须逐字 ALL TESTS PASS★)
python3 HW/check_onepass_boardside_action_spec.py --selftest ; echo "rc=$?"

# ② 新闸裸跑 (★今天 T1/T2/T3 实测就是红的 ⇒ rc 必须是 1★)
python3 HW/check_onepass_boardside_action_spec.py > /tmp/_iss435_gate.txt 2>&1 ; echo "rc=$?" ; tail -30 /tmp/_iss435_gate.txt

# ③ 板侧项全集的两处定义 (★你必须自己实读, 不许只引本 brief★)
grep -c "B0[0-9]_\|B1[0-9]_\|B2[0-9]_\|B3[0-9]_" HW/PCB/BOARD_ONEPASS_PREFLIGHT.md
grep -n "§0.2" HW/PCB/BOARD_ONEPASS_WORKPACKET.md | head -3

# ④ 覆盖度闸的三组常量 (★SOURCES / MARKERS / WP02_BINDING 现读★)
sed -n '87,100p' HW/check_onepass_preflight_coverage.py

# ⑤ 老账 5 条的原文 (★V-1 / V-2 / V-3 / V-3b / V-3c 的板侧动作段★)
grep -n "V-1\|V-2\|V-3" HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md | head -20

# ⑥ 板面读数交叉核对 (★自己复算一遍才准写进页★)
bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb');
print('LED_G_D segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LED_G_D'));
print('CSI_D0_CK_P =', sum(1 for t in b.GetTracks() if t.GetNetname()=='CSI_D0_CK_P'));
print('CSI_D0_CK_N =', sum(1 for t in b.GetTracks() if t.GetNetname()=='CSI_D0_CK_N'));
print('CSI_D0_D0_P =', sum(1 for t in b.GetTracks() if t.GetNetname()=='CSI_D0_D0_P'));
print('CSI_D0_D0_N =', sum(1 for t in b.GetTracks() if t.GetNetname()=='CSI_D0_D0_N'))" ; echo "rc=$?"

# ⑦ 板三证 + 三张真源表 (★必须逐字未变★)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv

# ⑧ 门禁
python3 state/merge.py ; echo "merge rc=$?"
python3 state/gate_check.py ; echo "gate rc=$?"
```

★**★rc 捕获纪律 (★本 job 自己就差点被坑★)★**: ★**必须用 `cmd > out 2>&1; echo $?` 捕获, 不许用 `cmd | tail -N` 后面那个 `$?` (★那是管道尾巴的 rc, 不是脚本的 rc★)★** ★

---

## ★3 · 硬边界 (★违反任一条 = 本单不算交卷★)★

| # | 边界 | 自证方式 |
|---|---|---|
| 1 | ★**零写板** ★ | 板 md5 = `611b869e13518c3c023fb178f91a0075` · size 4940213 · mtime `2026-11-06 07:07:17.362193413` · ★**跑完闸后逐字复核** ★ |
| 2 | ★**零落表** ★ | 三张真源表 md5 跑前跑后逐字相同 ★ |
| 3 | ★**零改既有闸判据** ★ | `HW/check_onepass_preflight_coverage.py` (★含 `SOURCES` / `MARKERS` / `WP02_BINDING`★) · `HW/check_onepass_boardside_universe_delta.py` 两个文件 md5 跑前跑后逐字相同 ★ |
| 4 | ★**零改既有页正文** ★ | `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` · `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` · `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` · `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` md5 逐字相同 (★只允许新建页·不许改老页★)★ |
| 5 | ★**零挂链** ★ | ★**`grep -c` 本闸路径在 `state/gate_check.py` 里 = 0** ★ |
| 6 | ★**零外发** ★ | ★**不发邮件 / 不询价 / 不问询 / 不采购** ★ ⇒ ★**缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案** ★ (★老板 2026-11-11 19:31 + 2026-11-12 02:02★) ★ |
| 7 | ★**不代拍** ★ | 一切 `to=main` · ★**「`SOURCES` 加不加成员 / `MARKERS` 加哪几个 / 补丁落不落 / 新闸挂不挂 / Δ2 的 5V 源选哪个型号」全是 main + 老板的事, 你只交【选项 + 建议 + 条件式】** ★ |
| 8 | ★**不自签台账** ★ | `state/issue_log.yaml` 一个字节都不许你碰 (★签收是 main 的地界★)★ |
| 9 | ★**只写本任务允许的文件** ★ | 只许写: ①`HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md` (新) ②`HW/check_onepass_boardside_action_spec.py` (新) ③`HANDOFF/2026-11-30_hw-lead_ISS435_*.md` (新) ④`state/fragments/hw.yaml` (★走 `frag_write.py`★) ⑤`logs/iss435/` + `tmp/iss435/` (★留证/沙盒·★沙盒只落项目盘, 零系统 `/tmp` 写入★) ★ |
| 10 | ★**先落盘, 后汇报** ★ | ★**每做完一件交付物立刻落盘** ★ (★子会话随时可能被 provider 共因掐死, 攒到最后 = 全丢★) ★ |

---

## ★4 · 特别提醒 (★本 job 实测踩到的坑★)★

1. ★**★rc 必须用 `cmd > out 2>&1; echo $?` 捕获, 不许用 `cmd | tail -N` 后面那个 `$?` (★那是管道尾巴的 rc, 不是脚本的 rc★)★** ⇒ ★★本 job 自己就差点被 `python3 state/check_brief_commands.py | tail -20` 骗过去 (★管道 rc=0, 脚本真 rc=1★)★★ ★
2. ★**★本单最容易跑偏的地方: 变成「把 Δ1~Δ4 落进清单页」⇒ ★不许! ★落进清单页 = 改既有页正文 = 改既有闸的 `SOURCES` = main 的地界★ ⇒ ★本单只出【规格 + 新闸】⇒ ★主线的纪律是「板只改一次」⇒ 现在动清单页 = 提前动板侧★** ★
3. ★**★老账 5 条你要自己从 `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` §1.1 的 ⑥ / ⑦ 抠出来 ⇒ ★本 job 只给了「是哪 5 条」, 没给它们逐条的板侧动作 ⇒ ★不抠 = 这一单白交★** ★
4. ★**★ISS-431 自曝过「题面少算了 Δ2 / Δ3 两条」⇒ ★你也要自己核一遍「ISS-427 到底带出几条板侧动作」⇒ 别信任何人的题面, 包括本 brief 的★** ★
5. ★**★Δ3 有个坑: 清单页里 `LED_G` / `LED_B` / `LED_G_D` / `R_LED_G` 确实有命中 (13/5/3/6 次) ⇒ 但那些 item 讲的是【别的事】⇒ ★这是【同位号 · 不同动作】⇒ ★判定差集必须【逐条读过 item 正文】, 不能只看命中数★** ★
6. ★**★写分片必须走 `state/frag_write.py --agent hw-lead` (★禁止 `open(p,"w")`★)★** ★
7. ★**★交卷页 + 自有分片 优先 (★这两个才是 main 签收的凭据, 先写完★) ★** ⇒ ★**时间紧就交「交卷页 + 分片 + 短报告」, 剩下的写进交卷页「未完成项」段, 不许交半份然后什么都不留★** ★
8. ★**★每做完一件交付物立刻落盘 (★先落盘, 后汇报★) ★** ⇒ ★**子会话随时可能被 provider 共因掐死, 攒到最后 = 全丢★** ★
9. ★**★占位符扫描 = 0 (★真相页 + 交卷页都要扫★)★** ★

---

## ★5 · 本单【不是】什么 (★再说一遍, 免得跑偏★)★

★**本单【不是】= 把 Δ1~Δ4 落进清单页** (★那是改既有页正文 + 改既有闸 `SOURCES` = main 的地界★) ★
★**本单【不是】= 动板 (★板只改一次·真动板那一趟必须一次做完·★现在动板 = 板 md5 第 2 次变★) ★
★**本单【不是】= 改网表 / BOM / 脚表 (★三张表是网表真源·★本单零落表★) ★**
★**本单【不是】= 选型 (★Δ2 的 5V 源选哪个型号 / Δ3 的逃逸三选一 / Δ4 的 TP 落位坐标具体值 = 老板 + main 的活★) ★**
★**本单【不是】= 发任何信 (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ ★★缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有「批一句可以发」这个选项★★ ★

★**★额外纪律★** ★
★**① 写分片必须用 `state/frag_write.py` (禁止 `open(p,"w")`) ② 只写本任务允许的文件, 不碰别人的 ③ 证据分级 [官网]/[实测]/[媒体]/[推算]/[0数据] 必须标 ④ ★不许外发任何邮件/询价/问询/采购 (老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料) ⇒ 缺口一律【自己网上查】+ 标证据等级 + 查不到就写降级方案 ⇒ 没有"批一句可以发"这个选项 ⑤ 交卷前跑 `python3 state/merge.py` (rc 必须 0) && `python3 state/gate_check.py` (Q1 必须 18/18) 并把输出贴进回复★** ★
