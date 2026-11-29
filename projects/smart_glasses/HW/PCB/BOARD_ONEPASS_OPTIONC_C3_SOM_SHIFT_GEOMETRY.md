# BOARD_ONEPASS · 方案 C3 (SoM 下移 Δy) 板面几何 / 布线可行域 · 真相页

> ★**单号**: ISS-425 · ★**派活**: 项目总工 (main / moli) · ★**owner**: 硬件总工 (hw-lead) · ★**时刻**: 2026-11-30 00:2x (Asia/Shanghai)
> ★**性质**: ★**纯查证 + 纯分析 · 零写板 · 零落表 · 零改既有闸 · 零挂链 · 零外发 · 不代拍** ★
> ★**上游**: `HW/PCB/LAYOUT_FIX_SPEC.md` §3 方案 C (ISS-265) · `state/fragments/pm.yaml` `boss_optionC_board_shape_layer_decision_20261129` (due 2026-11-30) · ISS-423 (mech-lead, C1 结构侧零窗口) · ISS-420 (hw-lead, 官方锚点臂)
> ★**本页机器闸**: `HW/check_optionc_c3_som_shift_geometry.py` (★**新建 · 零挂链** ★)

---

## §0 · 一句话结论 (★先看这个★)

> ★**C3 (SoM 承载区整体下移 Δy) 在【板面几何 / 布线可行域】这一侧【不成立】—— 6 个候选档 (Δy = 0 / 2 / 4 / 6 / 8 / 10 mm) × 2 条板框轴 (甲 B160x100 / 乙 F30A) = 12 个格子, 【没有一个格子成立】; 第一个断的判据是【G3 顶部通道净空 (板面现读基线只有 1.560mm, 而 10 条 SRC 腿的扇出口袋只有 2.380mm 且不随 Δy 变)】+【G5 lane 交叉数恒为 8】; 且从 Δy = 2mm 起就撞上既有器件 (Δy=6 档 21 个焊盘真铜重叠, 其中 21 脚全落在 `CONN_LIGHT` 上) ⇒ 【C3 的「板顶条带 3.56 → ~9mm」这个卖点本身站不住: 3.56 是【官方板一条已布通 SRC 腿的铜迹占带】, 不是【几何净空】, 而且 3.56 + 6 = 9.56 ≠ 9】。**

★**关键那个数**: ★**几何净空基线 = 1.560mm** (板面现读: `R_SEL_*` 主排 9 个器件焊盘下沿 y = 6.050 → `J_SOM_P3` 上排焊盘上沿 y = 7.610) ★— ★**这才是 C3 该去「加宽」的那个通道, 而它离 10 条 SRC 腿要的 3.50mm (既有闸 `channel_width_mm`) 还差 1.940mm; 规格页那个 3.56mm 是 `DSI_D0_CK_N_SRC` 一条腿自己的铜迹包络 (y 5.600..9.160), 跟「两条障碍之间的净空」是两个量** ★

★**C1 / C2 / C4 的位置 (★本单不代拍, 只给坐标★)**:

| 选项 | 状态 | 出处 | 本单的关系 |
|---|---|---|---|
| ★**C1** 板加宽 | ★**结构侧已判死** (甲族零窗口 / 乙族唯一 `B_70x30` 一档但装载侧 12 档全红) | ISS-423 `HANDOFF/2026-11-29_mech-lead_ISS423_方案C1加宽结构侧可行域.md` | 本单证实: C1 的口径 (右侧走廊) 覆盖不到这 23 条腿的瓶颈 (见 §5) |
| ★**C2** 层数 4→6 | ★**前提已错**: 板面实测 = **8 铜层** (`F.Cu` + `In1..In6.Cu` + `B.Cu`), 不是 4 层 | `HW/PCB/STACKUP.md:6` + 本单现读板文件 `layers` 段 | 本单 §1 登记轴的层数按板面实测 8 层 |
| ★**C3** SoM 下移 | ★**本单判: 板面几何侧不成立** (12 格全红) | ★**本页 §2** | ★**唯一与「23 条高速腿跨 SoM 主体」这个瓶颈正面对上的杠杆, 但它加宽的不是瓶颈** ★ |
| ★**C4** 不归零, 45 条分级放行 | ★**待老板拍** (要带遗留清单投板 + Gerber 评审页显式登记) | `LAYOUT_FIX_SPEC.md` §3 C4 行 | 本单 §4 给的是 C4 分级时「高速腿」这一档的机器底数 (23 条, 其中 9 条端点在 SoM 座上) |

---

## §1 · 候选集定义 (★每个数从哪来★)

### §1.1 Δy 档 (★下位轴★)

| 项 | 值 | 出处 |
|---|---|---|
| ★**Δy 档集合** ★ | **0 / 2 / 4 / 6 / 8 / 10 mm** | ★**main 2026-11-30 00:2x 裁决 Q1** (★"派生档, 不改权威表"★) · 本页 §1.1 登记 = 新闸 `EXPECTED_DY` |
| ★**Δy = 0** ★ | 基线 (= 现状, 不动 SoM) | 对照档 |
| ★**Δy = 6** ★ | ★**规格页 §方案C C3 行的原文档值** (`y 6 → 12` ⇒ Δy = 6) | `HW/PCB/LAYOUT_FIX_SPEC.md:210` |
| ★**Δy = 2 / 4 / 8 / 10** ★ | 派生档 (给窗口边界, 不改权威表) | main Q1 |
| ★**Δy 的物理含义** ★ | ★**SoM 承载区 (`SOM_AREA`) 与 4 个 SoM 座 (`J_SOM_P1..P4`) 整体沿 +y 平移 Δy, x 一律不动** | 本单几何模型 (★`state/gen_pcb_netlist_board.py:97` `SOM_AREA = (8.0, 6.0, 68.0, 50.0)` ★) |

### §1.2 板框轴 (★上位轴★)

| 轴 id | 板 | 尺寸 | 层数 | 板厚 | 出处 |
|---|---|---|---|---|---|
| ★**`A_B160x100`** ★ | 甲 = 台架板 (现役 `demo_mainboard`) | 160.00 × 100.00 (Edge.Cuts 线宽 0.10 ⇒ 笔画外缘 160.10 × 100.10) | ★**8 铜层 (板面实测)** | 1.60 | `HW/PCB/BOARD_FRAME_CALIBER.md` §6 `cal:FRAMES` (★只读★) · 8 层由板文件 `layers` 段现读 |
| ★**`B_F30A`** ★ | 乙 = 产品内板 (60×30 套A) | 60.00 × 30.00 | 6 | 1.00 | 同上 `cal:FRAMES` · ★**盘上没有这块板** ⇒ 乙轴只判【承载区外溢/占位】这类与板内容无关的判据 ★ |

### §1.3 阈值 (★全部从既有真相页现读, 本单一个字都不重抄★)

| 阈值 | 值 | 出处 (★只读复用★) |
|---|---|---|
| `channel_width_mm` | **3.50** | `HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md` 机器块 `dsi_lane.channel_width_mm` (源: `LAYOUT_FIX_SPEC.md:110`) |
| `long_leg_min_x` | **73.45** | 同上 `dsi_lane.long_leg_min_x` (源: 官方板长腿铜 x 下限现读) |
| lane 交叉目标 | **0** | `HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_REHEARSAL.md` 机器块 `lane.measured_crossings.official_anchor_plan_a` |
| lane 交叉判据读法 | `lane_context()` | ★**只读调用** `HW/check_s8_official_anchor_rehearsal.py:129` (★不改它一个字★) |
| 几何冲突判据读法 | `judge_recipe()` (J1/J2/J4 口径) | ★**只读调用** `HW/check_s8_arm_geometry_prescreen.py:549` (★不改它一个字★) |
| `SOM_AREA` | **(8.0, 6.0, 68.0, 50.0)** | ★**AST 现读** `state/gen_pcb_netlist_board.py:97` (★只读★) |

---

## §2 · 逐档机器判决表 (★每档每条都出数★)

