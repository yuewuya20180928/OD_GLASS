# HANDOFF · 2026-12-12 · hw-lead (硬件总工) · USB-C 入口 ESD 区「选型 / 落位 / 落表」三件决策输入

- **派活**: 项目总工 main / moli → 硬件总工 hw-lead 子会话
- **落盘时间**: 2026-12-12 05:2x–06:0x (Asia/Shanghai)
- **本单边界**: ★**只交三件** (① 选型侧几何 · ② 落位规则侧出处+代价+实测 · ③ 落表侧逐行改动清单) ★
- **★写入边界遵守**: 本单 **零写板 / 零落表 / 零改闸 / 零跑布线器 / 零起整板 DRC** · 只写本 HANDOFF + 本人分片 `state/fragments/hw.yaml` (走 `state/frag_write.py`) · 只写 `tmp/iss449/_hw_lead_esd/` 下的只读测量脚本与只读下载的 datasheet 快照
- **机器状态**: 臂 ad/ae 正占用 `state/gen_pcb_routing.py` + `tmp/iss449/boardtrip/part_pos_trip020k_acdown.txt` ⇒ 本单**未触碰**这两个文件
- **被测对象 (本单实测所用板)**:
  - **臂 z 真终板** = `tmp/iss449/iss449f1g_trip020z/final_clrfix_iss449f1g_trip020z.kicad_pcb` (3,580,446 B · mtime **2026-12-12 05:09**)
  - **官方板** = `HW/PCB/demo_mainboard.kicad_pcb` (4,940,213 B · md5 `611b869e13518c3c023fb178f91a0075`)
- **工具**: pcbnew (KiCad 10.0.8, `/home/yuewuya/kicad/squashfs-root/usr/bin/python3.11`) **只读 `LoadBoard` · 从不 `SaveBoard`** · 测量脚本 = `tmp/iss449/_hw_lead_esd/measure.py` / `measure2.py` / `measure3.py`

---

## B1 · 结论摘要 (带数字)

### ★B1-① · 选型侧: C2 / C3 官方封装几何 + 「中心距 ≥ 0.4 mm」判据★

#### (a) 三个候选的官方几何 (逐个, [官网])

| 项 | ★**C1 (已拍) `TPD2EUSB30DRTR`** ★ | ★**C2 `TPD2E2U06DCKR`** ★ | ★**C3 `ESD752DCKR`** ★ |
|---|---|---|---|
| 厂商 | TI | TI | TI |
| ★**封装代号** ★ | **DRT / SOT-9X3 (3 脚 SOT)** | **DCK / SOT-SC70-3** | **DCK / SOT-SC70-3** |
| ★**本体尺寸 (标称)** ★ | **1.00 mm × 0.80 mm** (lead span 1.16×1.16) | **2.00 mm × 1.25 mm** (lead span 2.4×1.1) | **2.00 mm × 1.25 mm** (lead span 2.4×1.1) |
| ★**引脚数 / 焊盘数** ★ | 3 / 3 | 3 / 3 | 3 / 3 |
| ★**pin 映射** ★ | **pin1 = D1+ (D+) · pin2 = D1− (D−) · pin3 = GND** (DRT 是「直通式」pin 排布) | **pin1 = IO1 · pin2 = IO2 · pin3 = GND** (IO1/IO2 同边, GND 对边) | **pin1 = IO · pin2 = IO · pin3 = GND** (同上) |
| ★**1-2 脚中心距 C_pad** ★ | **0.35 mm** ★(TI 封装外形图 DRT0003A / 文献号 **4206292-2/D**: 端子 1/2 同边 · 中心距 0.35 · 端子宽 0.15) ★ | ★**0.65 mm** ★ (TI 封装外形图 **DCK0003A / 4220745-F 11-2024**: 端子 1/2 同边 · 中心距 **0.65** · 端子 0.30×0.15) ★ | ★**0.65 mm** ★ (★**与 C2 同一张图 DCK0003A / 4220745-F** ★ ⇒ ★**C2 与 C3 的封装几何逐位相同** ★) |
| ★**TI 官方 land (EXAMPLE BOARD LAYOUT)** ★ | ★**未在 SLVSAC2G PDF 正文内** (机械页不在该 PDF 10 页正文内; §12 只给 orderable addendum) ⇒ 臂板用的是 ★**自建 `__DRT_SOT9X3__`** ★ (pad 0.20×0.15 @ (−0.55,±0.175)/(0.55,0)) ⇒ **净缝 = 0.35 − 0.15 = 0.200 mm (恰好等于项目 0.2 mm 间距下限 · 零余量)** ★ | ★**3X (0.95) × 3X (0.4)** ★, **(0.65)** 中心距, **(2.2)** 总跨, (R0.05) TYP ⇒ ★**净缝 = 0.65 − 0.40 = 0.250 mm (≥ 0.2 mm ✓ 有 0.05 mm 余量)** ★ | ★**同 C2 (3X (0.95) × 3X (0.4) · (0.65) · (2.2))** ★ ⇒ **净缝 0.250 mm** ★ |
| ★**是否双通道** ★ | 是 (D1+/D1− + GND) | 是 (IO1/IO2 + GND) | 是 (IO/IO + GND), ★**双向** ★ |
| ★**钳位** ★ | Vclamp **8 V @ 1 A**; VBR 7 V min @1 mA; RDYN 0.6 Ω | Vclamp **9.7 V @ 1 A (IO→GND)**; VBR 6.5 V min / 8.5 V max; RDYN 0.6 Ω | Vclamp **37 V @ IPP max (8/20 µs)**; VBRF 25.5 V min / 35.5 V max; VBRR −35.5 / −25.5 V |
| ★**结电容 Cd** ★ | **0.7 pF typ** (CIO-GND, DRT) | **1.5 pF typ / 1.9 pF max** (f=1 MHz) | **3 pF typ / 5 pF max** (f=1 MHz) ★(SLVAEX9B §3.5 表写 2.5 pF ⇒ **两处官网自打架 · 以 datasheet 为准**) ★ |
| ★**VRWM** ★ | 5.5 V | 5.5 V | ±24 V (★汽车 CAN 定位件 ★) |
| ★**IEC 61000-4-2** ★ | level 4 · **contact 8 000 V** | level 4 · **±25 kV contact / ±30 kV air** | level 4 · **±30 kV contact / ±30 kV air** |
| **[官网] 出处 (datasheet 号 + 图/页)** ★ | **SLVSAC2G** (TPDxEUSB30, Aug 2010 – Rev Jun 2021) · §5 Table 5-1 (pin 图 Figure 5-1, PDF p.3) · §6.2 ESD Ratings (p.4) · §6.5 Electrical (p.4) · §10.1 Layout Guidelines (p.11) · §12 Orderable Addendum · 封装外形图 **4206292-2/D (DRT0003A)** | **SLLSEG9C** (TPD2E2U06, Jun 2013 – Rev Dec 2019) · §1 Features (p.1) · §3 Device Information (p.1) · §5 Pin Functions (p.3) · §6.5 Electrical Characteristics (p.4) · **§10.1 Layout Guidelines (p.11)** · **§10.2 Layout Example (p.12)** · §12 Orderable Addendum · **§12 PACKAGE OUTLINE 图 DCK0003A (4220745/F 11-2024)** + **§12 EXAMPLE BOARD LAYOUT 图 DCK0003A** | **SLVSJ54A** (ESD752, Dec 2025 – Rev Dec 2025) · §1 Features (p.1) · §4 Pin Functions (p.3) · §5.5 Electrical Characteristics (p.5) · **§7.1 Layout Guidelines (p.10)** · §12 Orderable Addendum · **§12 PACKAGE OUTLINE 图 DCK0003A (4220745/F 11-2024)** + **§12 EXAMPLE BOARD LAYOUT 图 DCK0003A** · 另 **TI《ESD Packaging and Layout Guide》SLVAEX9B (Apr 2022 – Rev Aug 2022) §3.4 (DRT, p.9) / §3.5 (DCK, p.10)** |
| **本单自抓快照** | `tmp/iss449/_hw_lead_esd/tpd2eusb30.pdf` (10 p) + `.txt` | `tmp/iss449/_hw_lead_esd/tpd2e2u06.pdf` (10 p) + `.txt` | `tmp/iss449/_hw_lead_esd/esd752.pdf` (10 p) + `.txt` · 另 `slvaex9b.pdf` + `.txt` |

> ★**只读下载声明**: 上述 4 个 PDF 均为 `curl -sL --max-time 90` **只读下载**, **未发任何邮件 / 询价 / 问询 / 外发**。`pdftotext -layout` 抽取, 快照留在项目盘 `tmp/`。

#### (b) ★★判据算式 + 最终答案★★

