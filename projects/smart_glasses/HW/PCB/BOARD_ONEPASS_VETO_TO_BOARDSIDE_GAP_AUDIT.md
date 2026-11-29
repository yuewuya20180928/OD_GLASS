# HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md · ISS-412 · 「板只改一次」的【板侧改动全集漏项审计】

★**单号**: ISS-412 (cont1) · ★**执笔**: hw-lead (硬件总工) · ★**派活**: 项目总工 (main / moli) · ★**日期**: 2026-11-25 ★
★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 自有分片收口** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签 `state/issue_log.yaml`** ★
★**项目根**: `/home/yuewuya/.openclaw/workspace/projects/smart_glasses` ★
★**配套交付**: 新闸 `HW/check_onepass_veto_to_boardside_gap.py` (T1~T5 · 零挂链) · 交卷页 `HANDOFF/2026-11-25_hw-lead_ISS412_板侧项全集漏项审计与闸.md` · 自有分片 `state/fragments/hw.yaml` (走 `state/frag_write.py`) · 留证 `logs/iss412/` + 沙盒 `tmp/iss412/` ★

★**★一句话结论 (★先看这条★)** ★
★★**今天的「板侧项全集」= 清单页 §2 逐条表 (B01~B33) + 作业包 §0.2 ③ 的 7 个板侧改动子项** ★
★★**而 ISS-354 追加段里的 5 条下料前一票否决项 (V-1 / V-2 / V-3 / V-3b / V-3c), 逐条反查下来的板侧动作有【5 个】既不在 §2 逐条表、也不在作业包 §0.2 ③、也不在覆盖度闸的 26 个 `MARKERS` 里** ★
★★**其中【2 个】是【真空洞】—— 连另一道闸都看不见: ① 4 个 SoM 座没有 pin-1 极性丝印 (V-1-②) ② `U_EN_SW`/`U_PWR_SW` 两只【必装】负载开关的 land 换封装 (V-3c)** ★
★★**另【3 个】是【换域登记】—— 在作业包 §9-6 改项清单 + `HW/check_iss354_mfg_closure.py` 视野内, 但同样没进 §2 逐条表 (§5 ref 封装 / §6 同族 TPS7A20 封装几何 / Q1·Q2 的 pad→net 重排)** ★
★★**⇒ 「闸全绿 ⇒ 可以动板」这个推论今天仍然是假的: 两道既有闸 (覆盖度闸 + ISS-354 收口闸) 都绿, 但 §2 清单 + §0.2③ 都不含这 5 条 ⇒ 板那一趟照 §2+§0.2③ 做 ⇒ 漏做 ⇒ 板白打 + 板 md5 变第二次** ★ ★
★**⇒ 本单只出【规格 + 新闸 + 精确到行的补丁建议】交 main; 不落任何既有页/既有闸的一个字节 (★那是 main 的地界★)** ★

---

## §0 · 边界声明 (★本单做了什么 / 没做什么★)