★**口径**: ★**"成立" = 该档该轴的全部阻塞型判据同时为绿** ★ · 阻塞型判据 = G1 / G2 / G2b / G3 / G5 / G6 / G9 (轴专属) · 登记型 = G4 / G7 / G8 (★出数但不阻塞, 与既有闸 J4「登记不阻塞」同口径★)

### §2.1 轴甲 (`A_B160x100` · 台架板)

| Δy | G1 板框容纳 | G2 真铜重叠 | G2b 庭院重叠 | G3 顶部通道净空 | G5 lane 交叉 | G6 CSI 逃逸窗 | G9 扇出口袋 | 成立? | 断点 |
|---:|---|---|---|---|---|---|---|---|---|
| **0** | GREEN X0.00/Y0.00 | GREEN 0 处 | GREEN 0 对 | ★**RED 1.560mm** (需 3.50) | ★**RED 8** | GREEN 7.64mm | ★**RED 2.380mm** | **NO** | **G3 顶部通道净空** |
| **2** | GREEN X0.00/Y0.00 | GREEN 0 处 | ★**RED 2 对** | GREEN 3.560mm | ★**RED 8** | GREEN 5.64mm | ★**RED 2.380mm** | **NO** | **G2b 庭院重叠** |
| **4** | GREEN X0.00/Y0.00 | ★**RED 27 处 / 9 对器件** | ★**RED 9 对** | GREEN 5.560mm | ★**RED 8** | GREEN 3.64mm | ★**RED 2.380mm** | **NO** | **G2 真铜重叠** |
| **6** ★规格页原档★ | GREEN X0.00/Y0.00 | ★**RED 21 处 / 1 对器件** | ★**RED 8 对** | GREEN 7.560mm | ★**RED 8** | GREEN 1.64mm | ★**RED 2.380mm** | **NO** | **G2 真铜重叠** |
| **8** | GREEN X0.00/Y0.00 | ★**RED 53 处 / 15 对器件** | ★**RED 17 对** | GREEN 9.560mm | ★**RED 8** | ★**RED −0.36mm** | ★**RED 2.380mm** | **NO** | **G2 真铜重叠** |
| **10** | GREEN X0.00/Y0.00 | ★**RED 21 处 / 1 对器件** | ★**RED 10 对** | GREEN 11.560mm | ★**RED 8** | ★**RED −2.36mm** | ★**RED 2.380mm** | **NO** | **G2 真铜重叠** |

★**登记型 (出数, 不阻塞)**:

| Δy | G4 铜占带 (规格页口径) | G7 板底带侵占 (y56..80) | G8 板底带剩余高 | SoM 4 座焊盘包络 |
|---:|---|---|---|---|
| 0 | 3.560mm | 0.00mm | 25.61mm | x 15.10..68.90 / y 7.61..54.39 |
| 2 | 5.560mm | 0.39mm | 23.61mm | x 15.10..68.90 / y 9.61..56.39 |
| 4 | 7.560mm | 2.39mm | 21.61mm | x 15.10..68.90 / y 11.61..58.39 |
| 6 | 9.560mm | 4.39mm | 19.61mm | x 15.10..68.90 / y 13.61..60.39 |
| 8 | 11.560mm | 6.39mm | 17.61mm | x 15.10..68.90 / y 15.61..62.39 |
| 10 | 13.560mm | 8.39mm | 15.61mm | x 15.10..68.90 / y 17.61..64.39 |

★**轴甲逐档撞的器件 (真铜, 逐焊盘算)**:

| Δy | 撞的器件对 (真铜重叠脚数) |
|---:|---|
| 0 | (无) |
| 2 | (无真铜; 庭院压 `J_SOM_P2` × `TP_CSI_D0_P` / `TP_CSI_D0_N` 各 1.960mm²) |
| 4 | `J_SOM_P2`×`C_AC_CSI_D0_D0_N` 4脚 · `×C_AC_CSI_D0_D0_P` 4脚 · `×C_AC_CSI_D0_D1_N` 4脚 · `×C_AC_CSI_D0_D1_P` 3脚 · `×R_LED_B` 2脚 · `×TP_CSI_D0_N` 1脚 · `×TP_CSI_D0_P` 1脚 · `J_SOM_P4`×`C_AC_CSI_D0_D2_N` 4脚 · `×C_AC_CSI_D0_D2_P` 4脚 ⇒ **27 处** |
| 6 | `J_SOM_P4` × `CONN_LIGHT` ★**21 脚 (2.2400mm²)**★ ⇒ **21 处** |
| 8 | 15 对器件 / **53 处** (含 `J_SOM_P4`×`CONN_LIGHT` 13.3900mm²) |
| 10 | `J_SOM_P4`×`CONN_LIGHT` ★**21 脚 (0.6080mm²)**★ ⇒ 21 处 |

> ★**Δy = 6 (规格页原档) 的致命处**: ★**`J_SOM_P4` (下排左座) 直接落到 `CONN_LIGHT` 上 —— 21 个焊盘真铜重叠** ★
> ★**而 `CONN_LIGHT` 正是 7 条高速长腿 (`DSI_D0_CK_N/P` / `DSI_D0_D0_N` / `DSI_D0_D0_P` / `DSI_D0_D1_N` / `DSI_D0_D2_N`) 的终点连接器** ⇒ ★**C3 亲手把要救的那些腿的落脚点埋掉** ★

### §2.2 轴乙 (`B_F30A` · 产品内板 60×30)

| Δy | G10 乙轴承载区外溢 (J_SOM 4 座焊盘并集 53.80×46.78 vs 60×30) | 成立? | 断点 |
|---:|---|---|---|
| 0 | ★**RED X8.90 / Y24.39** ★(基线已红, 与 ISS-423 逐字同源) | **NO** | **G10 乙轴承载区外溢** |
| 2 | ★**RED X8.90 / Y26.39** | **NO** | **G10 乙轴承载区外溢** |
| 4 | ★**RED X8.90 / Y28.39** | **NO** | **G10 乙轴承载区外溢** |
| 6 | ★**RED X8.90 / Y30.39** | **NO** | **G10 乙轴承载区外溢** |
| 8 | ★**RED X8.90 / Y32.39** | **NO** | **G10 乙轴承载区外溢** |
| 10 | ★**RED X8.90 / Y34.39** | **NO** | **G10 乙轴承载区外溢** |

> ★**乙轴每加 1mm Δy, Y 外溢就再加 1mm** (因为 SoM 承载区 46.78mm 高已经超过 30mm 板高 16.78mm, 下移只是把它往板外推得更远) ⇒ ★**乙轴上 C3 方向本身就是错的方向** ★

### §2.3 两轴汇总

| 轴 | 6 档里成立的档位 | 结论 |
|---|---|---|
| ★**甲 `A_B160x100`** ★ | ★**【无】** ★ | ★**C3 在板面几何侧不成立** ★ |
| ★**乙 `B_F30A`** ★ | ★**【无】** ★ | ★**C3 在乙轴更不成立 (方向相反)** ★ |

---

## §3 · 400 脚映射影响表 (★Q6 的机器数★)

★**总数**: ★**4 座 × 100 焊盘 = 400 脚** (板面现读: `J_SOM_P1` 100 / `J_SOM_P2` 100 / `J_SOM_P3` 100 / `J_SOM_P4` 100) ⇒ ★**有网名的只有 52 脚** (P1 10 / P2 9 / P3 19 / P4 14), ★**348 脚无网名 (电源/NC/保留)** ★

★**位移量口径**: ★**4 座整体沿 +y 平移 Δy ⇒ 每一脚的相对板边位移 = Δy mm (x 位移恒 0) ⇒ 【400 脚全部动, 无一例外】; 但【落到新禁布区 (真铜重叠) 的脚】只占少数** ★