```
★**判据 (本单采用, 与派活书一致)**★

  D+ 与 D− 是**一条差分对**: 项目线宽下限 0.200 mm + 铜间距下限 0.200 mm
  ⇒  差分对**中心距** C_tt = 0.200 (铜宽) + 0.200 (间距) = ★**0.400 mm**★

  该差分对要**成对落到** ESD 的两颗 I/O 焊盘 (pad1 = D+/IO1, pad2 = D−/IO2)
  ⇒  两颗焊盘的**中心距** C_pad 必须 **≥ C_tt = 0.400 mm**
     (若 C_pad < C_tt, 落点处两条 trace 的中心距被压到 < 0.400 mm
      ⇒ 两条 trace 的**铜边缘间距被压到 < 0.200 mm** ⇒ ★必然 clearance 违规★)

  ★**代入三个候选**★:
    C1  TPD2EUSB30DRTR (DRT)    C_pad = 0.35 mm  ⇒ ★**0.35 < 0.400 ⇒ ✗ 不通过**★
    C2  TPD2E2U06DCKR   (DCK)    C_pad = 0.65 mm  ⇒ ★**0.65 ≥ 0.400 ⇒ ✓ 通过**★
    C3  ESD752DCKR      (DCK)    C_pad = 0.65 mm  ⇒ ★**0.65 ≥ 0.400 ⇒ ✓ 通过**★
```

**★答案 (一句话): 「C2 和 C3 都能进得去, C1 进不去」—— 而且 C2 与 C3 的封装几何**逐位相同** (同一张 TI 封装外形图 DCK0003A / 4220745-F, 同一份 land pattern 3X(0.95)×3X(0.4) @ (0.65)) ⇒ ★**选型几何判据完全无法区分 C2 与 C3** ⇒ 二者的唯一差别只剩 Cd (1.5 pF vs 3 pF) / IEC (25 kV vs 30 kV) / VRWM (5.5 V vs 24 V) / 方向性 (单向 vs 双向) ⇒ **若拍 C2 或 C3, 必须同时拍「Cd 上限」这一条 (USB 2.0 480 Mbps 差分对上 3 pF 已不宽裕, 而 1.5 pF 更安全)**。★

**★实测反证 (本单自写脚本在臂 z 真终板上复算, 与 main 实测的 7 条违规对位)★**:

| 违例对 (trace net → 兄弟 pad) | 本单复算铜净距 | 项目要求 | main 实测 DRC |
|---|---|---|---|
| `NET_USB_D_P_TYPEC` (In2.Cu 斜段 141.218,5.950→139.575,7.350) → pad2 (D−) | **−0.0404 mm** (重叠) | ≥ 0.200 | 在 0.1000~0.1755 区间 |
| `NET_USB_D_P_TYPEC` (In2.Cu 竖段 139.575,7.350→139.575,7.700) → pad2 (D−) | **0.0500 mm** | ≥ 0.200 | 同上 |
| `NET_USB_D_P_TYPEC` → pad2 ×2 | **0.1500 mm** | ≥ 0.200 | 同上 |
| `NET_USB_D_N_TYPEC` → pad1 (D+) ×2 | **0.1500 mm** | ≥ 0.200 | 同上 |
| `NET_USB_D_N_TYPEC` → pad1 | **0.1750 mm** | ≥ 0.200 | 同上 |
| ★**合计** ★ | **7 条** ★ | | ★**7 条** ★ |

★**机理 (本单实测复述)**: 臂 z 终板上 `D_ESD_USB_D` 的自建 DRT land = pad1 (139.550, 7.450) · pad2 (139.550, 7.100) · pad3 (140.650, 7.275), 每 pad **0.200 × 0.150 mm** ⇒
- pad1/pad2 **中心距 0.350 mm** (自建 land 的 x 相同、y 差 0.350) ⇒ **净缝 = 0.350 − 0.150 = 0.200 mm (零余量)**
- pad1/pad2 的 **x 向铜宽只有 0.200 mm** ⇒ D− 要从 pad1 旁边绕进 pad2, 横向最多只有 0.200 mm 的让位 ⇒ 绕行铜到 pad1 的净距最多 0.200 − 0.125 = **0.075 mm < 0.200 mm** ⇒ ★**几何上不可能合法**★
- 实测的 D+ In2.Cu 竖段 (x=139.575, w=0.250) 从 pad2 正下方上插到 pad1 ⇒ 与 pad2 铜边净距 **0.050 mm** ⇒ 违规
★⇒ **这是选型/落位问题, 不是布线旋钮问题** (与 main 的判断一致, 且本单给出了几何上的「不可能」证明)。★

---

### ★B1-② · 落位规则侧: 「ESD 距 J_USB_C ≤ 3.0 mm」的出处 + 违反代价 + 实测量★

#### (a) ★出处 (可被人复核到文件名)★

| # | 出处 (文件名 · 行号 · 逐字) | 等级 |
|---|---|---|
| 1 | ★**`state/gen_schematic_pages.py` L155** (P9 页, 结构总工回执 **ISS-085**) 逐字: `④ **ESD 距连接器 ≤3.0mm** / CMC 距弯折起点 ≥5.0mm, 一律放 PCB 端, 不许上 FPC` ★ | [实测] 本机实读 |
| 2 | ★**`HW/check_netlist_selfconsistency.py`** = ★**机器门禁 R9**★: L128 `ESD_MAX_DIST_MM = 3.0` · L1452 `if d > ESD_MAX_DIST_MM:` (L1454 报错文案 `★R9 未落表: D_ESD_USB_D → J_USB_C 板面距离 = {d:.2f} mm > {ESD_MAX_DIST_MM} mm`) · L284 锚点 `('d9_pages_esd_3mm', 'pages', '?', 'text contains ESD 距连接器 ≤3.0mm')` · L287 锚点 `('d9_esd_dist', 'netlist', '?', 'calc(esd_dist_usb) > 5')` (★**这条现状断言一条字都不许动**★) | [实测] |
| 3 | ★**`HW/SCHEMATIC_LANDING_WORKPACKET_V1.md` §3.3** (ESD 位置判据 5 mm vs 3.0 mm 口径收口) + ★**§5.6** (待裁 V-6: 5 mm → 3.0 mm 已落定) | [实测] |
| 4 | ★**`HW/PCB/ONETRIP_S1_THREE_SIDE_RENAME_LIST.md` §4-3** (U-3: 「ESD 必须紧贴连接器」的**官方出处**) ⇒ 引 TI **SLVSBO7O (TPD4E05U06) §7.4.1 Layout Guidelines 逐字「The optimum placement is as close to the connector as possible.」+ Pin Functions 脚注 (2) 逐字「Place as close to the connector as possible.」** ⇒ ★**官方只说「as close as possible」, 没有给数字 ⇒ 「3.0 mm」是项目自己的数 (ISS-085), 不是 TI 的数** ★ | [官网] |
| 5 | ★**`HW/PCB/ONETRIP_S1_REF_RENAME_CALIBER.md` L398–400 / L434** (R4/R9 两条红 + U-3 出处等级) | [实测] |
| 6 | ★**`DECISION_PENDING_2026-11-16.md` §①** (落位窗口权威表 + 「3.0 mm 圆内净空只剩 4.662 mm² (16.5%)」+ 反向用例) | [实测] |
| 7 | ★**`HW/ESD_DUAL_CHANNEL_CANDIDATES.md` §2-3 / §2-4** (网格扫描 0.05 mm 步长 ⇒ 三候选可行原点窗口; §2-4 复核 ISS-306 给的 (137.18, 6.28) **不通过**) | [实测] |
| 8 | 阶段门 ★**G1a-4** (`D_ESD_USB_D` 仍只有 2 个焊盘 ⇒ W-2 未落表) · ★**G1a-4/R4/R9** = 上面 ② 的机器闸 | [实测] |
| 9 | ★**本单新抓 [官网]** 三个候选 datasheet 各自的 Layout Guidelines 逐字: `TPD2EUSB30` **SLVSAC2G §10.1**「The optimum placement is as close to the connector as possible.」· `TPD2E2U06` **SLLSEG9C §10.1** 同句 + 「Route the protected traces as straight as possible.」「Eliminate any sharp corners on the protected traces between the TVS and the connector by using rounded corners with the largest radii possible.」+ 「EMI during an ESD event can couple from the trace being struck to other nearby unprotected traces, resulting in early system failures.」· `ESD752` **SLVSJ54A §7.1** 同句 | [官网] |

#### (b) ★违反代价 (逐条)★

