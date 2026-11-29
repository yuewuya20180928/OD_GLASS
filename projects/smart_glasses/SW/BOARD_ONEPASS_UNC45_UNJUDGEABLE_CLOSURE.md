# ★★板那一趟 45 条 unconnected · 5 条 C4「不可判」+ 7 条固件侧「不可判」的【终点/极性/钉位三轴现读 + 自研究 + 建议桶值】(ISS-427)★★

> ★**本单性质**: 纯查证 + 纯分析 + 新建真相页 + 新建机器闸 · ★**零写板 · 零落表 · 零改既有闸 · 零改 ISS-424 已签收件 · 零挂链 · 零外发** ★
> ★**owner**: sw-lead (软件总工) · ★**交回**: main (★**C4 的分级 / `D_LED_G` 落位 / 存储档 / 产品功能 = 老板的活, 本单一件不代拍★**) ★
> ★**上游**: ISS-424 (`SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` · ★**已签收件·本单不改它正文★**) · ISS-322 (`logs/iss322/scripts/build_table45.py` · 45 条落桶逻辑真源) · ISS-283 (G-1 `Q_PG` 写法 A / G-5 LED 亮度档 · 老板 2026-11-17 09:49) · ISS-324 (`MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md` · `D_LED_G` 落位口径) · ISS-223 / ISS-233 (V-3 = A1 = BAT_DET 分压链) · pm.yaml `boss_optionC_board_shape_layer_decision_20261129` (★**C4 = main 给老板的建议默认值 · due 2026-11-30★**) ★
> ★**本单只回答一个问题**: ★**「ISS-424 那 45 条里的 5 条 C4『不可判』+ 7 条固件侧『不可判』, 死因到底有几条是 SW 侧自己能收的? 收得了的给出【终点/极性/钉位】三轴的现读判定 + 建议桶值 + 置信度; 收不了的逐条点名死因归属」** ★
> ★**本单与已有页的边界**: ISS-424 判的是【固件用不用】+【布得出来吗】两个维度; ★**本单补的是第三个维度 = 【这条腿的规格该怎么写】(终点/极性/钉位三轴)**, 并且把 ISS-424 判「不可判」的那 12 行逐条拆到三轴上 ⇒ ★**本单不改 ISS-424 的 45 行表, 只在 §5 给一张【ready-to-paste 建议追加块】, 由 main 落** ★

---

## §0 一句话结论

★**12 行 (5 条 C4 不可判 + 7 条固件侧不可判, 其中 `LED_G` 两张表都出现 ⇒ 11 个唯一网名) 里, SW 侧能【完全自己收掉】的是 ★**4 条** ★; ★**SW 侧能【给出条件式结论】(那一轴已定死, 整条死因在别人手里) 的是 ★**7 条** ★; ★**SW 侧【一条都完全收不掉】的 = ★**0 条** ★ ⇒ ★**★关键那个数 = ★**4 / 11** ★** ★

★**★这 4 条是 ★**`BAT_DET` / `PWR_GOOD` / `ID_DETECT_0` / `ID_DETECT_1`** ★ ⇒ ★**其中 ★**2 条 (`BAT_DET` / `PWR_GOOD`) 的死因是【过期登记】而不是【真死因】** ★ ⇒ ★**因为 ISS-322 的 45 条落桶脚本 `logs/iss322/scripts/build_table45.py` L83~L93 用的是一张 ★**硬编码**的 `PENDING` 字典★, 它把 5 条的「口径未定」原因写死在源码里, ★**没跟上 2026-11-17 09:49 那一次落表 (A1=V-3 与 W-4=G-1 同批落)** ★ ⇒ ★**⇒ 这 2 条不是「不可判」, 是「旧登记」** ★

★**★真正靠本单【自研究】新收的 = ★**2 条** (`ID_DETECT_0` / `ID_DETECT_1`) ★ ⇒ ★**ISS-424 判它们「零数据 + 要不要问原厂」; 本单查到了 ⇒ ★**它们的终点不是 GPIO, 是 SoC 的 SARADC 通道** ★ ⇒ ★**⇒ 死因从「零数据」变成「网表语义写错了 (GPIO/3.3V) + 编码网络要重做 (3.3V 上拉打进 1.8V ADC)」** ★

★**★剩下 7 条的真死因归属 (逐条点名, 一件不代拍)★** ★

| 条目 | 真死因 | 归属到 | 归属依据 (need key / 裁决) |
|---|---|---|---|
| `LIGHT_5V` | ★**相机 VCC5V 轨在板面上【无源】** (网表只有 3 行, `RAIL_LIGHT_5V` 是别名节点, 没有任何 5V 源落焊盘) + `D_ESD_LIGHT` 整件 DNP/待选型 (2 脚对地 ESD, 不是过路器件) | ★**hw-lead** (板面补 5V 源 + 改走线) + ★**光机接口确认** | `HW/netlist_v1.csv:160/288/289` · `HW/BOM_v1.csv:60` |
| `LED_G` | ★**`J_SOM_P4` 0.40 mm 针距把 `LED_G` 掐到 0.200 mm 边缘净距** ⇒ ★**挪 `D_LED_G` 解不了** | ★**hw-lead 的逃逸策略** (换层/换过孔/让 `LED_B` 改道) · ★**★不是 MECH★** | `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:113` |
| `LED_G_D` | ★**93.492727 mm 直线段几何钉死** (位置半已被 main 2026-11-25 锁死 = 假设 B 位置不动) | ★**布线器 / hw** (几何层) | `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72` · pm.yaml `boss_dled_g_expose_decision_20261117` |
| `SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` | ★**启动存储档未拍** (`J_BOOT1` 整件 DNP) | ★**老板** | ★**hw.yaml `q3_storage_and_audio`** (to=boss · due 2026-10-27 已逾期) ★ |
| `KEY_CAM` | ★**产品做不做 CAM 键** | ★**产品决策 (老板)** | `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` §6 Q-F |

★**★一句话给老板: ★**C4 那张清单今天【不是】卡在 5 条「不可判」⇒ 它卡在 3 个不同的死因上: ① 2 条【旧登记】(本单已对齐, 直接可用) ② 2 条【自研究新收】(本单已收, 但编码网络要 hw 改) ③ 5 条【真死因在别人手里】(hw-lead 2 条 / 老板 3 条 / 产品 1 条) ⇒ ★**⇒ 5 条 C4「不可判」今天可以全部给出【建议桶值】, 只是其中 3 条的建议桶值带条件** ★**

★**★关键自审 (★本单不藏坑★)★**: ★**本单【没有】代拍任何一件** ★ ⇒ ★**`suggest_bucket_c4` 全部是建议值 + 置信度; 老板待拍项一件都没写「已决定」; §7 的 9 条问句全部留给 main** ★ ⇒ ★**并且本单【主动把 3 条旧登记挑明了】(★`BAT_DET` / `PWR_GOOD` / `LED_G_D` 的死因其实早就被 11-17 与 11-25 的裁决关掉了, 是 ISS-322 的硬编码 `PENDING` 清单没跟上★) ⇒ 这是本单对 ISS-424 §B6-1 自曝三条坑的【继承与加强】** ★

---

## §1 三轴判据定义 (★每条腿的规格该怎么写 = 三个互相独立的轴★)

★**为什么必须拆成三轴 (★ISS-424 §B6-1 自曝的坑不许重犯★)★**: ISS-424 第一版把【固件侧判定】和【布线可行性】混成一条 ⇒ 7 行假红; ★**本单拆得更细: 连「这条腿的规格」本身都拆成三个互相独立的轴 ⇒ 因为【终点定不下来】和【极性定不下来】和【钉位定不下来】, 卡的是不同的人** ★

| 轴 | ★问什么★ | ★判据 (逐条可判)★ | ★判据出处★ | ★谁的地界★ |
|---|---|---|---|---|
| ★**终点轴** ★ | ★**这条腿的信号【终点落在哪个脚】(两端器件 + 脚号 + 物理语义)** ★ | ★**两端器件 + 脚号 + 物理语义 + 出处行号 四件套, 缺一件不算判完** ★ | ★`HW/netlist_v1.csv` (网名级) + ★`HW/netlist_v1_pins.csv` (脚级) + ★`HW/PCB/FET3572C_PIN_TABLE.csv` (SoM 球位/信号/电压域) + ★`HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt` (SoC 手册) ★ | ★**SW 侧可收** (★只要真源写得清楚, 就不需要等任何人★) ★ |
| ★**极性轴** ★ | ★**有源器件两端的【电平方向 / 有效电平 / 引脚序】是什么** ★ | ★**引脚序以厂商引脚序为准 (不是以板面画法为准) + 有效电平以开漏/推挽语义为准** ★ | ★`HW/BOM_v1.csv` (厂商料号) + ★`HW/netlist_v1_pins.csv` (脚↔网) + ★厂商手册/官网 + ★已落表的老板裁决 (ISS-283 G-1) ★ | ★**SW 侧可收** (★厂商引脚序是公开事实, 不是待拍项★) ★ |
| ★**钉位轴** ★ | ★**器件在板面上【落在哪个坐标】(以及那颗器件装不装)** ★ | ★**板面 `(at x y)` 实读 + 落位带/候选口径** ★ | ★`HW/PCB/demo_mainboard.kicad_pcb` (板面真源) + ★`MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md` (MECH 口径) + ★main/pm 裁决 ★ | ★**MECH / 老板** (★SW 侧只许写条件式结论★) ★ |

★**★三轴的「可收 / 不可收」定义 (★本单口径★)★** ★

| ★轴判定★ | ★含义★ | ★SW 侧能不能自己收★ |
|---|---|---|
| ★**SW 可收** ★ | ★**真源已经把答案写死了 (或可从真源现读推导), SW 侧现在就能给出确定的候选值 + 依据** ★ | ★**能** ★ |
| ★**SW 不可收** ★ | ★**真源里没有这个答案, 或者答案取决于一个还没落地的外部决策** ★ | ★**不能** ★ |
| ★**N/A** ★ | ★**这条腿在该轴上不存在问题 (例如纯阻容分压链没有「极性」可言)** ★ | ★**—** ★ |

★**★死因归属的三档 (★本单口径★)★** ★

| ★档★ | ★定义★ | ★本单结论★ |
|---|---|---|
| ★**A 类 · SW 侧完全可收** ★ | ★**三轴全部 SW 可收 ⇒ 死因整体在 SW 地界, 不等任何人就能给出桶值** ★ | ★**4 条** ★ |
| ★**B 类 · SW 侧可给条件式结论** ★ | ★**SW 那一轴已定死, 但整条腿的死因在别人手里 ⇒ SW 只能写「若 X 则桶变成 Y」** ★ | ★**7 条** ★ |
| ★**C 类 · SW 侧完全不可收** ★ | ★**三轴全是 SW 不可收** ★ | ★**0 条** ★ |

★**★为什么 SW 侧「能收轴」就能给桶值 (★逻辑链要写出来, 不许跳步★)★** ★

1. ★**C4 桶 = 「布得出来吗」** (★ISS-424 §4-1 逐字: 有 [实测] 布线可行性读数说它能布通 ⇒ 可布; 说它布不通 ⇒ 不可布; ★**两侧任一没结论 ⇒ 不可判**★) ★
2. ★**「两侧」= ① 布线可行性侧 (hw/布线器) + ② 固件侧 (sw-lead)** ★
3. ⇒ ★**SW 侧把【终点/极性/钉位】定死 = 把「布线可行性侧」的前置输入喂给它 ⇒ 布线器才可能给出 [实测] 读数 ⇒ 桶才可能不再是「不可判」** ★
4. ⇒ ★**★所以 SW 侧「收轴」不等于 SW 侧「拍桶」** ⇒ ★**本单给的是【建议桶值 + 置信度 + 条件】, 桶的最终值仍是老板的 (main 裁决 Q4)** ★

---

## §2 5 条 C4「不可判」逐条三轴判定表 (★建议值 · 零代拍★)

★**表头**: ★**终点轴** = 候选值 (两端器件+脚号+物理语义) · ★**极性轴** = 候选值 · ★**钉位轴** = 候选值 ★

