# BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC · 「板那一趟」板侧动作的【可执行规格】

> ★**单号**: ISS-435 · ★**派活**: 项目总工 (main / moli) · ★**执笔**: hw-lead (硬件总工) · ★**日期**: 2026-11-30
> ★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 自有分片收口** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签 `state/issue_log.yaml`** ★
> ★**上游**: ISS-431 (hw-lead, 2026-11-30 09:0x 已签收 · 真相页 `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` · 闸 `HW/check_onepass_boardside_universe_delta.py`) + ISS-412 (hw-lead, 2026-11-25 06:40 已签收 · 真相页 `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` · 闸 `HW/check_onepass_veto_to_boardside_gap.py`) ★
> ★**本单与上游的关系**: ★**ISS-431 把 9 条差集【点出来了】(Δ1~Δ4 + 老账 5 条) ⇒ ★本单把这 9 条【写成板那一趟可以直接照着做的动作规格】(★8 字段齐 + 机器可判★)** ★

---

## ★§0 · 题面基线 (★本 job 本机实读 + 本机实算 · 零抄任何 agent 报告★)★

★**读数时间**: 2026-11-30 09:4x~10:0x · ★**项目根**: `/home/yuewuya/.openclaw/workspace/projects/smart_glasses` ★

### §0-1 · ★「板侧项全集」今天到底由哪两处定义 (★本单的地基·自己实读★)★

```bash
$ grep -o -E '"(B[0-9]{2}_[A-Z0-9_]+)"' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | sort -u | wc -l
33
$ grep -c -E 'B3[45678]' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md
0
$ grep -n '§0.2' HW/PCB/BOARD_ONEPASS_WORKPACKET.md | head -3
41:★**§0.2 · ★★「板只改一次」那一趟 (S1~S13) 开工前置清单 (★main 2026-11-17 23:2x 汇总·★★下面每一条勾掉才允许动板★★)**
47:| ★**③** ★ | ★**板侧改动清单 (★一次做完, 板 md5 只变一次★)** ★ | ★**① `Q_PG` 三根线重画 … ⑦ `corner_radius` 死参数清掉 (★E-2·零板改★)** ★ | ★**本单 (★S1~S13 一次跑完★)** ★ |
```

★**⇒ ① 清单页 §2 逐条表 = 33 条 (`B01_REF_SUFFIX` … `B33_PIN_LAND_1P27`) · `B34`~`B78` 命中数 = 0 ⇒ 新条目编号空间 `B34`~`B42` 全空** ★
★**⇒ ② 作业包 §0.2 ③ = 7 个板侧改动子项 (①`Q_PG` 三根线 ②`D_ESD_USB_D` 2→3脚+挪位 ③`J_DEBUG`/`J_UART` 排针 land 1.27 +钻孔 0.71 ④位号 `_1` 后缀 ⑤`C_VBUS_GND` 下板 ⑥R4/R9 落表 ⑦`corner_radius` 清死·零板改)** ★

### §0-2 · ★覆盖度闸的三组常量 (★AST/regex 现读, 不抄题面★)★

```bash
$ sed -n '87,100p' HW/check_onepass_preflight_coverage.py
87 MARKERS = ["D_ESD_CAM", "Q_AND", "Q_PG", "D_ESD_TC", "U_LDO_S28", "J_CHG",
88            "D_CHG_LED", "D_LED_G", "D_LED_R", "SW_BOOT", "SW_KEY_PWR",
89            "SW_KEY_VM", "SW_KEY_VP", "SW_RST", "R_SEL_D3_P", "J_DEBUG",
90            "J_UART", "R_SUPV_DIV", "U_SUPV", "TPS7A20", "Q_ENVC",
91            "D_ESD_USB_D", "C_REGN", "C_VBUS_GND", "U_EN_SW", "R_BAT_DET_1"]
93 # ★来源单全集 (★每条 source_iss 必须落在里面 ★)
98 SOURCES = {"ISS-239", "ISS-241", "ISS-244", "ISS-247", "ISS-266",
99            "ISS-269", "ISS-271", "ISS-274", "ISS-276", "ISS-283",
100            "ISS-290"}
```

★**⇒ `MARKERS` = 26 个 (位号标记集) · `SOURCES` = 11 个** ★
★**★机器读数 (★AST 现读·逐个查★)** ★

| 查什么 | 读数 | 后果 |
|---|---|---|
| `MARKERS` 里有没有 `R_PU_ID0` | ★**False** ★ | ★Δ1 无标记保护★ |
| `MARKERS` 里有没有 `LIGHT_5V` | ★**False** ★ | ★Δ2 无标记保护 (★而且它是【网名】不是位号 ⇒ 位号标记法天然抓不到★)★ |
| `MARKERS` 里有没有 `D_ESD_LIGHT` | ★**False** ★ | ★Δ2 的 ESD 件无标记保护★ |
| `MARKERS` 里有没有 `LED_G_D` | ★**False** ★ | ★Δ3 无标记保护 (★在的是 `D_LED_G`★)★ |
| `MARKERS` 里有没有 `TP_CSI_D0_N` | ★**False** ★ | ★Δ4 无标记保护★ |
| `MARKERS` 里有没有 `U_PWR_SW` | ★**False** ★ (★只有 `U_EN_SW`★) | ★老账2 无标记保护★ |
| `MARKERS` 里有没有 `Q1` / `Q2` / `U_BATPROT` | ★**False / False / False** ★ | ★老账3+老账5 无标记保护★ |
| `MARKERS` 里有没有 `J_SOM_P1` | ★**False** ★ | ★老账1 是【丝印类】, 本来就不能靠位号标记抓★ |
| `SOURCES` 里有没有 `ISS-354` | ★**False** ★ | ★老账 5 条的 `source_iss` 全部落不进清单★ |
| `SOURCES` 里有没有 `ISS-427` | ★**False** ★ | ★Δ1/Δ2/Δ3 落不进清单★ |
| `SOURCES` 里有没有 `ISS-430` | ★**False** ★ | ★Δ4 落不进清单★ |

### §0-3 · ★★这 9 条现在【落不进清单页】, 卡在同一个前置★★

★**ISS-431 §4 实跑复现**: ★沙盒加一条 `source_iss=ISS-427` 的 item ⇒ 覆盖度闸 P4 rc=1 「来源不明」⇒ ★**⇒ `SOURCES` 加成员是【前置依赖】, 不是可选项** ★
★**本单复核**: ★**本单只出【规格 + 新闸】, 不改 `SOURCES` (★那是 main 的地界★) ⇒ ★但本单把「每一条各自缺哪个成员」逐条写死 (★见 §2★)** ★

### §0-4 · ★板面读数 (★板三证 + 关键网铜段数 + 关键载体·本 job 本机实算·供交叉核对★)★

★**板三证 (签收基线)** ★

```bash
$ md5sum HW/PCB/demo_mainboard.kicad_pcb ; stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb
611b869e13518c3c023fb178f91a0075  HW/PCB/demo_mainboard.kicad_pcb
4940213 2026-11-06 07:07:17.362193413 +0800
$ md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
6aee500e60ba0732f83a9cf557ba90ab  HW/netlist_v1.csv
9174309df1ec9411ac8e8d9e80ee386a  HW/netlist_v1_pins.csv
5b9993992405904a60ac96a020b375d8  HW/BOM_v1.csv
```

★**★铜段数 (★本 job 实跑 · ★★注意: `GetTracks()` 同时返回铜段与过孔 ⇒ 本单把【track-only】与【含 via】两个数都记下来, 免得下一单再踩这个坑★)★**

| 网名 | ★**track-only** ★ | ★**含 via (GetTracks 全量)** ★ | 备注 |
|---|---|---|---|
| `LED_G_D` | ★**0** ★ | ★**0** ★ | ★该网一寸铜都没有★ |
| `CSI_D0_CK_P` | ★**229** ★ | ★**233** ★ | (★含 4 个 via★) |
| `CSI_D0_CK_N` | ★**198** ★ | ★**200** ★ | (★含 2 个 via★) |
| `CSI_D0_D0_P` | ★**165** ★ | ★**169** ★ | (★含 4 个 via★) |
| `CSI_D0_D0_N` | ★**0** ★ | ★**0** ★ | ★零铜 ⇒ 挪它零额外代价★ |
| `ID_DETECT_0` | 42 | 44 | (★含 2 个 via★) |
| `ID_DETECT_1` | 20 | 20 | |
| `LIGHT_5V` | 1 | 1 | ★整网只有 1 段铜★ |
| `LED_G` | 13 | 13 | |

★**★DRC 现状 (★沙盒副本跑, 真盘零写★)** ★

```bash
$ cp HW/PCB/demo_mainboard.kicad_pcb tmp/iss435/drc/board.kicad_pcb
$ bash state/kicad.sh pcb drc --severity-all --format json -o tmp/iss435/drc/drc.json tmp/iss435/drc/board.kicad_pcb
Found 0 violations
Found 45 unconnected items
```

★**⇒ `violations` = 0 · `unconnected_items` = 45 · `schematic_parity` = 0** ★
★**45 断点里直接落在这 9 条上的 6 条 (★逐条实读★)** ★

| # | 断点两端 | 落在哪一条 |
|---|---|---|
| #2 | `Pad 1 [LIGHT_5V] of D_ESD_LIGHT` ‖ `Track [LIGHT_5V] on F.Cu, length 0.5000 mm` | ★Δ2★ |
| #6 | `Pad 1 [CSI_D0_D0_N] of TP_CSI_D0_N` ‖ `Pad 2 [CSI_D0_D0_N] of C_AC_CSI_D0_D0_N` | ★Δ4★ |
| #8 | `Pad 36 [ID_DETECT_1] of J_SOM_P1` ‖ `Track [ID_DETECT_1] on F.Cu, length 0.3536 mm` | ★Δ1★ |
| #12 | `Via [ID_DETECT_0] on F.Cu - B.Cu` ‖ `Pad 32 [ID_DETECT_0] of J_SOM_P1` | ★Δ1★ |
| #28 | `Pad 19 [LED_G] of J_SOM_P4` ‖ `Track [LED_G] on F.Cu, length 3.0067 mm` | ★Δ3★ |
| #37 | `Pad 2 [LED_G_D] of R_LED_G` ‖ `Pad 1 [LED_G_D] of D_LED_G` | ★Δ3★ |

★**⇒ ★★这 9 条不是「可选项」, 是 S8 (unconnected 45→0) 的前置★★** ★

### §0-5 · ★既有闸现状裸跑 (★rc 用 `cmd > out 2>&1; echo $?` 捕获, 不用管道尾巴★)★

| 闸 | rc | 含义 |
|---|---|---|
| `python3 HW/check_onepass_preflight_coverage.py` | ★**0** ★ | ★绿 —— 但它对 9 条零敏感 (★见 §0-2★)★ |
| `python3 HW/check_iss354_mfg_closure.py` | ★**0** ★ | ★绿 —— 但它只查「改项清单在不在文档里」, 不查板面换没换封装★ |
| `python3 HW/check_som_area_overlap.py` | ★**1** ★ | ★红 —— C4 真铜净空 0.360 < CRIT 0.60 (★= Δ4 的现状★)★ |
| `python3 HW/check_netlist_selfconsistency.py --expect-resolved` | ★**1** ★ | ★红 —— 21 条未落表缺陷的合口径 (★现状红是正常的★)★ |
| `python3 HW/check_onepass_veto_to_boardside_gap.py` (ISS-412) | ★**1** ★ | ★红 —— 老账 5 条至今一条未销★ |
| `python3 HW/check_onepass_boardside_universe_delta.py` (ISS-431) | ★**1** ★ | ★红 —— T1/T2/T3/T4 ❌ · T5/T6/T7 ✔★ |

---

## ★§1 · 「9 条差集」的逐条动作规格 (★本单的核心 · 9 条一条不少·不许合并★)★

★**8 个字段逐条给满**: ① 动作名 ② 载体 (器件位号 + 网名) ③ `source_iss` ④ 落进步 ⑤ 板 md5 会不会变 (+为什么) ⑥ 判据命令 (+期望读数) ⑦ 前置依赖 ⑧ 验收判据 (回读命令 + 期望读数) ★
★**★机器块在 §8 (★JSON · 新闸 `HW/check_onepass_boardside_action_spec.py` 读它★) —— §1 的每一格都在 §8 里有对应字段, 逐字一致★** ★

### §1-1 · 4 条新板侧动作 (Δ1~Δ4) —— 来源 ISS-427 (3 条) + ISS-430 (1 条)