| 维度 | 违反「≤ 3.0 mm」会坏什么 | 证据等级 |
|---|---|---|
| ★**电学 (浪涌路径)** ★ | ① 插拔浪涌先在**未被钳位**的 47.99 mm 走线上传播, 走线上感应电压 V = L·di/dt 不可控, 钳位器看到的残压被抬高 ⇒ 保护失效。② ★TI SLLSEG9C §10.1 逐字点名这个失效模式: 「EMI during an ESD event can couple from the trace being struck to other nearby unprotected traces, resulting in early system failures」+ 要求「keep any unprotected traces away from the protected traces **which are between the TVS and the connector**」⇒ ★**ESD 与接口之间的走线本身就是被保护段; ESD 一旦远离, 这段就变成「未保护段」并成为耦合源** ★。③ ★官方板更糟: D− 侧**一个 ESD 位号都没有** (全板 4 个 ESD: D_ESD_CAM / D_ESD_DEMO / D_ESD_LIGHT / D_ESD_USB_D, 挂 `NET_USB_D_N_TYPEC` 的 = 0 个) ⇒ **D− 完全裸奔**, 插拔时 D− 先挨打。④ 而且官方板那颗 ESD 挂在**串阻的 SoM 侧** (`USB_D_P_SRC`), 真正贴连接器的那段 (`NET_USB_D_P_TYPEC`) 反而没保护 ⇒ **保护对象错位**。 | [实测] 板实读 + [官网] TI 逐字 |
| ★**制造 (贴装 / 返修)** ★ | ① 47.99 mm 处的 ESD **不贴** ⇒ 焊盘上无器件 ⇒ **网表说「必装」而板上是空的** ⇒ 贴装工单与板实况不符, 漏贴零告警。② 换封装那天 (X1SON-2 → DRT/SOT-9X3 或 SC70-3) 三个腿必须同批落地: **板 land + 原理图符号 + 网表/脚表/BOM + 钢网 + 贴装方向**。只改表不改板 ⇒ 器件装不上; 只改板不改表 ⇒ 板网表不一致 (`check_pcb_nets` 会报「同号异网 3」, 其中就有 `D_ESD_USB_D pad1`)。③ 极性/朝向必须逐个 land 核: DRT-3 与 DCK-3 **pin1 索引都在同侧**, 但 **端子分布不同** (DRT: 1/2 同边 + 3 对边, 端子 0.30×0.15; DCK: 1/2 同边 + 3 对边, 端子 0.30×0.15 但 **land 焊盘 0.95×0.40**) ⇒ ★**DRT 与 DCK 的 land 不可互换** ★。④ 返修: 0.6×0.9 mm 的旧 pad (官方板) 与 0.2×0.15 mm 的自建 DRT pad 都不是标准可回焊尺寸。 | [实测] 板实读 + [官网] land 图 |
| ★**认证 (IEC 61000-4-2)** ★ | ① 器件级 IEC 61000-4-2 只保证**器件**的 Vclamp / VRWM; **整机 ESD 认证判的是被保护电路的残压** ⇒ ★**ESD 离接口 47.99 mm ⇒ 残压不可控 ⇒ 整机不能声称通过 IEC 61000-4-2 (或 GB 17626.2) contact ±8 kV / air ±15 kV** ★。② 候选件本身给的是 ±25 kV (C2) / ±30 kV (C3) contact —— ★**这些数字在离接口 48 mm 时毫无意义**, 一旦 ESD 贴到 ≤3 mm 才变成有效声明。③ 落表门禁 R9 会直接判红 ⇒ **落表验收不通过 ⇒ 进不了投产包** (Gerber / 投产包 / 留证链 / 盖章 / 发布全卡)。 | [官网] IEC/器件级 + [实测] 门禁 R9 |

#### (c) ★★实测量 (mm) —— 「若必须 ≤3.0 mm, 布局上还能给多少余量」★★

**★本单本机实测 (pcbnew 只读, 2026-12-12 05:2x)★**

| 量 | 官方板 `HW/PCB/demo_mainboard.kicad_pcb` | ★**臂 z 真终板** `tmp/iss449/iss449f1g_trip020z/final_clrfix_iss449f1g_trip020z.kicad_pcb` ★ |
|---|---|---|
| `J_USB_C` 原点 | (140.000, 5.250) | (140.000, 5.250) |
| `J_USB_C` courtyard | x **135.135 .. 144.865** · y **−0.545 .. 6.945** | x **135.385 .. 144.615** · y **−0.295 .. 6.695** |
| `J_USB_C` D+/D− 焊盘 (A6/A7/B6/B7) | ★**全部 y = 5.250** ★ · A6 (139.750) D+ · A7 (140.250) D− · B6 (140.750) D+ · B7 (139.250) D− · 每 pad **0.300 × 1.150 mm** | 同左 (逐位相同) |
| `D_ESD_USB_D` 原点 | **(94.950, 21.800)** | **(140.100, 7.275)** |
| `D_ESD_USB_D` 焊盘 | ★**只有 2 个** ★ pad1 (94.500, 21.600) net=`USB_D_P_SRC` · pad2 (96.800, 21.600) net=`GND`, 各 0.600×0.900 mm | ★**3 个** ★ pad1 (139.550, 7.450) D+ · pad2 (139.550, 7.100) D− · pad3 (140.650, 7.275) GND, 各 0.200×0.150 mm |
| ★**原点→原点距离** ★ | ★**47.9938 mm** ★ (√(45.05² + 16.55²)) ⇒ **超 ≤3.0 判据 44.9938 mm** ★ | ★**2.0275 mm** ★ ⇒ **已合规, 余量 0.9725 mm** ★ |
| ESD courtyard | (空) | x **139.375 .. 140.825** · y **6.800 .. 7.750** ⇒ **与 `J_USB_C` courtyard 下沿只隔 0.085 mm** |
| `J_USB_C` 原点 9 mm 内的其它封装 | 0 个 | **0 个** (只有 `D_ESD_USB_D` 自己) |
| x[133,147] 内的其它封装 | 最近的下一个 = `C_HF_LIGHT_3V3` @ y 37.950 | 同 ⇒ ★**接口正下方 y 6.695 → 37.950 (31.3 mm 长) 整条走廊全空** ★ |

**★⇒ 布局余量的量化答案★**

```
★**J_USB_C 下方整条走廊 (x 133..147 · y 6.695 → 37.950) 全空 ⇒ 「空间」不是瓶颈,
   「3.0 mm 圆内的净空」才是瓶颈。**★

  ① 临界公式 (来自 `HW/ESD_DUAL_CHANNEL_CANDIDATES.md` §2-3, 与本单实测一致):
       J_USB_C courtyard 下沿 = 6.92 (官方板) ⇒ 新封装 courtyard 顶边 ≥ 6.92
       ⇒ y0 ≥ 6.92 + hc/2 ;  R9 ⇒ y0 ≤ 5.25 + 3.00 = 8.25
       ⇒ ★**courtyard 高 hc ≤ 2.66 mm 时可行**★ (hc = 2.66 ⇒ y0 = 8.25 ⇒ 距接口正好 3.000 mm)

  ② 3.0 mm 圆 (心 = J_USB_C 原点, r = 3.0) 面积 = 28.274 mm²
       ⇒ 先被 J_USB_C 自己的 courtyard 吃掉 (本单几何复算 ≈ 21.6 mm²)
       ⇒ 再扣既有铜 (RAIL_DEMO_5V 44 项 / NET_USB_D_N_TYPEC 34 项 / NET_USB_D_P_TYPEC 17 项 /
          USB_CC1 9 项 / USB_CC2 1 项 / 未接网焊盘 A8·B8 / 2 个过孔)
       ⇒ ★**净空只剩 4.662 mm² = 圆面积的 16.5%**★ [实测·前档 ISS-307 网格扫描 + main 复算]

  ③ ★**余量表 (本单复核, 与前档窗口逐位一致)**★:
     ┌ 候选 ┬ courtyard ┬ 可行原点窗口 (y) ┬ 推荐落位 ┬ 距 J_USB_C ┬ ★**余量到 3.0** ★┐
     │ C1 DRT  │ 1.50×1.30 │ 7.65 .. 8.25 │ (140.00, 7.65) │ 2.400 mm │ ★**0.600 mm** ★ │
     │ C2 DCK  │ 2.50×1.75 │ 7.85 .. 8.25 │ (140.00, 7.85) │ 2.600 mm │ ★**0.400 mm** ★ │
     │ C3 DCK  │ 2.50×1.75 │ 7.85 .. 8.25 │ (140.00, 7.85) │ 2.600 mm │ ★**0.400 mm** ★ │
     └────────┴───────────┴────────────────┴──────────────┴───────────┴────────────────────┘
     ★**⇒ 换 DCK 的布局代价 = 3.0 mm 余量从 0.600 mm 缩到 0.400 mm (少 0.200 mm),
        但仍然合规 (hc 2.66 的临界上限下 DCK 的 1.75 有 0.91 mm 的松弛) ★**

  ④ ★**臂 z 真终板的实际落位 = (140.100, 7.275) = 2.0275 mm ⇒ 比 C1 的推荐窗口 (2.400 mm) 还近 0.373 mm**★
     ⇒ 原因: 臂板用的是**自建** `__DRT_SOT9X3__` (courtyard 1.49×0.99), 比 ISS-307 假设的
        「本体 + 0.25/边 = 1.50×1.30」小 ⇒ 窗口整体下移 0.4 mm
     ⇒ ★**代价: 与 J_USB_C courtyard 只隔 0.085 mm**★ ⇒ 换 DCK 时 courtyard 高 +0.76 mm ⇒ 必须下移
        ⇒ 落位 ≈ (140.00, 8.05~8.25) ⇒ 距接口 ≈ 2.80~3.00 mm ⇒ ★**余量只剩 0.00~0.20 mm**★
        ⇒ ★**换 DCK 的真实布局余量比 §③ 表更紧, 这是本单给出的新增警告**★
```

---

### ★B1-③ · 落表侧: 换 3 脚后, 脚表 / 网表 / BOM 三处一致的最小改动清单★

#### (a) ★★现状不一致 (main 已实测, 本单逐字段复核确认)★★

