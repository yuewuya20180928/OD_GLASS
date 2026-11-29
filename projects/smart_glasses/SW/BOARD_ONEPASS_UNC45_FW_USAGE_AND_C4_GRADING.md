# ★★板那一趟 45 条 unconnected · 固件使用面全表 + 方案 C4 分级判据 (ISS-424)★★

> ★**本单性质**: 纯查证 + 纯分析 + 新建真相页 + 新建机器闸 · ★**零写板 · 零落表 · 零改既有闸 · 零挂链 · 零外发** ★
> ★**owner**: sw-lead (软件总工) · ★**交回**: main (★**C4 分级结果是老板的活, 本单一件不代拍★**) ★
> ★**上游**: ISS-338 (`SW/ONETRIP_ZERO_COPPER_SINGLE_END_FW_USAGE.md` · 方法论照抄) · ISS-334 / ISS-322 (`logs/iss322/` · 落桶与几何读数) · pm.yaml `boss_optionC_board_shape_layer_decision_20261129` (★**C4 = main 给老板的建议默认值, due 2026-11-30★**) ★
> ★**本单只回答一个问题**: ★**「如果老板拍 C4, 那份遗留清单的固件侧依据是什么? 45 条每一条: 固件到底用不用? 用了的话, 不布通会缺什么功能?」** ★
> ★**本单与已有页的边界**: `SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md` 讲的是★**板面拓扑**那一维 (板有没有铜) ⇒ 本单只引用不重复; ISS-338 的 9 行本单也只引用不重复 ⇒ ★**本单补的是剩下 36 行 + 把 9 行按今天的 SW 树重测** ★

## §0 一句话结论

★**今天 (2026-11-29 23:4x) 本机现跑 fresh DRC: 官方板 `unconnected_items` = ★**45 条** (涉及 43 个网名) · DRC violations = 0 · 与 11-23 那份读数【网名多重集逐条一致】⇒ 45 = 45, 板面没变★** ★

★**45 条里, 固件侧真判定为「用」= ★**37 条**; 「不用」= ★**1 条** (`FSIN_OUT`); 「不可判」= ★**7 条**
★**23 条高速 DSI/CSI 腿** ★**全部判「用」, 但判定依据不是引用而是功能语义** (main 裁决 Q3) ★
★**C4 的清单能不能今天就出? ⇒ ★**能出「草稿 + 判据 + 建议归桶」, 但★**不能出「定稿」** ★ ⇒ 因为 45 条里有 ★**5 条落「不可判」** (布线可行性口径未定 / 固件侧 0 数据) ⇒ ★**这 5 条既不许当「可布」也不许进遗留清单 ⇒ 必须先拍板/先补数据** ★

| ★口径★ | ★条数★ | ★网名★ |
|---|---:|---|
| ★**固件侧判定 = 用** ★ | **37** | ★**23 条高速腿 + 14 条单端/其他** ★ |
| ★**固件侧判定 = 不用** ★ | **1** | `FSIN_OUT` (ISS-344 已裁可悬空·条件式) ★ |
| ★**固件侧判定 = 不可判** ★ | **7** | `ID_DETECT_0` `ID_DETECT_1` `SPI_SCLK_BOOT` `SPI_MOSI_BOOT` `SPI_MISO_BOOT` `LED_G` `KEY_CAM` ★ |
| ★**C4 桶 = 可布** ★ | **18** | ★ISS-322 落桶「算法可解」 ★ |
| ★**C4 桶 = 不可布** ★ | **22** | ★ISS-322 落桶「几何不可布 (布局级)」★ |
| ★**C4 桶 = 不可判** ★ | **5** | `BAT_DET` `LED_G` `LED_G_D` `LIGHT_5V` `PWR_GOOD` ★ |

★**★关键自审: 今天这 45 条里, 只有 ★**4 条**的 SW 侧网名级是三跑全 0 (`LIGHT_5V` / `ID_DETECT_1` / `ID_DETECT_0` / `LED_G`) ⇒ ★**「零命中」只覆盖 4/45 (8.9%) ⇒ 本单绝大多数结论靠的是 L2/L3 (位号 + 板级功能链), 不是「grep 不到」** ★

## §1 今天的 unc 读数 (★本机现跑 fresh DRC · 不许抄 11-23 的旧数★)

★**命令 (本单实跑)** ★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
export TMPDIR="$PWD/tmp/iss424"      # ★ISS-348: /tmp 有 userquota, 落 /tmp 会出假读数 (rc=120 / 0 字节)★
state/kicad.sh pcb drc \
  --output logs/iss424/01_official_drc_fresh_20261129.json \
  --severity-error --severity-warning --format json \
  HW/PCB/demo_mainboard.kicad_pcb
