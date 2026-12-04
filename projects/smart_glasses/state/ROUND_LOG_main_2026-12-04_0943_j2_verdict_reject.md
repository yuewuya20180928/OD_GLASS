# ★main 轮次日志 · 2026-12-04 09:4x · ★★J-2 判决 = 「不达标」·沙盒臂 REJECT·「必须布通 21 行」不成立★★

> ★**一句话**: ★**用既有闸判完 J1~J4 (不另建判据) ⇒ J1 不达标 (候选 8/21) · J2 达标 (DRC 0) · J3 不达标 (unc 29→32 + 孤岛变多 5) · J4 达标 ⇒ 总判决「不达标」⇒ 沙盒臂 REJECT 不晋级⇒ 决定性 A/B 证明: 连基线臂 (无 D1/D5) 也只通 10/21 ⇒ 「必须布通 21 行」不成立 ⇒ 那一栏归老板裁 (只许减) ⇒ 两件待裁已写进判决页 §5** ★

---

## ★1 · 留证链补齐 (★上轮缺件·★全部回项目盘★)
| 件 | 路径 | 读数 |
|---|---|---|
| clrfix 终板 | `tmp/iss448/final_clrfix_iss448_cond.kicad_pcb` | 3,402,948 B |
| 其 DRC + pro + prl | 同名 `.drc.json` / `.kicad_pro` / `.kicad_prl` | 已拷 |
| 链四件 | `tmp/iss448/chain/` (`final_chain.kicad_pcb` + `.chain.json` / `.verify.json` / `.drc.json` + `chain.log`) | 已拷 |
| 链后终板 DRC | `tmp/iss448/chain/final_board.drc.json` | 已拷 |

★ 之前 `clrfix` 的终板只在系统 `/tmp/_clrfix_iss448_cond_final.kicad_pcb` ⇒ ★**已回项目盘·沙盒只落项目盘 tmp/ 的纪律没破** ★

## ★2 · 闸实跑 (★既有闸·不另建判据★)
| 项 | 命令 | rc / 读数 |
|---|---|---|
| 闸自测 | `HW/check_sandbox_preflight_route_feasibility.py --selftest` | rc=0 · 末行逐字 `ALL TESTS PASS` (★含 v44/v46/v47 坏臂板 3/3 判红·★) |
| 候选臂裸跑 | 同闸 `--board tmp/iss448/final_clrfix_iss448_cond.kicad_pcb --drc … --route-log logs/iss448/01_arm_route.log --compare-board tmp/iss447/chain/final_chain.kicad_pcb` | 闸自报 `⇒ 裸跑 rc = 1` (★红的是现状·不是闸坏·★) ⇒ 输出 `tmp/iss448/gate_candidate.txt` |
| 基线臂裸跑 | 同闸 (--board `tmp/iss448/base_iss447/base.kicad_pcb` · --route-log `logs/iss447/04_chain.log`) | 闸自报 `⇒ 裸跑 rc = 1` ⇒ 输出 `tmp/iss448/gate_baseline.txt` |
| 权威 fresh 读数 | `state/arm_fresh_readings.sh tmp/iss448/final_clrfix_iss448_cond.kicad_pcb --baseline tmp/iss447/chain/final_chain.kicad_pcb` | 读数 rc=0 · **判定 REJECT · 闸 rc=1** ⇒ `tmp/iss448/fresh_compare_candidate_vs_base.txt` |

## ★3 · ★★决定性 A/B (★同链同工艺·★不是跟官方板比★)★★
| 指标 | 候选臂 (D1+D5) | 同链基线臂 (无 D1/D5) | 谁好 |
|---|---|---|---|
| **T1 必须布通 21 行** | **8 / 21** | **10 / 21** | ★基线★ |
| DRC 违规 | **0** | 16 | ★候选 (★但见 §4 T10·★)★ |
| unc (条 / 网名) | 32 / 29 | **29 / 28** | ★基线★ |
| 零铜网 | **11** | 12 | ★候选★ |
| 差分单边零铜 (对) | 6 | 6 | 平 |
| 差分 Δ 超差 (对) | 2 | **1** | ★基线★ |
| 段 / 过孔 | 4184 / 614 | 4947 / 658 | — |
| parity | **False** | True | ★基线★ |
| 退铜条数 | 3 | **0** | ★基线★ |
| 逐网孤岛变多 | **5** | 0 | ★基线★ |

★ 名单差集 (权威): 救回 3 (`BAT`/`CSI_MCLK_SRC`/`DSI_D0_D1_N`) · 新断 4 (`DSI_D0_D1_P`/`I2C_B_SDA`/`LIGHT_3V3`/`RAIL_DEMO_5V`) ⇒ **净 +1** ⇒ 未连网集合变大 ⇒ 不晋级 · GND 持平 0