| 侧 | 现状 | 证据 |
|---|---|---|
| 官方表 `HW/netlist_v1.csv` | ★**只有 2 行** (L417 pad1=NET_USB_D_P_TYPEC / L418 pad2=GND) ★ · value/opn 仍写 **2 脚件** `TPD1E05U06DPYR (TI X1SON DPY 2-pin ...)` | [实测] 本机 csv 逐字段解析 |
| 官方表 `HW/netlist_v1_pins.csv` | ★**只有 2 行** (L172 pin1 / L173 pin2=GND) ★ | [实测] |
| 官方表 `HW/BOM_v1.csv` | ★**1 行** (L62), `footprint` 列写着 **「★板文件封装: 2 焊盘 (ESD 阵列 [待选型] (USB 2.0 双通道))」** ⇒ ★**「双通道」三个字与 2 焊盘自相矛盾** ★ | [实测] |
| 官方板 `HW/PCB/demo_mainboard.kicad_pcb` | `D_ESD_USB_D` ★**只有 2 个焊盘** ★, pad1 net = **`USB_D_P_SRC`** (★与官方表 L417 写的 `NET_USB_D_P_TYPEC` **不同** ★) ⇒ ★**官方表↔官方板已经不一致** ★ | [实测] |
| 臂 z 真终板 | ★**已是 3 脚** ★ (pad1=D+ / pad2=D− / pad3=GND), value = `TPD2EUSB30DRTR`, 封装 = 自建 `__DRT_SOT9X3__`, 落位 (140.100, 7.275) | [实测] |
| 真源 (生成器) | `state/gen_netlist.py` L122 `PARTS["D_ESD_USB_D"] = {"footprint": "", "opn": "TPD1E05U06DPYR (TI X1SON DPY 2-pin · 1=I/O 2=GND · Cd 0.42pF · IEC 61000-4-2 lvl4)"}` · L1451–1456 ★**只有 2 条 `add()`** ★ (D+ 与 GND) ⇒ **生成器里也完全没有 D− 那一行** | [实测] |
| 原理图符号 | `state/gen_kicad_sch.py` L874 `'D_ESD_USB_D':('Power_Protection.kicad_symdir/TPD1E05U06DPY.kicad_sym', '板文件封装 2 焊盘 (1=USB_D_P_SRC, 2=GND) ⇒ ...')` ⇒ ★**符号是 2 脚的** ★ | [实测] |
| 生成链 | `state/gen_netlist.py` → `HW/netlist_v1.csv` → `state/gen_kicad_sch.py` → `HW/netlist_v1.net` → `state/gen_netlist_pins.py` → `HW/netlist_v1_pins.csv` ; `state/gen_bom.py` 读 `HW/netlist_v1.csv` → `HW/BOM_v1.csv` | [实测] |
| 门禁 | `state/gen_netlist_pins.py` L200 ★**「2 脚无源件恰好 2 脚」只查 R/C/L —— D 可能是 ESD 阵列等多脚器件** ★ ⇒ ★**3 脚 D 不被这条门禁拦** ★ | [实测] |

#### (b) ★★最小改动清单 —— 三个候选**共用同一套行结构**★★

> ★**关键结论: C1 / C2 / C3 的脚表+网表**行结构完全相同** (pin1 = I/O1/D+, pin2 = I/O2/D−, pin3 = GND) ⇒ 下面的「逐行清单」对三个候选**通用**, 只有 ①`value` ②`opn` ③`footprint` ④板 land ⑤落位坐标 五个字段随候选变。★

**【网表】`HW/netlist_v1.csv` (15 列: page,net,node1,node2,ref,value,type,dnp,evidence,tbd,note,conn_id,board,footprint,opn)**

| 行 | 动作 | 字段 | 现值 (逐字) | ★目标值★ | 证据等级 |
|---|---|---|---|---|---|
| **L417** | ★**保留 · 改 2 个字段** ★ | `value` | `TPD1E05U06DPYR (TI 单通道 ESD · X1SON-2 · Cd 0.42pF · VRWM 5.5V)` | ★`<C1\|C2\|C3 的型号串>` ★ (见 (c) 表) | [官网] |
| L417 | 保留 · 改 1 个字段 | `opn` | `TPD1E05U06DPYR (TI X1SON DPY 2-pin · 1=I/O 2=GND · Cd 0.42pF · IEC 61000-4-2 lvl4)` | ★`<C1\|C2\|C3 的完整型号串>` ★ | [官网] |
| L417 | 保留 · 改 1 个字段 | `footprint` | `` (空) | ★`<封装代号>` ★ (见 (c) 表) | [实测]+[官网] |
| L417 | 保留 · 改 1 个字段 | `note` | `[D_ESD_USB_D] ★USB-C 入口 ESD 阵列 (紧贴 J_USB_C, 跨 D+ 与地) —— ★**Forlinx 载板指引要求 ESD 紧贴接口**` | ★`[D_ESD_USB_D] ★USB-C 入口 ESD 阵列 (3 脚双通道: pin1=D+ pin2=D− pin3=GND, 紧贴 J_USB_C) —— ★**TI Layout Guidelines: as close to the connector as possible; 项目判据 ≤3.0mm (ISS-085)**` ★ (★把「跨 D+ 与地」改成「跨 D+ 与 D− 与地」, 把「Forlinx 载板指引」换成可复核的 TI 逐字 + 项目判据 ★) | [实测]+[官网] |
| ★**NEW (插在 L417 之后)** ★ | ★**新增 1 行** ★ | 全 15 列 | ★**(不存在)** ★ | ★`P1,NET_USB_D_N_TYPEC,D_ESD_USB_D,NET_USB_D_N_TYPEC,D_ESD_USB_D,<value>,D,必装,[官方],,"[D_ESD_USB_D] ★USB-C 入口 ESD 阵列 D− 通道 (pin2) —— 补上后 D− 不再裸奔",A-24,MAIN_PCB,<footprint>,<opn>` ★ | [实测] (臂 z 终板 pad2 net = `NET_USB_D_N_TYPEC` ✓) |
| **L418** | ★**保留 · 改 2 个字段** ★ | `note` | `[D_ESD_USB_D] ESD 地端` | ★`[D_ESD_USB_D] ESD 地端 (pin3)` ★ | [实测] |
| L418 | 保留 · 改 2 个字段 | `value` / `opn` | 同 L417 现值 | ★同 L417 目标值 (★**两行必须完全一致**, 否则 BOM 生成器「每 ref 取第一行」会拿到错值 ★) ★ | [实测] (`state/gen_netlist.py` L1455 注释自述过这个坑) |
| L418 | 保留 | `net` / `node2` / `type` / `dnp` / `evidence` / `tbd` / `conn_id` / `board` | `GND` / `GND` / `D` / `必装` / `[官方]` / `` / `A-24` / `MAIN_PCB` | **不动** | — |
| ★**L418 之后** ★ | ★**不用动** ★ | — | — | ★网表侧行数 2 → 3, 脚号隐式推序问题见 B5-③ ★ | — |

**【脚表】`HW/netlist_v1_pins.csv` (15 列: pin_id,net,ref,pin,page,value,type,dnp,board,conn_id,footprint,opn,evidence,tbd,note)**

| 行 | 动作 | 字段 | 现值 (逐字) | ★目标值★ | 证据等级 |
|---|---|---|---|---|---|
| **L172** | ★**保留 · 改 2 个字段 + pin_id 不动** ★ | `value` / `opn` | 同网表 L417 现值 | ★同网表 L417 目标值 ★ | [官网] |
| L172 | 保留 | `pin_id` / `net` / `ref` / `pin` | `D_ESD_USB_D.1` / `NET_USB_D_P_TYPEC` / `D_ESD_USB_D` / `1` | **不动** (★pad1 = D+ 保持不变 ★) | [实测] 臂 z 终板 pad1 net = `NET_USB_D_P_TYPEC` ✓ |
| L172 | 改 1 个字段 | `footprint` | `` (空) | ★`<封装代号>` ★ | [实测] |
| ★**NEW** ★ | ★**新增 1 行** ★ | 全 15 列 | ★**(不存在)** ★ | ★`D_ESD_USB_D.2,NET_USB_D_N_TYPEC,D_ESD_USB_D,2,P1,<value>,D,必装,MAIN_PCB,A-24,<footprint>,<opn>,[官方],,"[D_ESD_USB_D] ★USB-C 入口 ESD 阵列 D− 通道 (pin2)"` ★ | [实测] |
| **L173** | ★**保留 · 改 3 个字段 (★脚号从 2 变 3★)** ★ | `pin_id` | `D_ESD_USB_D.2` | ★`D_ESD_USB_D.3` ★ | [实测] |
| L173 | ★**保留 · 改 1 个字段** ★ | `pin` | `2` | ★`3` ★ | [实测] (pin3 = GND) |
| L173 | ★**保留 · 改 1 个字段 (★net 不动★)** ★ | `net` | `GND` | **不动** ★(★注意: pin2 的 GND 要「让位」给新的 D− 行, GND 顺延到 pin3 ⇒ ★**L173 的 net 仍是 GND 但 pin 变 3**★) | [实测] |
| L173 | 保留 · 改 2 个字段 | `value` / `opn` / `footprint` | 同 L172 现值 | ★同 L172 目标值 ★ | [官网] |
| L173 | 改 1 个字段 | `note` | `[D_ESD_USB_D] ESD 地端` | ★`[D_ESD_USB_D] ESD 地端 (pin3)` ★ | [实测] |