```

★**rc = 0 · 原始关键行 (逐字)** ★

```
Found 0 violations
Found 45 unconnected items
Saved DRC Report to /home/yuewuya/.openclaw/workspace/projects/smart_glasses/logs/iss424/01_official_drc_fresh_20261129.json
DRC_RC=0
```

★**与 11-23 (`logs/iss334/00_official_drc_fresh.json`) 的差异说明** ★

| 项 | 11-23 读数 | ★今天 (11-29) 读数★ | 差异 |
|---|---|---|---|
| unconnected_items 条数 | 45 | ★**45** ★ | ★**0** ★ |
| 涉及网名数 | 43 | ★**43** ★ | ★**0** ★ |
| violations | 0 | ★**0** ★ | ★**0** ★ |
| 网名多重集 | — | ★**逐条一致** ★ | ★**`sorted(旧)==sorted(新)` ⇒ True** ★ |
| 新增网名 | — | ★**无** ★ | ★`set(旧) - set(新)` = ∅ ★ |
| 消失网名 | — | ★**无** ★ | ★`set(新) - set(旧)` = ∅ ★ |

★**⇒ 45 = 45, 板面自 11-23 起没动过 (板 md5 也没变, 见 §7) ⇒ ★**45 条这一份清单可以直接用, 不必重算拓扑** ★

## §2 45 条逐条表 (★固件使用面全表 · 每行都有盘上 file:line 依据★)

★**列释义 (照抄 ISS-338 §1-2 三层判据)** ★

| 列 | 含义 |
|---|---|
| ★L1 网名级★ | `SW/**` 三跑命中【行】数: V1 精确全名 / V2 不区分大小写 / V3 去分隔符词干 (ISS-338 §1-2) |
| ★L2 位号级★ | 该网两端器件位号在 `SW/**` 的命中行数 (功能等价锚点) |
| ★引用形态★ | ★**四档, 一条不许合并** (ISS-338 §2-1): 真代码路径 / 注释 / 文档提及 / 零引用 ★ |
| ★判定★ | ★**固件用不用**: 用 / 不用 / 不可判 (★**不可判单列一桶, 不许塞进「不用」★**) ★ |
| ★C4 桶★ | 可布 / 不可布 / 不可判 (★**布得出来吗**, 与「固件用不用」是两个维度 ★) |
| ★依据★ | 实测证据 / 板级语义 / 零数据 (★**零数据 ⇒ 判定与分桶都必须是不可判, 不许刷桶★**) |
| ★证据等级★ | [实测] / [推算] / [0数据] / [官网] |
| ★出脚余量★ | 该网**最紧端点**的逃逸余量 mm (★引用 ISS-322 原始读数, 非本单新算★) |

| # | 网名 | 域 | 高速腿 | 端点 (DRC 原文) | L1 V1/V2/V3 | L2 位号命中 | 引用形态 | ★判定★ | ★C4 桶★ | 依据 | 置信度 | 证据等级 | 出脚余量 mm | ★不布通的功能后果★ | 盘上依据 (file:line) |
|---:|---|---|:-:|---|---|---|---|---|---|---|---|---|---|---:|---|---|
| 1 | `LIGHT_3V3` | 电源域 · 光机屏 3.3V 轨 | — | C_BULK_LIGHT_3V3.1 → CONN_LIGHT.14 | 3/3/3 | CONN_CAM=28, CONN_LIGHT=23, RAIL_LIGHT_3V3=1, U_LDO_L33=7 | ★**文档提及** ★ | ★**用** ★ | ★**可布** ★ | 实测证据 | 高 | [实测] | +0.150 | 屏 3.3V 轨 (CONN_LIGHT pin14/15) + 相机模组 VCC3.3V (CONN_CAM pin28/29) 无电 ⇒ 屏不亮 + 相机模组不上电 ⇒ 端到端 <60ms 测量无对象 | `SW/DEMO_PANEL_WAVESHARE_2P8_SPEC.md:286`<br>`SW/DEMO_PANEL_SPEC_TRIAGE.md:161`<br>`HW/netlist_v1.csv:126` |
| 2 | `LIGHT_5V` | 电源域 · 相机模组 5V 轨 | — | CONN_CAM.30 → D_ESD_LIGHT.1 | 0/0/0 | CONN_CAM=28, D_ESD_LIGHT=6 | ★**零引用** ★ | ★**用** ★ | ★**不可判** ★ | 板级语义 | 高 | [实测] | +0.162 | 相机模组 VCC5V (CONN_CAM pin30/31) 无 5V ⇒ 相机不出图 ⇒ 端到端测量无对象 | `HW/netlist_v1.csv:160` |
| 3 | `CSI_D0_D1_P` | 高速差分腿 · 显示/相机 | ✔ | C_AC_CSI_D0_D1_P.2 → CONN_CAM.12 | 4/4/4 | CONN_CAM=28, C_AC_CSI_D0_D1_P=12 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:259`<br>`logs/iss322/12_hs_geometry_verdict.txt:30` |
| 4 | `I2C_A_SDA` | 控制总线 · 相机 SCCB (1.8V 域) | — | CONN_CAM.25 → J_SOM_P2.33 | 1/1/1 | CONN_CAM=28, J_SOM_P2=19, NET_I2C_A_SDA=1, R_PU_I2CA_SDA=9, TP_I2CA_SDA=6 | ★**真代码路径** ★ | ★**用** ★ | ★**可布** ★ | 实测证据 | 高 | [实测] | +0.063 | 相机 SCCB 数据线断 ⇒ IMX415 (@0x1a) 寄存器写不进 ⇒ 相机不出图 | `SW/RK3572_GPIO0_VCCIO_DOMAIN_FACTS.md:322`<br>`HW/netlist_v1.csv:168` |
| 5 | `PWR_GOOD` | 电源域 · 充电板 PG → 开机链 | — | R_PU_PG.2 → Q_PG.3 | 4/4/4 | J_CHG=32, NET_PWR_GOOD=1, Q_PG=40, R_PU_PG=8, TP_PG=10, U_CHG=39 | ★**文档提及** ★ | ★**用** ★ | ★**不可判** ★ | 实测证据 | 高 | [实测] | +0.524 | 充电板 PG (开漏) 断 ⇒ `Q_PG` 不导通 ⇒ 整机开不了机 ⇒ 一切板测做不了 | `SW/SW_TIMING_REVIEW.md:213`<br>`SW/SW_NEEDS_TRIAGE.md:247`<br>`HW/netlist_v1.csv:59` |
| 6 | `CSI_D0_D0_N` | 高速差分腿 · 显示/相机 | ✔ | TP_CSI_D0_N.1 → C_AC_CSI_D0_D0_N.2 | 2/2/2 | CONN_CAM=28, C_AC_CSI_D0_D0_N=15, TP_CSI_D0_N=12 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 相机链主段 (本表 #7 同网另一断点) 同样断 ⇒ 本行额外断的只是 `TP_CSI_D0_N` 测点 ⇒ 相机链后果不由本行单独承担 | `HW/netlist_v1.csv:257`<br>`logs/iss322/12_hs_geometry_verdict.txt:32` |
| 7 | `CSI_D0_D0_N` | 高速差分腿 · 显示/相机 | ✔ | C_AC_CSI_D0_D0_N.2 → CONN_CAM.14 | 2/2/2 | CONN_CAM=28, C_AC_CSI_D0_D0_N=15, TP_CSI_D0_N=12 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:257`<br>`logs/iss322/12_hs_geometry_verdict.txt:32` |
| 8 | `ID_DETECT_1` | 板级识别 · ID 跳线位 1 | — | J_SOM_P1.36 → 走线/过孔端 | 0/0/0 | J_SOM_P1=51 | ★**零引用** ★ | ★**不可判** ★ | ★**可布** ★ | 零数据 | 低 | [0数据] | -0.000 | 板版本 ID 位 1 读不出 ⇒ 板型识别失效; 同 ID_DETECT_0, 0 数据 | `HW/netlist_v1.csv:197` |
| 9 | `SPI_SCLK_BOOT` | 启动存储 · SPI-NOR 扩展位 | — | R_SER_SPI_SCLK.2 → J_BOOT1.1 | 3/3/3 | J_BOOT1=25, R_SER_SPI_SCLK=13 | ★**文档提及** ★ | ★**不可判** ★ | ★**可布** ★ | 零数据 | 低 | [0数据] | +0.161 | 若 SoM 侧改用 SPI-NOR 启动 ⇒ 该腿断 = 砖; 但 `J_BOOT1` 整件 DNP 且启动存储类型/容量 = P4 待原厂 ⇒ 0 数据 ⇒ 判不了 | `SW/STORAGE_CAPACITY_MATRIX.md:91`<br>`HW/netlist_v1.csv:202` |
| 10 | `SPI_MOSI_BOOT` | 启动存储 · SPI-NOR 扩展位 | — | R_SER_SPI_MOSI.2 → J_BOOT1.3 | 3/3/3 | J_BOOT1=25, R_SER_SPI_MOSI=13 | ★**文档提及** ★ | ★**不可判** ★ | ★**可布** ★ | 零数据 | 低 | [0数据] | +0.063 | 同 SPI_SCLK_BOOT (0 数据) | `SW/STORAGE_CAPACITY_MATRIX.md:91`<br>`HW/netlist_v1.csv:206` |
| 11 | `SPI_MISO_BOOT` | 启动存储 · SPI-NOR 扩展位 | — | R_SER_SPI_MISO.2 → J_BOOT1.4 | 3/3/3 | J_BOOT1=25, R_SER_SPI_MISO=13 | ★**文档提及** ★ | ★**不可判** ★ | ★**可布** ★ | 零数据 | 低 | [0数据] | +0.063 | 同 SPI_SCLK_BOOT (0 数据) | `SW/STORAGE_CAPACITY_MATRIX.md:91`<br>`HW/netlist_v1.csv:208` |
| 12 | `ID_DETECT_0` | 板级识别 · ID 跳线位 0 | — | 走线/过孔端 → J_SOM_P1.32 | 0/0/0 | J_SOM_P1=51, TP_ID=6 | ★**零引用** ★ | ★**不可判** ★ | ★**可布** ★ | 零数据 | 低 | [0数据] | -0.000 | 板版本 ID 位 0 读不出 ⇒ 板型识别失效; SW 侧无任何读它的判据 ⇒ 无已写死的 SW 功能损失, 但 SoM 侧固件是否读它 = 0 数据 | `HW/netlist_v1.csv:193` |
| 13 | `CSI_D0_D3_N` | 高速差分腿 · 显示/相机 | ✔ | C_AC_CSI_D0_D3_N.2 → CONN_CAM.2 | 2/2/2 | CONN_CAM=28, C_AC_CSI_D0_D3_N=14 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.063 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:269`<br>`logs/iss322/12_hs_geometry_verdict.txt:38` |
| 14 | `CSI_D0_D2_N` | 高速差分腿 · 显示/相机 | ✔ | C_AC_CSI_D0_D2_N.2 → CONN_CAM.5 | 3/3/3 | CONN_CAM=28, C_AC_CSI_D0_D2_N=12 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.063 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:265`<br>`logs/iss322/12_hs_geometry_verdict.txt:40` |
| 15 | `CSI_D0_D2_P` | 高速差分腿 · 显示/相机 | ✔ | C_AC_CSI_D0_D2_P.2 → CONN_CAM.6 | 4/4/4 | CONN_CAM=28, C_AC_CSI_D0_D2_P=12 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.063 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:263`<br>`logs/iss322/12_hs_geometry_verdict.txt:42` |
| 16 | `CSI_D0_D1_N` | 高速差分腿 · 显示/相机 | ✔ | C_AC_CSI_D0_D1_N.2 → CONN_CAM.11 | 3/3/3 | CONN_CAM=28, C_AC_CSI_D0_D1_N=14 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:261`<br>`logs/iss322/12_hs_geometry_verdict.txt:44` |
| 17 | `I2C_A_SCL` | 控制总线 · 相机 SCCB (1.8V 域) | — | J_SOM_P2.31 → CONN_CAM.24 | 1/1/1 | CONN_CAM=28, J_SOM_P2=19, NET_I2C_A_SCL=1, R_PU_I2CA_SCL=15, TP_I2CA_SCL=6 | ★**真代码路径** ★ | ★**用** ★ | ★**可布** ★ | 实测证据 | 高 | [实测] | +0.063 | 相机 SCCB 时钟线断 ⇒ 同 I2C_A_SDA ⇒ 相机不出图 | `SW/RK3572_GPIO0_VCCIO_DOMAIN_FACTS.md:321`<br>`HW/netlist_v1.csv:167` |
| 18 | `CAM_RESET_N` | 相机链 · 模组 RESET (低有效) | — | J_SOM_P1.54 → CONN_CAM.27 | 1/1/1 | CONN_CAM=28, J_SOM_P1=51 | ★**文档提及** ★ | ★**用** ★ | ★**可布** ★ | 板级语义 | 高 | [实测] | -0.000 | 相机模组 RESET 断 ⇒ 相机不出图 ⇒ 整条 MIPI-CSI 链死 ⇒ 端到端测量无对象 | `SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md:93`<br>`HW/netlist_v1.csv:285` |
| 19 | `I2C_B_SCL` | 控制总线 · 屏控制 I2C (3.3V 域) | — | CONN_LIGHT.11 → U_TEMP.1 | 3/3/3 | CONN_LIGHT=23, J_SOM_P2=19, R_PU_I2CB_SCL=10, TP_I2CB_SCL=6, U_TEMP=18 | ★**文档提及** ★ | ★**用** ★ | ★**可布** ★ | 实测证据 | 高 | [实测] | +0.000 | 屏控制 I2C 时钟断 ⇒ 屏点不亮 + 无法调光 + TMP117 读不到温度 (网表 [官方] 原文「必须接, 否则屏点不亮且无法调光」) | `SW/SW_TIMING_REVIEW.md:40`<br>`SW/SW_TIMING_REVIEW.md:234`<br>`HW/netlist_v1.csv:173` |
| 20 | `I2C_B_SCL` | 控制总线 · 屏控制 I2C (3.3V 域) | — | J_SOM_P2.11 → CONN_LIGHT.11 | 3/3/3 | CONN_LIGHT=23, J_SOM_P2=19, R_PU_I2CB_SCL=10, TP_I2CB_SCL=6, U_TEMP=18 | ★**文档提及** ★ | ★**用** ★ | ★**可布** ★ | 实测证据 | 高 | [实测] | +0.000 | 屏控制 I2C 时钟断 ⇒ 屏点不亮 + 无法调光 + TMP117 读不到温度 (网表 [官方] 原文「必须接, 否则屏点不亮且无法调光」) | `SW/SW_TIMING_REVIEW.md:40`<br>`SW/SW_TIMING_REVIEW.md:234`<br>`HW/netlist_v1.csv:231` |
| 21 | `I2C_B_SDA` | 控制总线 · 屏控制 I2C (3.3V 域) | — | CONN_LIGHT.12 → 走线/过孔端 | 1/1/1 | CONN_LIGHT=23, J_SOM_P2=19, R_PU_I2CB_SDA=7, TP_I2CB_SDA=6, U_TEMP=18 | ★**文档提及** ★ | ★**用** ★ | ★**可布** ★ | 实测证据 | 高 | [实测] | +0.050 | 同 I2C_B_SCL (屏不亮 + 无法调光) | `SW/SW_TIMING_REVIEW.md:234`<br>`HW/netlist_v1.csv:232` |
| 22 | `DSI_D0_D1_P_SRC` | 高速差分腿 · 显示/相机 | ✔ | J_SOM_P3.65 → R_SEL_D1_P.1 | 4/4/4 | J_SOM_P3=31, R_SEL_D1_P=12 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | -0.000 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:219`<br>`logs/iss322/12_hs_geometry_verdict.txt:46` |
| 23 | `DSI_D0_D1_P` | 高速差分腿 · 显示/相机 | ✔ | 走线/过孔端 → CONN_LIGHT.3 | 1/1/1 | CONN_LIGHT=23, R_SEL_D1_P=12, TP_DSI_D1_P=6 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:220`<br>`logs/iss322/12_hs_geometry_verdict.txt:48` |
| 24 | `DSI_D0_D0_P_SRC` | 高速差分腿 · 显示/相机 | ✔ | J_SOM_P3.59 → R_SEL_D0_P.1 | 4/4/4 | J_SOM_P3=31, R_SEL_D0_P=12 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | -0.000 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:215`<br>`logs/iss322/12_hs_geometry_verdict.txt:51` |
| 25 | `DSI_D0_D0_P` | 高速差分腿 · 显示/相机 | ✔ | CONN_LIGHT.9 → 走线/过孔端 | 2/2/2 | CONN_LIGHT=23, R_SEL_D0_P=12, TP_DSI_D0_P=6 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:216`<br>`logs/iss322/12_hs_geometry_verdict.txt:53` |
| 26 | `FSIN_OUT` | 时序测量 · 帧同步引出 | — | R_SER_FSIN.1 → TP_FSIN.1 | 7/7/7 | R_SER_FSIN=12, TP_FSIN=12 | ★**注释** ★ | ★**不用** ★ | ★**可布** ★ | 实测证据 | 中 | [实测] | +0.275 | 帧同步/曝光起始信号引不出 ⇒ 示波器法 (IT-P4-03/IT-P4-05) 不可用 ⇒ 端到端与光机延迟精度降级 ±4.2ms ⇒ ★精度降级, 不是功能全灭 | `SW/tools/check_sw_zero_copper_grade_consistency.py:36`<br>`HW/netlist_v1.csv:356` |
| 27 | `BAT_DET` | 模拟量 · 电池 ADC (SARADC_VIN5 1.8V 域) | — | J_SOM_P1.38 → C_DET_BAT.1 | 136/136/136 | C_DET_BAT=64, GND=134, J_SOM_P1=51, NET_BAT_DET=4, R_BAT_DET_1=45, R_BAT_DET_2=37 | ★**真代码路径** ★ | ★**用** ★ | ★**不可判** ★ | 实测证据 | 高 | [实测] | -0.000 | ADC 判决对象断 ⇒ 电量读数无硬件支撑 ⇒ `SW_REQUIREMENTS` M7-R6「软件侧确认电量读取正常」判据失效 | `SW/tools/timing_check.py:1301`<br>`SW/tools/check_timing_review_adc_sync.py:62`<br>`HW/netlist_v1.csv:184` |
| 28 | `LED_G` | 指示灯 · 绿灯驱动网 (SoC → R_LED_G) | — | J_SOM_P4.19 → 走线/过孔端 | 0/0/0 | J_SOM_P4=13, R_LED_G=12, TP_LED_G=10 | ★**零引用** ★ | ★**不可判** ★ | ★**不可判** ★ | 零数据 | 低 | [0数据] | -0.000 | 绿灯不亮; SW 侧网名级三跑全 0 且无任何绿灯功能判据 ⇒ 但 `D_LED_G` 物理落位未拍 (MECH) ⇒ 绿灯链端点都未定 ⇒ 0 数据 | `HW/netlist_v1.csv:303` |
| 29 | `KEY_CAM` | 按键 · CAM 键 (焊盘留, 不装) | — | SW_KEY_CAM.1 → J_SOM_P4.3 | 5/5/5 | C_KEY_CAM=12, GND=134, J_SOM_P4=13, R_KEY_CAM=12, SW_KEY_CAM=25 | ★**真代码路径** ★ | ★**不可判** ★ | ★**可布** ★ | 零数据 | 低 | [0数据] | -0.000 | 若产品不做 CAM 键 ⇒ 无损失; `SW_KEY_CAM`/`C_KEY_CAM`/`R_KEY_CAM` 整件 DNP ⇒ 产品是否要这个键 = 未拍板 ⇒ 0 数据 | `SW/tools/check_debug_header_fw_impact.py:49`<br>`HW/netlist_v1.csv:324` |
| 30 | `CSI_D0_D3_N_SRC` | 高速差分腿 · 显示/相机 | ✔ | C_AC_CSI_D0_D3_N.1 → J_SOM_P4.89 | 2/2/2 | C_AC_CSI_D0_D3_N=14, J_SOM_P4=13 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | -0.000 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:268`<br>`logs/iss322/12_hs_geometry_verdict.txt:56` |
| 31 | `DSI_D0_D1_N` | 高速差分腿 · 显示/相机 | ✔ | 走线/过孔端 → CONN_LIGHT.2 | 1/1/1 | CONN_LIGHT=23, R_SEL_D1_N=12, TP_DSI_D1_N=6 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:222`<br>`logs/iss322/12_hs_geometry_verdict.txt:59` |
| 32 | `DSI_D0_CK_N` | 高速差分腿 · 显示/相机 | ✔ | CONN_LIGHT.5 → 走线/过孔端 | 1/1/1 | CONN_LIGHT=23, R_SEL_CK_N=6, TP_DSI_CK_N=6 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:214`<br>`logs/iss322/12_hs_geometry_verdict.txt:62` |
| 33 | `DSI_D0_CK_P` | 高速差分腿 · 显示/相机 | ✔ | 走线/过孔端 → CONN_LIGHT.6 | 3/3/3 | CONN_LIGHT=23, R_SEL_CK_P=8, TP_DSI_CK_P=6 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:212`<br>`logs/iss322/12_hs_geometry_verdict.txt:65` |
| 34 | `DSI_D0_D0_N` | 高速差分腿 · 显示/相机 | ✔ | TP_DSI_D0_N.1 → CONN_LIGHT.8 | 1/1/1 | CONN_LIGHT=23, R_SEL_D0_N=12, TP_DSI_D0_N=6 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:218`<br>`logs/iss322/12_hs_geometry_verdict.txt:69` |
| 35 | `DSI_D0_D2_N` | 高速差分腿 · 显示/相机 | ✔ | 走线/过孔端 → CONN_LIGHT.16 | 1/1/1 | CONN_LIGHT=23, R_SEL_D2_N=12, TP_DSI_D2_N=6 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | +0.050 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:226`<br>`logs/iss322/12_hs_geometry_verdict.txt:72` |
| 36 | `JTAG_TDI` | 调试口 · JTAG 四线之 TDI | — | R_JTAG_TDI.2 → J_DEBUG.3 | 62/62/62 | J_DEBUG=99, R_JTAG_TDI=17 | ★**真代码路径** ★ | ★**用** ★ | ★**可布** ★ | 实测证据 | 高 | [实测] | +0.063 | JTAG 调试口断 ⇒ 救砖 S3 链断 (`SW/FLASH_AND_VERSION.md`) ⇒ 失败后只能拆机/换板 | `SW/tools/check_debug_header_fw_impact.py:46`<br>`SW/tools/check_debug_pin_order_contract.py:552`<br>`HW/netlist_v1.csv:393` |
| 37 | `LED_G_D` | 指示灯 · 绿灯串联段 (R_LED_G → D_LED_G) | — | R_LED_G.2 → D_LED_G.1 | 2/2/2 | D_LED_G=22, R_LED_G=12 | ★**真代码路径** ★ | ★**用** ★ | ★**不可判** ★ | 实测证据 | 高 | [实测] | +0.525 | 绿灯串联段断 ⇒ 绿灯不亮; 同族 `LED_B_D`/`LED_R_D` 都有铜 ⇒ 这是「该布没布」不是「不必布」 | `SW/tools/check_sw_ref_reachability.py:178`<br>`SW/tools/check_onepass_sw_sync.py:181`<br>`HW/netlist_v1.csv:304` |
| 38 | `DSI_D0_D2_N_SRC` | 高速差分腿 · 显示/相机 | ✔ | J_SOM_P3.75 → R_SEL_D2_N.1 | 2/2/2 | J_SOM_P3=31, R_SEL_D2_N=12 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | -0.000 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:225`<br>`logs/iss322/12_hs_geometry_verdict.txt:75` |
| 39 | `DSI_D0_D1_N_SRC` | 高速差分腿 · 显示/相机 | ✔ | J_SOM_P3.63 → R_SEL_D1_N.1 | 3/3/3 | J_SOM_P3=31, R_SEL_D1_N=12 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | -0.000 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:221`<br>`logs/iss322/12_hs_geometry_verdict.txt:78` |
| 40 | `DSI_D0_D0_N_SRC` | 高速差分腿 · 显示/相机 | ✔ | J_SOM_P3.57 → R_SEL_D0_N.1 | 3/3/3 | J_SOM_P3=31, R_SEL_D0_N=12 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | -0.000 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:217`<br>`logs/iss322/12_hs_geometry_verdict.txt:80` |
| 41 | `USB_CC2` | 合规 · USB Type-C CC2 Rd (5.1k) | — | R_CC2_D.1 → J_USB_C.B5 | 7/7/7 | J_TYPE_C=23, J_USB_C=81, R_CC2=9, R_CC2_D=16, USB_CC2=7 | ★**真代码路径** ★ | ★**用** ★ | ★**可布** ★ | 实测证据 | 高 | [实测]+[官网] | +0.050 | CC2 Rd 断 ⇒ sink 侧不再是「CC1+CC2 双路独立 Rd」⇒ 违反 Type-C 规范 ⇒ 合规风险 + 部分充电器不供电 | `SW/tools/check_debug_header_fw_impact.py:50`<br>`HW/netlist_v1.csv:429` |
| 42 | `CSI_D0_D0_N_SRC` | 高速差分腿 · 显示/相机 | ✔ | J_SOM_P4.65 → C_AC_CSI_D0_D0_N.1 | 2/2/2 | C_AC_CSI_D0_D0_N=15, J_SOM_P4=13 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | -0.000 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:256`<br>`logs/iss322/12_hs_geometry_verdict.txt:82` |
| 43 | `CSI_D0_D1_N_SRC` | 高速差分腿 · 显示/相机 | ✔ | J_SOM_P4.71 → C_AC_CSI_D0_D1_N.1 | 2/2/2 | C_AC_CSI_D0_D1_N=14, J_SOM_P4=13 | ★**文档提及** ★ | ★**用** ★ | ★**不可布** ★ | 板级语义 | 中 | [实测]+[推算] | -0.000 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:260`<br>`logs/iss322/12_hs_geometry_verdict.txt:84` |
| 44 | `UART_RX` | 调试口 · UART 板→主机方向 | — | J_UART.2 → J_SOM_P2.9 | 29/29/29 | J_SOM_P2=19, J_UART=85 | ★**真代码路径** ★ | ★**用** ★ | ★**可布** ★ | 实测证据 | 高 | [实测] | +0.000 | 板→主机日志抓取断 ⇒ `SW/tools/s2_board_run.sh` 取不到板端日志 ⇒ 板测无观测手段 | `SW/tools/check_debug_header_fw_impact.py:48`<br>`SW/tools/check_sw_false_connectivity_gate.py:46`<br>`HW/netlist_v1.csv:398` |
| 45 | `DSI_D0_D3_N_SRC` | 高速差分腿 · 显示/相机 | ✔ | J_SOM_P3.81 → R_SEL_D3_N.1 | 2/2/2 | J_SOM_P3=31, R_SEL_D3_N=12 | ★**文档提及** ★ | ★**用** ★ | ★**可布** ★ | 板级语义 | 中 | [实测]+[推算] | -0.000 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | `HW/netlist_v1.csv:229`<br>`logs/iss322/12_hs_geometry_verdict.txt:86` |

### §2-1 ★引用形态四档汇总 (★照抄 ISS-338 §2-1 · 一档都不许合并★)★

| 形态 | 条数 | 说明 |
|---|---:|---|
| ★**真代码路径** ★ | 8 | ★网名或位号被写进 ★**可执行闸脚本的逻辑/列表** ★ (不是注释、不是文档) ★ |
| ★**注释** ★ | 1 | ★只在代码注释里出现 ★ |
| ★**文档提及** ★ | 32 | ★命中 `SW/**` 的规格页/报告页/清单页 ★ |
| ★**零引用** ★ | 4 | ★网名级三跑全 0 (含所有拼写变体) ★ |

★**★关键自审 (照抄 ISS-338 §2-1 末尾那条)★**: ★**「引用形态」≠「固件用不用」** ★

- ★**23 条高速腿的引用形态几乎全是「文档提及」, 而且命中的是★**同一主题的报告页** (`SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md` 的逐条列铜表) ⇒ ★**那是「报告回声」, 不是「固件引用」** ★
- ★**⇒ 这就是 main 裁决 Q3 的原文理由**: ★**高速腿的终端是对面 SoM 的球位 + 对边连接器, 固件里通常只有寄存器配置, 「grep 不到」对它没有意义 ⇒ 不由固件引用判定, 由功能语义判定** ★
- ★**⇒ 高速腿的判定依据 = ★**拓扑 + 器件规格 + 官方板同款既成事实** ★ (见 §3) ★

## §3 高速腿专表 (★23 条 DSI/CSI · ★**不由固件引用判定, 由功能语义判定★**)★

★**Q3 裁决逐字执行**: ★**依据写「拓扑 + 器件规格 + 官方板同款既成事实」, 证据等级标 [实测]/[推算]/[0数据]** ★

★**拓扑 [实测]** = 今天的 DRC 读数 + 网表端点 (本机实跑, 见 §1/§2) ★
★**器件规格 [官方/推算]** = 网表 [官方] note 的「方向 / 电平 / 阻抗 / 连接」逐字 (如 `HW/netlist_v1.csv` DSI 直通位「★方案B 已随 RK3572 删除, 此位是**唯一通路**」· CSI SRC 位「方向 SoC→sensor; 电平 1.2V CML; 阻抗 100Ω ±10%」) ★
★**官方板同款既成事实 [实测]** = 官方板自己这 23 条高速腿的铜段数 (ZERO_FALSE_CONNECTIVITY §3: 15 条必需差分腿**全部零铜**) + `logs/iss322/12_hs_geometry_verdict.txt` (出脚可行 88/88, 但 23 条**全部被异族高速腿横穿**, 直走廊 3mm 内挪不动 16 条) ★

| # | 网名 | ★用途★ | ★对边器件★ | ★不布通的功能后果★ | 证据等级 |
|---:|---|---|---|---|---|
| 3 | `CSI_D0_D1_P` | 相机 MIPI CSI 差分腿的【模组侧】段 | SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 6 | `CSI_D0_D0_N` | 相机 MIPI CSI D0 lane0 N 腿的【测点分支】 | SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点 | 相机链主段 (本表 #7 同网另一断点) 同样断 ⇒ 本行额外断的只是 `TP_CSI_D0_N` 测点 ⇒ 相机链后果不由本行单独承担 | [实测]+[推算] |
| 7 | `CSI_D0_D0_N` | 相机 MIPI CSI 差分腿的【模组侧】段 | SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 13 | `CSI_D0_D3_N` | 相机 MIPI CSI 差分腿的【模组侧】段 | SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 14 | `CSI_D0_D2_N` | 相机 MIPI CSI 差分腿的【模组侧】段 | SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 15 | `CSI_D0_D2_P` | 相机 MIPI CSI 差分腿的【模组侧】段 | SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 16 | `CSI_D0_D1_N` | 相机 MIPI CSI 差分腿的【模组侧】段 | SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 22 | `DSI_D0_D1_P_SRC` | 显示 DSI 差分腿的【SoM 侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 23 | `DSI_D0_D1_P` | 显示 DSI 差分腿的【光机侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 24 | `DSI_D0_D0_P_SRC` | 显示 DSI 差分腿的【SoM 侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 25 | `DSI_D0_D0_P` | 显示 DSI 差分腿的【光机侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 30 | `CSI_D0_D3_N_SRC` | 相机 MIPI CSI 差分腿的【SoM 侧】段 | SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 31 | `DSI_D0_D1_N` | 显示 DSI 差分腿的【光机侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 32 | `DSI_D0_CK_N` | 显示 DSI 差分腿的【光机侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 33 | `DSI_D0_CK_P` | 显示 DSI 差分腿的【光机侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 34 | `DSI_D0_D0_N` | 显示 DSI 差分腿的【光机侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 35 | `DSI_D0_D2_N` | 显示 DSI 差分腿的【光机侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 38 | `DSI_D0_D2_N_SRC` | 显示 DSI 差分腿的【SoM 侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 39 | `DSI_D0_D1_N_SRC` | 显示 DSI 差分腿的【SoM 侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 40 | `DSI_D0_D0_N_SRC` | 显示 DSI 差分腿的【SoM 侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 42 | `CSI_D0_D0_N_SRC` | 相机 MIPI CSI 差分腿的【SoM 侧】段 | SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 43 | `CSI_D0_D1_N_SRC` | 相机 MIPI CSI 差分腿的【SoM 侧】段 | SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |
| 45 | `DSI_D0_D3_N_SRC` | 显示 DSI 差分腿的【SoM 侧】段 | SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | [实测]+[推算] |

★**★高速腿的判定理由 (逐条同款, 但功能后果按断点分三种)★** ★

1. ★**SoM 侧段 (`*_SRC`, J_SOM_P3/P4 球位 ↔ 板内 `R_SEL_*` / `C_AC_CSI_*`)** ★ — 断在这里 ⇒ ★**显示/相机链在 SoM 出口就断了** ⇒ 屏无图 / 相机无图 ⇒ 端到端 <60ms 测量无对象 ★
2. ★**对边连接器侧段 (`R_SEL_*` / `C_AC_CSI_*` ↔ `CONN_LIGHT` / `CONN_CAM`)** ★ — 断在这里 ⇒ ★**光机/相机模组侧断** ⇒ 同上后果 ★
3. ★**测点分支段 (`TP_CSI_D0_N` ↔ `C_AC_CSI_D0_D0_N`, 本表 #6)** ★ — ★**该网主段 (#7) 同时也断** ⇒ 相机链后果由 #7 承担 ⇒ ★**本行额外断的只是测点** ⇒ ★**登记遗留清单时这两行应合并成一条「`CSI_D0_D0_N` 整网」, 不要当成两个独立功能损失** ★

★**★23 条高速腿的 C4 桶: ★**不可布 22 条 + 可布 1 条** ★** (★不可判 0 条★) ★

★**⇒ 23 条高速腿里, ★**22 条落「不可布」** ★** (ISS-322 落桶「几何不可布 (布局级)」) ⇒ ★**这 22 条就是 C4 遗留清单的主体** ★

★**⇒ ★**1 条例外: `DSI_D0_D3_N_SRC` 落「可布」** ★** —— 依据 ISS-322 逐字: 「★**本族 (DSI_D0_D3) 段内序【未】翻转** (★`R_SEL_D3_P` 被挂在倒挂位 78.90/9.50 上掩盖了它★) ⇒ ★**走 pair-aware + 内层换层** ★」 ⇒ ★**⇒ 若 C4 走分级放行, 这条是高速腿里唯一【被要求布通】的一条 ⇒ 它的出脚余量 (-0.000 mm) 必须在板那一趟先核一遍** ★
★**归桶理由 [实测]**: ★**DSI lane 段内 P/N 顺序翻转 (实测 17/47 处) / CSI 连接器侧 P/N 顺序翻转 (Δx=0.50mm)** ★ ⇒ ★**该族必须交叉才能连** ⇒ 布局级钉死 ⇒ ★**当前板形下布不通** ★
★**置信度: 中** ★ — ★**因为 ISS-420 (11-29 21:3x) 实测: 把 10 个 `R_SEL_*` + 10 个 `TP_DSI_*` 钉回官方板坐标, 几何层全部转绿 (lane 交叉数 45→0) ⇒ ★**「不可布」这个结论要在板那一趟用新基线重测**, 本单不代拍** ★

## §4 C4 三桶判据定义 + 初步归桶 + 遗留清单可机读格式

### §4-1 ★三桶判据定义 (★逐条可判 · ★**本单只给判据, 不代拍分级结果**★)★

★**先把两个维度分开 (★这是本单最容易搞混的一处★)** ★

| 维度 | 问什么 | 谁的地界 |
|---|---|---|
| ★**固件用不用** ★ | ★**不布通, SW 侧已写死的功能会不会做不出来** ★ | ★**本单 (sw-lead) 的地界** ★ |
| ★**布得出来吗** ★ | ★**当前板形 + 官方同配方布线器能力下, 这条能不能布通** ★ | ★**hw / 布线器的地界** (★本单只引用 ISS-322 已有读数, 不重新判★) ★ |

★**⇒ C4 的三桶判在【布得出来吗】那一维; ★【固件用不用】是遗留清单每一条必须附的【后果登记】★** ★

| ★C4 桶★ | ★判据 (逐条可判)★ | ★C4 放行时的处置★ | ★进不进遗留清单★ |
|---|---|---|---|
| ★**可布** ★ | ★**有 [实测] 布线可行性读数说它能布通** (端点出得来 + 走廊问题可由让路/换层/pair-aware 解) ⇒ ⇒ ★**C4 放行的前提是它必须布通** ★ | ★**必须布通** ★ | ★**不进** ⇒ 若最终没布通, 那是缺陷, 要走 C1/C2/C3 而不是 C4 ★ |
| ★**不可布** ★ | ★**有 [实测] 读数说它布不通** (布局级 P/N 顺序翻转 / 几何钉死 / 官方同配方 A* 补上 0 条) ⇒ ⇒ ★**C4 放行时接受它不布通** ★ | ★**接受不布通** ★ | ★**进** ⇒ ★**必须显式登记 + 必须附固件侧后果** ★ |
| ★**不可判** ★ | ★**两侧任一没有结论**: 布线可行性口径未定 (终点/钉位/极性未拍板) 或 固件侧 0 数据 ⇒ ⇒ ★**既不许当可布, 也不许进遗留清单** ★ | ★**不许默默带过** ★ | ★**不进** ⇒ ★**必须先拍板 / 先补数据, 再定** ★ |

★**★「不许刷桶」硬规则 (★本单自守★)★ — ★**分两个轴, 各管各的 (★本闸 T5 首版把两个轴混在一起, 被本闸自己打红后改的·见下面那段「首版 T5 的自曝」★)★** ★

| 规则 | 管哪根轴 | 判据 | 为什么 |
|---|---|---|---|
| ★**R1 零数据不许钉死结论** ★ | ★固件侧判定轴★ | ★**依据 = 零数据 ⇒ 固件判定必须是「不可判」** ★ | ★**不许把 0 数据行钉成确定结论, 来把 C4 的清单凑整齐** ★ |
| ★**R2 「不可布」必须写后果** ★ | ★C4 桶轴★ | ★**分桶 = 不可布 ⇒ 必须写出【不布通的功能后果】** ★ | ★**不许「判死但没写后果」把老板蒙过去** ★ |
| ★**R3 后果未知的网不许默认接受** ★ | ★交叉轴★ | ★**固件判定 = 不可判 ⇒ 分桶不许是「不可布」** ★ | ★**后果都还不知道的网, 不许被默认当成「布不出来就那样」** ★ |

★**★首版 T5 的自曝 (★本单如实记录·零隐瞒★)★**: ★**本闸 T5 第一版写的是「依据=零数据 ⇒ 判定与分桶都必须是不可判」** ⇒ ★**它把【固件侧判定】和【布线可行性】两个维度混成了一条** ⇒ ★**跑出来 7 行假红 (`ID_DETECT_0/1` · `SPI_*_BOOT` 三条: 固件侧确实判不了, 但 ISS-322 的布线侧判定是「算法可解」= 可布)** ⇒ ⇒ ★**改的是【规则】不是【数据】: 拆成 R1/R2/R3 三道轴分离的闸 ⇒ 重跑全绿** ★

### §4-2 ★45 条初步归桶 (★建议 · 零代拍★)★

★**归桶来源 [实测·他单]**: ★**ISS-322 落桶逻辑原样复跑** (`logs/iss322/scripts/build_table45.py` · 逻辑只依赖网名 ⇒ 可以在今天的 fresh DRC 读数上原样复跑) ⇒ ★**落桶分布 不可布 22 / 可布 18 / 不可判 5 ⇒ 与 ISS-322 当时落的分布逐条一致** ★

| ★C4 桶★ | ★条数★ | ★判据依据 (本单复跑口径)★ | ★归桶结果★ |
|---|---:|---|---|
| ★**不可布** ★ | **22** | ★ISS-322「几何不可布 (布局级)」⇒ DSI lane 段内 P/N 顺序翻转 / CSI 连接器侧 P/N 顺序翻转 ★ | ★`CSI_D0_D1_P`, `CSI_D0_D0_N`, `CSI_D0_D0_N`, `CSI_D0_D3_N`, `CSI_D0_D2_N`, `CSI_D0_D2_P`, `CSI_D0_D1_N`, `DSI_D0_D1_P_SRC`, `DSI_D0_D1_P`, `DSI_D0_D0_P_SRC`, `DSI_D0_D0_P`, `CSI_D0_D3_N_SRC`, `DSI_D0_D1_N`, `DSI_D0_CK_N`, `DSI_D0_CK_P`, `DSI_D0_D0_N`, `DSI_D0_D2_N`, `DSI_D0_D2_N_SRC`, `DSI_D0_D1_N_SRC`, `DSI_D0_D0_N_SRC`, `CSI_D0_D0_N_SRC`, `CSI_D0_D1_N_SRC` ★ |
| ★**可布** ★ | **18** | ★ISS-322「算法可解」⇒ 端点可出 + 走廊中段被堵 ⇒ 让路闸/换层/pair-aware 可解 ★ | ★`LIGHT_3V3`, `I2C_A_SDA`, `ID_DETECT_1`, `SPI_SCLK_BOOT`, `SPI_MOSI_BOOT`, `SPI_MISO_BOOT`, `ID_DETECT_0`, `I2C_A_SCL`, `CAM_RESET_N`, `I2C_B_SCL`, `I2C_B_SCL`, `I2C_B_SDA`, `FSIN_OUT`, `KEY_CAM`, `JTAG_TDI`, `USB_CC2`, `UART_RX`, `DSI_D0_D3_N_SRC` ★ |
| ★**不可判** ★ | **5** | ★ISS-322「口径未定」⇒ 终点/钉位/极性未拍板 ★ | ★`LIGHT_5V`, `PWR_GOOD`, `BAT_DET`, `LED_G`, `LED_G_D` ★ |

★**★注意: 「不可判」这 5 条里有 ★**4 条的固件侧判定是「用」** (`CAM_RESET_N` 不在内, 实际是 `BAT_DET`/`LED_G`/`LED_G_D`/`LIGHT_5V`/`PWR_GOOD` 五条里 4 条判「用」/1 条判「不可判」) ⇒ ★**「布不出来」+「固件要用」叠加 ⇒ 这几条是遗留清单里最该被老板看见的** ★

### §4-3 ★遗留清单可机读格式 (★供 main 挂到 Gerber 评审页的那张表长什么样★)★

★**列定义 (★一张表, 45 行, 每行都带证据; ★零代拍★)★**

| 列 | 类型 | 填法 | 来源 |
|---|---|---|---|
| `idx` | int | 1..45, 与 DRC `unconnected_items` 顺序一致 | DRC json 逐条 |
| `net` | str | 网名 | DRC json |
| `domain` | str | 电源域/显示/相机/调试/存储/温度/ADC/按键/板级ID/USB-C | 本单归类 |
| `highspeed` | bool | 网名前缀 ∈ `CSI_D0_`/`DSI_D0_` | ★`HW/check_s8_target_list.py` `DIFF_PREFIXES` 实读 ★ |
| `endpoints` | str | 两个端点的 `ref.pad` | DRC json 原文 |
| `l1.v1/v2/v3` | int | SW 侧网名级三跑命中行数 | 本机扫描 |
| `ref_form` | enum | 真代码路径 / 注释 / 文档提及 / 零引用 | ISS-338 §2-1 四档 |
| `fw_verdict` | enum | 用 / 不用 / 不可判 | 本单判定 |
| `fw_impact` | str | ★**不布通缺什么功能 (一句话)** ★ | 本单判定 |
| `bucket_c4` | enum | 可布 / 不可布 / 不可判 | ★**★老板拍★** (本单只给建议 + 置信度) ★ |
| `basis` | enum | 实测证据 / 板级语义 / 零数据 | 本单 |
| `confidence` | enum | 高 / 中 / 低 | 本单 |
| `evidence_grade` | enum | [实测] / [推算] / [0数据] / [官网] | 本单 |
| `evidence_lines` | list[str] | `path:line` ★**每行都必须能在盘上核到** ★ | 本机实跑 |
| `escape_margin_mm` | float | 该网最紧端点逃逸余量 | ★引用 ISS-322 读数 ★ |
| `c4_disposition` | enum | ★**放行处置 (★老板拍★)** ★ | ★空着 = 未拍 ★ |

★**排序规则 (★零代拍·只给规则★)★**

1. ★**先按 `bucket_c4`**: 不可布 → 不可判 → 可布 (★遗留清单最先看的就是「不可布」★)
2. ★**同桶内按「固件后果严重度」**: 用 > 不可判 > 不用 (★固件真要用的排前面★)
3. ★**同桶同后果内按 `domain`**: 电源域/相机链/显示链 → 调试口 → 存储/板级ID (★主链排前面★)
4. ★**再同则按 `idx` 升序** (★保证每次生成表一样·可 diff★)

★**一行示例 (★机器读·可直接贴进 Gerber 评审页★)★**

```json
{
 "idx": 18,
 "net": "CAM_RESET_N",
 "domain": "相机链 · 模组 RESET (低有效)",
 "highspeed": false,
 "endpoints": "J_SOM_P1.54 → CONN_CAM.27",
 "l1": {
  "v1": 1,
  "v2": 1,
  "v3": 1
 },
 "ref_form": "文档提及",
 "fw_verdict": "用",
 "fw_impact": "相机模组 RESET 断 ⇒ 相机不出图 ⇒ 整条 MIPI-CSI 链死 ⇒ 端到端测量无对象",
 "bucket_c4": "可布",
 "basis": "板级语义",
 "confidence": "高",
 "evidence_grade": "[实测]",
 "evidence_lines": [
  "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md:93",
  "HW/netlist_v1.csv:285"
 ],
 "escape_margin_mm": -0.0
}
```

★**★本单不代拍的地方 (★逐条点名★)★** ★

- ★**`bucket_c4` 的最终值** = ★**老板的活** (pm.yaml `boss_optionC_board_shape_layer_decision_20261129` · to=boss · due 2026-11-30) ★
- ★**`c4_disposition` (放行处置) 本单一个字都没填** ⇒ 留给老板 ★
- ★**C4 清单能不能今天就出** ⇒ ★**能出草稿, 不能出定稿** (★5 条不可判 ⇒ 必须先拍板★) ★

## §5 零命中自证 (★照抄 ISS-338 §1-3 / §1-4 的方法★)

### §5-1 ★扫法有效性自证 (★阳性对照★)

★**ISS-338 §1-3 逐字**: ★**「不然『0 命中』可以是『扫错了』」** ★ ⇒ ★**用一条【必然有引用】的网做阳性对照** ★

| ★阳性对照网★ | ★V1 / V2 / V3 命中行数★ | ★命中文件数★ | 说明 |
|---|---:|---:|---|
| ★**`BAT_DET`** ★ | ★**136 / 136 / 136** ★ | ★**11** ★ | ★同族 ADC/单端信号网; ISS-338 §1-3 当天读数 = 121 行 ⇒ ★**今天 136 行, 扫法仍然有效** ★ |

★**⇒ 同一套扫法在 `SW/**` 上能打中 `BAT_DET` (136 行) ⇒ ★**「0 命中」是真的 0, 不是扫错了** ★

### §5-2 ★扫描范围回显 (★ISS-338 §1-3 复现陷阱★)

| 项 | 读数 |
|---|---|
| 扫描根 | `SW/**` (项目盘) |
| 扫描文件数 | ★**170** ★ |
| 其中二进制 (latin-1 解码照扫) | ★**9** ★ |
| 扫过的字节 | ★**43.4 MB** ★ |
| ★排除的目录★ | `__pycache__` (排除 `.pyc` 编译产物) |
| ★排除的【本单自产文件】★ | ★`BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` (本真相页) · `check_sw_unc45_fw_usage.py` (本闸) · `ONETRIP_ZERO_COPPER_SINGLE_END_FW_USAGE.md` (ISS-338 原页) ★ |
| ★排除的理由★ | ★**ISS-338 §1-3 原文: 「复现时必须排除本单自产文件, 否则会把『报告』误读成『引用』」★ |

★**★本单实测到的一个新事实 (★ISS-338 §1-3 的陷阱今天【变种】了★)★** ★

★**ISS-338 §2 当天写的「9 条网名级零引用」, ★**今天复跑【不成立】★** ⇒ ★**但它当时【没有错】, 是 SW 树长大了★** ★

| 网名 | ★ISS-338 §2 当时读数★ | ★今天读数 (V1)★ | 命中落在哪 |
|---|---:|---:|---|
| `CAM_RESET_N` | 0 | ★**1** ★ | `SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md` (11-24 的报告页) |
| `JTAG_TDI` | 0 | ★**62** ★ | `SW/tools/check_debug_header_fw_impact.py` + `check_debug_pin_order_contract.py` (闸脚本) + 报告页 |
| `USB_CC2` | 0 | ★**7** ★ | `SW/tools/check_debug_header_fw_impact.py` (闸脚本) + 报告页 |
| `UART_RX` | 0 | ★**29** ★ | `SW/tools/check_debug_header_fw_impact.py` + `check_sw_false_connectivity_gate.py` + 报告页 |
| `LED_G_D` | 0 | ★**2** ★ | `SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md` (报告页) |
| `SPI_SCLK_BOOT` | 0 | ★**3** ★ | `SW/STORAGE_CAPACITY_MATRIX.md` + 报告页 |
| `SPI_MOSI_BOOT` | 0 | ★**3** ★ | 同上 |
| `SPI_MISO_BOOT` | 0 | ★**3** ★ | 同上 |
| `FSIN_OUT` | 0 | ★**7** ★ | `SW/tools/check_sw_zero_copper_grade_consistency.py` (注释) + 报告页 |

★**⇒ 判据没变, 是【扫描范围】变了: ★**命中落在【后来新增的报告页 / 闸脚本】里 ⇒ ★**这正是 ISS-338 §1-3 说的「报告 ≠ 引用」的变种** ⇒ ★**本单把「报告回声」单独标出来 (见 §2-1), 不把它算成「固件用」** ★

★**★ISS-338 §1-4 的方法论今天仍然成立 (★本单逐字沿用★)★** ★

> ★**实测事实**: ★**本项目 `SW/**` 里没有一行 C / 没有 `.dts` / 没有固件镜像 / 没有 `overlay`** ⇒ ★**所以本单能回答的是「★**SW 侧已写死的规格/脚本/闸有没有依赖它**★」, 而不是「★**板上那颗 SoC 的 Linux 驱动会不会用某个 GPIO**★」** ★
> ⇒ ★**因此每条网都额外查了 L3 板级功能链 (网表 `[官方]` 说明 + 原厂 dts 参照) ⇒ ★**网名级 0 引用 ≠ 可以悬空** ★

★**★今天真正的「零引用」只有 4 条 (`LIGHT_5V` / `ID_DETECT_1` / `ID_DETECT_0` / `LED_G`) ⇒ ★**本单 45 条里 41 条的结论靠 L2/L3, 不靠 grep** ★

### §5-3 ★L1/L2/L3 三跑读数全表 (★45 条逐条·机器读★)★

| # | 网名 | L1 V1 | L1 V2 | L1 V3 | ★L2 位号命中 (位号=行数)★ |
|---:|---|---:|---:|---:|---|
| 1 | `LIGHT_3V3` | 3 | 3 | 3 | CONN_CAM=28, CONN_LIGHT=23, RAIL_LIGHT_3V3=1, U_LDO_L33=7 |
| 2 | `LIGHT_5V` | 0 | 0 | 0 | CONN_CAM=28, D_ESD_LIGHT=6 |
| 3 | `CSI_D0_D1_P` | 4 | 4 | 4 | CONN_CAM=28, C_AC_CSI_D0_D1_P=12 |
| 4 | `I2C_A_SDA` | 1 | 1 | 1 | CONN_CAM=28, J_SOM_P2=19, NET_I2C_A_SDA=1, R_PU_I2CA_SDA=9, TP_I2CA_SDA=6 |
| 5 | `PWR_GOOD` | 4 | 4 | 4 | J_CHG=32, NET_PWR_GOOD=1, Q_PG=40, R_PU_PG=8, TP_PG=10, U_CHG=39 |
| 6 | `CSI_D0_D0_N` | 2 | 2 | 2 | CONN_CAM=28, C_AC_CSI_D0_D0_N=15, TP_CSI_D0_N=12 |
| 7 | `CSI_D0_D0_N` | 2 | 2 | 2 | CONN_CAM=28, C_AC_CSI_D0_D0_N=15, TP_CSI_D0_N=12 |
| 8 | `ID_DETECT_1` | 0 | 0 | 0 | J_SOM_P1=51 |
| 9 | `SPI_SCLK_BOOT` | 3 | 3 | 3 | J_BOOT1=25, R_SER_SPI_SCLK=13 |
| 10 | `SPI_MOSI_BOOT` | 3 | 3 | 3 | J_BOOT1=25, R_SER_SPI_MOSI=13 |
| 11 | `SPI_MISO_BOOT` | 3 | 3 | 3 | J_BOOT1=25, R_SER_SPI_MISO=13 |
| 12 | `ID_DETECT_0` | 0 | 0 | 0 | J_SOM_P1=51, TP_ID=6 |
| 13 | `CSI_D0_D3_N` | 2 | 2 | 2 | CONN_CAM=28, C_AC_CSI_D0_D3_N=14 |
| 14 | `CSI_D0_D2_N` | 3 | 3 | 3 | CONN_CAM=28, C_AC_CSI_D0_D2_N=12 |
| 15 | `CSI_D0_D2_P` | 4 | 4 | 4 | CONN_CAM=28, C_AC_CSI_D0_D2_P=12 |
| 16 | `CSI_D0_D1_N` | 3 | 3 | 3 | CONN_CAM=28, C_AC_CSI_D0_D1_N=14 |
| 17 | `I2C_A_SCL` | 1 | 1 | 1 | CONN_CAM=28, J_SOM_P2=19, NET_I2C_A_SCL=1, R_PU_I2CA_SCL=15, TP_I2CA_SCL=6 |
| 18 | `CAM_RESET_N` | 1 | 1 | 1 | CONN_CAM=28, J_SOM_P1=51 |
| 19 | `I2C_B_SCL` | 3 | 3 | 3 | CONN_LIGHT=23, J_SOM_P2=19, R_PU_I2CB_SCL=10, TP_I2CB_SCL=6, U_TEMP=18 |
| 20 | `I2C_B_SCL` | 3 | 3 | 3 | CONN_LIGHT=23, J_SOM_P2=19, R_PU_I2CB_SCL=10, TP_I2CB_SCL=6, U_TEMP=18 |
| 21 | `I2C_B_SDA` | 1 | 1 | 1 | CONN_LIGHT=23, J_SOM_P2=19, R_PU_I2CB_SDA=7, TP_I2CB_SDA=6, U_TEMP=18 |
| 22 | `DSI_D0_D1_P_SRC` | 4 | 4 | 4 | J_SOM_P3=31, R_SEL_D1_P=12 |
| 23 | `DSI_D0_D1_P` | 1 | 1 | 1 | CONN_LIGHT=23, R_SEL_D1_P=12, TP_DSI_D1_P=6 |
| 24 | `DSI_D0_D0_P_SRC` | 4 | 4 | 4 | J_SOM_P3=31, R_SEL_D0_P=12 |
| 25 | `DSI_D0_D0_P` | 2 | 2 | 2 | CONN_LIGHT=23, R_SEL_D0_P=12, TP_DSI_D0_P=6 |
| 26 | `FSIN_OUT` | 7 | 7 | 7 | R_SER_FSIN=12, TP_FSIN=12 |
| 27 | `BAT_DET` | 136 | 136 | 136 | C_DET_BAT=64, GND=134, J_SOM_P1=51, NET_BAT_DET=4, R_BAT_DET_1=45, R_BAT_DET_2=37 |
| 28 | `LED_G` | 0 | 0 | 0 | J_SOM_P4=13, R_LED_G=12, TP_LED_G=10 |
| 29 | `KEY_CAM` | 5 | 5 | 5 | C_KEY_CAM=12, GND=134, J_SOM_P4=13, R_KEY_CAM=12, SW_KEY_CAM=25 |
| 30 | `CSI_D0_D3_N_SRC` | 2 | 2 | 2 | C_AC_CSI_D0_D3_N=14, J_SOM_P4=13 |
| 31 | `DSI_D0_D1_N` | 1 | 1 | 1 | CONN_LIGHT=23, R_SEL_D1_N=12, TP_DSI_D1_N=6 |
| 32 | `DSI_D0_CK_N` | 1 | 1 | 1 | CONN_LIGHT=23, R_SEL_CK_N=6, TP_DSI_CK_N=6 |
| 33 | `DSI_D0_CK_P` | 3 | 3 | 3 | CONN_LIGHT=23, R_SEL_CK_P=8, TP_DSI_CK_P=6 |
| 34 | `DSI_D0_D0_N` | 1 | 1 | 1 | CONN_LIGHT=23, R_SEL_D0_N=12, TP_DSI_D0_N=6 |
| 35 | `DSI_D0_D2_N` | 1 | 1 | 1 | CONN_LIGHT=23, R_SEL_D2_N=12, TP_DSI_D2_N=6 |
| 36 | `JTAG_TDI` | 62 | 62 | 62 | J_DEBUG=99, R_JTAG_TDI=17 |
| 37 | `LED_G_D` | 2 | 2 | 2 | D_LED_G=22, R_LED_G=12 |
| 38 | `DSI_D0_D2_N_SRC` | 2 | 2 | 2 | J_SOM_P3=31, R_SEL_D2_N=12 |
| 39 | `DSI_D0_D1_N_SRC` | 3 | 3 | 3 | J_SOM_P3=31, R_SEL_D1_N=12 |
| 40 | `DSI_D0_D0_N_SRC` | 3 | 3 | 3 | J_SOM_P3=31, R_SEL_D0_N=12 |
| 41 | `USB_CC2` | 7 | 7 | 7 | J_TYPE_C=23, J_USB_C=81, R_CC2=9, R_CC2_D=16, USB_CC2=7 |
| 42 | `CSI_D0_D0_N_SRC` | 2 | 2 | 2 | C_AC_CSI_D0_D0_N=15, J_SOM_P4=13 |
| 43 | `CSI_D0_D1_N_SRC` | 2 | 2 | 2 | C_AC_CSI_D0_D1_N=14, J_SOM_P4=13 |
| 44 | `UART_RX` | 29 | 29 | 29 | J_SOM_P2=19, J_UART=85 |
| 45 | `DSI_D0_D3_N_SRC` | 2 | 2 | 2 | J_SOM_P3=31, R_SEL_D3_N=12 |

## §6 留给 main 的问句 (★一条都不代拍★)

★**以下每条都是【本单查到的事实 ⇒ 需要 main / 老板拍的口径】, 本单【没有】给答案★** ★

1. ★**Q-A · `bucket_c4` 的最终值谁拍? ★** — pm.yaml `boss_optionC_board_shape_layer_decision_20261129` (★**to=boss · due 2026-11-30**) ⇒ ★**本单只给了 22/18/5 的建议归桶 + 判据 + 置信度, 一个值都没代拍** ★
2. ★**Q-B · 那 5 条「不可判」先拍谁? ★** — `BAT_DET` / `LED_G` / `LED_G_D` / `LIGHT_5V` / `PWR_GOOD` ⇒ ★**ISS-322 登记的死因是「终点/钉位/极性未拍板」(A1 / W-1 / W-2 / W-4 / `D_LED_G` 位置) ⇒ 这 5 条拍完, C4 清单才能从 40 条变成 45 条** ★
3. ★**Q-C · `FSIN_OUT` 在 C4 里怎么登? ★** — ISS-344 终裁「可悬空·条件式」, 条件 = ★**板那一趟的新基线上它仍是零铜** ⇒ ★**「标 NC」是板那一趟的动作; C4 清单里它算「可布」(ISS-322 落桶=算法可解) 还是算「已豁免」? ★** ★
4. ★**Q-D · 高速腿的 22 条「不可布」, 老板认的是哪一版几何? ★** — ★**ISS-322 (11-18) 的落桶** 说「布局级钉死」, 但 ★**ISS-420 (11-29 21:3x) 实测「官方锚点臂」把几何层全部转绿** ⇒ ★**本单按 ISS-322 落桶给了建议值 (置信度 中), 但 ★**C4 清单的 22 条要用哪一版几何, 必须重跑一次再定** ★
5. ★**Q-E · `ID_DETECT_0/1` 要不要进清单? ★** — SW 侧三跑全 0 且无任何读它的判据 ⇒ ★**固件侧判「不可判」; 但 SoM 侧固件是否读板级 ID = 0 数据 ⇒ ★**要不要去问原厂, 还是直接按「不可判」处理** ★
6. ★**Q-F · `KEY_CAM` 产品上到底做不做? ★** — ★**整件 DNP (焊盘留, 不装)**, 但 SW 侧闸把它写进必检网表 ⇒ ★**「闸的必检表」≠「产品功能需求」⇒ 这个键拍不拍, 决定它进不进清单** ★
7. ★**Q-G · C4 与板框第一问 (甲/乙) 的先后? ★** — pm.yaml 里 main 自己写了 ★**「C4 与板框第一问正交; 若上位问题答『乙』, 则整块板换框 ⇒ 45 条重新算 ⇒ C4 的清单也要重做」** ⇒ ★**本单这 45 条的表, 在「乙」情形下全部作废** ★
8. ★**Q-H · 本单这张表要不要随 Gerber 评审页一起交? ★** — ★**本单给的是「遗留清单的固件侧依据」, 不是 Gerber 评审页本身 ⇒ 挂不挂、怎么排版, 由 main 决定** ★

## §7 证据分级 + 复现命令 + 边界自证

### §7-1 ★证据分级定义 (★本单口径★)

| 等级 | 含义 | 本单里的例子 |
|---|---|---|
| ★**[实测]** ★ | ★**本机实跑得到的读数** (可复跑) ★ | DRC 45 条 · SW 扫描 L1/L2 · 网表/脚表原文 · ISS-322 出脚余量 88 端点 · ISS-322 落桶复跑 |
| ★**[推算]** ★ | ★**由 [实测] 事实 + 器件规格推导, 但推导链里有一步不是直接读数** ★ | 高速腿「不布通 ⇒ 屏/相机无图」 |
| ★**[0数据]** ★ | ★**上游问题没回来 (待原厂 / 待 MECH / 待拍板) ⇒ 本单【不】猜** ★ | 启动存储类型/容量 (P4) · `D_LED_G` 物理落位 (MECH) · `Q_PG.3` 极性 (W-4) · SoM 侧是否读板级 ID |
| ★**[官网]** ★ | ★**公开规范原文** (★本单自己网上查的, 未外发任何邮件/询价★) ★ | USB Type-C sink 须 CC1/CC2 各接一颗 5.1k Rd (两条独立端接, 不得共接) |

### §7-2 ★复现命令 (★逐条·本单实跑★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ① fresh DRC (★今天的 45 条读数★)
export TMPDIR="$PWD/tmp/iss424"
state/kicad.sh pcb drc --output logs/iss424/01_official_drc_fresh_20261129.json \
  --severity-error --severity-warning --format json HW/PCB/demo_mainboard.kicad_pcb

# ② SW 侧 L1/L2 扫描 (★阳性对照 BAT_DET + 45 条三跑读数★)
python3 tmp/iss424/run_scan.py            # ⇒ logs/iss424/05_sw_scan.json

# ③ ISS-322 落桶逻辑原样复跑 (★⇒ 不可布 22 / 可布 18 / 不可判 5★)
python3 tmp/iss424/gen_truth_page.py      # ⇒ tmp/iss424/table_rows.json

# ④ 本单新闸 (★零挂链·人工触发★)
python3 SW/tools/check_sw_unc45_fw_usage.py            # 裸跑 ⇒ 见交卷页 B3
python3 SW/tools/check_sw_unc45_fw_usage.py --selftest # ⇒ 末行 ALL TESTS PASS

# ⑤ 零挂链自证 (★本闸不在门禁链里★)
grep -c check_sw_unc45_fw_usage state/gate_check.py   # ⇒ 0
```

### §7-3 ★边界自证 (★零写板 · 零落表 · 零改既有闸 · 零挂链★)

| 边界 | 自证 |
|---|---|
| ★**零写板** ★ | ★**官方板三证 (本单收工前逐字复核, 见交卷页 B5)★** |
| ★**零落表** ★ | ★**本单只写 `state/fragments/sw.yaml` (自己分片), 没写别人分片 ★** |
| ★**零改既有闸 / 既有页正文** ★ | ★**只新建本页 + 新闸 + 交卷页; `SW/ONETRIP_ZERO_COPPER_SINGLE_END_FW_USAGE.md` 与 `SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md` 一个字节都没改 ★** |
| ★**零挂链** ★ | ★**`grep -c check_sw_unc45_fw_usage state/gate_check.py` = 0 ★** |
| ★**零外发** ★ | ★**没有发任何邮件 / 询价 / 问询 / 采购; USB-IF 那条是本单自己网上查的 ★** |
| ★**未代拍** ★ | ★**`bucket_c4` 只是建议值 + 置信度; `c4_disposition` 一个字都没填; §6 的 8 条问句全部留给 main ★** |

### §7-4 ★官方板三证 (★基线 = 本单开跑前取的, 收工前逐字复核★)

| 项 | 值 |
|---|---|
| md5 | ★`611b869e13518c3c023fb178f91a0075` ★ |
| size | ★`4940213` ★ |
| mtime | ★`2026-11-06 07:07:17.362193413` (epoch `1793920037.362193346`) ★ |

## ★机器可读表 (★新闸 `SW/tools/check_sw_unc45_fw_usage.py` 就吃这一块★)★

```json iss424-unc45-table
{
 "schema": "iss424.unc45.fw_usage.v1",
 "generated_at": "2026-11-29T23:5x+08:00",
 "owner": "sw-lead",
 "issue": "ISS-424",
 "unc_reading": {
  "source": "logs/iss424/01_official_drc_fresh_20261129.json",
  "command": "state/kicad.sh pcb drc --output logs/iss424/01_official_drc_fresh_20261129.json --severity-error --severity-warning --format json HW/PCB/demo_mainboard.kicad_pcb",
  "rc": 0,
  "n_rows": 45,
  "n_nets": 43,
  "violations": 0,
  "same_multiset_as_20261123": true
 },
 "board_baseline": {
  "md5": "611b869e13518c3c023fb178f91a0075",
  "size": 4940213,
  "mtime": 1793920037.3621933
 },
 "positive_control_net": "BAT_DET",
 "buckets_c4": [
  "可布",
  "不可布",
  "不可判"
 ],
 "fw_verdicts": [
  "用",
  "不用",
  "不可判"
 ],
 "bases": [
  "实测证据",
  "板级语义",
  "零数据"
 ],
 "rows": [
  {
   "idx": 1,
   "net": "LIGHT_3V3",
   "domain": "电源域 · 光机屏 3.3V 轨",
   "highspeed": false,
   "endpoints": "C_BULK_LIGHT_3V3.1 → CONN_LIGHT.14",
   "designators": [
    "CONN_CAM",
    "CONN_LIGHT",
    "C_BULK_LIGHT_3V3",
    "C_HF_LIGHT_3V3",
    "RAIL_LIGHT_3V3",
    "TP_LIGHT_3V3",
    "U_LDO_L33"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "CONN_LIGHT": 23,
    "C_BULK_LIGHT_3V3": 0,
    "C_HF_LIGHT_3V3": 0,
    "RAIL_LIGHT_3V3": 1,
    "TP_LIGHT_3V3": 0,
    "U_LDO_L33": 7
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/DEMO_PANEL_SPEC_TRIAGE.md",
    "SW/DEMO_PANEL_WAVESHARE_2P8_SPEC.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "屏 3.3V 轨 (CONN_LIGHT pin14/15) + 相机模组 VCC3.3V (CONN_CAM pin28/29) 无电 ⇒ 屏不亮 + 相机模组不上电 ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏 3.3V 轨 (CONN_LIGHT pin14/15) + 相机模组 VCC3.3V (CONN_CAM pin28/29) 无电 ⇒ 屏不亮 + 相机模组不上电 ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/DEMO_PANEL_WAVESHARE_2P8_SPEC.md:286",
    "SW/DEMO_PANEL_SPEC_TRIAGE.md:161",
    "HW/netlist_v1.csv:126"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.15,
   "note": ""
  },
  {
   "idx": 2,
   "net": "LIGHT_5V",
   "domain": "电源域 · 相机模组 5V 轨",
   "highspeed": false,
   "endpoints": "CONN_CAM.30 → D_ESD_LIGHT.1",
   "designators": [
    "CONN_CAM",
    "D_ESD_LIGHT",
    "RAIL_LIGHT_5V"
   ],
   "l1": {
    "v1": 0,
    "v2": 0,
    "v3": 0
   },
   "l1_zero_claim": true,
   "l2": {
    "CONN_CAM": 28,
    "D_ESD_LIGHT": 6,
    "RAIL_LIGHT_5V": 0
   },
   "ref_form": "零引用",
   "ref_files": [],
   "fw_verdict": "用",
   "bucket_c4": "不可判",
   "bucket_cause": "口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因)",
   "basis": "板级语义",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "相机模组 VCC5V (CONN_CAM pin30/31) 无 5V ⇒ 相机不出图 ⇒ 端到端测量无对象",
   "impact": "相机模组 VCC5V (CONN_CAM pin30/31) 无 5V ⇒ 相机不出图 ⇒ 端到端测量无对象",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "HW/netlist_v1.csv:160"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.162,
   "note": "★SW 侧网名级三跑全 0, 但网表 [官方] 写死这是相机模组 5V 供电 ⇒ 按 ISS-338 §1-4「网名级 0 引用 ≠ 可以悬空」⇒ 判【用】"
  },
  {
   "idx": 3,
   "net": "CSI_D0_D1_P",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "C_AC_CSI_D0_D1_P.2 → CONN_CAM.12",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D1_P"
   ],
   "l1": {
    "v1": 4,
    "v2": 4,
    "v3": 4
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "C_AC_CSI_D0_D1_P": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "相机 MIPI CSI 差分腿的【模组侧】段",
   "hs_peer": "SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点",
   "hs_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:259",
    "logs/iss322/12_hs_geometry_verdict.txt:30"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 4,
   "net": "I2C_A_SDA",
   "domain": "控制总线 · 相机 SCCB (1.8V 域)",
   "highspeed": false,
   "endpoints": "CONN_CAM.25 → J_SOM_P2.33",
   "designators": [
    "CONN_CAM",
    "J_SOM_P2",
    "NET_I2C_A_SDA",
    "R_PU_I2CA_SDA",
    "TP_I2CA_SDA"
   ],
   "l1": {
    "v1": 1,
    "v2": 1,
    "v3": 1
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "J_SOM_P2": 19,
    "NET_I2C_A_SDA": 1,
    "R_PU_I2CA_SDA": 9,
    "TP_I2CA_SDA": 6
   },
   "ref_form": "真代码路径",
   "ref_files": [
    "SW/RK3572_GPIO0_VCCIO_DOMAIN_FACTS.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "相机 SCCB 数据线断 ⇒ IMX415 (@0x1a) 寄存器写不进 ⇒ 相机不出图",
   "impact": "相机 SCCB 数据线断 ⇒ IMX415 (@0x1a) 寄存器写不进 ⇒ 相机不出图",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/RK3572_GPIO0_VCCIO_DOMAIN_FACTS.md:322",
    "HW/netlist_v1.csv:168"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.063,
   "note": ""
  },
  {
   "idx": 5,
   "net": "PWR_GOOD",
   "domain": "电源域 · 充电板 PG → 开机链",
   "highspeed": false,
   "endpoints": "R_PU_PG.2 → Q_PG.3",
   "designators": [
    "J_CHG",
    "NET_PWR_GOOD",
    "Q_PG",
    "R_PU_PG",
    "TP_PG",
    "U_CHG"
   ],
   "l1": {
    "v1": 4,
    "v2": 4,
    "v3": 4
   },
   "l1_zero_claim": false,
   "l2": {
    "J_CHG": 32,
    "NET_PWR_GOOD": 1,
    "Q_PG": 40,
    "R_PU_PG": 8,
    "TP_PG": 10,
    "U_CHG": 39
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/SW_NEEDS_TRIAGE.md",
    "SW/SW_TIMING_REVIEW.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可判",
   "bucket_cause": "口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因)",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "充电板 PG (开漏) 断 ⇒ `Q_PG` 不导通 ⇒ 整机开不了机 ⇒ 一切板测做不了",
   "impact": "充电板 PG (开漏) 断 ⇒ `Q_PG` 不导通 ⇒ 整机开不了机 ⇒ 一切板测做不了",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/SW_TIMING_REVIEW.md:213",
    "SW/SW_NEEDS_TRIAGE.md:247",
    "HW/netlist_v1.csv:59"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.524,
   "note": ""
  },
  {
   "idx": 6,
   "net": "CSI_D0_D0_N",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "TP_CSI_D0_N.1 → C_AC_CSI_D0_D0_N.2",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D0_N",
    "TP_CSI_D0_N"
   ],
   "l1": {
    "v1": 2,
    "v2": 2,
    "v3": 2
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "C_AC_CSI_D0_D0_N": 15,
    "TP_CSI_D0_N": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "相机链主段 (本表 #7 同网另一断点) 同样断 ⇒ 本行额外断的只是 `TP_CSI_D0_N` 测点 ⇒ 相机链后果不由本行单独承担",
   "impact": "相机链主段 (本表 #7 同网另一断点) 同样断 ⇒ 本行额外断的只是 `TP_CSI_D0_N` 测点 ⇒ 相机链后果不由本行单独承担",
   "hs_use": "相机 MIPI CSI D0 lane0 N 腿的【测点分支】",
   "hs_peer": "SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点",
   "hs_impact": "相机链主段 (本表 #7 同网另一断点) 同样断 ⇒ 本行额外断的只是 `TP_CSI_D0_N` 测点 ⇒ 相机链后果不由本行单独承担",
   "evidence_lines": [
    "HW/netlist_v1.csv:257",
    "logs/iss322/12_hs_geometry_verdict.txt:32"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 7,
   "net": "CSI_D0_D0_N",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "C_AC_CSI_D0_D0_N.2 → CONN_CAM.14",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D0_N",
    "TP_CSI_D0_N"
   ],
   "l1": {
    "v1": 2,
    "v2": 2,
    "v3": 2
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "C_AC_CSI_D0_D0_N": 15,
    "TP_CSI_D0_N": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "相机 MIPI CSI 差分腿的【模组侧】段",
   "hs_peer": "SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点",
   "hs_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:257",
    "logs/iss322/12_hs_geometry_verdict.txt:32"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 8,
   "net": "ID_DETECT_1",
   "domain": "板级识别 · ID 跳线位 1",
   "highspeed": false,
   "endpoints": "J_SOM_P1.36 → 走线/过孔端",
   "designators": [
    "J_SOM_P1",
    "NET_ID_DETECT_1",
    "R_ID_JMP1",
    "R_PU_ID1"
   ],
   "l1": {
    "v1": 0,
    "v2": 0,
    "v3": 0
   },
   "l1_zero_claim": true,
   "l2": {
    "J_SOM_P1": 51,
    "NET_ID_DETECT_1": 0,
    "R_ID_JMP1": 0,
    "R_PU_ID1": 0
   },
   "ref_form": "零引用",
   "ref_files": [],
   "fw_verdict": "不可判",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[0数据]",
   "fw_impact": "板版本 ID 位 1 读不出 ⇒ 板型识别失效; 同 ID_DETECT_0, 0 数据",
   "impact": "板版本 ID 位 1 读不出 ⇒ 板型识别失效; 同 ID_DETECT_0, 0 数据",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "HW/netlist_v1.csv:197"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 9,
   "net": "SPI_SCLK_BOOT",
   "domain": "启动存储 · SPI-NOR 扩展位",
   "highspeed": false,
   "endpoints": "R_SER_SPI_SCLK.2 → J_BOOT1.1",
   "designators": [
    "J_BOOT1",
    "R_SER_SPI_SCLK"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "J_BOOT1": 25,
    "R_SER_SPI_SCLK": 13
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md",
    "SW/STORAGE_CAPACITY_MATRIX.md"
   ],
   "fw_verdict": "不可判",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[0数据]",
   "fw_impact": "若 SoM 侧改用 SPI-NOR 启动 ⇒ 该腿断 = 砖; 但 `J_BOOT1` 整件 DNP 且启动存储类型/容量 = P4 待原厂 ⇒ 0 数据 ⇒ 判不了",
   "impact": "若 SoM 侧改用 SPI-NOR 启动 ⇒ 该腿断 = 砖; 但 `J_BOOT1` 整件 DNP 且启动存储类型/容量 = P4 待原厂 ⇒ 0 数据 ⇒ 判不了",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/STORAGE_CAPACITY_MATRIX.md:91",
    "HW/netlist_v1.csv:202"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.161,
   "note": ""
  },
  {
   "idx": 10,
   "net": "SPI_MOSI_BOOT",
   "domain": "启动存储 · SPI-NOR 扩展位",
   "highspeed": false,
   "endpoints": "R_SER_SPI_MOSI.2 → J_BOOT1.3",
   "designators": [
    "J_BOOT1",
    "R_SER_SPI_MOSI"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "J_BOOT1": 25,
    "R_SER_SPI_MOSI": 13
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md",
    "SW/STORAGE_CAPACITY_MATRIX.md"
   ],
   "fw_verdict": "不可判",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[0数据]",
   "fw_impact": "同 SPI_SCLK_BOOT (0 数据)",
   "impact": "同 SPI_SCLK_BOOT (0 数据)",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/STORAGE_CAPACITY_MATRIX.md:91",
    "HW/netlist_v1.csv:206"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.063,
   "note": ""
  },
  {
   "idx": 11,
   "net": "SPI_MISO_BOOT",
   "domain": "启动存储 · SPI-NOR 扩展位",
   "highspeed": false,
   "endpoints": "R_SER_SPI_MISO.2 → J_BOOT1.4",
   "designators": [
    "J_BOOT1",
    "R_SER_SPI_MISO"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "J_BOOT1": 25,
    "R_SER_SPI_MISO": 13
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md",
    "SW/STORAGE_CAPACITY_MATRIX.md"
   ],
   "fw_verdict": "不可判",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[0数据]",
   "fw_impact": "同 SPI_SCLK_BOOT (0 数据)",
   "impact": "同 SPI_SCLK_BOOT (0 数据)",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/STORAGE_CAPACITY_MATRIX.md:91",
    "HW/netlist_v1.csv:208"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.063,
   "note": ""
  },
  {
   "idx": 12,
   "net": "ID_DETECT_0",
   "domain": "板级识别 · ID 跳线位 0",
   "highspeed": false,
   "endpoints": "走线/过孔端 → J_SOM_P1.32",
   "designators": [
    "J_SOM_P1",
    "NET_ID_DETECT_0",
    "R_ID_JMP0",
    "R_PU_ID0",
    "TP_ID"
   ],
   "l1": {
    "v1": 0,
    "v2": 0,
    "v3": 0
   },
   "l1_zero_claim": true,
   "l2": {
    "J_SOM_P1": 51,
    "NET_ID_DETECT_0": 0,
    "R_ID_JMP0": 0,
    "R_PU_ID0": 0,
    "TP_ID": 6
   },
   "ref_form": "零引用",
   "ref_files": [],
   "fw_verdict": "不可判",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[0数据]",
   "fw_impact": "板版本 ID 位 0 读不出 ⇒ 板型识别失效; SW 侧无任何读它的判据 ⇒ 无已写死的 SW 功能损失, 但 SoM 侧固件是否读它 = 0 数据",
   "impact": "板版本 ID 位 0 读不出 ⇒ 板型识别失效; SW 侧无任何读它的判据 ⇒ 无已写死的 SW 功能损失, 但 SoM 侧固件是否读它 = 0 数据",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "HW/netlist_v1.csv:193"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 13,
   "net": "CSI_D0_D3_N",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "C_AC_CSI_D0_D3_N.2 → CONN_CAM.2",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D3_N"
   ],
   "l1": {
    "v1": 2,
    "v2": 2,
    "v3": 2
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "C_AC_CSI_D0_D3_N": 14
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "相机 MIPI CSI 差分腿的【模组侧】段",
   "hs_peer": "SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点",
   "hs_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:269",
    "logs/iss322/12_hs_geometry_verdict.txt:38"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.063,
   "note": ""
  },
  {
   "idx": 14,
   "net": "CSI_D0_D2_N",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "C_AC_CSI_D0_D2_N.2 → CONN_CAM.5",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D2_N"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "C_AC_CSI_D0_D2_N": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "相机 MIPI CSI 差分腿的【模组侧】段",
   "hs_peer": "SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点",
   "hs_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:265",
    "logs/iss322/12_hs_geometry_verdict.txt:40"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.063,
   "note": ""
  },
  {
   "idx": 15,
   "net": "CSI_D0_D2_P",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "C_AC_CSI_D0_D2_P.2 → CONN_CAM.6",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D2_P"
   ],
   "l1": {
    "v1": 4,
    "v2": 4,
    "v3": 4
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "C_AC_CSI_D0_D2_P": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "相机 MIPI CSI 差分腿的【模组侧】段",
   "hs_peer": "SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点",
   "hs_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:263",
    "logs/iss322/12_hs_geometry_verdict.txt:42"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.063,
   "note": ""
  },
  {
   "idx": 16,
   "net": "CSI_D0_D1_N",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "C_AC_CSI_D0_D1_N.2 → CONN_CAM.11",
   "designators": [
    "CONN_CAM",
    "C_AC_CSI_D0_D1_N"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "C_AC_CSI_D0_D1_N": 14
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "相机 MIPI CSI 差分腿的【模组侧】段",
   "hs_peer": "SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点",
   "hs_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:261",
    "logs/iss322/12_hs_geometry_verdict.txt:44"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 17,
   "net": "I2C_A_SCL",
   "domain": "控制总线 · 相机 SCCB (1.8V 域)",
   "highspeed": false,
   "endpoints": "J_SOM_P2.31 → CONN_CAM.24",
   "designators": [
    "CONN_CAM",
    "J_SOM_P2",
    "NET_I2C_A_SCL",
    "R_PU_I2CA_SCL",
    "TP_I2CA_SCL"
   ],
   "l1": {
    "v1": 1,
    "v2": 1,
    "v3": 1
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "J_SOM_P2": 19,
    "NET_I2C_A_SCL": 1,
    "R_PU_I2CA_SCL": 15,
    "TP_I2CA_SCL": 6
   },
   "ref_form": "真代码路径",
   "ref_files": [
    "SW/RK3572_GPIO0_VCCIO_DOMAIN_FACTS.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "相机 SCCB 时钟线断 ⇒ 同 I2C_A_SDA ⇒ 相机不出图",
   "impact": "相机 SCCB 时钟线断 ⇒ 同 I2C_A_SDA ⇒ 相机不出图",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/RK3572_GPIO0_VCCIO_DOMAIN_FACTS.md:321",
    "HW/netlist_v1.csv:167"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.063,
   "note": ""
  },
  {
   "idx": 18,
   "net": "CAM_RESET_N",
   "domain": "相机链 · 模组 RESET (低有效)",
   "highspeed": false,
   "endpoints": "J_SOM_P1.54 → CONN_CAM.27",
   "designators": [
    "CONN_CAM",
    "J_SOM_P1"
   ],
   "l1": {
    "v1": 1,
    "v2": 1,
    "v3": 1
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_CAM": 28,
    "J_SOM_P1": 51
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "板级语义",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "相机模组 RESET 断 ⇒ 相机不出图 ⇒ 整条 MIPI-CSI 链死 ⇒ 端到端测量无对象",
   "impact": "相机模组 RESET 断 ⇒ 相机不出图 ⇒ 整条 MIPI-CSI 链死 ⇒ 端到端测量无对象",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md:93",
    "HW/netlist_v1.csv:285"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": "★网表 [官方] `HW/netlist_v1.csv` 原文「主板必须能拉它」⇒ 不是调试脚, 是产品主链"
  },
  {
   "idx": 19,
   "net": "I2C_B_SCL",
   "domain": "控制总线 · 屏控制 I2C (3.3V 域)",
   "highspeed": false,
   "endpoints": "CONN_LIGHT.11 → U_TEMP.1",
   "designators": [
    "CONN_LIGHT",
    "J_SOM_P2",
    "NET_I2C_B_SCL",
    "R_PU_I2CB_SCL",
    "TP_I2CB_SCL",
    "U_TEMP"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_LIGHT": 23,
    "J_SOM_P2": 19,
    "NET_I2C_B_SCL": 0,
    "R_PU_I2CB_SCL": 10,
    "TP_I2CB_SCL": 6,
    "U_TEMP": 18
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/SW_TIMING_REVIEW.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "屏控制 I2C 时钟断 ⇒ 屏点不亮 + 无法调光 + TMP117 读不到温度 (网表 [官方] 原文「必须接, 否则屏点不亮且无法调光」)",
   "impact": "屏控制 I2C 时钟断 ⇒ 屏点不亮 + 无法调光 + TMP117 读不到温度 (网表 [官方] 原文「必须接, 否则屏点不亮且无法调光」)",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/SW_TIMING_REVIEW.md:40",
    "SW/SW_TIMING_REVIEW.md:234",
    "HW/netlist_v1.csv:173"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.0,
   "note": ""
  },
  {
   "idx": 20,
   "net": "I2C_B_SCL",
   "domain": "控制总线 · 屏控制 I2C (3.3V 域)",
   "highspeed": false,
   "endpoints": "J_SOM_P2.11 → CONN_LIGHT.11",
   "designators": [
    "CONN_LIGHT",
    "J_SOM_P2",
    "NET_I2C_B_SCL",
    "R_PU_I2CB_SCL",
    "TP_I2CB_SCL",
    "U_TEMP"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_LIGHT": 23,
    "J_SOM_P2": 19,
    "NET_I2C_B_SCL": 0,
    "R_PU_I2CB_SCL": 10,
    "TP_I2CB_SCL": 6,
    "U_TEMP": 18
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/SW_TIMING_REVIEW.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "屏控制 I2C 时钟断 ⇒ 屏点不亮 + 无法调光 + TMP117 读不到温度 (网表 [官方] 原文「必须接, 否则屏点不亮且无法调光」)",
   "impact": "屏控制 I2C 时钟断 ⇒ 屏点不亮 + 无法调光 + TMP117 读不到温度 (网表 [官方] 原文「必须接, 否则屏点不亮且无法调光」)",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/SW_TIMING_REVIEW.md:40",
    "SW/SW_TIMING_REVIEW.md:234",
    "HW/netlist_v1.csv:231"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.0,
   "note": ""
  },
  {
   "idx": 21,
   "net": "I2C_B_SDA",
   "domain": "控制总线 · 屏控制 I2C (3.3V 域)",
   "highspeed": false,
   "endpoints": "CONN_LIGHT.12 → 走线/过孔端",
   "designators": [
    "CONN_LIGHT",
    "J_SOM_P2",
    "NET_I2C_B_SDA",
    "R_PU_I2CB_SDA",
    "TP_I2CB_SDA",
    "U_TEMP"
   ],
   "l1": {
    "v1": 1,
    "v2": 1,
    "v3": 1
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_LIGHT": 23,
    "J_SOM_P2": 19,
    "NET_I2C_B_SDA": 0,
    "R_PU_I2CB_SDA": 7,
    "TP_I2CB_SDA": 6,
    "U_TEMP": 18
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/SW_TIMING_REVIEW.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "同 I2C_B_SCL (屏不亮 + 无法调光)",
   "impact": "同 I2C_B_SCL (屏不亮 + 无法调光)",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/SW_TIMING_REVIEW.md:234",
    "HW/netlist_v1.csv:232"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 22,
   "net": "DSI_D0_D1_P_SRC",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "J_SOM_P3.65 → R_SEL_D1_P.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D1_P_SRC",
    "R_SEL_D1_P"
   ],
   "l1": {
    "v1": 4,
    "v2": 4,
    "v3": 4
   },
   "l1_zero_claim": false,
   "l2": {
    "J_SOM_P3": 31,
    "NET_DSI_D0_D1_P_SRC": 0,
    "R_SEL_D1_P": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【SoM 侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:219",
    "logs/iss322/12_hs_geometry_verdict.txt:46"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 23,
   "net": "DSI_D0_D1_P",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "走线/过孔端 → CONN_LIGHT.3",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_D1_P",
    "TP_DSI_D1_P"
   ],
   "l1": {
    "v1": 1,
    "v2": 1,
    "v3": 1
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_LIGHT": 23,
    "R_SEL_D1_P": 12,
    "TP_DSI_D1_P": 6
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【光机侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:220",
    "logs/iss322/12_hs_geometry_verdict.txt:48"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 24,
   "net": "DSI_D0_D0_P_SRC",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "J_SOM_P3.59 → R_SEL_D0_P.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D0_P_SRC",
    "R_SEL_D0_P"
   ],
   "l1": {
    "v1": 4,
    "v2": 4,
    "v3": 4
   },
   "l1_zero_claim": false,
   "l2": {
    "J_SOM_P3": 31,
    "NET_DSI_D0_D0_P_SRC": 0,
    "R_SEL_D0_P": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【SoM 侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:215",
    "logs/iss322/12_hs_geometry_verdict.txt:51"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 25,
   "net": "DSI_D0_D0_P",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "CONN_LIGHT.9 → 走线/过孔端",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_D0_P",
    "TP_DSI_D0_P"
   ],
   "l1": {
    "v1": 2,
    "v2": 2,
    "v3": 2
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_LIGHT": 23,
    "R_SEL_D0_P": 12,
    "TP_DSI_D0_P": 6
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【光机侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:216",
    "logs/iss322/12_hs_geometry_verdict.txt:53"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 26,
   "net": "FSIN_OUT",
   "domain": "时序测量 · 帧同步引出",
   "highspeed": false,
   "endpoints": "R_SER_FSIN.1 → TP_FSIN.1",
   "designators": [
    "R_SER_FSIN",
    "TP_FSIN"
   ],
   "l1": {
    "v1": 7,
    "v2": 7,
    "v3": 7
   },
   "l1_zero_claim": false,
   "l2": {
    "R_SER_FSIN": 12,
    "TP_FSIN": 12
   },
   "ref_form": "注释",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md",
    "SW/tools/check_sw_zero_copper_grade_consistency.py"
   ],
   "fw_verdict": "不用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "实测证据",
   "confidence": "中",
   "evidence_grade": "[实测]",
   "fw_impact": "帧同步/曝光起始信号引不出 ⇒ 示波器法 (IT-P4-03/IT-P4-05) 不可用 ⇒ 端到端与光机延迟精度降级 ±4.2ms ⇒ ★精度降级, 不是功能全灭",
   "impact": "帧同步/曝光起始信号引不出 ⇒ 示波器法 (IT-P4-03/IT-P4-05) 不可用 ⇒ 端到端与光机延迟精度降级 ±4.2ms ⇒ ★精度降级, 不是功能全灭",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/tools/check_sw_zero_copper_grade_consistency.py:36",
    "HW/netlist_v1.csv:356"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.275,
   "note": "★ISS-344 (2026-11-22 20:5x 终裁) 已把 `FSIN_OUT` 判「可悬空·条件式」⇒ 本单不重开; ★C4 桶 = 可布 (ISS-322 落桶=算法可解) ⇒ 但「标 NC」是板那一趟的动作·现在只定口径不动手"
  },
  {
   "idx": 27,
   "net": "BAT_DET",
   "domain": "模拟量 · 电池 ADC (SARADC_VIN5 1.8V 域)",
   "highspeed": false,
   "endpoints": "J_SOM_P1.38 → C_DET_BAT.1",
   "designators": [
    "C_DET_BAT",
    "GND",
    "J_SOM_P1",
    "NET_BAT_DET",
    "R_BAT_DET_1",
    "R_BAT_DET_2"
   ],
   "l1": {
    "v1": 136,
    "v2": 136,
    "v3": 136
   },
   "l1_zero_claim": false,
   "l2": {
    "C_DET_BAT": 64,
    "GND": 134,
    "J_SOM_P1": 51,
    "NET_BAT_DET": 4,
    "R_BAT_DET_1": 45,
    "R_BAT_DET_2": 37
   },
   "ref_form": "真代码路径",
   "ref_files": [
    "SW/ADC_CALIBER_TABLE.md",
    "SW/BOARD_ONEPASS_LEGB_SW_IMPACT.md",
    "SW/EVT_CHARGE_CURRENT_CRITERION_CALIBER.md",
    "SW/SHUTDOWN_SEMANTICS_SPEC.md",
    "SW/SW_NEEDS_TRIAGE.md",
    "SW/SW_TIMING_REVIEW.md",
    "SW/patches/ISS-285_sw_judgment_alignment/apply_iss285_sw_judgment_alignment.py",
    "SW/patches/ISS-285_sw_judgment_alignment/sbx_iss285_reverse_cases.py",
    "SW/patches/ISS-288_timing_check_land/verify_iss288_land.py",
    "SW/tools/check_timing_review_adc_sync.py",
    "SW/tools/timing_check.py"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可判",
   "bucket_cause": "口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因)",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "ADC 判决对象断 ⇒ 电量读数无硬件支撑 ⇒ `SW_REQUIREMENTS` M7-R6「软件侧确认电量读取正常」判据失效",
   "impact": "ADC 判决对象断 ⇒ 电量读数无硬件支撑 ⇒ `SW_REQUIREMENTS` M7-R6「软件侧确认电量读取正常」判据失效",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/tools/timing_check.py:1301",
    "SW/tools/check_timing_review_adc_sync.py:62",
    "HW/netlist_v1.csv:184"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 28,
   "net": "LED_G",
   "domain": "指示灯 · 绿灯驱动网 (SoC → R_LED_G)",
   "highspeed": false,
   "endpoints": "J_SOM_P4.19 → 走线/过孔端",
   "designators": [
    "J_SOM_P4",
    "NET_LED_G",
    "R_LED_G",
    "TP_LED_G"
   ],
   "l1": {
    "v1": 0,
    "v2": 0,
    "v3": 0
   },
   "l1_zero_claim": true,
   "l2": {
    "J_SOM_P4": 13,
    "NET_LED_G": 0,
    "R_LED_G": 12,
    "TP_LED_G": 10
   },
   "ref_form": "零引用",
   "ref_files": [],
   "fw_verdict": "不可判",
   "bucket_c4": "不可判",
   "bucket_cause": "口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因)",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[0数据]",
   "fw_impact": "绿灯不亮; SW 侧网名级三跑全 0 且无任何绿灯功能判据 ⇒ 但 `D_LED_G` 物理落位未拍 (MECH) ⇒ 绿灯链端点都未定 ⇒ 0 数据",
   "impact": "绿灯不亮; SW 侧网名级三跑全 0 且无任何绿灯功能判据 ⇒ 但 `D_LED_G` 物理落位未拍 (MECH) ⇒ 绿灯链端点都未定 ⇒ 0 数据",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "HW/netlist_v1.csv:303"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": "★ISS-322 口径未定清单同源 (`D_LED_G` 位置未定 ⇒ `LED_G` 连带)"
  },
  {
   "idx": 29,
   "net": "KEY_CAM",
   "domain": "按键 · CAM 键 (焊盘留, 不装)",
   "highspeed": false,
   "endpoints": "SW_KEY_CAM.1 → J_SOM_P4.3",
   "designators": [
    "C_KEY_CAM",
    "GND",
    "J_SOM_P4",
    "NET_KEY_CAM",
    "R_KEY_CAM",
    "SW_KEY_CAM"
   ],
   "l1": {
    "v1": 5,
    "v2": 5,
    "v3": 5
   },
   "l1_zero_claim": false,
   "l2": {
    "C_KEY_CAM": 12,
    "GND": 134,
    "J_SOM_P4": 13,
    "NET_KEY_CAM": 0,
    "R_KEY_CAM": 12,
    "SW_KEY_CAM": 25
   },
   "ref_form": "真代码路径",
   "ref_files": [
    "SW/BOARD_ONEPASS_DEBUG_HEADER_FW_IMPACT.md",
    "SW/tools/check_debug_header_fw_impact.py"
   ],
   "fw_verdict": "不可判",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "零数据",
   "confidence": "低",
   "evidence_grade": "[0数据]",
   "fw_impact": "若产品不做 CAM 键 ⇒ 无损失; `SW_KEY_CAM`/`C_KEY_CAM`/`R_KEY_CAM` 整件 DNP ⇒ 产品是否要这个键 = 未拍板 ⇒ 0 数据",
   "impact": "若产品不做 CAM 键 ⇒ 无损失; `SW_KEY_CAM`/`C_KEY_CAM`/`R_KEY_CAM` 整件 DNP ⇒ 产品是否要这个键 = 未拍板 ⇒ 0 数据",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/tools/check_debug_header_fw_impact.py:49",
    "HW/netlist_v1.csv:324"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": "★SW 侧闸 `check_debug_header_fw_impact.py` 把 `KEY_CAM` 写进必检网表 (真代码路径), 但那是【闸的必检表】不是【产品功能需求】"
  },
  {
   "idx": 30,
   "net": "CSI_D0_D3_N_SRC",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "C_AC_CSI_D0_D3_N.1 → J_SOM_P4.89",
   "designators": [
    "C_AC_CSI_D0_D3_N",
    "J_SOM_P4",
    "NET_CSI_D0_D3_N_SRC"
   ],
   "l1": {
    "v1": 2,
    "v2": 2,
    "v3": 2
   },
   "l1_zero_claim": false,
   "l2": {
    "C_AC_CSI_D0_D3_N": 14,
    "J_SOM_P4": 13,
    "NET_CSI_D0_D3_N_SRC": 0
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "相机 MIPI CSI 差分腿的【SoM 侧】段",
   "hs_peer": "SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点",
   "hs_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:268",
    "logs/iss322/12_hs_geometry_verdict.txt:56"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 31,
   "net": "DSI_D0_D1_N",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "走线/过孔端 → CONN_LIGHT.2",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_D1_N",
    "TP_DSI_D1_N"
   ],
   "l1": {
    "v1": 1,
    "v2": 1,
    "v3": 1
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_LIGHT": 23,
    "R_SEL_D1_N": 12,
    "TP_DSI_D1_N": 6
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【光机侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:222",
    "logs/iss322/12_hs_geometry_verdict.txt:59"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 32,
   "net": "DSI_D0_CK_N",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "CONN_LIGHT.5 → 走线/过孔端",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_CK_N",
    "TP_DSI_CK_N"
   ],
   "l1": {
    "v1": 1,
    "v2": 1,
    "v3": 1
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_LIGHT": 23,
    "R_SEL_CK_N": 6,
    "TP_DSI_CK_N": 6
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【光机侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:214",
    "logs/iss322/12_hs_geometry_verdict.txt:62"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 33,
   "net": "DSI_D0_CK_P",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "走线/过孔端 → CONN_LIGHT.6",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_CK_P",
    "TP_DSI_CK_P"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_LIGHT": 23,
    "R_SEL_CK_P": 8,
    "TP_DSI_CK_P": 6
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md",
    "SW/tools/check_rk3572_target_caliber.py"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【光机侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:212",
    "logs/iss322/12_hs_geometry_verdict.txt:65"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 34,
   "net": "DSI_D0_D0_N",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "TP_DSI_D0_N.1 → CONN_LIGHT.8",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_D0_N",
    "TP_DSI_D0_N"
   ],
   "l1": {
    "v1": 1,
    "v2": 1,
    "v3": 1
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_LIGHT": 23,
    "R_SEL_D0_N": 12,
    "TP_DSI_D0_N": 6
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【光机侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:218",
    "logs/iss322/12_hs_geometry_verdict.txt:69"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 35,
   "net": "DSI_D0_D2_N",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "走线/过孔端 → CONN_LIGHT.16",
   "designators": [
    "CONN_LIGHT",
    "R_SEL_D2_N",
    "TP_DSI_D2_N"
   ],
   "l1": {
    "v1": 1,
    "v2": 1,
    "v3": 1
   },
   "l1_zero_claim": false,
   "l2": {
    "CONN_LIGHT": 23,
    "R_SEL_D2_N": 12,
    "TP_DSI_D2_N": 6
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【光机侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:226",
    "logs/iss322/12_hs_geometry_verdict.txt:72"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": ""
  },
  {
   "idx": 36,
   "net": "JTAG_TDI",
   "domain": "调试口 · JTAG 四线之 TDI",
   "highspeed": false,
   "endpoints": "R_JTAG_TDI.2 → J_DEBUG.3",
   "designators": [
    "J_DEBUG",
    "R_JTAG_TDI"
   ],
   "l1": {
    "v1": 62,
    "v2": 62,
    "v3": 62
   },
   "l1_zero_claim": false,
   "l2": {
    "J_DEBUG": 99,
    "R_JTAG_TDI": 17
   },
   "ref_form": "真代码路径",
   "ref_files": [
    "SW/BOARD_ONEPASS_DEBUG_HEADER_FW_IMPACT.md",
    "SW/BOARD_ONEPASS_DEBUG_PIN_ORDER_CONTRACT.md",
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md",
    "SW/tools/check_debug_header_fw_impact.py",
    "SW/tools/check_debug_pin_order_contract.py"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "JTAG 调试口断 ⇒ 救砖 S3 链断 (`SW/FLASH_AND_VERSION.md`) ⇒ 失败后只能拆机/换板",
   "impact": "JTAG 调试口断 ⇒ 救砖 S3 链断 (`SW/FLASH_AND_VERSION.md`) ⇒ 失败后只能拆机/换板",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/tools/check_debug_header_fw_impact.py:46",
    "SW/tools/check_debug_pin_order_contract.py:552",
    "HW/netlist_v1.csv:393"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.063,
   "note": "★ISS-344 终裁: 必需 · 板侧不许标 NC; ★ISS-338 §1-4 边界: 调试口由调试器驱动, 不由应用固件引用 ⇒ SW 零引用对它不构成可悬空证据"
  },
  {
   "idx": 37,
   "net": "LED_G_D",
   "domain": "指示灯 · 绿灯串联段 (R_LED_G → D_LED_G)",
   "highspeed": false,
   "endpoints": "R_LED_G.2 → D_LED_G.1",
   "designators": [
    "D_LED_G",
    "R_LED_G"
   ],
   "l1": {
    "v1": 2,
    "v2": 2,
    "v3": 2
   },
   "l1_zero_claim": false,
   "l2": {
    "D_LED_G": 22,
    "R_LED_G": 12
   },
   "ref_form": "真代码路径",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可判",
   "bucket_cause": "口径未定 (ISS-322 作业包 §3-S8 已登记 5 条死因)",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "绿灯串联段断 ⇒ 绿灯不亮; 同族 `LED_B_D`/`LED_R_D` 都有铜 ⇒ 这是「该布没布」不是「不必布」",
   "impact": "绿灯串联段断 ⇒ 绿灯不亮; 同族 `LED_B_D`/`LED_R_D` 都有铜 ⇒ 这是「该布没布」不是「不必布」",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/tools/check_sw_ref_reachability.py:178",
    "SW/tools/check_onepass_sw_sync.py:181",
    "HW/netlist_v1.csv:304"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.525,
   "note": "★位号 `D_LED_G` 在 3 个 SW 闸脚本里被硬编码 (真代码路径), 不是注释也不是文档提及"
  },
  {
   "idx": 38,
   "net": "DSI_D0_D2_N_SRC",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "J_SOM_P3.75 → R_SEL_D2_N.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D2_N_SRC",
    "R_SEL_D2_N"
   ],
   "l1": {
    "v1": 2,
    "v2": 2,
    "v3": 2
   },
   "l1_zero_claim": false,
   "l2": {
    "J_SOM_P3": 31,
    "NET_DSI_D0_D2_N_SRC": 0,
    "R_SEL_D2_N": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【SoM 侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:225",
    "logs/iss322/12_hs_geometry_verdict.txt:75"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 39,
   "net": "DSI_D0_D1_N_SRC",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "J_SOM_P3.63 → R_SEL_D1_N.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D1_N_SRC",
    "R_SEL_D1_N"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "J_SOM_P3": 31,
    "NET_DSI_D0_D1_N_SRC": 0,
    "R_SEL_D1_N": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【SoM 侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:221",
    "logs/iss322/12_hs_geometry_verdict.txt:78"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 40,
   "net": "DSI_D0_D0_N_SRC",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "J_SOM_P3.57 → R_SEL_D0_N.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D0_N_SRC",
    "R_SEL_D0_N"
   ],
   "l1": {
    "v1": 3,
    "v2": 3,
    "v3": 3
   },
   "l1_zero_claim": false,
   "l2": {
    "J_SOM_P3": 31,
    "NET_DSI_D0_D0_N_SRC": 0,
    "R_SEL_D0_N": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【SoM 侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:217",
    "logs/iss322/12_hs_geometry_verdict.txt:80"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 41,
   "net": "USB_CC2",
   "domain": "合规 · USB Type-C CC2 Rd (5.1k)",
   "highspeed": false,
   "endpoints": "R_CC2_D.1 → J_USB_C.B5",
   "designators": [
    "J_TYPE_C",
    "J_USB_C",
    "NET_USB_CC2",
    "R_CC2",
    "R_CC2_D",
    "USB_CC2"
   ],
   "l1": {
    "v1": 7,
    "v2": 7,
    "v3": 7
   },
   "l1_zero_claim": false,
   "l2": {
    "J_TYPE_C": 23,
    "J_USB_C": 81,
    "NET_USB_CC2": 0,
    "R_CC2": 9,
    "R_CC2_D": 16,
    "USB_CC2": 7
   },
   "ref_form": "真代码路径",
   "ref_files": [
    "SW/BOARD_ONEPASS_DEBUG_HEADER_FW_IMPACT.md",
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md",
    "SW/tools/check_debug_header_fw_impact.py"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]+[官网]",
   "fw_impact": "CC2 Rd 断 ⇒ sink 侧不再是「CC1+CC2 双路独立 Rd」⇒ 违反 Type-C 规范 ⇒ 合规风险 + 部分充电器不供电",
   "impact": "CC2 Rd 断 ⇒ sink 侧不再是「CC1+CC2 双路独立 Rd」⇒ 违反 Type-C 规范 ⇒ 合规风险 + 部分充电器不供电",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/tools/check_debug_header_fw_impact.py:50",
    "HW/netlist_v1.csv:429"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.05,
   "note": "★[官网] USB Type-C sink 须在 CC1/CC2 各接一颗 5.1k Rd (两条独立端接, 不得共接) ⇒ ISS-344 终裁「必需」成立"
  },
  {
   "idx": 42,
   "net": "CSI_D0_D0_N_SRC",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "J_SOM_P4.65 → C_AC_CSI_D0_D0_N.1",
   "designators": [
    "C_AC_CSI_D0_D0_N",
    "J_SOM_P4",
    "NET_CSI_D0_D0_N_SRC"
   ],
   "l1": {
    "v1": 2,
    "v2": 2,
    "v3": 2
   },
   "l1_zero_claim": false,
   "l2": {
    "C_AC_CSI_D0_D0_N": 15,
    "J_SOM_P4": 13,
    "NET_CSI_D0_D0_N_SRC": 0
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "相机 MIPI CSI 差分腿的【SoM 侧】段",
   "hs_peer": "SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点",
   "hs_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:256",
    "logs/iss322/12_hs_geometry_verdict.txt:82"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 43,
   "net": "CSI_D0_D1_N_SRC",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "J_SOM_P4.71 → C_AC_CSI_D0_D1_N.1",
   "designators": [
    "C_AC_CSI_D0_D1_N",
    "J_SOM_P4",
    "NET_CSI_D0_D1_N_SRC"
   ],
   "l1": {
    "v1": 2,
    "v2": 2,
    "v3": 2
   },
   "l1_zero_claim": false,
   "l2": {
    "C_AC_CSI_D0_D1_N": 14,
    "J_SOM_P4": 13,
    "NET_CSI_D0_D1_N_SRC": 0
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "不可布",
   "bucket_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "相机 MIPI CSI 差分腿的【SoM 侧】段",
   "hs_peer": "SoM `J_SOM_P4` (球位) / `C_AC_CSI_*` AC 耦合电容位 / 相机 `CONN_CAM` (31p FPC) + `TP_CSI_*` 测点",
   "hs_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:260",
    "logs/iss322/12_hs_geometry_verdict.txt:84"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  },
  {
   "idx": 44,
   "net": "UART_RX",
   "domain": "调试口 · UART 板→主机方向",
   "highspeed": false,
   "endpoints": "J_UART.2 → J_SOM_P2.9",
   "designators": [
    "J_SOM_P2",
    "J_UART",
    "NET_UART_RX"
   ],
   "l1": {
    "v1": 29,
    "v2": 29,
    "v3": 29
   },
   "l1_zero_claim": false,
   "l2": {
    "J_SOM_P2": 19,
    "J_UART": 85,
    "NET_UART_RX": 0
   },
   "ref_form": "真代码路径",
   "ref_files": [
    "SW/BOARD_ONEPASS_DEBUG_HEADER_FW_IMPACT.md",
    "SW/BOARD_ONEPASS_DEBUG_PIN_ORDER_CONTRACT.md",
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md",
    "SW/tools/check_debug_header_fw_impact.py",
    "SW/tools/check_sw_false_connectivity_gate.py"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "实测证据",
   "confidence": "高",
   "evidence_grade": "[实测]",
   "fw_impact": "板→主机日志抓取断 ⇒ `SW/tools/s2_board_run.sh` 取不到板端日志 ⇒ 板测无观测手段",
   "impact": "板→主机日志抓取断 ⇒ `SW/tools/s2_board_run.sh` 取不到板端日志 ⇒ 板测无观测手段",
   "hs_use": "",
   "hs_peer": "",
   "hs_impact": "",
   "evidence_lines": [
    "SW/tools/check_debug_header_fw_impact.py:48",
    "SW/tools/check_sw_false_connectivity_gate.py:46",
    "HW/netlist_v1.csv:398"
   ],
   "evidence_files": [],
   "escape_margin_mm": 0.0,
   "note": "★ISS-344 终裁: 必需 · 板侧不许标 NC"
  },
  {
   "idx": 45,
   "net": "DSI_D0_D3_N_SRC",
   "domain": "高速差分腿 · 显示/相机",
   "highspeed": true,
   "endpoints": "J_SOM_P3.81 → R_SEL_D3_N.1",
   "designators": [
    "J_SOM_P3",
    "NET_DSI_D0_D3_N_SRC",
    "R_SEL_D3_N"
   ],
   "l1": {
    "v1": 2,
    "v2": 2,
    "v3": 2
   },
   "l1_zero_claim": false,
   "l2": {
    "J_SOM_P3": 31,
    "NET_DSI_D0_D3_N_SRC": 0,
    "R_SEL_D3_N": 12
   },
   "ref_form": "文档提及",
   "ref_files": [
    "SW/BOARD_ONEPASS_ZERO_FALSE_CONNECTIVITY.md"
   ],
   "fw_verdict": "用",
   "bucket_c4": "可布",
   "bucket_cause": "算法可解 — 端点可出 + 走廊中段被堵",
   "basis": "板级语义",
   "confidence": "中",
   "evidence_grade": "[实测]+[推算]",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "hs_use": "显示 DSI 差分腿的【SoM 侧】段",
   "hs_peer": "SoM `J_SOM_P3` (球位) / `R_SEL_*` 直通位 / 光机 `CONN_LIGHT` (22p FPC) + `TP_DSI_*` 测点",
   "hs_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "evidence_lines": [
    "HW/netlist_v1.csv:229",
    "logs/iss322/12_hs_geometry_verdict.txt:86"
   ],
   "evidence_files": [],
   "escape_margin_mm": -0.0,
   "note": ""
  }
 ]
}
```


---

## ★★【★追加块 · 2026-11-30 01:5x · main 落地 (★追加式 · 老字一字未删★)★★】★★

★**★本块由 main 落地 (★ISS-427 交卷页 §B5-10 的口径: 「先跑 ISS-424 那道闸看红不红 ⇒ 绿了再落」★)★**
★**落地前实测**: ★**`python3 SW/tools/check_sw_unc45_fw_usage.py` 裸跑 rc=0 (T1~T6 全绿)· 落地前 md5 = `36ac28907c8e729ce700f5819bebf8b2` (119,999 B)** ★
★**落地后必须复核**: ★**该闸仍须 rc=0 · 否则 main 自动回滚 (旧字一字不丢) 并如实登记** ★

★**★main 对 ISS-427 §B5-11 的【点头】(★口径自洽修正·不是替老板拍板★)★**:
★**ISS-424 §4-1 判据 (「两侧任一没结论 ⇒ 不可判」) 与 §4-2 现值 (ISS-322 落桶原样复跑) 本不自洽** ★
★**⇒ main 裁定: 【以 §4-1 判据为准】⇒ 追加块里 4 行 (`SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` / `KEY_CAM`) 的桶值方向 「可布 → 不可判」 = 口径自洽修正, 予以采纳** ★
★**★但这 4 行的桶值【最终值仍是老板的】: 4 行全部带条件式 ⇒ 老板拍 `q3_storage_and_audio` (Q3 启动存储档 · due 2026-10-27 已逾期) 与「CAM 键做不做」后 ⇒ sw-lead 按条件式改回并更新本块常量 ★**
★**★其余 8 行 (`BAT_DET` / `LIGHT_5V` / `LED_G` / `LED_G_D` / `PWR_GOOD` / `ID_DETECT_0` / `ID_DETECT_1`) 的桶值全部是【建议值】(`bucket_status` = 「建议」) · `c4_disposition` 一个字都没填 ⇒ 老板未拍 ★**
★**★死因归属零代拍**: `LIGHT_5V` / `LED_G` / `LED_G_D` / `ID_DETECT_0` / `ID_DETECT_1` 的板面动作分别归 hw-lead (5V 源 + 走线 / `LED_G` 逃逸策略 / `Q_PG` 三根线按写法 A 重画 / `R_PU_ID*`+`R_ID_JMP*` 编码网络改 0~1.8V 分压码) ⇒ **板那一趟的板侧清单要加这 5 条** ★
★**★注意**: ★**本块【只覆盖那 12 行】的 `bucket_c4` / `fw_verdict` / `basis` / `confidence` / `evidence_grade` / `evidence_lines` 六个字段; 其余字段 (idx / net / domain / endpoints / l1 / ref_form / escape_margin_mm …) 一律不动; ★45 行表的其余 33 行逐字未动 ★**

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