| ID | 网名 | ★终点轴 (候选值 + 置信度 + 依据)★ | ★极性轴 (候选值 + 置信度 + 依据)★ | ★钉位轴 (候选值 + 置信度 + 依据)★ | ★死因归属★ | ★建议桶值★ | ★置信度★ | ★证据等级★ | ★若老板拍 X 则桶变成 Y★ |
|---|---|---|---|---|---|---|---|---|---|
| C4-1 | `BAT_DET` | ★**SW 可收** · 终点 = ★**SoC `J_SOM_P1.pin38` = `SARADC_VIN5` (球位 1AE17 · 1.8V 域 · General ADC5)** ★ ← 分压链 `R_BAT_DET_1`(100k) → `R_BAT_DET_2`(60k) → GND, 滤波 `C_DET_BAT`(100nF) · 物理语义 = ★**电池电压经 100k+60k 分压后进 SoC 的 SARADC 通道 5** ★ · 置信度 **高** · 依据 = ★**网表 4 行 + 脚表 4 行 + SoM 引脚表 + SoC 手册球位 + 官方 Table 3-16 (ADC 输入 0~1.8V)** ★ | ★**N/A** · ★**纯阻容分压链, 无有源器件 ⇒ 无极性轴** ★ · 置信度 高 | ★**N/A** · ★**四颗都是无源件, 落位由布局定, 不构成「钉位未定」** ★ · 置信度 高 | ★**SW 侧可收** (★**死因是过期登记**)★ · 依据 = ★**A1 = V-3 已由老板拍成 E (100k+60k+100nF) 并已落表 (网表 L181/L183/L184 + BOM L27/L86/L87 全是「必装」) ⇒ ISS-322 的「A1 终点未定义」已不成立** ★ | ★**可布** | ★**中** | ★**[实测] + [官网]** ★ | ★**若 A1/V-3 被改回 1M+1M (选项 A/D) ⇒ 分压链整条 DNP ⇒ 终点仍定但功能后果变成「电池电压测不到」⇒ 桶仍 = 可布, 但【不布通的功能后果】要改写** ★ |
| C4-2 | `LIGHT_5V` | ★**SW 可收** · 终点 = ★**`CONN_CAM.pin30` + `CONN_CAM.pin31` = 相机模组 `VCC5V` (5.0V 轨, 两针并联载流)** ★ · 物理语义 = ★**主板 5V 轨 → 相机模组供电** ★ · 置信度 **高** · 依据 = ★**网表 L288/L289 (证据等级 [官方]) + 脚表 L28/L29** ★ | ★**N/A** · ★**纯电源轨, 无极性轴** ★ · 置信度 高 | ★**SW 不可收** · ★**`D_ESD_LIGHT` 整件 DNP + 「ESD 阵列 [待选型]」+ note 写「随光机接口确认后定」⇒ 钉位/选型未定** ★ · 置信度 高 · 依据 = ★**网表 L160 + BOM L60 (DNP-不装) + 板面实读 `D_ESD_LIGHT` at (89.85, 56.80) pad1=LIGHT_5V / pad2=GND** ★ | ★**hw-lead 侧** (★**板面 5V 源缺失 + 走线要重画**)★ · 依据 = ★**网表只有 3 行, `RAIL_LIGHT_5V` 是别名节点, 没有任何 5V 源落焊盘; 板面 `LIGHT_5V` 网只有 3 个焊盘 (`D_ESD_LIGHT.1` / `CONN_CAM.30` / `CONN_CAM.31`) ⇒ 相机 VCC5V 无源** ★ | ★**可布** (★**条件 = hw-lead 先把 5V 源 + 走线补上**)★ | ★**低** | ★**[实测] + [推算]** ★ | ★**若 hw-lead 把 `D_ESD_LIGHT` 改成 0Ω/过路件并补 5V 源 ⇒ 终点不变 (仍是 CONN_CAM.30/31) ⇒ 桶 = 可布; 若改成「ESD 直接对地 + 5V 另走」⇒ 终点不变, 桶仍 = 可布; ★**但若 hw-lead 改「相机由铰链另一侧供电」⇒ 终点要重写 ⇒ 桶退回不可判** ★ |
| C4-3 | `LED_G` | ★**SW 可收** · 终点 = ★**SoC `J_SOM_P4.pin19` (球位 AN32 · `GPIO4_B7_d` · 3.3V 域) → `R_LED_G.1` → `TP_LED_G.1`** ★ · 物理语义 = ★**SoC GPIO 驱动绿灯串联段, 55Ω 串阻 → LED → GND** ★ · 置信度 **高** · 依据 = ★**网表 L303/L361 + 脚表 L245/L349/L482 + SoM 引脚表 P4,19** ★ | ★**SW 可收** · 极性 = ★**3.3V 高有效推挽驱动; LED 阳极接 `R_LED_G.2`, 阴极接 GND (板面 `D_LED_G` pad1=LED_G_D / pad2=GND 实读一致)** ★ · 置信度 高 | ★**SW 不可收** · ★**`D_LED_G` 落位已由 main 2026-11-25 锁死 = 假设 B「位置不动」⇒ 现位 (101.25, 56.80) 有效 ⇒ ★**钉位轴本身已不是死因** ★ · 置信度 高 | ★**hw-lead 侧 (逃逸策略)** ★**★不是 MECH★**★ · 依据 = ★**ISS-324 cont2 实测: `LED_G` 被 `LED_B` 掐 0.200 mm 的根因是 `J_SOM_P4` 的 0.40 mm 针距 (pad19↔pad21 中心距 0.400, 边缘净距 0.200) ⇒ 挪 `D_LED_G` 一根汗毛都解不了** ★ | ★**不可布** (★**条件 = hw-lead 改逃逸策略**)★ | ★**中** | ★**[实测] + [推算]** ★ | ★**若 hw-lead 改逃逸策略 (换层/换过孔/让 `LED_B` 改道) ⇒ 桶 = 可布; 若不改 ⇒ 桶 = 不可布 ⇒ ★**无论改不改, 这条都不再是「不可判」** ★ |
| C4-4 | `LED_G_D` | ★**SW 可收** · 终点 = ★**`R_LED_G.2` → `D_LED_G.1`** ★ · 物理语义 = ★**绿灯串联段 (55Ω ±1% → LED 阳极)** ★ · 置信度 **高** · 依据 = ★**网表 L304 + 脚表 L350/L176** ★ | ★**SW 可收** · 极性 = ★**`D_LED_G` pad1 = 阳极 (LED_G_D) / pad2 = 阴极 (GND)** ★ · 置信度 高 · 依据 = ★**脚表 L176/L177 + 板面实读 `D_LED_G` pad1=LED_G_D / pad2=GND** ★ | ★**SW 不可收 (但已被上游裁决锁死)** · ★**位置 = (101.25, 56.80) (板面实读) ⇒ 段长 = `R_LED_G.2`(7.50, 62.60) → `D_LED_G.1`(100.80, 56.60) = ★**93.492727 mm** ★** (ISS-324 两套独立实现逐位吻合)** ★ · 置信度 高 | ★**布线器 / hw 侧 (几何层)** ★ · 依据 = ★**93.492727 mm 里 93.30 mm 全是 X 向 ⇒ 跨的是板宽, 不是绕不开的障碍; 但同排 `D_LED_B`(95.55) 与 `D_LED_R`(106.95) 之间只空 5.7 mm ⇒ 「不是没地方」** ★ | ★**不可布** (★**条件 = 落位不动 (main 已裁假设 B) ⇒ 93.492727 mm 不变**)★ | ★**中** | ★**[实测] + [推算]** ★ | ★**若 `D_LED_G` 挪位 (推翻 main 的假设 B) ⇒ 段长重算 ⇒ 桶重新判; 若 `D_LED_G` 位置不动 ⇒ 桶 = 不可布 (几何钉死)** ★ |
| C4-5 | `PWR_GOOD` | ★**SW 可收** · 终点 = ★**`Q_PG` 的 ★**栅极 G** ★ (= ★**`Q_PG.pad1`**, 厂商引脚序 1=G/2=S/3=D) · 对端 = `R_PU_PG.2` (10k 上拉到 `VDD_3V3_IO`) / `TP_PG.1` / `J_CHG.pin6` (充电板 `U_CHG.pin3` = BQ25896 `PG` 开漏脚)** ★ · 物理语义 = ★**充电板 PG (开漏, LOW = 输入源良好) → 主板 P-MOS 栅极** ★ · 置信度 **高** · 依据 = ★**网表 L59/L190/L192/L358/L481 + 脚表 L304/L381/L486/L518 + BOM L85 (DMP3098L)** ★ | ★**SW 可收** · 极性 = ★**DMP3098L 厂商引脚序 ★**1=G / 2=S / 3=D** ★ ⇒ ★**PWR_GOOD 必须挂 pad1 (G); pad2 (S) = `BAT_SW`; pad3 (D) = `PWR_ON`** ★ · 有效电平 = ★**低有效**: PG 低 ⇒ VGS ≈ −4.2 V ⇒ 导通 ⇒ `PWR_ON` = `BAT_SW` 高 = 开机; PG 高 ⇒ VGS ≈ −0.9 V ⇒ 关断 ★**★板面现在画的是旧接法 (pad1→PWR_ON / pad3→PWR_GOOD) ⇒ 板那一趟必须重画这 3 根线** ★ ★ · 置信度 **高** | ★**N/A** · ★**`Q_PG` 是有源器件, 落位已定 (84.80, 29.50) ⇒ 钉位不是死因** ★ · 置信度 高 | ★**SW 侧可收** (★**死因是过期登记**)★ · 依据 = ★**W-4 = G-1 已由老板 2026-11-17 09:49 拍板「写法 A」并真落表 (网表 L59 note 逐字「pad1 = 栅极 G = PWR_GOOD」) ⇒ ISS-322 的「W-4 `Q_PG.3` 极性未定」已不成立** ★ | ★**可布** (★**条件 = 板面按 pad1=G 重画**)★ | ★**中** | ★**[实测] + [官网]** ★ | ★**若板面不重画 (维持 pad3=PWR_GOOD) ⇒ ★**G/D 对调 ⇒ PG 高低都关 ⇒ 开机路径彻底不通** ★ ⇒ 桶 = 不可布; ★**若按写法 A 重画 ⇒ 桶 = 可布** ★ |

★**★§2 小结 (★这 5 条为什么今天不再是「不可判」★)★** ★

| ★原死因 (ISS-322 `PENDING` 硬编码)★ | ★今天的状态★ | ★证据★ |
|---|---|---|
| ★**A1 · `BAT_DET` 终点未定义** ★ | ★**已关闭** ⇒ 老板 A1=V-3 拍成 E (100k+60k+100nF) 且已落表 ⇒ 终点 = `SARADC_VIN5` 早已确定 ★ | ★`DECISION_PENDING_2026-11-16.md:16` (A1 行逐字「★**E**」) · `:207` (main 实跑 `V-3=E` rc=0) · `HW/BOM_v1.csv:27/86/87` 全「必装」 ★ |
| ★**W-1/W-2 · ESD 未拍 ⇒ `D_ESD_LIGHT` 钉位定不下来** ★ | ★**部分关闭** ⇒ W-1/W-2 的架构轴已落 (USB ESD = `TPD1E05U06DPYR` 2 脚单通道) ⇒ 但 `D_ESD_LIGHT` 仍 DNP/待选型 ⇒ ★**终点轴已定, 钉位/选型轴仍在别人手里** ★ | ★`HW/netlist_v1.csv:417` + `HW/BOM_v1.csv:62` (2 脚单通道已落) · `HW/BOM_v1.csv:60` (`D_ESD_LIGHT` DNP-不装) ★ |
| ★**W-4 · `Q_PG.3` 极性未定** ★ | ★**已关闭** ⇒ 老板 G-1 2026-11-17 09:49 拍「写法 A」并真落表 ⇒ 极性 = pad1=G 低有效 ★ | ★`HW/netlist_v1.csv:59` note 逐字 · `state/fragments/hw.yaml:7860` 逐字「G-1 已由老板 2026-11-17 09:49 拍板 (写法 A) 并真落表」 ★ |
| ★**`D_LED_G` 物理位置未定 ⇒ `LED_G_D` 连带** ★ | ★**已关闭** ⇒ main 2026-11-25 00:1x 裁决「假设 B (无光孔 / 位置不动)」⇒ 位置半现在定死 ⇒ 段长 93.492727 mm 不变 ★ | ★`state/fragments/pm.yaml:2744` (答案逐字) · `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72` (93.492727 mm) ★ |
| ★**`D_LED_G` 物理位置未定 ⇒ `LED_G` 连带** ★ | ★**归属要改写** ⇒ ISS-324 cont2 实测: `LED_G` 的 0.200 mm 掐口根因是 `J_SOM_P4` 0.40 mm 针距 ⇒ ★**归 hw-lead 逃逸策略, 不归 MECH 落位** ★ | ★`MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:113` 逐字 · `state/fragments/mech.yaml:3335` 逐字「第 2 条 (`LED_G` 被 `LED_B` 掐 0.200mm) 的根因是 `J_SOM_P4` 连接器的 0.40mm 针距 ⇒ 挪 `D_LED_G` 解不了它, 归 hw-lead 的逃逸策略」 ★ |

---

## §3 7 条固件侧「不可判」逐条三轴判定表 (★含 `ID_DETECT_0/1` 的自研究结果与证据等级★)