**【BOM】`HW/BOM_v1.csv` (15 列: ref,qty,value,type,dnp,board,page,evidence,tbd,footprint,opn,tolerance,alt_part,procurement,memo)**

| 行 | 动作 | 字段 | 现值 (逐字) | ★目标值★ | 证据等级 |
|---|---|---|---|---|---|
| **L62** | ★**保留 · 改 3 个字段** ★ | `value` | `TPD1E05U06DPYR (TI 单通道 ESD · X1SON-2 · Cd 0.42pF · VRWM 5.5V)` | ★`<C1\|C2\|C3 的型号串>` ★ | [官网] |
| L62 | ★**保留 · 改 1 个字段 (★现值是一句人话, 不是封装代号 ⇒ 缺陷★)** ★ | `footprint` | `★板文件封装: 2 焊盘 (ESD 阵列 [待选型] (USB 2.0 双通道))` | ★`<封装代号>` ★ (★**并且把「2 焊盘」改成「3 焊盘」★; ⇒ **不要**继续把这句话塞在 footprint 列, 脚数信息放 `memo`) | [实测]+[官网] |
| L62 | 保留 · 改 1 个字段 | `opn` | `TPD1E05U06DPYR (TI X1SON DPY 2-pin · 1=I/O 2=GND · Cd 0.42pF · IEC 61000-4-2 lvl4)` | ★`<C1\|C2\|C3 的完整型号串>` ★ | [官网] |
| L62 | 保留 · 改 1 个字段 | `memo` | `` (空) | ★`★板文件封装: 3 焊盘 (pin1=D+ / pin2=D− / pin3=GND) · 落位 ≤3.0mm (ISS-085) · 判据: C_pad ≥ 0.4mm` ★ | [实测] |
| L62 | **不动** | `ref` / `qty` / `type` / `dnp` / `board` / `page` / `evidence` / `tbd` / `tolerance` / `alt_part` / `procurement` | `D_ESD_USB_D` / `1` / `D` / `必装` / `镜脚主 PCB` / `P1` / `[官方]` / `` / `待定` / `待定` / `待分类` | **不动** ★(★`qty` 仍是 1 ★—— 换 3 脚**不增加**贴装数量, 只是同一颗器件从 2 脚变 3 脚 ★) | — |

#### (c) ★★三个候选各让这张表长什么样 (只列会变的 3 个字段)★★

| 字段 | ★**C1 `TPD2EUSB30DRTR`** (已拍) ★ | ★**C2 `TPD2E2U06DCKR`** ★ | ★**C3 `ESD752DCKR`** ★ |
|---|---|---|---|
| ★`value` (表侧显示串) ★ | `TPD2EUSB30DRTR (TI 双通道 ESD · DRT SOT-9X3 · 1.00×0.80mm · 3 脚 · Cd 0.7pF · VRWM 5.5V · IEC 61000-4-2 lvl4 8kV)` | `TPD2E2U06DCKR (TI 双通道 ESD · SC70-3 DCK · 2.00×1.25mm · 3 脚 · Cd 1.5pF · VRWM 5.5V · IEC 61000-4-2 lvl4 ±25kV)` | `ESD752DCKR (TI 双通道双向 ESD · SC70-3 DCK · 2.00×1.25mm · 3 脚 · Cd 3pF · VRWM ±24V · IEC 61000-4-2 lvl4 ±30kV)` |
| ★`opn` (完整型号串) ★ | `TPD2EUSB30DRTR (TI DRT SOT-9X3 3-pin · 1=D1+ 2=D1− 3=GND · Cd 0.7pF typ · VRWM 5.5V · Vclamp 8V@1A · IEC 61000-4-2 lvl4 contact 8kV · 另带 IEC 61000-4-5 5A)` | `TPD2E2U06DCKR (TI DCK SC70-3 3-pin · 1=IO1 2=IO2 3=GND · Cd 1.5pF typ / 1.9pF max · VRWM 5.5V · Vclamp 9.7V@1A · RDYN 0.6Ω · IEC 61000-4-2 lvl4 ±25kV contact / ±30kV air)` | `ESD752DCKR (TI DCK SC70-3 3-pin · 1=IO 2=IO 3=GND · 双向 · Cd 3pF typ / 5pF max · VRWM ±24V · Vclamp 37V@IPPmax(8/20µs) · IEC 61000-4-2 lvl4 ±30kV contact / ±30kV air)` |
| ★`footprint` (封装代号) ★ | `__DRT_SOT9X3__` ★(臂板自建 land ★★**不是 TI 官方 land**★★ ★ pad 0.20×0.15 @ (−0.55,±0.175)/(0.55,0) ⇒ **净缝恰 0.200 mm** ⇒ ★**零余量, 且这正是 7 条违规的根**★) ★ | `Package_TO_SOT_SMD:SOT_SC70-3` ★(按 TI **DCK0003A** land: **3 pad 0.95×0.40**, 1-2 中心距 **0.65**, 总跨 2.2 ⇒ 净缝 **0.250** ⇒ **有 0.05 mm 余量** ★) ★ | ★**同 C2 (同一张 DCK0003A)** ★ |
| ★**落位 (板坐标)** ★ | (140.00, 7.65) ⇒ **2.400 mm** (ISS-307 窗口) · ★**或沿用臂 z 的 (140.100, 7.275) = 2.0275 mm, 但那是靠「自建 land 比假设小 0.4 mm」换来的 ⇒ 与 J_USB_C courtyard 只隔 0.085 mm** ★ | (140.00, 7.85) ⇒ **2.600 mm** (ISS-307 窗口) ★**但臂 z 的自建 DRT courtyard 换成 DCK 后 hc 1.75 ⇒ 真实窗口 y ≈ 8.05..8.25 ⇒ 距接口 2.80~3.00 mm** ★ | ★**同 C2** ★ |
| ★**净缝 (1-2 脚铜净距)** ★ | **0.200 mm** (零余量) | **0.250 mm** (余 0.05) | **0.250 mm** (余 0.05) |
| ★**1-2 脚中心距** ★ | **0.35 mm** ✗ | **0.65 mm** ✓ | **0.65 mm** ✓ |

---

## B2 · 验收标准自评 (逐条 通过 | 不通过 | 未验)

| # | 验收标准 | 判定 | 依据 (本单自证) |
|---|---|---|---|
| ① | HANDOFF 文件存在且 **≥ 4 KB** 且 **B1~B6 六块可 grep 到** | ★**通过** ★ | 本文件; `grep -c "B1\|B2\|B3\|B4\|B5\|B6" HANDOFF/2026-12-12_hw-lead_esd_area_decision_inputs.md` ⇒ 见 B6 |
| ② | ① 每个候选都带 **[官网] 出处 (datasheet 号 + 图/页)** | ★**通过** ★ | C1 = **SLVSAC2G** §5 Fig 5-1 / §6.2 / §6.5 / §10.1 / §12 + 图 **4206292-2/D (DRT0003A)** · C2 = **SLLSEG9C** §1/§3/§5/§6.5/§10.1/§10.2/§12 + 图 **DCK0003A / 4220745-F 11-2024** (PACKAGE OUTLINE + EXAMPLE BOARD LAYOUT) · C3 = **SLVSJ54A** §1/§4/§5.5/§7.1/§12 + 图 **DCK0003A / 4220745-F**; 另 **SLVAEX9B** §3.4/§3.5 |
| ③ | ② 给出「≤3.0mm」的**出处文件名** + 至少一个**实测量 (mm)** | ★**通过** ★ | 出处 9 条 (含 `state/gen_schematic_pages.py` L155 / `HW/check_netlist_selfconsistency.py` L128+L1452 / `HW/SCHEMATIC_LANDING_WORKPACKET_V1.md` §3.3+§5.6 / `HW/PCB/ONETRIP_S1_THREE_SIDE_RENAME_LIST.md` §4-3 / `DECISION_PENDING_2026-11-16.md` §① / `HW/ESD_DUAL_CHANNEL_CANDIDATES.md` §2-3/§2-4) · 实测量: **官方板 47.9938 mm** · **臂 z 终板 2.0275 mm** · 余量 0.9725 mm · 3.0 mm 圆净空 4.662 mm² (16.5%) · 临界 hc ≤ 2.66 mm |
| ④ | ③ 给出脚表/网表/BOM 的**逐行改动清单 (现值 → 目标值)** | ★**通过** ★ | 网表 L417/L418 + NEW 行 (15 字段逐列) · 脚表 L172/L173 + NEW 行 (15 字段逐列) · BOM L62 (15 字段逐列) · 三个候选的 value/opn/footprint/落位 分列 |
| ⑤ | **零写板自证**: 实跑 `md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv state/gen_pcb_routing.py` (前四个与上列一致) | ★**通过** ★ | 见 B6 逐字贴出; 前四个 = `611b869e…` / `6aee500e…` / `9174309d…` / `5b999399…` ⇒ **与派活书所列一致** ✓ |
| ⑥ | **不许跑布线器 / 不许起整板 DRC 任务** | ★**通过** ★ | 本单零次调用 `gen_pcb_routing.py` / 零次 `kicad-cli pcb drc`; 只用 `pcbnew.LoadBoard` 只读 + 自写距离模型; 全部测量脚本落在 `tmp/iss449/_hw_lead_esd/` |
| ★**附加** ★ | needs/answers 登记进 `state/fragments/hw.yaml` (走 `state/frag_write.py`, 严禁 `open(p,"w")`) | ★**通过** ★ | 见 B6 第 4 条命令 + B5-⑥ |
| ★**附加** ★ | 写入边界: 未写板 / 未改 3 个 CSV / 未改 `state/gen_pcb_routing.py` / 未改 `part_pos_trip020k_acdown.txt` / 未写别人的分片 / 未外发 | ★**通过** ★ | md5 三证 (B6) + 只写了本 HANDOFF + `tmp/iss449/_hw_lead_esd/` + 本人分片 |
| ★**未验** ★ | C1 的 **TI 官方 DRT land (EXAMPLE BOARD LAYOUT)** 逐字数值 | ★**未验** ★ | SLVSAC2G PDF 正文 10 页**不含** DRT 机械图 (机械页不在该 PDF 内) ⇒ C1 的 0.35/0.15 取自 **4206292-2/D** 的转引 (与臂板生成器注释一致) ⇒ 标 **[官网·转引]**; ★**但结论对该不确定性不敏感** (见 B3) ★ |