| 字段 | ★**Δ1** ★ | ★**Δ2** ★ | ★**Δ3** ★ | ★**Δ4** ★ |
|---|---|---|---|---|
| ① **动作名** | ★**`B34_ID_DETECT_ENC`** ★ | ★**`B35_LIGHT_5V_SOURCE`** ★ | ★**`B36_LED_G_ESCAPE`** ★ | ★**`B37_TP_CSI_RELOC`** ★ |
| ② **载体** | 位号 `R_PU_ID0` `R_PU_ID1` `R_ID_JMP0` `R_ID_JMP1` `TP_ID`; 网名 `ID_DETECT_0` `ID_DETECT_1` `VDD_3V3_IO` → 1.8V 域 `VDD_1V8_IO`/`LIGHT_1V8`; 终点焊盘 `J_SOM_P1.pad32` / `J_SOM_P1.pad36` | 位号 `D_ESD_LIGHT` `CONN_CAM` (★新增 5V 源器件位号待 main 落★); 网名 `LIGHT_5V`; 现存 3 焊盘 = `D_ESD_LIGHT.1` / `CONN_CAM.30` / `CONN_CAM.31` | 位号 `J_SOM_P4` `R_LED_G` `D_LED_G` `R_LED_B` `D_LED_B`; 网名 `LED_G` `LED_B` `LED_G_D` `LED_B_D`; `J_SOM_P4.pad19`=LED_G (中心 x=31.2000) / `.pad21`=LED_B (中心 x=30.8000) | 位号 `TP_CSI_CK_P` `TP_CSI_CK_N` `TP_CSI_D0_P` `TP_CSI_D0_N`; 网名 `CSI_D0_CK_P` `CSI_D0_CK_N` `CSI_D0_D0_P` `CSI_D0_D0_N`; 框 `SOM_AREA` x[8..76] y[6..56] |
| ③ **`source_iss`** | ★**ISS-427** (★`SOURCES` 里【没有】⇒ 前置依赖★)★ | ★**ISS-427** (★同上★)★ | ★**ISS-427** (★同上★)★ | ★**ISS-430** (★`SOURCES` 里【没有】⇒ 前置依赖★)★ |
| ④ **落进步** | **S2** (网表语义 + BOM 落表) → **S6** (板面同步: Value 属性写进 `.kicad_pcb` + 电阻网络拓扑) | **S2** (网表 + BOM 加 5V 源器件) → **S6** (落位 + 走线重画) → **S10** (Gerber/钻孔/CPL/装配/3D/D356 全套重出) | **S6** (落位 / 层分配) → **S8** (布线归零 45→0) | **S6** (落位) → **S8** (重布 3 网) → **S9** (换基线) → **S10** (全套重出) |
| ⑤ **板 md5 会变?** | ★**会** ★ —— ① `Value` 属性确实写进 `.kicad_pcb` (板面实测 `10k ±1%`) ⇒ 改标值 = 字节变; ② 编码网络拓扑变 | ★**会** ★ —— 新器件 ⇒ 封装数 +1 ⇒ 板文件重出; 且 `LIGHT_5V` 走线要重画 (现状 1 段铜) | ★**会** ★ —— 换层 / 换过孔 / 走线改道 ⇒ 铜与过孔全变 (`LED_G_D` 段长 93.492727 mm 随落位重算) | ★**会** ★ —— 4 个封装位置变 ⇒ 板文件 + 74 件投产包全重出 |
| ⑥ **判据命令** | ★见 §8 `B34_ID_DETECT_ENC.criterion_cmd`★ | ★见 §8 `B35_LIGHT_5V_SOURCE.criterion_cmd`★ | ★见 §8 `B36_LED_G_ESCAPE.criterion_cmd`★ | ★见 §8 `B37_TP_CSI_RELOC.criterion_cmd`★ |
| ⑥b **期望读数 (现状)** | `R_PU_ID0`/`R_PU_ID1` value=`10k ±1%` 且 pad2=`VDD_3V3_IO`; `R_ID_JMP0/1`=`0Ω (跳线位)` ⇒ 2 态 | 3 焊盘 + `LIGHT_5V segs = 1` + `D_ESD_LIGHT value = 'ESD 阵列 [待选型]'` ⇒ 无源 | pad19 x[31.1000..31.3000] / pad21 x[30.7000..30.9000] ⇒ 中心距 0.4000 / 边缘净距 0.2000; `LED_G segs = 13` / `LED_G_D segs = 0` | 4 只 y=55.30 (x=39.50/44.30/58.70/63.50) 全在框内; `check_som_area_overlap.py` rc=1 (C4 0.360 < 0.60) |
| ⑦ **前置依赖** | ① `SOURCES` 加 `ISS-427` (★**顺序硬依赖**: 先 SOURCES 后清单 item★) ② `MARKERS` 加 `R_PU_ID0` (建议同批加 `R_PU_ID1`/`R_ID_JMP0`/`R_ID_JMP1`) ③ 编码档位表 (几档/每档电压) 未拍 ⇒ 老板+SW ④ 脚表落表归落表那一趟 | ① `SOURCES` 加 `ISS-427` ② `MARKERS` 加 `D_ESD_LIGHT`; ★★`LIGHT_5V` 是【网名】⇒ 光加位号抓不到, 覆盖度闸要加『网名标记』通道★★ ③ 5V 源选型未拍 ⇒ 老板+main ④ `D_ESD_LIGHT` 的 ESD 阵列选型未拍 ⑤ 网表+BOM 两张真源表落表 | ① `SOURCES` 加 `ISS-427` ② `MARKERS` 加 `LED_G_D` (★现在只有 `D_LED_G`★) ③ ★清单页里 `LED_G`/`LED_B`/`LED_G_D`/`R_LED_G` 有命中 (13/5/3/6) 但讲的是【别的事】⇒ **同位号 · 不同动作** ⇒ 必须用新 id★ ④ 逃逸三选一未拍 ⇒ 老板+main ⑤ `D_LED_G` 落位被 main 锁死「假设 B = 位置不动」 | ① `SOURCES` 加 `ISS-430` ② `MARKERS` 加 `TP_CSI_D0_N` (★四只挑一只, 否则一只都抓不到★) ③ 三修法 (改框/挪板/记偏差) 未拍 ⇒ 老板 ④ 生成器 TP 落位候选表要改 ⇒ 属真源, main 排期 ⑤ 是否先动 `TP_CSI_D0_N` 作首个验证 ⇒ main/老板裁 |
| ⑧ **验收判据** | ★见 §8 `B34_ID_DETECT_ENC.acceptance_cmd`★ ⇒ 4 只器件 pad net 全在 1.8V 域 (无 `VDD_3V3_IO`) + 编码态 ≥3 档 + `TP_ID` 仍在 `ID_DETECT_0` 上 | ★见 §8 `B35_LIGHT_5V_SOURCE.acceptance_cmd`★ ⇒ `LIGHT_5V` 焊盘 ≥4 且含一颗 5V 源器件输出焊盘 + segs ≥3 + DRC unconnected #2 消失 | ★见 §8 `B36_LED_G_ESCAPE.acceptance_cmd`★ ⇒ `LED_G_D segs ≥ 1` + DRC unconnected #28/#37 消失 + 边缘净距 > 0.2000mm | ★见 §8 `B37_TP_CSI_RELOC.acceptance_cmd`★ ⇒ 四只全在框外 (或净空 ≥0.60) + `check_som_area_overlap.py` rc=0 (C4 转绿) |

### §1-2 · 5 条老账 (★ISS-354 追加段的 V-1-② / V-3-① / V-3-② / V-3b / V-3c 的板侧动作 · ★本单自己从 ISS-412 真相页 §1.1 ⑥/⑦ + §2 表(a) + §4 表(c) 抠出来的★)★

| 字段 | ★**老账1 · `B38_SOM_PIN1_SILK`** ★ | ★**老账2 · `B39_LOADSW_UQFN4_LAND`** ★ | ★**老账3 · `B40_FP_5REF_SWAP`** ★ | ★**老账4 · `B41_FP_TPS7A20_FAMILY`** ★ | ★**老账5 · `B42_Q1Q2_PADNET`** ★ |
|---|---|---|---|---|---|
| 来源 | ★ISS-412 **GAP-1** / **V-1-②**★ | ★ISS-412 **GAP-2** / **V-3c**★ | ★ISS-412 **GAP-3** / **V-3-①**★ | ★ISS-412 **GAP-4** / **V-3-②**★ | ★ISS-412 **GAP-5** / **V-3b**★ |
| ① **动作名** | ★**`B38_SOM_PIN1_SILK`** ★ | ★**`B39_LOADSW_UQFN4_LAND`** ★ | ★**`B40_FP_5REF_SWAP`** ★ | ★**`B41_FP_TPS7A20_FAMILY`** ★ | ★**`B42_Q1Q2_PADNET`** ★ |
| ② **载体** | 位号 `J_SOM_P1` `J_SOM_P2` `J_SOM_P3` `J_SOM_P4`; ★**网名: 无** (★丝印类动作不带网名 ⇒ 26 个位号标记法天然抓不到★); 板面 4 座 `F.SilkS` 图元数各 = 0 | 位号 `U_EN_SW` `U_PWR_SW`; 网名 `BAT_SW` `PWR_ON` `SYS` `RAIL_DEMO_5V` `CARRIER_BOARD_EN` `RAIL_BOARD_5V` `GND`; 现状 pads=4 · pad 0.60×0.90 双排 1.27mm · bbox 4.10×5.10mm | 位号 `Q1` `Q2` `U_BATPROT` `U_LDO_S28` `U_SUPV`; 网名 `BAT_GATE` `BAT_CELL_P` `BAT_PROT_CELL` `BAT_PROT_CELL2` `BAT_DOUT` `BAT_COUT` `BAT_CELL_N` `BAT_SW` `RESET_N` `SUPV_CT` `SUPV_SENSE` `VDD_1V8_IO` `SENSOR_AVDD` `SYS_PCB`; 现状 Q1/Q2 各 5 pad | 位号 `U_LDO_IO18` `U_LDO_L18` `U_LDO_S12` `U_LDO_IO33` `U_LDO_S18B` `U_LDO_L33`; ★**网名: 无** (★本体动作是封装几何★); 板面 `U_LDO_*` 共 7 只, FPID 全空, pads = S28:4 / 其余 6 只:5 | 位号 `Q1` `Q2`; 网名 `BAT_GATE` (★共网要拆★) + `BAT_CELL_P` `BAT_PROT_CELL` `BAT_PROT_CELL2` `BAT_DOUT` `BAT_COUT` `GND`; 现状 Q1 = 2:BAT_GATE/3:BAT_CELL_P/4:BAT_PROT_CELL/5:BAT_DOUT/6:GND |
| ③ **`source_iss`** | ★**ISS-354** (★`SOURCES` 里【没有】★)★ | ★**ISS-354** ★ | ★**ISS-354** ★ | ★**ISS-354** ★ | ★**ISS-354** ★ |
| ④ **落进步** | **S7** (丝印标记类 · 与 `B17_DNP_43` 同族) ★★物理上随 S6 布局那一次改板 ⇒ 板 md5 仍只变一次★★ | **S6** (land 换封装 · 与 `B10`/`B11`/`B12`/`B13` 同族) + 走线随同一次布局完 (S8) | **S6** (换封装 + 落位 + 走线) + 符号脚数同步落表 (S2) | **S6** ★★必须与老账3 同趟做 ⇒ 拆开 = 板 md5 变第二次★★ | **S2** (符号补 8 脚 ⇒ 网表+脚表落表) → **S6** (pad→net 重排 / land 重画) → **S8** (走线同一次布局完) |
| ⑤ **板 md5 会变?** | ★**会** ★ —— F.SilkS 上新增 4 组图元 ⇒ 字节变 (★但与 S6 那一次是同一次板改, 不额外增加变更次数★) | ★**会** ★ —— land 几何换 ⇒ 字节变 + 走线重画 | ★**会** ★ —— 5 个封装的 land 几何换 ⇒ 字节变 + 走线重画 | ★**会** ★ —— 6 个封装的 land 几何换 ⇒ 字节变 + 走线重画 | ★**会** ★ —— 焊盘挂网改 ⇒ 铜要重画 ⇒ 字节变; 拆共网后连接关系变 |
| ⑥b **期望读数 (现状)** | 4 个座 `F.SilkS` 图元数 = 0 | 两只都 pads=4 · bbox 4.10×5.10 | `check_iss354_mfg_closure.py` rc=0 (★它【不判板面封装几何】★) · Q1/Q2 各 5 pad · U_BATPROT 6 pad · U_LDO_S28 4 pad · U_SUPV 4 pad · 5 个 FPID 全空 | 7 只 `U_LDO_*` 的 FPID 全为空 (占位封装) | Q1/Q2 各 5 pad 且 pad2 都挂 `BAT_GATE` (共网) · `grep -c 'BAT_GATE' HW/netlist_v1.csv` = 1 |
| ⑦ **前置依赖** | ① `SOURCES` 加 `ISS-354` ② ★**`MARKERS` 加不了这一条**★ —— 丝印类不带位号 ⇒ 要覆盖它得另加『非位号类标记』通道或靠本闸 T4 直查板面 ③ 丝印图形选哪套未拍 ⇒ 老板+main ④ 生成器 `state/gen_pcb_netlist_board.py:447` 逐字「位号/值文字放 F.Fab 并隐藏 ⇒ 丝印层只留人工加的装配标识」⇒ 要么人工加板面, 要么改生成器 (★改真源 = main 地界★) ⑤ 排归属 (V-1-①) 未定案 ⇒ 若定案是「本板两排反」本条要跟着改 | ① `SOURCES` 加 `ISS-354` ② `MARKERS` 加 `U_PWR_SW` (★★ISS-412 §7.1-P2 已提过同一个动作★) ③ ★`check_part_selection_matrix.py:62` 把两只显式列进 `OUT_OF_SCOPE` ⇒ 要不要动那道闸 = main 地界★ ④ `check_iss354_mfg_closure.py` 的 `REFS` 不含这两只 ⇒ 同上 ⑤ 最终 OPN 确认 (TI TPS22991RAA / UQFN-4) ⇒ 官网可查, 但【是不是这一只】是老板拍 | ① `SOURCES` 加 `ISS-354` ② `MARKERS` 加 `Q1`/`Q2`/`U_BATPROT` (★`U_LDO_S28`/`U_SUPV` 已在 MARKERS 里, 但命中的是 B03 补 pad3 / B04 DNP ⇒ **同位号 · 不同动作**★) ③ 最终 OPN ↔ 封装映射表 ⇒ 老板拍 + 落表 ④ 符号脚数跟到 (Q1/Q2 补 8 脚见老账5) ⑤ ★**收工验收不能只看 `check_iss354_mfg_closure.py` rc=0** —— 它不判板面, 必须加本条的 pcbnew 读数 | ① `SOURCES` 加 `ISS-354` ② `MARKERS` 加 `Q1`/`Q2` ③ ★§2 全文 `BAT_GATE`/`CSD16406Q3`/`BQ2970` 命中数 = 0 ⇒ 必须是新 id★ ④ 符号补 8 脚 ⇒ 网表+脚表两张真源表落表 (★本单零落表★) ⑤ Q1/Q2 最终 OPN ⇒ 老板拍 | ① `SOURCES` 加 `ISS-354` ② `MARKERS` 加 `Q1`/`Q2` ③ ★§2 全文 `BAT_GATE`/`CSD16406Q3`/`BQ2970` 命中数 = 0 ⇒ 落清单时必须是新 id★ ④ 符号补 8 脚 ⇒ 网表 + 脚表两张真源表落表 (★三张真源表本单零落表★) ⑤ Q1/Q2 最终 OPN (CSD16406Q3 / BQ2970) ⇒ 老板拍 |
| ⑧ **验收判据** | ★见 §8 `B38_SOM_PIN1_SILK.acceptance_cmd`★ ⇒ 4 个座各 ≥1 个 F.SilkS 图元 (且图形能区分 pin-1 那一排) | ★见 §8 `B39_LOADSW_UQFN4_LAND.acceptance_cmd`★ ⇒ 两只都 pads=4 + bbox 0.85×0.75 + 4 pad 单排 @0.4mm pitch + pad net 逐字对上 | ★见 §8 `B40_FP_5REF_SWAP.acceptance_cmd`★ ⇒ 5 个 ref 的封装 ID / pad 数 / 几何 与最终 OPN 真封装逐条对上 (Q1/Q2 各 8 脚 + 中心 EP; U_BATPROT 6; U_LDO_S28 X2SON 1.0×1.0; U_SUPV SOT-23-6) | ★见 §8 `B41_FP_TPS7A20_FAMILY.acceptance_cmd`★ ⇒ 6 只的 FPID 非空且与真封装一致 + 7 只 `U_LDO_*` 里零占位封装残留 | ★见 §8 `B42_Q1Q2_PADNET.acceptance_cmd`★ ⇒ 两只各 8 pad (pad2=G/pad3=S/pad4=G/pad5-8=D) + 零焊盘挂 `BAT_GATE` + `check_netlist_selfconsistency.py --expect-resolved` rc=0 |