## ★4 · 判决行 (★只许「达标」/「不达标」★)
- **J1 = 不达标** (8/21 · 基线 10/21) · **J2 = 达标** (fresh DRC 0) · **J3 = 不达标** (unc 29→32 + 孤岛变多 5 + parity False + Δ 1→2) · **J4 = 达标** (真板三证未动)
- ⇒ **总判决 = 不达标** ⇒ **沙盒臂 REJECT · 不晋级**
- ★ **T10 退铜 3 条** (`EN_VIO`/`SUPV_CT`/`VBUS_DET`) ⇒ ★**DRC 0 是 `clrfix` 缩线宽 0.250→0.225 + 剔铜买来的** ⇒ 不许拿净 DRC 0 当板子变好

## ★5 · 三层归因 (★自动分集合·★不是猜★)
- **A 两臂都通 8 个**: `LIGHT_5V` `I2C_A_SDA` `SPI_SCLK_BOOT` `ID_DETECT_0` `FSIN_OUT` `BAT_DET` `JTAG_TDI` `USB_CC2`
- **B 基线通·本臂不通 2 个**: `LIGHT_3V3` (segs 215→108) `I2C_B_SDA` (333→118) ⇒ ★**被 D1/D5 的板面改动连累·布局是全局的**★
- **C 两臂都不通 10 个**: `PWR_GOOD` `ID_DETECT_1` `SPI_MOSI_BOOT` `SPI_MISO_BOOT` `I2C_A_SCL` `CAM_RESET_N` `I2C_B_SCL` `KEY_CAM` `UART_RX` `DSI_D0_D3_N_SRC`
  - ★**死法① 板上零铜 (5 个)**: `SPI_MOSI_BOOT` `SPI_MISO_BOOT` `CAM_RESET_N` `UART_RX` `DSI_D0_D3_N_SRC` ⇒ ★**都在生成器优先网名单里 ⇒ 被前面的线 ripup 掉 ⇒ 布线器策略问题·不是几何不可达**★
  - ★**死法② 有铜没连上 (5 个)**: `PWR_GOOD` `ID_DETECT_1` `I2C_A_SCL` `I2C_B_SCL` `KEY_CAM` ⇒ **逃逸口被占 ⇒ 布局/通道分配问题**

## ★6 · ★两件要老板裁 (★判决页 §5·★main 不代拍·不降标准★)★
1. **「必须布通」那一栏** ⇒ 现状可达 **8 行** (基线臂 10 行) ⇒ ★**建议: 裁到 8 行保底 + 并行攻「布线器 + 布局」·攻成一条回填一条·现在不能承诺数字** ★
2. **C4 遗留清单 vs T6 判据** ⇒ T6 实测「未连网 ⊆ 遗留 23 网名」**清单外 18 个** ⇒ ★**与「遗留只许变少」互相矛盾** ⇒ ★**要老板裁: 允许遗留扩容 / 改 T6 判据口径 (改既有闸判据我无权) / 不裁也不改 (⇒ T6 必红 ⇒ ISS-449 做完也过不了 G1)** ★

## ★7 · 落盘 / 记账 / 闸
| 项 | 结果 |
|---|---|
| 判决页 | `tmp/iss448/ISS448_J2_HANDOFF.md` (13,813 B · 9 节 · 21 行逐条 + 三层归因 + 基线逐项对比 + 板面差异核对表 + 敏感度表 + 两件待裁) |
| 落表器 | `state/_apply_20261204_0950_main_j2_verdict_ledger.py` |
| dispatch_log | 83 → **84** 条 (备份 `.bak_20261204_0950_main_j2_verdict`) |
| issue_log | 442 条 (条数不变) · **ISS-448 → verified** (verify_by/verify_date/verify_result 三件齐) · ISS-449 追加注记 · ★**其余 440 条逐条不变 (守卫 = 0)** ★ |
| issue_check | rc=1 · **违规 24 条 (全老账·零新增)** ⇒ ★**签收没把违规数顶上去 (L-87 ✓)** ★ |
| stage_gate | rc=1 · **当前 G1 · 还差 1 项** |
| cron `e89fb32e` | 消息已改口径 = 【**只复核·不许覆盖 main 的判决页**】·10:20 仍跑·产物只写 `tmp/iss448/ISS448_J2_VERIFY_1020.md` |
| LESSONS | **L-84** 已入 `state/LESSONS.md` (★「必须布通 N 行」= 布线器×布局的合取 + DRC 0 可以买到 + A/B 必须同链★) |

## ★8 · 真板三证 (★J4 绿·G1 仍开★)
板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / `2026-11-06 07:07:17.362193413` (28 天) + `HW/netlist_v1.csv` `6aee500e…` + `HW/netlist_v1_pins.csv` `9174309d…` + `HW/BOM_v1.csv` `5b999399…` + 真件生成器 `e6e7e0b3…` ⇒ **逐字节未动** ⇒ ★**G1 仍开 · 不许投板** ★

## ★9 · 下一步
1. **等老板裁 §6 两件** ⇒ ★**不裁 ⇒ ISS-449 做完也过不了 G1** ★
2. ISS-449 范围随判决扩大: **画板 + 攻布线器/布局** ⇒ ★**时间表重排 (3 小时布线 × N 轮·每轮只改布线器策略/布局钉位·板面内容一次成型)** ★
3. 10:20 cron 只做复核 ⇒ 若复核发现 main 漏项, 补进判决页 (追加式)