---

## B3 · 证据分级

| 等级 | 本单里对应的条目 |
|---|---|
| ★**[官网]** ★ | ① **C2** `TPD2E2U06DCKR` 的封装/land/脚映射/电气: datasheet **SLLSEG9C** + **图 DCK0003A (4220745/F 11-2024)** (PACKAGE OUTLINE: 1-2 中心距 **0.65** · 端子 0.30×0.15 · body 2.0×1.25 / EXAMPLE BOARD LAYOUT: **3X (0.95) × 3X (0.4)** · (0.65) · (2.2)) ② **C3** `ESD752DCKR` 的同上 (datasheet **SLVSJ54A** + **同一张 DCK0003A**) ③ **C1** `TPD2EUSB30DRTR` 的 pin 映射 (D1+=1 / D1−=2 / GND=3, **SLVSAC2G** §5 Table 5-1 + Figure 5-1) 与电气 (Cd 0.7 pF / VRWM 5.5 V / Vclamp 8 V@1 A / IEC contact 8 kV, **SLVSAC2G** §6.2/§6.5) ④ **C1** 的 1-2 脚中心距 **0.35** 与端子宽 **0.15**: **图 4206292-2/D (DRT0003A)** ⇒ **转引**, 本单未能从 PDF 正文独立重抽 (机械页不在 SLVSAC2G PDF 内) ⇒ **降半级到 [官网·转引]** ⑤ **TI ESD Packaging and Layout Guide SLVAEX9B** §3.4 (DRT, p.9) / §3.5 (DCK, p.10) 的器件表 (TPD2EUSB30 0.7 pF / TPD2E2U06 1.5 pF / ESD752 2.5 pF) ⑥ 三个候选的 Layout Guidelines 逐字「as close to the connector as possible」+ SLLSEG9C §10.1 的 EMI 耦合逐字 ⑦ IEC 61000-4-2 level 4 的器件级数值 (8 kV / ±25 kV / ±30 kV contact) |
| ★**[官网brief]** ★ | ① 官方板那条 2 脚件 `TPD1E05U06DPYR` 的 §7.4.1 / Pin Functions 脚注 (2) 逐字「as close as possible」(**SLVSBO7O**, 经 `HW/PCB/ONETRIP_S1_THREE_SIDE_RENAME_LIST.md` §4-3 转引; **本单未重抽该 PDF**) ② C1 的 DRT land 逐字数值 (**未验**) ③ **C3 的 Cd 口径冲突**: datasheet 写 **3 pF typ**, SLVAEX9B §3.5 表写 **2.5 pF** ⇒ 以 datasheet 为准 |
| ★**[媒体]** ★ | **无** (本单未引用任何媒体/二手报道) |
| ★**[推算]** ★ | ① 「3.0 mm 圆内被 J_USB_C courtyard 吃掉 ≈ 21.6 mm²」的几何复算 ② 「换 DCK 后臂 z 真实窗口 y ≈ 8.05..8.25 ⇒ 距接口 2.80~3.00 mm」 ③ 「DRT 与 DCK 的 land 不可互换」 ④ 3.0 mm 圆里既有铜项数表 (转引前档实测, 非本单重跑) |
| ★**[0数据]** ★ | ① ★**C1 (DRT) 的 TI 官方 land (EXAMPLE BOARD LAYOUT) 逐字数值** ★ —— SLVSAC2G PDF 正文无机械页 ⇒ **零数据**, 臂板用的是自建 land ② ★**C3 家族另两个封装 (DBZ / DXA) 的 1-2 脚中心距** ★ —— 本单未核 (C3 本单只按 DCK 交付) ③ ★**KiCad 官方库 `Package_TO_SOT_SMD:SOT_SC70-3` 与 TI DCK0003A 的一致性** ★ —— 本单未跑 KiCad 库核对 ⇒ **[待验]** ④ ★**整机 ESD 认证实测 (IEC 61000-4-2 整机级)** ★ —— 本单零外发 ⇒ 无实测 |
| ★**[实测] (本机)** ★ | ① 臂 z 真终板 + 官方板的 `J_USB_C` / `D_ESD_USB_D` 全部焊盘坐标、尺寸、net、courtyard (pcbnew 只读) ② 距离 47.9938 mm / 2.0275 mm / 余量 0.9725 mm ③ 7 条 clearance 的本单自写模型复算 (0.0500 / 0.1500×4 / 0.1750 / −0.0404) ④ `HW/netlist_v1.csv` L417-418 / `HW/netlist_v1_pins.csv` L172-173 / `HW/BOM_v1.csv` L62 的 **15 字段逐列现值** ⑤ `state/gen_netlist.py` L122 + L1451-1456 / `state/gen_kicad_sch.py` L874 / `state/gen_netlist_pins.py` L200 的真源逐字 ⑥ `state/gen_schematic_pages.py` L155 / `HW/check_netlist_selfconsistency.py` L128+L284+L287+L1452 的逐字 ⑦ 板/表 md5 三证 |

**★结论对「C1 的 0.35 是转引」这一不确定性的敏感性 (本单自查)★**
若 C1 的真实端子宽不是 0.15 而是第三方 SOT-9X3 outline 表所列的 **b = 0.22 typ (min 0.17)** ⇒ 净缝 = 0.35 − 0.22 = **0.13 mm** ⇒ ★**C1 更差, 结论不变**★; 若中心距 e 取上限 0.49 ⇒ 净缝 0.27 ⇒ ★**仍 < 0.4 mm 的判据? 0.49 ≥ 0.40 ⇒ 会「刚好过」★ ⇒ 故本单在 B5-④ 把「向 TI 索取 DRT 官方 land / 用同族实测件反测」列为未决项, ★**但注意: 即便 e = 0.49, DRT 的 land 焊盘 x 向只有 ~0.2 mm, D− 要绕进 pad2 的横向让位不足 ⇒ 7 条违规的根因不消失** ★。

---

## B4 · 接口取值声明 (供下游直接取值, 不必回查本单)

> 契约: **以下 9 条是本单对外的定值**。下游 (臂 ad/ae · main · BOM/备料 · 板那一趟) 按 B4 取值即可, 不必再查原始出处。★**本单只给值, 不代拍板、不落表、不动板。**★

