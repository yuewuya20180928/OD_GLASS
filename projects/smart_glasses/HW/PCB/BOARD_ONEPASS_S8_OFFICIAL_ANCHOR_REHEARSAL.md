# BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_REHEARSAL · S8 官方锚点臂 (方案 A) 可布通性预演真相页

> ★**单号**: ISS-420 · ★**派活**: 项目总工 (main / moli) · ★**执笔**: hw-lead (硬件总工) · ★**时刻**: 2026-11-29 21:4x (Asia/Shanghai)
> ★**★回填 (2026-11-30 04:2x)★**: ★**臂已于 2026-11-29 23:41:34 跑完 ⇒ §2 的 unc / DRC / 段数·过孔数 / 退铜名单·差分死腿 四行已回填成【本机实读数】(★每行带出处★); ★§0 结论表同步更新; ★回填只动本单自建页的这几格 ⇒ ★既有页 (`LAYOUT_FIX_SPEC.md` / `BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md`) 一个字未动★** ★
> ★**★回填用的数是本机现读 (2026-11-30 04:1x~04:2x 复核, ★与交卷页 §B9 / §B10 一致★)★**: ★**unc = 29 · DRC = 1 · 段 4947 / 过孔 659 · 退铜名单 = 1 (`CSI_MCLK_SRC`) · 差分死腿 = 0 · 名单制闸 = REJECT★** ★
> ★**性质**: ★**纯分析 + 新建机器闸 + 沙盒预演 · 零写板 · 零落表 · 零改既有闸判据 · 零改生成器代码** ★
> ★**本单【不是】**: ★**开臂改板 / 跑路由改板 / 动板 / 落表 / 改网表真源** ★ (★「板只改一次」铁律★)
> ★**本页所有坐标 / 交叉数 / 几何判定 = 本机现读 + 本机现算 (★零抄任何 agent 报告★)** ★

---

## §0 · 一句话结论

★**一句话**: ★**「官方锚点臂 (方案 A: 20 个器件钉回官方板坐标 + `R_SEL_D3_P` 换位到 (122.30, 5.50)) 在几何层【全部转绿】—— lane 交叉数 45→0、ISS-417 的 T3/T4 阻塞冲突 0 (★官方锚点臂是盘上第一个 0 阻塞的配方★); 但【沙盒实跑读数】显示它【并没有把 unc 45 归零】⇒ ★**这条路真正还差的不是布局, 是【路由器工艺漂移 + 板形/层数 (方案 C)】** ★**

★**★★沙盒臂实跑后的最终口径 (★2026-11-30 04:2x 回填·臂 2026-11-29 23:41:34 跑完·★本机实读★)★★**: ★**unc 45 → 29 (★28 个网名★) · DRC 违规 = 1 (★clearance 1 条·逐字「Clearance violation ( clearance 0.2000 mm; actual 0.1634 mm)」★) · 走线段 4947 / 过孔 659 · 退铜名单 = 1 个网 (`CSI_MCLK_SRC`) · 差分死腿 = 0 对 · 逐网孤岛变多 = 7 个网 (BAT / CSI_D0_CK_N / CSI_MCLK / CSI_MCLK_SRC / KEY_VOL_P / LED_B / VBUS_DET_D) · 名单制闸判决 = REJECT** ★
⇒ ★**几何层 (布局) 确实榨干了 (交叉 0 + T3/T4 阻塞 0 + 锚点 20/20 一致) ⇒ ★官方锚点臂【不能】把 unc 45 归零; ★真正还差的是【路由器工艺漂移 (档②自校准: 输入 3798 段 vs 官方 stage-1 17022 段 ⇒ 与官方板不同工艺, 不可直接比)】+【板形/层数 (方案 C)】+【那 29 条 unc 与 1 条 clearance 的收敛】】** ★
⇒ ★**★不许写成「归零路线成立」★** —— ★**它没到 0, 且 G1 缺的那 1 项仍未闭合; ★本臂自己的路由产物只有 4947 段, 官方终板 18092 段 ⇒ 这块板连「同工艺」都算不上, 只能当【可布通性预演】, 不能当【归零证据】★** ★

| 判据 | 现盘 (官方板 md5 `611b869e`) | 左上臂 (ISS-325 配方) | ★**官方锚点臂 (方案 A)** ★ | 判决 |
|---|---|---|---|---|
| lane 交叉数 (位序判据, §2.2) | ★**8** ★ | ★**45** ★ | ★**0** ★ | ★**PASS** ★ |
| ISS-417 `T3` 几何冲突 (J2/J3/T5) | ★**0** ★ | ★**>0** ★ | ★**0** ★ | ★**PASS** ★ |
| ISS-417 `T4` DSI lane 端子 x ≥ 73.45 | ★**0 违反** ★ | ★**全部违反** ★ | ★**0 违反** ★ | ★**PASS** ★ |
| ★**盘上配方排名 (ISS-417 闸复跑)** ★ | ★**—** ★ | ★**配方 #2 · 阻塞 22** ★ | ★**★配方 #3 · 阻塞 0 · ★★盘上第一个 0 阻塞配方★★** ★ | ★**PASS** ★ |
| `R_SEL_*` 与 SoM 承载区 (x 8..76) 重叠 | ★**名义 1.40 mm² (TP_DSI_D3_P·J1 只记录不阻塞)** ★ | ★**压实体 J2** ★ | ★**名义 1.40 mm² (同官方)** ★ | ★**PASS (判据口径沿用官方)** ★ |
| unconnected (unc) | ★**45** ★ | ★**>45** ★ | ★**29** ★ (★28 个网名★) | ★**不通过 (没到 0)★** |
| DRC 违规 | ★**0** ★ | ★**>0** ★ | ★**1** ★ (★链后 15 · 边际净距修复后 1★) | ★**不通过 (必须 0)★** |
| 退铜名单 (官方有铜⇒候选零铜) | ★**— (基线)** ★ | ★**—** ★ | ★**1 个网: `CSI_MCLK_SRC`** ★ | ★**不通过 (必须空)★** |
| 差分死腿 (双边有铜⇒单边零铜) | ★**— (基线)** ★ | ★**—** ★ | ★**0 对** ★ | ★**通过★** |

