# ROUND_LOG · main (webchat) · 2026-12-09 09:0x~09:4x · 臂 w/x 判词补落 + 几何让位拍板件

> ★**触发**: 老板 09:13「要」(= ① 补落臂 w/x 判词 ② 出「几何让位」一页拍板件 ③ 顺手把 ISS-097/ISS-116 列进去)
> ★**方法**: 先实读全盘 (臂日志 + 链日志 + 门禁实跑 + 生成器源码 + 真板文本) → 判词 → 拍板件 → 登记 need → 自证
> ★**纪律**: ★**零写板** (板 md5 前后双读) · ★**零代老板拍板** (拍板件只给选项+建议默认值·逐条标「非已决定」) · ★**零外发** · ★**零改别人的分片** (只写自己的 pm.yaml·走 frag_write 原子写) · ★**零改生成器/网表/脚表/BOM**

---

## B1 · 结论摘要 (本轮 3 件实事)

| # | 件 | 动作 | 实测结果 |
|---|---|---|---|
| ① | ★**昨夜两条沙盒臂的判词此前【没落盘】** ★ (★推进 cron `775d9893` 仍 disabled ⇒ 没人写★) | 本轮补判 + 落成本文件 | ★**臂 w 判负 · 臂 x 判负 · 臂 r 仍是最优基线** ★ (★数字见下表·全部本机读日志★) |
| ② | ★**几何让位拍板件** ★ | 新建 `DECISION_ASK_2026-12-09_GEOM_YIELD.md` (★一页·7 条·每条带选项/代价/建议默认值★) | ★**GY-1~GY-4 (几何让位) + CL-1/CL-2 (只有老板能解的两条) + BUY-1 (ISS-156 三件外购件)** ★ |
| ③ | ★**把 7 条 need 登记进自己的分片** ★ | `state/frag_write.py` 原子写 `pm.yaml` (★`needs_from` 74 → 81★) | ★**`advance.py --json` 的 decisions 由 0 → 7** ★ ⇒ ★**老板的拍板面从此看得见它们** ★ |

### ★★臂读数对照 (★全部 [实测]·本机读 `logs/iss449/*/00_nohup.out` + `01_arm_route.log`★)★★

| 臂 | 配方 (唯一变量) | 跑时 | T1 必须布通 | T5 DRC | T6 未连网 (清单外) | T10 退铜 | T11 死腿 | 布不动的脚 (耗尽/堵死) | rip-up 回收 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| **r** ★基线★ | — | — | **15/21** | **13** | 28 (21) | 3 | 6 | **73 (25/48)** | 0 ★[引用]★ |
| v | 臂 t + A\* 预算 6→1 | 68 min | 14/21 | 20 | 29 (18) | 3 | 5 | 87 (50/37) | 0/40 |
| **w** | 臂 r + 优先名单前置 3 条 | 4h07m | 14/21 | 21 | 29 (17) | 3 | 6 | 82 (44/38) | 0/36 |
| **x** | 臂 t + A\* 预算 6→3 | 2h35m | 14/21 | 27 | 30 (18) | 3 | 6 | 82 (45/37) | 0/37 |

★**判词 (★按 L-100 看净变化 + L-105 两轴并列★)**:
- ★**臂 w vs 臂 r**: 变好 1 轴 (清单外 21→17) · 变坏 3 轴 (T1 15→14 · DRC 13→21 · 布不动 73→82) · 持平 2 轴 ⇒ ★**净负 ⇒ 判负** ★
- ★**臂 x vs 臂 r**: 变好 1 轴 (清单外 21→18) · 变坏 3 轴 (T1 15→14 · DRC 13→27 · 布不动 73→82) ⇒ ★**净负 ⇒ 判负** ★
- ★**臂 x vs 臂 v** (★同为预算轴·1× vs 3×★): 变坏 2 轴 (DRC 20→27 · 死腿 5→6) · 持平 2 轴 ⇒ ★**净负** ★ ⇒ ★**预算取中段 3× 不但没救回, 反而比 1× 更差** ★
- ★**⇒ 臂 r 仍是最优基线; 三条臂 (v/w/x) 全部落在同一个形状** ★

★**本轮最重要的结论 (★与 12-08 臂 v 判词同向·再证一次★)**:
> ★**真堵死 37~48 个脚 · rip-up 回收 0 · T1 停在 14~15/21 ⇒ 瓶颈既不是 A\* 预算 (v/x 已验), 也不是排序刀 (u/w 已验), 而是【几何/走廊】** ★
> ⇒ ★**而几何让位卡在一个【老板拍板面看不见】的项上 (ISS-430 交卷页逐字: 「挪不挪 / 挪到哪」是老板的拍板, 但 `advance.py` 的 decisions 当时 = 0)** ★ ⇒ ★**本轮已把它登记进拍板面** ★