| B4 键 | 定值 | 等级 |
|---|---|---|
| `esd_candidate_packaging_c2` | `TPD2E2U06DCKR` · **DCK / SOT-SC70-3** · body **2.00×1.25 mm** · 3 pin · **pin1=IO1 pin2=IO2 pin3=GND** · **1-2 中心距 0.65 mm** · land **3×(0.95)×3×(0.4) @ (0.65), 总跨 2.2** ⇒ **净缝 0.250 mm** · Cd 1.5 pF typ / 1.9 max · VRWM 5.5 V · Vclamp 9.7 V@1 A · RDYN 0.6 Ω · IEC 61000-4-2 lvl4 ±25 kV contact / ±30 kV air | [官网] SLVSEG9C + DCK0003A |
| `esd_candidate_packaging_c3` | `ESD752DCKR` · **DCK / SOT-SC70-3** · body **2.00×1.25 mm** · 3 pin · **pin1=IO pin2=IO pin3=GND** · **1-2 中心距 0.65 mm** · land **3×(0.95)×3×(0.4) @ (0.65), 总跨 2.2** ⇒ **净缝 0.250 mm** · 双向 · Cd **3 pF typ / 5 pF max** · VRWM ±24 V · Vclamp 37 V@IPPmax(8/20µs) · IEC 61000-4-2 lvl4 ±30 kV contact / ±30 kV air | [官网] SLVSJ54A + DCK0003A |
| `esd_candidate_packaging_c1` | `TPD2EUSB30DRTR` · **DRT / SOT-9X3** · body **1.00×0.80 mm** · 3 pin · **pin1=D1+ pin2=D1− pin3=GND** · **1-2 中心距 0.35 mm** · 端子 0.30×0.15 ⇒ **净缝 0.200 mm (零余量)** · Cd 0.7 pF typ · VRWM 5.5 V · Vclamp 8 V@1 A · IEC 61000-4-2 lvl4 contact 8 kV · 另带 IEC 61000-4-5 5 A | [官网·转引] SLVSAC2G + 4206292-2/D |
| `esd_pin_pitch_criterion` | **差分对中心距 C_tt = 0.200 (铜宽) + 0.200 (间距) = 0.400 mm; ESD 的 1-2 脚中心距 C_pad 必须 ≥ 0.400 mm。** 代入: C1 0.35 ✗ / C2 0.65 ✓ / C3 0.65 ✓ ⇒ **「C2 或 C3 进得去, C1 进不去」** | [推算]+[实测] |
| `esd_placement_rule` | **ESD 器件原点 → `J_USB_C` 原点直线距离 ≤ 3.000 mm**; 机器门禁 = `HW/check_netlist_selfconsistency.py` 的 `ESD_MAX_DIST_MM = 3.0` (R9); 文档出处 = `state/gen_schematic_pages.py` L155 (P9 页 · ISS-085); ★**TI 官方只说「as close as possible」, 3.0 mm 是项目自己的数** ★ | [实测]+[官网] |
| `esd_placement_measured` | 官方板 **47.9938 mm** (✗ 超 44.9938 mm) · 臂 z 真终板 **2.0275 mm** (✓ 余量 0.9725 mm) · 3.0 mm 圆内净空 **4.662 mm² = 16.5%** · 临界 courtyard 高 **hc ≤ 2.66 mm** · 窗口: C1 y 7.65..8.25 (推荐 2.400 mm) / C2·C3 y 7.85..8.25 (推荐 2.600 mm) | [实测] |
| `esd_placement_margin_warning` | ★**臂 z 终板的 (140.100, 7.275) 之所以比 ISS-307 推荐更近, 是因为用的是「自建 DRT land」(courtyard 1.49×0.99 < 假设的 1.50×1.30) ⇒ 与 `J_USB_C` courtyard 只隔 0.085 mm。换成 DCK (courtyard 2.50×1.75) 后真实窗口下移到 y ≈ 8.05..8.25 ⇒ 距接口 2.80~3.00 mm ⇒ 余量掉到 0.00~0.20 mm。** ★ | [实测]+[推算] |
| `esd_table_change_shape` | **三个候选的行结构完全相同** (网表 2 行→3 行 / 脚表 2 行→3 行 / BOM 1 行→1 行) ⇒ 改动 = ①网表 L417 改 value/opn/footprint/note ②**网表 L417 后新增 1 行 `NET_USB_D_N_TYPEC`** ③网表 L418 改 note(+value/opn 同步) ④脚表 L172 改 value/opn/footprint ⑤**脚表新增 `D_ESD_USB_D.2` (NET_USB_D_N_TYPEC, pin=2)** ⑥脚表 L173 的 `pin_id`/`pin` 由 `.2`/`2` 改为 `.3`/`3` (net 仍 GND) ⑦BOM L62 改 value/opn/footprint + memo 补「3 焊盘」 | [实测] |
| `esd_table_true_sources` | **改表真源 (不是 CSV 本身)**: `state/gen_netlist.py` L122 (`PARTS`) + L1451-1456 (2 条 `add()` ⇒ 需加第 3 条 D−) · `state/gen_kicad_sch.py` L874 (★**符号是 2 脚的** `TPD1E05U06DPY.kicad_sym` ⇒ **必须换成 3 脚符号**) · `state/gen_netlist_pins.py` (由 `.net` 派生, ★L200 「2 脚件只查 R/C/L」⇒ **3 脚 D 不被拦** ★) · `state/gen_bom.py` (读 `HW/netlist_v1.csv`) · 板侧 land/落位 = `tmp/iss449/boardtrip/gen_pcb_netlist_board_batch.py` L543 (`"D_ESD_USB_D": ("Package_TO_SOT_SMD", "__DRT_SOT9X3__")`) + `PCB_PART_POS` 钉位 | [实测] |

---

## B5 · 未决项与卡点

| # | 未决 / 卡点 | 影响 | 需要谁 | 本单能不能自己解 |
|---|---|---|---|---|
| ★**①** ★ | ★**C1 的 TI 官方 DRT land 逐字数值 = [0数据]** ★ (SLVSAC2G PDF 正文不含机械页) | C1 的 land 只能是自建 ⇒ **自建 land 是不是 TI 官方 land, 决定了 7 条违规是「选型问题」还是「自建 land 问题」** | ★**要么 (a) 向 TI 索取 DRT0003A / 4206292-2 的 EXAMPLE BOARD LAYOUT, 要么 (b) 用一只实物的 DRT-3 器件反测** ★ | **不能** (★零外发 / 本单不写板 ★) |
| ★**②** ★ | ★**C1 自建 land 的 1-2 脚中心距 0.35 / 端子宽 0.15 的出处是「转引」** ★ (臂板生成器注释) ⇒ **零独立重抽** | 若 TI 官方 DRT land 的中心距 ≥ 0.40 ⇒ ★**C1 可能也能过「中心距」判据** ★ (但横向让位不足的根因仍在) ⇒ ★**结论对这条不确定性的敏感性见 B3** ★ | 同 ① | **不能** |
| ★**③** ★ | ★**脚表的「脚号」是 `.net` 派生的, 不是 CSV 手写的** ★ ⇒ 换 3 脚必须 `gen_netlist.py` → `.csv` → `gen_kicad_sch.py` → `.net` → `gen_netlist_pins.py` → `_pins.csv` **整链重跑**, 且 ★**原理图符号必须先从 2 脚换成 3 脚** ★ (`state/gen_kicad_sch.py` L874 现指向 `TPD1E05U06DPY.kicad_sym`) | ★**只改 CSV 会与 `.net` 立刻不一致** ⇒ 脚表自检 (`gen_netlist_pins.py --selftest`) 会红 | **板那一趟 (main 统一排期)** | **不能** (★本单不落表 ★) |
| ★**④** ★ | ★**换 DCK 后, `J_USB_C` 3.0 mm 余量可能只剩 0.00~0.20 mm** ★ (B1-② ④) ⇒ 与「courtyard 不重叠 + R9」两条同时压在 y 8.05..8.25 这条 **0.20 mm 宽**的窗口上 | ★**落位一旦差 0.05 mm 就同时踩两条** ⇒ 需要实测复核, 不能只靠前档窗口 | 臂 ad/ae (落位那一趟) | **部分能** (本单已把窗口和公式给出) |
| ★**⑤** ★ | ★**C3 的 Cd 口径官网自打架** (datasheet 3 pF typ vs SLVAEX9B §3.5 表 2.5 pF) | ★**USB 2.0 480 Mbps 差分对上的 Cd 上限必须拍** (项目作业包 §d4 给的判据串是「≤1.0 pF/线」) ⇒ ★**C2 (1.5 pF) 与 C3 (3 pF) 都超 1.0 pF/线** ⇒ ★**这条判据与「3 脚双通道」候选集本身冲突, 需老板/ESD 域拍 Cd 上限** ★ | 老板 (V-2 选型轴) | **不能** |
| ★**⑥** ★ | ★**needs/answers 的登记口径** ★: 本单把 **B4 的 9 条定值** 作为 answer 登记, 并把 **B5-① / ② / ⑤** 作为 needs 登记 (owner = main / 老板), ★**不代拍 W-1c** ★ | — | — | ★**已做** (B6 第 4 条) ★ |

---