| Δy | 座 | 脚数 | 位移量 (Δy, mm) | 焊盘下沿 y | 距板底余量 | **新撞铜脚数** |
|---:|---|---:|---:|---:|---:|---:|
| 0 | P1/P2/P3/P4 | 100 each | 0.00 | P1/P3 11.39 · P2/P4 54.39 | 88.61 / 45.61 | **0 / 0 / 0 / 0** |
| 2 | P1/P2/P3/P4 | 100 each | 2.00 | P1/P3 13.39 · P2/P4 56.39 | 86.61 / 43.61 | **0 / 0 / 0 / 0** |
| 4 | P1/P2/P3/P4 | 100 each | 4.00 | P1/P3 15.39 · P2/P4 58.39 | 84.61 / 41.61 | **0 / 19 / 0 / 8** |
| 6 | P1/P2/P3/P4 | 100 each | 6.00 | P1/P3 17.39 · P2/P4 60.39 | 82.61 / 39.61 | **0 / 0 / 0 / 21** |
| 8 | P1/P2/P3/P4 | 100 each | 8.00 | P1/P3 19.39 · P2/P4 62.39 | 80.61 / 37.61 | **0 / 31 / 0 / 22** |
| 10 | P1/P2/P3/P4 | 100 each | 10.00 | P1/P3 21.39 · P2/P4 64.39 | 78.61 / 35.61 | **0 / 0 / 0 / 21** |

★**「400 脚映射会动多少」的机器答案** ★:

| 问 | 答 |
|---|---|
| ★**多少脚会动** ★ | ★**400 / 400 脚 (100%)** —— ★**只要 SoM 动, 4 座全部 400 个焊盘的绝对坐标全变 (Δy mm), x 一律不变** ★ |
| ★**多少脚落进新禁布区** ★ | ★**Δy=0: 0 · Δy=2: 0 · Δy=4: 27 · Δy=6: 21 · Δy=8: 53 · Δy=10: 21 脚** ★(逐焊盘真铜重叠, 口径同 §2.1) |
| ★**哪些脚** ★ | ★**全部集中在下排两座 (`J_SOM_P2` / `J_SOM_P4`, 原始 y = 50.96 / 54.04)**: ★**上排两座 (`J_SOM_P1` / `J_SOM_P3`, 原始 y = 7.96 / 11.04) 在 6 档里【永远 0 脚新撞】** —— ★**因为它们下移后是往空区走, 而下排两座是往 `C_AC_CSI_*` 排 (y 58.15..59.05) 与 `CONN_LIGHT` (y 59.50..60.80) 里钻** ★ |
| ★**映射本身会不会变** ★ | ★**不会** —— ★**网名 ↔ 脚号的对应关系由 `HW/netlist_v1_pins.csv` 定, 本单【零落表】⇒ 一行没改; 变的是【同一张网到同一条腿的几何关系】** ★ |
| ★**高速腿里有多少条要重算** ★ | ★**9 / 23 条**的端点在 SoM 座上 (见 §4) ⇒ ★**这 9 条的长度 / 逃逸方向必变** ★ |

---

## §4 · 23 条高速腿的走廊账 (★逐条★)

★**清单来源**: ★**`state/official_18092_unc.drc.json`** 的 45 条 `unconnected_items` 里, 网名前缀 `DSI_` / `CSI_` 的 ★**23 条** ★(★口径: 一条未连接 = 一对端点; 22 个网名, `CSI_D0_D0_N` 占 2 条★ —— 与 `HW/PCB/BOARD_ONEPASS_S8_ROUTING_WORKPACKET.md` §2-1 的机器数逐字同源★)

★**端点归属判定**: ★**按坐标落在哪个器件的焊盘盒内判定 (容差 0.02mm)**, `走线端` (无焊盘归属) 记 `-` ★

| # | 网名 | 起点 (ref@x,y) | 终点 (ref@x,y) | 座端 | SRC? | 跨 SoM 承载区 | 跨 SoM 4 座实体 | 基线长度 mm | Δy=6 长度 mm |
|---:|---|---|---|---|---|---|---|---:|---:|
| 1 | `CSI_D0_D1_P` | `C_AC_CSI_D0_D1_P`@(50.7,58.6) | `CONN_CAM`@(84.4,51.4) | - | - | ★YES | - | 34.46 | 34.46 |
| 2 | `CSI_D0_D0_N` | `TP_CSI_D0_N`@(63.7,55.2) | `C_AC_CSI_D0_D0_N`@(65.1,58.6) | - | - | ★YES | - | 3.68 | 3.68 |
| 3 | `CSI_D0_D0_N` | `C_AC_CSI_D0_D0_N`@(65.1,58.6) | `CONN_CAM`@(85.4,51.4) | - | - | ★YES | - | 21.54 | 21.54 |
| 4 | `CSI_D0_D3_N` | `C_AC_CSI_D0_D3_N`@(12.3,58.6) | `CONN_CAM`@(79.4,51.4) | - | - | ★YES | ★YES | 67.49 | 67.49 |
| 5 | `CSI_D0_D2_N` | `C_AC_CSI_D0_D2_N`@(21.9,58.6) | `CONN_CAM`@(80.9,51.4) | - | - | ★YES | ★YES | 59.44 | 59.44 |
| 6 | `CSI_D0_D2_P` | `C_AC_CSI_D0_D2_N`@(17.1,58.6) | `CONN_CAM`@(81.4,51.4) | - | - | ★YES | ★YES | 64.70 | 64.70 |
| 7 | `CSI_D0_D1_N` | `C_AC_CSI_D0_D1_N`@(55.5,58.6) | `CONN_CAM`@(83.9,51.4) | - | - | ★YES | - | 29.30 | 29.30 |
| 8 | `DSI_D0_D1_P_SRC` | **`J_SOM_P3`**@(22.0,8.0) | `R_SEL_D1_P`@(93.3,5.6) | ★**A** | ★YES | ★YES | ★YES | 71.34 | 71.79 |
| 9 | `DSI_D0_D1_P` | `走线端`@(96.2,57.0) | `CONN_LIGHT`@(34.2,60.1) | - | - | - | - | 62.03 | 62.03 |
| 10 | `DSI_D0_D0_P_SRC` | **`J_SOM_P3`**@(23.2,8.0) | `R_SEL_D0_P`@(83.7,5.6) | ★**A** | ★YES | ★YES | ★YES | 60.55 | 61.08 |
| 11 | `DSI_D0_D0_P` | `CONN_LIGHT`@(31.2,60.1) | `走线端`@(81.7,42.5) | - | - | ★YES | ★YES | 53.46 | 53.46 |
| 12 | `CSI_D0_D3_N_SRC` | `C_AC_CSI_D0_D3_N`@(10.7,58.6) | **`J_SOM_P4`**@(17.2,51.0) | ★**C** | ★YES | ★YES | ★YES | 10.03 | 6.70 |
| 13 | `DSI_D0_D1_N` | `走线端`@(92.2,60.2) | `CONN_LIGHT`@(34.8,60.1) | - | - | - | - | 57.45 | 57.45 |
| 14 | `DSI_D0_CK_N` | `CONN_LIGHT`@(33.2,60.1) | `走线端`@(73.5,49.0) | - | - | ★YES | ★YES | 41.73 | 41.73 |
| 15 | `DSI_D0_CK_P` | `走线端`@(82.5,57.0) | `CONN_LIGHT`@(32.8,60.1) | - | - | - | - | 49.80 | 49.80 |
| 16 | `DSI_D0_D0_N` | `TP_DSI_D0_N`@(75.9,5.4) | `CONN_LIGHT`@(31.8,60.1) | - | - | ★YES | - | 70.33 | 70.33 |
| 17 | `DSI_D0_D2_N` | `走线端`@(101.0,60.2) | `CONN_LIGHT`@(27.8,60.1) | - | - | - | - | 73.20 | 73.20 |
| 18 | `DSI_D0_D2_N_SRC` | **`J_SOM_P3`**@(20.0,8.0) | `R_SEL_D2_N`@(107.7,5.6) | ★**A** | ★YES | ★YES | ★YES | 87.73 | 88.10 |
| 19 | `DSI_D0_D1_N_SRC` | **`J_SOM_P3`**@(22.4,8.0) | `R_SEL_D1_N`@(88.5,5.6) | ★**A** | ★YES | ★YES | ★YES | 66.14 | 66.63 |
| 20 | `DSI_D0_D0_N_SRC` | **`J_SOM_P3`**@(23.6,8.0) | `R_SEL_D0_N`@(78.9,5.6) | ★**A** | ★YES | ★YES | ★YES | 55.35 | 55.93 |
| 21 | `CSI_D0_D0_N_SRC` | **`J_SOM_P4`**@(22.0,51.0) | `C_AC_CSI_D0_D0_N`@(63.5,58.6) | ★**A** | ★YES | ★YES | ★YES | 42.20 | 41.53 |
| 22 | `CSI_D0_D1_N_SRC` | **`J_SOM_P4`**@(20.8,51.0) | `C_AC_CSI_D0_D1_N`@(53.9,58.6) | ★**A** | ★YES | ★YES | ★YES | 33.97 | 33.14 |
| 23 | `DSI_D0_D3_N_SRC` | **`J_SOM_P3`**@(18.8,8.0) | `R_SEL_D3_N`@(117.3,5.6) | ★**A** | ★YES | ★YES | ★YES | 98.53 | 98.85 |