| ID | 网名 | ★终点轴 (候选值 + 置信度 + 依据)★ | ★极性轴 (候选值 + 置信度 + 依据)★ | ★钉位轴 (候选值 + 置信度 + 依据)★ | ★死因归属★ | ★建议桶值★ | ★置信度★ | ★证据等级★ | ★若老板拍 X 则桶变成 Y★ |
|---|---|---|---|---|---|---|---|---|---|
| FW-1 | `ID_DETECT_0` | ★**SW 可收 (★本单自研究新收★)** · 终点 = ★**SoC `J_SOM_P1.pin32` = ★**`SARADC_VIN2_HW_ID`** ★ (球位 1AE19 · ★**1.8V 域** ★ · General ADC2 · ★**SoM 厂商给这个脚的信号名里就写着「板级硬件 ID」**)★ · 对端 = `R_PU_ID0.1` (10k 上拉) / `R_ID_JMP0.1` (0Ω 跳线位, DNP) / `TP_ID.1` · 物理语义 = ★**板级版本 ID 位 0, 用【模拟电压码】读, 不是 GPIO** ★ · 置信度 **高** · 依据 = ★**`HW/PCB/FET3572C_PIN_TABLE.csv:33` (P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V,General ADC2) + `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1845` (SARADC_IN2 = 1AE19) + 网表 L193/L194/L359 + 脚表 L208/L325/L375/L476** ★ | ★**SW 可收** · 极性 = ★**★网表写「GPIO 编码 (2 位) / 电平 3.3V」与真源矛盾★** ★ ⇒ ★**SoM 引脚表 `gpio` 列 = `——` ⇒ 该脚【不可 mux 成 GPIO】⇒ 它只有 ADC 一种用法** ★ · 且 ★**`R_PU_ID0` 上拉到 `VDD_3V3_IO` = 3.3V, 而 SARADC 输入上限 = `AVDD18` = 1.8V (官方 Table 3-16) ⇒ 跳线不装时 SoC 球位被拉到 3.3V ⇒ 【过压】** ★ · 置信度 **高** · 依据 = ★**`HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864` 逐字「Anglog Input Range AIN AVSS18 NA AVDD18 V」+ 脚表 L375 + 板面实读 `R_PU_ID0` pad2=VDD_3V3_IO** ★ | ★**N/A** · ★**无源件, 落位已定 (`R_PU_ID0` at 83.70,17.50 / `R_ID_JMP0` at 78.90,17.50) ⇒ 钉位不是死因** ★ · 置信度 高 | ★**SW 侧可收 (判据) + hw-lead 侧 (编码网络)** ★ · 依据 = ★**ISS-424 判它「零数据 · 要不要问原厂」⇒ 本单自研究已收: 终点 = ADC ch2; ★**剩下的是【编码网络】(10k 上拉 + 0Ω 跳线 ⇒ 只有 2 态且 1 态过压) 要改成【分压码】, 那是网表/BOM 的活** ★ | ★**可布** (★**条件 = hw-lead 把编码网络改成 0~1.8V 内的分压码**)★ | ★**中** | ★**[实测] + [官网] + [媒体]** ★ | ★**若 hw-lead 把编码改成【分压码】(★SoM 厂商文档口径: 板级 ID 走 SARADC_VIN2, 12-bit 读数按分压比译出版本★) ⇒ 桶 = 可布 + FW 判据 = 「读 ADC ch2, 按码译出版本」; 若不改 ⇒ ★**读出来恒为满量程/过压 ⇒ FW 判据 = 不可用 ⇒ 桶虽仍是可布, 但【不布通的功能后果】要写「板型识别失效 + SoC 球位过压风险」** ★ |
| FW-2 | `ID_DETECT_1` | ★**SW 可收 (★本单自研究新收★)** · 终点 = ★**SoC `J_SOM_P1.pin36` = ★**`SARADC_VIN4`** ★ (球位 1AD17 · ★**1.8V 域** ★ · General ADC4 · ★**厂商口径: VIN4~7 可直接用**)★ · 对端 = `R_PU_ID1.1` (10k 上拉) / `R_ID_JMP1.1` (0Ω 跳线位, DNP) · 物理语义 = ★**板级版本 ID 位 1, 同样是【模拟电压码】读** ★ · 置信度 **高** · 依据 = ★**`HW/PCB/FET3572C_PIN_TABLE.csv:37` (P1,36,1AD17,SARADC_VIN4,——,1.8V,General ADC4) + `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1849` (SARADC_IN4 = 1AD17) + 网表 L197/L198 + 脚表 L209/L327/L377** ★ | ★**SW 可收** · 极性 = ★**同 FW-1: 不可 mux 成 GPIO (`gpio` 列 = `——`) + 3.3V 上拉打进 1.8V ADC ⇒ 过压** ★ · 置信度 高 | ★**N/A** · ★**无源件, 落位已定 (`R_PU_ID1` at 93.30,17.50 / `R_ID_JMP1` at 88.50,17.50)** ★ · 置信度 高 | ★**SW 侧可收 (判据) + hw-lead 侧 (编码网络)** ★ | ★**可布** (★**条件同上**)★ | ★**中** | ★**[实测] + [官网] + [媒体]** ★ | ★**同 FW-1** ★ |
| FW-3 | `SPI_SCLK_BOOT` | ★**SW 可收** · 终点 = ★**`J_BOOT1.pin1` (6 焊盘焊盘位: pin1=SPI_SCLK_BOOT / pin2=SPI_CSn_BOOT / pin3=SPI_MOSI_BOOT / pin4=SPI_MISO_BOOT / pin5=VDD_3V3_IO / pin6=GND) · 串阻 `R_SER_SPI_SCLK.2` (0Ω, 必装) · 对端 `R_SER_SPI_SCLK.1` = 网名 `SPI_SCLK`** ★ · 物理语义 = ★**外挂 SPI-NOR 的 SCLK 扩展位** ★ · 置信度 **高** · 依据 = ★**网表 L202 + 脚表 L186/L422 + 板面实读 `J_BOOT1` at (126.30, 58.00) 6 pad 逐个网名** ★ | ★**N/A** · ★**纯数字总线, 无极性轴 (SPI 本身有 CPOL/CPHA, 但那是 SoM 侧固件的事, 不是板级极性)** ★ · 置信度 高 | ★**SW 不可收** · ★**`J_BOOT1` 整件 DNP (网表 note 逐字「★DNP: ★SoM 板载 eMMC/SD ⇒ 主板不挂 SPI-NOR 启动存储 (焊盘位可留作扩展)」) ⇒ 装不装 = 存储档决策** ★ · 置信度 高 | ★**老板** ★**hw.yaml `q3_storage_and_audio`** (to=boss · due 2026-10-27 已逾期) ★ | ★**不可判** (★**条件式见右**)★ | ★**低** | ★**[实测] + [推算]** ★ | ★**★若 Q3 拍成「只 ADB push」(用 SoM 板载 eMMC/SD, 主板不挂存储) ⇒ `J_BOOT1` 整件 DNP ⇒ 这 3 条【无功能后果】⇒ 建议 FW 判定 = 「不用」+ 建议桶 = 「可布」⇒ ★**★若 Q3 拍成「外挂 SPI-NOR」⇒ 这 3 条变成【启动存储的生命线】⇒ 建议桶 = 「不可布」(必须布通) + 断了 = 砖** ★ |
| FW-4 | `SPI_MOSI_BOOT` | ★**SW 可收** · 终点 = ★**`J_BOOT1.pin3` · 串阻 `R_SER_SPI_MOSI.2` (0Ω, 必装) · 对端 = 网名 `SPI_MOSI`** ★ · 置信度 高 · 依据 = ★**网表 L206 + 脚表 L188/L420 + 板面实读** ★ | ★**N/A** ★ | ★**SW 不可收** · ★**`J_BOOT1` 整件 DNP** ★ | ★**老板** ★**`q3_storage_and_audio`** ★ | ★**不可判** (★**条件式见右**)★ | ★**低** | ★**[实测] + [推算]** ★ | ★**同 FW-3** ★ |
| FW-5 | `SPI_MISO_BOOT` | ★**SW 可收** · 终点 = ★**`J_BOOT1.pin4` · 串阻 `R_SER_SPI_MISO.2` (0Ω, 必装) · 对端 = 网名 `SPI_MISO`** ★ · 置信度 高 · 依据 = ★**网表 L208 + 脚表 L189/L418 + 板面实读** ★ | ★**N/A** ★ | ★**SW 不可收** · ★**`J_BOOT1` 整件 DNP** ★ | ★**老板** ★**`q3_storage_and_audio`** ★ | ★**不可判** (★**条件式见右**)★ | ★**低** | ★**[实测] + [推算]** ★ | ★**同 FW-3** ★ |
| FW-6 | `LED_G` | ★**SW 可收** · 终点 = ★**`J_SOM_P4.pin19` (`GPIO4_B7_d` · 3.3V) → `R_LED_G.1` → `TP_LED_G.1`** ★ · 置信度 高 · 依据 = ★**网表 L303/L361 + 脚表 L245/L349/L482 + SoM 引脚表 P4,19** ★ | ★**SW 可收** · 极性 = ★**3.3V 高有效; LED 阳极接 `R_LED_G.2`, 阴极接 GND** ★ · 置信度 高 | ★**SW 不可收 (但已被 main 锁死 = 位置不动)** ★ | ★**hw-lead 侧 (逃逸策略)** ★**★不是 MECH★**★ | ★**不可布** (★**条件 = hw-lead 改逃逸策略**)★ | ★**中** | ★**[实测] + [推算]** ★ | ★**同 C4-3** ★ |
| FW-7 | `KEY_CAM` | ★**SW 可收** · 终点 = ★**SoC `J_SOM_P4.pin3` (球位 1T23 · `GPIO0_C7_d` · 3.3V · default_function `I2C3_SDA_M1_3V3` ⇒ ★**注意: 这个脚有 I2C3 复用默认功能, 拿来做键要显式改 pinmux**)★ → `R_KEY_CAM.1` (10k 上拉到 `VDD_3V3_IO`) → `SW_KEY_CAM.1` (按键, DNP) → `C_KEY_CAM.1` (100nF RC 消抖, DNP)** ★ · 物理语义 = ★**CAM 键 (按下到 GND, 支持长按; RC 消抖 τ≈1 ms)** ★ · 置信度 **高** · 依据 = ★**网表 L324/L325/L328 + 脚表 L122/L247/L339/L443 + SoM 引脚表 P4,3** ★ | ★**SW 可收** · 极性 = ★**低有效 (按下 = 0V), 上拉到 3.3V, RC 消抖** ★ · 置信度 高 | ★**SW 不可收** · ★**`SW_KEY_CAM` / `C_KEY_CAM` 整件 DNP (网表 note 逐字「按键 (焊盘必留, 不装)」) ⇒ 装不装 = 产品决策** ★ · 置信度 高 | ★**产品决策 (老板)** ★ | ★**不可判** (★**条件式见右**)★ | ★**低** | ★**[实测] + [推算]** ★ | ★**★若产品拍「不做 CAM 键」⇒ 整件 DNP ⇒ 建议 FW 判定 = 「不用」+ 建议桶 = 「可布」⇒ ★**并且 SW 侧必须把 `KEY_CAM` 从 `SW/tools/check_debug_header_fw_impact.py` 的必检网表里摘掉 (★否则那道闸会恒红 = 闸的必检表 ≠ 产品功能需求★)** ★; 若产品拍「做」⇒ 建议桶 = 「可布」+ FW 判据 = 「GPIO 边沿 + RC 消抖 + 长按」** ★ |

★**★§3 小结 (★`ID_DETECT_0/1` 是本单唯一的【自研究新收】★)★** ★

★**ISS-424 §6 Q-E 问的是「`ID_DETECT_0/1` 要不要进清单? 要不要去问原厂?」⇒ 本单的答案 (★零外发, 全靠查资料★):** ★

1. ★**不用问原厂** ⇒ ★**SoM 厂商自己的引脚表已经把信号名写死了: `SARADC_VIN2_HW_ID` (HW_ID = Hardware ID) ⇒ 这是【板级硬件 ID】的专用模拟输入, 不是 GPIO** ★
2. ★**终点轴已定** ⇒ ★**`ID_DETECT_0` = SARADC ch2 (P1_32) · `ID_DETECT_1` = SARADC ch4 (P1_36) · 两者都是 1.8V 域 12-bit ADC** ★
3. ★**网表语义是错的** ⇒ ★**网表 L193/L197 的 note 写「方向 板级→SoC; 电平 3.3V; 阻抗 GPIO 编码 (2 位)」⇒ ★**与 SoM 引脚表矛盾 (`gpio` 列 = `——` ⇒ 不可 mux 成 GPIO)** ★**
4. ★**极性轴暴露了一个新问题 (★本单自曝, 不藏★)★** ⇒ ★**`R_PU_ID0/1` = 10k 上拉到 `VDD_3V3_IO` = 3.3V, 而 SARADC 输入范围 = `AVSS18..AVDD18` = 0..1.8V (官方 Table 3-16) ⇒ 跳线不装时 SoC 球位被拉到 3.3V ⇒ 【过压】; 且「上拉 + 0Ω 跳线到 GND」这套编码只有 2 态, 读出来是 0V 或 3.3V, ★**不是能区分版本的电压码** ⇒ ⇒ **编码网络必须改成 0~1.8V 内的分压码** (★SoM 厂商文档口径: 板级 ID 走 SARADC_VIN2, 12-bit 读数按分压比译出版本★) ★**
5. ★**⇒ 死因改写**: ★**从「零数据 · 要不要问原厂」改成「① 网表语义写错了 (GPIO/3.3V → 应为 ADC/1.8V) + ② 编码网络要重做 (分压码) + ③ FW 侧还没有任何读 ADC ch2/ch4 的判据」** ★
6. ★**⇒ 降级方案 (★查不到/改不动时的兜底★)★**: ★**若编码网络这趟改不动 ⇒ FW 侧把板型识别降级为「读 SoM 自带的 eMMC/EEPROM 里的板型信息」, `ID_DETECT_0/1` 标 NC 并在遗留清单里登记「板型识别降级 = 读 SoM 侧信息」, ★**不许把「读不出」当成「没有」** ★**

---

## §4 死因归属汇总表 (★SW 侧可收 N 条 / MECH 侧 N 条 / 老板待拍 N 条 · 每条点名到具体 need key★)

★**★归属口径 (★本单定义★)★**: ★**「死因归属」= 让这条腿从「不可判」变成「有桶值」, 最后还需要谁动一下** ★ ⇒ ★**SW 侧能自己动完 = A 类; SW 侧动完但还差别人动 = B 类 (死因归那个别人)** ★

