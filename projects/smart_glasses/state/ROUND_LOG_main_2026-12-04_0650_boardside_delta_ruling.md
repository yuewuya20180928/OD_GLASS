# ★main 轮次日志 · 2026-12-04 06:5x · 兄弟 lane 卡片 (04:28) ⇒ 板面差异 5 条 + G1a-4 两条 逐条裁决 + 已转告在跑的臂

> ★**一句话**: ★**兄弟 lane 把「PCB↔网表 5 条 + G1a-4 两条」交上来让 main 裁决 ⇒ main 本机逐条复核后给出【哪一侧错】的裁决 (★全部落在板侧 ⇒ 零落表★) ⇒ 同时订正卡片两处过期读数 (★臂已派出 / 责任闸真缺口 = 1 不是 2★) ⇒ 裁决已在臂跑的过程中转告给 ISS-448 (★runId `f7397db5`·★)** ★

---

## ★0 · 触发与边界
- ★**触发**: 兄弟 lane `agent:main:cron:5bd48f25` 04:28 卡片 ⇒ ★**「归因交 main 裁决 · 本 lane 不代判」** ⇒ 本轮 = main 的裁决活 ★
- ★**边界**: ★**零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发 · 未代老板拍任何桶值 · 本轮只读 + 一条转告** ★ (★臂由上一轮派出, 本轮只给它补裁决·★)

---

## ★1 · ★★裁决 (★逐条本机实读·★)★★

### ★1-1 · PCB↔网表 C1: 多余 2 + 同号异网 3 ⇒ ★**全部是【板侧】错** ★

| ★**项** ★ | ★**板面现状 (★实测★)** ★ | ★**网表真值 (★逐字★)** ★ | ★**裁决** ★ |
|---|---|---|---|
| ★**C_VBUS_GND pad1/pad2** (★多余 2★) ★ | ★板上仍有该 footprint, pad1 = GND · pad2 = VBUS_5V_CHG (★`VBUS_5V_CHG` 全板只出现这 1 次 ⇒ 悬空网★) ★ | ★网表两行 `board=CHG_BOARD` (★充电板件·★11-03 老板口径「这块板子就是 demo 主板」⇒ 网表按 board 过滤后它不在主板网里★) ★ | ★**板侧错 ⇒ 臂上把这个 footprint 拿掉 (B-1)** ★★**不许改网表**★★ (★对应 preflight `B02_C_VBUS_GND`★) |
| ★**Q_PG pad1** (★同号异网★) ★ | ★pad1 = `PWR_ON` (旧接法 = 写法 B) ★ | ★pad1 = `PWR_GOOD` (G) ★ | ★**板侧错 ⇒ 重画** ★ |
| ★**Q_PG pad3** (★同号异网★) ★ | ★pad3 = `PWR_GOOD` ★ | ★pad3 = `PWR_ON` (D) ★ | ★**板侧错 ⇒ 重画** ★ (★pad2 = BAT_SW 本来就对·别动★) |
| ★**D_ESD_USB_D pad1** (★同号异网★) ★ | ★pad1 = `USB_D_P_SRC` ★ | ★pad1 = `NET_USB_D_P_TYPEC` (★网表 L417★) ★ | ★**板侧错 ⇒ 只改这一处** ★ |

★**Q_PG 的依据 (★不是推断·★)**: ★**`DMP3098L` 厂商引脚序 1=G / 2=S / 3=D (★[官网]·台账 `HW/SCHEMATIC_LANDING_V1_LANDED.md` §16.2 链头 12:30:23·pm.yaml `boss_a4_v5_qpg_topology_20261117`: 老板 11-17 09:49 拍 A4 = V-5 = A「写法 A」·★已落表★)** ⇒ ★**网表侧早已正确 ⇒ 板那一趟只需重画这 3 根线 (preflight `B11_Q_PG_LAND`)** ★