★**★本单唯一要回答的问题的答案 (★逐层给★)** ★:

| 层 | 「官方锚点臂跑完还差什么」 | 能不能在纯分析层解决 |
|---|---|---|
| ★**布局层** ★ | ★**不缺** ★ —— 20 个坐标已与官方板实测逐个一致 (±0.01mm), lane 交叉 0, ISS-417 的 T3/T4 已全绿 | ★**已解决** ★ |
| ★**路由器层** ★ | ★**缺** ★ —— 实测本机生成器 (`gen_pcb_netlist_board.py` mtime 2026-11-17) 出的路由产物与官方链 stage-1 (md5 `8b33af51` · 17022 段) **不可比** (★`replay_patch_chain.sh` 自校准闸只能判【档②】★) ⇒ ★**unc 读数必须按【同工艺对照臂】比, 不能按官方板直接比** ★ | ★**不能 (要改路由器代码 = 越权)** ★ |
| ★**板形 / 层数层** ★ | ★**缺** ★ —— `LAYOUT_FIX_SPEC.md` §0 逐字: ★**45 条里 23 条是高速 DSI/CSI 腿, 全部要跨 SoM 主体 (x 8..76, y 6..56) ⇒ 官方板自己这 13 条 DSI 腿一根都没布通 ⇒ 官方板就是当前板形的布线天花板** ★ | ★**不能 (板框 / 层数 = 老板拍)** ★ |

---

## §1 · 臂配方与环境快照

### §1-1 · 臂配方 (唯一变量 = `PCB_PART_POS`)

★**对照臂** = `state/iss325_s8_control_v76mz_arms.sh` (2026-11-18 已交卷) ★
★**本臂** = `state/iss420_s8_official_anchor_arm.sh` (★本单新建·TAG `iss420_official_anchor`★) ★
★**env 逐条与 v76mz 相同 ⇒ 唯一差别 = `PCB_PART_POS` 从【左上 10 个 `R_SEL_*`】换成【20 个官方锚点】** ★

★**20 个钉位 (★19 个 = 官方板实测值逐字·1 个 = 方案 A 换位★)**: ★

```
PCB_PART_POS="R_SEL_D0_N:78.90,5.50;R_SEL_D0_P:83.70,5.50;R_SEL_D1_N:88.50,5.50;R_SEL_D1_P:93.30,5.50;R_SEL_CK_N:98.10,5.50;R_SEL_CK_P:102.90,5.50;R_SEL_D2_N:107.70,5.50;R_SEL_D2_P:112.50,5.50;R_SEL_D3_N:117.30,5.50;R_SEL_D3_P:122.30,5.50;TP_DSI_D0_N:75.70,5.50;TP_DSI_D0_P:87.50,79.70;TP_DSI_D1_N:91.90,79.70;TP_DSI_D1_P:96.30,79.70;TP_DSI_CK_N:78.70,79.70;TP_DSI_CK_P:83.10,79.70;TP_DSI_D2_N:100.70,79.70;TP_DSI_D2_P:105.10,79.70;TP_DSI_D3_N:120.50,5.50;TP_DSI_D3_P:75.70,9.50"
```

★**坐标帧**: ★**`B160x100`** (★板 160.00×100.00mm / 8 铜层 / 1.60mm / 186 封装★) ⇒ ★**与 `LAYOUT_FIX_SPEC.md` §3 方案 A 同帧 (★已订正过的那个帧★)** ★
★**19 个「官方锚点」= 本机现读官方板 (md5 `611b869e`) 的封装原点逐字** ★ · ★**1 个 `R_SEL_D3_P` = 方案 A 的换位目标 (122.30, 5.50) —— 官方板原位是 (78.90, 9.50)** ★

★**★官方板 20 个 lane 端子现读表 (★本机实读·零手抄★)** ★:

| ref | 官方板现读 (x, y) | 官方锚点臂钉位 | 来源 |
|---|---|---|---|
| `R_SEL_D0_N` | (78.90, 5.50) | (78.90, 5.50) | ★**官方板现读** ★ |
| `R_SEL_D0_P` | (83.70, 5.50) | (83.70, 5.50) | ★**官方板现读** ★ |
| `R_SEL_D1_N` | (88.50, 5.50) | (88.50, 5.50) | ★**官方板现读** ★ |
| `R_SEL_D1_P` | (93.30, 5.50) | (93.30, 5.50) | ★**官方板现读** ★ |
| `R_SEL_CK_N` | (98.10, 5.50) | (98.10, 5.50) | ★**官方板现读** ★ |
| `R_SEL_CK_P` | (102.90, 5.50) | (102.90, 5.50) | ★**官方板现读** ★ |
| `R_SEL_D2_N` | (107.70, 5.50) | (107.70, 5.50) | ★**官方板现读** ★ |
| `R_SEL_D2_P` | (112.50, 5.50) | (112.50, 5.50) | ★**官方板现读** ★ |
| `R_SEL_D3_N` | (117.30, 5.50) | (117.30, 5.50) | ★**官方板现读** ★ |
| ★**`R_SEL_D3_P`** ★ | ★**(78.90, 9.50)** ★ | ★**(122.30, 5.50)** ★ | ★**方案 A 换位 (★lane 倒挂源★)** ★ |
| `TP_DSI_D0_N` | (75.70, 5.50) | (75.70, 5.50) | ★**官方板现读** ★ |
| `TP_DSI_D0_P` | (87.50, 79.70) | (87.50, 79.70) | ★**官方板现读** ★ |
| `TP_DSI_D1_N` | (91.90, 79.70) | (91.90, 79.70) | ★**官方板现读** ★ |
| `TP_DSI_D1_P` | (96.30, 79.70) | (96.30, 79.70) | ★**官方板现读** ★ |
| `TP_DSI_CK_N` | (78.70, 79.70) | (78.70, 79.70) | ★**官方板现读** ★ |
| `TP_DSI_CK_P` | (83.10, 79.70) | (83.10, 79.70) | ★**官方板现读** ★ |
| `TP_DSI_D2_N` | (100.70, 79.70) | (100.70, 79.70) | ★**官方板现读** ★ |
| `TP_DSI_D2_P` | (105.10, 79.70) | (105.10, 79.70) | ★**官方板现读** ★ |
| `TP_DSI_D3_N` | (120.50, 5.50) | (120.50, 5.50) | ★**官方板现读** ★ |
| `TP_DSI_D3_P` | (75.70, 9.50) | (75.70, 9.50) | ★**官方板现读** ★ |