| # | 网名 | ★档★ | ★SW 侧能收的轴 (逐轴)★ | ★SW 侧收不了的轴★ | ★死因归属 (具体 need key / 裁决)★ | ★归属方★ | ★归属方要动什么 (一句话)★ |
|---:|---|:-:|---|---|---|---|---|
| 1 | `BAT_DET` | ★**A** ★ | ★**终点 (SARADC_VIN5) + 极性 N/A + 钉位 N/A** ★ | — | ★**无 (死因已过期关闭)** ★ | ★**SW 侧可收** ★ | ★**把「A1 未定义」改写成「A1 已落 E」并给桶值** ★ |
| 2 | `PWR_GOOD` | ★**A** ★ | ★**终点 (Q_PG pad1=G) + 极性 (低有效 / 1=G 2=S 3=D)** ★ | — | ★**无 (死因已过期关闭)** ★ | ★**SW 侧可收** ★ | ★**把「W-4 未定」改写成「W-4 已拍写法 A」并给桶值** ★ |
| 3 | `ID_DETECT_0` | ★**A** ★ | ★**终点 (SARADC_VIN2_HW_ID) + 极性 (ADC 1.8V 域, 不可 mux GPIO)** ★ | — | ★**无 (本单自研究已收)** ★ | ★**SW 侧可收** ★ | ★**把「零数据」改写成「终点 = ADC ch2」+ 登记编码网络要改** ★ |
| 4 | `ID_DETECT_1` | ★**A** ★ | ★**终点 (SARADC_VIN4) + 极性 (同上)** ★ | — | ★**无 (本单自研究已收)** ★ | ★**SW 侧可收** ★ | ★**同上** ★ |
| 5 | `LIGHT_5V` | ★**B** ★ | ★**终点 (CONN_CAM.30/31 = VCC5V)** ★ | ★**钉位/选型 (`D_ESD_LIGHT` DNP + 待选型)** ★ | ★**hw-lead 板面补 5V 源 + 改走线** (★**无 need key · 走板那一趟的板侧清单★**) + ★**光机接口确认** | ★**hw-lead** ★ | ★**把相机 VCC5V 的 5V 源落成一颗真器件 + 走线重画** ★ |
| 6 | `LED_G` | ★**B** ★ | ★**终点 (J_SOM_P4.19) + 极性 (3.3V 高有效)** ★ | ★**钉位 (已被 main 锁死 = 不动)** ★ | ★**`J_SOM_P4` 0.40 mm 针距逃逸策略** (★**无 need key · 归 hw-lead 的逃逸策略★**) | ★**hw-lead** ★ | ★**换层 / 换过孔位置 / 让 `LED_B` 改道** ★ |
| 7 | `LED_G_D` | ★**B** ★ | ★**终点 (R_LED_G.2→D_LED_G.1) + 极性 (pad1 阳极 / pad2 阴极)** ★ | ★**钉位 (已被 main 锁死 = 不动 ⇒ 93.492727 mm 不变)** ★ | ★**93.492727 mm 几何钉死** (★**布线器 / hw 侧★**) | ★**hw / 布线器** ★ | ★**要么接受不布通 (进遗留清单), 要么改布局** ★ |
| 8 | `SPI_SCLK_BOOT` | ★**B** ★ | ★**终点 (J_BOOT1.pin1) + 极性 N/A** ★ | ★**钉位/装不装 (`J_BOOT1` DNP)** ★ | ★**`q3_storage_and_audio`** (★**hw.yaml · to=boss · due 2026-10-27 已逾期★**) | ★**老板** ★ | ★**拍启动存储档 (只 ADB push / 外挂 SPI-NOR)** ★ |
| 9 | `SPI_MOSI_BOOT` | ★**B** ★ | ★**终点 (J_BOOT1.pin3)** ★ | ★**同上** ★ | ★**`q3_storage_and_audio`** ★ | ★**老板** ★ | ★**同上** ★ |
| 10 | `SPI_MISO_BOOT` | ★**B** ★ | ★**终点 (J_BOOT1.pin4)** ★ | ★**同上** ★ | ★**`q3_storage_and_audio`** ★ | ★**老板** ★ | ★**同上** ★ |
| 11 | `KEY_CAM` | ★**B** ★ | ★**终点 (J_SOM_P4.3 + RC) + 极性 (低有效)** ★ | ★**钉位/装不装 (整件 DNP)** ★ | ★**产品是否做 CAM 键** (★**ISS-424 §6 Q-F 已问过 · 本单不重复问, 只点名★**) | ★**产品决策 (老板)** ★ | ★**拍「做 / 不做」; 若不做 ⇒ SW 侧要把 `KEY_CAM` 从必检网表摘掉** ★ |

★**★汇总数 (★机器可核★)★** ★

| ★口径★ | ★条数★ | ★网名★ |
|---|---:|---|
| ★**A 类 · SW 侧完全可收** ★ | ★**4** ★ | ★`BAT_DET` `PWR_GOOD` `ID_DETECT_0` `ID_DETECT_1` ★ |
| ★**B 类 · SW 侧可给条件式结论 (死因在别人手里)** ★ | ★**7** ★ | ★`LIGHT_5V` `LED_G` `LED_G_D` `SPI_SCLK_BOOT` `SPI_MOSI_BOOT` `SPI_MISO_BOOT` `KEY_CAM` ★ |
| ★**C 类 · SW 侧完全不可收** ★ | ★**0** ★ | ★— ★ |
| ★**死因归属 = SW 侧可收** ★ | ★**4** ★ | ★同上 A 类 ★ |
| ★**死因归属 = hw-lead / 布线器** ★ | ★**3** ★ | ★`LIGHT_5V` `LED_G` `LED_G_D` ★ |
| ★**死因归属 = 老板待拍 (need key)** ★ | ★**3** ★ | ★`SPI_*_BOOT` ×3 ⇒ ★**`q3_storage_and_audio`** ★ |
| ★**死因归属 = 产品决策** ★ | ★**1** ★ | ★`KEY_CAM` ★ |
| ★**死因归属 = MECH 侧** ★ | ★**0** ★ | ★★**★注意: `LED_G` / `LED_G_D` 的「`D_LED_G` 落位」这一半, 已被 main 2026-11-25 裁决锁死 (假设 B) ⇒ ★**MECH 侧不再是这 12 条的死因归属方**★ ⇒ ★**`state/fragments/mech.yaml` 的 `iss324_d_led_g_placement_decision` (due 2026-11-18 已逾期) 建议 main 关掉** ★ ★ |

★**★§4 一句话 (★给 main 的死因地图★)★**: ★**12 行里 SW 侧能完全收掉的 4 条, 死因分别是【过期登记 ×2】(A1 / W-4) 和【自研究新收 ×2】(`ID_DETECT_0/1`); 剩下 7 条的死因分布 = hw-lead 3 条 (板面补线 / 逃逸策略 / 几何) + 老板 3 条 (存储档) + 产品 1 条 (CAM 键) ⇒ ★**★⇒ 「C4 卡在 5 条不可判」这句话, 在今天已经变成「C4 卡在 3 个不同的人身上」** ★**

---

## §5 45 行表的建议追加块 (★ready-to-paste · ★只给建议值 · 一件不代拍★)