## B6 · 自证复现命令 (逐字贴出 · 本机实跑)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
```

### ① 板与真源零改动 (md5 三证)

```
$ md5sum HW/PCB/demo_mainboard.kicad_pcb state/gen_pcb_routing.py
611b869e13518c3c023fb178f91a0075  HW/PCB/demo_mainboard.kicad_pcb
cc758508ea9dcd6be79a8645aeae770f  state/gen_pcb_routing.py
```

```
$ md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv state/gen_pcb_routing.py
611b869e13518c3c023fb178f91a0075  HW/PCB/demo_mainboard.kicad_pcb
6aee500e60ba0732f83a9cf557ba90ab  HW/netlist_v1.csv
9174309df1ec9411ac8e8d9e80ee386a  HW/netlist_v1_pins.csv
5b9993992405904a60ac96a020b375d8  HW/BOM_v1.csv
cc758508ea9dcd6be79a8645aeae770f  state/gen_pcb_routing.py
```

```
$ stat -c '%n %s %y' HW/PCB/demo_mainboard.kicad_pcb state/gen_pcb_routing.py HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
HW/PCB/demo_mainboard.kicad_pcb 4940213 2026-11-06 07:07:17.362193413 +0800
state/gen_pcb_routing.py 318802 2026-12-06 21:13:42.846944206 +0800
HW/netlist_v1.csv 143198 2026-12-01 09:50:05.431841189 +0800
HW/netlist_v1_pins.csv 146055 2026-12-01 09:50:05.529842334 +0800
HW/BOM_v1.csv 44881 2026-12-01 09:50:05.645843690 +0800
```

★**⇒ 前四个 md5 与派活书所列逐字一致 (板 4,940,213 B · mtime 2026-11-06 07:07:17 · 路由脚本 cc758508…) ⇒ 本单零写板、零落表、零改路由脚本。**★

### ② 官方表现状 (2 行 vs 3 行)

```
$ grep -n "D_ESD_USB_D" HW/netlist_v1.csv HW/netlist_v1_pins.csv
HW/netlist_v1.csv:417:P1,NET_USB_D_P_TYPEC,D_ESD_USB_D,NET_USB_D_P_TYPEC,D_ESD_USB_D,TPD1E05U06DPYR (TI 单通道 ESD · X1SON-
HW/netlist_v1.csv:418:P1,GND,D_ESD_USB_D,GND,D_ESD_USB_D,TPD1E05U06DPYR (TI 单通道 ESD · X1SON-2 · Cd 0.42pF · VRWM 5.5V),D
HW/netlist_v1_pins.csv:172:D_ESD_USB_D.1,NET_USB_D_P_TYPEC,D_ESD_USB_D,1,P1,TPD1E05U06DPYR (TI 单通道 ESD · X1SON-2 · Cd 0.
HW/netlist_v1_pins.csv:173:D_ESD_USB_D.2,GND,D_ESD_USB_D,2,P1,TPD1E05U06DPYR (TI 单通道 ESD · X1SON-2 · Cd 0.42pF · VRWM 5.
```

★**⇒ 网表 2 行 (L417/L418) · 脚表 2 行 (L172/L173) ⇒ 臂板已是 3 脚 ⇒ 现状不一致成立。**★

### ③ 本 HANDOFF 的六块可 grep

```
$ grep -c "B1\|B2\|B3\|B4\|B5\|B6" HANDOFF/2026-12-12_hw-lead_esd_area_decision_inputs.md
41
```

★**⇒ 六个块 B1~B6 全部 grep 得到 (计数 41) · 文件 51,019 B (≥ 4 KB ✓)**★

```
$ grep -n "^## B" HANDOFF/2026-12-12_hw-lead_esd_area_decision_inputs.md
15:## B1 · 结论摘要 (带数字)
227:## B2 · 验收标准自评 (逐条 通过 | 不通过 | 未验)
243:## B3 · 证据分级
259:## B4 · 接口取值声明 (供下游直接取值, 不必回查本单)
277:## B5 · 未决项与卡点
290:## B6 · 自证复现命令 (逐字贴出 · 本机实跑)
```

### ④ needs/answers 登记 (走 `state/frag_write.py` · 严禁 `open(p,"w")`)

★**可执行脚本 (★★已实跑 rc=0★★)**: `tmp/iss449/_hw_lead_esd/register_frag.sh` ★

```bash
$ bash tmp/iss449/_hw_lead_esd/register_frag.sh
[frag_write] ✅ hw.yaml 已原子更新 → 再跑 python3 state/merge.py
--- frag_write rc=0 ---
--- 校验: 三条 need + 一条 answer + 一条 artifact 是否落进 hw.yaml ---
6
```

★**脚本内部的真实调用形态 (★注意: `--add-X` 每个只吃【一个】含多组 `key=value` 的整串, 不是多串★)**:

```
python3 state/frag_write.py --agent hw-lead \
  --add-artifact 'path=HANDOFF/2026-12-12_hw-lead_esd_area_decision_inputs.md kind=handoff version=1.0 updated_at=2026-12-12 summary="USB-C 入口 ESD 区三件决策输入: ..."' \
  --add-answer  'key=esd_area_decision_inputs_20261212 to=main ref=HANDOFF/2026-12-12_hw-lead_esd_area_decision_inputs.md value="..."' \
  --add-need    'key=esd_c1_drt_official_land_20261212 to=main since=2026-12-12 item="..."' \
  --add-need    'key=esd_usb_cd_budget_20261212        to=main since=2026-12-12 item="..."' \
  --add-need    'key=esd_dck_placement_margin_20261212  to=main since=2026-12-12 item="..."'
```

★**落盘回读 (本机实跑, 只读 `state/frag_write.py --show`)★:

```
top keys: ['agent','role','updated_at','updated_by','status','artifacts','blockers','needs_from','answers','interface_claims','open_questions','risks']
--- needs_from: total=407  new_hits=3
     {'key':'esd_c1_drt_official_land_20261212','to':'main','item':'C1 TPD2EUSB30DRTR 的 TI 官方 DRT land (EXAMPLE BOARD LAYOUT) 逐字数值仍是 [0数据] ...}
     {'key':'esd_usb_cd_budget_20261212','to':'main','item':'USB 2.0 480Mbps 差分对上 ESD 结电容 Cd 上限必须拍 ...'}
     {'key':'esd_dck_placement_margin_20261212','to':'main','item':'换 SC70-3 (DCK) 后的落位余量需实测复核 ...'}
--- answers: total=98  new_hits=1
     {'key':'esd_area_decision_inputs_20261212','to':'main','value':'(1) 选型: C2 TPD2E2U06DCKR 与 C3 ESD752DCKR 同为 TI SC70-3 (DCK), 1-2 脚中心距 0.65mm ...'}
--- artifacts: total=429  new_hits=1
     {'path':'HANDOFF/2026-12-12_hw-lead_esd_area_decision_inputs.md','kind':'handoff','version':'1.0','updated_at':'2026-12-12','summary':'USB-C ...'}
```

```
$ md5sum state/fragments/pm.yaml state/fragments/sw.yaml state/fragments/mech.yaml state/fragments/hw.yaml
b68ab134a0e72d681256e4e23c772352  state/fragments/pm.yaml
ea1309454ce2479579ac5435f5f418a5  state/fragments/sw.yaml
a7f929f18dd938177d6d9333322f1b76  state/fragments/mech.yaml
ffcd1c528355ceed8961871f908e34ca  state/fragments/hw.yaml
```

★**⇒ 本单零写别人的分片; 只写 `state/fragments/hw.yaml` (本人分片, `--agent hw-lead` 单一入口), 走 `state/frag_write.py` 的原子写 (tmp + os.replace)。**★

### ⑤ 只读测量脚本 (可复现 · 落在项目盘 · 零写板)

```bash
KC=/home/yuewuya/kicad/squashfs-root
LD_LIBRARY_PATH=$KC/usr/lib $KC/usr/bin/python3.11 \
  tmp/iss449/_hw_lead_esd/measure.py  tmp/iss449/iss449f1g_trip020z/final_clrfix_iss449f1g_trip020z.kicad_pcb   # 焊盘/坐标/net/courtyard
LD_LIBRARY_PATH=$KC/usr/lib $KC/usr/bin/python3.11 \
  tmp/iss449/_hw_lead_esd/measure2.py tmp/iss449/iss449f1g_trip020z/final_clrfix_iss449f1g_trip020z.kicad_pcb   # D+/D- 走线 + 7 条 clearance 复算
LD_LIBRARY_PATH=$KC/usr/lib $KC/usr/bin/python3.11 \
  tmp/iss449/_hw_lead_esd/measure3.py tmp/iss449/iss449f1g_trip020z/final_clrfix_iss449f1g_trip020z.kicad_pcb   # 板边/走廊/占用扫描
# 三个脚本都只 pcbnew.LoadBoard(...) ⇒ 零 SaveBoard ⇒ 零写板
```

### ⑥ [官网] 快照复现 (只读下载 · 零外发)

```bash
cd tmp/iss449/_hw_lead_esd
curl -sL --max-time 90 -o tpd2e2u06.pdf  https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf   # SLLSEG9C
curl -sL --max-time 90 -o esd752.pdf     https://www.ti.com/lit/ds/symlink/esd752.pdf      # SLVSJ54A
curl -sL --max-time 90 -o tpd2eusb30.pdf https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf  # SLVSAC2G
curl -sL --max-time 90 -o slvaex9b.pdf   https://www.ti.com/lit/an/slvaex9b/slvaex9b.pdf   # ESD Packaging and Layout Guide
for f in tpd2e2u06 esd752 tpd2eusb30 slvaex9b; do pdftotext -layout $f.pdf $f.txt; done
grep -n "DCK0003A\|0.65\|3X (0.95)\|3X (0.4)\|4220745" tpd2e2u06.txt esd752.txt | head -40
```

---

**★本单交卷人**: 硬件总工 hw-lead (子会话) · 2026-12-12
**★本单没有做的事 (声明)**: 没有改板 · 没有改网表/脚表/BOM · 没有改 `state/gen_pcb_routing.py` · 没有改 `tmp/iss449/boardtrip/part_pos_trip020k_acdown.txt` · 没有跑布线器 · 没有起整板 DRC · 没有写别人的分片 · 没有外发任何邮件/询价 · 没有代拍 W-1c。