### ★★臂 w 的 C4 分桶读数 (★`--dry`·只报不落·★老板 12-06 拍甲的硬清单★)★★
- ★**硬清单 29 个网名 ⇒ 实测【全部不通】** ⇒ 按甲口径 **落桶 ABORT / stage_gate 判红** ★
  (★`BOOT_N` `CAM_RESET_N` `CARRIER_BOARD_EN` `CSI_D0_CK_N` `CSI_D0_D0_N` `CSI_D0_D0_N_SRC` `CSI_D0_D0_P` `CSI_D0_D1_N` `CSI_D0_D1_N_SRC` `CSI_D0_D1_P` `CSI_D0_D3_N` `CSI_D0_D3_P` `CSI_MCLK_SRC` `DSI_D0_CK_N` `DSI_D0_CK_P` `DSI_D0_D0_N` `DSI_D0_D0_N_SRC` `DSI_D0_D1_N` `I2C_A_SCL` `I2C_B_SCL` `ID_DETECT_0` `KEY_VOL_M` `KEY_VOL_P` `LED_B` `LED_G` `LIGHT_3V3` `PG_AND` `SPI_MISO_BOOT` `USB_CC1`★)
- ★**45 行之外实测未连网 → 需补行登记 11 个**; ★**原遗留里本板已通 → 可划掉 11 个** (★两条都是 `--dry` ⇒ 一行未落★)

---

## B2 · 验收标准自评 (逐条 通过|不通过|未验)

| # | 判据 | 结论 | 依据 |
|---|---|---|---|
| 1 | 两条臂的读数全部来自本机日志, 不抄任何 agent 报告 | ✅通过 | 四份 `00_nohup.out` + 三份 `01_arm_route.log` 本轮逐条 grep 读过 |
| 2 | 判词用【同一把尺】(四把尺子 T1/T5/T6/T10/T11 + 两轴) | ✅通过 | 与 12-08 臂 v 判词同口径 (L-100 净变化 + L-105 两轴) |
| 3 | 板零改动 | ✅通过 | 本轮 `md5sum` = `611b869e13518c3c023fb178f91a0075`; 两条臂的 nohup 各自也带「真板 md5 前=后=」自证 |
| 4 | 拍板件逐条标「建议默认值 = 非已决定」 | ✅通过 | 7 条全部标注; 无一条代拍 |
| 5 | need 登记走唯一合法入口 (frag_write 原子写·只写自己分片) | ✅通过 | `needs_from` 74 → 81; 其余顶层 key 与老条目未动 |
| 6 | 登记后老板拍板面真的看得见 | ✅通过 | `advance.py --json` ⇒ decisions **7** 条 (登记前 0) |
| 7 | 登记后不把别的闸弄红 | ✅通过 | 见 B6 实跑读数 |
| 8 | 几何事实由 main 自己验 (不抄 ISS-430) | ✅通过 | ★**本机实读**: 生成器 `:97` `SOM_AREA=(8.0,6.0,68.0,50.0)`; `SOM_AREA` 在源码里**只有两处** (`:97` 定义 + `:1120` 解包) ⇒ **确不在 `_KO_BOX`** (`:1026` 空表 → `:1028` MOVE_AREA → `:1035` `KEEPOUT_BOXES`) ⇒ **承载区对 TP 落位零约束**; 候选表 `:1079-1081` 12 项, **第 4 项 = `(0,-3.2)`**; 真板 4 只 `TP_CSI_*` 文本锚: `TP_CSI_CK_P (39.5,55.3)` L22063 · `TP_CSI_CK_N (44.3,55.3)` L2419 · `TP_CSI_D0_P (58.7,55.3)` L1293 · `TP_CSI_D0_N (63.5,55.3)` L2518 ⇒ **4/4 落在框 `x[8..76] y[6..56]` 内**; 框右沿 3 只: `TP_DSI_D3_P (75.7,9.5)` · `TP_ID (75.7,17.5)` · `TP_PG_VCORE (75.7,46.5)` ⇒ **x=75.7 也在框内** |
| 9 | 沙盒臂 env 与真板同构 (否则读数不可比) | ⚠️部分未验 | ★臂 env 的 `PCB_PART_POS` 把 4 只 `TP_CSI_*` 钉在 `y=55.300` (与真板逐位相同) ⇒ 这一项同构 ✔; ★但 ISS-447 已登记「沙盒读数带乐观偏差」(臂板少 `C_VBUS_GND` + `VBUS_5V_CHG`) ⇒ **B02 必须与布局修正同批落** ★[未验·沿用 ISS-447 结论]★ |

---