### §1-2 · 环境快照 (★逐条 + 工具指纹 sha256★)

★**env (★与 v76mz 逐位相同·唯一变量 = `PCB_PART_POS`★)**: ★

```
PCB_LAYERS=8        PCB_ABUDGET_MULT=6    PCB_HALO_MARGIN=0.0625
PCB_BOARD_W=160     PCB_BOARD_H=100
PCB_AREA_BOT=5,58,70,97    PCB_AREA_TOP=78,5,120,36    PCB_AREA_RES=78,38,157,97
PCB_PIN_CONN_CAM=1 PCB_SKIP_PAD_CELLS=1 PCB_PAIR_ESCAPE_EXEMPT=1 PCB_PAIR_EXEMPT_R=0.0
PCB_GND_FIRST=1     PCB_VIA_HALO_MARGIN=0.0   PCB_CONN_GND_ESCAPE=CONN_CAM:4.0
PCB_KEEPOUT=24.0,56.1,35.6,59.6
PCB_PAIR_BEFORE_PWR=1
PCB_PRIORITY_NETS=FSIN_OUT;LIGHT_5V;LIGHT_3V3;I2C_A_SCL;I2C_A_SDA;I2C_B_SCL;I2C_B_SDA;LED_G;LED_G_D;KEY_CAM;JTAG_TDI;SPI_SCLK_BOOT;SPI_MOSI_BOOT;SPI_MISO_BOOT;UART_RX;USB_CC2;BAT_DET;ID_DETECT_0;ID_DETECT_1;JTAG_TDO;JTAG_TMS;UART_TX;LED_B_D
PCB_W_MIN=0.15     PCB_VIA_HALO_CENTER=1    PCB_MERGE_FIX=1     PCB_ESC_ROWNORM=2
PCB_ROUTE_RESERVE=<state/.lastgood/v76mg_reserve.txt 整串>
PCB_PRIO_SPAN_SORT=1    PCB_MEANDER_EDGE=1    PCB_GRID=0.125
PCB_OUT=<项目盘 tmp/iss420/iss420_official_anchor_R.kicad_pcb>
PCB_REPORT=<项目盘 tmp/iss420/iss420_official_anchor_REPORT.txt>
PCB_ALLOW_OFFICIAL=<<★绝不许设·本臂不设★>>
链级: PCB_CHAIN_LOOSE_MARGIN=0.03125
```

★**工具指纹 (sha256 前 16 位, ★本机实算★)** ★:

| 工具 | sha256[:16] | mtime |
|---|---|---|
| `state/gen_pcb_netlist_board.py` | ★`fe131779e12cf3c6`★ | 2026-11-17 05:16:32 |
| `state/gen_pcb_routing.py` | ★`5a5ce4b4cdd94155`★ | ★(随生成器同版)★ |
| `state/replay_patch_chain.sh` | ★`108631861b4ce0fa`★ | ★(历史脚本·一字未改)★ |
| `state/clrfix_iter.sh` | ★`82863eed5f026562`★ | ★(历史脚本·一字未改)★ |
| `state/compare_arm_official.py` | ★`81d7eecc13eeb93a`★ | 2026-11-06 05:21 (★一字未改★) |
| `HW/check_s8_arm_geometry_prescreen.py` | ★`b651bfe7d66f84e6`★ | 2026-11-25 08:44 (★一字未改★) |
| `state/.lastgood/v76mg_reserve.txt` | ★`a9124f088d183b93`★ | 2026-11-10 13:43 (★只读复用★) |
| `HW/PCB/demo_mainboard.kicad_pcb` | ★`01d7eaafbad96e3e`★ | 2026-11-06 07:07:17 (★零写板基线★) |

★**★沙盒纪律自证 (★硬红线★)** ★:

| 项 | 值 |
|---|---|
| ★**官方板 md5 (开工前)** ★ | ★`611b869e13518c3c023fb178f91a0075`★ |
| ★**官方板 size / mtime** ★ | ★4940213 / 2026-11-06 07:07:17.362193413 ★ |
| ★**网表 / 脚表 / BOM md5 (开工前)** ★ | ★`6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8`★ |
| ★**沙盒输出落点** ★ | ★`tmp/iss420/` (板/报告) + `logs/iss420/` (日志/DRC json/env 快照)★ —— ★**一律项目盘**★ |
| ★**`PCB_ALLOW_OFFICIAL`** ★ | ★**绝不许设** ★ ⇒ 本臂 env 快照里写死 `<<绝不许设·本臂不设>>` ★ |
| ★**`HW/PCB/PCB_NETLIST_FILL.txt`** ★ | ★**绝不许覆盖** ★ ⇒ `PCB_REPORT` 指向 `tmp/iss420/` ★ |

---

## §2 · 沙盒实跑读数

★**臂**: `state/iss420_s8_official_anchor_arm.sh` (TAG `iss420_official_anchor`) ★
★**产物落点**: `tmp/iss420/` + `logs/iss420/` + `logs/iss420/03_arm_env_snapshot.txt` ★