### §1-3 · ★★编号冲突: ★两套上游建议撞号了 (★本单实读发现·本单给映射表·拍板是 main 的事★)★★

★**实读**: ★ISS-412 §7.1-P4 建议老账 5 条用 `B34_SOM_PIN1_SILK` / `B35_LOADSW_UQFN4_LAND` / `B36_FP_5REF_SWAP` / `B37_FP_TPS7A20_FAMILY` / `B38_Q1Q2_PADNET`; ★ISS-431 §5-1 建议新 4 条用 `B34_ID_DETECT_ENC` / `B35_LIGHT_5V_SOURCE` / `B36_LED_G_ESCAPE` / `B37_TP_CSI_RELOC` ★
★★**⇒ `B34`~`B37` 四个号被两套建议同时占用 ⇒ ★★若 main 照抄两套建议, 清单页会出现重复 id ⇒ 覆盖度闸的 items 解析会炸 (fail-closed) ⇒ 必有一套落不进去★★** ★

★**本单的处理 (★只登记映射, 不代拍★)**: ★**新 4 条沿用 ISS-431 的 `B34`~`B37` (★ISS-431 是本单的直接上游, 且它是【增量差集】单, 编号先占★) · 老账 5 条顺延到 `B38`~`B42` (★与 ISS-412 建议的相对顺序一致★)** ★

| ISS-412 建议 id | ★**本单建议 id** ★ | ISS-431 建议 id | ★**本单建议 id** ★ |
|---|---|---|---|
| `B34_SOM_PIN1_SILK` | ★**`B38_SOM_PIN1_SILK`** ★ | `B34_ID_DETECT_ENC` | ★**`B34_ID_DETECT_ENC`** ★ |
| `B35_LOADSW_UQFN4_LAND` | ★**`B39_LOADSW_UQFN4_LAND`** ★ | `B35_LIGHT_5V_SOURCE` | ★**`B35_LIGHT_5V_SOURCE`** ★ |
| `B36_FP_5REF_SWAP` | ★**`B40_FP_5REF_SWAP`** ★ | `B36_LED_G_ESCAPE` | ★**`B36_LED_G_ESCAPE`** ★ |
| `B37_FP_TPS7A20_FAMILY` | ★**`B41_FP_TPS7A20_FAMILY`** ★ | `B37_TP_CSI_RELOC` | ★**`B37_TP_CSI_RELOC`** ★ |
| `B38_Q1Q2_PADNET` | ★**`B42_Q1Q2_PADNET`** ★ | — | — |

★**⇒ 编号空间 `B34`~`B42` 共 9 个号, 与清单页现状 (33 条, `B34`~`B78` 命中 0) 无冲突** ★

---

## ★§2 · 「前置依赖链」的机器判据 (★`SOURCES` / `MARKERS` 各自缺哪几个 + 加成员后 P4 会转绿的可复现验证步骤★)★

### §2-1 · `SOURCES` 缺 3 个成员 (★缺任何一个 ⇒ 对应条目落不进清单页★)

| 要加的成员 | 它挡住哪几条 | 加了之后的效果 | 谁拍 |
|---|---|---|---|
| ★**`ISS-354`** ★ | ★老账1 / 老账2 / 老账3 / 老账4 / 老账5 (5 条)★ | 这 5 条的 `source_iss` 通过 P4 反向判据 | ★main (★ISS-412 §7.1-P1 已提过同一个动作★)★ |
| ★**`ISS-427`** ★ | ★Δ1 / Δ2 / Δ3 (3 条)★ | 这 3 条通过 P4 | ★main (★ISS-431 §5-3 已提过★)★ |
| ★**`ISS-430`** ★ | ★Δ4 (1 条)★ | 这 4 条通过 P4 | ★main (★ISS-431 §5-3 已提过★)★ |

★**⇒ ★`SOURCES` 一次加 3 个成员 (11 → 14) 就能解掉 9 条的 P4 阻塞★ (★只加成员·一个都不减·不放宽任何判据★)** ★

### §2-2 · `MARKERS` 缺 8 个位号 + 1 个【网名通道】

| 要加的成员 | 类型 | 它保护哪一条 | 备注 |
|---|---|---|---|
| `R_PU_ID0` | 位号 | Δ1 | 建议同批加 `R_PU_ID1` / `R_ID_JMP0` / `R_ID_JMP1` |
| `D_ESD_LIGHT` | 位号 | Δ2 | ★`D_ESD_LIGHT` 现在也不在 MARKERS 里★ |
| ★**`LIGHT_5V`** ★ | ★**网名**★ | ★Δ2★ | ★★位号标记法抓不到网名 ⇒ 光加位号不够 ⇒ 覆盖度闸要加『网名标记』通道 (★这条是新增机制, 不是加一个成员★)★★ |
| `LED_G_D` | 网名 | Δ3 | ★现在在 MARKERS 里的是 `D_LED_G` (同位号不同动作的典型)★ |
| `TP_CSI_D0_N` | 位号 | Δ4 | ★四只挑一只, 否则一只都抓不到★ |
| `U_PWR_SW` | 位号 | 老账2 | ★现在只有 `U_EN_SW`★ |
| `Q1` / `Q2` | 位号 | 老账3 / 老账5 | ★都不在★ |
| `U_BATPROT` | 位号 | 老账3 | |
| ★**老账1 (丝印)** ★ | ★**无位号**★ | 老账1 | ★★丝印类【不带位号】⇒ `MARKERS` 加不了 ⇒ 只能靠『非位号类标记』或本闸 T4 直查板面★★ |

★**⇒ `MARKERS` 26 → 34 (加 8 个位号) + 另加 2 类通道 (网名标记 / 非位号类标记) ★**

### §2-3 · ★「加成员后 P4 会转绿」的可复现验证步骤 (★沙盒·真盘零写★)★

```bash
# ① 沙盒复制覆盖度闸, 只改 SOURCES (加 ISS-354 / ISS-427 / ISS-430)
mkdir -p tmp/iss435/sb_sources
cp HW/check_onepass_preflight_coverage.py tmp/iss435/sb_sources/cov.py
# ② 沙盒复制清单页, 把 9 条的 id/source_iss 插进 items JSON
cp HW/PCB/BOARD_ONEPASS_PREFLIGHT.md tmp/iss435/sb_sources/preflight.md
# ③ 跑覆盖度闸 --checklist 指沙盒副本
python3 HW/check_onepass_preflight_coverage.py --checklist tmp/iss435/sb_sources/preflight.md ; echo "rc=$?"
# ★期望: 加 SOURCES 之前 rc=1 且逐字报『source_iss='ISS-427' 不在来源单全集里 ⇒ 来源不明』★
# ★      加 SOURCES 之后, 同一份 item 的【来源不明】那一行消失 (★其余判据是否转绿另说★)★
```

★**★顺序硬依赖 (★给 main 的硬约束★)**: ★**`SOURCES` 加成员【必须先于】清单页加 item ⇒ 否则中间那一步 P4 必假红 ⇒ ★★main 落补丁时可以一次性把 `ISS-354` + `ISS-427` + `ISS-430` 三个一起加 (★只加成员、不放宽任何判据★)★★** ★

### §2-4 · ★本单自己可复跑的等价验证 (★不依赖 main 落补丁★)★

★**本闸 `HW/check_onepass_boardside_action_spec.py` 的 T2 就是这条依赖的机器读数**: ★它逐条读 9 条的 `source_iss`, 跟覆盖度闸现读的 `SOURCES` 对拍 ⇒ **今天 9 条全部不在 ⇒ T2 红 (★红的是现状·不是闸坏了★)** ★

---

## ★§3 · 「加这 9 条不许偷改别的」的保护判据 (★机器可判★)★

★**⇒ main 落这 9 条时, 下面 5 组判据必须逐条绿, 才算「只加了 9 条」** ★