| 项 | 内容 |
|---|---|
| ★**本单性质** ★ | ★**纯查证 + 纯分析类** ★ ⇒ 属「板只改一次」纪律 ① ⇒ ★**本单绝对不许动板** ★ |
| ★**板三证 (开工前 / 收工时必须逐字相同)** ★ | md5 `611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime `2026-11-06 07:07:17.362193413` ★ |
| ★**零写板** ★ | ★**本单一个字节都没往 `HW/PCB/demo_mainboard.kicad_pcb` 里写** ★ |
| ★**零落表** ★ | 网表 / 脚表 / BOM / 原理图 一个字节未动 ★ |
| ★**零改既有闸判据** ★ | ★**`HW/check_onepass_preflight_coverage.py` 一个字节未动 (含 `MARKERS` / `SOURCES` / `WP02_BINDING`)★ · `HW/check_iss354_mfg_closure.py` 一个字节未动 · `state/gate_check.py` 一个字节未动** ★ |
| ★**零改既有页正文** ★ | ★**`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` / `BOARD_ONEPASS_WORKPACKET.md` 一个字节未动** ★ (★补丁建议只写在【本页】里交 main★) |
| ★**零挂链** ★ | ★**新闸 `HW/check_onepass_veto_to_boardside_gap.py` 不挂进 `state/gate_check.py`** ★ (`grep -c check_onepass_veto_to_boardside_gap state/gate_check.py` = 0) |
| ★**零外发** ★ | ★**不发邮件 / 不询价 / 不问询 / 不采购** ★ (老板 2026-11-11 19:31 + 2026-11-12 02:02) ⇒ 缺口一律自己网上查 + 标证据等级 + 查不到写降级方案 |
| ★**不代拍** ★ | ★**不替老板 / main 拍任何一条; 6 条问句交 main (见 §7.3)★** ★ |
| ★**不自签** ★ | ★**`state/issue_log.yaml` 本单一个字没写** ★ |

---

## §1 · 题面基线 (★本机实读 / 实算 · 不抄任何 agent 报告★)

### §1.1 · 「板侧项全集」今天由两处定义 (★本单审计的就是它俩对不对★)

| # | 事实 | 实测读数 (★本机实读★) | 出处 |
|---|---|---|---|
| ① | ★**板侧项全集 = 清单页 §2 逐条表 (B01~B33) + 作业包 §0.2 ③ 的 7 个板侧改动子项** ★ | ★**§2 = 33 条** (每条 9 字段) · §0.2 ③ = 7 个子项 (① `Q_PG` 三根线 / ② `D_ESD_USB_D` 2→3 脚+挪位 / ③ `J_DEBUG`·`J_UART` 排针 land 1.27 (+钻孔 0.71) / ④ 位号 `_1` 后缀 / ⑤ `C_VBUS_GND` 下板 / ⑥ R4/R9 落表 / ⑦ `corner_radius` 清死·零板改) ★ | ★**本机实读两页正文** ★ |
| ② | ★**覆盖度闸 = `HW/check_onepass_preflight_coverage.py` 的 P4 (两块)** ★ | ★**块①: 26 个 `MARKERS` 位号标记每个都必须在清单 blob 里出现 (漏一项即红) ★ · 块② (ISS-343 加严): 作业包 §0.2 ③ 的每个子项必须绑定到清单里的 item (`WP02_BINDING`) 且覆盖令牌全中** ★ | ★**本机实读源码 L86-L99 / L251-L263 / L315-L400** ★ |
| ③ | ★★**覆盖度闸的「来源单全集」`SOURCES` 里【没有 ISS-354】★★** ★ | ★**`SOURCES = {ISS-239, ISS-241, ISS-244, ISS-247, ISS-266, ISS-269, ISS-271, ISS-274, ISS-276, ISS-283, ISS-290}` (11 个) ⇒ 清单里任何 `source_iss=ISS-354` 的条目都会被判「来源不明」直接判红** ★ ⇒ ★**也就是说: 今天想把「下料前一票否决项」落成清单条目, 必须先改既有闸 (加 ISS-354 进 `SOURCES`) —— 而改既有闸判据是 main 的地界 ⇒ 本单只出规格 + 新闸, 不落这条补丁** ★ | ★**本机实读源码 L98-L100 + L375-L378** ★ |
| ④ | ★★**26 个 `MARKERS` 里【没有 `U_PWR_SW`】(只有 `U_EN_SW`)★★** ★ | ★**`MARKERS` 实测含 `U_EN_SW` ★**不含 `U_PWR_SW`** ⇒ V-3c 那两只必装负载开关里, 只有 `U_EN_SW` 有位号标记, `U_PWR_SW` 一个标记都没有** ★ | ★**本机实读源码 L86-L92** ★ |
| ⑤ | ★**§2 逐条表 33 条的 `source_iss` 分布 (本单实算)** ★ | ISS-266 × 12 · ISS-244 × 6 · ISS-241 × 4 · ISS-239 × 2 · ISS-269 × 2 · ISS-276 × 2 · ISS-247/ISS-271/ISS-274/ISS-283/ISS-290 各 × 1 ★ ⇒ ★**11 个来源单全部被用到 (0 个空转) · 但 ISS-354 这一个来源单【一条都没有】** ★ | ★**本机从 §7 JSON 块实算** ★ |

### §1.2 · ★★两条「已识别 · 一票否决 · 却在机器闸视野外」的板侧改动 (★本单的靶子★) ★★

| # | 否决项 | 实测读数 (★本机实读★) | 为什么它在机器闸视野外 |
|---|---|---|---|
| ⑥ | ★★★**V-1-② · 板侧 4 个 SoM 座没有 pin-1 极性标注 (丝印三角 / 缺口)★★★** ★ | ★**`PREFLIGHT.md` L1063 逐字: 「板侧 4 个座【没有 pin-1 丝印三角 / 缺口 / 极性标注】· [实测] 板上 `J_SOM_P1..P4` 的封装只有 F.Fab 外框 (22.6 × 3.2), ★**一条 F.SilkS 都没有**」 ★ ⇒ **[官网]** Hirose 白纸黑字「Note 4: This connector is NOT polarized」⇒ 母座无防呆 ⇒ 装反会【物理插进去】★ ⇒ ★**V-2 (L1090) 实测: 两排一反 = 101 处 GND 直接接到带电信号 = 硬短** ★ ⇒ ★**对策 (L1097 逐字): 「用板侧丝印 + 装配工序 + 上电前检查来挡 (V-1② + V-1⑤)」** ★ ⇒ ★**⇒ 板侧【必须】加这 4 个极性标注, 这是【板面丝印】改动 = 板 md5 会变** ★ | ★**① 不在 §2 的 33 条 B 项里 (本机实算: §2 逐条表全文 `丝印`/`silk`/`极性`/`polarity`/`pin-1` 命中数 = 0)** ★**② 不在作业包 §0.2 ③ 的 7 个子项里 (本机实读该行: 无丝印项) ★**③ 26 个 MARKERS 里没有任何丝印类标记 (标记全是位号) ★**④ 全仓 `HW/*.py` + `state/*.py` 里【没有任何一道闸】检查 SoM 座的丝印图元 (本机实扫)** ★ |
| ⑦ | ★★★**V-3c · 两只【必装】负载开关 `U_EN_SW` / `U_PWR_SW` 的 land 还是通用模板★★★** ★ | ★**[实测] L1120-L1124: 板面 `U_EN_SW` / `U_PWR_SW` 焊盘 = 4 个 · 0.6×0.9 mm · 双排 1.27 mm · F.Fab 外形 4.00×5.00 mm; ★**[官网]** TI `TPS22991RAA` = UQFN-4 (RAA) ⇒ **0.85 × 0.75 mm 单排 4 脚 @ 0.4 mm pitch** ⇒ ★**实物根本落不进去** ★ ⇒ ★**这两只是【必装】(dnp=必装) ⇒ 板子不完整 ⇒ 一票否决** ★ | ★**① `U_PWR_SW` 在 `PREFLIGHT.md` 全文只出现在 V-3c 段内 (L1120/L1124) ⇒ §2 的 33 条 B 项里【没有它】(本机实算: §2 全文 `U_PWR_SW` 命中数 = 0)** ★**② 不在 26 个 MARKERS 里 (只有 `U_EN_SW`) ★**③ §2 里与 `U_EN_SW` 相关的只有 `B05_U_EN_SW_VALUE` (Value 属性陈旧), 不是 land 换封装 ⇒ 这两条是【不同的板侧动作】, 一条都没进全集** ★**④ 另两道闸也看不见它: `HW/check_iss354_mfg_closure.py` 的 `REFS` 只含 Q1/Q2/U_BATPROT/U_LDO_S28/U_SUPV (不含这两只); `HW/check_part_selection_matrix.py` L62 把 `U_PWR_SW`/`U_EN_SW` 列进 `OUT_OF_SCOPE` = 【显式排除】(本机实读)** ★ |

### §1.3 · ★为什么这条差集今天【没有任何一道闸】能抓到 (★本单要补的洞★) ★★

| # | 事实 | 实测读数 | 出处 |
|---|---|---|---|
| ⑧ | ★**`state/gen_pcb_netlist_board.py` L447 逐字: 位号/值文字放 F.Fab 并隐藏 ⇒ 「丝印层只留人工加的装配标识」** ★ | ⇒ ★**极性标注要么人工加板面, 要么改生成器 —— 两种都是【板 md5 会变】的板侧动作 ⇒ 必须进「板只改一次」那一趟** ★ | ★**本机实读源码 L447** ★ |
| ⑨ | ★**板 md5 自 2026-11-06 起未动, 19 天** ★ | ★**`611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime `2026-11-06 07:07:17.362193413`** ★ | ★**本机 `md5sum` + `stat`** ★ |
| ⑩ | ★**G1 仍开, 不许投板** ★ | ★**`python3 state/stage_gate.py` 当前 G1 · 还差 1 项 = PCB 布线 unconnected 45→0** ★ | ★**本机实跑** ★ |
| ⑪ | ★**ISS-354 自己那道闸 `HW/check_iss354_mfg_closure.py` 守的是【文档里有没有这份改项清单】, 不是【这份清单有没有进 §2 逐条表】** ★ | ★**它的四条判据 C1 (5 个 ref 逐条点名·现封装 vs 应为封装) / C2 (BOM OPN `[0数据]` 名单) / C3 (预检页含「下料前一票否决项」) / C4 (作业包 §9-6 含改项清单) —— 【没有一条】查 §2 逐条表 / §0.2③ / `MARKERS`** ★ ⇒ ★**⇒ 「ISS-354 闸绿」不等于「这 5 条进了板侧项全集」** ★ | ★**本机实读源码 L44-L60 + 判据段** ★ |
| ⑫ | ★**覆盖度闸 P4 块① 的语义 = 「这个位号串有没有出现在清单 blob 里」, 不是「这个板侧动作有没有被登记」** ★ | ★**⇒ 【同位号 · 不同动作】天然抓不到: `U_LDO_S28` / `U_SUPV` / `TPS7A20` 三个串都在 26 个 MARKERS 里, 但它们命中的是 B03 (补 pad3) / B04 (DNP) / B06 (Value 属性) —— 【换封装 / 换 land / 封装几何】一条都没被登记** ★ | ★**本机实读源码 L369-L378 + §2 逐条比对** ★ |

### §1.4 · ★为什么本单值钱 (★坏结局是什么★)

★**「板只改一次」= 板 md5 只许变 1 次** ⇒ ★**板侧漏做一项 = 板要改第二次 (2-4 周 + 一批板的钱 + 一轮全部留证链作废)** ★
★**而这 5 条漏做的后果比一般漏项更狠: V-1-② 装反 = 101 处硬短 (板白打) · V-3c 必装件落不进 = 板子不完整 (板白打)** ★
★**并且: 它们今天【既不在清单、也不在作业包 §0.2③、也不在任何闸的标记里】⇒ 没有任何一道机器闸会红 ⇒ 「闸全绿 ⇒ 可以动板」这个推论今天是假的** ★ ★
★**⇒ 板那一趟若照今天的 §2 (33 条) + §0.2③ (7 项) 执行, 这 5 条【一条都不会被做】★** ★

### §1.5 · ★本单【不重复】谁 (★边界声明★)

★**ISS-404 查的是「闸挂链覆盖率」(闸有没有挂进 `state/gate_check.py`) · ISS-406 查的是「门禁链 18 道闸被调用时用哪一档」 · ISS-409 查的是「投产/放行链的调用档位」 ⇒ 三者都查的是【闸本身】; ★**本单查的是【板侧改动全集 与 否决项清单 之间的差集】—— 被查对象是【板侧项清单 + 作业包 §0.2 ③ + 否决项清单】, 不是闸 ⇒ 不重复** ★ ★
★**也不推翻它们**: 本单只**新开**一道闸 (零挂链), 不改任何既有闸的判据。 ★

---

## §2 · 表 (a) · 5 条否决项 × 各自的板侧动作 × 是否在 §2 清单 × 是否在 §0.2 ③ × 是否在 26 MARKERS × 是否在 SOURCES

★**读法**: 「在 §2 清单」= 该板侧动作 (不是该位号!) 能在 §2 逐条表里查到对应条目; 「在 26 MARKERS」= 该动作涉及的位号在覆盖度闸的标记集里。★**「位号在」≠「动作在」★ —— 这正是 §1.3 ⑫ 那条盲区。★

| 否决项 | 板侧动作 (★若要满足这条否决项, 板面上必须发生什么★) | 在 §2 清单? | 在 §0.2 ③? | 在 26 MARKERS? | 来源单在 SOURCES? | 判定 |
|---|---|---|---|---|---|---|
| ★**V-1** ★ (SoM 座 pin1「哪一排」) | ★**V-1-②: 4 个 SoM 座 (J_SOM_P1..P4) 加 pin-1 极性丝印/缺口标注 (F.SilkS)【板 md5 会变】★** | ✘ | ✘ | ✘ (MARKERS 全是位号, 无丝印类) | n/a | ★**★差集-甲 (真空洞)★** ★ |
| ★**V-1-①** (排归属只靠推断) | 本板几何不动 —— 定案手段 = 样件通电对称性 (V-1 表手段⑤) / 1:1 打印治具 (⑥) / 绕法 1 转接板摘出去 | n/a | n/a | n/a | n/a | ★**非板侧项** (★理由见 §5 注册表 R-V1a★) |
| ★**V-1-③** (4 座之间脚序/朝向一致性) | 现状未测 ⇒ 属【核验项】; 若不一致 ⇒ 说明符号/脚表侧错 (⇒ 板可能要改, 但那是 V-3 的族) | n/a | n/a | n/a | n/a | ★**非板侧项** (★理由见 §5 注册表 R-V1c★) |
| ★**V-1-④** (land 几何 vs Hirose 原图) | 现状已满足 (实测: pad 0.2×0.7 / 排距 3.08 / 跨距 19.6 与原厂一致) ⇒ 改后复测, 复测不是板侧改动 | n/a | n/a | n/a | n/a | ★**非板侧项** (★理由见 §5 注册表 R-V1d★) |
| ★**V-2** (装反也能通 = 不可行) | 本板几何不动 —— 它是【判据约束】(不许把设计做成装反也能通); 其板侧对策 = V-1② 的丝印 ⇒ 由 V-1② 承载 | n/a | n/a | n/a | n/a | ★**非板侧项** (★理由见 §5 注册表 R-V2★) |
| ★**V-3** (5 个 ref 封装与脚号不自洽) | ★**V-3-①+②: `Q1`/`Q2` → VSON-8 3.3×3.3 · `U_BATPROT` → WSON-6 1.5×1.5 · `U_LDO_S28` → X2SON(DQN) 1.0×1.0 · `U_SUPV` → SOT-23-6 · + 同族 6 只 TPS7A20 封装几何一并改正【板 md5 会变】★** | ✘ (只有 B03=补 pad3 / B04=DNP / B06=Value 属性) | ✘ | △ (U_LDO_S28/U_SUPV/TPS7A20 在, 但命中的都是别的动作; Q1/Q2/U_BATPROT 不在) | ✘ (ISS-354 ∉ SOURCES) | ★**★差集-乙 (换域登记)★** ★ |
| ★**V-3b** (Q1/Q2 的 pad→net 栅/漏/源错位) | ★**Q1/Q2 板面 pad→net 按真实脚号重排 (pad2=G/pad3=S/pad4=G/pad5-8=D) + 拆 `BAT_GATE` 共网 + 符号补 8 脚【板 md5 会变】★** | ✘ (本机实算: §2 全文 `BAT_GATE`/`CSD16406Q3`/`BQ2970` 命中数 = 0) | ✘ | ✘ (Q1/Q2 不在 26 MARKERS) | ✘ | ★**★差集-乙 (换域登记)★** ★ |
| ★**V-3c** (两只必装负载开关 land) | ★**`U_EN_SW`/`U_PWR_SW` land 换成 UQFN-4 (RAA) 真 land (4 脚单排 @0.4 mm pitch, 0.85×0.75 mm)【板 md5 会变】★** | ✘ (§2 全文 `U_PWR_SW`/`UQFN` 命中数 = 0) | ✘ | ✘ (只有 U_EN_SW, 没有 U_PWR_SW) | ✘ | ★**★差集-甲 (真空洞)★** ★ |

★**表 (a) 小结 (★本单最硬的一句★)**: ★**5 条否决项里, 板侧动作 = 5 个 (丝印 / 5-ref 封装 / 6 同族 LDO 封装几何 / Q1·Q2 pad→net / 负载开关 land) —— 5 个全部不在「板侧项全集」里; 其中 2 个是【连另一道闸都看不见】的真空洞** ★

---

## §3 · 表 (b) · 全部 §2 条目 (逐条从 §7 JSON 块实读) × 反查它在哪个来源单

★**用途**: ★**给 main 看「§2 清单今天到底由哪些来源单喂出来」—— 11 个来源单一共 33 条, 唯独【ISS-354 一条都没有】★** ★

| # | id | `source_iss` (★反查来源单★) | step | 板侧动作要点 | 覆盖通道 |
|---|---|---|---|---|---|
| 1 | `B01_REF_SUFFIX` | ISS-266 | S1 | 186 个封装位号加 `_1` 后缀 | ★`WP02_BINDING` ④★ |
| 2 | `B02_C_VBUS_GND` | ISS-266 | S2 | `C_VBUS_GND` 从 demo 主 PCB 拿掉 | ★`WP02_BINDING` ⑤★ |
| 3 | `B03_ULDO_S28_PAD3` | ISS-239 | S2 | `U_LDO_S28` 补 pad3 (EN) —— ★**A 案才补**★ | MARKERS `U_LDO_S28` |
| 4 | `B04_R_SUPV_DIV_DNP` | ISS-244 | S2 | `R_SUPV_DIV1/2` 随 `U_SUPV` 置 DNP (落表侧) | MARKERS `U_SUPV` `R_SUPV_DIV` |
| 5 | `B05_U_EN_SW_VALUE` | ISS-269 | S3 | `U_EN_SW` 的 Value 属性陈旧 (★**不是 land 换封装**★) | MARKERS `U_EN_SW` |
| 6 | `B06_TPS7A20_VALUE` | ISS-239 | S3 | 7 颗 TPS7A20 的 Value 属性陈旧 (★**不是封装几何**★) | MARKERS `TPS7A20` |
| 7 | `B07_ESD_USB_D_3PIN` | ISS-266 | S4 | `D_ESD_USB_D` 2 脚 → 3 脚封装 | ★`WP02_BINDING` ②⑥★ |
| 8 | `B08_ESD_USB_D_NEAR` | ISS-266 | S4 | `D_ESD_USB_D` 挪到 `J_USB_C` ≤3.0 mm | ★`WP02_BINDING` ②⑥★ |
| 9 | `B09_ESD_USB_D_MINUS` | ISS-266 | S4 | USB D− 侧补 ESD | ★`WP02_BINDING` ⑥★ |
| 10 | `B32_V2_NET_RENAME` | ISS-283 | S4 | V-2 网改名: 3 处焊盘网名同趟改 | MARKERS `D_ESD_USB_D` |
| 11 | `B10_Q_AND_LAND` | ISS-244 | S6 | `Q_AND` 占位 land 的 pad↔pin 重排 | MARKERS `Q_AND` |
| 12 | `B11_Q_PG_LAND` | ISS-244 | S6 | `Q_PG` 3 根线重画 (写法A) | MARKERS `Q_PG` |
| 13 | `B12_Q_ENVC_LAND` | ISS-241 | S6 | `Q_ENVC` 占位 land 核一遍 | MARKERS `Q_ENVC` |
| 14 | `B13_ESD_CAM_PAD` | ISS-244 | S6 | `D_ESD_CAM` pad 序反向 | MARKERS `D_ESD_CAM` |
| 15 | `B14_S6_20_COORDS` | ISS-274 | S6 | S6 20 个坐标固化钉位 | MARKERS `R_SEL_D3_P` |
| 16 | `B15_SVC_PORT_SPLIT` | ISS-276 | S6 | 检修口/调试口开口拆成两窗口 | MARKERS `J_DEBUG` `J_UART` |
| 17 | `B16_LED_G_OPTO` | ISS-276 | S6 | `D_LED_G` 落位 (结构侧协同) | MARKERS `D_LED_G` `D_LED_R` |
| 18 | `B30_LED_BRIGHTNESS` | ISS-271 | S6 | 20 mA 档 ⇒ 只重出 BOM (★**footprint 不变 ⇒ 不构成额外板改**★) | — |
| 19 | `B31_P7_TARGET` | ISS-266 | S6 | P7 画哪块板 (只列不代拍) | — |
| 20 | `B33_PIN_LAND_1P27` | ISS-290 | S6 | `J_DEBUG`/`J_UART` land 0.50→1.27 + 钻孔 0.71 | ★`WP02_BINDING` ③★ · MARKERS `J_DEBUG` `J_UART` |
| 21 | `B19_BAT_DET` | ISS-266 | S5 | `R_BAT_DET_1/2` 封装与阻值 | MARKERS `R_BAT_DET_1` |
| 22 | `B17_DNP_43` | ISS-269 | S7 | 43 颗 DNP 位号在板上零标记 (★**丝印标记类**★) | MARKERS `SW_*` `D_LED_*` |
| 23 | `B18_J_CHG_DISAMB` | ISS-247 | S7 | `J_CHG` 位号双义消歧 | MARKERS `J_CHG` |
| 24 | `B25_UNCONNECTED` | ISS-266 | S8 | unconnected 45→0 | MARKERS `C_REGN` `C_VBUS_GND` |
| 25 | `B26_BASELINE` | ISS-266 | S9 | 换基线 (★**改后换基线, 本身不是板改**★) | — |
| 26 | `B27_CHAINGATE` | ISS-266 | S11 | 投产包准入闸转绿 | — |
| 27 | `B28_RELEASE` | ISS-266 | S12 | 留证链 + 盖章 + 发布闸 | — |
| 28 | `B29_WRITEBACK` | ISS-266 | S13 | 回写台账 + 决策页 + 分片 | — |
| 29 | `B20_LAND_8ROWS` | ISS-244 | S10 | 8 行落表残项的 land 同批重画 | MARKERS `D_CHG_LED` `SW_BOOT` `SW_RST` |
| 30 | `B21_C_REGN_4U7` | ISS-241 | S10 | `C_REGN` 4.7 µF/10 V | MARKERS `C_REGN` |
| 31 | `B22_CHG_BOARD_FP` | ISS-241 | S10 | 6 件充电板器件 footprint 待定 (不在本板) | MARKERS `D_ESD_TC` |
| 32 | `B23_ESD_TC_4PAD` | ISS-244 | S10 | `D_ESD_TC` 3 通道件只接 1 通道 | MARKERS `D_ESD_TC` |
| 33 | `B24_Q_PG_PART` | ISS-241 | S10 | `Q_PG` 档位取舍 (选型, 不影响 land 目标) | — |

★**表 (b) 小结**: ★**33 条的来源单 = 11 个 (ISS-239/241/244/247/266/269/271/274/276/283/290) —— ★★`ISS-354` 一条都没有★★ ⇒ ISS-354 的 5 条否决项【从来没有】进过 §2 逐条表** ★
★**⇒ 后果 (本单最关键的推论)**: ★**即使 ISS-354 那道闸 (`HW/check_iss354_mfg_closure.py`) 全绿, §2 清单 + §0.2③ 仍然【不含】这 5 条 ⇒ 板那一趟照 §2 + §0.2③ 做 ⇒ 漏做** ★ ★

---

## §4 · 表 (c) · 差集表: 【已识别但不在全集】的板侧改动逐条

★**每条 4 个字段齐 (★T3 判据要求: 少一条即红★)**: ① 板侧动作 ② 判据命令 (真实存在) ③ 落在哪一步 (S1~S13) ④ 会不会让板 md5 变 ★
★**分级**: ★**甲 = 真空洞 (连另一道闸都看不见 ⇒ 板那一趟 100% 漏做) ★ · 乙 = 换域登记 (在 §9-6 + ISS-354 闸视野内, 但 §2 清单没登记)** ★

| 差集 ID | 分级 | 板侧动作 (①) | 判据命令 (② · 脚本在盘) | 落进步 (③) | 板 md5 会变? (④) | 差集成因 (★为什么两道闸都看不见★) |
|---|---|---|---|---|---|---|
| ★**GAP-1** ★ | ★**甲** ★ | ★**4 个 SoM 座 (J_SOM_P1..P4) 加 pin-1 极性丝印/缺口标注 (F.SilkS)** ★ | ★**`bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len([g for g in f.GraphicalItems() if g.GetLayer()==pcbnew.F_SilkS])) for f in b.GetFootprints() if f.GetReference().startswith('J_SOM_')])"` ⇒ 期望: 4 个座各 ≥1 个 F.SilkS 图元** ★ (脚本 `state/pcbnew_py.sh` 在盘) | ★**S7** ★ (★与 `B17_DNP_43` 同类 = 丝印标记类; 物理上随 S6 布局那一次改板 ⇒ md5 只变一次★) | ★**会** ★ | ★**不带位号的新增图元 ⇒ 26 个位号标记法天然抓不到; 且 §2 里连 `丝印`/`silk`/`极性` 三个词都没有 ⇒ 覆盖度闸块①/块② 都抓不到; 全仓无闸查 SoM 座丝印** ★ |
| ★**GAP-2** ★ | ★**甲** ★ | ★**`U_EN_SW` / `U_PWR_SW` land 换成 UQFN-4 (RAA) 真 land (4 脚单排 @0.4 mm pitch · 0.85×0.75 mm)· 两只都是【必装】** ★ | ★**`bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len(list(f.Pads())), round(pcbnew.ToMM(f.GetBoundingBox().GetWidth()),2)) for f in b.GetFootprints() if f.GetReference() in ('U_EN_SW','U_PWR_SW')])"` ⇒ 期望: 焊盘 4 个 · 外形 0.85×0.75** ★ (脚本在盘) | ★**S6** ★ (★与 `B10`/`B11`/`B12`/`B13` land 类同族★) | ★**会** ★ | ★**`U_PWR_SW` 不在 26 个 MARKERS 里 (只有 `U_EN_SW`); `B05_U_EN_SW_VALUE` 是【Value 属性】不是 land ⇒ 【同位号 · 不同动作】; `check_iss354_mfg_closure.py` 的 `REFS` 不含这两只; `check_part_selection_matrix.py` L62 把它们列进 `OUT_OF_SCOPE` = 显式排除** ★ |
| ★**GAP-3** ★ | ★**乙** ★ | ★**5 个 ref 换最终 OPN 的真封装: `Q1`/`Q2` → VSON-8 3.3×3.3 (8 脚 + 中心 EP) · `U_BATPROT` → WSON-6 1.5×1.5 (DSE) · `U_LDO_S28` → X2SON/DQN 1.0×1.0 · `U_SUPV` → SOT-23-6 (DBV)** ★ | ★**`python3 HW/check_iss354_mfg_closure.py` ⇒ C1 四条 ref 的「现封装 vs 应为封装」逐条「已定位」; + `bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([f.GetReference()+':'+str(f.GetFPIDAsString()) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2','U_BATPROT','U_LDO_S28','U_SUPV')])"`** ★ (两个脚本都在盘) | ★**S6** ★ | ★**会** ★ | ★**§2 里与这 5 个位号相关的只有 B03 (补 pad3) / B04 (DNP) / B06 (Value 属性) —— 【没有一个是换封装】; 改项清单在作业包 §9-6 + ISS-354 闸 C1/C4 视野内 ⇒ 不是真空洞, 但 §2 清单没登记 ⇒ 「照 §2 做」就会漏** ★ |
| ★**GAP-4** ★ | ★**乙** ★ | ★**同族 6 只 TPS7A20 LDO (`U_LDO_IO18`/`U_LDO_L18`/`U_LDO_S12`/`U_LDO_IO33`/`U_LDO_S18B`/`U_LDO_L33`) 的封装几何一并改正** ★ | ★**`python3 HW/check_iss354_mfg_closure.py` + `bash state/pcbnew_py.sh -c "... 按 (kind='TPS7A20') 枚举 6 只 U_LDO_* 的封装/焊盘几何 ..."`** ★ | ★**S6** ★ | ★**会** ★ | ★**V-3-② 逐字: 「只改 5 个 ref 会留下 100+ 个占位封装 ⇒ 板 md5 变第二次」; MARKERS 里的 `TPS7A20` 命中的是 B06 (Value 属性) ⇒ 同位号不同动作** ★ |
| ★**GAP-5** ★ | ★**乙** ★ | ★**`Q1`/`Q2` 板面 pad→net 按真实脚号重排 (pad2=G/pad3=S/pad4=G/pad5-8=D) + 拆 `BAT_GATE` 共网 + 符号补 8 脚 (符号侧缺口 ⇒ 板面网名跟着改)** ★ | ★**`bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2')])"` ⇒ 期望: 无焊盘挂 `BAT_GATE` 且 pad 号与真实脚号对齐; + `python3 HW/check_netlist_selfconsistency.py --expect-resolved`** ★ | ★**S6** ★ (★land 重画随 S6, 走线随 S8 同一次布局完★) | ★**会** ★ | ★**§2 全文 `BAT_GATE`/`CSD16406Q3`/`BQ2970` 命中数 = 0; `Q1`/`Q2` 不在 26 个 MARKERS; 改项清单在 §9-6-1b + §9-6-2** ★ |

★**表 (c) 小结**: ★**差集 = 5 条 (甲 2 + 乙 3) · 5 条全部会让板 md5 变 ⇒ 5 条全部必须落在「板只改一次」那一趟 ⇒ 5 条全部必须进 §2 逐条表 + §0.2③ + 标记集** ★
★**★但今天 §2 只有 33 条、§0.2③ 只有 7 项、标记集只有 26 个位号 ⇒ 5 条一条都没有 ⇒ 板那一趟照清单做必然漏 5 条 ⇒ 板 md5 变第二次 (2-4 周 + 一批板的钱 + 一轮留证链作废)★** ★

---

## §5 · 机器块 (★JSON · 新闸读它 ★)

★**schema**: `board-veto-to-boardside-gap/v1` · ★**不许改格式**: 新闸 `HW/check_onepass_veto_to_boardside_gap.py` 按这份注册表判 (★缺一项即红★) ★

```json
{
  "schema": "board-veto-to-boardside-gap/v1",
  "issue": "ISS-412",
  "generated_by": "hw-lead",
  "generated_at": "2026-11-25",
  "veto_items": [
    {
      "id": "V-1",
      "disposition": "boardside",
      "actions": ["A-SILK-SOM-PIN1"],
      "note": "V-1 段内只有 V-1-② 产生板侧动作; ①③④ 见 non_board_side"
    },
    {
      "id": "V-2",
      "disposition": "non_board_side",
      "reason": "V-2 是【判据约束】(不许把设计做成装反也能通), 本板几何不动; 其板侧对策 = V-1② 的丝印 ⇒ 由 A-SILK-SOM-PIN1 承载 ⇒ 不重复计账",
      "actions": []
    },
    {
      "id": "V-3",
      "disposition": "boardside",
      "actions": ["A-FP-5REF-SWAP", "A-FP-6LDO-TPS7A20"]
    },
    {
      "id": "V-3b",
      "disposition": "boardside",
      "actions": ["A-PADNET-Q1Q2"]
    },
    {
      "id": "V-3c",
      "disposition": "boardside",
      "actions": ["A-LAND-LOADSW"]
    }
  ],
  "non_board_side": [
    {
      "id": "V-1-①",
      "reason": "排归属定案 = 样件通电对称性 (V-1 表手段⑤) / 1:1 打印治具 (⑥) / 绕法 1 转接板摘出去 ⇒ 本板几何不动 ⇒ 非板侧项; 若定案结果为『本板两排反』则本板要改 ⇒ 条件性 ⇒ 登记为 need 交 main (见交卷页 6 问句 ①)"
    },
    {
      "id": "V-1-③",
      "reason": "4 座之间脚序/朝向一致性 = 核验项 (现状未实测); 若不一致则说明符号/脚表侧错 ⇒ 归 V-3 族 ⇒ 本条本身不产生板侧改动 ⇒ 非板侧项"
    },
    {
      "id": "V-1-④",
      "reason": "SoM 座 land 焊盘几何 = 【现状已满足】(实测 pad 0.2×0.7 / 排距 3.08 / 跨距 19.6 与 Hirose 原厂推荐图一致) ⇒ 只需改后复测; 复测不是板侧改动 ⇒ 非板侧项"
    }
  ],
  "actions": [
    {
      "id": "A-SILK-SOM-PIN1",
      "veto_refs": ["V-1"],
      "gap_id": "GAP-1",
      "gap_class": "A_void",
      "boardside_action": "4 个 SoM 座 (J_SOM_P1..P4) 加 pin-1 极性丝印/缺口标注 (F.SilkS)",
      "probe_tokens": ["F.SilkS", "极性", "pin-1 丝印", "J_SOM_P1"],
      "kind": "silkscreen_annotation",
      "refdes": [],
      "blind_class": ["no_refdes_marker_blind"],
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len([g for g in f.GraphicalItems() if g.GetLayer()==pcbnew.F_SilkS])) for f in b.GetFootprints() if f.GetReference().startswith('J_SOM_')])\"",
      "criterion_scripts": ["state/pcbnew_py.sh"],
      "step": "S7",
      "changes_board_md5": true,
      "covered_by_item": null
    },
    {
      "id": "A-LAND-LOADSW",
      "veto_refs": ["V-3c"],
      "gap_id": "GAP-2",
      "gap_class": "A_void",
      "boardside_action": "U_EN_SW / U_PWR_SW 的 land 换成 UQFN-4 (RAA) 真 land (4 脚单排 @0.4 mm pitch, 0.85x0.75 mm); 两只都是必装",
      "probe_tokens": ["U_PWR_SW", "UQFN-4", "TPS22991RAA land"],
      "kind": "footprint_swap",
      "refdes": ["U_EN_SW", "U_PWR_SW"],
      "blind_class": ["new_refdes_not_in_MARKERS", "same_marker_different_action"],
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len(list(f.Pads()))) for f in b.GetFootprints() if f.GetReference() in ('U_EN_SW','U_PWR_SW')])\"",
      "criterion_scripts": ["state/pcbnew_py.sh"],
      "step": "S6",
      "changes_board_md5": true,
      "covered_by_item": null
    },
    {
      "id": "A-FP-5REF-SWAP",
      "veto_refs": ["V-3"],
      "gap_id": "GAP-3",
      "gap_class": "B_registered_elsewhere",
      "boardside_action": "Q1/Q2 -> VSON-8 3.3x3.3 (8 脚 + 中心 EP); U_BATPROT -> WSON-6 1.5x1.5 (DSE); U_LDO_S28 -> X2SON/DQN 1.0x1.0; U_SUPV -> SOT-23-6 (DBV)",
      "probe_tokens": ["CSD16406Q3", "BQ2970", "TPS3808G01DBVR", "TPS7A2028DQNR"],
      "kind": "footprint_swap",
      "refdes": ["Q1", "Q2", "U_BATPROT", "U_LDO_S28", "U_SUPV"],
      "blind_class": ["new_refdes_not_in_MARKERS", "same_marker_different_action"],
      "criterion_cmd": "python3 HW/check_iss354_mfg_closure.py",
      "criterion_scripts": ["HW/check_iss354_mfg_closure.py"],
      "step": "S6",
      "changes_board_md5": true,
      "covered_by_item": null
    },
    {
      "id": "A-FP-6LDO-TPS7A20",
      "veto_refs": ["V-3"],
      "gap_id": "GAP-4",
      "gap_class": "B_registered_elsewhere",
      "boardside_action": "同族 6 只 TPS7A20 LDO (U_LDO_IO18/U_LDO_L18/U_LDO_S12/U_LDO_IO33/U_LDO_S18B/U_LDO_L33) 的封装几何一并改正",
      "probe_tokens": ["TPS7A20 封装几何", "U_LDO_IO18", "U_LDO_S18B"],
      "kind": "footprint_swap",
      "refdes": ["U_LDO_IO18", "U_LDO_L18", "U_LDO_S12", "U_LDO_IO33", "U_LDO_S18B", "U_LDO_L33", "TPS7A20"],
      "blind_class": ["new_refdes_not_in_MARKERS", "same_marker_different_action"],
      "criterion_cmd": "python3 HW/check_iss354_mfg_closure.py",
      "criterion_scripts": ["HW/check_iss354_mfg_closure.py"],
      "step": "S6",
      "changes_board_md5": true,
      "covered_by_item": null
    },
    {
      "id": "A-PADNET-Q1Q2",
      "veto_refs": ["V-3b"],
      "gap_id": "GAP-5",
      "gap_class": "B_registered_elsewhere",
      "boardside_action": "Q1/Q2 板面 pad->net 按真实脚号重排 (pad2=G/pad3=S/pad4=G/pad5-8=D) + 拆 BAT_GATE 共网 + 符号补 8 脚",
      "probe_tokens": ["BAT_GATE 共网", "CSD16406Q3", "pad->net 重排"],
      "kind": "pad_net_remap",
      "refdes": ["Q1", "Q2"],
      "blind_class": ["new_refdes_not_in_MARKERS"],
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2')])\"",
      "criterion_scripts": ["state/pcbnew_py.sh", "HW/check_netlist_selfconsistency.py"],
      "step": "S6",
      "changes_board_md5": true,
      "covered_by_item": null
    }
  ],
  "baselines": {
    "board_md5": "611b869e13518c3c023fb178f91a0075",
    "board_size": 4940213,
    "board_mtime": "2026-11-06 07:07:17.362193413",
    "preflight_item_count": 33,
    "markers_count": 26,
    "sources_count": 11,
    "wp02_3_subitems": 7,
    "outbox_manifest": {
      "digest": "098539a001f662415997f869d6725655",
      "file_count": 22,
      "note": "★digest = md5( ★按 relpath 排序的『<file md5>  <relpath>』行串★ ) · 覆盖 state/outbox 递归 22 个文件 (含 attach/ 子目录 3 个) ★"
    }
  },
  "patch_proposals_for_main": [
    {
      "id": "P1",
      "target": "HW/check_onepass_preflight_coverage.py",
      "line_hint": "L98-L100 (SOURCES)",
      "change": "SOURCES 加 ISS-354",
      "why": "不放宽任何判据 (只加来源成员), 但不加 ⇒ 任何 source_iss=ISS-354 的新条目必被判『来源不明』⇒ 落不进清单",
      "risk_if_not_done": "5 条差集永远进不了 §2 逐条表"
    },
    {
      "id": "P2",
      "target": "HW/check_onepass_preflight_coverage.py",
      "line_hint": "L86-L92 (MARKERS)",
      "change": "MARKERS 加 U_PWR_SW (26 -> 27)",
      "why": "U_PWR_SW 是必装件且 land 要换封装; 标记集漏了它 ⇒ 覆盖度闸块① 对这只件零敏感",
      "risk_if_not_done": "GAP-2 (甲类) 无标记保护"
    },
    {
      "id": "P3",
      "target": "HW/check_onepass_preflight_coverage.py",
      "line_hint": "L255-L262 (WP02_BINDING)",
      "change": "WP02_BINDING 加 ⑧ 键, 绑到新增清单条目 (GAP-1 丝印 + GAP-2 负载开关 land + GAP-3/4/5 换封装族)",
      "why": "ISS-343 加严块只认作业包 §0.2③ 的 7 个子项; 新增的 5 条若不登记进 §0.2③, 加严块对它们零敏感",
      "risk_if_not_done": "5 条差集即使进了 §2, 也没有绑定约束"
    },
    {
      "id": "P4",
      "target": "HW/PCB/BOARD_ONEPASS_PREFLIGHT.md",
      "line_hint": "§2 逐条表 + §7 JSON 块",
      "change": "新增 5 条清单条目 (建议 id = B34_SOM_PIN1_SILK / B35_LOADSW_UQFN4_LAND / B36_FP_5REF_SWAP / B37_FP_TPS7A20_FAMILY / B38_Q1Q2_PADNET), source_iss=ISS-354",
      "why": "§2 = 板侧项全集的真源; 不加 ⇒ 板那一趟照 §2 执行必然漏 5 条",
      "risk_if_not_done": "★板 md5 变第二次★"
    },
    {
      "id": "P5",
      "target": "HW/PCB/BOARD_ONEPASS_WORKPACKET.md",
      "line_hint": "§0.2 ③ 那一行",
      "change": "板侧改动清单 7 项 -> 12 项 (加 ⑧ 丝印 / ⑨ 负载开关 land / ⑩ 5-ref 换封装 / ⑪ 6 同族 LDO 封装几何 / ⑫ Q1·Q2 pad→net 重排)",
      "why": "§0.2③ 是「板只改一次」那一趟的开工前置清单; 不加 ⇒ 那一趟的开工前置少 5 条",
      "risk_if_not_done": "★板 md5 变第二次★"
    },
    {
      "id": "P6",
      "target": "HW/check_onepass_veto_to_boardside_gap.py",
      "line_hint": "本页 §5 机器块",
      "change": "★**本单不挂链; 是否挂进 state/gate_check.py 由 main 拍** ★",
      "why": "本闸裸跑 rc=1 (红的是现状); 挂链后会成为「板只改一次」那一趟的开工前置闸",
      "risk_if_not_done": "差集继续无人盯"
    }
  ]
}
```

---

## §6 · 机器闸设计 (★`HW/check_onepass_veto_to_boardside_gap.py` · T1~T5★)

| 判据 | 要求 (★brief §2.1★) | ★**本闸实现** ★ |
|---|---|---|
| ★**T1 否决项集合自洽 (fail-closed)** ★ | ★**从 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的附录段里【实读】出每条否决项 (★按标题行实读, 不许手抄清单★) ⇒ 读不到 / 读出 0 条 ⇒ 判红** ★ | ★**按 `### ★V-` 标题行实读 ISS-354 追加段 ⇒ 得 {V-1, V-2, V-3, V-3b, V-3c}; 读出 0 条 ⇒ 红; 与 §5 注册表双向对拍 (注册表多一条 / 少一条 ⇒ 都红) ★** |
| ★**T2 每条否决项必须落进「板侧项全集」或被显式登记为【非板侧项 + 理由】** ★ | ★**差集 ⇒ 判红并点名是哪一条 (★现状必红★)** ★ | ★**实读 §2 的 33 条 items + 作业包 §0.2③ 那一行 + 26 个 `MARKERS` ⇒ 逐个动作算「有没有被登记」; 没被登记 ⇒ 该动作进差集 ⇒ 判红 + 点名 (甲 2 + 乙 3) ★** |
| ★**T3 差集项必须带齐 4 个字段** ★ | ★**板侧动作 · 判据命令 (真实存在) · 落在哪一步 (S1~S13) · 会不会让板 md5 变 ⇒ 少一条判红** ★ | ★**逐个差集项校验 4 字段非空 + `step` ∈ S1~S13 + `criterion_scripts` 里的每个脚本在盘上真实存在 + `changes_board_md5` ∈ {true,false}; `changes_board_md5=true` 时 `step` 不许落在 S9/S11/S12/S13 (那四步不改板面) ★** |
| ★**T4 覆盖度闸的盲区点名** ★ | ★**判: 有没有哪条板侧改动【带新位号但不在 MARKERS 里】、或【不带位号 (丝印/标注类) ⇒ 任何位号标记法都抓不到】 ⇒ 判红并列出** ★ | ★**逐个差集项按 `refdes` 与 26 个 `MARKERS` 对拍: ① refdes 为空 ⇒ 判「位号标记法盲区」 ② 有 refdes 且不在 `MARKERS` 里 ⇒ 判「新位号未进标记集」 ③ refdes 都在 `MARKERS` 里但动作没被登记 ⇒ 判「同位号 · 不同动作」★** |
| ★**T5 零挂链 + 板指纹自证** ★ | ★**`grep -c` 本闸名在 `state/gate_check.py` = 0; 板 md5/mtime/size 与开工前逐字相同; `state/outbox/` 未动** ★ | ★**三项逐条实测 (板指纹写死基线 + outbox 20 件逐件 md5 对拍 §5 `outbox_manifest`) ★** |

★**★闸的设计纪律 (★与既有闸同款方向纪律★)**: ★**本闸【只加严】: 不改任何既有闸的判据; 判红的是【现状】, 不是闸故障; 闸本身零挂链, 由 main 决定是否挂** ★ ★

---

## §7 · 边界自证 + 交给 main 的补丁建议

### §7.1 · ★★精确到行的补丁建议 (★只写在【本页】, 一行都没落进既有文件★) ★★

★**★main 要让这 5 条差集真正进「板侧项全集」, 需要 6 处改动 (★顺序有依赖: P1 必须最先★)** ★

| # | 目标文件 | 行锚 | 改什么 | 为什么必须 | 不改的后果 |
|---|---|---|---|---|---|
| ★**P1** ★ | `HW/check_onepass_preflight_coverage.py` | ★**L98-L100 (`SOURCES`)** ★ | ★**`SOURCES` 加 `"ISS-354"` (11 -> 12)** ★ | ★**不加 ⇒ 任何 `source_iss=ISS-354` 的条目被判「来源不明」直接红 ⇒ 新条目根本落不进 §2** ★ | ★**5 条差集永远进不了清单** ★ |
| ★**P2** ★ | `HW/check_onepass_preflight_coverage.py` | ★**L86-L92 (`MARKERS`)** ★ | ★**`MARKERS` 加 `"U_PWR_SW"` (26 -> 27)** ★ | ★**`U_PWR_SW` 是必装件 + land 要换封装, 标记集漏它 ⇒ 覆盖度闸块① 对这只件零敏感** ★ | ★**GAP-2 (甲类真空洞) 无标记保护** ★ |
| ★**P3** ★ | `HW/check_onepass_preflight_coverage.py` | ★**L255-L262 (`WP02_BINDING`)** ★ | ★**`WP02_BINDING` 加 ⑧ 键, 绑到 §7.1-P4 新增的 5 条清单条目** ★ | ★**ISS-343 加严块只认作业包 §0.2③ 的 7 个子项; 5 条差集若不登记进 §0.2③, 加严块对它们零敏感** ★ | ★**5 条进了 §2 也无绑定约束** ★ |
| ★**P4** ★ | `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` | ★**§2 逐条表 + §7 JSON 块 (两处必须同步!)** ★ | ★**新增 5 条 (建议 id: `B34_SOM_PIN1_SILK` / `B35_LOADSW_UQFN4_LAND` / `B36_FP_5REF_SWAP` / `B37_FP_TPS7A20_FAMILY` / `B38_Q1Q2_PADNET`), `source_iss=ISS-354`, `step` = S7 / S6 / S6 / S6 / S6, `evidence` 按 §4 各条标 `[实测]`/`[官网]`** ★ | ★**§2 = 板侧项全集的真源 (覆盖度闸块①/块② 都读它)** ★ | ★**★板那一趟照 §2 执行必然漏 5 条 ⇒ 板 md5 变第二次★** ★ |
| ★**P5** ★ | `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` | ★**§0.2 ③ 那一行 (L47)** ★ | ★**板侧改动清单 7 项 -> 12 项 (加 ⑧ 4 座 pin-1 极性丝印 / ⑨ 负载开关 UQFN-4 land / ⑩ 5-ref 换封装 / ⑪ 6 同族 TPS7A20 封装几何 / ⑫ Q1·Q2 pad→net 重排 + 拆共网)** ★ | ★**§0.2③ = 「板只改一次」那一趟的【开工前置清单】(★主明写: 「下面每一条勾掉才允许动板」★)** ★ | ★**★那一趟的开工前置少 5 条 ⇒ 板侧改动做不全★** ★ |
| ★**P6** ★ | `state/gate_check.py` | ★**钉板闸链 (L263-L274 那一段)** ★ | ★**是否把 `HW/check_onepass_veto_to_boardside_gap.py` 挂进去 ⇒ ★**main 拍, 本单不挂 (零挂链)** ★ | ★**挂链后它会成为「板只改一次」那一趟的开工前置闸 (裸跑 rc=1 ⇒ 现状必红, 修完 §7.1 P1~P5 后转绿)** ★ | ★**差集继续无人盯** ★ |

★**★补丁顺序 (★有依赖, 不许乱序★)**: ★**P1 (SOURCES) → P4 (§2 + §7 两条) → P2 (MARKERS) → P3 (WP02_BINDING) → P5 (§0.2③) → 复跑 `HW/check_onepass_preflight_coverage.py` (必须仍 rc=0) → 复跑本闸 (应从 rc=1 转 rc=0) → 最后 P6 挂链 (main 拍)** ★
★**★每一步的复跑命令 (★给 main 的验收口径★)**: ★**`python3 HW/check_onepass_preflight_coverage.py` (rc 必须 0) · `python3 HW/check_onepass_preflight_coverage.py --selftest` (rc=0) · `python3 HW/check_onepass_veto_to_boardside_gap.py` (修完前 rc=1 ⇒ 修完 rc=0) · `python3 HW/check_onepass_veto_to_boardside_gap.py --selftest` (rc=0 末行 `ALL TESTS PASS`) · `python3 state/merge.py` (rc=0) · `python3 state/gate_check.py` (Q1 18/18)** ★

### §7.2 · ★★边界自证 (★本单改了自己哪些东西 / 为什么 / 判据常量有没有动★★) ★★

| 项 | 自证口径 |
|---|---|
| ★**本单新建的文件 (只有 4 个 + 留证/沙盒)** ★ | ★**① 本页 `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` ② 新闸 `HW/check_onepass_veto_to_boardside_gap.py` ③ 交卷页 `HANDOFF/2026-11-25_hw-lead_ISS412_板侧项全集漏项审计与闸.md` ④ `state/fragments/hw.yaml` (走 `state/frag_write.py`)** ★ |
| ★**本单改动的既有文件: 零** ★ | ★**`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` / `BOARD_ONEPASS_WORKPACKET.md` / `HW/check_onepass_preflight_coverage.py` / `HW/check_iss354_mfg_closure.py` / `state/gate_check.py` / `state/merge.py` / 板文件 / 网表 / 脚表 / BOM —— 全部零改动 (md5 与开工前逐字相同)** ★ |
| ★**判据常量有没有动** ★ | ★**既有闸的 `MARKERS` / `SOURCES` / `WP02_BINDING` 一个字符未动; 本闸的所有常量只写在【本页 §5 机器块】里, 改常量 = 改本页 (由 main 拍)** ★ |
| ★**本单不做的事 (留痕·防误会)** ★ | ★**不代拍 (6 条问句交 main) · 不自签 `state/issue_log.yaml` · 不挂链 · 不外发 · 不写板 · 不落表 · 不重跑 4.9 MB 板文件扫描 (题面读数直接用)** ★ |

### §7.3 · ★★留给 main 的 6 条问句 (★一条都不许代拍★) ★★

| # | 问句 | 本单的倾向 (★只登记倾向, 不代拍★) | 影响 |
|---|---|---|---|
| ① | ★**V-1-① (排归属) 走哪条路: 样件通电对称性 (V-1 表手段⑤) / 1:1 打印治具 (⑥) / 绕法 1 转接板摘出去?** ★ | ★**主明写「绕法 1 代价最低·本单推荐」⇒ 本单照抄登记, 但排向定案是老板/老板拍范畴 ⇒ 不代拍** ★ | 决定 §2 清单里 V-1 族要不要再加一条「排向定案后可能改本板」的**条件项** |
| ② | ★**§7.1 P1 (给 `SOURCES` 加 ISS-354) 你批不批?** ★ | ★**批** (★只加成员不放宽判据, 且不加则 5 条永远进不了清单★) | 决定 P4 能不能做 |
| ③ | ★**§7.1 P2 (给 `MARKERS` 加 `U_PWR_SW`, 26 -> 27) 你批不批?** ★ | ★**批** (★只加成员★) | GAP-2 (甲类真空洞) 的标记保护 |
| ④ | ★**§7.1 P3 (给 `WP02_BINDING` 加 ⑧ 键绑 5 条新条目) 你批不批?** ★ | ★**批** (★这是 ISS-343 加严块的自然延伸★) | 5 条进了 §2 之后有没有绑定约束 |
| ⑤ | ★**§7.1 P4/P5 (§2 加 5 条 + §0.2③ 7 项 -> 12 项) 你批不批?** ★ | ★**批** (★这是「板只改一次」纪律的核心: 全集必须真全★) | ★**★不批 = 板 md5 变第二次★** ★ |
| ⑥ | ★**新闸要不要挂进 `state/gate_check.py` (§7.1 P6)?** ★ | ★**本单零挂链 ⇒ 由你拍** ★ | 差集以后有没有人盯 |

---

★**★本单的诚实边界 (★最后再说一遍★)** ★
★**① 本页所有读数 = 本机实读 / 实算 (题面给的直接用, 未重跑 4.9 MB 板扫描) · ② 差集 5 条 (甲 2 + 乙 3) —— 甲类是「连另一道闸都看不见」的真空洞, 乙类是「换域登记」(§9-6 + ISS-354 闸看得见, 但 §2 清单没登记) —— ③ 本单零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签 issue_log · ④ 所有补丁只写成【精确到行的建议】交 main, 一行都没落进既有文件** ★ ★