## ★10 · ★口径纠正 (★针对兄弟 lane 09:32 卡片里的「降级路径」措辞·★)★
★ lane 卡片写: 「降级路径: 板那一趟照做, 『布线器/布局攻关』+『T6 判据口径』两条并列挂 ISS-449, **在其落定前布线验收硬指标 = 零铜不退化 + 退铜名单为空 + parity 过**」
★ **纠正**: ★**那三条只能当【相对同链基线的回归底线】(★不许比基线更差★), 不能当 T1/T6 的替代** ⇒ ★**T1 (21 行) 与 T6 (未连网 ⊆ 遗留清单) 仍是既有闸的判决口径, 一条都不降** ⇒ ★**T6 口径怎么改是【老板的裁决】, 不是 main 的降级** ⇒ ★**两件都还没裁 ⇒ ISS-449 的布线验收目前【无合法的最终口径】⇒ 期间一切布线读数只能当【攻关中间读数】, 不能当「达标」** ★
★ 落点: `tmp/iss449/CAMPAIGN_ROUND1_BRIEF.md` §3 (★该文件是本轮攻关的事实源·★)

## ★11 · 布线攻关第 1 轮已开 (★3 条并行臂·★零写板★)
| 臂 | TAG | 唯一变量 (路由器 env 旋钮组) | 打的死因 | PID |
|---|---|---|---|---|
| A1 | `iss449a1_ripup` | `PCB_RIPUP_ALIVE=1 PCB_PRIO_RETRY=1 PCB_MULTI_GOAL=1 PCB_MULTI_GOAL_MAX=4 PCB_RIPUP_ESC=1` | 优先网被 ripup 掉 (5) + 逃逸口被占 (5) | 174757 |
| A2 | `iss449a2_pairst` | `PCB_PAIR_SWAP_LAST=1` | 差分 6 对死腿 (全 N 侧) | 174763 |
| A3 | `iss449a3_escstr` | `PCB_ESC_STRAIGHT=2` + `PCB_ESC_STRAIGHT_NETS=<15 网窄名单>` | 逃逸口 + 差分 N 侧 | 174773 |

★ 三臂 09:4x 起 100% CPU 在跑 ⇒ ★**ETA 约 12:30~13:30 出板 + 链 + clrfix** ⇒ ★**唯一变量 = 旋钮组·其余 env / 生成器副本 / 布局钉位 与 ISS-448 臂逐位相同 ⇒ 可直接 A/B** ★
★ 事实源: `tmp/iss449/CAMPAIGN_ROUND1_BRIEF.md` · env 快照 `logs/iss449/<TAG>/03_arm_env_snapshot.txt`

## ★12 · ★★复核订正 (★main 14:1x 接受 10:2x 复核趟的 4 条偏差·★追加式·★判决行不动★)★★
★ **① 基线臂 T10「退铜 0 条」是空判据** (★main 手工把 `--route-log` 指成 `04_chain.log` ⇒ 0 条 verdict 行⇒ 闸读出「0 条」⇒ 那是「没数据」不是「没退铜」★) ⇒ ★**复核用基线臂自己的 `logs/iss447/01_arm_route.log` 重跑 ⇒ T10 = FAIL · 退铜 3 条 · 与候选臂逐名相同** ⇒ ★**⇒ 两臂同病 (板级交叉验证: 3 个网在 4 块板上走线段全 0)** ⇒ ★**⇒ 本判决页 §2/§3/§8 的「退铜」措辞已订正** ★
★ **② 「clrfix 剔铜」不成立** ⇒ ★**逐段统计: 219 段被缩窄 (0.250→0.225/0.23/0.165), 段数 4184 → 4184 一段没少 ⇒ clrfix 只缩线宽, 没剔铜** ⇒ ★**「DRC 0 是拿缩线宽买来的」成立 (15 条 clearance → 0, unc 前后都 32)** ★
★ **③ §1.2 死法① 的机制说反 + 优先网名单说错 2 个** ⇒ ★**路由日志实读: 4 个网 `ok=False 失败脚=1 L=0.0mm` ⇒ 是「路由器直接没布出来」, 不是「被前面的线挤掉」; `CAM_RESET_N` / `DSI_D0_D3_N_SRC` 根本不在 `PCB_PRIORITY_NETS` 里** ⇒ ★**「逃逸口被占」要标 [推算]** ★
★ **④ §4 板面差异表少列 4 项没做的 item**: ★**`B02_C_VBUS_GND` / `B11_Q_PG_LAND` / `B32_V2_NET_RENAME` (★这 3 项重出即自动满足 ⇒ 是「不需要做」不是「漏了」★) + `D4_TP_OUT_OF_SOM_AREA` (★确实没做·干跑看大概率自动满足·待 ISS-449 实测确认★)** ★
★ **判决层影响 = 零**: J1 不达标 / J2 达标 / J3 不达标 / J4 达标 · 总判决不达标 · 两件待裁事项 ⇒ **全部不动** ★
★ 复核页: `tmp/iss448/ISS448_J2_VERIFY_1020.md` (18,884 B) · 判决页已追加 §10 (★老字未删·★)