| # | 保护对象 | 判据命令 | 期望读数 (★今天实测基线★) |
|---|---|---|---|
| 1 | ★**33 条既有 B 项的 9 个字段逐字未变** ★ | `python3 tmp/iss435/guard_items.py` (★本单留在 `tmp/` 的只读比对器★) | 33 条逐条 (id, source_iss, title, current_state, action, criterion, step, blocked_by, evidence) 全等 ⇒ 差异 0 处 |
| 2 | ★**既有 4 个页面正文 md5 逐字未变 (除清单页 items 块)** ★ | `md5sum HW/PCB/BOARD_ONEPASS_PREFLIGHT.md HW/PCB/BOARD_ONEPASS_WORKPACKET.md HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` | ★今天实测: `192873f6c977b376c28785824a82f9f1` / `00b0ea5bae70b7f663b55b9b80014d03` / `f34d8f26415a10253e9f1a27ea2f5579` / `0da04083e8f08db98ae3e82733744953` ★ (★注: 清单页 main 落 9 条后它【必然变】⇒ 判据 1 才是它的正确保护法★) |
| 3 | ★**既有闸判据常量未变 (除 `SOURCES`/`MARKERS` 加成员)** ★ | `md5sum HW/check_onepass_preflight_coverage.py HW/check_onepass_boardside_universe_delta.py HW/check_onepass_veto_to_boardside_gap.py state/gate_check.py` | ★今天实测: `fc37ea0eee9cea6a1f2b91e3d2f581dc` / `7deed00f6513090a0e8694be45393515` / `2880034ec7d14dab2085509befaa9bca` / `3512434c888bf0bd0ea880ac7fa23279` ★ (★`check_onepass_preflight_coverage.py` 在 main 加成员后【必然变】⇒ 正确保护法 = 「只许加成员, 一个都不许减 + `WP02_BINDING` 逐字未变」★) |
| 4 | ★**`WP02_BINDING` 逐字未变 (除非 main 主动加 ⑧ 键)** ★ | `sed -n '251,266p' HW/check_onepass_preflight_coverage.py` | 逐字对比 §5 基线快照 |
| 5 | ★**本单自己的新闸零挂链** ★ | `grep -c "check_onepass_boardside_action_spec" state/gate_check.py` | ★**0** ★ |

★**★补一条最容易偷改的 (★本单实读发现★)**: ★**`SOURCES` 只许【加成员】, 一个都不许减** ⇒ 机器判据 = `set(现在的 SOURCES) ⊇ set(基线的 11 个)` ★**同理 `MARKERS` 也只许加不许减** ⇒ ★**两处都改完后, 「减成员」这个动作本身要能被机器抓到** ★

---

## ★§4 · 证据分级表 (★逐条标★)★

★**口径**: ★**本单用 `[官网]` 表示原厂文档, 与门禁链 `state/gate_check.py` 的 `EVIDENCE_TAGS` 里的 `[官方]` 同义 ⇒ 两处写法并列标注, 免得门禁链判不出证据等级** ★