| 读数 | 值 | 证据等级 |
|---|---|---|
| ★**lane 交叉数 (官方锚点臂 20 坐标)** ★ | ★**0** ★ | ★**[实测]** ★ |
| ★**lane 交叉数 (官方板现位)** ★ | ★**8** ★ | ★**[实测]** ★ |
| ★**lane 交叉数 (左上臂 ISS-325 配方)** ★ | ★**45** ★ | ★**[实测]** ★ |
| ★**ISS-417 `T3` 几何冲突 (官方锚点臂)** ★ | ★**0 阻塞** ★ | ★**[实测]** ★ |
| ★**ISS-417 `T4` x 红线违反数 (官方锚点臂)** ★ | ★**0** ★ | ★**[实测]** ★ |
| ★**unconnected (unc)** ★ | ★**29** ★ (★28 个网名★) | ★**[实测]** ★ (★`tmp/iss420/chain/final_chain.kicad_pcb.drc.json` → `unconnected_items` 长度 = 29; ★日志 L28/L31/L54 逐字一致★) ★ |
| ★**DRC 违规** ★ | ★**1** ★ (★链后 15 · 边际净距修复后 1★) | ★**[实测]** ★ (★`tmp/iss420/clrfix/clrfix_final.kicad_pcb.drc.json` → `violations` 长度 = 1 (clearance)★) ★ |
| ★**段数 / 过孔数** ★ | ★**段数 = 4947 · 过孔 = 659** ★ | ★**[实测]** ★ (★板文件裸计数 + 名单制闸输出逐字一致★) ★ |
| ★**退铜名单 / 差分死腿名单** ★ | ★**退铜 = 1 个网 (`CSI_MCLK_SRC`) · 差分死腿 = 0 对** ★ | ★**[实测]** ★ (★`state/compare_arm_official.py` 实跑输出★) ★ |
| ★**(参考) 逐网孤岛变多** ★ | ★**7 个网** ★ | ★**[实测]** ★ (★官方 0 项 ⇒ 候选 1 项★) ★ |
| ★**名单制闸判决** ★ | ★**REJECT** (★rc=1★) | ★**[实测]** ★ (★理由: DRC≠0 + 逐网孤岛变多 7 个网★) ★ |

### §2-1 · 臂的实时状态 (★本单收工时刻★)

| 项 | 值 |
|---|---|
| ★**臂启动时刻** ★ | ★**2026-11-29 21:39 (Asia/Shanghai)** ★ |
| ★**臂脚本** ★ | ★`state/iss420_s8_official_anchor_arm.sh` (TAG `iss420_official_anchor`) ★ |
| ★**★臂跑到哪一步** ★ | ★**臂已全部跑完 (2026-11-29 23:41:34, ★日志末行逐字「=== ISS-420 官方锚点臂 全流程结束 2026-11-29 23:41:34 ===」★)** ★ ⇒ ★**裸板: 违规 = 12 / unc = 41 (日志 L11) ⇒ 链后: 段数 4947 / unc = 29 / DRC = 15 (日志 L22/L28/L32) ⇒ 边际净距修复 5 轮: 违规 = 1 / unc = 29 (日志 L54~L78, ★收敛★)** ★ |
| ★**板级过滤** ★ | ★**404/513 行进板 (CHG_BOARD / HINGE 的件不在 demo 主板上)** ★ |
| ★**精确钉位落板** ★ | ★**`[排版] ★精确钉位组 10 个已落板` (= 10 个 `R_SEL_*`; 10 个 `TP_DSI_*` 走 TP 单独一轮的钉位分支, 见 `gen_pcb_netlist_board.py:1057`★)** ★ |
| ★**层数 / 网格** ★ | ★**8 层 / 网格 0.125mm** ★ |
| ★**臂跑完后读数落哪** ★ | ★**`tmp/iss420/chain/final_chain.kicad_pcb` + `tmp/iss420/chain/final_chain.kicad_pcb.drc.json` + `logs/iss420/04_chain.log`; ★新闸裸跑会自动读它 (`logs/iss420/09_iss420_gate_bare.txt`)★** ★ |
| ★**★本页不填任何编的数** ★ | ★**臂已跑完 ⇒ §2 的 unc / DRC / 段数 / 过孔数 / 退铜名单 / 差分死腿 已全部回填成【本机实读数】, 每行带出处 (★见 §2-4★); ★方案 B / C 两条臂本单【跑不了】(★原因逐字写在 §4 与 §5★) ⇒ 继续写【跑不通 + 原因】, 不许拿编的数填** ★ |

### §2-2 · 已经出得了的读数 (★几何层·本机实算·与臂跑不跑无关★)

| 读数 | 官方板现位 | 方案 A (官方锚点臂) | 方案 B | 左上臂 (ISS-325) | 证据 |
|---|---|---|---|---|---|
| ★**lane 交叉数** ★ | ★**8** ★ | ★**0** ★ | ★**8** ★ | ★**45** ★ | ★[实测]★ |
| ★**ISS-417 阻塞冲突数** ★ | ★**0** ★ | ★**0** ★ | ★**0** ★ | ★**10** ★ | ★[实测]★ |
| ★**ISS-417 命中规则** ★ | ★**(无)** ★ | ★**(无)** ★ | ★**(无)** ★ | ★**T4 ×10** ★ | ★[实测]★ |
| ★**T4 x 红线违反数 (x < 73.45)** ★ | ★**0** ★ | ★**0** ★ | ★**0** ★ | ★**10** ★ | ★[实测]★ |
| ★**20 个钉位的 x 范围** ★ | ★**75.70 .. 120.50** ★ | ★**75.70 .. 122.30** ★ | ★**75.70 .. 120.50** ★ | ★**5.50 .. 120.50** ★ | ★[实测]★ |

★**★机器可读证据**: ★`logs/iss420/17_geometry_findings.json` (★官方板 20 个 lane 端子现位 + 4 个配方的交叉数 / 阻塞数 / T4 违反数 / x 范围★) ★

### §2-3 · 关于「unc / DRC / 名单」这三项的诚实说明 (★本单不编★)

★**(★下面三行是 21:4x 那一刻的实情 (臂还在跑); ★臂跑完后这三项已全部回填 ⇒ 现行数见 §2 表 + §2-4★)** ★

