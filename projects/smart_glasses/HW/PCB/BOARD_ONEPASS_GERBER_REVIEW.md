# BOARD_ONEPASS_GERBER_REVIEW · ★「板那一趟」投板评审页 + 投板遗留清单 (★C4 口径★)

> ★**这页是什么**: ★**C4 (不归零 · 分级放行) 落地后的【投板评审处】** ⇒ ★**凡「这 24 条为什么不布通」必须在这里显式登记**
> ★**不许默默带过** (★C4 的代价就是这一页★) ⇒ ★**投板前本页必须收口**: `final_left_over_nets` 填实际未布通的网名子集 ★
> ★**授权链 (★逐条在盘上核得到★)★**: ★**C4** = 老板 2026-12-01 09:19「A组3 选择 C4」⇒ 不归零 · 分级放行 + 遗留清单显式登记投板 · ★**几何** = 老板 2026-12-02 09:47「A组1 按甲方案走」⇒ 上位轴 = 甲 ⇒ 几何 = G1 ★
> ★**真源**: ★遗留清单 = `logs/iss428/c4_legacy_list_45.json` (★24 行 / 23 个网名★) · ★45 行处置层 = `logs/iss428/c4_disposition_landing_45.json` · ★G1 判据 = `state/stage_gate.py` (★2026-12-03 21:4x 改写为 C4 逐条判★) ★

## ★0 · 投板前必须逐条核 (★评审清单★)
1. ★**板三证**: 板 md5 / size / mtime 与「板那一趟」落盘时留证逐字一致 (★板只改一次 ⇒ 只许变一次★)
2. ★**DRC 违规 = 0** (★`python3 state/check_pcb_drc.py`★)
3. ★**未连网逐条 ⊆ 本页遗留清单 (24 条)** ⇒ 清单外出现 = **漏做** = 板 md5 变第二次 ⇒ **不许投板**
4. ★**「必须布通」21 条一条都不许未连网** (★§2 那张表★)
5. ★**Gerber + 投产包全套齐** (★32 个 Gerber 的生产文件齐 = C6★)
6. ★**本页 `final_left_over_nets` 已填** (★实际未布通的子集·★**只许比 24 条少**★) ⇒ 没填 = 评审没做完 = 不许投板

## ★1 · 投板遗留清单 (★24 行 / 23 个网名★ · 「先试布」= ★这 12 条臂板里已经能连上★)

| # | 网名 | ★**处置** ★ | ★**死因** ★ | ★**归属** ★ | ★**固件侧后果** ★ | ★**先试布** ★ |
|---:|---|---|---|---|---|:--:|
| 1 | `CSI_D0_D1_P` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 2 | `CSI_D0_D0_N` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |
| 3 | `CSI_D0_D0_N` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |
| 4 | `CSI_D0_D3_N` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 5 | `CSI_D0_D2_N` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |
| 6 | `CSI_D0_D2_P` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |
| 7 | `CSI_D0_D1_N` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |
| 8 | `DSI_D0_D1_P_SRC` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 9 | `DSI_D0_D1_P` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 10 | `DSI_D0_D0_P_SRC` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 11 | `DSI_D0_D0_P` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 12 | `LED_G` | 接受不布通·进遗留清单 | J_SOM_P4 0.40mm 针距 ⇒ LED_G/LED_B 边缘净距 0.200mm ⇒ 挪 D_LED_G 解不了 ⇒ 归 hw-lead 逃逸策略 (不是 MECH) | hw-lead 侧 | 绿灯不亮; SW 侧网名级三跑全 0 且无任何绿灯功能判据 ⇒ 但 `D_LED_G` 物理落位未拍 (MECH) ⇒ 绿灯链端点都未定 ⇒ 0 数据 | — |
| 13 | `CSI_D0_D3_N_SRC` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 14 | `DSI_D0_D1_N` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |
| 15 | `DSI_D0_CK_N` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |
| 16 | `DSI_D0_CK_P` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 17 | `DSI_D0_D0_N` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |
| 18 | `DSI_D0_D2_N` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 19 | `LED_G_D` | 接受不布通·进遗留清单 | 93.492727 mm 直线段几何钉死 (93.30 mm 全是 X 向 = 跨板宽) | hw / 布线器 侧 | 绿灯串联段断 ⇒ 绿灯不亮; 同族 `LED_B_D`/`LED_R_D` 都有铜 ⇒ 这是「该布没布」不是「不必布」 | ★是★ |
| 20 | `DSI_D0_D2_N_SRC` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 21 | `DSI_D0_D1_N_SRC` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | ★是★ |
| 22 | `DSI_D0_D0_N_SRC` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转 | hw / 布线器 侧 | 屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |
| 23 | `CSI_D0_D0_N_SRC` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |
| 24 | `CSI_D0_D1_N_SRC` | 接受不布通·进遗留清单 | 几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转 | hw / 布线器 侧 | 相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象 | — |