★**逐档走廊账 (C3 到底帮不帮)**:

| Δy | 端点在 SoM 座上的腿 | 跨 SoM 承载区 (名义 x8..76/y6..56) | 跨 SoM 4 座实体 (真铜障碍) | 单腿长度变化 max | 长度变化合计 |
|---:|---:|---:|---:|---:|---:|
| 0 | 9 | 19 / 23 | 14 / 23 | 0.00mm | 0.00mm |
| 2 | 9 | 21 / 23 | 18 / 23 | 1.43mm | 2.71mm |
| 4 | 9 | 21 / 23 | 20 / 23 | 2.58mm | 5.27mm |
| 6 | 9 | ★**23 / 23** | ★**23 / 23** | 3.33mm | 7.55mm |
| 8 | 9 | ★**23 / 23** | 16 / 23 | 3.52mm | 9.40mm |
| 10 | 9 | ★**23 / 23** | 10 / 23 | 3.12mm | 10.76mm |

★**「顶条带变宽后有没有横向通道」的逐条答案**: ★**没有** ★

| 问 | 答 (★板面现读★) |
|---|---|
| ★**顶条带变宽了吗** ★ | ★**几何净空确实变宽: 1.560 → 1.560+Δy (Δy=6 ⇒ 7.560mm) ★(G3 判据从 Δy=2 起转绿) |
| ★**但那 10 条 SRC 腿走的是哪条通道** ★ | ★**不是这条** ★ —— ★**它们从 `J_SOM_P3` 上排 10 个 SRC 焊盘 (y = 7.96, 间距 0.400mm) 出来, 走的是【两排焊盘之间那条 2.380mm 的口袋】(上排 y 7.96 / 下排 y 11.04, 净空 2.380mm) —— ★**这条口袋跟着座一起平移, 不随 Δy 变** ★(G9 恒红) ⇒ ★**C3 加宽的是它【用不上】的那条** ★ |
| ★**那 8 处 lane 交叉会消失吗** ★ | ★**不会** ★ —— ★**交叉数是 SoM 端 x 序 vs 目标端 x 序的逆序数, 只跟 x 有关, 跟 y 无关** ★(G5 恒为 8) ⇒ ★**C3 对这 8 处交叉【一点忙都帮不上】** ★ |
| ★**那 23 条腿的跨 SoM 主体问题会缓解吗** ★ | ★**不会, 反而更糟** ★ —— ★**Δy 从 0 到 6, 跨承载区的腿 19 → 23, 跨 4 座真铜实体的腿 14 → 23** ★ ⇒ ★**C3 把 SoM 主体往腿的终点方向推, 越推越多腿要穿它** ★ |

★**「哪些高速腿的走线长度 / 过孔数会变」**: ★**长度**: ★**9 条端点在 SoM 座上的腿必变** (★最大 +3.52mm @Δy=8; 合计最多 +10.76mm @Δy=10★) —— ★**其中 6 条 DSI_SRC 变长 (+0.10..+0.74mm @Δy=6), 3 条 CSI_SRC 变短 (−0.83..−0.86mm @Δy=6, 因为 `J_SOM_P4` 的 SRC 脚 (y 50.96) 往 `C_AC_CSI_*` 排 (y 58.60) 靠拢)** ★
★**过孔数**: ★**本单【不】给数** —— ★**过孔数是布线器的输出, 不是板面几何的函数**; 板面几何只能给「逃逸窗口够不够」这个输入, 而 §2 已经判它【恒红 (2.380mm < 3.50mm)】 ⇒ ★**过孔数只会变多不会变少 (窗口更挤 ⇒ 换层更多), 但具体数要真跑一次布线才知道** ★(`[0数据]` 口径: 本单零写板, 不跑布线臂)

---

## §5 · 与 C1 的对照 (★为什么 C1 的「右侧走廊」口径覆盖不到这个瓶颈★)

| 维度 | ★**C1 (板加宽)** ★ | ★**C3 (SoM 下移)** ★ |
|---|---|---|
| ★**动什么** ★ | 板框 x 方向 +10..20mm (板变宽) | SoM 承载区 + 4 座沿 y 平移 Δy |
| ★**想解决什么** ★ | 规格页原话: ★**「给右侧走廊更多内层通道」** ★ | 规格页原话: ★**「板顶条带从 3.56mm 加宽到 ~9mm」** ★ |
| ★**和「23 条腿跨 SoM 主体」对不对得上** ★ | ★**对不上** ★ —— ★**右侧走廊 (x 76..120) 服务的是长腿 (x ≥ 73.45), 而 23 条腿里【跨 SoM 主体】的那 19 条, 走的是【横穿 x 8..76 那段】; 加宽 x 方向只是把这段【拉长】, 不是把【障碍】变少** ★ | ★**方向对, 位置错** ★ —— ★**C3 加宽的 1.560→7.560mm 那条通道, 10 条 SRC 腿走不到 (§4); 真正的 2.380mm 口袋和 8 处交叉, C3 一个都碰不到** ★ |
| ★**代价落在哪** ★ | ★**结构侧** (ISS-423: 甲族零窗口, 乙族 12 几何档全红) ★ | ★**板面侧 + 400 脚** (§3: 400 脚全动, Δy≥4 档起 27 脚真铜重叠) ★ |
| ★**本单机器判决** ★ | ★**结构侧已判死 (ISS-423)** ★ | ★**板面几何侧判不成立 (本页 §2: 12 格全红)** ★ |

★**为什么 C1 与 C3 互不替代 (★一句话★)**: ★**C1 加的是【长度】, C3 加的是【高度】, 而这 23 条腿要的是【让开障碍】—— 两条腿的共同瓶颈是「`J_SOM_P3` 的 2.380mm 扇出口袋 + 8 处 lane 交叉 + `J_SOM_P1/P2/P4` 三座实体」, C1 一个都不动, C3 一个都不碰** ★

---

## §6 · 板顶条带 3.56 / 9 的逐字对拍结论

★**规格页 `HW/PCB/LAYOUT_FIX_SPEC.md:210` 逐字**:

> | ★**C3** ★ | ★**SoM 下移 (y 6 → 12), 板顶条带从 3.56mm 加宽到 ~9mm** ★ | ★**SoM 座 (J_SOM_P1..P4) 要整体挪 ⇒ 改了会牵动 400 脚映射 ⇒ 风险最大** ★ | ★**老板 + 主总工** ★ |

★**逐字对拍 (板面现读)**:

| 口径 | 规格页 | 板面现读 | 判定 |
|---|---|---|---|
| ★**「3.56mm」是什么** ★ | 「板顶条带」宽 | ★**`DSI_D0_CK_N_SRC` 一条已布通腿的铜迹包络 y 5.600..9.160 = 3.560mm** ★(F.Cu 213 段 + In2.Cu 99 段 / 共 312 段) | ★**这是【一条腿自己占了多宽】, 不是【两条障碍之间有多空】** ★ |
| ★**真正的几何净空** ★ | (未给) | ★**`R_SEL_*` 主排焊盘下沿 6.050 → `J_SOM_P3` 上排焊盘上沿 7.610 = 1.560mm** ★ | ★**规格页那个数没在描述这条通道** ★ |
| ★**10 条 SRC 腿真正要过的窗口** ★ | (未给) | ★**`J_SOM_P3` 两排焊盘之间 = 2.380mm** ★(上排 7.96 / 下排 11.04) | ★**这条不随 Δy 变** ★ |
| ★**「加宽到 ~9mm」怎么算的** ★ | 3.56 + 6 = ~9? | ★**3.560 + 6 = 9.560 ≠ 9** ★ | ★**算术对不上 (差 0.560mm)**, 且 ★**加的是【铜占带】不是【净空】** ★ |
| ★**按几何净空口径, Δy=6 实际是多少** ★ | — | ★**1.560 + 6 = 7.560mm** ★ | ★**离 10 轨道的 3.500mm 需求够 (G3 转绿), 但那条通道 10 条腿【走不到】(G9 恒红)** ★ |

★**结论 (★逐字★)**:

> ★**规格页 §方案C C3 行那一对数字 (3.56 / ~9) 与板面实测不一致, 本单不糊过去** ★
> ★**① 「3.56mm」在板面确实能复现 (3.560mm, `DSI_D0_CK_N_SRC` 铜迹包络), 但它量的是【一条已布通腿自己占多宽】, 不是【C3 要去加宽的那条通道的空】; C3 加宽后铜占带确实会变成 9.560mm, 但那是【铜变宽】不是【空变宽】** ★
> ★**② 「~9mm」这个数算不出来: 3.56 + 6 = 9.56, 不是 9; 按几何净空口径算则是 1.560 + 6 = 7.560mm** ★
> ★**③ 真值 (板面现读, 三个口径并列, 谁也不许混用)**: ★**几何净空基线 = 1.560mm** ★ / ★**铜占带基线 = 3.560mm** ★ / ★**扇出口袋 = 2.380mm (不随 Δy 变)** ★
> ★**④ 所以 C3 的卖点本身【不成立】: 它加宽的那条通道 (G3) 10 条腿走不到, 它没碰的那条通道 (G9) 才是瓶颈, 而 8 处 lane 交叉 (G5) 它一个都碰不到** ★
> ★**⇒ 真要加宽 3.500mm 那个 10 轨道窗口, 该动的不是 SoM 的 y 位置, 而是【`J_SOM_P3` 两排焊盘的间距】(↑ 要改封装) —— 那是【改封装】不是【改板形】, 且改封装会动 SoM 侧 400 脚对应的全部逃逸扇出** ★

---

## §7 · 留给 main 的问句 (★一条都不代拍★)

| # | 问句 | 为什么要问 | 不答的后果 | 本单建议默认值 | 谁答 |
|---|---|---|---|---|---|
| Q1 | ★**C3 既然板面几何侧 12 格全红, 是直接【否掉 C3】还是【留 C3 换个形态 (改封装拉开 `J_SOM_P3` 两排间距)】?** | ★**C3 的原文档卖点 (顶条带 3.56→~9) 经本单对拍不成立; 但「加宽 10 轨道窗口」这个目标本身没错, 只是抓手应是封装不是板形** ★ | ★**老板手上的 C3 档位会一直挂着一个几何上已经死掉的选项** ★ | ★**建议: C3 按原文档 (SoM 下移) 否掉; 另开一条「改 `J_SOM_P3` 封装排距」的候选** ★ | ★**老板 + main** ★ |
| Q2 | ★**上位轴到底是甲 (台架板 160×100) 还是乙 (产品内板 60×30)?** | ★**两轴结论完全不同**: 甲轴 C3 是「加宽了但没用 + 撞件」, 乙轴是「方向本来就错 (Y 外溢 24.39 起每档再加)」; 而 ISS-423 已判 C1 在甲族零窗口 ⇒ ★**若上位轴是甲, C1/C2/C3/C4 四条里只剩 C4 可拍** ★ | ★**所有方案 C 的取舍都在一个没定的轴上算 ⇒ 白算** ★ | ★**建议: 先定上位轴再谈方案 C** ★ | ★**老板** ★ |
| Q3 | ★**若 C3 保留为「派生候选」, 要不要把 Δy 档从 6 换成 2?** | ★**Δy=6 (规格页原档) 是 6 档里最坏的一档 (21 脚真铜重叠全砸在 `CONN_LIGHT` 上, 而 `CONN_LIGHT` 正是 7 条高速长腿的终点); Δy=2 是【唯一真铜 0 处】的一档 (只有 2 对庭院压 `TP_CSI_D0_P/N`)** ★ | ★**按原档 6 拍 ⇒ 会拍出一个把手电连接器埋掉的方案** ★ | ★**建议: 若保留, 档位改 0/2, 并把「`TP_CSI_D0_P/N` 让位」写成前置条件** ★ | ★**main** ★ |
| Q4 | ★**§2 的 G9「扇出口袋 2.380mm」这个判据, 认不认?** | ★**它是本单判 C3 死掉的核心判据之一 (10 轨道窗口 3.500mm, 口袋 2.380mm) —— 但它把「10 条 SRC 腿必须挤过 `J_SOM_P3` 两排之间」这个前提, 从 `LAYOUT_FIX_SPEC.md:152` 的推导 (3.50 = 10 × 0.35) 变成了板面现读的口袋高度** ★ | ★**若 main 判 G9 不成立 (比如认为腿可以完全绕开两排之间), C3 的结论要从「不成立」翻成「要重算」** ★ | ★**建议: 认 (它跟 `LAYOUT_FIX_SPEC.md:152` 的 3.50mm 需求同源, 且板面现读可复算)** ★ | ★**main** ★ |
| Q5 | ★**C4 (45 条分级放行) 的分级, 要不要把本单 §4 的 23 条腿清单直接当「高速腿」那一档的底数?** | ★**§4 是逐条机器账 (起止点 / 跨 SoM 主体与否 / 端点是否在 SoM 座上 / 长度变化), 可直接喂 Gerber 评审页** ★ | ★**C4 若自己重数一遍, 两处数字会打架** ★ | ★**建议: 直接用 §4, 并注明「22 个网名 / 23 条端点对」口径** ★ | ★**main** ★ |
| Q6 | ★**C3 这条要不要【连同 `LAYOUT_FIX_SPEC.md` §方案C C3 行那对数字 (3.56 / ~9) 一起订正】?** | ★**本单只【新建】本页, 没动既有页一字 (硬红线); 但规格页那对数字会继续被下一个人当依据用** ★ | ★**下一个读规格页的人会以为 C3 能把顶条带加到 9mm** ★ | ★**建议: 由 main 发一条订正 (本单 §6 可直接引用), 本单不代改** ★ | ★**main** ★ |

---

## §8 · 证据分级 + 复现命令

### §8.1 证据分级表