| 等级 | 含义 | 本单里的具体条目 |
|---|---|---|
| ★**[实测]** ★ | 本机实跑读数 | ★**全部 9 条的载体读数** (器件位号 / 值 / pad→net / 坐标 / 封装几何 / 铜段数 / 焊盘数 / F.SilkS 计数) · ★**板三证 + 三张真源表 md5** · ★**`MARKERS` 26 / `SOURCES` 11 的 AST 现读** · ★**清单页 33 items / `B34`~`B78` 命中 0** · ★**作业包 §0.2 ③ 7 子项** · ★**DRC violations=0 / unconnected=45 / schematic_parity=0** · ★**6 条直接相关断点 (#2/#6/#8/#12/#28/#37)** · ★**6 道既有闸的裸跑 rc** · ★**`U_LDO_*` 7 只 FPID 全空** · ★**`Q1`/`Q2` pad→net 共挂 `BAT_GATE`** · ★**`check_som_area_overlap.py` 现状 C4 = 0.360 mm** ★ |
| ★**[官网]** ★ (= 门禁链的 `[官方]` · 原厂文档) | 器件/连接器原厂文档 | ★**RK3572 datasheet §3.10 Table 3-16** (AIN 模拟输入范围 = AVSS18~AVDD18 ⇒ 1.8V 域) ★ · ★**TI `TPS22991RAA`** = UQFN-4 (RAA) 0.85×0.75mm 单排 4 脚 @0.4mm pitch · ★**Hirose** 原图 Note 4 「This connector is NOT polarized」· ★**CSD16406Q3 / BQ2970 / TPS3808G01DBVR / TPS7A2028DQNR / TPS7A20 系列** 真封装 (TI Datasheet) ★ |
| ★**[媒体]** ★ | 第三方报道/教程 | ★**本单无一条结论依赖媒体源** ⇒ 本栏空 (★诚实登记: 空, 不是漏写★) ★ |
| ★**[推算]** ★ | 由实测/官网事实推导 | ★**『10k 上拉到 3.3V 打进 1.8V 域 SARADC = 过压』** (由板面读数 + 官网 AIN 范围推出) · ★**『装反 = 101 处硬短』** (由 V-2 实测推出) · ★**『实物落不进 UQFN-4 ⇒ 板子不完整 ⇒ 一票否决』** (由官网封装尺寸 + 板面 land 尺寸推出) · ★**『只改 5 个 ref 会留下 100+ 个占位封装 ⇒ 板 md5 变第二次』** (ISS-354 V-3-② 逐字 + 本单实测 7 只 `U_LDO_*` FPID 全空) · ★**74 件投产包级联数** (ISS-430 推算口径) · ★**边缘净距 0.2000mm = DRC 阈值 ⇒ 零裕量** (由本单 DRC violations=0 + 该几何推出) ★ |
| ★**[0数据]** ★ | 无数据 / 待查 | ★**6 只 TPS7A20 LDO 的具体 OPN 归属** · ★**5V 源器件的型号/封装/电流** (★选型未拍★) · ★**`D_ESD_LIGHT` 的 ESD 阵列型号** · ★**Q1/Q2 最终 OPN** (CSD16406Q3 / BQ2970) · ★**BOM 里 OPN 仍 `[0数据]` 的 12 个名单** (ISS-354 闸 C2 现读) · ★**编码档位表 (几档/每档电压)** · ★**排归属定案结果 (V-1-①)** ★ |

---

## ★§5 · 边界自证 (★本单改了什么 / 没改什么 · 机器读数★)★

| 项 | 自证口径 | 读数 |
|---|---|---|
| ★**零写板** ★ | ★**`HW/PCB/demo_mainboard.kicad_pcb` 一个字节未写** ★ | ★md5 `611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime `2026-11-06 07:07:17.362193413` (★跑前跑后逐字复核★)★ |
| ★**零落表** ★ | ★**网表 / 脚表 / BOM / 原理图 一个字节未动** ★ | ★`6aee500e60ba0732f83a9cf557ba90ab` / `9174309df1ec9411ac8e8d9e80ee386a` / `5b9993992405904a60ac96a020b375d8`★ |
| ★**零改既有闸判据** ★ | ★**`HW/check_onepass_preflight_coverage.py` (含 `MARKERS`/`SOURCES`/`WP02_BINDING`) · `HW/check_onepass_boardside_universe_delta.py` · `HW/check_onepass_veto_to_boardside_gap.py` · `state/gate_check.py` · `state/merge.py` 一个字节未动** ★ | ★md5 `fc37ea0eee9cea6a1f2b91e3d2f581dc` / `7deed00f6513090a0e8694be45393515` / `2880034ec7d14dab2085509befaa9bca` / `3512434c888bf0bd0ea880ac7fa23279` / `c9191025020fefd9b475e2573a335815`★ |
| ★**零改既有页正文** ★ | ★**`BOARD_ONEPASS_PREFLIGHT.md` · `BOARD_ONEPASS_WORKPACKET.md` · `BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` · `BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` 一个字节未动** ★ | ★md5 `192873f6c977b376c28785824a82f9f1` / `00b0ea5bae70b7f663b55b9b80014d03` / `f34d8f26415a10253e9f1a27ea2f5579` / `0da04083e8f08db98ae3e82733744953`★ |
| ★**零挂链** ★ | ★**本单新闸不进 `state/gate_check.py`** ★ | ★`grep -c "check_onepass_boardside_action_spec" state/gate_check.py` = **0** ★ |
| ★**零外发** ★ | ★**不发邮件 / 不询价 / 不问询 / 不采购** ★ (老板 2026-11-11 19:31 + 2026-11-12 02:02) | ★本单只读了本机文件 + 板面读数 + 官网器件封装事实 (已在既有页里有的) ⇒ **零外发** ★ |
| ★**不代拍** ★ | ★**`SOURCES` 加不加成员 / `MARKERS` 加哪几个 / 补丁落不落 / 新闸挂不挂 / Δ2 的 5V 源选哪个型号 / Δ3 逃逸三选一 / Δ4 三修法 = 全是 main + 老板的活** ★ | ★见 §6 的 8 条问句 ★ |
| ★**不自签** ★ | ★**`state/issue_log.yaml` 一个字节未写** ★ | ★本单只走 `state/frag_write.py --agent hw-lead` 写自己分片 `state/fragments/hw.yaml` ★ |
| ★**只写允许的文件** ★ | ★**新建 3 件 + 分片 + 留证/沙盒** ★ | ★① 本页 ② `HW/check_onepass_boardside_action_spec.py` ③ `HANDOFF/2026-11-30_hw-lead_ISS435_板侧动作可执行规格化.md` ④ `state/fragments/hw.yaml` (走 `frag_write.py`) ⑤ `logs/iss435/` + `tmp/iss435/` (★沙盒只落项目盘, 零系统 `/tmp` 写入★) ★ |
| ★**先落盘, 后汇报** ★ | ★**每做完一件交付物立刻落盘** ★ | ✔ |

---

## ★§6 · 留给 main 的问句 (★一条都不代拍★)★

| # | 问句 | ★**本单的倾向 (只登记, 不代拍)** ★ | 影响 |
|---|---|---|---|
| ① | ★**编号撞号: ISS-412 建议的老账 5 条 `B34`~`B38` 与 ISS-431 建议的新 4 条 `B34`~`B37` 冲突 ⇒ 采纳本单 §1-3 的 `B34`~`B42` 映射表, 还是另有编号口径?** ★ | ★**采纳本单 §1-3 的映射 (新 4 条占 `B34`~`B37`, 老账 5 条顺延 `B38`~`B42`)** ★ | ★落清单页的 id 唯一性 (★撞号 = items 解析炸 = fail-closed★)★ |
| ② | ★**`SOURCES` 一次加 `ISS-354` + `ISS-427` + `ISS-430` (11→14) 你批不批?** ★ | ★**批** (★只加成员·不放宽判据·不加则 9 条一条都落不进清单★)★ | ★9 条的 P4 阻塞★ |
| ③ | ★**`MARKERS` 加哪几个? 本单 §2-2 列了 8 个位号 (`R_PU_ID0`/`D_ESD_LIGHT`/`LED_G_D`/`TP_CSI_D0_N`/`U_PWR_SW`/`Q1`/`Q2`/`U_BATPROT`) + 建议 `R_PU_ID1`/`R_ID_JMP0`/`R_ID_JMP1` 同批** ★ | ★**批位号那批; ★但 `LIGHT_5V` 与老账1 的丝印类【不是位号】⇒ 要不要给覆盖度闸加『网名标记 / 非位号类标记』通道, 是个机制决定 ⇒ 本单不代拍** ★ | ★Δ2/Δ3/Δ4 + 老账1 的标记保护★ |
| ④ | ★**`WP02_BINDING` 加 ⑧ 键把 9 条绑进作业包 §0.2 ③ (7 项 → 16 项)? 你批不批?** ★ | ★**批** (★ISS-343 加严块的自然延伸★)★ | ★9 条进了 §2 之后有没有绑定约束★ |
| ⑤ | ★**新闸 `HW/check_onepass_boardside_action_spec.py` 挂不挂进 `state/gate_check.py`?** ★ | ★**本单零挂链 ⇒ 由你拍** (★建议挂在「板只改一次」那一趟的开工前置位, 不建议挂进日常 cron 位 —— 理由见交卷页 B2★)★ | ★9 条以后有没有人盯★ |
| ⑥ | ★**Δ2 的 5V 源器件 (型号/封装/电流) 谁拍?** ★ | ★**老板 + main** (★本单只登记「必须有一颗真 5V 源器件」这个事实 + `D_ESD_LIGHT` 现为 2 脚 DNP 待选型件; ★不选型★)★ | ★Δ2 的落表与落位★ |
| ⑦ | ★**Δ3 的逃逸三选一 (换层 / 换过孔 / `LED_B` 改道) + Δ4 的三修法 (改框 / 挪板 / 记偏差) 谁拍?** ★ | ★**老板** (★ISS-427 Q-5 与 ISS-430 Q1 已登记; ★本单不代拍, 只把「不拍 = 这两条落不下去」写死★)★ | ★Δ3/Δ4 的落位与布线★ |
| ⑧ | ★**老账3 与老账4 是不是必须同一趟做?** ★ | ★**必须** (★V-3-② 逐字: 只改 5 个 ref 会留下 100+ 个占位封装 ⇒ 板 md5 变第二次★) ★⇒ ★**建议把这两条绑成清单页里的同一个 step (S6) 并在作业包 §0.2 ③ 里写成同一子项** ★ | ★板 md5 只许变一次★ |

---

## ★§7 · 老账 5 条的逐条销账结论 (★每条: 仍在不在全集里 / 为什么没销 / 销掉它需要谁做什么 / 是不是被别的单覆盖了★)★

### §7-0 · ★机器复核 (★本单自己实跑, 用 ISS-412 真相页机器块里的 `probe_tokens` 现读三处承载★)★

```bash
$ python3 tmp/iss435/probe_legacy5.py
清单页 items = 33 条 | 作业包 §0.2③ 行长 = 564 | MARKERS = 26
----------------------------------------------------------------------------------------------------
action                 gap      item     wp02_3   | disc-item              disc-wp  disc-mk           | 朴素覆盖 判别覆盖
----------------------------------------------------------------------------------------------------
A-SILK-SOM-PIN1        GAP-1    True     False    | -                      False    False    False    | True     False
A-LAND-LOADSW          GAP-2    False    False    | -                      False    False    False    | False    False
A-FP-5REF-SWAP         GAP-3    False    False    | -                      False    False    False    | False    False
A-FP-6LDO-TPS7A20      GAP-4    False    False    | -                      False    False    False    | False    False
A-PADNET-Q1Q2          GAP-5    False    False    | -                      False    False    False    | False    False
----------------------------------------------------------------------------------------------------
★★朴素 token 法【假阳性】: A-SILK-SOM-PIN1 命中 token=['J_SOM_P1'] ⇒ 命中 item=['B32_V2_NET_RENAME'] —— 但那条 item 讲的是【别的动作】★
     ⇒ ★★结论: 『老账 5 条至今一条未销』成立, 但【判定方法】必须用动作判别 token, 不能用纯位号 token★★
清单页 ids 里有没有 B3[4-9]: 无
```

★**⇒ 5 条差集【至今一条都没进全集】⇒ 与 ISS-412 签收时 (2026-11-25 06:40) 完全一致 ⇒ ★★这 5 天里没有任何一条被 main 或任何人补进去★★** ★

### §7-0b · ★★本单实读时发现的一个【判定方法缺陷】(★上游两单都踩了·本单已修正·必须交 main★★)★

★**ISS-412 真相页 §5 机器块里, 5 条动作的 `probe_tokens` 混进了【纯位号 token】** ★
★**实测反例**: ★`A-SILK-SOM-PIN1` 的 token 里含 `J_SOM_P1` ⇒ 朴素 token 命中清单页 `B32_V2_NET_RENAME` ⇒ ★**但那条 item 讲的是【V-2 网改名 · 3 处焊盘网名改】, 与【pin-1 极性丝印】毫无关系** ⇒ ★★朴素 token 法会把 GAP-1 误判成「已覆盖」★★ ★

★**⇒ 这跟 Δ3 撞的是【同一个坑】: 【同位号 · 不同动作】** ★
★**⇒ 本单的做法**: ★**① 在 `tmp/iss435/probe_legacy5.py` 里把判别 token 换成【动作判别词】(去掉纯位号) ⇒ 5 条全部判 False** ★**② 本单新闸 `HW/check_onepass_boardside_action_spec.py` 的 T4 用的就是【动作判别 + 板面载体实存】双判据, 不用纯 token 命中** ★
★**⇒ 结论不变**: ★★『老账 5 条至今一条未销』这个【结论】是对的 (ISS-412 签收时它也用 §2 全文 `丝印`/`silk`/`极性`/`pin-1` 命中数 = 0 交叉验证过) ⇒ ★**但【判定方法】有假阳性 ⇒ 下游任何单拿 ISS-412 的 `probe_tokens` 直接用, 都会踩★★** ★
★**⇒ 交 main 的动作 (★本单不代拍★)**: ★**要么把 ISS-412 机器块里的 `probe_tokens` 改成动作判别词 (★那是 ISS-412 真相页的正文 = 既有页 = main 地界★), 要么在本单的新闸里固化判别词 (★本单已做, 见 T4★)** ★

### §7-1 · 逐条销账结论

| # | 老账 | ★**还在不在全集里?** ★ | ★**为什么没销** ★ | ★**销掉它需要谁做什么** ★ | ★**是不是被别的单覆盖了?** ★ |
|---|---|---|---|---|---|
| ★**老账1** ★ | ★**GAP-1 / V-1-② · 4 个 SoM 座 pin-1 极性丝印** ★ | ★**不在** ★ (三处承载全 0) | ★**① 不在 §2 的 33 条 B 项里** (`丝印`/`silk`/`极性`/`polarity`/`pin-1` 在 §2 全文命中数 = 0) ★**② 不在作业包 §0.2 ③ 的 7 个子项里** ★**③ 26 个 `MARKERS` 全是位号, 没有丝印类标记 ⇒ 位号标记法天然盲区** ★**④ 全仓 `HW/*.py` + `state/*.py` 里没有任何一道闸检查 SoM 座的丝印图元** ★ ⇒ ★★这是【真空洞】: 连另一道闸都看不见★★ | ★**① main 把 `ISS-354` 加进 `SOURCES` ② main 把本条加进 §2 逐条表 (id `B38_SOM_PIN1_SILK`) + 作业包 §0.2 ③ ④ 老板拍丝印图形方案 (三角/缺口/字符) ⑤ 板那一趟 S7 落实 (或改生成器 `state/gen_pcb_netlist_board.py:447` 的丝印策略)** ★ | ★**没有被任何别的单覆盖** ★ —— ★ISS-412 把它列为 GAP-1, 本单把它规格化成 `B38_SOM_PIN1_SILK`; ★ISS-431 只把它当「老账」引用, 没展开成动作★ ⇒ ★★不是重复计账, 是同一件事的【规格化】★★ |
| ★**老账2** ★ | ★**GAP-2 / V-3c · 两只必装负载开关 land 换 UQFN-4** ★ | ★**不在** ★ (三处承载全 0) | ★**① `U_PWR_SW` 在 §2 全文只出现在 V-3c 段内, §2 的 33 条 B 项里没有它** ★**② 不在 §0.2 ③** ★**③ 26 个 `MARKERS` 里只有 `U_EN_SW`, 没有 `U_PWR_SW` ⇒ 而 §2 里与 `U_EN_SW` 相关的只有 `B05_U_EN_SW_VALUE` (Value 属性陈旧) ⇒ 【同位号 · 不同动作】** ★**④ `check_iss354_mfg_closure.py` 的 `REFS` 只含 Q1/Q2/U_BATPROT/U_LDO_S28/U_SUPV (不含这两只) · `check_part_selection_matrix.py:62` 把这两只显式列进 `OUT_OF_SCOPE`** ⇒ ★★也是【真空洞】★★ | ★**① main 加 `ISS-354` 进 `SOURCES` + 加 `U_PWR_SW` 进 `MARKERS` ② main 把 `B39_LOADSW_UQFN4_LAND` 落进 §2 + §0.2 ③ ③ 老板确认最终 OPN (TI TPS22991RAA) ④ main 决定 `check_part_selection_matrix.py` 的 `OUT_OF_SCOPE` 怎么处理 ⑤ 板那一趟 S6 换 land** ★ | ★**没有被覆盖** ★ —— ★它与 `B05_U_EN_SW_VALUE` 是【同位号 · 不同动作】, 与 ISS-412 的 GAP-2 是同一件事的【规格化】★★ |
| ★**老账3** ★ | ★**GAP-3 / V-3-① · 5 个 ref 换真封装** ★ | ★**不在** ★ (三处承载全 0) | ★**① §2 里与这 5 个位号相关的只有 B03 (补 pad3) / B04 (DNP) / B06 (Value 属性) —— 没有一个是换封装** ★**② 不在 §0.2 ③** ★**③ `MARKERS` 里 `U_LDO_S28`/`U_SUPV`/`TPS7A20` 在, 但命中的都是别的动作; `Q1`/`Q2`/`U_BATPROT` 根本不在** ★**④ `ISS-354 ∉ SOURCES`** ★ ⇒ ★**这是【换域登记】: 在作业包 §9-6 改项清单 + `check_iss354_mfg_closure.py` 视野内, 但 §2 清单没登记** ★ | ★**① main 加 `ISS-354` 进 `SOURCES` + 加 `Q1`/`Q2`/`U_BATPROT` 进 `MARKERS` ② main 把 `B40_FP_5REF_SWAP` 落进 §2 + §0.2 ③ ③ 老板拍最终 OPN ↔ 封装映射 ④ 板那一趟 S6 换封装 (★必须与老账4 同趟★)** ★ | ★**没有被覆盖** ★ —— ★它与 `B03`/`B04`/`B06` 是【同位号 · 不同动作】; ISS-412 GAP-3 是同一件事的【规格化】★★ |
| ★**老账4** ★ | ★**GAP-4 / V-3-② · 同族 6 只 TPS7A20 封装几何** ★ | ★**不在** ★ (三处承载全 0) | ★**① `MARKERS` 里的 `TPS7A20` 命中的是 B06 (Value 属性) ⇒ 同位号不同动作** ★**② 不在 §2 33 条里 (没有一条讲封装几何) ③ 不在 §0.2 ③** ★**④ `ISS-354 ∉ SOURCES`** ★ ⇒ ★**换域登记** ★ | ★**① 同老账3 的 ①② ④ ② 老板拍 6 只的 OPN ③ 板那一趟 S6 与老账3 同趟做 (★V-3-② 逐字: 拆开 ⇒ 板 md5 变第二次★)** ★ | ★**没有被覆盖** ★ —— ★它是老账3 的【同族尾巴】, 两条绑在一起才不炸 md5★ |
| ★**老账5** ★ | ★**GAP-5 / V-3b · Q1/Q2 pad→net 重排 + 拆 BAT_GATE 共网 + 符号补 8 脚** ★ | ★**不在** ★ (三处承载全 0) | ★**① §2 全文 `BAT_GATE`/`CSD16406Q3`/`BQ2970` 命中数 = 0** ★**② 不在 §0.2 ③** ★**③ `Q1`/`Q2` 不在 26 个 `MARKERS`** ★**④ `ISS-354 ∉ SOURCES`** ★ ⇒ ★**换域登记** ★ | ★**① main 加 `ISS-354` 进 `SOURCES` + 加 `Q1`/`Q2` 进 `MARKERS` ② main 把 `B42_Q1Q2_PADNET` 落进 §2 + §0.2 ③ ③ 符号补 8 脚 ⇒ 网表 + 脚表两张真源表落表 (★main 排落表那一趟★) ④ 老板拍 Q1/Q2 最终 OPN ⑤ 板那一趟 S2 + S6 + S8** ★ | ★**没有被覆盖** ★ —— ★它与老账3 共享载体 `Q1`/`Q2` 但【动作不同】(★老账3 = 封装几何, 老账5 = pad→net 映射 + 共网拆分★) ⇒ ★★两条都要落, 不能合并成一条★★★★ |

### §7-2 · ★老账 5 条的销账小结 (★本单最硬的一句★)★

★★**5 条老账 (ISS-354 的一票否决项) 至今【一条未销】—— 不是「忘了」, 是【结构性销不掉】: 它们的 `source_iss=ISS-354` 不在覆盖度闸的 `SOURCES` 里 ⇒ 落不进清单页 ⇒ 不在清单页就没人勾 ⇒ 不勾就不做 ⇒ 板那一趟漏做 ⇒ 板 md5 变第二次★★ ★★**
★★**⇒ 销账的唯一钥匙 = `SOURCES` 加 `ISS-354` (一个成员) + 清单页落 5 条 + 作业包 §0.2 ③ 加 5 项 ⇒ ★★这是一个 main 一次能落完的机械动作, 但它【必须由 main 拍】, 本单不代拍★★ ★★**

---

## ★§8 · 机器块 (★JSON · 新闸 `HW/check_onepass_boardside_action_spec.py` 按这份注册表判★)

★**schema**: `board-boardside-action-spec/v1` · ★**每条 8 字段**: `id` / `carriers` / `source_iss` / `step` / `board_md5_changes`+`board_md5_reason` / `criterion_cmd`+`criterion_expect` / `preconditions` / `acceptance_cmd`+`acceptance_expect` ★

```json
{
  "schema": "board-boardside-action-spec/v1",
  "issue": "ISS-435",
  "generated_by": "hw-lead",
  "generated_at": "2026-11-30",
  "note": "★9 条 = Δ1~Δ4 (ISS-427 三条 + ISS-430 一条) + 老账 5 条 (ISS-354 的 V-1-② / V-3-① / V-3-② / V-3b / V-3c)★ ★每条 8 字段: id/carriers/source_iss/step/board_md5_changes+criterion_cmd/preconditions/acceptance_cmd★ ★本块由 HW/check_onepass_boardside_action_spec.py 读 (T1~T5)★",
  "actions": [
    {
      "id": "B34_ID_DETECT_ENC",
      "delta": "Δ1",
      "origin": "ISS-431 §2-1 主表 Δ1 (★来源单 ISS-427 交卷页 §5 死因归属表第 3 条★)",
      "title": "ID_DETECT_0 / ID_DETECT_1 编码网络重做: 10k 上拉到 3.3V 打进 1.8V 域 SARADC = 过压 + 只有 2 态 ⇒ 改成 0~1.8V 内分压码",
      "carriers": {
        "refdes": [
          "R_PU_ID0",
          "R_PU_ID1",
          "R_ID_JMP0",
          "R_ID_JMP1",
          "TP_ID"
        ],
        "nets": [
          "ID_DETECT_0",
          "ID_DETECT_1",
          "VDD_3V3_IO",
          "VDD_1V8_IO",
          "LIGHT_1V8"
        ],
        "note": "终点焊盘 = J_SOM_P1.pad32 (ID_DETECT_0) / J_SOM_P1.pad36 (ID_DETECT_1) · 1.8V 域 SARADC"
      },
      "source_iss": "ISS-427",
      "step": [
        "S2",
        "S6"
      ],
      "step_detail": "S2 = 网表语义 + BOM 落表 (R_PU_ID0/1 与 R_ID_JMP0/1 的编码方案改) · S6 = 板面同步 (Value 属性写进 .kicad_pcb + 电阻网络拓扑)",
      "board_md5_changes": true,
      "board_md5_reason": "会变: ① Value 属性确实写进 .kicad_pcb (板面实测 R_PU_ID0 value='10k ±1%') ⇒ 改阻值/改标值 = 板文件字节变; ② 编码网络从「上拉+0Ω 跳线 2 态」改成分压码 ⇒ 拓扑/封装可能变",
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('R_PU_ID0','R_PU_ID1','R_ID_JMP0','R_ID_JMP1','TP_ID')])\"",
      "criterion_expect": "现状: R_PU_ID0/R_PU_ID1 value='10k ±1%' 且 pad2 net='VDD_3V3_IO' (3.3V) · R_ID_JMP0/1 = '0Ω (跳线位)' ⇒ 2 态 · 收工: pad2 不再挂 VDD_3V3_IO + 编码态 ≥ 3 档 + 最高档 ≤ 1.8V",
      "preconditions": [
        "① SOURCES 必须先加 ISS-427 (★覆盖度闸 P4 判『source_iss 不在来源单全集 ⇒ 来源不明』直接红★) ⇒ 顺序硬依赖: 先 SOURCES 后清单页 item",
        "② MARKERS 必须先加 R_PU_ID0 (★26 个 MARKERS 里没有 ⇒ 覆盖度闸块①对这条零敏感★) · R_PU_ID1 / R_ID_JMP0 / R_ID_JMP1 建议同批加",
        "③ 编码档位表 (几档 / 每档电压) 未拍 ⇒ 老板 + SW 侧 (ISS-427 只给了『0~1.8V 分压码』方向)",
        "④ 落表要同步改脚表 (三张真源表之一) ⇒ 属落表那一趟, 不是本单"
      ],
      "acceptance_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('R_PU_ID0','R_PU_ID1','R_ID_JMP0','R_ID_JMP1')])\"",
      "acceptance_expect": "收工读数: 4 只器件的 pad net 全部落在 1.8V 域 (无 VDD_3V3_IO) + Value 已是新编码方案的标值 + TP_ID 仍在 ID_DETECT_0 上",
      "evidence": "[实测] 板面载体/阻值/网名读数 (本 job pcbnew 10.0.8 现读) + [官网] RK3572 datasheet §3.10 Table 3-16 (AIN 模拟输入范围 AVSS18~AVDD18 = 1.8V 域) + [推算] 『10k 上拉打到 3.3V = 过压』由前两者推导"
    },
    {
      "id": "B35_LIGHT_5V_SOURCE",
      "delta": "Δ2",
      "origin": "ISS-431 §2-1 主表 Δ2 (★来源单 ISS-427 交卷页 §5 死因归属表第 4 条 + Q-6★)",
      "title": "LIGHT_5V 相机 VCC5V 板面无源: 整网只有 3 个焊盘 + 1 段铜 ⇒ 补一颗真 5V 源器件 + 走线重画 + D_ESD_LIGHT 选型",
      "carriers": {
        "refdes": [
          "D_ESD_LIGHT",
          "CONN_CAM"
        ],
        "nets": [
          "LIGHT_5V"
        ],
        "note": "现存 3 个焊盘 = D_ESD_LIGHT.1 / CONN_CAM.30 / CONN_CAM.31 · 板面没有任何一颗 5V 源器件的焊盘挂在这张网上 · 新增 5V 源器件位号待 main 落"
      },
      "source_iss": "ISS-427",
      "step": [
        "S2",
        "S6",
        "S10"
      ],
      "step_detail": "S2 = 落表 (网表 + BOM 加 5V 源器件) · S6 = 落位 + 走线重画 · S10 = Gerber / 钻孔 / CPL / 装配 / 3D / D356 全套重出 (新器件 ⇒ 封装数 +1)",
      "board_md5_changes": true,
      "board_md5_reason": "会变: 新器件 ⇒ 封装数 +1 ⇒ 板文件重出; 且 LIGHT_5V 走线要重画 (现状 1 段铜)",
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference()+'.'+p.GetNumber(), p.GetNetname()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()=='LIGHT_5V']); print('LIGHT_5V segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LIGHT_5V')); print('D_ESD_LIGHT value =', [f.GetValue() for f in b.GetFootprints() if f.GetReference()=='D_ESD_LIGHT'])\"",
      "criterion_expect": "现状: 3 焊盘 (D_ESD_LIGHT.1 / CONN_CAM.30 / CONN_CAM.31) + LIGHT_5V segs=1 + D_ESD_LIGHT value='ESD 阵列 [待选型]' ⇒ 无源 · 收工: ≥4 焊盘 (含 5V 源器件输出焊盘) + segs ≥ 3 + D_ESD_LIGHT 已定型",
      "preconditions": [
        "① SOURCES 必须先加 ISS-427 (★同 Δ1·顺序硬依赖★)",
        "② MARKERS 加 D_ESD_LIGHT (★位号标记法抓得到★); ★★LIGHT_5V 是【网名】不是位号 ⇒ 现有 26 个位号标记天然抓不到 ⇒ 覆盖度闸要覆盖它得加『网名标记』通道, 光加位号不够★",
        "③ 5V 源器件选型 (型号 / 封装 / 输出电流 / 压差) 未拍 ⇒ 老板 + main (★本单只登记『必须有一颗真 5V 源器件』这个事实, 不选型★)",
        "④ D_ESD_LIGHT 的 ESD 阵列选型未拍 (现状是 2 脚对地 DNP 件, 不能当过路件)",
        "⑤ 落表 = 网表 + BOM 两张真源表 ⇒ 零落表纪律下要 main 排那一趟"
      ],
      "acceptance_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print(sorted([(f.GetReference()+'.'+p.GetNumber(), p.GetNetname()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()=='LIGHT_5V'])); print('LIGHT_5V segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LIGHT_5V'))\"",
      "acceptance_expect": "收工读数: LIGHT_5V 焊盘 ≥4 且含一颗 5V 源器件的输出焊盘 + segs ≥3 + DRC unconnected #2 (Track[LIGHT_5V] ‖ Pad1[D_ESD_LIGHT]) 消失",
      "evidence": "[实测] 板面 3 焊盘 + 1 段铜 + D_ESD_LIGHT Value 读数 + DRC unconnected #2 · [推算] 『补一颗真 5V 源』是死因归属结论, 具体型号未拍"
    },
    {
      "id": "B36_LED_G_ESCAPE",
      "delta": "Δ3",
      "origin": "ISS-431 §2-1 主表 Δ3 (★来源单 ISS-427 交卷页 §5 死因归属表第 5 条 + Q-5★)",
      "title": "LED_G 逃逸策略: J_SOM_P4 0.40mm 针距把 LED_G 掐到 0.2000mm 边缘净距 (零裕量) ⇒ 换层 / 换过孔 / 让 LED_B 改道; 连带 LED_G_D 铜段数 = 0",
      "carriers": {
        "refdes": [
          "J_SOM_P4",
          "R_LED_G",
          "D_LED_G",
          "R_LED_B",
          "D_LED_B"
        ],
        "nets": [
          "LED_G",
          "LED_B",
          "LED_G_D",
          "LED_B_D"
        ],
        "note": "J_SOM_P4.pad19 = LED_G (中心 x=31.2000) · J_SOM_P4.pad21 = LED_B (中心 x=30.8000) ⇒ 中心距 0.4000 / 边缘净距 0.2000 · R_LED_G.pad2 = LED_G_D · D_LED_G.pad1 = LED_G_D"
      },
      "source_iss": "ISS-427",
      "step": [
        "S6",
        "S8"
      ],
      "step_detail": "S6 = 落位 / 层分配 (换层 or 换过孔 or LED_B 改道 ⇒ 落位随 S6 那一次改板) · S8 = 布线归零 45→0 (LED_G 断点 #28 与 LED_G_D 断点 #37 都在这一步消)",
      "board_md5_changes": true,
      "board_md5_reason": "会变: 换层 / 换过孔位置 / 走线改道 ⇒ 铜与过孔全变 ⇒ 板文件重出 (LED_G_D 段长 93.492727 mm 随落位重算)",
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(p.GetNumber(), p.GetNetname(), round(p.GetBoundingBox().GetLeft()/1e6,4), round(p.GetBoundingBox().GetRight()/1e6,4)) for f in b.GetFootprints() if f.GetReference()=='J_SOM_P4' for p in f.Pads() if p.GetNumber() in ('19','21')]); print('LED_G segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LED_G')); print('LED_G_D segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LED_G_D'))\"",
      "criterion_expect": "现状: pad19 x[31.1000..31.3000] / pad21 x[30.7000..30.9000] ⇒ 中心距 0.4000 · 边缘净距 0.2000 (★= DRC 最小净距阈值 ⇒ 零裕量, 但 DRC violations=0★) · LED_G segs=13 · LED_G_D segs=0",
      "preconditions": [
        "① SOURCES 必须先加 ISS-427 (★同 Δ1★)",
        "② MARKERS 加 LED_G_D (★现在只有 D_LED_G ⇒ 覆盖度闸对这张网零敏感★)",
        "③ ★注意: 清单页里 LED_G/LED_B/LED_G_D/R_LED_G 有命中 (13/5/3/6 次) 但那些 item 讲的是【别的事】(B16 落位归一 / B30 只重出 BOM) ⇒ 【同位号 · 不同动作】★ ⇒ 落清单时必须用新 id, 不能算作已覆盖",
        "④ 逃逸三选一 (换层 / 换过孔 / LED_B 改道) 未拍 ⇒ 老板 + main",
        "⑤ D_LED_G 落位被 main 锁死『假设 B = 位置不动』⇒ 若推翻该假设, 93.492727 mm 段长要重算"
      ],
      "acceptance_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print('LED_G segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LED_G')); print('LED_G_D segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LED_G_D')); print([(p.GetNumber(), p.GetNetname()) for f in b.GetFootprints() if f.GetReference()=='J_SOM_P4' for p in f.Pads() if p.GetNumber() in ('19','21')])\"",
      "acceptance_expect": "收工读数: LED_G_D segs ≥ 1 (R_LED_G.2 与 D_LED_G.1 接通) · DRC unconnected #28 与 #37 消失 · LED_G/LED_B 边缘净距 > 0.2000mm (零裕量消除)",
      "evidence": "[实测] J_SOM_P4 pad19/21 bbox (中心距 0.4000 / 边缘净距 0.2000) + LED_G segs=13 / LED_G_D segs=0 + DRC violations=0 & unconnected #28/#37 · [推算] 『逃逸方式三选一』未拍"
    },
    {
      "id": "B37_TP_CSI_RELOC",
      "delta": "Δ4",
      "origin": "ISS-431 §2-1 主表 Δ4 (★来源单 ISS-430 交卷页 · 真相页 HW/PCB/BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT.md★)",
      "title": "TP_CSI_* 四只测试点落位挪出 SOM_AREA 承载区 (框外, 净空 ≥ CRIT 0.60mm) + 3 个已布铜网重布 (CSI_D0_D0_N 自身网 0 铜 ⇒ 零额外代价)",
      "carriers": {
        "refdes": [
          "TP_CSI_CK_P",
          "TP_CSI_CK_N",
          "TP_CSI_D0_P",
          "TP_CSI_D0_N"
        ],
        "nets": [
          "CSI_D0_CK_P",
          "CSI_D0_CK_N",
          "CSI_D0_D0_P",
          "CSI_D0_D0_N"
        ],
        "note": "四只现状 y=55.30 全在 SOM_AREA (x[8..76] y[6..56]) 内 · 根因 = 生成器 TP 落位候选表第 4 项 (+0.0,-3.2) + SOM_AREA 从来不在 _KO_BOX"
      },
      "source_iss": "ISS-430",
      "step": [
        "S6",
        "S8",
        "S9",
        "S10"
      ],
      "step_detail": "S6 = 落位 (改生成器 TP 落位候选表 / 改落位表) · S8 = 重布 CSI_D0_CK_P(229 段) / CSI_D0_CK_N(198 段) / CSI_D0_D0_P(165 段) · S9 = 换基线 · S10 = Gerber/钻孔/CPL/装配/3D/D356 全套重出",
      "board_md5_changes": true,
      "board_md5_reason": "会变: 4 个封装位置变 ⇒ 板文件重出 ⇒ Gerber/钻孔/CPL/装配/3D/D356 全套重出 (73+1=74 件投产包)",
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), round(f.GetPosition().x/1e6,2), round(f.GetPosition().y/1e6,2)) for f in b.GetFootprints() if f.GetReference().startswith('TP_CSI')])\" && python3 HW/check_som_area_overlap.py",
      "criterion_expect": "现状: TP_CSI_CK_P(39.50,55.30) / TP_CSI_CK_N(44.30,55.30) / TP_CSI_D0_P(58.70,55.30) / TP_CSI_D0_N(63.50,55.30) ⇒ 四只在框内 · check_som_area_overlap.py rc=1 (C4 真铜净空 0.360 < CRIT 0.60)",
      "preconditions": [
        "① SOURCES 必须先加 ISS-430 (★顺序硬依赖★)",
        "② MARKERS 加 TP_CSI_D0_N (★四只挑一只进标记集, 否则一只都抓不到★)",
        "③ 三修法 (① 改真源框 / ② 挪板 / ③ 记已知偏差) 未拍 ⇒ 老板 (★ISS-430 Q1 已登记, 本单不代拍★)",
        "④ 生成器 TP 落位候选表要改 (★state/gen_pcb_netlist_board.py · 只改生成器不改框的话挪不动★) ⇒ 生成器属真源, 改动归 main 排期",
        "⑤ 若决定先动 TP_CSI_D0_N (自身网 0 铜, 已在 45 断点里) 作首个验证 ⇒ 那是 main/老板裁 (★ISS-430 Q6★)"
      ],
      "acceptance_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), round(f.GetPosition().x/1e6,2), round(f.GetPosition().y/1e6,2)) for f in b.GetFootprints() if f.GetReference().startswith('TP_CSI')])\" && python3 HW/check_som_area_overlap.py",
      "acceptance_expect": "收工读数: 四只 TP_CSI_* 全部落在 SOM_AREA 框外 (或净空 ≥ 0.60mm) · check_som_area_overlap.py rc=0 (C4 转绿) · 三网铜段数按新落位重算",
      "evidence": "[实测] 四只 TP 绝对坐标 + 三网铜段数 (track-only 229/198/165, 含 via 233/200/169) + CSI_D0_D0_N 0 段 + check_som_area_overlap.py 现状 rc=1 (C4 0.360<0.60) · [推算] 74 件投产包级联数"
    },
    {
      "id": "B38_SOM_PIN1_SILK",
      "delta": "老账1 (ISS-412 GAP-1 / V-1-②)",
      "origin": "ISS-412 真相页 §2 表(a) + §4 表(c) GAP-1 (★来源单 ISS-354 追加段 V-1 段★)",
      "title": "4 个 SoM 座 (J_SOM_P1..P4) 加 pin-1 极性丝印/缺口标注 (F.SilkS) —— 母座无防呆, 装反 = 101 处 GND 接到带电信号 = 硬短",
      "carriers": {
        "refdes": [
          "J_SOM_P1",
          "J_SOM_P2",
          "J_SOM_P3",
          "J_SOM_P4"
        ],
        "nets": [],
        "note": "★丝印类动作【不带网名】⇒ 26 个位号标记法天然抓不到 ⇒ 本条是『位号标记法盲区』★ · 板面实测 4 个座 F.SilkS 图元数各 = 0"
      },
      "source_iss": "ISS-354",
      "step": [
        "S7"
      ],
      "step_detail": "S7 = 丝印标记类 (与 B17_DNP_43 同族) · ★物理上随 S6 布局那一次改板 ⇒ 板 md5 仍只变一次★",
      "board_md5_changes": true,
      "board_md5_reason": "会变: F.SilkS 上新增 4 组图元 ⇒ 板文件字节变 (★但与 S6 那一次是同一次板改, 不额外增加板 md5 变更次数★)",
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len([g for g in f.GraphicalItems() if g.GetLayer()==pcbnew.F_SilkS])) for f in b.GetFootprints() if f.GetReference().startswith('J_SOM_')])\"",
      "criterion_expect": "现状: J_SOM_P1/P2/P3/P4 的 F_SilkS 图元数各 = 0 · 收工: 4 个座各 ≥ 1 个 F.SilkS 图元",
      "preconditions": [
        "① SOURCES 必须先加 ISS-354 (★ISS-412 §7.1-P1 已提过同一个动作, 本单不重复落★)",
        "② ★MARKERS 加不了这一条★: MARKERS 是位号标记集, 丝印类动作不带位号 ⇒ 要覆盖它得另加『非位号类标记』通道, 或者靠本闸直查板面 (★本闸 T4 就是干这个的★)",
        "③ 丝印图形选哪一套 (极性三角 / 缺口 / 极性字符) 未拍 ⇒ 老板 + main",
        "④ 生成器 state/gen_pcb_netlist_board.py:447 逐字『位号/值文字放 F.Fab 并隐藏 ⇒ 丝印层只留人工加的装配标识』⇒ 极性标注要么人工加板面, 要么改生成器 (★改生成器 = 改真源 = main 地界★)",
        "⑤ 排归属 (V-1-①) 未定案 ⇒ 若定案结果是『本板两排反』则本条要跟着改 ⇒ 条件性 (★ISS-412 §7.3 问句① 已登记★)"
      ],
      "acceptance_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len([g for g in f.GraphicalItems() if g.GetLayer()==pcbnew.F_SilkS])) for f in b.GetFootprints() if f.GetReference().startswith('J_SOM_')])\"",
      "acceptance_expect": "收工读数: 4 个座各 ≥1 个 F.SilkS 图元 (且图形能区分 pin-1 那一排)",
      "evidence": "[实测] 4 个座 F.SilkS 图元数 = 0 (本 job pcbnew 现读) + PREFLIGHT.md L1063 逐字 · [官网] Hirose 原图 Note 4 'This connector is NOT polarized' · [推算] 装反 = 101 处硬短 (由 V-2 实测推出)"
    },
    {
      "id": "B39_LOADSW_UQFN4_LAND",
      "delta": "老账2 (ISS-412 GAP-2 / V-3c)",
      "origin": "ISS-412 真相页 §2 表(a) + §4 表(c) GAP-2 (★来源单 ISS-354 追加段 V-3c 段★)",
      "title": "两只【必装】负载开关 U_EN_SW / U_PWR_SW 的 land 还是通用模板 (4 pad 0.6x0.9mm 双排1.27mm · bbox 4.10x5.10mm) ⇒ 换 UQFN-4 (RAA) 真 land (4 脚单排 @0.4mm pitch · 0.85x0.75mm)",
      "carriers": {
        "refdes": [
          "U_EN_SW",
          "U_PWR_SW"
        ],
        "nets": [
          "BAT_SW",
          "PWR_ON",
          "SYS",
          "RAIL_DEMO_5V",
          "CARRIER_BOARD_EN",
          "RAIL_BOARD_5V",
          "GND"
        ],
        "note": "U_EN_SW pad1/2/3/4 = RAIL_DEMO_5V / CARRIER_BOARD_EN / RAIL_BOARD_5V / GND · U_PWR_SW pad1/2/3/4 = BAT_SW / PWR_ON / SYS / GND · 两只都是必装 (dnp=必装)"
      },
      "source_iss": "ISS-354",
      "step": [
        "S6"
      ],
      "step_detail": "S6 = land 换封装 (与 B10/B11/B12/B13 同族 land 动作) · 走线随同一次布局完 (S8)",
      "board_md5_changes": true,
      "board_md5_reason": "会变: 封装/land 几何换 ⇒ 板文件字节变 + 走线要重画",
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len(list(f.Pads())), round(pcbnew.ToMM(f.GetBoundingBox().GetWidth()),2), round(pcbnew.ToMM(f.GetBoundingBox().GetHeight()),2)) for f in b.GetFootprints() if f.GetReference() in ('U_EN_SW','U_PWR_SW')])\"",
      "criterion_expect": "现状: 两只都 pads=4 · bbox 4.10x5.10 · pad 0.60x0.90 (双排 1.27mm) · 收工: 两只都 pads=4 · bbox 0.85x0.75 (UQFN-4 RAA)",
      "preconditions": [
        "① SOURCES 必须先加 ISS-354",
        "② MARKERS 必须加 U_PWR_SW (★现在 26 个 MARKERS 里只有 U_EN_SW ⇒ 覆盖度闸块① 对这只必装件零敏感★) (★ISS-412 §7.1-P2 已提过同一个动作★)",
        "③ ★check_part_selection_matrix.py:62 把 U_PWR_SW/U_EN_SW 显式列进 OUT_OF_SCOPE ⇒ 换封装这件事那道闸看不见, 要不要动那道闸的 OUT_OF_SCOPE = main 地界★",
        "④ check_iss354_mfg_closure.py 的 REFS 只含 Q1/Q2/U_BATPROT/U_LDO_S28/U_SUPV (不含这两只) ⇒ 同上, main 地界",
        "⑤ 最终 OPN 确认 (TI TPS22991RAA / UQFN-4) ⇒ 官网可查, 但【型号是不是这一只】是老板拍"
      ],
      "acceptance_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len(list(f.Pads())), round(pcbnew.ToMM(f.GetBoundingBox().GetWidth()),2), round(pcbnew.ToMM(f.GetBoundingBox().GetHeight()),2), [(p.GetNumber(), p.GetNetname(), round(pcbnew.ToMM(p.GetSize().x),2), round(pcbnew.ToMM(p.GetSize().y),2)) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('U_EN_SW','U_PWR_SW')])\"",
      "acceptance_expect": "收工读数: 两只都 pads=4 + bbox 0.85x0.75 + 4 pad 单排 @0.4mm pitch + pad net 与上表逐字一致",
      "evidence": "[实测] 板面 2 只封装 pads=4 · pad 0.60x0.90 · bbox 4.10x5.10 (本 job pcbnew 现读) · [官网] TI TPS22991RAA = UQFN-4 (RAA) 0.85x0.75mm 单排 4 脚 @0.4mm pitch · [推算] 『实物落不进去 ⇒ 板子不完整 ⇒ 一票否决』"
    },
    {
      "id": "B40_FP_5REF_SWAP",
      "delta": "老账3 (ISS-412 GAP-3 / V-3-①)",
      "origin": "ISS-412 真相页 §2 表(a) + §4 表(c) GAP-3 (★来源单 ISS-354 追加段 V-3 段★)",
      "title": "5 个 ref 换最终 OPN 的真封装: Q1/Q2 → VSON-8 3.3x3.3 · U_BATPROT → WSON-6 1.5x1.5 (DSE) · U_LDO_S28 → X2SON/DQN 1.0x1.0 · U_SUPV → SOT-23-6 (DBV)",
      "carriers": {
        "refdes": [
          "Q1",
          "Q2",
          "U_BATPROT",
          "U_LDO_S28",
          "U_SUPV"
        ],
        "nets": [
          "BAT_GATE",
          "BAT_CELL_P",
          "BAT_PROT_CELL",
          "BAT_PROT_CELL2",
          "BAT_DOUT",
          "BAT_COUT",
          "BAT_CELL_N",
          "BAT_SW",
          "RESET_N",
          "SUPV_CT",
          "SUPV_SENSE",
          "VDD_1V8_IO",
          "SENSOR_AVDD",
          "SYS_PCB"
        ],
        "note": "★Q1/Q2 的 BAT_GATE 共网拆解由 B42_Q1Q2_PADNET 承载, 本条只管封装几何★ · U_LDO_S28 的 TPS7A20 同族几何由 B41 承载"
      },
      "source_iss": "ISS-354",
      "step": [
        "S6"
      ],
      "step_detail": "S6 = 换封装 + 落位 + 走线 (与 B10/B11/B12/B13 同族) · 脚表/网表同步落表在 S2",
      "board_md5_changes": true,
      "board_md5_reason": "会变: 5 个封装的 land 几何换 ⇒ 板文件字节变 + 走线重画",
      "criterion_cmd": "python3 HW/check_iss354_mfg_closure.py && bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), f.GetFPIDAsString(), len(list(f.Pads()))) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2','U_BATPROT','U_LDO_S28','U_SUPV')])\"",
      "criterion_expect": "现状: check_iss354_mfg_closure.py rc=0 (★它只查『改项清单在不在文档里』, 不查板面换没换封装 ⇒ 闸绿但活没干★) · 板面 Q1/Q2 各 5 pad / U_BATPROT 6 pad / U_LDO_S28 4 pad / U_SUPV 4 pad · 收工: 5 个 ref 的 pad 数与封装几何对上最终 OPN",
      "preconditions": [
        "① SOURCES 必须先加 ISS-354",
        "② MARKERS 加 Q1 / Q2 / U_BATPROT (★U_LDO_S28 与 U_SUPV 已在 MARKERS 里, 但命中的都是别的动作: B03 补 pad3 / B04 DNP ⇒ 【同位号 · 不同动作】★)",
        "③ 最终 OPN 与封装映射表 (iss354 闸 C2 里有 [0数据] 名单) ⇒ 老板拍 + 落表",
        "④ 符号脚数要跟到 (Q1/Q2 补 8 脚见 B42) ⇒ 落表那一趟",
        "⑤ check_iss354_mfg_closure.py 的 REFS 覆盖这 5 个, 但它【不判板面封装几何对不对】⇒ 收工验收必须加本条的 pcbnew 读数, 不能只看它 rc=0"
      ],
      "acceptance_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), f.GetFPIDAsString(), len(list(f.Pads()))) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2','U_BATPROT','U_LDO_S28','U_SUPV')])\"",
      "acceptance_expect": "收工读数: 5 个 ref 的封装 ID / pad 数 / 几何 与最终 OPN 的真封装逐条对上 (Q1/Q2 各 8 脚 + 中心 EP; U_BATPROT 6; U_LDO_S28 X2SON 1.0x1.0; U_SUPV SOT-23-6)",
      "evidence": "[实测] 板面 5 ref 的 pad 数 / pad→net (本 job pcbnew 现读) + check_iss354_mfg_closure.py 现状 rc=0 · [官网] 各 OPN 的真封装 (TI Datasheet) · [0数据] 部分 OPN 的 [0数据] 名单项"
    },
    {
      "id": "B41_FP_TPS7A20_FAMILY",
      "delta": "老账4 (ISS-412 GAP-4 / V-3-②)",
      "origin": "ISS-412 真相页 §2 表(a) + §4 表(c) GAP-4 (★来源单 ISS-354 追加段 V-3-② 逐字★)",
      "title": "同族 6 只 TPS7A20 LDO (U_LDO_IO18/U_LDO_L18/U_LDO_S12/U_LDO_IO33/U_LDO_S18B/U_LDO_L33) 的封装几何一并改正 —— 只改 5 个 ref 会留下 100+ 个占位封装 ⇒ 板 md5 变第二次",
      "carriers": {
        "refdes": [
          "U_LDO_IO18",
          "U_LDO_L18",
          "U_LDO_S12",
          "U_LDO_IO33",
          "U_LDO_S18B",
          "U_LDO_L33"
        ],
        "nets": [],
        "note": "★板面 U_LDO_* 共 7 只 (含 U_LDO_S28) —— 7 只现在全是同款占位封装 (本 job pcbnew 现读)★ · U_LDO_S28 那只在 B40 承载, 本条承载其余 6 只"
      },
      "source_iss": "ISS-354",
      "step": [
        "S6"
      ],
      "step_detail": "S6 = 同 B40 那一次布局里一并改正 (★不许拆成两趟 ⇒ 拆开就是板 md5 变第二次★)",
      "board_md5_changes": true,
      "board_md5_reason": "会变: 6 个封装的 land 几何换 ⇒ 板文件字节变 + 走线重画",
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), f.GetFPIDAsString(), len(list(f.Pads()))) for f in b.GetFootprints() if f.GetReference().startswith('U_LDO_')])\"",
      "criterion_expect": "现状: 7 只 U_LDO_* 的 FPID 全为空 (占位封装) · pads 数 = U_LDO_S28:4 / 其余 6 只:5 · 收工: 6 只本条承载的 LDO 封装几何与 TPS7A20 真封装对上 (X2SON/DQN 1.0x1.0)",
      "preconditions": [
        "① SOURCES 必须先加 ISS-354",
        "② ★MARKERS 里的 TPS7A20 命中的是 B06 (Value 属性陈旧) ⇒ 【同位号 · 不同动作】★ ⇒ 覆盖度闸对它零敏感",
        "③ ★必须与 B40 同趟做★: V-3-② 逐字『只改 5 个 ref 会留下 100+ 个占位封装 ⇒ 板 md5 变第二次』",
        "④ 最终 OPN 的封装映射 (TPS7A20 系列有多种封装) ⇒ 老板拍"
      ],
      "acceptance_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetFPIDAsString(), len(list(f.Pads()))) for f in b.GetFootprints() if f.GetReference().startswith('U_LDO_')])\"",
      "acceptance_expect": "收工读数: 6 只 U_LDO_* (IO18/L18/S12/IO33/S18B/L33) 的 FPID 非空且与真封装一致 + 7 只 U_LDO_* 里零占位封装残留",
      "evidence": "[实测] 板面 7 只 U_LDO_* 全部同款占位封装 (本 job pcbnew 现读) · [官网] TPS7A20 系列真封装 (TI Datasheet) · [0数据] 6 只 LDO 的具体 OPN 归属"
    },
    {
      "id": "B42_Q1Q2_PADNET",
      "delta": "老账5 (ISS-412 GAP-5 / V-3b)",
      "origin": "ISS-412 真相页 §2 表(a) + §4 表(c) GAP-5 (★来源单 ISS-354 追加段 V-3b 段★)",
      "title": "Q1/Q2 板面 pad→net 按真实脚号重排 (pad2=G/pad3=S/pad4=G/pad5-8=D) + 拆 BAT_GATE 共网 + 符号补 8 脚",
      "carriers": {
        "refdes": [
          "Q1",
          "Q2"
        ],
        "nets": [
          "BAT_GATE",
          "BAT_CELL_P",
          "BAT_PROT_CELL",
          "BAT_PROT_CELL2",
          "BAT_DOUT",
          "BAT_COUT",
          "GND"
        ],
        "note": "★现状 Q1 pad→net = 2:BAT_GATE / 3:BAT_CELL_P / 4:BAT_PROT_CELL / 5:BAT_DOUT / 6:GND (5 pad) · Q2 = 2:BAT_GATE / 3:BAT_PROT_CELL / 4:BAT_PROT_CELL2 / 5:BAT_COUT / 6:GND (5 pad)★ ⇒ 两颗共挂 BAT_GATE"
      },
      "source_iss": "ISS-354",
      "step": [
        "S2",
        "S6",
        "S8"
      ],
      "step_detail": "S2 = 符号补 8 脚 (⇒ 网表 + 脚表落表) · S6 = 板面 pad→net 重排 / land 重画 · S8 = 走线随同一次布局完",
      "board_md5_changes": true,
      "board_md5_reason": "会变: 焊盘挂网改 ⇒ 铜要重画 ⇒ 板文件字节变; 拆共网后连接关系变",
      "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2')])\" && grep -c 'BAT_GATE' HW/netlist_v1.csv",
      "criterion_expect": "现状: Q1/Q2 各 5 pad 且 pad2 都挂 BAT_GATE (共网) · grep -c 'BAT_GATE' HW/netlist_v1.csv ≥ 1 · 收工: 两只各 8 pad + 无任何焊盘挂 BAT_GATE + pad 号与真实脚号对齐",
      "preconditions": [
        "① SOURCES 必须先加 ISS-354",
        "② MARKERS 加 Q1 / Q2 (★现在 26 个 MARKERS 里没有 ⇒ 覆盖度闸对这两只零敏感★)",
        "③ ★§2 逐条表全文 BAT_GATE/CSD16406Q3/BQ2970 命中数 = 0 ⇒ 落清单时必须是新 id★",
        "④ 符号补 8 脚 ⇒ 脚表 + 网表两张真源表落表 (★三张真源表本单零落表★)",
        "⑤ Q1/Q2 最终 OPN (CSD16406Q3 / BQ2970) ⇒ 老板拍"
      ],
      "acceptance_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2')])\" && python3 HW/check_netlist_selfconsistency.py --expect-resolved",
      "acceptance_expect": "收工读数: 两只各 8 pad (pad2=G/pad3=S/pad4=G/pad5-8=D) + 零焊盘挂 BAT_GATE + netlist_selfconsistency --expect-resolved rc=0 (★该闸现状 rc=1, 是 21 条未落表缺陷的合口径, 落表那一趟做完才可能转绿★)",
      "evidence": "[实测] 板面 Q1/Q2 的 pad→net 逐条 (本 job pcbnew 现读) · [官网] CSD16406Q3 / BQ2970 真脚序 (TI Datasheet) · [推算] 栅/漏/源错位是 V-3b 的死因归属"
    }
  ],
  "baselines": {
    "board_md5": "611b869e13518c3c023fb178f91a0075",
    "board_size": 4940213,
    "board_mtime": "2026-11-06 07:07:17.362193413",
    "netlist_md5": "6aee500e60ba0732f83a9cf557ba90ab",
    "pins_md5": "9174309df1ec9411ac8e8d9e80ee386a",
    "bom_md5": "5b9993992405904a60ac96a020b375d8",
    "preflight_items": 33,
    "markers_count": 26,
    "sources_count": 11,
    "wp02_3_subitems": 7,
    "drc_violations": 0,
    "drc_unconnected": 45
  }
}
```

---

## ★§9 · 复现命令 (★本单全部读数都能自己跑出来★)★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ① 本页的机器块 + 新闸自测
python3 HW/check_onepass_boardside_action_spec.py --selftest ; echo "rc=$?"
python3 HW/check_onepass_boardside_action_spec.py > logs/iss435/gate_bare.txt 2>&1 ; echo "rc=$?" ; tail -40 logs/iss435/gate_bare.txt

# ② 板侧项全集的两处定义
grep -o -E '"(B[0-9]{2}_[A-Z0-9_]+)"' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | sort -u | wc -l
grep -n '§0.2' HW/PCB/BOARD_ONEPASS_WORKPACKET.md | head -3

# ③ 覆盖度闸的三组常量
sed -n '87,100p' HW/check_onepass_preflight_coverage.py

# ④ 板面读数交叉核对
bash state/pcbnew_py.sh tmp/iss435/probe_base.py
bash state/pcbnew_py.sh tmp/iss435/probe_seg_types.py

# ⑤ DRC 现状 (沙盒副本)
cp HW/PCB/demo_mainboard.kicad_pcb tmp/iss435/drc/board.kicad_pcb
bash state/kicad.sh pcb drc --severity-all --format json -o tmp/iss435/drc/drc.json tmp/iss435/drc/board.kicad_pcb

# ⑥ 板三证 + 三张真源表 (必须逐字未变)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv

# ⑦ 门禁
python3 state/merge.py ; echo "merge rc=$?"
python3 state/gate_check.py ; echo "gate rc=$?"
```