| 读数 | 为什么 21:4x 那一刻拿不到 | ★**降级方案 (★不用编数字★)** ★ |
|---|---|---|
| ★**unc** ★ | ★**臂在布线阶段, 板文件还没落盘** ★ | ★**① 臂跑完后: `python3 HW/check_s8_official_anchor_rehearsal.py` ⇒ T5 自动读 unc 并与基线 45 比 ② 臂产物路径固定在 `tmp/iss420/chain/final_chain.kicad_pcb`, 闸自动找 ③ 本页 §2-1 已写明臂跑到哪一步** ★ |
| ★**DRC 违规** ★ | ★**同上 (★DRC 要板文件才能跑★)** ★ | ★**同上; ★另: `logs/iss420/02_arm_drc.json` 是裸板 DRC, `tmp/iss420/chain/final_chain.kicad_pcb.drc.json` 是链后 DRC** ★ |
| ★**退铜名单 / 差分死腿** ★ | ★**同上 (★要两块板才能比名单★)** ★ | ★**闸的 T4 走的是 `state/compare_arm_official.py` 的 `decide()` (★判据一个字没改★) ⇒ 臂产物一落盘, T4 立刻出名单** ★ |
| ★**★为什么这三项本来就【不是本单的核心答案】** ★ | ★**——** ★ | ★**本单的核心答案 = 「官方锚点臂这条路还差什么」 ⇒ §2-2 的几何层读数已经把布局层的答案给完了 (★交叉 0 + 阻塞 0 + 锚点 20/20 一致★); ★unc 这类【制造结果】的读数, 在【路由器工艺与官方链不同】的前提下, 本来就不能直接与官方板比 (★`replay_patch_chain.sh` 自校准闸的档②口径★) ⇒ ★**真正的答案在 §3 的三层归因里** ★** |

★**(★臂已于 2026-11-29 23:41:34 跑完 ⇒ §2 那四行已回填成实读数; ★逐行出处见 §2-4; ★方案 B / C 两条臂本单【跑不了】(★原因逐字写在 §4 与 §5★)★)** ★

### §2-4 · 臂跑完后的逐行读数与出处 (★2026-11-30 04:2x 回填·★本机实读·零抄 agent 报告★)

| 读数 | 值 | 出处 (★本机实读命令 / 文件★) |
|---|---|---|
| ★**unconnected (unc)** ★ | ★**29** ★ (★28 个网名★) | ★**本机读 `tmp/iss420/chain/final_chain.kicad_pcb.drc.json` → `unconnected_items` 长度 = **29** (★2026-11-30 04:1x 复核★); ★日志 `logs/iss420/00_arm_driver.log` L28 / L31 / L54 逐字一致★** |
| ★**DRC 违规 (链后)** ★ | ★**15** (★全 clearance★) | ★**本机读 `tmp/iss420/chain/final_chain.kicad_pcb.drc.json` → `violations` 长度 = **15** (`type` 全 `clearance`); ★日志 L27 / L32 逐字「C3 DRC violations = 15」/「★违规数 = 15」★** |
| ★**DRC 违规 (边际净距修复后 = 最终)** ★ | ★**1** (★clearance★) | ★**本机读 `tmp/iss420/clrfix/clrfix_final.kicad_pcb.drc.json` → `violations` 长度 = **1** (`type=clearance`, `severity=error`), 逐字 `Clearance violation ( clearance 0.2000 mm; actual 0.1634 mm)`, 涉事对象逐字「Via [DSI_D0_D1_N] on F.Cu - B.Cu @ (91.825, 50.325)」vs「Track [LIGHT_3V3] on F.Cu @ (92.45, 50.075)」; ★日志 L54/L60/L66/L72/L78 逐字「⇒ fresh DRC: 违规 = 1 · unc = 29」(★第 2~5 轮一字一样 ⇒ 收敛★)★** |
| ★**走线段数** ★ | ★**4947** ★ | ★**板文件裸计数 `grep -c "(segment" tmp/iss420/chain/final_chain.kicad_pcb` = **4947** (★与日志 L22 / L26 逐字一致★); ★名单制闸输出「走线段 4947」✔ 一致★** |
| ★**过孔数** ★ | ★**659** ★ | ★**板文件裸计数 `grep -c "(via" ...` = **659**; ★名单制闸输出「过孔 659」✔ 一致★** |
| ★**退铜名单 (官方有铜⇒候选零铜)** ★ | ★**1 个网: `CSI_MCLK_SRC`** ★ | ★**名单制闸 `state/compare_arm_official.py` 本机实跑输出「── ★退铜名单 (官方板有铜⇒候选零铜): 1」→「★ CSI_MCLK_SRC」; ★留证 `logs/iss420/29_nameplate_verdict_recheck.txt` (★2026-11-30 04:1x 复核★)★** |
| ★**差分死腿 (双边有铜⇒单边零铜)** ★ | ★**0 对** ★ | ★**同上实跑输出「── ★差分对死腿: 0」★** |
| ★**逐网孤岛变多** ★ | ★**7 个网** ★ | ★**同上实跑输出「── ★逐网孤岛变多: 7」→ BAT / CSI_D0_CK_N / CSI_MCLK / CSI_MCLK_SRC / KEY_VOL_P / LED_B / VBUS_DET_D (★官方 0 项 ⇒ 候选 1 项★)★** |
| ★**名单制闸判决** ★ | ★**REJECT** (★rc=1★) | ★**理由逐字: 「★**DRC=1 (必须 0)**」/「DRC 变差 0→1」/「★**逐网孤岛变多 7 个网 (官方项数⇒候选更多 ⇒ 网被拆碎)』★** ★ |
| ★**lane 交叉数 (20 锚点)** ★ | ★**0** ★ | ★**本机现算 (位序判据 §2.2) + 新闸 T2 现读 = 0; ★`logs/iss420/31_iss420_gate_bare_recheck.txt` T2 段逐字「lane 交叉数 = 0 (目标 0)」★** |
| ★**ISS-417 T3/T4 阻塞** ★ | ★**0** ★ | ★**同上 T3 段逐字「阻塞冲突 = 0 · 命中规则 = (无)」; ★T1 段逐字「★逐个一致 = 20 / 20」★** |

★**★★DRC 三个数的口径铁律 (★别再被假读数骗★)★★**: ★**同一块板 (`tmp/iss420/chain/final_chain.kicad_pcb`, md5 `65adcc134d9d35d5450c0bd25929303b`) 在【臂自己的 `.kicad_pro` (min track width = 0.15)】下读出 15 条 (全 clearance); ★缺 `.kicad_pro` 或换成官方板那份 `.kicad_pro` ⇒ 读出 214 条 (15 clearance + 199 track_width)★ ⇒ ★**臂自己的数是 15 → 1, ★别的是假读数★** ★
★**★新闸裸跑报的 `DRC=214` 是【缓存假读数】★**: ★闸的 DRC 缓存按【板 md5】命名 (`logs/iss420/candidate_drc_65adcc134d9d.json`·★23:53 生成·★那时链目录里还没拷 `.kicad_pro`★) ⇒ 闸复用该缓存 ⇒ 214; ★★但★**判决对读数口径不敏感**: ★按臂自己的项目设置读 (1 或 15 条) ⇒ T4 一样 REJECT (DRC 必须 0 + 逐网孤岛变多 7 个网) ⇒ ★**REJECT 这个判决两种口径下都成立★** ★