| 结论 | 证据等级 | 出处 |
|---|---|---|
| ★**板三证 (md5 / size / mtime)** ★ | ★`[实测]` ★ | `md5sum HW/PCB/demo_mainboard.kicad_pcb` = `611b869e13518c3c023fb178f91a0075` · size 4940213 · mtime 2026-11-06 07:07:17.362193413 |
| ★**SOM_AREA = (8.0, 6.0, 68.0, 50.0)** ★ | ★`[实测]` ★ | AST 现读 `state/gen_pcb_netlist_board.py:97` (★只读, 没改★) |
| ★**8 铜层 (F.Cu + In1..In6.Cu + B.Cu)** ★ | ★`[实测]` ★ | 板文件 `layers` 段现读 |
| ★**板框 Edge.Cuts = x 0..160 / y 0..100** ★ | ★`[实测]` ★ | 板文件 `gr_line/gr_rect` 现读 |
| ★**4 座各 100 焊盘 = 400 脚; 有网名 52 脚** ★ | ★`[实测]` ★ | 板文件 `footprint/pad/net` 现读 · 交叉核对 `HW/netlist_v1_pins.csv` (52 行 J_SOM, 逐行一致) |
| ★**几何净空基线 1.560mm** ★ | ★`[实测]` ★ | `R_SEL_*` 主排 9 个焊盘 ymax 6.050 → `J_SOM_P3` 上排焊盘 ymin 7.610 |
| ★**铜占带 3.560mm (y 5.600..9.160)** ★ | ★`[实测]` ★ | `DSI_D0_CK_N_SRC` 铜迹段现读 (F.Cu 213 + In2.Cu 99 = 312 段) |
| ★**扇出口袋 2.380mm** ★ | ★`[实测]` ★ | `J_SOM_P3` 两排焊盘 (7.96 / 11.04) 实测 |
| ★**lane 交叉数 = 8 (所有 Δy 档)** ★ | ★`[实测]` ★ | 只读复用 `HW/check_s8_official_anchor_rehearsal.py:129` `lane_context()` · 交叉数只依赖 x 序 ⇒ 平移不变 |
| ★**23 条高速腿清单 (22 网名)** ★ | ★`[实测]` ★ | `state/official_18092_unc.drc.json` 的 45 条 `unconnected_items` 里 `DSI_`/`CSI_` 前缀 23 条 |
| ★**逐档真铜重叠 / 庭院重叠** ★ | ★`[实测]` ★ | 逐焊盘盒相交 (★不是 bbox 粗算★) · 新闸 `_tier_row()` |
| ★**乙轴承载区外溢 X8.90 / Y24.39** ★ | ★`[实测]` ★ | `J_SOM_P1..P4` 焊盘并集 53.80×46.78 vs 60×30 · 与 ISS-423 / `MECH/check_optionc_c1_widen_feasibility.py` 同源 |
| ★**阈值 3.500 / 73.45 / 交叉目标 0** ★ | ★`[实测]` ★ | 既有真相页机器块现读 (★零重抄★) |
| ★**规格页 3.56 / ~9 的原文** ★ | ★`[实测]` ★ | `HW/PCB/LAYOUT_FIX_SPEC.md:210` 逐字 |
| ★**C3 是否有窗口** ★ | ★`[推算]` ★ | ★**基于上述实测数按 §2 判据表推导** (几何自洽, 不含任何布线臂产物) ★ |
| ★**过孔数会变多还是变少** ★ | ★`[0数据]` ★ | ★**过孔数是布线器输出, 不是板面几何的函数; 本单零写板不跑布线臂 ⇒ 只给「窗口恒红 ⇒ 只会更挤」的方向判断, 不给具体数** ★ |
| ★**老板/总工的取舍** ★ | ★`[不代拍]` ★ | ★**§7 全部留给 main / 老板; 本单只给数 + 建议 + 置信度** ★ |

### §8.2 复现命令 (★项目盘, 零 /tmp★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# 0) 板三证 (零写板自证)
md5sum HW/PCB/demo_mainboard.kicad_pcb && stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb

# 1) 新闸裸跑 (逐档逐条出数)
python3 HW/check_optionc_c3_som_shift_geometry.py

# 2) 新闸机读输出
python3 HW/check_optionc_c3_som_shift_geometry.py --json

# 3) 新闸自测 (≥6 条反向用例, 末行 ALL TESTS PASS)
python3 HW/check_optionc_c3_som_shift_geometry.py --selftest

# 4) 严格判决模式 (无任何档位成立 ⇒ rc=1)
python3 HW/check_optionc_c3_som_shift_geometry.py --strict-verdict

# 5) 零挂链自证
grep -c check_optionc_c3_som_shift_geometry state/gate_check.py   # ⇒ 0

# 6) 三张真源表 md5 未变
md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
#   ⇒ 6aee500e60ba0732f83a9cf557ba90ab / 9174309df1ec9411ac8e8d9e80ee386a / 5b9993992405904a60ac96a020b375d8

