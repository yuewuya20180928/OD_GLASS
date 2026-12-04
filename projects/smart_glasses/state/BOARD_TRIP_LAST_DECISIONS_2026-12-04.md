# ★★「板那一趟」开工前 · 老板最后 7 条拍板 ★★ (2026-12-04)

<!-- boardtrip-last-decisions/v1 -->

★**一句话**: ★**板那一趟 (落表侧 → 板面内容 → 布局 → 布线 → Gerber) 现在只差两件事: ① 老板回这 7 条 ② 老板过目工作包** ⇒ ★**其余全部前置已解** ★
★**回法**: ★**回「D1~D7 全过」即可 (每条都已写好建议默认值) · 要改就只回要改的那一条 (D1~D7)** ★
★**边界**: ★**零写板 · 零外发 · 未代老板拍任何桶值 · 这 7 条的 `decision` 字段现在是空的 (老板回完由 main 代录)** ★

★**读数级别**: ★**本文件每条事实都带级别标签 (★[实测] / [官网] / [推算] / [0数据] / [板级]★) ⇒ 无标签的句子不是读数, 是叙述** ★

---

## ★★§0 · ★★这 7 条是怎么挑出来的 (★可复核: 42 条板侧项全集逐条核 `blocked_by`★)★★

★**真源**: ★**`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的 42 条 item (★生成器 = `state/_iss277_build_preflight.py` · 钉板闸 `HW/check_preflight_regen_idempotent.py` rc=0·页与生成器同源★)** ★
★**本轮本机实跑**: ★**42 条逐条读 `blocked_by` ⇒ 老板侧真阻塞 = 7 条 (下表) · 其余 35 条 = 已被既有拍板/落表/生成器修复解除 (逐条理由见工作包 §G-2)** ★
★**★本轮同时查实 2 条"其实早就解了"**: ★**① `B39` (两只负载开关换 UQFN-4 RAA) ⇒ 已被老板 12-01 `LS-1`「负载开关 `TPS22991RAA` 追认 = 选型已决」解除 ⇒ 不占拍板面, 只剩板面动作** ★ · ★**② `B03` (U_LDO_S28 补 pad3 的 A/B 案) ⇒ ISS-354 的 [官网] 读数已把 B 案判死 (真件 TPS7A20 有 pin3=EN · 缺它 = 7 路 LDO 全灭 = 板子不启动) ⇒ 事实已定 ⇒ 随 D6 同批补 ⇒ 不占拍板面** ★

★**★机制洞 (★本轮查实·值得你知道★)★★**: ★**追加-23 (11-30) 点名的 13 条待拍, 从来只被"列在页上", 从来没被登记成老板 need** ⇒ ★**`state/advance.py --json` 的 decisions 段在 12-03 23:51 之后是 0** ⇒ ★**⇒ 老板其实从来没被正式要求拍这 7 条 ⇒ 这就是"那一趟就永远起不来"的机制原因 (追加-23 逐字写的那句)** ★ ⇒ ★**本轮把这 7 条真登记成 need (★`to: boss` · `decision` 留空★) ⇒ 待拍板面 0 → 7** ★

---

## ★★§1 · ★★7 条逐条 (★建议默认值 · 非已决定·★)★★

## ★★D1 · ★★板那趟 B34 · ID_DETECT_0/1 编码档位表 (几档/每档电压) 未拍 ⇒ 10k 上拉打到 3.3V 打进 1.8V 域 ADC = 过压★★

★**need key**: ★`boss_boardtrip_id_detect_code_table_20261204`

★**阻塞点 (逐字)**: ★B34_ID_DETECT_ENC.blocked_by = 编码档位表 (几档/每档电压) 未拍 ⇒ 老板 + SW 侧

★**建议默认值 (★建议·非已决定★)**: ★2 bit / 4 档 · 每网 3 档电平 0 / 0.9 / 1.8V · 上拉改挂 VDD_1V8_IO · 本板装 00 档 · SW 窗口 0.3/1.2/1.5V

★**事实与证据 (★带级别★)**: ★[实测] 板面 4 只器件 pad→net/Value + 终点 J_SOM_P1.pin32=SARADC_VIN2_HW_ID / pin36=SARADC_VIN4 (1.8V 域) + 可用 1.8V 轨 RAIL_VDD_1V8_IO (U_LDO_IO18 TPS7A20-18 必装) · [官网] RK3572 datasheet §3.10 Table 3-16 (AIN 模拟输入 1.8V 域) · [推算] 电平档位与分压比

★**不拍的后果**: ★照旧 ⇒ 板型识别失效 + SoC 球位过压 ⇒ 板那趟画完才发现 = 板 md5 变第二次 ⇒ Gerber/投产包全作废

★**若你不回, main 怎么处置 (★不含代拍★)**: ★★main 不代拍 ★⇒ 老板不回 = 本条维持『未拍』⇒ 板那一趟的 B34 动不了 ⇒ 其余 40 条照做, B34 整条进遗留清单 (C4 遗留只许变少 ⇒ 届时 C4 也要改 ⇒ 桶值是老板那一栏 ⇒ 归老板)


---

## ★★D2 · ★★板那趟 B35 · LIGHT_5V 无 5V 源 + D_ESD_LIGHT 的 ESD 选型 未拍 ⇒ 相机 VCC5V 悬空★★

★**need key**: ★`boss_boardtrip_light5v_source_and_esd_20261204`

★**阻塞点 (逐字)**: ★B35_LIGHT_5V_SOURCE.blocked_by = 5V 源器件选型 (型号/封装/输出电流/压差) 未拍 + D_ESD_LIGHT 的 ESD 阵列选型未拍 ⇒ 老板

★**建议默认值 (★建议·非已决定★)**: ★源 = 一颗 TPS22991RAA 负载开关 (与现役 U_EN_SW/U_PWR_SW 同型 · UQFN-4 RAA · 库件现成) 把板上已有的 RAIL_BOARD_5V 送到 LIGHT_5V · 使能跟 CARRIER_BOARD_EN 同源 · 不引 LDO (5V→5V 用 LDO = 白占面积白发热) · D_ESD_LIGHT = TPD1E05U06DPYR (与 D_ESD_CAM 同件 · X1SON-2 · 单通道) ⇒ 零新封装

★**事实与证据 (★带级别★)**: ★[实测] 板面 LIGHT_5V 全网仅 3 焊盘 (D_ESD_LIGHT.1 + CONN_CAM.30/31) + 1 段铜 = 0 源 · 网表 L160 D_ESD_LIGHT 行 value='ESD 阵列 [待选型]' 封装/OPN 空 · 板面 RAIL_BOARD_5V 只挂 U_EN_SW.3 (负载开关 VOUT) ⇒ 板上已有 5V · [官网] TPS22991RAA = UQFN-4 RAA 0.85×0.75 (板上已有同型 land 两只) · TPD1E05U06DPYR = TI 单通道 ESD X1SON-2 (D_ESD_CAM 同件)

★**不拍的后果**: ★照旧 ⇒ 相机无 5V ⇒ 相机不出图 ⇒ 端到端 <60ms 测量无对象 (与 C4 里 22 条遗留同源死因)

★**若你不回, main 怎么处置 (★不含代拍★)**: ★★main 不代拍 ★⇒ 不回 = B35 整条不做 ⇒ LIGHT_5V 仍是 0 源 ⇒ 相机不出图 ⇒ 端到端测量仍无对象


---

## ★★D3 · ★★板那趟 B38 · 4 个 SoM 座 pin-1 极性丝印图形三选一 (极性三角/缺口/极性字符) 未拍 ⇒ 丝印层零极性标注★★

★**need key**: ★`boss_boardtrip_som_pin1_silk_20261204`

★**阻塞点 (逐字)**: ★B38_SOM_PIN1_SILK.blocked_by = 丝印图形选哪一套未拍 ⇒ 老板 + main (排归属 V-1-① 未定案 ⇒ 若定案是『本板两排反』本条要跟着改)

★**建议默认值 (★建议·非已决定★)**: ★极性三角 (F.SilkS 实心三角 + '1' 字符) · 不改焊盘几何 ⇒ 母座无防呆 ⇒ 自己加标记 · 三角是贴片/装配最通用标识 · 改 pad 形状 = 额外板面风险与『只改一次』相悖

★**事实与证据 (★带级别★)**: ★[实测] 4 个座 F.SilkS 图元数 = 0 (J_SOM_P1/P2/P3/P4 各 = 0) · 丝印类动作不带网名 ⇒ 26 个位号标记法天然抓不到 (盲区) · [官网] Hirose 原图 Note 4 'This connector is NOT polarized' · [推算] 装反 = 101 处硬短 (由 V-2 实测推出)

★**不拍的后果**: ★照旧 ⇒ 座装反 = 101 处 GND 接到带电信号 = 硬短 ⇒ 板报废 (不是调试问题)

★**若你不回, main 怎么处置 (★不含代拍★)**: ★★main 不代拍 ★⇒ 不回 = 丝印三选一悬着 ⇒ 板那趟要么跳过 (装反风险留到装机) 要么 main 自行选一个 (= 变相代拍, 违反纪律)


---

## ★★D4 · ★★板那趟 B37 · TP_CSI_ 四只测试点落位三修法 (①改真源框 / ②挪板 / ③记已知偏差) 未拍 ⇒ 四只全在 SOM_AREA 承载区内★★

★**need key**: ★`boss_boardtrip_tp_csi_reloc_method_20261204`

★**阻塞点 (逐字)**: ★B37_TP_CSI_RELOC.blocked_by = 三修法未拍 ⇒ 老板 (ISS-430 Q1 已登记) · 生成器 TP 落位候选表改动归 main 排期

★**建议默认值 (★建议·非已决定★)**: ★② 挪板 = 四只 TP 挪出 SOM_AREA (框外净空 ≥ 0.60mm) · ① 改真源框 = 动 SoM 座承载区定义 (大改且会连带推翻 C4 几何版本) ⇒ 排除 · ③ 记已知偏差 = 闸仍红 + 装配干涉风险留存 ⇒ 不闭环 ⇒ 排除 · TP_CSI_D0_N 自身网 0 铜 ⇒ 挪它零额外代价

★**事实与证据 (★带级别★)**: ★[实测] 四只 TP 绝对坐标 (39.50/44.30/58.70/63.50, 55.30) 焊盘带 x[39.610..63.790] y[54.750..55.650] 全在 SOM_AREA x[8..76] y[6..56] 内 · 闸现状 rc=1 (C4 0.360 < 0.60) · CSI_D0_D0_N 自身网 0 铜 · [推算] 三网重布级联

★**不拍的后果**: ★照旧 ⇒ check_som_area_overlap.py 仍 rc=1 (净距 0.360 < 0.60) ⇒ 四只 TP 永久压在 SoM 座承载区上

★**若你不回, main 怎么处置 (★不含代拍★)**: ★★main 不代拍 ★⇒ 不回 = B37 不动 ⇒ SOM_AREA 闸维持 rc=1 ⇒ 那道闸在板那趟开工前就红着


---

## ★★D5 · ★★板那趟 B36 · LED_G 逃逸三选一 (换层/换过孔/LED_B 改道) 未拍 ⇒ J_SOM_P4 0.40mm 针距把 LED_G 掐到 0.2000mm 零裕量★★

★**need key**: ★`boss_boardtrip_led_g_escape_method_20261204`

★**阻塞点 (逐字)**: ★B36_LED_G_ESCAPE.blocked_by = 逃逸三选一未拍 ⇒ 老板 + main · D_LED_G 落位被 main 锁死『假设 B = 位置不动』⇒ 若推翻该假设 93.492727mm 段长要重算

★**建议默认值 (★建议·非已决定★)**: ★① 换层 = LED_G 就近过孔转内层走线 · ② 排除 (过孔焊盘 Ø0.6 > 0.4mm 针距 ⇒ 过孔塞不进这两个焊盘之间) · ③ 排除 (LED_B 改道只是把问题搬到 LED_B 那侧 ⇒ 外层仍留一对 0.2mm 平行铜 ⇒ 零裕量不解) · ★另: 本条必须与布局修正同批把 R_LED_G 挪到 LED 行 (LED_G_D 现在 0 段铜) ⇒ 否则 LED_G_D 仍不通

★**事实与证据 (★带级别★)**: ★[实测] J_SOM_P4 pad19(LED_G) x[31.100..31.300] / pad21(LED_B) x[30.700..30.900] ⇒ 焊盘间距 0.2000mm · 我方铜平行净距 0.2000mm = DRC 阈值零裕量 (violations=0) · LED_G 13 段铜 / LED_G_D 0 段 · R_LED_G @ X=5.90 (I2C 上拉列) vs D_LED_G @ Y=56.80 (LED 行) ⇒ 93.492727mm · [推算] 过孔 Ø0.6 > 针距 0.4 ⇒ 塞不进

★**不拍的后果**: ★照旧 ⇒ 0.2mm 零裕量 (板厂制程波动即短) + LED_G_D 93.492727mm 横跨全板仍是 0 铜 ⇒ 又是 45 条未连网里的一条

★**若你不回, main 怎么处置 (★不含代拍★)**: ★★main 不代拍 ★⇒ 不回 = LED_G 逃逸方式悬着 ⇒ 布局修正那一步没有确定的 LED_G 走线方案 ⇒ 布局改完也布不通 ⇒ 白跑一轮布线


---

## ★★D6 · ★★板那趟 B40+B41 · 5 个 ref + 同族 6 只 TPS7A20 的最终 OPN↔封装映射 未拍 ⇒ 板上 5 个 FPID 全是通用模板 (现役板装不上真件)★★

★**need key**: ★`boss_boardtrip_opn_package_map_5refs_20261204`

★**阻塞点 (逐字)**: ★B40_FP_5REF_SWAP.blocked_by = 最终 OPN 与封装映射表 ⇒ 老板拍 + 落表 · B41_FP_TPS7A20_FAMILY.blocked_by = 最终 OPN 的封装映射 ⇒ 老板拍 · 必须与 B40 同趟做 (拆开 = 板 md5 变第二次)

★**建议默认值 (★建议·非已决定★)**: ★按 ISS-354 已用原厂手册核完的映射落 (见下表) · ★连带: 本条要在板那趟第 0 步把清单页 O1 硬伤 (U_BATPROT 被写成 TPS3808G01DBVR) 同批修正 ⇒ 生成器 + 清单页 + 三道闸的期望文本同批改 · 判据方向不动

★**事实与证据 (★带级别★)**: ★[官网] TI CSD16406Q3 (SLPS202B) = VSON-CLIP DQG 8 脚 + 中心 EP · 3.3×3.3 · 1=S/2=S/3=S/4=G/5..8=D · EP=D · TI BQ2970 = 6-pin DSE (WSON) 1.50×1.50 · 1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V− · TI TPS7A20 家族 = DQN (X2SON) 1.0×1.0 · 1=OUT/2=GND/3=EN/4=IN/5=EP · TI TPS3808G01 = SOT-23-6 (DBV) 2.90×1.60 · 1=RESET/2=GND/3=MR/4=CT/5=SENSE/6=VDD · TPS7A20 全 30 档共用 X2SON (0.8~5.5V) · [实测] 板面 5 个 FPID 全空 · 本机 KiCad 库无 TI 'DQG' 原名 ⇒ 起点用 Package_SON:VSON-8_3.3x3.3mm_P0.65mm_NexFET 并按 SLPS202B §7.2/7.3 逐脚核对

★**不拍的后果**: ★照旧 ⇒ 通用模板 land ⇒ 真件落不下 (首版装机就失败) + 脚号全错 ⇒ 电源链与电池保护链不工作

★**若你不回, main 怎么处置 (★不含代拍★)**: ★★main 不代拍 ★⇒ 不回 = 5 个 ref 的 land 保持通用模板 ⇒ 板子造出来装不上真件 ⇒ 返工 = 板 md5 变第二次


★**建议默认值的映射表 (★逐字抄 ISS-354 交卷页 §B2 的 [官网] 读数·本轮未二次改写★)** ★

| ref | 建议 OPN | 真封装 | 原厂脚号 (★官网读数★) | 板面现状 (★实测★) |
|---|---|---|---|---|
| ★`Q1` / `Q2` ★ | ★**TI `CSD16406Q3`** ★ | ★VSON-CLIP (DQG) 8 脚 + 中心散热 EP · 3.3×3.3mm ★ | ★1=S / 2=S / 3=S / **4=G** / 5=D…8=D · EP=D ★ | ★各 5 焊盘 (2..6) · 1.27mm 双排 · pad0.6×0.9 · bbox 3.74×4.00 · pad2 挂 `BAT_GATE` = 真件源极 ⇒ 栅极接源极 ★ |
| ★`U_BATPROT` ★ | ★**TI `BQ2970`** ★ | ★6-pin DSE (WSON) · 1.50×1.50×0.75mm ★ | ★1=NC / 2=COUT / 3=DOUT / 4=VSS / 5=BAT / 6=V− ★ | ★6 焊盘 (2..7) · bbox 4.94×5.00 · 脚号整体错位 +1 (板面 pad7 真件上不存在) ★ |
| ★`U_LDO_S28` ★ | ★**TI `TPS7A2028DQNR`** ★ | ★X2SON (DQN) 1.0×1.0mm · 5 焊盘 ★ | ★1=OUT / 2=GND / **3=EN** / 4=IN / 5=散热焊盘(EP) ★ | ★4 焊盘 (1,2,4,5) ⇒ **缺 EN(3) ⇒ TI 内部 500kΩ 下拉 ⇒ 永远关断 ⇒ 7 路 LDO 全灭 ⇒ 板子不启动 (P0)** ★ |
| ★`U_SUPV` ★ | ★**TI `TPS3808G01DBVR`** ★ | ★SOT-23-6 (DBV) · 2.90×1.60mm ★ | ★1=RESET / 2=GND / 3=MR / 4=CT / 5=SENSE / 6=VDD ★ | ★4 焊盘 (1,4,5,6) ⇒ **缺 GND(2) ⇒ 无地 (P0)** ★ |
| ★7 只 TPS7A20 族 LDO ★ | ★`TPS7A20xxDQNR` (IO18 / L18 / S12 / IO33 / S18B / L33 + S28) ★ | ★X2SON (DQN) 1.0×1.0mm · **全部固定档共用同一封装** ★ | ★1=OUT / 2=GND / 3=EN / 4=IN / 5=EP ★ | ★7 只 FPID 全空 · pads 数 4~5 · Value 全是脚功能串 ('EN (pin3)') ★ |

★**库件起点 (★本机 KiCad 10.0.8 实查★)**: ★**无 TI 原名 `DQG` 封装** ⇒ `Q1`/`Q2` 用同族起点 `Package_SON:VSON-8_3.3x3.3mm_P0.65mm_NexFET` (8 脚 / 0.65 pitch / 3.3×3.3 / 含 1.9×2.45mm 中心大 pad) ⇒ ★**但仍须按 TI SLPS202B §7.2/§7.3 逐脚核对 (1=S 2=S 3=S 4=G 5..8=D + EP=D) 之后才落, 不可直接套用任一现成封装的脚号** ★


---

## ★★D7 · ★★板那趟 B42 · Q1/Q2 最终 OPN 与板面 pad→net 目标 未拍 ⇒ 栅极接到了源极 (两只共挂 BAT_GATE) ⇒ MOS 不工作★★

★**need key**: ★`boss_boardtrip_q1q2_padnet_target_20261204`

★**阻塞点 (逐字)**: ★B42_Q1Q2_PADNET.blocked_by = Q1/Q2 最终 OPN (CSD16406Q3 / BQ2970) ⇒ 老板拍 · 符号补 8 脚 ⇒ 网表 + 脚表两张真源表落表

★**建议默认值 (★建议·非已决定★)**: ★Q1/Q2 = CSD16406Q3 (VSON-8 + EP) · 新 land pad1/pad2/pad3 = 源极网 (各挂各的) · pad4 = 栅极网 (拆掉 BAT_GATE 共网) · pad5~pad8 + 中心 EP = 漏极网 · 符号补 8 脚 ⇒ 网表 + 脚表同趟落表 · ★连带: 本条要在板那趟第 0 步把清单页 O2 硬伤 (pad 目标写成 pad2=G) 同批修正

★**事实与证据 (★带级别★)**: ★[官网] CSD16406Q3 脚号 1=S/2=S/3=S/4=G/5=D…8=D + 中心散热 pad = D (SLPS202B Top View 渲染复核) · [实测] 板面 Q1/Q2 各 5 pad (2..6) pad2 挂 BAT_GATE · 两只同挂 BAT_GATE ⇒ 栅极接到源极 ⇒ MOS 不工作 · 符号 SYM_Q1/SYM_Q2 只有 pin2 一脚 ⇒ 板面 ≠ 原理图面 · grep -c BAT_GATE HW/netlist_v1.csv = 1

★**不拍的后果**: ★照旧 ⇒ 栅网挂源极 + 两个源极被短在一起 ⇒ 共源 ⇒ 背靠背拓扑失效 ⇒ 电池保护链不工作

★**若你不回, main 怎么处置 (★不含代拍★)**: ★★main 不代拍 ★⇒ 不回 = 两只 FET 的 land 与 pad→net 保持现状 ⇒ 电池保护链不工作 ⇒ 装机后电池侧直接短路风险


---

## ★★§2 · ★★两处清单页硬伤 (★必须随板那一趟第 0 步修·★不修就会照抄错★)★★

★**O1 · B40 把 `U_BATPROT` 的 OPN 写成了 `U_SUPV` 的料号** ★
- ★**清单页逐字**: ★**`U_BATPROT = TPS3808G01DBVR ⇒ WSON-6 DSE 1.5x1.5`** ★
- ★**[官网] 真值**: ★**`U_BATPROT` = TI `BQ2970` = 6-pin DSE (WSON) 1.50×1.50 · 1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V− ; `U_SUPV` = TI `TPS3808G01` = SOT-23-6 (DBV) · 1=RESET/2=GND/3=MR/4=CT/5=SENSE/6=VDD** ★
- ★**后果**: ★**照抄 ⇒ `U_BATPROT` 脚号全错 ⇒ 电池保护 IC 装上去不工作 (★BQ2970 与 TPS3808G01 没有任何一个脚对得上★)** ★

★**O2 · B42 的 pad→net 目标把源极写成了栅极** ★
- ★**清单页逐字**: ★**`pad2=G / pad3=S / pad4=G / pad5-8=D`** ★
- ★**[官网] 真值**: ★**`CSD16406Q3` = 1=S / 2=S / 3=S / **4=G** / 5..8=D + 中心 EP=D** ★
- ★**后果**: ★**照抄 ⇒ pad2 挂栅网 = 把栅极接回源极 = 正是 ISS-354 `V-04` 那条一票否决的原错 (MOS 不工作) · 且漏了 pad1** ★

★**★为什么本轮不直接改 (★归属说明★)★★**: ★**这两处错误文本同时被固化在三道闸的期望文本里** ★
- ★`HW/check_onepass_veto_to_boardside_gap.py:842` / `:846` / `:886` ★
- ★`HW/check_onepass_preflight_coverage.py:307` / `:308` ★
- ★`HW/check_onepass_patch_landing_gate.py:559` ★
⇒ ★**单改页 ⇒ 闸当场打红 ⇒ 那是"改既有闸判据" ⇒ 本 lane 不单方面动** ⇒ ★**⇒ 归板那一趟【第 0 步】: 生成器 (`state/_iss277_build_preflight.py`) + 清单页 + 三道闸的期望文本【同批改】· 判据方向一字不动 (★只改事实串与夹具·按 L-47★)** ★
⇒ ★**改完必须回读自证 + 跑 `HW/check_preflight_regen_idempotent.py` / `check_onepass_preflight_coverage.py` / `check_onepass_veto_to_boardside_gap.py` / `check_onepass_patch_landing_gate.py` 四道闸全绿, 才算这一步做完** ★

---

## ★★§3 · ★★机器块 (★供 main 代录 `decision` 用·★逐条对应·★)★★

```json
{
  "schema": "boardtrip-last-decisions/v1",
  "generated_at": "2026-12-04 01:20 +08:00",
  "generated_by": "main (cron lane 5bd48f25)",
  "board_trip_blocked_by": "boss_reply_7_items + boss_review_workpacket",
  "readings_are_labelled": true,
  "items": [
    {
      "dcode": "D1",
      "need_key": "boss_boardtrip_id_detect_code_table_20261204",
      "blocked_item": "B34_ID_DETECT_ENC.blocked_by = 编码档位表 (几档/每档电压) 未拍 ⇒ 老板 + SW 侧",
      "recommended_default": "2 bit / 4 档 · 每网 3 档电平 0 / 0.9 / 1.8V · 上拉改挂 VDD_1V8_IO · 本板装 00 档 · SW 窗口 0.3/1.2/1.5V",
      "consequence_if_not_decided": "照旧 ⇒ 板型识别失效 + SoC 球位过压 ⇒ 板那趟画完才发现 = 板 md5 变第二次 ⇒ Gerber/投产包全作废",
      "evidence_grade": "[实测] 板面 4 只器件 pad→net/Value + 终点 J_SOM_P1.pin32=SARADC_VIN2_HW_ID / pin36=SARADC_VIN4 (1.8V 域) + 可用 1.8V 轨 RAIL_VDD_1V8_IO (U_LDO_IO18 TPS7A20-18 必装) · [官网] RK3572 datasheet §3.10 Table 3-16 (AIN 模拟输入 1.8V 域) · [推算] 电平档位与分压比",
      "fallback_if_boss_silent": "★main 不代拍 ★⇒ 老板不回 = 本条维持『未拍』⇒ 板那一趟的 B34 动不了 ⇒ 其余 40 条照做, B34 整条进遗留清单 (C4 遗留只许变少 ⇒ 届时 C4 也要改 ⇒ 桶值是老板那一栏 ⇒ 归老板)",
      "decision": "★**D1 = 建议默认值**★ · 2 bit / 4 档 · 每网 3 档电平 0 / 0.9 / 1.8V · 上拉改挂 VDD_1V8_IO · 本板装 00 档 · SW 窗口 0.3/1.2/1.5V · ★凭据: 老板 2026-12-04 08:50 原话「D1~D7按建议值设置」·main 代录 (★用的就是建议默认值本身 ⇒ 零代拍★)·★"
    },
    {
      "dcode": "D2",
      "need_key": "boss_boardtrip_light5v_source_and_esd_20261204",
      "blocked_item": "B35_LIGHT_5V_SOURCE.blocked_by = 5V 源器件选型 (型号/封装/输出电流/压差) 未拍 + D_ESD_LIGHT 的 ESD 阵列选型未拍 ⇒ 老板",
      "recommended_default": "源 = 一颗 TPS22991RAA 负载开关 (与现役 U_EN_SW/U_PWR_SW 同型 · UQFN-4 RAA · 库件现成) 把板上已有的 RAIL_BOARD_5V 送到 LIGHT_5V · 使能跟 CARRIER_BOARD_EN 同源 · 不引 LDO (5V→5V 用 LDO = 白占面积白发热) · D_ESD_LIGHT = TPD1E05U06DPYR (与 D_ESD_CAM 同件 · X1SON-2 · 单通道) ⇒ 零新封装",
      "consequence_if_not_decided": "照旧 ⇒ 相机无 5V ⇒ 相机不出图 ⇒ 端到端 <60ms 测量无对象 (与 C4 里 22 条遗留同源死因)",
      "evidence_grade": "[实测] 板面 LIGHT_5V 全网仅 3 焊盘 (D_ESD_LIGHT.1 + CONN_CAM.30/31) + 1 段铜 = 0 源 · 网表 L160 D_ESD_LIGHT 行 value='ESD 阵列 [待选型]' 封装/OPN 空 · 板面 RAIL_BOARD_5V 只挂 U_EN_SW.3 (负载开关 VOUT) ⇒ 板上已有 5V · [官网] TPS22991RAA = UQFN-4 RAA 0.85×0.75 (板上已有同型 land 两只) · TPD1E05U06DPYR = TI 单通道 ESD X1SON-2 (D_ESD_CAM 同件)",
      "fallback_if_boss_silent": "★main 不代拍 ★⇒ 不回 = B35 整条不做 ⇒ LIGHT_5V 仍是 0 源 ⇒ 相机不出图 ⇒ 端到端测量仍无对象",
      "decision": "★**D2 = 建议默认值**★ · 源 = 一颗 TPS22991RAA 负载开关 (与现役 U_EN_SW/U_PWR_SW 同型 · UQFN-4 RAA · 库件现成) 把板上已有的 RAIL_BOARD_5V 送到 LIGHT_5V · 使能跟 CARRIER_BOARD_EN 同源 · 不引 LDO (5V→5V 用 LDO = 白占面积白发热) · D_ESD_LIGHT = TPD1E05U06DPYR (与 D_ESD_CAM 同件 · X1SON-2 · 单通道) ⇒ 零新封装 · ★凭据: 老板 2026-12-04 08:50 原话「D1~D7按建议值设置」·main 代录 (★用的就是建议默认值本身 ⇒ 零代拍★)·★"
    },
    {
      "dcode": "D3",
      "need_key": "boss_boardtrip_som_pin1_silk_20261204",
      "blocked_item": "B38_SOM_PIN1_SILK.blocked_by = 丝印图形选哪一套未拍 ⇒ 老板 + main (排归属 V-1-① 未定案 ⇒ 若定案是『本板两排反』本条要跟着改)",
      "recommended_default": "极性三角 (F.SilkS 实心三角 + '1' 字符) · 不改焊盘几何 ⇒ 母座无防呆 ⇒ 自己加标记 · 三角是贴片/装配最通用标识 · 改 pad 形状 = 额外板面风险与『只改一次』相悖",
      "consequence_if_not_decided": "照旧 ⇒ 座装反 = 101 处 GND 接到带电信号 = 硬短 ⇒ 板报废 (不是调试问题)",
      "evidence_grade": "[实测] 4 个座 F.SilkS 图元数 = 0 (J_SOM_P1/P2/P3/P4 各 = 0) · 丝印类动作不带网名 ⇒ 26 个位号标记法天然抓不到 (盲区) · [官网] Hirose 原图 Note 4 'This connector is NOT polarized' · [推算] 装反 = 101 处硬短 (由 V-2 实测推出)",
      "fallback_if_boss_silent": "★main 不代拍 ★⇒ 不回 = 丝印三选一悬着 ⇒ 板那趟要么跳过 (装反风险留到装机) 要么 main 自行选一个 (= 变相代拍, 违反纪律)",
      "decision": "★**D3 = 建议默认值**★ · 极性三角 (F.SilkS 实心三角 + '1' 字符) · 不改焊盘几何 ⇒ 母座无防呆 ⇒ 自己加标记 · 三角是贴片/装配最通用标识 · 改 pad 形状 = 额外板面风险与『只改一次』相悖 · ★凭据: 老板 2026-12-04 08:50 原话「D1~D7按建议值设置」·main 代录 (★用的就是建议默认值本身 ⇒ 零代拍★)·★"
    },
    {
      "dcode": "D4",
      "need_key": "boss_boardtrip_tp_csi_reloc_method_20261204",
      "blocked_item": "B37_TP_CSI_RELOC.blocked_by = 三修法未拍 ⇒ 老板 (ISS-430 Q1 已登记) · 生成器 TP 落位候选表改动归 main 排期",
      "recommended_default": "② 挪板 = 四只 TP 挪出 SOM_AREA (框外净空 ≥ 0.60mm) · ① 改真源框 = 动 SoM 座承载区定义 (大改且会连带推翻 C4 几何版本) ⇒ 排除 · ③ 记已知偏差 = 闸仍红 + 装配干涉风险留存 ⇒ 不闭环 ⇒ 排除 · TP_CSI_D0_N 自身网 0 铜 ⇒ 挪它零额外代价",
      "consequence_if_not_decided": "照旧 ⇒ check_som_area_overlap.py 仍 rc=1 (净距 0.360 < 0.60) ⇒ 四只 TP 永久压在 SoM 座承载区上",
      "evidence_grade": "[实测] 四只 TP 绝对坐标 (39.50/44.30/58.70/63.50, 55.30) 焊盘带 x[39.610..63.790] y[54.750..55.650] 全在 SOM_AREA x[8..76] y[6..56] 内 · 闸现状 rc=1 (C4 0.360 < 0.60) · CSI_D0_D0_N 自身网 0 铜 · [推算] 三网重布级联",
      "fallback_if_boss_silent": "★main 不代拍 ★⇒ 不回 = B37 不动 ⇒ SOM_AREA 闸维持 rc=1 ⇒ 那道闸在板那趟开工前就红着",
      "decision": "★**D4 = 建议默认值**★ · ② 挪板 = 四只 TP 挪出 SOM_AREA (框外净空 ≥ 0.60mm) · ① 改真源框 = 动 SoM 座承载区定义 (大改且会连带推翻 C4 几何版本) ⇒ 排除 · ③ 记已知偏差 = 闸仍红 + 装配干涉风险留存 ⇒ 不闭环 ⇒ 排除 · TP_CSI_D0_N 自身网 0 铜 ⇒ 挪它零额外代价 · ★凭据: 老板 2026-12-04 08:50 原话「D1~D7按建议值设置」·main 代录 (★用的就是建议默认值本身 ⇒ 零代拍★)·★"
    },
    {
      "dcode": "D5",
      "need_key": "boss_boardtrip_led_g_escape_method_20261204",
      "blocked_item": "B36_LED_G_ESCAPE.blocked_by = 逃逸三选一未拍 ⇒ 老板 + main · D_LED_G 落位被 main 锁死『假设 B = 位置不动』⇒ 若推翻该假设 93.492727mm 段长要重算",
      "recommended_default": "① 换层 = LED_G 就近过孔转内层走线 · ② 排除 (过孔焊盘 Ø0.6 > 0.4mm 针距 ⇒ 过孔塞不进这两个焊盘之间) · ③ 排除 (LED_B 改道只是把问题搬到 LED_B 那侧 ⇒ 外层仍留一对 0.2mm 平行铜 ⇒ 零裕量不解) · ★另: 本条必须与布局修正同批把 R_LED_G 挪到 LED 行 (LED_G_D 现在 0 段铜) ⇒ 否则 LED_G_D 仍不通",
      "consequence_if_not_decided": "照旧 ⇒ 0.2mm 零裕量 (板厂制程波动即短) + LED_G_D 93.492727mm 横跨全板仍是 0 铜 ⇒ 又是 45 条未连网里的一条",
      "evidence_grade": "[实测] J_SOM_P4 pad19(LED_G) x[31.100..31.300] / pad21(LED_B) x[30.700..30.900] ⇒ 焊盘间距 0.2000mm · 我方铜平行净距 0.2000mm = DRC 阈值零裕量 (violations=0) · LED_G 13 段铜 / LED_G_D 0 段 · R_LED_G @ X=5.90 (I2C 上拉列) vs D_LED_G @ Y=56.80 (LED 行) ⇒ 93.492727mm · [推算] 过孔 Ø0.6 > 针距 0.4 ⇒ 塞不进",
      "fallback_if_boss_silent": "★main 不代拍 ★⇒ 不回 = LED_G 逃逸方式悬着 ⇒ 布局修正那一步没有确定的 LED_G 走线方案 ⇒ 布局改完也布不通 ⇒ 白跑一轮布线",
      "decision": "★**D5 = 建议默认值**★ · ① 换层 = LED_G 就近过孔转内层走线 · ② 排除 (过孔焊盘 Ø0.6 > 0.4mm 针距 ⇒ 过孔塞不进这两个焊盘之间) · ③ 排除 (LED_B 改道只是把问题搬到 LED_B 那侧 ⇒ 外层仍留一对 0.2mm 平行铜 ⇒ 零裕量不解) · ★另: 本条必须与布局修正同批把 R_LED_G 挪到 LED 行 (LED_G_D 现在 0 段铜) ⇒ 否则 LED_G_D 仍不通 · ★凭据: 老板 2026-12-04 08:50 原话「D1~D7按建议值设置」·main 代录 (★用的就是建议默认值本身 ⇒ 零代拍★)·★"
    },
    {
      "dcode": "D6",
      "need_key": "boss_boardtrip_opn_package_map_5refs_20261204",
      "blocked_item": "B40_FP_5REF_SWAP.blocked_by = 最终 OPN 与封装映射表 ⇒ 老板拍 + 落表 · B41_FP_TPS7A20_FAMILY.blocked_by = 最终 OPN 的封装映射 ⇒ 老板拍 · 必须与 B40 同趟做 (拆开 = 板 md5 变第二次)",
      "recommended_default": "按 ISS-354 已用原厂手册核完的映射落 (见下表) · ★连带: 本条要在板那趟第 0 步把清单页 O1 硬伤 (U_BATPROT 被写成 TPS3808G01DBVR) 同批修正 ⇒ 生成器 + 清单页 + 三道闸的期望文本同批改 · 判据方向不动",
      "consequence_if_not_decided": "照旧 ⇒ 通用模板 land ⇒ 真件落不下 (首版装机就失败) + 脚号全错 ⇒ 电源链与电池保护链不工作",
      "evidence_grade": "[官网] TI CSD16406Q3 (SLPS202B) = VSON-CLIP DQG 8 脚 + 中心 EP · 3.3×3.3 · 1=S/2=S/3=S/4=G/5..8=D · EP=D · TI BQ2970 = 6-pin DSE (WSON) 1.50×1.50 · 1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V− · TI TPS7A20 家族 = DQN (X2SON) 1.0×1.0 · 1=OUT/2=GND/3=EN/4=IN/5=EP · TI TPS3808G01 = SOT-23-6 (DBV) 2.90×1.60 · 1=RESET/2=GND/3=MR/4=CT/5=SENSE/6=VDD · TPS7A20 全 30 档共用 X2SON (0.8~5.5V) · [实测] 板面 5 个 FPID 全空 · 本机 KiCad 库无 TI 'DQG' 原名 ⇒ 起点用 Package_SON:VSON-8_3.3x3.3mm_P0.65mm_NexFET 并按 SLPS202B §7.2/7.3 逐脚核对",
      "fallback_if_boss_silent": "★main 不代拍 ★⇒ 不回 = 5 个 ref 的 land 保持通用模板 ⇒ 板子造出来装不上真件 ⇒ 返工 = 板 md5 变第二次",
      "decision": "★**D6 = 建议默认值**★ · 按 ISS-354 已用原厂手册核完的映射落 (见下表) · ★连带: 本条要在板那趟第 0 步把清单页 O1 硬伤 (U_BATPROT 被写成 TPS3808G01DBVR) 同批修正 ⇒ 生成器 + 清单页 + 三道闸的期望文本同批改 · 判据方向不动 · ★凭据: 老板 2026-12-04 08:50 原话「D1~D7按建议值设置」·main 代录 (★用的就是建议默认值本身 ⇒ 零代拍★)·★"
    },
    {
      "dcode": "D7",
      "need_key": "boss_boardtrip_q1q2_padnet_target_20261204",
      "blocked_item": "B42_Q1Q2_PADNET.blocked_by = Q1/Q2 最终 OPN (CSD16406Q3 / BQ2970) ⇒ 老板拍 · 符号补 8 脚 ⇒ 网表 + 脚表两张真源表落表",
      "recommended_default": "Q1/Q2 = CSD16406Q3 (VSON-8 + EP) · 新 land pad1/pad2/pad3 = 源极网 (各挂各的) · pad4 = 栅极网 (拆掉 BAT_GATE 共网) · pad5~pad8 + 中心 EP = 漏极网 · 符号补 8 脚 ⇒ 网表 + 脚表同趟落表 · ★连带: 本条要在板那趟第 0 步把清单页 O2 硬伤 (pad 目标写成 pad2=G) 同批修正",
      "consequence_if_not_decided": "照旧 ⇒ 栅网挂源极 + 两个源极被短在一起 ⇒ 共源 ⇒ 背靠背拓扑失效 ⇒ 电池保护链不工作",
      "evidence_grade": "[官网] CSD16406Q3 脚号 1=S/2=S/3=S/4=G/5=D…8=D + 中心散热 pad = D (SLPS202B Top View 渲染复核) · [实测] 板面 Q1/Q2 各 5 pad (2..6) pad2 挂 BAT_GATE · 两只同挂 BAT_GATE ⇒ 栅极接到源极 ⇒ MOS 不工作 · 符号 SYM_Q1/SYM_Q2 只有 pin2 一脚 ⇒ 板面 ≠ 原理图面 · grep -c BAT_GATE HW/netlist_v1.csv = 1",
      "fallback_if_boss_silent": "★main 不代拍 ★⇒ 不回 = 两只 FET 的 land 与 pad→net 保持现状 ⇒ 电池保护链不工作 ⇒ 装机后电池侧直接短路风险",
      "decision": "★**D7 = 建议默认值**★ · Q1/Q2 = CSD16406Q3 (VSON-8 + EP) · 新 land pad1/pad2/pad3 = 源极网 (各挂各的) · pad4 = 栅极网 (拆掉 BAT_GATE 共网) · pad5~pad8 + 中心 EP = 漏极网 · 符号补 8 脚 ⇒ 网表 + 脚表同趟落表 · ★连带: 本条要在板那趟第 0 步把清单页 O2 硬伤 (pad 目标写成 pad2=G) 同批修正 · ★凭据: 老板 2026-12-04 08:50 原话「D1~D7按建议值设置」·main 代录 (★用的就是建议默认值本身 ⇒ 零代拍★)·★"
    }
  ],
  "already_resolved_not_on_boss_face": [
    {
      "item": "B39_LOADSW_UQFN4_LAND",
      "why": "boss 2026-12-01 LS-1 = TPS22991RAA 追认 (选型已决) ⇒ 只剩板面动作"
    },
    {
      "item": "B03_ULDO_S28_PAD3",
      "why": "ISS-354 [官网] 判死 B 案 (真件 TPS7A20 有 pin3=EN; 缺它 = 7 路 LDO 全灭 = 板子不启动) ⇒ 事实已定 ⇒ 随 D6 同批补"
    }
  ],
  "page_defects_to_fix_at_step0": [
    {
      "id": "O1",
      "where": "B40_FP_5REF_SWAP.action",
      "wrong": "U_BATPROT = TPS3808G01DBVR ⇒ WSON-6 DSE",
      "truth": "U_BATPROT = TI BQ2970 = 6-pin DSE (WSON) 1.50x1.50; U_SUPV = TI TPS3808G01 = SOT-23-6 (DBV)",
      "evidence": "[官网] TI datasheet"
    },
    {
      "id": "O2",
      "where": "B42_Q1Q2_PADNET.action",
      "wrong": "pad2=G / pad3=S / pad4=G / pad5-8=D",
      "truth": "CSD16406Q3 = 1=S/2=S/3=S/4=G/5..8=D + EP=D",
      "evidence": "[官网] TI SLPS202B Top View"
    }
  ],
  "gate_dependencies_blocking_direct_fix": [
    "HW/check_onepass_veto_to_boardside_gap.py:842/846/886",
    "HW/check_onepass_preflight_coverage.py:307/308",
    "HW/check_onepass_patch_landing_gate.py:559"
  ],
  "scope": "zero_board_write / zero_truth_table_write / zero_gate_criterion_change / zero_outbound / no_boss_decision_substitution"
}
```

★**代录纪律**: ★**老板回一条 = 在 `state/fragments/pm.yaml` 对应 need 上写 `decision` + `decided_at` + `decided_by` (★三个字段必须一起写·按 L-87★) ⇒ 写完跑 `state/advance.py --json` (decisions 7 → 6/5/…) + `state/check_boss_decision_onepager_closure.py` (T1/T2 仍绿)** ★
★**★不许**: ★**main 代写老板的 `decision` 内容 (★只转录老板的原话或「按建议默认值全过」·★不许润色★)** ★


---

## ★★§2bis · ★★【★2026-12-04 01:5x 就地订正 · ★★「若你不回」到底有几条出路 (★答案: 没有「登记遗留」这条★)★★】★★

★**★先纠两个数 (★播报口径漂移·★本页为准★)★★**: ★**① 42 条 item 的构成 = 8 条被 7 个决策卡住 + 2 条已解 + 32 条无阻塞 (★不是「其余 40 条照做」★)** ★ · ★**② 7 个决策 ↔ 8 条 item 的对应 (★一个决策可覆盖多条 item★)**: ★**D1→`B34` · D2→`B35` · D3→`B38` · D4→`B37` · D5→`B36` · D6→`B40`+`B41` · D7→`B42`** ★
★**甲组 (改板面 30 条) 的构成 = 8 条被卡 + 2 条已解 (`B03` ← ISS-354 [官网] 判死 B 案 · `B39` ← 12-01 `LS-1` 追认) + 20 条无阻塞** ★

★**★「若你不回」的合法出路只有两条 (★没有第三条★)★★**

| ★**路** ★ | ★**内容** ★ | ★**是不是 main 能自己走的** ★ |
|---|---|---|
| ★**①** ★ | ★**拍这 7 条** (★回「D1~D7 全过」或逐条改★) ⇒ 那 8 条 item 按建议默认值进板那一趟 ★ | ★**不代拍** ★ |
| ★**②** ★ | ★**改 C4 的桶值 / 改「必须布通」清单** ⇒ 让那 8 条不进这一趟 (★★「遗留清单只许变少」★ ⇒ 只能减, 不能加★) ★ | ★**不代拍** ★ (★桶值 = 老板那一栏 · ISS-433 §7★) ★ |
| ★**✗** ★ | ~~「整条不做并进遗留清单」~~ ★ | ★**★不成立 ★** ★ |

★**★为什么第三条不成立 (★两条硬依据·★都是本轮实读★)★★**:
1. ★**C4 口径: 遗留清单【只许变少】** (★桶值是老板那一栏 ★) ⇒ ★**把 item 登记进遗留 = 往老板的桶里【加东西】⇒ 恰好是 main 不许动的那一栏** ★
2. ★**★`ID_DETECT_0` / `ID_DETECT_1` / `LIGHT_5V` 三行现在就在 C4 的【必须布通】桶里** (★`logs/iss428/c4_disposition_landing_45.json` 实读: `bucket_c4=可布` + `c4_disposition=必须布通`★) ⇒ ★**把它们从「必须布通」挪走 = 动老板那一栏 + 让「必须布通」少一条 ⇒ 与「板面内容不先落 ⇒ 布局修完也布不通」直接冲突** ★
   - ★**`LIGHT_5V` 行 C4 的 conditional 逐字**: ★**「若 hw-lead 补 5V 源并改走线 ⇒ 桶 = 可布」⇒ 不补 = 条件不成立 ⇒ 这一行就落不到「必须布通」⇒ 只能回 D2 或动桶** ★
   - ★**`ID_DETECT_0` 行 C4 的 conditional 逐字**: ★**「若不改编码网络 ⇒ 读出来恒为满量程/过压 ⇒ 桶虽仍可布, 但功能后果要写『板型识别失效 + SoC 球位过压风险』」⇒ 不改 = 这条带着过压后果投板** ★

★**★⇒ 逐条的净效果 (★不回 = 那一趟【不该开工】, 不是「先做别的」★)★★**

| ★**码** ★ | ★**涉及的 item** ★ | ★**不回 = 那一趟会怎样** ★ |
|---|---|---|
| ★**D1** ★ | ★`B34` (1 条) ★ | ★**编码网络改不了 ⇒ `ID_DETECT_0/1` 带「过压」后果投板 ⇒ 且它们在「必须布通」桶里 ⇒ 这一趟收不了口** ★ |
| ★**D2** ★ | ★`B35` (1 条) ★ | ★**5V 源不补 ⇒ `LIGHT_5V` 的「必须布通」条件不成立 ⇒ 这一趟收不了口** ★ |
| ★**D3** ★ | ★`B38` (1 条) ★ | ★**丝印图形悬着 ⇒ 座装反 = 101 处硬短 ⇒ 板做出来不敢装 (★不改铜, 但这是「板能不能用」★)** ★ |
| ★**D4** ★ | ★`B37` (1 条) ★ | ★**四只 TP 不挪 ⇒ `HW/check_som_area_overlap.py` 开工前就 rc=1 · TP 压在 SoM 座承载区** ★ |
| ★**D5** ★ | ★`B36` (1 条) ★ | ★**LED_G 逃逸方式悬着 ⇒ 布局那一步没有确定的 LED_G 走线方案 ⇒ 布局改完可能还得改第二次 = 破「板只改一次」** ★ |
| ★**D6** ★ | ★`B40` + `B41` (2 条) ★ | ★**5 个 ref + 7 只 LDO 仍是通用模板 land ⇒ 板造出来装不上真件 ⇒ 这一趟白做** ★ |
| ★**D7** ★ | ★`B42` (1 条) ★ | ★**两只 FET 仍把栅极接在源极 + 共挂 `BAT_GATE` ⇒ 电池保护链不工作 ⇒ 这一趟白做** ★ |

★**★⇒ 一句话给老板 (★这是本页最要紧的一句★)★**: ★**这 7 条不是「可挑着做」, 是「这一趟的前置」—— 每一项都要改板, 晚拍 = 板 md5 变第二次 = 破「板只改一次」⇒ ⇒ 回一句「D1~D7 全过」, 那一趟今天就能起; 不回, 那一趟今天起不来 (★而且没有「先做 32 条别的」这条路, 因为那 8 条一动板, 整批就废了★)** ★


---

## ★★§2ter · ★★【★2026-12-04 02:0x · ★★第 0 步 (O1/O2) 已完成 —— 而且比原先说的更省: 闸的判据一个字都不用改★★】★★

★**★原先我在这页写的是「三道闸的期望文本同批修」⇒ ★★本轮实跑后: 那是多虑了——三道闸的【判据侧】探针全是「要求页里出现这些 OPN 串」, 改完事实后那些串一个都不少 ⇒ 判据侧【零改动】★★** ★
★**⇒ 只动了 5 个地方 (★其中 4 个是「事实」, 1 个是「哈希指针」★)** ★

| ★**#** ★ | ★**文件** ★ | ★**改了什么** ★ | ★**性质** ★ |
|---|---|---|---|
| ★**1** ★ | ★`state/_iss277_build_preflight.py` (★生成器 = 板侧项全集页的【产生点】★) ★ | ★**B40 的 action**: ★`U_BATPROT = TPS3808G01DBVR` ⇒ 改成 `U_BATPROT = BQ2970` (★DSE/WSON-6·1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V−★) · `U_SUPV` 补回 `TPS3808G01DBVR` (★SOT-23-6/DBV·1=RESET/2=GND/3=MR/4=CT/5=SENSE/6=VDD★) · `Q1/Q2` 补 `VSON-CLIP (DQG) 8 脚 + 中心散热 EP` · **B42 的 title/action/criterion/blocked_by**: ★pad 目标从 `pad2=G/pad3=S/pad4=G/pad5-8=D` ⇒ 改成 `pad1-3=源极(S)侧 · pad4=栅极(G)侧 · pad5-8+中心EP=漏极(D)侧` (★依据 `CSD16406Q3` = 1=S/2=S/3=S/4=G/5..8=D + EP=D★) · 并注明 `BQ2970` 是 `U_BATPROT` 的料·不在 B42 ★ | ★**事实订正 (产生点)★** ★ |
| ★**2** ★ | ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` (★页 = 生成器产物·★不能手改·★) ★ | ★**重跑生成器重出** ⇒ 页与生成器仍同源 (★钉板闸 `check_preflight_regen_idempotent.py` rc=0·重跑零差异★) ★ | ★**产物 (自动带出)★** ★ |
| ★**3** ★ | ★`HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ⑫ ★ | ★**同一个错的 pad 目标** (★`pad2=G/pad3=S/pad4=G/pad5-8=D`★) ⇒ 同批订正 ⇒ **★执行者照抄的那一行也不错了★** ★ | ★**事实订正 (执行面)★** ★ |
| ★**4** ★ | ★`HW/check_onepass_veto_to_boardside_gap.py` ★ | ★**只改它的 `--selftest` 夹具里那两行同源错误** (★842/846 行·假页面里的假 action 文本★) ⇒ **★判据侧 (`probe_tokens` / `boardside_action` / 绑定表) 一行未动** ★ ⇒ diff 可查: 该文件只有这 2 行变化 ★ | ★**夹具订正 (按 L-47: 只改夹具·判据方向不动)★** ★ |
| ★**5** ★ | ★`MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` ★ | ★**B42 登记的 `bound_sha1` 重登** (`e70beb23…` ⇒ `a22aa2c8…`) ⇒ ★**`status` / `reason` / `evidence` 一个字未动** ★ (★新哈希用闸自己的 `bound_sha1()` 函数算·零手写哈希★) ★ | ★**哈希指针同步 (真值同步·非落表)★** ★ |

★**★第 5 件是被动触发的 (★值得你知道·★这是那道闸的设计意图★)★★**: ★**MECH A 闸的 T6 = 「板侧改了标题/来源单 ⇒ 那条登记自动过期 ⇒ 判红 (强制复审)」** ⇒ ★**我改了 B42 的标题 ⇒ 那条登记的哈希就过期了 ⇒ 当场判红** ⇒ ★**⇒ 复审三项 (★① 登记 substance = `exempt` 不变 (BAT_GATE 在 MECH 域 0 命中 ⇒ 结构侧零判据过期) · ② evidence 仍成立 · ③ B40 的哈希没变 ⇒ 不动它★) ⇒ 重登指针** ★
★**★⇒ 现在页上与作业包上写的, 就是官网真值 (★TI SLPS202B / BQ2970 / TPS7A20 / TPS3808G01 原厂读数★) ⇒ ★**照着做 ⇒ `U_BATPROT` 不会画成别人的脚号 · `Q1`/`Q2` 不会把栅极接回源极**★★ ★

★**★闸的前后逐条对比 (★9 道 onepass 闸 + 3 道主门禁★)★★**: ★**基线 rc / selftest rc 与改后【逐条相同】** ★
- ★`check_onepass_preflight_coverage` 0/0 · `check_onepass_boardside_universe_delta` 0/1 (★★selftest rc=1 是【既有】状态·基线就 1·本轮未恶化也未改善·已登记为待办★) · `check_onepass_boardside_mech_delta` 0/0 (★中间一度翻红 1 ⇒ 那是第 5 件的哈希过期 ⇒ 重登后回 0·已留证★) · `check_onepass_veto_to_boardside_gap` 0/0 · `check_onepass_patch_landing_gate` 0/0 · `check_onepass_commit_order` 0/0 · `check_preflight_regen_idempotent` 0/0 · `check_iss354_mfg_closure` 0/0 · `check_onepass_boardside_action_spec` 0/0★ ★
- ★主门禁: ★`merge.py` rc=0 · `gate_check.py` rc=0 (★Q1 18/18★) · `check_boss_decision_onepager_closure.py` rc=0 (★T1 覆盖 7/7★) · `advance.py --json` decisions=7 · `issue_check.py` rc=1 (★24 条老账·零新增★) · `stage_gate.py` rc=1 (★G1 仍开·正确红★)★ ★
★**★板 + 三张真源表: 跑前跑后逐字节未动** ★: ★**板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B · 网表 `6aee500e60ba0732f83a9cf557ba90ab` · 脚表 `9174309df1ec9411ac8e8d9e80ee386a` · BOM `5b9993992405904a60ac96a020b375d8`** ★

★**★⇒ 第 0 步已完 ⇒ 那一趟的顺序从「落表侧」开始 (★不用再先修页了★) · 但【仍然等那 7 条】—— ★第 0 步修的是「照抄会抄错」, 不是「谁来拍」★★ ★


---

## ★★§2quater · ★★【★2026-12-04 03:0x · ★★第 8 件事: 「回完这 7 条」≠「能投板」—— ★★「必须布通 21/21」这个验收判据, 至今零证据★★】★★

★**★本轮实跑查实的硬事实 (★全部本机实读·零抄任何 agent 报告·读数级别=板级留证 + 网表级真源★)** ★

| ★**#** ★ | ★**事实** ★ | ★**证据** ★ |
|---|---|---|
| ★**1** ★ | ★**官方板 (18092 段) 的未连网 = 45 items / 43 网名** ★ | ★`state/official_18092_unc.drc.json` (★`unconnected_items` n=45 · `violations` n=0★) ★ |
| ★**2** ★ | ★**C4 真源 = 必须布通 21 行 / 20 网名 + 其余 24 行 / 23 网名 = 43 网名** ★ | ★`logs/iss428/c4_disposition_landing_45.json` (★本机实算★) ★ |
| ★**3** ★ | ★★★**官方板那 43 个未连网网名 == C4 全集 (逐字相等) ⇒ 那 20 个「必须布通」的网名, 官方板上【一条都没布通过】★★★ ★ | ★★本机实算对拍: `官方板未连网网名 == C4 全集? True` · `必须布通(20) 里官方板仍未连的: 20` · `C4 有但官方板已连通的 (应为 0): 无` · `官方板有但 C4 没有的: 无`★★ ★ |
| ★**4** ★ | ★**沙盒两臂离 21/21 差 9~11 条** ★ | ★`logs/iss447/27_board_ab_fix_vs_ctrl.txt`: 修正臂 **通 10/21 (未通 11)** · 对照臂 **通 12/21 (未通 9)** (★链后终板·main 自己重算★) ★ |

★**★★⇒ 结论 (★这条比那 7 条更要紧★)★★**: ★**「必须布通 21 行一条都不许未连网」是 G1 的判据, 而它至今【零证据可达】—— 官方板上那 20 个网一个都没布通过, 仅有的两个数据点(修正臂 10/21 · 对照臂 12/21)都差 9~11 条** ★ ★
★**★但也不能据此说「不可达」**: ★**那两臂只做了布局修正 —— 没带板面内容 (B33~B42)、没带老板那 7 条决策 ⇒ 「板面内容 + 布局 + 布线同批」这个组合从来没人跑过 ⇒ 「不可达」同样是【零证据】** ★
★**★★⇒ 所以这件事的正确解法不是「先投板看看」, 而是【先用一个零写板的沙盒臂把 21/21 验一遍】★★★ ★
★**★⇒ 为什么要趁早说 (★省的是老板的钱和那一次允许的板改★)★**: ★**投板后才发现 21/21 不可达 ⇒ 只有两条烂尾路: ① 带着遗留清单投 (★那是改 C4 桶值·★桶值是老板那一栏·★而且 C4 遗留只许变少·★) ② 重画 (★板 md5 变第二次 ⇒ 「板只改一次」当场破功·Gerber/投产包/留证链全作废·★) ⇒ ★**⇒ 在动板之前把这个数验出来, 是唯一不浪费那次板改的做法** ★

★**★★⇒ 对老板的实际含义 (★三句·★)★★**
1. ★**你回完 D1~D7 之后, 那一趟【不是直接开板】, 而是先跑一个零写板的沙盒臂**: ★**在副本上把【板面内容 30 条 + 布局修正 + 你拍定的那 7 条】一起做掉, 然后布线, 然后读「必须布通 21 行」到底通了没有** ★
2. ★**达标 (21/21 + DRC=0) ⇒ 才开那一趟 (板 md5 只变一次)** · ★**不达标 ⇒ 【一枚板都没动】, 我把「哪几条通不了、为什么不通」带回给你 ⇒ ★**那时要你再拍一次的是 C4 那一栏 (「必须布通」清单/桶值)—— ★★那本来就是你的一栏 (ISS-433 §7·遗留清单只许变少)★★** ★
3. ★**⇒ 所以你的回函不是「解锁开工」, 而是「解锁开工前的最后一次验证」+ 「解锁板面内容怎么改」⇒ ★★两件事一起解锁, 顺序不变: 你回 → 沙盒臂验证 → 达标才动板★★** ★

★**★沙盒臂的任务书已经备好 (★备而不派·★等你的回函★)★**: ★**`state/BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md`** ★
★**★它【零写板】**: ★**全程在副本上做 (★tmp/ 下的沙盒臂板·★真板三证跑前跑后逐字节不动★) · 不许碰 `HW/PCB/demo_mainboard.kicad_pcb` · 不许改闸判据 · 不许改 C4 桶值 · 不许外发** ★
★**★它的判决口径已经定死 (★省得它自己挑判据★)★**: ★**通 (21/21 全通 + DRC=0 + 清单外零铜不退化) ⇒ 达标可开板; 不通 ⇒ 【不许自己降标准】, 必须逐条点名「哪一条没通 + 为什么」交回 main ⇒ ★**由 main 把 C4 那一栏的事带回给老板** ★