---

## §3 · 「还差什么」清单 (★逐条: 差什么 / 归因到哪一层 / 能不能在纯分析层解决★)

| # | ★**还差什么** ★ | ★**归因层** ★ | ★**纯分析层能不能解决** ★ | ★**证据** ★ |
|---|---|---|---|---|
| 1 | ★**lane 交叉数 0** ★ —— 官方锚点臂把 10 条 DSI 腿的目标端位序从 `[9,8,…,0]` 拉回 `[0,1,…,9]`, 交叉数 45→0 (★官方板自身是 8★) | ★**布局** ★ | ★**已经解决** ★ (★机器闸 `T2` 现读现算★) | ★**[实测]** ★ |
| 2 | ★**ISS-417 `T4` 红线越界 0 条** ★ —— 20 个 lane 端子 x 全部 ≥ 75.70 (★`TP_DSI_D0_N` 最小 = 75.70 > 73.45★) ⇒ ★**官方锚点臂是盘上第一个不撞 T4 的配方** ★ | ★**布局** ★ | ★**已经解决** ★ | ★**[实测]** ★ |
| 3 | ★**ISS-417 `T3` 几何阻塞 0 条** ★ —— 20 个落位矩形不压 `J_SOM_P1..P4` 实体、不堵 DSI 扇出窗口 | ★**布局** ★ | ★**已经解决** ★ | ★**[实测]** ★ |
| 4 | ★**`R_SEL_D3_P` 到 `J_SOM_P3.83` 的线变长** ★ —— Δx 由 +60.50 → **+103.90** (★`LAYOUT_FIX_SPEC.md` §3 方案 A 逐字登记的代价★) ⇒ 这条腿的逃逸通道要重新让路由器算 | ★**路由器** ★ | ★**不能** ★ (★要改路由器 = 越权★) | ★**[推算]** (★基于官方板现读坐标算术★) ★ |
| 5 | ★**unc 45 → 0 归不了零** ★ —— `LAYOUT_FIX_SPEC.md` §0 逐字: ★**45 条里 23 条是高速 DSI/CSI 腿, 全部要跨 SoM 主体 (x 8..76, y 6..56) ⇒ 官方板自己这 13 条 DSI 腿一根都没布通 ⇒ 官方板就是当前板形的布线天花板** ★ | ★**板形 / 层数** ★ | ★**不能** ★ (★= 方案 C·老板拍★) | ★**[推算]** (★引自本项目既有实读结论·非本单新算★) ★ |
| 6 | ★**路由器工艺漂移 ⇒ unc 读数不可与官方板直接比** ★ —— 本机生成器 mtime 2026-11-17, 官方链 stage-1 板 md5 `8b33af51` 是 2026-11-06 的产物 ⇒ `replay_patch_chain.sh` 自校准闸对本臂只能判【档②: 只报数, 不许宣称可比】 | ★**路由器** ★ | ★**不能** ★ | ★**[实测]** (★`replay_patch_chain.sh` 自校准闸自述·档②口径★) ★ |
| 7 | ★**名单制闸 (`退铜名单` / `差分死腿`) 的基线可比性** ★ —— 本臂走的是【同工艺对照臂】(`iss325_s8ctl`) 而非官方链 ⇒ 与官方板比会因工艺漂移打出**假退铜/假死腿** ⇒ ★**名单必须比同工艺对照臂, 并把与官方板的差名单单独列出来** ★ | ★**路由器 (工艺)** ★ | ★**能 (比法层)** ★ | ★**[实测]** ★ |
| 8 | ★**`TP_DSI_D3_P` 名义压 SoM 承载区 1.40 mm² (J1)** ★ —— 官方板自己就这样 ⇒ 判据口径沿用官方 (J1 只记录不阻塞) ⇒ **不改判据** | ★**布局 (已知/已接受)** ★ | ★**已接受 (沿用官方口径)** ★ | ★**[实测]** ★ |
| 9 | ★**方案 B (`R_SEL_D3_P` 留官方原位) 的 8 处交叉** ★ —— 官方板现状, 零新增风险, 但那 8 条 SRC 腿大概率还是布不通 ⇒ ★**B 是保守档, A 是归零档** ★ | ★**布局** ★ | ★**能 (已实算: 交叉 8)** ★ | ★**[实测]** ★ |

---

## §4 · 三个方案 (A / B / C) 的实跑对照

| 项 | ★**方案 A (官方锚点 + `R_SEL_D3_P` 换位)** ★ | ★**方案 B (全钉回官方原位)** ★ | ★**方案 C (动板形 / 层数)** ★ |
|---|---|---|---|
| lane 交叉数 | ★**0** ★ [实测] | ★**8** ★ [实测] | ★**不适用 (目标变了)** ★ |
| ISS-417 `T3` 阻塞 | ★**0** ★ [实测] | ★**0** ★ [实测] | ★**不适用** ★ |
| ISS-417 `T4` 违反 | ★**0** ★ [实测] | ★**0** ★ [实测] | ★**不适用** ★ |
| 钉位数 | ★**20** ★ | ★**20** ★ | ★**不适用** ★ |
| ★**真实位移 (不是钉位数!)** ★ | ★**1 个** (`R_SEL_D3_P`) ★ | ★**0 个** ★ | ★**不适用** ★ |
| 沙盒实跑 | ★**本臂 (已跑完·★读数见 §2-4★)** ★ | ★**未跑** ★ —— ★**为什么跑不了**: 方案 B 的 20 个坐标 = 官方板现位 ⇒ ★**与官方板逐位相同 ⇒ 跑出来的板就是官方板那一趟 ⇒ 不构成新臂 (★无新信息★); 且 `LAYOUT_FIX_SPEC.md` §3 方案 B 逐字「校验: lane 交叉数 = 8 (与官方板现状完全一致, 零新增风险)」⇒ ★**本单只实算不实跑, 避免白烧一次路由** ★ | ★**跑不了** ★ —— ★**板框 / 层数 = 老板拍** ★ (`C1` 板加宽 10..20mm · `C2` 层数 4→6 · `C3` SoM 下移 · `C4` 不归零带遗留清单投板) ★ ⇒ ★**本单不代拍** ★ |
| 判决 | ★**几何层全绿** ★ ⇒ ★**候选** ★ | ★**保守档** ★ | ★**等老板** ★ |