★**★行数 ≠ 网名数**: ★`CSI_D0_D0_N` 在 45 行表里出现两次 ⇒ ★**24 行 = 23 个网名** ⇒ ★**判「未连网 ⊆ 遗留清单」必须按【网名集合】比, 不能按行数比** ★

## ★2 · 「必须布通」21 条 (★一条都不许留在未连网里★)

| # | 网名 | 处置 | 死因 |
|---:|---|---|---|
| 1 | `LIGHT_3V3` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 2 | `LIGHT_5V` | 必须布通 | 板面 LIGHT_5V 网只有 3 个焊盘且无 5V 源 ⇒ 相机 VCC5V 无源; D_ESD_LIGHT 是 2 脚对地 ESD 不是过路器件 |
| 3 | `I2C_A_SDA` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 4 | `PWR_GOOD` | 必须布通 | W-4=G-1 已由老板 2026-11-17 09:49 拍「写法 A」并真落表 ⇒ ISS-322 的「W-4 Q_PG.3 极性未定」已过期 |
| 5 | `ID_DETECT_1` | 必须布通 | 本单自研究已收; 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead) |
| 6 | `SPI_SCLK_BOOT` | 必须布通 | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) |
| 7 | `SPI_MOSI_BOOT` | 必须布通 | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) |
| 8 | `SPI_MISO_BOOT` | 必须布通 | q3_storage_and_audio (hw.yaml, to=boss, due 2026-10-27 已逾期) |
| 9 | `ID_DETECT_0` | 必须布通 | 本单自研究已收 (ISS-424 的「零数据 · 要不要问原厂」已不成立); 剩余 = 编码网络要改成 0~1.8V 分压码 (hw-lead) |
| 10 | `I2C_A_SCL` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 11 | `CAM_RESET_N` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 12 | `I2C_B_SCL` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 13 | `I2C_B_SCL` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 14 | `I2C_B_SDA` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 15 | `FSIN_OUT` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 16 | `BAT_DET` | 必须布通 | A1=V-3 已拍 E (100k+60k+100nF) 并已落表 ⇒ ISS-322 的「A1 终点未定义」已过期 |
| 17 | `KEY_CAM` | 必须布通 | ISS-424 §6 Q-F 已问过 (产品做不做 CAM 键) |
| 18 | `JTAG_TDI` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 19 | `USB_CC2` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 20 | `UART_RX` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |
| 21 | `DSI_D0_D3_N_SRC` | 必须布通 | 算法可解 — 端点可出 + 走廊中段被堵 |

## ★3 · 规则 (★机器可判·不许改口径★)
- ★**遗留清单只许变少, 不许变多** ⇒ 实际未布通 ⊆ 这 24 条
- ★**桶值是老板那一栏 (ISS-433 §7)** ⇒ 这一趟**不许改桶**·只许让实际未连网变成 24 的子集
- ★**「先试那 12 条」优先** ⇒ 布通则清单当场少 12 条
- ★**这一页的 `final_left_over_nets` 与 `rows[].routed_at_trip_end` 在板那一趟收工时填** ⇒ ★**没填 = 不许投板** ★

## ★4 · 机器块 (★供闸/脚本读·★不许手抄★)