### ★1-2 · ★★一处订正: preflight 页 §③-1 的「板面 3 处焊盘还挂旧名」已过期★★
★**实测**: ★**`R_SER_USB_D_P.pad1` 与 `J_SOM_P1.pin92` 的【网表行】本来就还是 `USB_D_P_SRC`** (★串阻的 SoM 侧⇒ 旧名才是对的★) ⇒ ★**板面与网表在这两处是一致的** ⇒ ★**「改 3 处」是错的 ⇒ 只改 `D_ESD_USB_D.pad1` 一处** ★
★**⇒ 物理拓扑 (★本机实读·★)**: ★**SoM pin92 (`USB_D_P_SRC`) → `R_SER_USB_D_P` → (`NET_USB_D_P_TYPEC`) → `J_USB_C` A6/B6 + `TP_USB_D_P` + `D_ESD_USB_D.pad1`** ⇒ ★**ESD 必须在 Type-C 侧 (★且离接口 ≤3.0mm·★) ⇒ 板上 pad1 挂 SoM 侧网名 = 错** ★
★**⇒ 教训 (★与 L-82 同族·★)**: ★**页里的「3 处」是当时快照 ⇒ 现在网表已经变了 ⇒ 照抄就会造出新的不一致 ⇒ ★**页上的计数类事实要对着真值复核再用** ★

### ★1-3 · G1a-4 两条 (R4 / R9) ⇒ ★**老板早已拍定, 不是「卡老板」** ★
★**实测 (★pm.yaml `boss_esd_model_axis_pending_20261117` 的 decision·★)**: ★**老板 2026-12-01 09:19 逐字「A组4按建议的默认值设置」⇒ W-2 = 补 (D− 侧也补 ESD) ⇒ 架构轴 arch=2 = 3 脚双通道 (pin1=D+ / pin2=D− / pin3=GND · 逐字命中台账 B-3) + 型号 C1 = `TPD2EUSB30DRTR` (TI · DRT/SOT-3 · 1.00×0.80mm)** ⇒ ⇒ **preflight 页里 `B07` / `B08` 写的 blocked_by「W-1/W-2 老板」已过期** ★
★**⇒ 板面那半 (臂里做)**: ★**3 焊盘 land (pin1 = `NET_USB_D_P_TYPEC` / pin2 = `NET_USB_D_N_TYPEC` / pin3 = `GND`) + 挪到 J_USB_C 旁 ≤3.0mm (★决策页给的落位窗口 = x 138.25..141.75 / y 7.65..8.25 @ (140.00, 7.65) ⇒ 距 J_USB_C (140.00, 5.25) = 2.400mm★) + D− 侧由同一颗件覆盖** ★
★**⇒ 落表那半 (臂不做·零落表)**: ★**网表 / 脚表 / BOM 改成 3 脚双通道 + 型号 ⇒ 仍排在「板那一趟 第 1 步」** ★ ⇒ ★**⇒ `HW/check_netlist_selfconsistency.py --expect-resolved` 的 R4 / R9 在臂板上仍会红 (★那是落表侧口径·★) ⇒ 要如实标「板级已达成 / 闸仍红 = 落表侧未落」⇒ 不许把红的闸写成绿的** ★

---

## ★2 · ★★本轮动作★★
- ★**① 转告给在跑的臂 (★ISS-448·★)**: ★**`sessions_send` → `agent:hw-lead:subagent:493c312c-590e-4c2b-b799-d59ea03c298e`** · runId `f7397db5-430d-4292-a509-4e82528478cc` · status accepted (★delivery=announce·★) ⇒ ★**内容 = 上面的裁决逐条 + 纪律三条 (不许为 C1 变绿去动三张表 / 暂定值口径不变 / main 跑完前不改 preflight 页与生成器⇒ 避免移动靶★)** ★
- ★**② 不改 preflight 页 / 生成器 (★本轮刻意不做·★)**: ★**那两处 blocked_by 过期 (B07/B08) 要在【生成器】处订正 + 页同批重出 + 4 道闸期望文本同批核 (★regen_idempotent / preflight_coverage / veto_to_boardside_gap / patch_landing_gate·★)** ⇒ ★**但臂正在读那一页 ⇒ 现在改 = 移动靶 ⇒ ⇒ 排队到臂跑完后由 main 做** ★ ★**这一条登记为本轮待办 (★不是新坑·是「同一份输入不许在读的时候改」·★)** ★
- ★**③ 零落盘 (★本轮没有任何写盘动作·★)**: ★**板四件指纹未动 (`611b869e…` / `6aee500e…` / `9174309d…` / `5b999399…`) · 三张真源表未动 · pm.yaml decisions 段那 7 条仍空 · issue_log 未动** ★