★**★用法 (★main 落★)★**: ★**本块是【追加块】, 请追加到 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` 的机器可读表之后 (★**不许改那一页的既有正文·那是 ISS-424 已签收件★**)★ ⇒ ★**追加块只改这 12 行的 `bucket_c4` / `fw_verdict` / `basis` / `confidence` / `evidence_grade` / `evidence_lines` 六个字段, 其余字段 (idx / net / domain / endpoints / l1 / ref_form / escape_margin_mm …) 一律不动** ★

★**★追加块 (★机器可读 · ★`bucket_c4` 全部是【建议值】, `c4_disposition` 一个字都没填★)★** ★

```json iss427-unc45-unjudgeable-append
{
 "schema": "iss427.unc45.unjudgeable.append.v1",
 "owner": "sw-lead",
 "issue": "ISS-427",
 "append_to": "SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md",
 "note": "★本块只覆盖 12 行的 6 个字段; 其余字段不动; bucket_c4 是建议值, c4_disposition 留空 = 老板未拍★",
 "rows": [
  {
   "net": "BAT_DET",
   "fw_verdict": "用",
   "fw_impact": "ADC 判决对象断 ⇒ 电量读数无硬件支撑 ⇒ SW_REQUIREMENTS M7-R6 判据失效",
   "bucket_c4": "可布",
   "bucket_status": "建议",
   "basis": "实测证据",
   "confidence": "中",
   "evidence_grade": "[实测]+[官网]",
   "evidence_lines": ["HW/netlist_v1.csv:186", "HW/PCB/FET3572C_PIN_TABLE.csv:39", "HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1851"],
   "axis_endpoint": "SARADC_VIN5 (J_SOM_P1.pin38, 球位 1AE17, 1.8V 域)",
   "axis_polarity": "N/A (纯阻容分压链)",
   "axis_placement": "N/A (四颗无源件)",
   "death_cause_owner": "SW 侧可收",
   "death_cause_ref": "A1=V-3 已拍 E (100k+60k+100nF) 并已落表 ⇒ ISS-322 的「A1 终点未定义」已过期",
   "if_boss_decides": "若 A1/V-3 改回 1M+1M ⇒ 终点不变, 桶仍可布, 但功能后果改写为「电池电压测不到」"
  },
  {
   "net": "LIGHT_5V",
   "fw_verdict": "用",
   "fw_impact": "相机模组 VCC5V 无 5V ⇒ 相机不出图 ⇒ 端到端测量无对象",
   "bucket_c4": "可布",
   "bucket_status": "建议",
   "basis": "实测证据",
   "confidence": "低",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": ["HW/netlist_v1.csv:288", "HW/netlist_v1.csv:289", "HW/netlist_v1.csv:160", "HW/BOM_v1.csv:60"],
   "axis_endpoint": "CONN_CAM.pin30 + CONN_CAM.pin31 = 相机模组 VCC5V (5.0V 轨)",
   "axis_polarity": "N/A (纯电源轨)",
   "axis_placement": "SW 不可收: D_ESD_LIGHT 整件 DNP + 「ESD 阵列 [待选型]」",
   "death_cause_owner": "hw-lead 侧",
   "death_cause_ref": "板面 5V 源缺失 (网表 LIGHT_5V 只有 3 行, RAIL_LIGHT_5V 是别名节点) + D_ESD_LIGHT DNP",
   "if_boss_decides": "若 hw-lead 补 5V 源并改走线 ⇒ 桶 = 可布; 若改「相机由另一侧供电」⇒ 终点要重写 ⇒ 桶退回不可判"
  },
  {
   "net": "LED_G",
   "fw_verdict": "用",
   "fw_impact": "绿灯不亮 (SoC GPIO4_B7_d → R_LED_G 55Ω → D_LED_G → GND)",
   "bucket_c4": "不可布",
   "bucket_status": "建议",
   "basis": "实测证据",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": ["HW/netlist_v1.csv:303", "HW/netlist_v1_pins.csv:349", "HW/PCB/FET3572C_PIN_TABLE.csv:319", "MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:113"],
   "axis_endpoint": "J_SOM_P4.pin19 (GPIO4_B7_d, 3.3V) → R_LED_G.1 → TP_LED_G.1",
   "axis_polarity": "3.3V 高有效; LED 阳极接 R_LED_G.2, 阴极接 GND",
   "axis_placement": "SW 不可收, 但位置半已被 main 2026-11-25 锁死 = 假设 B 位置不动",
   "death_cause_owner": "hw-lead 侧",
   "death_cause_ref": "J_SOM_P4 0.40mm 针距 ⇒ LED_G/LED_B 边缘净距 0.200mm ⇒ 挪 D_LED_G 解不了 ⇒ 归 hw-lead 逃逸策略 (不是 MECH)",
   "if_boss_decides": "若 hw-lead 改逃逸策略 ⇒ 桶 = 可布; 不改 ⇒ 桶 = 不可布"
  },
  {
   "net": "LED_G_D",
   "fw_verdict": "用",
   "fw_impact": "绿灯串联段断 ⇒ 绿灯不亮",
   "bucket_c4": "不可布",
   "bucket_status": "建议",
   "basis": "实测证据",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": ["HW/netlist_v1.csv:304", "HW/netlist_v1_pins.csv:176", "HW/netlist_v1_pins.csv:350", "MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72"],
   "axis_endpoint": "R_LED_G.2 → D_LED_G.1",
   "axis_polarity": "D_LED_G pad1 = 阳极 (LED_G_D) / pad2 = 阴极 (GND)",
   "axis_placement": "SW 不可收, 但位置半已被 main 2026-11-25 锁死 = 假设 B ⇒ 段长 93.492727 mm 不变",
   "death_cause_owner": "hw / 布线器 侧",
   "death_cause_ref": "93.492727 mm 直线段几何钉死 (93.30 mm 全是 X 向 = 跨板宽)",
   "if_boss_decides": "若 D_LED_G 挪位 (推翻假设 B) ⇒ 段长重算 ⇒ 桶重新判"
  },
  {
   "net": "PWR_GOOD",
   "fw_verdict": "用",
   "fw_impact": "充电板 PG (开漏) 断 ⇒ Q_PG 不导通 ⇒ 整机开不了机 ⇒ 一切板测做不了",
   "bucket_c4": "可布",
   "bucket_status": "建议",
   "basis": "实测证据",
   "confidence": "中",
   "evidence_grade": "[实测]+[官网]",
   "evidence_lines": ["HW/netlist_v1.csv:59", "HW/netlist_v1_pins.csv:304", "HW/netlist_v1_pins.csv:518", "HW/BOM_v1.csv:85"],
   "axis_endpoint": "Q_PG.pad1 = 栅极 G (DMP3098L 1=G/2=S/3=D); 对端 R_PU_PG.2 (10k 上拉) / TP_PG.1 / J_CHG.pin6 (BQ25896 PG)",
   "axis_polarity": "低有效: PG 低 ⇒ VGS≈-4.2V ⇒ 导通 ⇒ PWR_ON=BAT_SW 高 = 开机; PG 高 ⇒ VGS≈-0.9V ⇒ 关断",
   "axis_placement": "N/A (Q_PG 落位已定 84.80,29.50)",
   "death_cause_owner": "SW 侧可收",
   "death_cause_ref": "W-4=G-1 已由老板 2026-11-17 09:49 拍「写法 A」并真落表 ⇒ ISS-322 的「W-4 极性未定」已过期",
   "if_boss_decides": "若板面不按写法 A 重画 (维持 pad3=PWR_GOOD) ⇒ G/D 对调 ⇒ PG 高低都关 ⇒ 桶 = 不可布"
  },
  {
   "net": "ID_DETECT_0",
   "fw_verdict": "用",
   "fw_impact": "板版本 ID 位 0 读不出 ⇒ 板型识别失效 (降级方案 = 读 SoM 侧 eMMC/EEPROM 里的板型信息)",
   "bucket_c4": "可布",
   "bucket_status": "建议",
   "basis": "实测证据",
   "confidence": "中",
   "evidence_grade": "[实测]+[官网]+[媒体]",
   "evidence_lines": ["HW/PCB/FET3572C_PIN_TABLE.csv:33", "HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1845", "HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864", "HW/netlist_v1.csv:193"],
   "axis_endpoint": "J_SOM_P1.pin32 = SARADC_VIN2_HW_ID (球位 1AE19, 1.8V 域, General ADC2)",
   "axis_polarity": "不是 GPIO (SoM 引脚表 gpio 列 = —— ⇒ 不可 mux); 10k 上拉到 3.3V 超出 ADC 上限 AVDD18=1.8V ⇒ 跳线不装时过压",
   "axis_placement": "N/A (R_PU_ID0 at 83.70,17.50 / R_ID_JMP0 at 78.90,17.50)",
   "death_cause_owner": "SW 侧可收",
   "death_cause_ref": "本单自研究已收 (ISS-424 的「零数据 · 要不要问原厂」已不成立); 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead)",
   "if_boss_decides": "若不改编码网络 ⇒ 读出来恒为满量程/过压 ⇒ 桶虽仍可布, 但功能后果要写「板型识别失效 + SoC 球位过压风险」"
  },
  {
   "net": "ID_DETECT_1",
   "fw_verdict": "用",
   "fw_impact": "板版本 ID 位 1 读不出 ⇒ 板型识别失效 (降级方案 = 读 SoM 侧 eMMC/EEPROM 里的板型信息)",
   "bucket_c4": "可布",
   "bucket_status": "建议",
   "basis": "实测证据",
   "confidence": "中",
   "evidence_grade": "[实测]+[官网]+[媒体]",
   "evidence_lines": ["HW/PCB/FET3572C_PIN_TABLE.csv:37", "HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1849", "HW/netlist_v1.csv:197"],
   "axis_endpoint": "J_SOM_P1.pin36 = SARADC_VIN4 (球位 1AD17, 1.8V 域, General ADC4)",
   "axis_polarity": "不是 GPIO (gpio 列 = ——); 3.3V 上拉超出 ADC 上限 ⇒ 过压",
   "axis_placement": "N/A (R_PU_ID1 at 93.30,17.50 / R_ID_JMP1 at 88.50,17.50)",
   "death_cause_owner": "SW 侧可收",
   "death_cause_ref": "本单自研究已收; 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead)",
   "if_boss_decides": "同 ID_DETECT_0"
  },
  {
   "net": "SPI_SCLK_BOOT",
   "fw_verdict": "不可判",
   "fw_impact": "若 SoM 侧改用 SPI-NOR 启动 ⇒ 该腿断 = 砖; 但 J_BOOT1 整件 DNP 且启动存储类型/容量 = 待原厂 ⇒ 判不了",
   "bucket_c4": "不可判",
   "bucket_status": "建议",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[实测]",
   "evidence_lines": ["HW/netlist_v1.csv:202", "HW/netlist_v1_pins.csv:186", "SW/STORAGE_CAPACITY_MATRIX.md:83"],
   "axis_endpoint": "J_BOOT1.pin1 (焊盘位) · 串阻 R_SER_SPI_SCLK.2 (0Ω 必装) · 对端网名 SPI_SCLK",
   "axis_polarity": "N/A (数字总线)",
   "axis_placement": "SW 不可收: J_BOOT1 整件 DNP ⇒ 装不装 = 存储档决策",
   "death_cause_owner": "老板待拍",
   "death_cause_ref": "q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期)",
   "if_boss_decides": "若 Q3 拍「只 ADB push」⇒ J_BOOT1 整件 DNP ⇒ 无功能后果 ⇒ 建议 fw_verdict=不用 + bucket_c4=可布; 若拍「外挂 SPI-NOR」⇒ bucket_c4=不可布 (必须布通, 断了=砖)"
  },
  {
   "net": "SPI_MOSI_BOOT",
   "fw_verdict": "不可判",
   "fw_impact": "同 SPI_SCLK_BOOT",
   "bucket_c4": "不可判",
   "bucket_status": "建议",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[实测]",
   "evidence_lines": ["HW/netlist_v1.csv:206", "HW/netlist_v1_pins.csv:188"],
   "axis_endpoint": "J_BOOT1.pin3 · 串阻 R_SER_SPI_MOSI.2 (0Ω 必装) · 对端网名 SPI_MOSI",
   "axis_polarity": "N/A (数字总线)",
   "axis_placement": "SW 不可收: J_BOOT1 整件 DNP",
   "death_cause_owner": "老板待拍",
   "death_cause_ref": "q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期)",
   "if_boss_decides": "同 SPI_SCLK_BOOT"
  },
  {
   "net": "SPI_MISO_BOOT",
   "fw_verdict": "不可判",
   "fw_impact": "同 SPI_SCLK_BOOT",
   "bucket_c4": "不可判",
   "bucket_status": "建议",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[实测]",
   "evidence_lines": ["HW/netlist_v1.csv:208", "HW/netlist_v1_pins.csv:189"],
   "axis_endpoint": "J_BOOT1.pin4 · 串阻 R_SER_SPI_MISO.2 (0Ω 必装) · 对端网名 SPI_MISO",
   "axis_polarity": "N/A (数字总线)",
   "axis_placement": "SW 不可收: J_BOOT1 整件 DNP",
   "death_cause_owner": "老板待拍",
   "death_cause_ref": "q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期)",
   "if_boss_decides": "同 SPI_SCLK_BOOT"
  },
  {
   "net": "KEY_CAM",
   "fw_verdict": "不可判",
   "fw_impact": "若产品不做 CAM 键 ⇒ 无损失; SW_KEY_CAM/C_KEY_CAM 整件 DNP ⇒ 产品是否要这个键 = 未拍板",
   "bucket_c4": "不可判",
   "bucket_status": "建议",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[实测]",
   "evidence_lines": ["HW/netlist_v1.csv:324", "HW/netlist_v1.csv:325", "HW/netlist_v1_pins.csv:339", "HW/PCB/FET3572C_PIN_TABLE.csv:303"],
   "axis_endpoint": "J_SOM_P4.pin3 (GPIO0_C7_d, 3.3V, default_function=I2C3_SDA_M1_3V3 ⇒ 拿来做键要显式改 pinmux) → R_KEY_CAM.1 (10k 上拉) → SW_KEY_CAM.1 → C_KEY_CAM.1 (100nF RC)",
   "axis_polarity": "低有效 (按下到 GND), RC 消抖 τ≈1ms",
   "axis_placement": "SW 不可收: SW_KEY_CAM / C_KEY_CAM 整件 DNP ⇒ 装不装 = 产品决策",
   "death_cause_owner": "产品决策",
   "death_cause_ref": "ISS-424 §6 Q-F 已问过 (产品做不做 CAM 键)",
   "if_boss_decides": "若产品拍「不做」⇒ 建议 fw_verdict=不用 + bucket_c4=可布, 且 SW 侧须把 KEY_CAM 从 SW/tools/check_debug_header_fw_impact.py 的必检网表摘掉; 若拍「做」⇒ bucket_c4=可布 + FW 判据 = GPIO 边沿 + RC 消抖 + 长按"
  }
 ]
}
```

★**★追加块的四条使用纪律 (★main 落之前先读★)★** ★

1. ★**`bucket_c4` 是建议值, `bucket_status` 一律 = 「建议」, `c4_disposition` 一个字都没填** ⇒ ★**老板拍完才由 main 填 `c4_disposition`** ★
2. ★**追加块只碰 12 行的 6 个字段** ⇒ ★**ISS-424 的 45 行表其余 33 行 + 全部既有字段 = 一个字节都不许动** ★
2b. ★**★【必须先说清的一处方向性改动】★ 追加块里有 ★4 行的 `bucket_c4` 是从【可布】改成【不可判】★ (`SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` / `KEY_CAM`) ⇒ ★★这不是把行【做小】, 是把 ISS-424 自己的两条判据对齐★★** ★ ⇒ ★**ISS-424 §4-1 的桶定义逐字写的是: 不可判 = ★两侧任一没有结论★: 布线可行性口径未定 (终点/钉位/极性未拍板) ★**或 固件侧 0 数据**★ ⇒ 既不许当可布, 也不许进遗留清单** ★ ⇒ ★**而 §4-2 的桶表是 ISS-322 落桶逻辑的【原样复跑】(★那一版只看布线轴, 没套上面这条 固件侧 0 数据 ⇒ 不可判★) ⇒ 所以 §4-2 里那 4 行的「可布」与 §4-1 的判据本身是不自洽的** ★ ⇒ ★**本单【不代 ISS-424 改它·已签收件★】, 只把「按 §4-1 判据应该是什么样」摆出来 ⇒ ★**⇒ ★**追加块的方向 = 4 行从 可布 改 不可判 + 5 行从 不可判 改 可布/不可布 ⇒ 合起来是 ★**10 行动 + 1 行不动** (`ID_DETECT_0` / `ID_DETECT_1` 的桶本来就是「可布」, 本单只把它们的 `fw_verdict` 从「不可判」升到「用」) ★** ⇒ ★**⇒ 落进 ISS-424 页之前, 这 4 行的方向性改动请 main 先点头 (★见 §7 Q-8 附带一问★)** ★
3. ★**追加块落进 ISS-424 页之后, `SW/tools/check_sw_unc45_fw_usage.py` 的 T5 (R1/R2/R3 三道轴分离) 会重新吃到这 12 行的 `bucket_c4`** ⇒ ★**⇒ 落之前必须先跑一遍 `python3 SW/tools/check_sw_unc45_fw_usage.py` 看它今天红不红; ★**若它今天已红, 追加块只会让它更红 ⇒ 追加块要等它转绿再落** ★ ⇒ ★**本单【不改】那道闸 (已签收件)★**

---

## §6 自研究记录 (★查了哪些源 / 命中什么 / 为什么仍不可判 / 降级方案★)

★**★主裁决 (main Q1)**: ★**自研究, 零外发** ⇒ ★**老板 2026-11-12 02:02 政策「不再发信, 全靠自己查资料」⇒ 「等原厂回信」在本项目已不是一个合法选项** ★ ⇒ ★**本单【没有】发任何邮件 / 询价 / 问询 / 采购; 下面每一条「查了哪些源」都是本机实读 + 公开资料检索** ★

| ★条目★ | ★查了哪些源 (逐条)★ | ★命中什么★ | ★为什么仍不可判 / 降级方案★ |
|---|---|---|---|
| ★**`ID_DETECT_0` 终点** ★ | ★**① `HW/PCB/FET3572C_PIN_TABLE.csv` (项目库内 SoM 引脚表) ★**② `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt` (项目库内官方 PDF 抽取文本) ★**③ `HW/netlist_v1.csv` + `HW/netlist_v1_pins.csv` ★**④ 公开资料检索: 「RK3572 SARADC_VIN2_HW_ID hardware ID detection board revision」 ★ | ★**① `FET3572C_PIN_TABLE.csv:33` 逐字 `P1,32,1AE19,SARADC_VIN2_HW_ID,——,1.8V,General ADC2,SARADC_VIN2_HW_ID` ⇒ 终点 = SARADC ch2, 1.8V 域, ★**`gpio` 列 = `——` ⇒ 不可 mux 成 GPIO** ★**② 官方 datasheet `:1845` 逐字 `SARADC_IN2  1AE19` ⇒ 球位对得上 ★**③ 公开资料 (think-core RK3576 SoM 手册, 转述 Rockchip 官方 SARADC 口径) 逐字: 「SARADC_VIN2 is the board hardware ID, not brought out; SARADC_VIN4~7 can be used directly」⇒ ★**与本项目 SoM 把 ch2 引出来做板级 ID 的做法一致** ★**④ 公开资料 (RefCircuit) 给出「用一颗 ADC 脚 + 电阻分压码识别板版本」的标准做法 (12-bit 读数 ÷ 256 → rev 号) ⇒ 与本单建议的编码方案同构** ★ | ★**★终点已收 (不再是「不可判」)★** ⇒ ★**剩下的不可判只有【编码网络】(10k 上拉 + 0Ω 跳线 ⇒ 2 态 + 3.3V 过压) ⇒ 那是网表/BOM 的活 ⇒ 降级方案 = 「编码网络这趟改不动 ⇒ FW 侧降级为读 SoM 侧 eMMC/EEPROM 的板型信息, `ID_DETECT_0/1` 标 NC 并在遗留清单登记」** ★ |
| ★**`ID_DETECT_1` 终点** ★ | ★**同上一行** ★ | ★**`FET3572C_PIN_TABLE.csv:37` 逐字 `P1,36,1AD17,SARADC_VIN4,——,1.8V,General ADC4,SARADC_VIN4` + 官方 datasheet `:1849` 逐字 `SARADC_IN4  1AD17`** ★ | ★**★终点已收★** ⇒ ★**同上降级方案** ★ |
| ★**SARADC 输入电压上限 (极性轴)** ★ | ★**`HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt` §3.10 Table 3-16** ★ | ★**`:2864` 逐字 `Anglog Input Range  AIN  AVSS18  NA  AVDD18  V` ⇒ 输入范围 = AVSS18..AVDD18 = 0..1.8V; 同表 `:2863` 逐字 `Resolution  NA  12  NA  Bit` ⇒ 12-bit** ★ | ★**⇒ `R_PU_ID0/1` 把 1.8V 域的 ADC 脚拉到 3.3V = 过压 ⇒ 编码网络必须改 ⇒ ★**这一条是本单自曝的新问题, 已登记成 need (交 main), 本单不代拍改法** ★ |
| ★**启动存储类型 (SPI_*_BOOT)** ★ | ★**① `HW/netlist_v1.csv` L201~L210 (J_BOOT1 整件 DNP 的 note 逐字) ★**② `HW/netlist_v1_pins.csv` L186/L188/L189 (J_BOOT1 pin1/3/4) ★**③ `SW/STORAGE_CAPACITY_MATRIX.md` §1.4 (三档判定) ★**④ `HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt` (启动方式相关脚) ★**⑤ 公开资料检索: 「RK3572 SARADC_VIN2_HW_ID hardware ID detection board revision」 同批检索命中 Rockchip 官方 SARADC 口径 「SARADC_VIN0_BOOT is dedicated to setting the SYSTEMBOOT boot sequence and cannot be used for other functions」 ★ | ★**① 网表 note 逐字「★DNP: ★SoM 板载 eMMC/SD ⇒ 主板不挂 SPI-NOR 启动存储 (焊盘位可留作扩展)」 ★**② 板面实读 `J_BOOT1` at (126.30, 58.00) = 6 pad (4 信号 + VDD_3V3_IO + GND) ★**③ `STORAGE_CAPACITY_MATRIX.md:82` 逐字「只 ADB push (用 SoM 板载 eMMC/SD, 主板不挂存储) ⇒ 零动作 ⇒ 不卡」 ★**④ 官方 datasheet `:1841` 逐字 `SARADC_IN0_BOOT  1AF21` ⇒ ★**启动方式的选择在 SoC 自己的 `SARADC_IN0_BOOT` 脚上, 不在主板这 3 条腿** ★**⑤ 公开资料同批命中「SARADC_VIN0_BOOT is dedicated to setting the SYSTEMBOOT boot sequence」** ★ | ★**★启动存储档仍是老板的活 (`q3_storage_and_audio`) ⇒ 本单不代拍★** ⇒ ★**但本单【自研究】给出一条可用来降低依赖度的结论: ★**SoM 的启动方式由 SoC 自己的 `SARADC_IN0_BOOT` 决定 ⇒ 主板这 3 条 SPI 腿对「SoM 从板载 eMMC/SD 启动」零影响 ⇒ ⇒ 若 Q3 拍「只 ADB push」, 这 3 条【无功能后果】, 可以直接标 NC** ★ ⇒ ★**降级方案 = 「Q3 未拍前, 这 3 条在 C4 清单里登记为『待存储档拍板后二选一』, 不写死桶值」** ★ |
| ★**`D_LED_G` 落位 (钉位轴)** ★ | ★**① `HW/PCB/demo_mainboard.kicad_pcb` 板面实读 ★**② `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md` §1.1/§1.3/§6 ★**③ `state/fragments/pm.yaml` 的 `boss_dled_g_expose_decision_20261117` 答案 ★**④ `state/fragments/mech.yaml` 的 `iss324_d_led_g_placement_decision` ★ | ★**① 板面实读 `D_LED_G` at (101.25, 56.80), pad1=LED_G_D / pad2=GND; 同排 `D_LED_B` (95.55, 56.80) · `D_LED_R` (106.95, 56.80) ★**② MECH 页 `:72` 逐字 `93.492727 mm` (两套独立实现逐位吻合) + `:113` 逐字「`LED_G` 与 `LED_B` 的 0.200 mm 掐口不在器件侧, 在 `J_SOM_P4` 连接器的 0.40 mm 针距上」 ★**③ pm.yaml 答案逐字「按【假设 B (无光孔 / 位置不动)】推进 ⇒ 【本趟零板面动作】⇒ 位置这半现在定死」 ★**④ mech.yaml `:3335` 逐字「挪 `D_LED_G` 解不了它, 归 hw-lead 的逃逸策略」 ★ | ★**★落位轴已被 main 锁死 (位置不动) ⇒ 不再是死因★** ⇒ ★**⇒ 建议 main 关掉 `mech.yaml` 的 `iss324_d_led_g_placement_decision` (它已不占老板待拍位) ⇒ 本单只建议, 不代拍** ★ |
| ★**`Q_PG` 极性 (极性轴)** ★ | ★**① `HW/netlist_v1.csv:59` note 逐字 ★**② `HW/netlist_v1_pins.csv:304/305/306` ★**③ `HW/BOM_v1.csv:85` (DMP3098L) ★**④ `state/fragments/hw.yaml:7860` (G-1 已落表) ★**⑤ 板面实读 `Q_PG` pad→网 ★ | ★**① note 逐字「DMP3098L 厂商引脚序 ★**1=G / 2=S / 3=D**★ ⇒ pad1 = 栅极 G = PWR_GOOD」 ★**② 脚表逐字 `Q_PG.1 → PWR_GOOD` / `Q_PG.2 → BAT_SW` / `Q_PG.3 → PWR_ON` ★**③ BOM L85 = DMP3098L (Diodes Inc P-MOS SOT-23) ★**④ hw.yaml 逐字「G-1 已由老板 2026-11-17 09:49 拍板 (写法 A) 并真落表」 ★**⑤ ★**板面实读 = pad1→PWR_ON / pad2→BAT_SW / pad3→PWR_GOOD ⇒ 板面还是旧接法 (G/D 对调) ★** ★ | ★**★极性轴已收 (厂商引脚序 = 公开事实, 不是待拍项)★** ⇒ ★**⇒ 板面那 3 根线必须重画 (ISS-283 板侧清单 §③-2 已登记) ⇒ 那是板那一趟的动作, 不是本单的** ★ |
| ★**`BAT_DET` 终点 (终点轴)** ★ | ★**① `HW/netlist_v1.csv:181/183/184/186` ★**② `HW/netlist_v1_pins.csv:100/307/309/210` ★**③ `HW/BOM_v1.csv:27/86/87` ★**④ `DECISION_PENDING_2026-11-16.md:16` (A1 行) + `:207` (main 实跑 `V-3=E` rc=0) ★**⑤ `SW/ADC_CALIBER_TABLE.md:13-14` (SW 侧已有的 ADC 判据) ★**⑥ `HW/PCB/FET3572C_PIN_TABLE.csv:39` + 官方 datasheet `:1851` + `:2864` ★ | ★**① 网表 4 行给出完整分压链 (100k + 60k + 100nF) ★**② 脚表 4 行给出脚↔网 ★**③ BOM 三行全「必装」 ⇒ V-3=E 已落表 ★**④ A1 行逐字「★**E** (★唯一同时过漏电与比容差的选项…)」 ★**⑤ SW 侧已有判据: 「`BAT_DET` (唯一一条落在 SAR-ADC 脚上的装机链)」 ★**⑥ 终点 = `SARADC_VIN5` (球位 1AE17, 1.8V 域), ADC 输入上限 1.8V, 分压后 4.2V×60/160 = 1.575V ≤ 1.8V ✓ ★ | ★**★终点轴已收 (死因是过期登记)★** ⇒ ★**⇒ 建议桶 = 可布 (置信度 中) ⇒ 条件 = 布线器按 `J_SOM_P1.38 → C_DET_BAT.1` 这条终点重跑** ★ |
| ★**`LIGHT_5V` 终点 (终点轴)** ★ | ★**① `HW/netlist_v1.csv:160/288/289` ★**② `HW/netlist_v1_pins.csv:28/29/166` ★**③ `HW/BOM_v1.csv:60` ★**④ 板面实读 `LIGHT_5V` 网的所有焊盘 ★**⑤ `HW/netlist_v1.csv` 里 `RAIL_LIGHT_5V` 的全部出现 ★ | ★**① 网表 3 行: `RAIL_LIGHT_5V` ↔ `D_ESD_LIGHT` (DNP) · `CONN_CAM pin30` ↔ `RAIL_LIGHT_5V` · `CONN_CAM pin31` ↔ `RAIL_LIGHT_5V` ★**② 脚表 3 行 ★**③ BOM L60 = `D_ESD_LIGHT` DNP-不装, note 逐字「方案A/B 二选一或预留位; 板上有位置但首版不贴」 ★**④ ★**板面 `LIGHT_5V` 网只有 3 个焊盘: `D_ESD_LIGHT.1` / `CONN_CAM.30` / `CONN_CAM.31` ⇒ ★**没有任何 5V 源落在这张网上** ★**⑤ `RAIL_LIGHT_5V` 在整张网表里只出现这 3 次 ⇒ 它是别名节点, 不是一条有源的轨 ★ | ★**★终点轴已收 (CONN_CAM.30/31 = 相机 VCC5V)★** ⇒ ★**★但本单自曝一个板面事实: 相机 VCC5V 在板面上【无源】⇒ 这不是「口径未定」, 是「板面缺一条 5V 供电路径」⇒ 归 hw-lead ⇒ 降级方案 = 「若这趟补不上 ⇒ 相机不出图 ⇒ 端到端 <60ms 测量无对象 ⇒ 必须在遗留清单里显式登记」** ★ |
| ★**`KEY_CAM` 终点 (终点轴)** ★ | ★**① `HW/netlist_v1.csv:324/325/328` ★**② `HW/netlist_v1_pins.csv:122/247/339/443` ★**③ `HW/PCB/FET3572C_PIN_TABLE.csv:303` (P4,3) ★**④ `SW/tools/check_debug_header_fw_impact.py:49` (SW 侧必检网表里已经写了 `KEY_CAM`) ★ | ★**① 网表 3 行 (J_SOM_P4 pin3 / SW_KEY_CAM / C_KEY_CAM) ★**② 脚表 4 行 (10k 上拉 + 100nF RC) ★**③ SoM 引脚表逐字 `P4,3,1T23,GPIO0_C7_d,GPIO0_C7_d,3.3V,GPIO0_C7_d,I2C3_SDA_M1_3V3` ⇒ ★**该脚 default_function 是 I2C3_SDA ⇒ 拿来做键必须显式改 pinmux** ★**④ SW 侧闸的必检网表里已经写了 `KEY_CAM` ⇒ 「闸的必检表」≠「产品功能需求」★ | ★**★终点轴已收★** ⇒ ★**剩下的不可判 = 产品做不做这个键 ⇒ 降级方案 = 「若产品拍不做 ⇒ SW 侧必须把 `KEY_CAM` 从 `SW/tools/check_debug_header_fw_impact.py` 的必检网表里摘掉, 否则那道闸恒红」** ★ |

★**★§6 一句话 (★自研究的边界★)★**: ★**本单查完了【终点轴】和【极性轴】能查的 12 条中的 11 条 (只有 `KEY_CAM` 的「装不装」是纯产品决策, 但它的终点轴照样查完了) ⇒ ★**⇒ 「不可判」这个词, 在这 12 条上, 从「查不到」变成了「不该由 SW 查」** ★**

---

## §7 留给 main 的问句 (★一条都不代拍★)

★**以下每条都是【本单查到的事实 ⇒ 需要 main / 老板拍的口径】, 本单【没有】给答案★** ★

1. ★**Q-1 · `bucket_c4` 的最终值谁拍? ★** — ★**本单只给了 12 行的建议桶值 + 置信度 + 条件, 一个值都没代拍** ★ ⇒ ★**`bucket_status` 一律 = 「建议」, `c4_disposition` 一个字都没填** ★
2. ★**Q-2 · ★**ISS-322 那张硬编码 `PENDING` 清单要不要重跑? ★** — ★**`logs/iss322/scripts/build_table45.py` L83~L93 把 5 条的死因写死在源码里 ⇒ ★**其中 A1 (BAT_DET) 与 W-4 (Q_PG 极性) 早在 2026-11-17 09:49 就被落表关掉了 ⇒ ⇒ 「5 条不可判」这个数本身已经过期 ⇒ ★**建议 main 派单重跑落桶 (★**本单不碰那个脚本·它不是 SW 的分片, 也不是本单的交付物★**) ★
3. ★**Q-3 · `ID_DETECT_0/1` 的编码网络谁改? ★** — ★**本单查到: 10k 上拉到 3.3V 打进 1.8V 域 ADC = 过压 + 只有 2 态 ⇒ 建议改成 0~1.8V 内的分压码 ⇒ ★**这是网表/BOM 的活 (hw-lead) ⇒ 本单只登记, 不代拍改法** ★
4. ★**Q-4 · `mech.yaml` 的 `iss324_d_led_g_placement_decision` 能不能关? ★** — ★**main 2026-11-25 00:1x 已裁「假设 B = 位置不动」⇒ 位置半已定死 ⇒ ★**该 need 已不占老板待拍位 ⇒ 建议 main 关掉 (★**本单只建议, 不代拍★**) ★
5. ★**Q-5 · `LED_G` 的死因归属要不要从 MECH 改到 hw-lead? ★** — ★**ISS-324 cont2 已实测: 0.200 mm 掐口在 `J_SOM_P4` 的 0.40 mm 针距上 ⇒ 挪 `D_LED_G` 解不了 ⇒ ★**建议 main 把这条的归属改写 (★**本单只建议★**) ★
6. ★**Q-6 · `LIGHT_5V` 的相机 5V 源谁来补? ★** — ★**板面 `LIGHT_5V` 网只有 3 个焊盘, 无 5V 源 ⇒ ★**建议 main 派给 hw-lead 进板那一趟的板侧清单 (★**本单不代拍, 也不改网表★**) ★
7. ★**Q-7 · `KEY_CAM` 不做的话, SW 侧那道闸谁去摘? ★** — ★**`SW/tools/check_debug_header_fw_impact.py:49` 把 `KEY_CAM` 写进了必检网表 ⇒ 若产品拍「不做」⇒ ★**那道闸会恒红 ⇒ 摘的动作在 sw-lead 地界, 但要等产品先拍 ⇒ 本单只点名, 不动那个闸 (★**它是既有闸, 本单不许改★**) ★
8. ★**Q-8 · §5 的追加块什么时候落? ★** — ★**落进 ISS-424 页之前必须先跑 `python3 SW/tools/check_sw_unc45_fw_usage.py` 看它今天红不红 ⇒ ★**若已红 ⇒ 追加块会把它弄得更红 ⇒ 建议等它转绿再落 ⇒ 本单【不碰】那道闸 (已签收件)** ★ ★**★附带一问 (★方向性改动, 请 main 点头★): 追加块里有 ★4 行 (`SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` / `KEY_CAM`) 的 `bucket_c4` 是从【可布】改成【不可判】★★ ⇒ ★★这不是把行【做小】, 是把 ISS-424 自己的两条判据对齐★★ ⇒ ISS-424 §4-1 的桶定义逐字写「不可判 = 两侧任一没有结论 … 或 固件侧 0 数据 ⇒ 既不许当可布」; 而 §4-2 的桶表是 ISS-322 落桶逻辑的【原样复跑】(★只看布线轴, 没套上面这条★) ⇒ ★**⇒ 那 4 行的现值「可布」与 ISS-424 自己的判据不自洽 ⇒ 本单【不代 ISS-424 改它·已签收件★】, 只在追加块里按 §4-1 判据给建议值 ⇒ ★**⇒ 落进 ISS-424 页之前, 请 main 先点头这 4 行的方向** ★
9. ★**Q-9 · 本单这张三轴表要不要随 Gerber 评审页一起交? ★** — ★**本单给的是【这 12 条的规格该怎么写】, 不是评审页本身 ⇒ 挂不挂、怎么排版, 由 main 决定** ★

---

## §8 证据分级 + 复现命令 + 边界自证

### §8-1 ★证据分级定义 (★本单口径★)

| ★档★ | ★含义★ |
|---|---|
| ★**[实测]** ★ | ★**本机实跑/实读得到的数字或逐字文本 (网表行、脚表行、板面坐标、官方 PDF 抽取文本、已落表的裁决)** ★ |
| ★**[官网]** ★ | ★**厂商官方文档/官方引脚表/官方数据手册** ★ |
| ★**[媒体]** ★ | ★**公开的第三方资料 (模组手册转载、公开技术文章)** ★ |
| ★**[推算]** ★ | ★**由实测/官网事实推导出来的结论 (推导链在本页写明)** ★ |
| ★**[0数据]** ★ | ★**查不到 ⇒ 必须写降级方案, 不许只写「0 数据」三个字** ★ |

★**★本单【没有】一条结论落在 [0数据] ⇒ 因为本单把「查不到」的部分全部转成了「条件式结论 + 降级方案」** ★

### §8-2 ★复现命令 (★逐条 · 本单实跑★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ① 板三证 (零写板硬基线)
md5sum HW/PCB/demo_mainboard.kicad_pcb
stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb
# ⇒ 611b869e13518c3c023fb178f91a0075 / 4940213 / 2026-11-06 07:07:17.362193413

# ② 网表 / 脚表 / BOM 三 md5 (零落表硬基线)
md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
# ⇒ 6aee500e60ba0732f83a9cf557ba90ab / 9174309df1ec9411ac8e8d9e80ee386a / 5b9993992405904a60ac96a020b375d8

# ③ 12 条的网表行 (终点轴真源)
grep -n ",BAT_DET,\|,LIGHT_5V,\|,LED_G,\|,LED_G_D,\|,PWR_GOOD,\|,ID_DETECT_0,\|,ID_DETECT_1,\|,SPI_SCLK_BOOT,\|,SPI_MOSI_BOOT,\|,SPI_MISO_BOOT,\|,KEY_CAM," HW/netlist_v1.csv

# ④ 12 条的脚表行 (脚级真源)
grep -n ",ID_DETECT_0,\|,ID_DETECT_1,\|,Q_PG,\|,LIGHT_5V,\|,LED_G_D," HW/netlist_v1_pins.csv

# ⑤ SoM 引脚表 (终点轴的物理语义)
awk -F, 'NR==1 || ($1=="P1" && ($2=="32"||$2=="36"||$2=="38")) || ($1=="P4" && ($2=="19"||$2=="3"))' HW/PCB/FET3572C_PIN_TABLE.csv

# ⑥ SoC 官方手册 (球位 + SARADC 输入范围)
sed -n '1838,1856p' HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt
sed -n '2860,2870p' HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt

# ⑦ 板面真源 (落位 + pad→网) ★只读★
python3 tmp/iss427/parse_board3.py        # ⇒ logs/iss427/board_readout3.json
python3 tmp/iss427/net_pads.py            # ⇒ logs/iss427/board_net_pads.txt

# ⑧ ISS-322 的硬编码 PENDING 清单 (★「过期登记」的证据★)
sed -n '83,93p' logs/iss322/scripts/build_table45.py

# ⑨ 板那一趟的板侧清单 (ISS-283 G-1/G-5 的落表证据)
grep -n "R_BAT_DET\|C_DET_BAT\|D_ESD_LIGHT\|D_ESD_USB_D\|Q_PG" HW/BOM_v1.csv

# ⑩ 本单新闸 (零挂链 · 人工触发)
python3 SW/tools/check_sw_unc45_unjudgeable_closure.py --selftest
python3 SW/tools/check_sw_unc45_unjudgeable_closure.py

# ⑪ 零挂链自证 (本闸不在门禁链里)
grep -c check_sw_unc45_unjudgeable_closure state/gate_check.py    # ⇒ 0
```