```json
{
 "schema": "board-onepass-gerber-review/v1",
 "issue": "ISS-443 / ISS-431 / ISS-428 (★C4 落地后的遗留清单挂载处★)",
 "generated_by": "main",
 "generated_at": "2026-12-03 20:53",
 "boss_decision": {
  "C4": "★老板 2026-12-01 09:19「A组3 选择 C4」⇒ 不归零 · 分级放行 + 遗留清单显式登记投板★",
  "geometry": "★老板 2026-12-02 09:47「A组1 按甲方案走」⇒ 上位轴 = 甲 ⇒ 几何 = G1★"
 },
 "rule": [
  "★**遗留清单只许变少, 不许变多** ⇒ 实际未布通 ⊆ 这 24 条 ⇒ 出现清单外的未连网 = 漏做 = 板 md5 变第二次★",
  "★**「必须布通」的 21 条一条都不许未布通** ⇒ 没布通 = 缺陷 (该走 C1/C2/C3 而不是 C4)★",
  "★**桶值是老板那一栏 (ISS-433 §7)** ⇒ 这一趟【不许改桶】·只许让实际未连网变成 24 的子集★",
  "★**先试那 12 条** (★ISS-433 T3 实测: 臂板里已经能连上★) ⇒ 布通则本清单当场少 12 条★"
 ],
 "legacy_rows": 24,
 "legacy_nets": 23,
 "must_route_rows": 21,
 "must_route_nets": 20,
 "try_first_nets": [
  "CSI_D0_D1_P",
  "CSI_D0_D3_N",
  "DSI_D0_D1_P_SRC",
  "DSI_D0_D1_P",
  "DSI_D0_D0_P_SRC",
  "DSI_D0_D0_P",
  "CSI_D0_D3_N_SRC",
  "DSI_D0_CK_P",
  "DSI_D0_D2_N",
  "LED_G_D",
  "DSI_D0_D2_N_SRC",
  "DSI_D0_D1_N_SRC"
 ],
 "final_left_over_nets": null,
 "rows": [
  {
   "idx": 1,
   "net": "CSI_D0_D1_P",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 2,
   "net": "CSI_D0_D0_N",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 3,
   "net": "CSI_D0_D0_N",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 4,
   "net": "CSI_D0_D3_N",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 5,
   "net": "CSI_D0_D2_N",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 6,
   "net": "CSI_D0_D2_P",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 7,
   "net": "CSI_D0_D1_N",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 8,
   "net": "DSI_D0_D1_P_SRC",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 9,
   "net": "DSI_D0_D1_P",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 10,
   "net": "DSI_D0_D0_P_SRC",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 11,
   "net": "DSI_D0_D0_P",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 12,
   "net": "LED_G",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "J_SOM_P4 0.40mm 针距 ⇒ LED_G/LED_B 边缘净距 0.200mm ⇒ 挪 D_LED_G 解不了 ⇒ 归 hw-lead 逃逸策略 (不是 MECH)",
   "owner": "hw-lead 侧",
   "fw_impact": "绿灯不亮; SW 侧网名级三跑全 0 且无任何绿灯功能判据 ⇒ 但 `D_LED_G` 物理落位未拍 (MECH) ⇒ 绿灯链端点都未定 ⇒ 0 数据",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 13,
   "net": "CSI_D0_D3_N_SRC",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 14,
   "net": "DSI_D0_D1_N",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 15,
   "net": "DSI_D0_CK_N",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 16,
   "net": "DSI_D0_CK_P",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 17,
   "net": "DSI_D0_D0_N",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 18,
   "net": "DSI_D0_D2_N",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 19,
   "net": "LED_G_D",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "93.492727 mm 直线段几何钉死 (93.30 mm 全是 X 向 = 跨板宽)",
   "owner": "hw / 布线器 侧",
   "fw_impact": "绿灯串联段断 ⇒ 绿灯不亮; 同族 `LED_B_D`/`LED_R_D` 都有铜 ⇒ 这是「该布没布」不是「不必布」",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 20,
   "net": "DSI_D0_D2_N_SRC",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 21,
   "net": "DSI_D0_D1_N_SRC",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": true,
   "routed_at_trip_end": null
  },
  {
   "idx": 22,
   "net": "DSI_D0_D0_N_SRC",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — DSI lane 段内 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "屏无图 (显示 DSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 23,
   "net": "CSI_D0_D0_N_SRC",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  },
  {
   "idx": 24,
   "net": "CSI_D0_D1_N_SRC",
   "disposition": "接受不布通·进遗留清单",
   "death_cause": "几何不可布 (布局级) — CSI 连接器侧 P/N 顺序翻转",
   "owner": "hw / 布线器 侧",
   "fw_impact": "相机不出图 (MIPI-CSI 链断) ⇒ 端到端 <60ms 测量无对象",
   "try_first": false,
   "routed_at_trip_end": null
  }
 ]
}
```