---

## ★3 · ★★订正兄弟 lane 卡片的两处过期读数 (★本机实跑·★)★★
| ★**卡片 (04:28)** ★ | ★**实况** ★ |
|---|---|
| ★**「第 0.5 步沙盒臂任务书在盘…但还没派 (dispatch_log 最后一条 12-04 00:36)」** ★ | ★**已派** ★ ⇒ ★**06:2x main 派了 ISS-448「条件模式沙盒臂」 (★childSessionKey `agent:hw-lead:subagent:493c312c-590e-4c2b-b799-d59ea03c298e` · runId `79629965-3af7-4424-93f2-4fbf12c8d8d7` · `runTimeoutSeconds=10800`★) ⇒ ★**dispatch_log 78 → 79 条 · issue_log 440 → 441 条 (ISS-448 status=fixing·owner=hw-lead·verify_by=main)** ★ |
| ★**「责任闸真缺口仍是 2 道 (som_area_overlap + sandbox_preflight)」** ★ | ★**1 道** ★ ⇒ ★**`HW/check_onepass_hw_gate_responsibility.py` 本机实跑: T2 红 1 条 = `HW/check_som_area_overlap.py` (★T1/T3/T4/T5 全绿·T4 = 「分类台账真漏挂名单 1 条与派生真缺口逐字相同」★)** ⇒ ★**sandbox 闸已在 06:0x 按【换格不删登记】收进 `classification` + `hook_status_registry` 登记「待 main 挂链」(★L-80·★)** ★ |
| ★**(顺带) 「sandbox 验收闸 selftest 一起红」** ★ | ★**selftest 是绿的**: `--selftest` rc=0 末行逐字 `ALL TESTS PASS` (★含 v44/v46/v47 三个实测坏臂板 3/3 判红★) ⇒ ★**只红在现状 (裸跑 rc=1 = 现状红·不是闸坏了·★)** ★ |

---

## ★4 · 剩余诚实红 (★机器可见·★)
- ★**`som_area_overlap` rc=1** (★板面 TP 压 SoM 承载区 ⇒ 布局命门 ⇒ 故意不签核·由 D4 + 板那一趟闭合★) ★
- ★**sandbox 验收闸现状 rc=1** (★等臂跑绿 + main 加【挂链状态由登记册判定】分支再挂链·★) ★
- ★**`issue_check` 违规 24 条** (★全老账·零新增·★) · ★**`stage_gate` 当前 G1 还差 1 项 (G1a-4·板面项)** ★
- ★**板 28 天逐字节未动 ⇒ G1 仍开·不许投板** ★

---

## ★5 · 待办 (★本轮新增一条·★)
★**① 「preflight 页 B07 / B08 的 blocked_by 过期」⇒ 修在【生成器】+ 页 + 4 道闸期望文本同批** ⇒ ★**排队到 ISS-448 臂跑完后由 main 做 (★不与臂同时改同一页·★)** ★
★**② 板那一趟 第 1 步 (落表侧) 增补项**: ★**V-2 网表侧机械落表 (ESD 改 3 脚双通道 + 型号 `TPD2EUSB30DRTR`) 依旧不许单独先落 (★网表写 3 脚而板仍 2 脚 = 中间态·违「板只改一次」★) ⇒ 随那一趟同批** ★
★**③ 老板侧仍差 D1~D7 一句 (★due 12-05·零代拍·★)** ★