### §8-3 ★边界自证 (★零写板 · 零落表 · 零改既有闸 · 零改 ISS-424 已签收件 · 零挂链 · 零外发 · 未代拍★)

| 边界 | 自证 |
|---|---|
| ★**零写板** ★ | ★**官方板三证收工前逐字复核 (见交卷页 B5): md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` / mtime `2026-11-06 07:07:17.362193413`** ★ |
| ★**零落表** ★ | ★**网表 / 脚表 / BOM 三 md5 收工前逐字复核: `6aee500e…` / `9174309d…` / `5b999399…`; 本单只写 `state/fragments/sw.yaml` (自己分片), 没写别人分片** ★ |
| ★**零改既有闸 / 既有页正文** ★ | ★**只新建本页 + 新闸 + 交卷页; `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` (ISS-424 已签收件) 与 `SW/tools/check_sw_unc45_fw_usage.py` (ISS-424 已签收闸) 一个字节都没改 (md5 收工前复核)** ★ |
| ★**零挂链** ★ | ★**`grep -c check_sw_unc45_unjudgeable_closure state/gate_check.py` = 0** ★ |
| ★**零外发** ★ | ★**没有发任何邮件 / 询价 / 问询 / 采购; §6 的自研究全部是本机实读 + 公开资料检索** ★ |
| ★**未代拍** ★ | ★**`bucket_c4` 只是建议值 + 置信度 + 条件; `bucket_status` 一律「建议」; `c4_disposition` 一个字都没填; §7 的 9 条问句全部留给 main** ★ |
| ★**沙盒落项目盘** ★ | ★**所有脚本输出落 `tmp/iss427/` + `logs/iss427/` (★`/tmp` 有 userquota 且本机配额已打满 ⇒ 落 `/tmp` 会出假读数 rc=120 / 0 字节★)** ★ |

### §8-4 ★官方板三证 (★基线 = 本单开跑前取的, 收工前逐字复核★)

| 项 | 值 |
|---|---|
| md5 | ★`611b869e13518c3c023fb178f91a0075` ★ |
| size | ★`4940213` ★ |
| mtime | ★`2026-11-06 07:07:17.362193413` (epoch `1793920037.362193346`) ★ |

---

## ★机器可读表 (★新闸 `SW/tools/check_sw_unc45_unjudgeable_closure.py` 就吃这一块★)

```json iss427-unc45-unjudgeable-table
{
 "schema": "iss427.unc45.unjudgeable.v1",
 "generated_at": "2026-11-30T00:5x+08:00",
 "owner": "sw-lead",
 "issue": "ISS-427",
 "axis_names": ["终点", "极性", "钉位"],
 "axis_verdicts": ["SW可收", "SW不可收", "N/A"],
 "sw_collectable_classes": ["A", "B", "C"],
 "death_cause_owners": ["SW 侧可收", "hw-lead 侧", "hw / 布线器 侧", "老板待拍", "产品决策", "MECH 侧"],
 "buckets_c4": ["可布", "不可布", "不可判"],
 "confidence": ["高", "中", "低"],
 "evidence_grades": ["[实测]", "[推算]", "[官网]", "[媒体]", "[0数据]"],
 "positive_control_net": "BAT_DET",
 "board_baseline": {
  "md5": "611b869e13518c3c023fb178f91a0075",
  "size": 4940213,
  "mtime": 1793920037.3621933
 },
 "netlist_baseline": {
  "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
  "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
  "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8"
 },
 "iss424_truth_md5": "36ac28907c8e729ce700f5819bebf8b2",
 "expected_rows": [
  ["C4", "BAT_DET"], ["C4", "LIGHT_5V"], ["C4", "LED_G"], ["C4", "LED_G_D"], ["C4", "PWR_GOOD"],
  ["FW", "ID_DETECT_0"], ["FW", "ID_DETECT_1"], ["FW", "SPI_SCLK_BOOT"], ["FW", "SPI_MOSI_BOOT"],
  ["FW", "SPI_MISO_BOOT"], ["FW", "LED_G"], ["FW", "KEY_CAM"]
 ],
 "summary": {
  "n_rows": 12,
  "n_unique_nets": 11,
  "n_class_A": 4,
  "n_class_B": 7,
  "n_class_C": 0,
  "key_number": "4/11",
  "sw_full_collectable": ["BAT_DET", "PWR_GOOD", "ID_DETECT_0", "ID_DETECT_1"],
  "stale_death_causes": ["BAT_DET", "PWR_GOOD", "LED_G_D"],
  "self_research_newly_closed": ["ID_DETECT_0", "ID_DETECT_1"],
  "owner_map": {
   "SW 侧可收": 4,
   "hw-lead 侧": 2,
   "hw / 布线器 侧": 1,
   "老板待拍": 3,
   "产品决策": 1,
   "MECH 侧": 0
  }
 },
 "rows": [
  {
   "row_id": "C4-1",
   "list": "C4",
   "net": "BAT_DET",
   "sw_collectable": "A",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "J_SOM_P1.pin38 = SARADC_VIN5 (球位 1AE17, 1.8V 域, General ADC5) ← R_BAT_DET_1 100k / R_BAT_DET_2 60k / C_DET_BAT 100nF", "confidence": "高", "evidence_grade": "[实测]+[官网]", "evidence_lines": ["HW/netlist_v1.csv:186", "HW/netlist_v1_pins.csv:210", "HW/PCB/FET3572C_PIN_TABLE.csv:39", "HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1851"]},
   "axis_polarity": {"verdict": "N/A", "candidate": "纯阻容分压链, 无有源器件 ⇒ 无极性轴", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:181", "HW/netlist_v1.csv:184"]},
   "axis_placement": {"verdict": "N/A", "candidate": "四颗无源件, 落位不构成死因", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/BOM_v1.csv:27", "HW/BOM_v1.csv:86"]},
   "death_cause_owner": "SW 侧可收",
   "death_cause_ref": "A1=V-3 已拍 E (100k+60k+100nF) 并已落表 ⇒ ISS-322 的「A1 终点未定义」已过期",
   "suggest_bucket_c4": "可布",
   "bucket_status": "建议",
   "confidence": "中",
   "evidence_grade": "[实测]+[官网]",
   "evidence_lines": ["HW/netlist_v1.csv:186", "HW/BOM_v1.csv:86", "DECISION_PENDING_2026-11-16.md:16"],
   "if_boss_decides": "若 A1/V-3 改回 1M+1M ⇒ 终点不变, 桶仍可布, 但功能后果改写为「电池电压测不到」",
   "l1_zero_claim": false
  },
  {
   "row_id": "C4-2",
   "list": "C4",
   "net": "LIGHT_5V",
   "sw_collectable": "B",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "CONN_CAM.pin30 + CONN_CAM.pin31 = 相机模组 VCC5V (5.0V 轨, 两针并联载流)", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:288", "HW/netlist_v1.csv:289", "HW/netlist_v1_pins.csv:28"]},
   "axis_polarity": {"verdict": "N/A", "candidate": "纯电源轨, 无极性轴", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:288"]},
   "axis_placement": {"verdict": "SW不可收", "candidate": "D_ESD_LIGHT 整件 DNP + 「ESD 阵列 [待选型]」+ note「随光机接口确认后定」", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:160", "HW/BOM_v1.csv:60"]},
   "death_cause_owner": "hw-lead 侧",
   "death_cause_ref": "板面 LIGHT_5V 网只有 3 个焊盘且无 5V 源 ⇒ 相机 VCC5V 无源; D_ESD_LIGHT 是 2 脚对地 ESD 不是过路器件",
   "suggest_bucket_c4": "可布",
   "bucket_status": "建议",
   "confidence": "低",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": ["HW/netlist_v1.csv:160", "HW/BOM_v1.csv:60", "HW/netlist_v1_pins.csv:166"],
   "if_boss_decides": "若 hw-lead 补 5V 源并改走线 ⇒ 桶 = 可布; 若改「相机由另一侧供电」⇒ 终点要重写 ⇒ 桶退回不可判",
   "l1_zero_claim": false
  },
  {
   "row_id": "C4-3",
   "list": "C4",
   "net": "LED_G",
   "sw_collectable": "B",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "J_SOM_P4.pin19 (GPIO4_B7_d, 3.3V) → R_LED_G.1 → TP_LED_G.1", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:303", "HW/netlist_v1_pins.csv:349", "HW/PCB/FET3572C_PIN_TABLE.csv:319"]},
   "axis_polarity": {"verdict": "SW可收", "candidate": "3.3V 高有效推挽驱动; LED 阳极接 R_LED_G.2, 阴极接 GND (板面 D_LED_G pad1=LED_G_D / pad2=GND 实读一致)", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1_pins.csv:176", "HW/netlist_v1_pins.csv:177"]},
   "axis_placement": {"verdict": "SW不可收", "candidate": "D_LED_G 落位已由 main 2026-11-25 锁死 = 假设 B「位置不动」⇒ 现位 (101.25, 56.80) 有效 ⇒ 钉位轴本身已不是死因", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:126"]},
   "death_cause_owner": "hw-lead 侧",
   "death_cause_ref": "J_SOM_P4 0.40mm 针距 ⇒ LED_G/LED_B 边缘净距 0.200mm ⇒ 挪 D_LED_G 解不了 ⇒ 归 hw-lead 逃逸策略 (不是 MECH)",
   "suggest_bucket_c4": "不可布",
   "bucket_status": "建议",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": ["HW/netlist_v1.csv:303", "MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:113", "state/fragments/mech.yaml:3335"],
   "if_boss_decides": "若 hw-lead 改逃逸策略 ⇒ 桶 = 可布; 不改 ⇒ 桶 = 不可布 ⇒ 无论改不改, 这条都不再是「不可判」",
   "l1_zero_claim": true
  },
  {
   "row_id": "C4-4",
   "list": "C4",
   "net": "LED_G_D",
   "sw_collectable": "B",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "R_LED_G.2 → D_LED_G.1 (绿灯串联段, 55Ω ±1% → LED 阳极)", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:304", "HW/netlist_v1_pins.csv:350"]},
   "axis_polarity": {"verdict": "SW可收", "candidate": "D_LED_G pad1 = 阳极 (LED_G_D) / pad2 = 阴极 (GND)", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1_pins.csv:176", "HW/netlist_v1_pins.csv:177"]},
   "axis_placement": {"verdict": "SW不可收", "candidate": "位置 = (101.25, 56.80) ⇒ 段长 R_LED_G.2 (7.50, 62.60) → D_LED_G.1 (100.80, 56.60) = 93.492727 mm (ISS-324 两套独立实现逐位吻合)", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72", "MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:126"]},
   "death_cause_owner": "hw / 布线器 侧",
   "death_cause_ref": "93.492727 mm 直线段几何钉死 (93.30 mm 全是 X 向 = 跨板宽)",
   "suggest_bucket_c4": "不可布",
   "bucket_status": "建议",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": ["HW/netlist_v1.csv:304", "MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72"],
   "if_boss_decides": "若 D_LED_G 挪位 (推翻 main 的假设 B) ⇒ 段长重算 ⇒ 桶重新判; 若位置不动 ⇒ 桶 = 不可布",
   "l1_zero_claim": false
  },
  {
   "row_id": "C4-5",
   "list": "C4",
   "net": "PWR_GOOD",
   "sw_collectable": "A",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "Q_PG.pad1 = 栅极 G (DMP3098L 1=G/2=S/3=D); 对端 R_PU_PG.2 (10k 上拉到 VDD_3V3_IO) / TP_PG.1 / J_CHG.pin6 (BQ25896 PG 开漏)", "confidence": "高", "evidence_grade": "[实测]+[官网]", "evidence_lines": ["HW/netlist_v1.csv:59", "HW/netlist_v1_pins.csv:304", "HW/netlist_v1_pins.csv:518", "HW/BOM_v1.csv:85"]},
   "axis_polarity": {"verdict": "SW可收", "candidate": "低有效: PG 低 ⇒ VGS≈-4.2V ⇒ 导通 ⇒ PWR_ON=BAT_SW 高 = 开机; PG 高 ⇒ VGS≈-0.9V ⇒ 关断; ★板面现在画的是旧接法 (pad1→PWR_ON / pad3→PWR_GOOD) ⇒ 板那一趟必须重画这 3 根线", "confidence": "高", "evidence_grade": "[实测]+[官网]", "evidence_lines": ["HW/netlist_v1.csv:59", "HW/netlist_v1_pins.csv:305", "HW/netlist_v1_pins.csv:306"]},
   "axis_placement": {"verdict": "N/A", "candidate": "Q_PG 落位已定 (84.80, 29.50) ⇒ 钉位不是死因", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1_pins.csv:304"]},
   "death_cause_owner": "SW 侧可收",
   "death_cause_ref": "W-4=G-1 已由老板 2026-11-17 09:49 拍「写法 A」并真落表 ⇒ ISS-322 的「W-4 Q_PG.3 极性未定」已过期",
   "suggest_bucket_c4": "可布",
   "bucket_status": "建议",
   "confidence": "中",
   "evidence_grade": "[实测]+[官网]",
   "evidence_lines": ["HW/netlist_v1.csv:59", "state/fragments/hw.yaml:7860"],
   "if_boss_decides": "若板面不按写法 A 重画 (维持 pad3=PWR_GOOD) ⇒ G/D 对调 ⇒ PG 高低都关 ⇒ 桶 = 不可布",
   "l1_zero_claim": false
  },
  {
   "row_id": "FW-1",
   "list": "FW",
   "net": "ID_DETECT_0",
   "sw_collectable": "A",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "J_SOM_P1.pin32 = SARADC_VIN2_HW_ID (球位 1AE19, 1.8V 域, General ADC2) ← R_PU_ID0.1 / R_ID_JMP0.1 / TP_ID.1; 物理语义 = 板级版本 ID 位 0, 用模拟电压码读, 不是 GPIO", "confidence": "高", "evidence_grade": "[实测]+[官网]+[媒体]", "evidence_lines": ["HW/PCB/FET3572C_PIN_TABLE.csv:33", "HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1845", "HW/netlist_v1.csv:193", "HW/netlist_v1_pins.csv:208"]},
   "axis_polarity": {"verdict": "SW可收", "candidate": "不是 GPIO (SoM 引脚表 gpio 列 = —— ⇒ 不可 mux); R_PU_ID0 上拉到 VDD_3V3_IO = 3.3V 而 SARADC 上限 = AVDD18 = 1.8V ⇒ 跳线不装时过压; 编码只有 2 态 ⇒ 须改分压码", "confidence": "高", "evidence_grade": "[实测]+[官网]", "evidence_lines": ["HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864", "HW/netlist_v1_pins.csv:375", "HW/netlist_v1.csv:195"]},
   "axis_placement": {"verdict": "N/A", "candidate": "R_PU_ID0 at (83.70, 17.50) / R_ID_JMP0 at (78.90, 17.50) ⇒ 落位已定", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1_pins.csv:375", "HW/netlist_v1_pins.csv:325"]},
   "death_cause_owner": "SW 侧可收",
   "death_cause_ref": "本单自研究已收 (ISS-424 的「零数据 · 要不要问原厂」已不成立); 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead)",
   "suggest_bucket_c4": "可布",
   "bucket_status": "建议",
   "confidence": "中",
   "evidence_grade": "[实测]+[官网]+[媒体]",
   "evidence_lines": ["HW/PCB/FET3572C_PIN_TABLE.csv:33", "HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864"],
   "if_boss_decides": "若不改编码网络 ⇒ 读出来恒为满量程/过压 ⇒ 桶虽仍可布, 但功能后果要写「板型识别失效 + SoC 球位过压风险」",
   "l1_zero_claim": true
  },
  {
   "row_id": "FW-2",
   "list": "FW",
   "net": "ID_DETECT_1",
   "sw_collectable": "A",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "J_SOM_P1.pin36 = SARADC_VIN4 (球位 1AD17, 1.8V 域, General ADC4) ← R_PU_ID1.1 / R_ID_JMP1.1; 物理语义 = 板级版本 ID 位 1, 同样是模拟电压码读", "confidence": "高", "evidence_grade": "[实测]+[官网]+[媒体]", "evidence_lines": ["HW/PCB/FET3572C_PIN_TABLE.csv:37", "HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:1849", "HW/netlist_v1.csv:197", "HW/netlist_v1_pins.csv:209"]},
   "axis_polarity": {"verdict": "SW可收", "candidate": "不是 GPIO (gpio 列 = ——); 3.3V 上拉超出 ADC 上限 ⇒ 过压", "confidence": "高", "evidence_grade": "[实测]+[官网]", "evidence_lines": ["HW/RK3572_PIN_TABLE/rk3572_datasheet_V1.1.txt:2864", "HW/netlist_v1_pins.csv:377"]},
   "axis_placement": {"verdict": "N/A", "candidate": "R_PU_ID1 at (93.30, 17.50) / R_ID_JMP1 at (88.50, 17.50) ⇒ 落位已定", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1_pins.csv:377", "HW/netlist_v1_pins.csv:327"]},
   "death_cause_owner": "SW 侧可收",
   "death_cause_ref": "本单自研究已收; 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead)",
   "suggest_bucket_c4": "可布",
   "bucket_status": "建议",
   "confidence": "中",
   "evidence_grade": "[实测]+[官网]+[媒体]",
   "evidence_lines": ["HW/PCB/FET3572C_PIN_TABLE.csv:37", "HW/netlist_v1.csv:197"],
   "if_boss_decides": "同 ID_DETECT_0",
   "l1_zero_claim": true
  },
  {
   "row_id": "FW-3",
   "list": "FW",
   "net": "SPI_SCLK_BOOT",
   "sw_collectable": "B",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "J_BOOT1.pin1 (6 焊盘焊盘位) · 串阻 R_SER_SPI_SCLK.2 (0Ω 必装) · 对端网名 SPI_SCLK", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:202", "HW/netlist_v1_pins.csv:186", "HW/netlist_v1_pins.csv:422"]},
   "axis_polarity": {"verdict": "N/A", "candidate": "数字总线, 无板级极性轴", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:202"]},
   "axis_placement": {"verdict": "SW不可收", "candidate": "J_BOOT1 整件 DNP (note 逐字「SoM 板载 eMMC/SD ⇒ 主板不挂 SPI-NOR 启动存储」) ⇒ 装不装 = 存储档决策", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1_pins.csv:186", "SW/STORAGE_CAPACITY_MATRIX.md:83"]},
   "death_cause_owner": "老板待拍",
   "death_cause_ref": "q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期)",
   "suggest_bucket_c4": "不可判",
   "bucket_status": "建议",
   "confidence": "低",
   "evidence_grade": "[实测]",
   "evidence_lines": ["HW/netlist_v1.csv:202", "HW/netlist_v1_pins.csv:186"],
   "if_boss_decides": "若 Q3 拍「只 ADB push」⇒ J_BOOT1 整件 DNP ⇒ 无功能后果 ⇒ 建议 fw_verdict=不用 + bucket_c4=可布; 若拍「外挂 SPI-NOR」⇒ bucket_c4=不可布 (必须布通, 断了=砖)",
   "l1_zero_claim": false
  },
  {
   "row_id": "FW-4",
   "list": "FW",
   "net": "SPI_MOSI_BOOT",
   "sw_collectable": "B",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "J_BOOT1.pin3 · 串阻 R_SER_SPI_MOSI.2 (0Ω 必装) · 对端网名 SPI_MOSI", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:206", "HW/netlist_v1_pins.csv:188", "HW/netlist_v1_pins.csv:420"]},
   "axis_polarity": {"verdict": "N/A", "candidate": "数字总线, 无板级极性轴", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:206"]},
   "axis_placement": {"verdict": "SW不可收", "candidate": "J_BOOT1 整件 DNP", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1_pins.csv:188"]},
   "death_cause_owner": "老板待拍",
   "death_cause_ref": "q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期)",
   "suggest_bucket_c4": "不可判",
   "bucket_status": "建议",
   "confidence": "低",
   "evidence_grade": "[实测]",
   "evidence_lines": ["HW/netlist_v1.csv:206", "HW/netlist_v1_pins.csv:188"],
   "if_boss_decides": "同 SPI_SCLK_BOOT",
   "l1_zero_claim": false
  },
  {
   "row_id": "FW-5",
   "list": "FW",
   "net": "SPI_MISO_BOOT",
   "sw_collectable": "B",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "J_BOOT1.pin4 · 串阻 R_SER_SPI_MISO.2 (0Ω 必装) · 对端网名 SPI_MISO", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:208", "HW/netlist_v1_pins.csv:189", "HW/netlist_v1_pins.csv:418"]},
   "axis_polarity": {"verdict": "N/A", "candidate": "数字总线, 无板级极性轴", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:208"]},
   "axis_placement": {"verdict": "SW不可收", "candidate": "J_BOOT1 整件 DNP", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1_pins.csv:189"]},
   "death_cause_owner": "老板待拍",
   "death_cause_ref": "q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期)",
   "suggest_bucket_c4": "不可判",
   "bucket_status": "建议",
   "confidence": "低",
   "evidence_grade": "[实测]",
   "evidence_lines": ["HW/netlist_v1.csv:208", "HW/netlist_v1_pins.csv:189"],
   "if_boss_decides": "同 SPI_SCLK_BOOT",
   "l1_zero_claim": false
  },
  {
   "row_id": "FW-6",
   "list": "FW",
   "net": "LED_G",
   "sw_collectable": "B",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "J_SOM_P4.pin19 (GPIO4_B7_d, 3.3V) → R_LED_G.1 → TP_LED_G.1", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:303", "HW/netlist_v1_pins.csv:349", "HW/PCB/FET3572C_PIN_TABLE.csv:319"]},
   "axis_polarity": {"verdict": "SW可收", "candidate": "3.3V 高有效; LED 阳极接 R_LED_G.2, 阴极接 GND", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1_pins.csv:176", "HW/netlist_v1_pins.csv:177"]},
   "axis_placement": {"verdict": "SW不可收", "candidate": "位置半已被 main 2026-11-25 锁死 = 假设 B 位置不动", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:126"]},
   "death_cause_owner": "hw-lead 侧",
   "death_cause_ref": "J_SOM_P4 0.40mm 针距 ⇒ LED_G/LED_B 边缘净距 0.200mm ⇒ 挪 D_LED_G 解不了 ⇒ 归 hw-lead 逃逸策略 (不是 MECH)",
   "suggest_bucket_c4": "不可布",
   "bucket_status": "建议",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "evidence_lines": ["HW/netlist_v1.csv:303", "MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:113"],
   "if_boss_decides": "同 C4-3",
   "l1_zero_claim": true
  },
  {
   "row_id": "FW-7",
   "list": "FW",
   "net": "KEY_CAM",
   "sw_collectable": "B",
   "axis_endpoint": {"verdict": "SW可收", "candidate": "J_SOM_P4.pin3 (GPIO0_C7_d, 3.3V, default_function=I2C3_SDA_M1_3V3 ⇒ 拿来做键要显式改 pinmux) → R_KEY_CAM.1 (10k 上拉) → SW_KEY_CAM.1 → C_KEY_CAM.1 (100nF RC)", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:324", "HW/netlist_v1.csv:325", "HW/netlist_v1_pins.csv:339", "HW/PCB/FET3572C_PIN_TABLE.csv:303"]},
   "axis_polarity": {"verdict": "SW可收", "candidate": "低有效 (按下到 GND), RC 消抖 τ≈1ms", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1_pins.csv:339", "HW/netlist_v1_pins.csv:122"]},
   "axis_placement": {"verdict": "SW不可收", "candidate": "SW_KEY_CAM / C_KEY_CAM 整件 DNP (note 逐字「按键 (焊盘必留, 不装)」) ⇒ 装不装 = 产品决策", "confidence": "高", "evidence_grade": "[实测]", "evidence_lines": ["HW/netlist_v1.csv:325", "HW/netlist_v1.csv:328"]},
   "death_cause_owner": "产品决策",
   "death_cause_ref": "ISS-424 §6 Q-F 已问过 (产品做不做 CAM 键)",
   "suggest_bucket_c4": "不可判",
   "bucket_status": "建议",
   "confidence": "低",
   "evidence_grade": "[实测]",
   "evidence_lines": ["HW/netlist_v1.csv:324", "HW/netlist_v1.csv:325"],
   "if_boss_decides": "若产品拍「不做」⇒ 建议 fw_verdict=不用 + bucket_c4=可布, 且 SW 侧须把 KEY_CAM 从 SW/tools/check_debug_header_fw_impact.py 的必检网表摘掉; 若拍「做」⇒ bucket_c4=可布 + FW 判据 = GPIO 边沿 + RC 消抖 + 长按",
   "l1_zero_claim": false
  }
 ]
}
```