# 7) 合并器 + 既有闸 (零改既有闸 ⇒ 读数不变)
python3 state/merge.py ; echo "merge rc=$?"
python3 state/gate_check.py ; echo "gate rc=$?"
```

★**沙盒目录**: ★**`tmp/iss425/`** (脚本 / 中间产物) + ★**`logs/iss425/`** (原始输出) + ★**`tmp/iss425/sb/`** (自测沙盒根) —— ★**一律落项目盘, 不落 /tmp (本机 userquota 已打满, 落 /tmp 会出假读数 rc=120 / 0 字节)** ★

### §8.3 本页的边界自证

| 边界 | 怎么保证 | 自证 |
|---|---|---|
| ★**零写板** ★ | 只读官方板; 所有分析在 Python 里对内存中的坐标副本做平移, **不写回板文件** | ★**md5 `611b869e…` / size 4940213 / mtime 2026-11-06 07:07:17.362193413 三证收工前逐字未变** ★ |
| ★**零落表** ★ | 网表 / 脚表 / BOM / `SOM_AREA` 全部只读 | ★**三张真源表 md5 未变** ★ |
| ★**零改既有闸 / 既有页** ★ | `HW/check_s8_arm_geometry_prescreen.py` / `HW/check_s8_official_anchor_rehearsal.py` / `state/gen_pcb_netlist_board.py` / `HW/PCB/BOARD_FRAME_CALIBER.md` / `HW/PCB/LAYOUT_FIX_SPEC.md` 一个字节没动 | ★**只读调用 (`importlib` + `AST` 现读), 收工前 md5 复核** ★ |
| ★**零挂链** ★ | 新闸**不**进 `state/gate_check.py` | ★**`grep -c` = 0** ★ |
| ★**零外发** ★ | 不发邮件 / 询价 / 问询 / 采购 | ★**本单未发出任何外部请求** ★ |
| ★**不代拍** ★ | §7 六条全留给 main / 老板 | ★**本页只给数 + 建议 + 置信度** ★ |
| ★**不写别人的分片** ★ | 只写 `state/fragments/hw.yaml` | ★**走 `state/frag_write.py`** ★ |

---

<!-- MACHINE_BLOCK:BEGIN -->

```json
{
  "block_id": "OPTIONC_C3_SOM_SHIFT_GEOMETRY",
  "issue": "ISS-425",
  "owner": "hw-lead",
  "date": "2026-11-30",
  "decision_taken_here": "not_decided_here",
  "board": {
    "file": "HW/PCB/demo_mainboard.kicad_pcb",
    "md5": "611b869e13518c3c023fb178f91a0075",
    "size": 4940213,
    "frame_id": "B160x100",
    "copper_layers": 8,
    "copper_layer_list": ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "In5.Cu", "In6.Cu", "B.Cu"]
  },
  "source_tables": [
    {"file": "HW/netlist_v1.csv", "md5": "6aee500e60ba0732f83a9cf557ba90ab"},
    {"file": "HW/netlist_v1_pins.csv", "md5": "9174309df1ec9411ac8e8d9e80ee386a"},
    {"file": "HW/BOM_v1.csv", "md5": "5b9993992405904a60ac96a020b375d8"}
  ],
  "candidate_set": {
    "dy_tiers": [
      0,
      2,
      4,
      6,
      8,
      10
    ],
    "dy_tiers_source": "main ISS-425 裁决 Q1 (派生档, 不改 BOARD_FRAME_CALIBER.md 权威表); Δy=6 = LAYOUT_FIX_SPEC.md:210 规格页原文档值",
    "spec_original_dy": 6,
    "axes": [
      "A_B160x100",
      "B_F30A"
    ],
    "axis_meaning": {
      "A_B160x100": "甲 = 台架板 160.00×100.00 / 8 铜层 / 1.60mm (cal:FRAMES)",
      "B_F30A": "乙 = 产品内板 60.00×30.00 / 6 铜层 / 1.00mm (cal:FRAMES; 盘上无此板 ⇒ 只判承载区外溢类判据)"
    },
    "dy_physical_meaning": "SoM 承载区 (SOM_AREA) + J_SOM_P1..P4 四座整体沿 +y 平移 Δy, x 不动"
  },
  "top_band": {
    "definition_source": "board_read",
    "geometric_baseline_mm": 1.56,
    "geometric_baseline_def": "R_SEL_* 主排 (9 个 @ y=5.50) 焊盘下沿 6.050 → J_SOM_P3 上排焊盘上沿 7.610",
    "copper_band_baseline_mm": 3.56,
    "copper_band_def": "DSI_D0_CK_N_SRC 铜迹包络 y 5.600..9.160 (F.Cu 213 段 + In2.Cu 99 段 = 312 段)",
    "copper_band_y": [5.6, 9.16],
    "fanout_pocket_mm": 2.38,
    "fanout_pocket_def": "J_SOM_P3 两排焊盘之间净空 (上排 y 7.96 / 下排 y 11.04) ⇒ 不随 Δy 变",
    "required_mm": 3.5,
    "required_source": "HW/PCB/BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md 机器块 dsi_lane.channel_width_mm",
    "spec_page_claim": {
      "baseline_mm": 3.56,
      "after_c3_mm": 9,
      "arithmetic": "3.560 + 6 = 9.560 ≠ 9",
      "source": "HW/PCB/LAYOUT_FIX_SPEC.md:210",
      "verdict": "★规格页那一对数字与板面实测不一致: 3.56 是【一条已布通腿的铜占带】不是【几何净空】; 真值 = 几何净空 1.560 → Δy=6 时 7.560mm; 且 10 条 SRC 腿真正要过的 2.380mm 口袋不随 Δy 变"
    }
  },
  "thresholds": {
    "channel_width_mm": 3.5,
    "long_leg_min_x": 73.45,
    "lane_crossings_target": 0,
    "lane_crossings_measured_all_tiers": 8,
    "source": "既有真相页机器块现读 (零重抄)"
  },
  "som_area": {
    "source": "state/gen_pcb_netlist_board.py (AST 现读)",
    "xywh": [8.0, 6.0, 68.0, 50.0],
    "x_range": [8.0, 76.0],
    "y_range": [6.0, 56.0]
  },
  "pin_mapping": {
    "0": {
      "J_SOM_P1": {"pins": 100, "displacement_mm": 0.0, "new_copper_overlap_pins": 0},
      "J_SOM_P2": {"pins": 100, "displacement_mm": 0.0, "new_copper_overlap_pins": 0},
      "J_SOM_P3": {"pins": 100, "displacement_mm": 0.0, "new_copper_overlap_pins": 0},
      "J_SOM_P4": {"pins": 100, "displacement_mm": 0.0, "new_copper_overlap_pins": 0}
    },
    "2": {
      "J_SOM_P1": {"pins": 100, "displacement_mm": 2.0, "new_copper_overlap_pins": 0},
      "J_SOM_P2": {"pins": 100, "displacement_mm": 2.0, "new_copper_overlap_pins": 0},
      "J_SOM_P3": {"pins": 100, "displacement_mm": 2.0, "new_copper_overlap_pins": 0},
      "J_SOM_P4": {"pins": 100, "displacement_mm": 2.0, "new_copper_overlap_pins": 0}
    },
    "4": {
      "J_SOM_P1": {"pins": 100, "displacement_mm": 4.0, "new_copper_overlap_pins": 0},
      "J_SOM_P2": {"pins": 100, "displacement_mm": 4.0, "new_copper_overlap_pins": 19},
      "J_SOM_P3": {"pins": 100, "displacement_mm": 4.0, "new_copper_overlap_pins": 0},
      "J_SOM_P4": {"pins": 100, "displacement_mm": 4.0, "new_copper_overlap_pins": 8}
    },
    "6": {
      "J_SOM_P1": {"pins": 100, "displacement_mm": 6.0, "new_copper_overlap_pins": 0},
      "J_SOM_P2": {"pins": 100, "displacement_mm": 6.0, "new_copper_overlap_pins": 0},
      "J_SOM_P3": {"pins": 100, "displacement_mm": 6.0, "new_copper_overlap_pins": 0},
      "J_SOM_P4": {"pins": 100, "displacement_mm": 6.0, "new_copper_overlap_pins": 21}
    },
    "8": {
      "J_SOM_P1": {"pins": 100, "displacement_mm": 8.0, "new_copper_overlap_pins": 0},
      "J_SOM_P2": {"pins": 100, "displacement_mm": 8.0, "new_copper_overlap_pins": 31},
      "J_SOM_P3": {"pins": 100, "displacement_mm": 8.0, "new_copper_overlap_pins": 0},
      "J_SOM_P4": {"pins": 100, "displacement_mm": 8.0, "new_copper_overlap_pins": 22}
    },
    "10": {
      "J_SOM_P1": {"pins": 100, "displacement_mm": 10.0, "new_copper_overlap_pins": 0},
      "J_SOM_P2": {"pins": 100, "displacement_mm": 10.0, "new_copper_overlap_pins": 0},
      "J_SOM_P3": {"pins": 100, "displacement_mm": 10.0, "new_copper_overlap_pins": 0},
      "J_SOM_P4": {"pins": 100, "displacement_mm": 10.0, "new_copper_overlap_pins": 21}
    }
  },
  "fast_leg_ledger": {
    "count": 23,
    "net_names": 22,
    "source": "state/official_18092_unc.drc.json (45 条 unconnected_items 里 DSI_/CSI_ 前缀 23 条)",
    "legs_with_endpoint_on_som_seat": 9,
    "cross_som_carrier_by_tier": {"0": 19, "2": 21, "4": 21, "6": 23, "8": 23, "10": 23},
    "cross_som_seats_by_tier": {"0": 14, "2": 18, "4": 20, "6": 23, "8": 16, "10": 10},
    "max_leg_len_delta_mm": {"0": 0.0, "2": 1.43, "4": 2.58, "6": 3.33, "8": 3.52, "10": 3.12},
    "sum_leg_len_delta_mm": {"0": 0.0, "2": 2.71, "4": 5.27, "6": 7.55, "8": 9.4, "10": 10.76}
  },
  "conclusion_table": {
    "A_B160x100": {
      "0": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G3 顶部通道净空", "G5 lane 交叉数", "G9 扇出口袋 (J_SOM_P3 两排间)"],
        "first_blocker": "G3 顶部通道净空",
        "evidence": {"top_clear_mm": 1.56, "copper_band_mm": 3.56, "copper_overlap": 0, "lane_crossings": 8, "csi_window_mm": 7.64, "carrier_overflow_y": 24.39, "bottom_intrude_mm": 0.0}
      },
      "2": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G2b 庭院重叠 (footprint)", "G5 lane 交叉数", "G9 扇出口袋 (J_SOM_P3 两排间)"],
        "first_blocker": "G2b 庭院重叠 (footprint)",
        "evidence": {"top_clear_mm": 3.56, "copper_band_mm": 5.56, "copper_overlap": 0, "lane_crossings": 8, "csi_window_mm": 5.64, "carrier_overflow_y": 26.39, "bottom_intrude_mm": 0.39}
      },
      "4": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G2 真铜重叠 (逐焊盘)", "G2b 庭院重叠 (footprint)", "G5 lane 交叉数", "G9 扇出口袋 (J_SOM_P3 两排间)"],
        "first_blocker": "G2 真铜重叠 (逐焊盘)",
        "evidence": {"top_clear_mm": 5.56, "copper_band_mm": 7.56, "copper_overlap": 27, "lane_crossings": 8, "csi_window_mm": 3.64, "carrier_overflow_y": 28.39, "bottom_intrude_mm": 2.39}
      },
      "6": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G2 真铜重叠 (逐焊盘)", "G2b 庭院重叠 (footprint)", "G5 lane 交叉数", "G9 扇出口袋 (J_SOM_P3 两排间)"],
        "first_blocker": "G2 真铜重叠 (逐焊盘)",
        "evidence": {"top_clear_mm": 7.56, "copper_band_mm": 9.56, "copper_overlap": 21, "lane_crossings": 8, "csi_window_mm": 1.64, "carrier_overflow_y": 30.39, "bottom_intrude_mm": 4.39}
      },
      "8": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G2 真铜重叠 (逐焊盘)", "G2b 庭院重叠 (footprint)", "G5 lane 交叉数", "G6 CSI 逃逸窗", "G9 扇出口袋 (J_SOM_P3 两排间)"],
        "first_blocker": "G2 真铜重叠 (逐焊盘)",
        "evidence": {"top_clear_mm": 9.56, "copper_band_mm": 11.56, "copper_overlap": 53, "lane_crossings": 8, "csi_window_mm": -0.36, "carrier_overflow_y": 32.39, "bottom_intrude_mm": 6.39}
      },
      "10": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G2 真铜重叠 (逐焊盘)", "G2b 庭院重叠 (footprint)", "G5 lane 交叉数", "G6 CSI 逃逸窗", "G9 扇出口袋 (J_SOM_P3 两排间)"],
        "first_blocker": "G2 真铜重叠 (逐焊盘)",
        "evidence": {"top_clear_mm": 11.56, "copper_band_mm": 13.56, "copper_overlap": 21, "lane_crossings": 8, "csi_window_mm": -2.36, "carrier_overflow_y": 34.39, "bottom_intrude_mm": 8.39}
      }
    },
    "B_F30A": {
      "0": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G3 顶部通道净空", "G5 lane 交叉数", "G9 扇出口袋 (J_SOM_P3 两排间)", "G10 乙轴承载区外溢"],
        "first_blocker": "G3 顶部通道净空",
        "evidence": {"top_clear_mm": 1.56, "copper_band_mm": 3.56, "copper_overlap": 0, "lane_crossings": 8, "csi_window_mm": 7.64, "carrier_overflow_y": 24.39, "bottom_intrude_mm": 0.0}
      },
      "2": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G2b 庭院重叠 (footprint)", "G5 lane 交叉数", "G9 扇出口袋 (J_SOM_P3 两排间)", "G10 乙轴承载区外溢"],
        "first_blocker": "G2b 庭院重叠 (footprint)",
        "evidence": {"top_clear_mm": 3.56, "copper_band_mm": 5.56, "copper_overlap": 0, "lane_crossings": 8, "csi_window_mm": 5.64, "carrier_overflow_y": 26.39, "bottom_intrude_mm": 0.39}
      },
      "4": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G2 真铜重叠 (逐焊盘)", "G2b 庭院重叠 (footprint)", "G5 lane 交叉数", "G9 扇出口袋 (J_SOM_P3 两排间)", "G10 乙轴承载区外溢"],
        "first_blocker": "G2 真铜重叠 (逐焊盘)",
        "evidence": {"top_clear_mm": 5.56, "copper_band_mm": 7.56, "copper_overlap": 27, "lane_crossings": 8, "csi_window_mm": 3.64, "carrier_overflow_y": 28.39, "bottom_intrude_mm": 2.39}
      },
      "6": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G2 真铜重叠 (逐焊盘)", "G2b 庭院重叠 (footprint)", "G5 lane 交叉数", "G9 扇出口袋 (J_SOM_P3 两排间)", "G10 乙轴承载区外溢"],
        "first_blocker": "G2 真铜重叠 (逐焊盘)",
        "evidence": {"top_clear_mm": 7.56, "copper_band_mm": 9.56, "copper_overlap": 21, "lane_crossings": 8, "csi_window_mm": 1.64, "carrier_overflow_y": 30.39, "bottom_intrude_mm": 4.39}
      },
      "8": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G2 真铜重叠 (逐焊盘)", "G2b 庭院重叠 (footprint)", "G5 lane 交叉数", "G6 CSI 逃逸窗", "G9 扇出口袋 (J_SOM_P3 两排间)", "G10 乙轴承载区外溢"],
        "first_blocker": "G2 真铜重叠 (逐焊盘)",
        "evidence": {"top_clear_mm": 9.56, "copper_band_mm": 11.56, "copper_overlap": 53, "lane_crossings": 8, "csi_window_mm": -0.36, "carrier_overflow_y": 32.39, "bottom_intrude_mm": 6.39}
      },
      "10": {
        "verdict": "NOT_ESTABLISHED",
        "blockers": ["G2 真铜重叠 (逐焊盘)", "G2b 庭院重叠 (footprint)", "G5 lane 交叉数", "G6 CSI 逃逸窗", "G9 扇出口袋 (J_SOM_P3 两排间)", "G10 乙轴承载区外溢"],
        "first_blocker": "G2 真铜重叠 (逐焊盘)",
        "evidence": {"top_clear_mm": 11.56, "copper_band_mm": 13.56, "copper_overlap": 21, "lane_crossings": 8, "csi_window_mm": -2.36, "carrier_overflow_y": 34.39, "bottom_intrude_mm": 8.39}
      }
    }
  },
  "verdict_summary": {
    "c3_opens_route_for_23_fast_legs": "NO",
    "established_tiers_axisA": [],
    "established_tiers_axisB": [],
    "first_broken_criterion_axisA": "G3 顶部通道净空 (1.560mm < 3.500mm) + G9 扇出口袋 (2.380mm, 不随 Δy 变) + G5 lane 交叉数 (恒 8)",
    "worst_tier": 6,
    "worst_tier_reason": "规格页原档 Δy=6: J_SOM_P4 21 个焊盘真铜重叠全落在 CONN_LIGHT 上 (而 CONN_LIGHT 是 7 条高速长腿的终点连接器)",
    "best_tier": 2,
    "best_tier_reason": "Δy=2 是 6 档里唯一【真铜 0 处】的一档 (只有 2 对庭院压 TP_CSI_D0_P/N)",
    "recommendation": "★建议 C3 按原文档 (SoM 下移) 否掉; 若保留为派生候选, 档位改 0/2, 且把『TP_CSI_D0_P/N 让位』写成前置条件; 真要加宽 10 轨道窗口, 该动的是 J_SOM_P3 两排焊盘间距 (改封装) 而不是板形",
    "confidence": "HIGH (几何自洽 + 板面现读, 零布线臂产物; 唯一 0 数据项 = 过孔数)"
  },
  "questions_for_main": [
    "Q1: C3 既然板面几何侧 12 格全红, 直接否掉 C3 还是留 C3 换形态 (改封装拉开 J_SOM_P3 两排间距)?",
    "Q2: 上位轴到底是甲 (台架板 160×100) 还是乙 (产品内板 60×30)? 两轴 C3 结论完全不同",
    "Q3: 若 C3 保留为派生候选, 要不要把 Δy 档从 6 换成 2 (6 是 6 档里最坏的一档)?",
    "Q4: §2 的 G9『扇出口袋 2.380mm』这个判据认不认? (若不认, C3 结论要翻成『要重算』)",
    "Q5: C4 的分级要不要把 §4 的 23 条腿清单直接当『高速腿』那一档的底数?",
    "Q6: 要不要连同 LAYOUT_FIX_SPEC.md:210 那对数字 (3.56 / ~9) 一起发订正? (本单未改既有页)"
  ],
  "gate": {
    "path": "HW/check_optionc_c3_som_shift_geometry.py",
    "hooked_into_gate_check": false,
    "hook_count_must_be": 0,
    "selftest": "python3 HW/check_optionc_c3_som_shift_geometry.py --selftest",
    "reverse_cases": 6
  },
  "boundaries": {
    "zero_write_board": true,
    "zero_write_tables": true,
    "zero_modify_existing_gates": true,
    "zero_hook": true,
    "zero_external_send": true,
    "no_decision_on_behalf_of_boss": true,
    "sandbox_dir": "tmp/iss425/",
    "log_dir": "logs/iss425/"
  }
}
```

<!-- MACHINE_BLOCK:END -->

> ★**新闸 `HW/check_optionc_c3_som_shift_geometry.py` 从本页现读这段 JSON (★按 `<!-- MACHINE_BLOCK:BEGIN -->` / `<!-- MACHINE_BLOCK:END -->` 定位, 再取中间的 ```json 块★) ⇒ ★**T1 校候选集 · T4 校结论表 · T5 校顶条带口径 · T6 校 400 脚映射 · T7 校板与三表指纹** ★