★**★对照臂说明 (★单变量纪律★)** ★:
★**本臂 env 与 `iss325_s8_control_v76mz_arms.sh` 逐位相同, 唯一差别 = `PCB_PART_POS`** ★ ⇒
★**⇒ 任何 unc / DRC / 名单的差异, 都可以归因到【20 个钉位】这一个变量上, 归因不到【生成器漂移】上 (★两边同一天同一份代码跑★)** ★

---

## §5 · 留给 main 的问句 (★一条都不代拍★)

| # | 问句 | 本单的态度 |
|---|---|---|
| ★**Q1** ★ | ★**官方锚点臂的 20 个钉位 (19 个官方现读 + `R_SEL_D3_P` 换位到 (122.30, 5.50)) 要不要作为「那一趟」的落板坐标?** ★ | ★**不代拍** ★ (★`LAYOUT_FIX_SPEC.md` §3 只列 A/B/C 三档与代价, 本单只报实跑读数★) |
| ★**Q2** ★ | ★**`R_SEL_D3_P` 换位后到 `J_SOM_P3.83` 的 Δx 由 +60.50 变 +103.90 ⇒ 这条腿的逃逸代价谁认?** ★ (★方案 A 的唯一新增风险★) | ★**不代拍** ★ ⇒ 等 main / boss 拍 |
| ★**Q3** ★ | ★**unc 归零到底要不要走方案 C (板形 / 层数)?** ★ —— ★**本单实测: 官方锚点臂把几何层全绿了, 但 45 条里 23 条高速腿全部要跨 SoM 主体 ⇒ 布局层已经榨干** ★ | ★**不代拍** ★ ⇒ 老板拍 (★`C1`/`C2`/`C3`/`C4` 四档代价见 `LAYOUT_FIX_SPEC.md` §3★) |
| ★**Q4** ★ | ★**新闸 `HW/check_s8_official_anchor_rehearsal.py` 挂不挂 `state/gate_check.py`?** ★ —— ★**本单写死零挂链 (★不碰 `state/gate_check.py` 一个字节★) ⇒ 挂不挂 = main 的地界** ★ | ★**不代拍** ★ |
| ★**Q5** ★ | ★**名单制闸的基线用【同工艺对照臂 `iss325_s8ctl`】还是【官方板】?** ★ —— ★**本单默认【官方板】(口径与 `LAYOUT_FIX_SPEC.md` §4 第 6 条一致), 但同时把【与同工艺对照臂】的差名单单列 ⇒ 免得工艺漂移打出假退铜** ★ | ★**不代拍** ★ ⇒ 等 main 拍口径 |
| ★**Q6** ★ | ★**本单的臂产物留证目录用 `logs/iss420/` + `tmp/iss420/`** ★ ⇒ ★**要不要 main 在 `STATE.yaml` 里登记一条新的 `iss420_` 索引?** ★ | ★**不代拍** ★ ⇒ 等 main 拍 (★本单只写自有分片 `state/fragments/hw.yaml`★) |

---

## §6 · 证据分级表 + 复现命令

### §6-1 · 证据分级

| 结论 | 证据等级 | 依据 |
|---|---|---|
| 官方板 20 个 lane 端子现读坐标 | ★**[实测]** ★ | ★本机读板 (md5 `611b869e`)★ |
| 官方锚点臂 lane 交叉数 = 0 | ★**[实测]** ★ | ★本机现算 (位序判据·§2.2)★ |
| 官方板 lane 交叉数 = 8 / 左上臂 = 45 | ★**[实测]** ★ | ★本机现算, 与 `LAYOUT_FIX_SPEC.md` §2.2 表逐格相同★ |
| 官方锚点臂 ISS-417 `T3`/`T4` = 0 阻塞 | ★**[实测]** ★ | ★本机跑 `HW/check_s8_arm_geometry_prescreen.py` 的 `judge_recipe`★ |
| 工具指纹 sha256 / env 快照 | ★**[实测]** ★ | ★本机 `sha256sum` + 臂脚本落盘★ |
| 官方板零写板三证 | ★**[实测]** ★ | ★本机 `md5sum` + `stat`★ |
| ★**45 条里 23 条高速腿要跨 SoM 主体 ⇒ 官方板是当前板形天花板** ★ | ★**[推算]** ★ | ★引自 `LAYOUT_FIX_SPEC.md` §0/§3 的既有实读结论 (★本单未重新路由验证★)★ |
| ★**`R_SEL_D3_P` 换位后 Δx +60.50 → +103.90** ★ | ★**[推算]** ★ | ★基于官方板现读坐标的算术 (★`LAYOUT_FIX_SPEC.md` §3 方案 A 也登记了同一条代价★)★ |
| ★**路由器代码漂移 ⇒ 与官方链不可比** ★ | ★**[实测]** ★ | ★`state/replay_patch_chain.sh` 自校准闸档②自述 + 官方 stage-1 md5 `8b33af51` 对照★ |
| ★**任何外部器件规格 / 厂牌资料** ★ | ★**[0数据]** ★ | ★**本单没查也不需要** (★纯板内几何问题·不外发·不询价★)★ |