## B3 · 证据分级

- ★**[实测]** ★全部 rc / md5 / 条数 / 臂读数 (T1·T5·T6·T10·T11·布不动脚数·rip-up 回收数) / 生成器源码行号 / 真板 footprint 坐标 / 板三证 / `advance.py` decisions 0→7 / 各闸读数 ★
- ★**[引用]** ★臂 r 的 rip-up「0/31 + 0/35」取自 `run_arm_trip020t.sh` 的注释 (★本轮未重跑臂 r★) ★
- ★**[推算]** ★「挪 TP 后能否救回 T1」= **未验** (★要沙盒臂跑完才知道·这正是 GY-4 先验一只的理由★) ★; ★「挪 TP 不加趟」= 依「板那一趟本来就要重出投产包」★
- ★**[0数据]** ★结构侧后果 (承载区/骨架/石墨片会不会被顶到) = ISS-429 (mech-lead) 的地界 ★

---

## B4 · 接口取值声明

★**本轮零接口变更** ⇒ 板面 / 网表 / 脚表 / BOM / 真生成器 / 别人的分片 **全部零改动**; 只新增两份 md + 自己分片 7 条 need。

---

## B5 · 未决项与卡点

1. ★**几何让位 4 条 (GY-1~GY-4) 等老板一句** ⇒ 不拍 ⇒ 下一臂还是同一个形状 (v/w/x 三连已证)
2. ★**CL-1 (ISS-097 验证分离)** ⇒ owner=verify_by=boss ⇒ **只有老板能解**
3. ★**CL-2 (ISS-116 验签)** ⇒ 等老板过目总表形态
4. ★**BUY-1 (ISS-156 三件外购件)** ⇒ 12-08 已单独提请, 本轮并进同一页
5. ★**ISS-449 本体逾期** (due 12-05) ⇒ 就是「板那一趟」; `check_pcb_nets` rc=1 / `chain_gate` rc=1 = 它的本体 ⇒ **不许单独擦**
6. ★**结构侧 ISS-429** ⇒ 挪 TP 的位置选择缺一条约束 ⇒ ★**拍 GY-1 时建议同时派 mech-lead 补这条** ★
7. ★**臂 r 的 rip-up 读数本轮未复跑** ⇒ 若下一轮要拿臂 r 当基线做 A/B, 建议同批重跑一次臂 r 取终值 ★

---

## B6 · 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ① 臂 w/x/v/r 读数 (四把尺子 + 布不动脚 + rip-up)
for a in r v w x; do echo "=== $a ==="; \
  grep -aE "T1 ·|T5 ·|T6 ·|T10 ·|T11 ·" logs/iss449/iss449f1g_trip020$a/00_nohup.out; \
  grep -aE "布不动的脚|RIPUP" logs/iss449/iss449f1g_trip020$a/01_arm_route.log | tail -3; done

# ② 板零改动
md5sum HW/PCB/demo_mainboard.kicad_pcb     # 期望 611b869e13518c3c023fb178f91a0075
stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb   # 期望 4940213 · 2026-11-06 07:07:17

# ③ 几何事实 (main 自己验·不抄 ISS-430)
grep -n "SOM_AREA\|_KO_BOX" state/gen_pcb_netlist_board.py
sed -n '1079,1081p' state/gen_pcb_netlist_board.py
grep -n -B4 '"TP_CSI_CK_N"' HW/PCB/demo_mainboard.kicad_pcb | grep "(at "

# ④ 老板拍板面 (登记前 0 → 登记后 7)
python3 state/advance.py --json | python3 -c "import json,sys;d=json.load(sys.stdin);print('decisions',len(d['decisions']));[print(' -',x['key']) for x in d['decisions']]"

# ⑤ 闸读数
python3 state/merge.py; echo "merge rc=$?"
python3 state/gate_check.py | tail -5; echo "gate rc=$?"
python3 state/decision_truth.py --self-test | tail -3
python3 state/issue_check.py --json | python3 -c "import json,sys;d=json.load(sys.stdin);print('违规',len(d['errors']),'逾期',d['overdue'])"
python3 state/stage_gate.py | tail -3
```

---

## 落盘清单

| 件 | 动作 |
|---|---|
| `DECISION_ASK_2026-12-09_GEOM_YIELD.md` | ★**新建** (一页拍板件 · 7 条)★ |
| `state/fragments/pm.yaml` | ★`needs_from` 74 → 81 (7 条 `to=boss`·走 `frag_write.update_fragment` 原子写)★ |
| 本文件 | 新建 |

★**零写板 · 零改真生成器 · 零改网表/脚表/BOM · 零改别人的分片 · 零外发 · 未替老板拍板 · 未改 PROJECT_TRACKER §0** ★