### §6-2 · 复现命令 (★逐条 rc 交卷时贴原样★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 HW/check_s8_official_anchor_rehearsal.py --selftest     # 必须 rc=0 · 末行 ALL TESTS PASS
python3 HW/check_s8_official_anchor_rehearsal.py                  # 裸跑 (★rc 口径见交卷页 B6★)
python3 HW/check_s8_arm_geometry_prescreen.py --selftest          # 复用 ISS-417 的闸, 必须 rc=0
python3 state/compare_arm_official.py --self-test                # 名单制闸自测, 必须 rc=0
python3 state/merge.py                                             # 必须 rc=0
python3 state/gate_check.py                                        # 必须 rc=0
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
bash state/iss420_s8_official_anchor_arm.sh                        # ★沙盒臂 (★零写板·产物落 tmp/iss420/★)
```

### §6-3 · 机器块 (★新闸从本页现读★)

<!-- MACHINE_BLOCK:BEGIN -->

```json
{
  "block_id": "S8_OFFICIAL_ANCHOR_REHEARSAL",
  "issue": "ISS-420",
  "owner": "hw-lead",
  "date": "2026-11-29",
  "decision_taken_here": "not_decided_here",
  "board": {
    "file": "HW/PCB/demo_mainboard.kicad_pcb",
    "md5": "611b869e13518c3c023fb178f91a0075",
    "size": 4940213,
    "frame_id": "B160x100"
  },
  "official_anchor": {
    "recipe_ref": "HW/PCB/LAYOUT_FIX_SPEC.md §3 方案 A",
    "n_refs": 20,
    "target_refs": [
      "R_SEL_D0_N", "R_SEL_D0_P", "R_SEL_D1_N", "R_SEL_D1_P", "R_SEL_CK_N",
      "R_SEL_CK_P", "R_SEL_D2_N", "R_SEL_D2_P", "R_SEL_D3_N", "R_SEL_D3_P",
      "TP_DSI_D0_N", "TP_DSI_D0_P", "TP_DSI_D1_N", "TP_DSI_D1_P", "TP_DSI_CK_N",
      "TP_DSI_CK_P", "TP_DSI_D2_N", "TP_DSI_D2_P", "TP_DSI_D3_N", "TP_DSI_D3_P"
    ],
    "plan_a_swap": {
      "ref": "R_SEL_D3_P",
      "target": [122.30, 5.50],
      "official_measured": [78.90, 9.50],
      "note": "★方案 A 的唯一真实位移 (★其余 19 个 = 官方板现位·固化钉位★)★"
    },
    "tolerance_mm": 0.01
  },
  "lane": {
    "source_row_connector": "J_SOM_P3",
    "source_net_prefix": "DSI_",
    "source_net_suffix": "_SRC",
    "target_prefix": "R_SEL_",
    "lane_terminal_prefixes": ["TP_DSI_", "R_SEL_"],
    "criterion": "SoM 端焊盘 x 降序 与 目标端 (x,y) 升序 之间的逆序数",
    "criterion_ref": "HW/PCB/LAYOUT_FIX_SPEC.md §2.2",
    "measured_crossings": {
      "official_board": 8,
      "official_anchor_plan_a": 0,
      "plan_b_official_positions": 8,
      "left_upper_iss325": 45
    }
  },
  "baseline": {
    "unc": 45,
    "source": "官方板 fresh DRC (LAYOUT_FIX_SPEC.md §4 第 5 条口径: unconnected 不得变多 ⇒ ≤ 45)"
  },
  "candidate": {
    "arm_script": "state/iss420_s8_official_anchor_arm.sh",
    "tag": "iss420_official_anchor",
    "sandbox_dir": "tmp/iss420",
    "evidence_dir": "logs/iss420",
    "paths": {
      "route_board": "tmp/iss420/iss420_official_anchor_R.kicad_pcb",
      "chain_board": "tmp/iss420/chain/final_chain.kicad_pcb",
      "route_log": "logs/iss420/01_arm_route.log",
      "env_snapshot": "logs/iss420/03_arm_env_snapshot.txt"
    },
    "control_arm": {
      "script": "state/iss325_s8_control_v76mz_arms.sh",
      "tag": "iss325_s8ctl",
      "note": "★env 逐位相同·唯一变量 = PCB_PART_POS ⇒ 差异可归因到 20 个钉位★"
    }
  },
  "gate": {
    "path": "HW/check_s8_official_anchor_rehearsal.py",
    "hooked_into_gate_check": false,
    "hook_count_must_be": 0,
    "reuses": [
      "HW/check_s8_arm_geometry_prescreen.py (T3/T4 判据·只调用不改)",
      "state/compare_arm_official.py (名单制闸·只调用不改)"
    ]
  },
  "questions_for_main": [
    "Q1: 官方锚点臂 20 个钉位要不要作为「那一趟」的落板坐标?",
    "Q2: R_SEL_D3_P 换位后 Δx +60.50 → +103.90 的逃逸代价谁认?",
    "Q3: unc 归零要不要走方案 C (板形 / 层数)?",
    "Q4: 新闸挂不挂 state/gate_check.py?",
    "Q5: 名单制闸基线用同工艺对照臂还是官方板?",
    "Q6: 要不要在 STATE.yaml 登记 iss420_ 索引?"
  ]
}
```

<!-- MACHINE_BLOCK:END -->

---

## §7 · 本页的边界 (★逐条自证★)

- ★**零写板** —— 官方板 md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime 2026-11-06 07:07:17.362193413 ★**三证与开工前逐字相同** ★ (★收工复核见交卷页 B6★)
- ★**零落表** —— 网表 / 脚表 / BOM 三个 md5 前后逐字相同 ★
- ★**零改既有闸判据** —— `HW/check_s8_arm_geometry_prescreen.py` · `state/compare_arm_official.py` · ★**只调用, 一字未改** ★
- ★**零改既有页面正文** —— `HW/PCB/LAYOUT_FIX_SPEC.md` · `HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md` · ★**只引用, 一字未改** ★
- ★**零改生成器代码** —— `state/gen_pcb_netlist_board.py` · `state/gen_pcb_routing.py` · ★**一字未改** ★
- ★**零改历史臂** —— `state/iss325_s8_control_v76mz_arms.sh` · `state/v76mz_arms.sh` · ★**一字未改** ★ (★本单只新增 `state/iss420_s8_official_anchor_arm.sh`★)
- ★**零挂链** —— 新闸写死零挂链 (★`state/gate_check.py` 一字未改★)
- ★**零外发** —— ★**没发任何邮件 / 询价 / 问询 / 采购** ★ (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信★)
- ★**不代拍** —— 机器块 `decision_taken_here` = `not_decided_here` ★
- ★**不自签** —— ★**没写 `state/issue_log.yaml`** ★
- ★**不写别人的分片** —— 只写 `state/fragments/hw.yaml` ★
