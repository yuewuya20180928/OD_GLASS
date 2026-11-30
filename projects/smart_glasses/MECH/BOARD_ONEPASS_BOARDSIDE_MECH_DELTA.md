# MECH · 「板那一趟」板侧 42 条动作清单 ⇄ 结构侧判据的【跨域差集】审计 (ISS-442)

> ★**单**: ISS-442 (owner=mech-lead · 派活 2026-11-30 16:11 · 任务书 `state/dispatch_briefs/ISS-442_mech_boardside_delta.md`)
> ★**性质**: ★**内部活 · MECH 侧 · 纯查证 + 纯分析 + 新建真相页 + 新建机器闸 · 零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · 零挂链 · 零外发** ★
> ★**一句话**: ★**板侧清单今天 (11-30 11:42) 从 33 条长到 42 条, 那 9 条新动作在 MECH/ 目录里命中数 = 0/0/0/0/0/0/0/0/0 ⇒ 结构侧一条都不知道 ⇒ 其中 7 条明确动结构侧的量 (B35/B36/B37/B38/B39/B40/B41) ⇒ 沙盒实测: B37 一落地, C2 闸 T8 + C3 闸 T4/T5 当场判红; B37+B39+B40+B41 一落地, 结构侧 LED 落位规格的四个数全部过期 ⇒ ⇒ 本单交【九条逐条映射 + 18/25 件增减建议 + 三份判据页过期审计 + 一道跨域差集闸】★★
> ★**本单不拍**: ★**板框三选一 (甲 B160×100 / 乙 F30A 60×30) · 那 8 条座体口径 · 18/25 件的增删 · 那 9 条的最终裁定** ★ ⇒ ★**本单只给【建议 + 依据】, 一件不许代拍** ★

★**本单新建的四个文件 (只有这四个)★**:
| 文件 | 是什么 |
|---|---|
| `MECH/BOARD_ONEPASS_BOARDSIDE_MECH_DELTA.md` | ★本页 (真相页) ★ |
| `MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` | ★结构侧「板侧动作认领登记册」 (★豁免的口子·登记制·可审计★) ★ |
| `MECH/check_onepass_boardside_mech_delta.py` | ★机器闸 (T1~T6 + `--selftest`) ★ |
| `HANDOFF/2026-11-30_mech-lead_ISS442_板侧42条⇄结构侧差集.md` | ★交卷页 (B0~B6) ★ |

★**留证**: `logs/iss442/` (★11 份实跑输出 + 2 份沙盒闸输出 + 2 份探针输出★) · 沙盒 `tmp/iss442/` (★项目盘内, 不写 /tmp★)

---

## ★§0 · 题面基线 (★本机实读 · 2026-11-30 · 零抄任何 agent 报告★) ★

### §0.1 · 板侧清单今天 11:42 变了 (★实读 mtime★)

| 件 | 大小 | mtime | 读法 |
|---|---|---|---|
| ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` (★板侧动作清单·42 条★) | 128,637 B | ★**2026-11-30 11:42:52** ★ | `stat -c '%s %y'` |
| ★`HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md` (★板侧动作规格★) | 77,736 B | 2026-11-30 09:57:39 | 同上 |
| ★`state/_iss277_build_preflight.py` (★★上游真源·ITEMS_RAW★★) | 86,326 B | 2026-11-30 11:42 | 同上 |

⇒ ★**板侧清单晚于板侧规格页 1h45m ⇒ 板侧今天早上加过东西, 而结构侧的东西【一件都没跟着动】★★** ★`[实测]`★

### §0.2 · 板侧动作清单的「真源」是谁 (★本单自己拍的★)

★**结论**: ★**上游真源 = 生成器 `state/_iss277_build_preflight.py` 的 `ITEMS_RAW` (★动作的定义在那里★); 盘面载体 = `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的 items JSON (★生成器的产物 ⇒ 板那一趟真正会照着做的清单在那里★)** ★
★**理由**:
1. ★**HW 侧自己就是这么判的** ⇒ `HW/check_onepass_boardside_universe_delta.py` 的 T1 就是读 `PREFLIGHT` 页 (★`HW/check_onepass_boardside_universe_delta.py:39-40` 的 `PREFLIGHT` 常量★), 而 ★**「页 == 生成器产物」这条元不变量由另一道闸守着** ⇒ `HW/check_preflight_regen_idempotent.py` (★钉板闸⑩·C2 判据: 真页 == 生成器沙盒重跑输出, 逐字节★) ★
2. ⇒ ★**本闸两个都读**: ① 载体页 (判差集) ② 生成器 (★**只读 AST 取 id 集合, 绝不 import/执行生成器★**) ⇒ ★**两者 id 集合不一致 ⇒ 判红** (页被手改 / 生成器被改 ⇒ 本闸读数不可信) ★
3. ★**为什么不能只读生成器**: ★**生成器跑一次会重写清单页** (★副作用★) ⇒ 只读 AST 取 id 集合才是零扰动口径 ★

★**清单页 items 实读**: ★**42 条** (`B01_REF_SUFFIX` ~ `B42_Q1Q2_PADNET`) · schema `board-onepass-preflight/v1` · frame `B160x100` ★`[实测]`★

### §0.3 · 那 9 条新动作: 结构侧 0 命中 (★逐条实跑★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
for id in B34_ID_DETECT_ENC B35_LIGHT_5V_SOURCE B36_LED_G_ESCAPE B37_TP_CSI_RELOC \
          B38_SOM_PIN1_SILK B39_LOADSW_UQFN4_LAND B40_FP_5REF_SWAP \
          B41_FP_TPS7A20_FAMILY B42_Q1Q2_PADNET; do
  echo "$id -> MECH 命中数 = $(grep -rF "$id" MECH/ | wc -l)"
done
```
★**实跑输出 (9 行全 0)**: `B34→0 · B35→0 · B36→0 · B37→0 · B38→0 · B39→0 · B40→0 · B41→0 · B42→0` ★`[实测]`★
★**SW 侧同样 9 行全 0** (★`grep -rF <id> SW/`★) ⇒ ★**差集是【双向】的: 板侧多了 9 条, 结构侧 0 记载, SW 侧 0 记载 ⇒ 那天这 9 条【没有任何一侧的判据覆盖它们】★★** ★`[实测]`★

### §0.4 · 结构侧自己那三份判据页的先后 (★实读 mtime★)

| 件 | mtime | 与板侧清单 11:42 的先后 | 能不能知道那 9 条 |
|---|---|---|---|
| ★`MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md` (★25 件补牙齿·ISS-436 交卷★) | ★**2026-11-30 08:01:33** ★ | 早 3h41m | ★**【没可能】** ★ |
| ★`MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` (★座体口径八连问·ISS-439 交卷★) | ★**2026-11-30 12:24:16** ★ | 晚 42 分钟 | ★**【有可能】, 但实读: 该页只提 `B33_PIN_LAND_1P27` (4 处), 那 9 条一条没提** ★ |
| ★`MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` (★18 件同批出 + 25 件验收清单★) | ★**2026-11-23 13:46:36** ★ | 早 7 天 | ★**【没可能】** ★ |
| ★`MECH/BOARD_ONEPASS_PAD_SIZE_COUPLING.md` (★前提量耦合·4 档★) | ★**2026-11-25 00:57:41** ★ | 早 5 天 | ★**【没可能】** ★ |

⇒ ★**这就是跨域差集, 不是 MECH 内部闭环: 板侧多 9 条, 结构侧 0 记载, 而其中至少 4 条明确动结构侧的量★★** ★`[实测]`★

### §0.5 · 结构侧已有的一面基础 (★本单是接上去, 不是重造★)

★**HW 侧已有**: `HW/PCB/BOARD_ONEPASS_BOARDSIDE_ACTION_SPEC.md` (规格) + `HW/check_onepass_boardside_universe_delta.py` (★板侧项全集的【双向】差集闸★) + `HW/check_onepass_veto_to_boardside_gap.py` (否决项 → 板侧动作) + `HW/check_onepass_patch_landing_gate.py` (落地闸) + `HW/check_preflight_regen_idempotent.py` (钉板闸⑩·页 == 生成器)
★**⇒ 缺的就是【跨到 MECH 侧】的那一刀** ★
★**MECH 侧自己已有的三张「板侧动作的表」** (★全是【旧的】或【漏的】★):
| 表 | 位置 | 覆盖 | 问题 |
|---|---|---|---|
| ★**18 件同批出清单** ★ | `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` §3-1 (★L235~L252★) | 结构侧自认的「板那一趟要一起出的件」 | ★**诞生于 11-23 ⇒ 那 9 条它一条都没有** ★ |
| ★**25 件验收清单** ★ | 同上 §3-1 (18 件) + §3-2 (7 件, L254~L263) | 验收判据 | ★**同上; 且它引用的板侧动作 id = 0 个 (§3 审计)** ★ |
| ★**S10 换件清单 25 件** ★ | `MECH/check_onepass_s10_led_spec_sync.py:82-95` (`S10_MECH_REFS`) | ★**换官方 land 的那批件** ★ | ★**它不在 18/25 件清单里 ⇒ 清单漏了** ★ (★见 §2.3★) |

---

## ★§1 · 九条逐条映射表 (★现读读数 + file:line★) ★

★**表头说明**: ★**「现读该量」栏全部是本机实读 (★板面实读 / 既有闸实跑 / 沙盒实跑★), 不是抄题面★; ★**「过期成什么样」栏四档**: ★`仍成立` / `数值已错` / `前提已错` / `需新增件` ★**

| # | 新动作 | 动了哪个结构侧的量 | ★**现读该量** (★本机实读★) | 结构侧哪个既有判据/前提会因此过期 | 过期成什么样 | 依据 (file:line + 实跑读数) |
|:--:|---|---|---|---|---|---|
| 1 | ★`B34_ID_DETECT_ENC` (ISS-427) | ★**电阻阻值 + 网名 + 拓扑 (ID_DETECT_0/1)★** | ★`R_PU_ID0/R_PU_ID1` value=`10k ±1%` pad2=`VDD_3V3_IO`; `R_ID_JMP0/1` = `0Ω (跳线位)` ⇒ 编码只有 2 态; ★**MECH 域 `ID_DETECT` 命中数 = 0**★; ★`R_PU_ID0/R_PU_ID1` ★**在** S10 90 件集合内 (`BOARD_ONEPASS_S10_FP_SWAP_IMPACT.md:447-448`) ⇒ 其 land 变化已由 S10 覆盖★ | ★**无 (结构侧零判据直接依赖这条)★** | ★**仍成立** (不动结构侧任何几何量) | ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` items JSON (`B34` 条) · ★`grep -rF ID_DETECT MECH/` = 0 行★ · `MECH/BOARD_ONEPASS_S10_FP_SWAP_IMPACT.md:447-448` |
| 2 | ★`B35_LIGHT_5V_SOURCE` (ISS-427) | ★**① 板面封装数 +1 (真 5V 源器件) ② `D_ESD_LIGHT` 选型 ⇒ 铜箔外框变 ③ `LIGHT_5V` 走线重画★** | ★`LIGHT_5V` 全网 3 焊盘 (`D_ESD_LIGHT.1 / CONN_CAM.30 / CONN_CAM.31`) + 1 段铜; `D_ESD_LIGHT` value = `ESD 阵列 [待选型]`; ★**`D_ESD_LIGHT` 板面坐标 (89.85, 56.80) 写死在结构侧页里** (`BOARD_PORT_OPENING_S6_FRAME_CALIBER.md:234` · `ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:98`)★; ★**`D_ESD_LIGHT` 不在 S10 90 件集合** (机器块 `set90.refs` 实读) ⇒ 结构侧从没算过它★ | ★**① `MECH/BOARD_ONEPASS_S10_LED_SPEC_SYNC.md` (LED 落位规格·led_space 四个数) ② `MECH/BOARD_ONEPASS_MECH_SYNC.md` 机器块 ③ `MECH/BOARD_PORT_OPENING_S6_FRAME_CALIBER.md` 的 LED 行坐标表** | ★**数值已错** (①三处机器块) ★+ ★**需新增件** (新 5V 源器件的占位要不要进结构侧落位表) | ★`grep -rF D_ESD_LIGHT MECH/` = 4 行 (★`BOARD_PORT_OPENING_S6_FRAME_CALIBER.md:234` / `ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:98` / `tools/check_mech_ref_reachability.py:152,263`★) · ★`MECH/check_onepass_s10_led_spec_sync.py:1003-1009` (障碍集收每一个封装的铜箔外框)★ |
| 3 | ★`B36_LED_G_ESCAPE` (ISS-427) | ★**① `J_SOM_P4` 层分配/过孔 ② `R_LED_G/D_LED_G/R_LED_B/D_LED_B` 落位 ③ `LED_G_D` 段长 93.492727mm 重算★** | ★`J_SOM_P4.pad19` x[31.1000..31.3000] / `pad21` x[30.7000..30.9000] ⇒ 中心距 0.4000 / 边缘净距 0.2000 (= 阈值, 零裕量); ★**结构侧页里写着 `LED_G_D` 段长 93.492727mm 与 `R_LED_G` (5.90, 62.60) / `D_LED_G` (95.55, 56.80) 的坐标** (`ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:98` · `:72`)★ | ★**① `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md` (§1.2/§1.4 的坐标与段长) ② `MECH/BOARD_ONEPASS_S10_LED_SPEC_SYNC.md` (LED 落位规格) ③ `MECH/BOARD_ONEPASS_MECH_SYNC.md` 机器块** | ★**数值已错** (坐标 + 段长) ★+ ★**前提已错** (★「LED_G 逃逸归 hw-lead, 结构侧落位不归我」这个分工前提★ ⇒ 逃逸三选一未拍 ⇒ 结构侧没法算) | ★`MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72,98` · `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:120-124` (★明写「挪 D_LED_G 一根汗毛都解不了这一条 · 归 hw-lead 的逃逸策略」★) · `MECH/check_onepass_s10_led_spec_sync.py:82-95` (`D_LED_G`/`R_LED_G` 都在 S10 换件清单里 ⇒ 落位变 ⇒ 障碍集变) |
| 4 | ★`B37_TP_CSI_RELOC` (ISS-430) | ★**4 只 `TP_CSI_*` 的落位 (现 y=55.30 ⇒ 焊盘带 54.75..55.65) ⇒ 承载区↔TP 净空 + `SOM_AREA` 真源框重叠 + `led_space` 障碍集★** | ★四只坐标 (39.50/44.30/58.70/63.50, 55.30) · 焊盘带 y 54.75..55.65; ★**`SOM_AREA` 真源框 (8,6,68,50) 下沿 y=56.00 ⇒ 与焊盘带重叠 1.25mm** (结构侧 C2 页 §6.1 原话)★; ★**承载区实测下沿 y=54.39 ⇒ 距 TP_CSI_D0_N 净空 0.36 < CRIT 0.60** (C3 页第一断点)★; ★**沙盒实跑 (挪 +1.85mm ⇒ 焊盘带 56.60..57.50)**: ★**C2 闸 T8 红: `cal:SOM_AREA_CONFLICT.overlap_truth_vs_tp` 真相页 1.25 vs 实算 −0.60** ★· ★**C3 闸 T4/T5 红: `bot_gap` 0.36 → 2.21 · `bind_b` 承载区邻近器件净空 → 空 · A 轴基档判决 RED → GREEN** ★· ★**`led_space` 块数 1992 → 1981** ★ | ★**① `MECH/BOARD_ONEPASS_OPTIONC_C2_INNER_LAYER_COST.md` §6.1/§6.2 + 机器块 `cal:SOM_AREA_CONFLICT` ② `MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md` (第一断点 0.36 · Δy 可行性表 · 机器块 `cal:CONCLUSION`/`cal:CONSTRAINT_CROSSCHECK`) ③ `MECH/BOARD_ONEPASS_S10_LED_SPEC_SYNC.md` (led_space 四个数)** | ★**前提已错** (★C3 的「第一断点 = TP_CSI_D0_N ⇒ 可用下移量 0.00 ⇒ C3 全档红」整个结论被推翻★ ⇒ A 轴基档从 RED 变 GREEN) ★+ ★**数值已错** (C2/C3 三处机器块 + led_space 四数) | ★`MECH/BOARD_ONEPASS_OPTIONC_C2_INNER_LAYER_COST.md:242-258` + `:1132-1188` (机器块) · ★`MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md:25,66,101-103,151,157,778` · ★`logs/iss442/iss442_sbx_b37_c2_gate.log` (T8 红) · ★`logs/iss442/iss442_sbx_b37_c3_gate.log` (T4/T5 红) · ★`logs/iss442/iss442_b37_tp_csi_probe.log`★ |
| 5 | ★`B38_SOM_PIN1_SILK` (ISS-354) | ★**4 个 SoM 座的 pin-1 极性标注 (F.SilkS) ⇒ 座体认领句 + 装配工序★** | ★4 个座 F.SilkS 图元数各 = 0 (板面实读); ★**结构侧的 C-SEAT-5 (`J_SOM_P1/J_SOM_P3`) / C-SEAT-6 (`J_SOM_P2/J_SOM_P4`) 认领句里【没有 pin-1 极性这一项】** (实读全文)★; ★**结构侧 18/25 件清单里【没有任何一件】承载「装配标识核验步骤」★ | ★**① `MECH/BOARD_ONEPASS_MECH_CLAIMS.md` C-SEAT-5 / C-SEAT-6 (→ M-07 座体 6 组落位认领句) ② 18/25 件清单 (缺一件「装配标识核验」)★ | ★**需新增件** (★认领句要补 pin-1 极性★ + ★建议新增 1 件「丝印到位后的人工核验步骤」★) ★+ ★**前提已错** (★「座体认领句已经写全了」这个前提★) | ★`MECH/BOARD_ONEPASS_MECH_CLAIMS.md:193` (C-SEAT-5) · `:209` (C-SEAT-6) · ★`MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md:238` (M-07 行)★ · ★`MECH/check_onepass_struct_crosscheck.py` N5 (认领句逐条机判)★ |
| 6 | ★`B39_LOADSW_UQFN4_LAND` (ISS-354) | ★**`U_EN_SW` / `U_PWR_SW` 的 land 几何 (bbox 4.10×5.10 → 0.85×0.75, 4 pad 双排 1.27 → 单排 0.4 pitch)⇒ 铜箔外框 ⇒ `led_space` 障碍集★** | ★板面两只都 pads=4 · bbox 4.10×5.10 · pad 0.60×0.90 双排; ★**铜箔外框实读 = 3.40×4.90** (`U_EN_SW` x[103.40..106.80] y[9.05..13.95] · `U_PWR_SW` x[90.10..93.50] y[27.05..31.95])★; ★**MECH 域 `U_EN_SW` / `U_PWR_SW` 命中数 = 0** ★; ★**两只都不在 S10 90 件集合** (机器块 `set90.refs` 实读) ⇒ 结构侧从没算过它们★ | ★**① `MECH/BOARD_ONEPASS_S10_LED_SPEC_SYNC.md` + `MECH/BOARD_ONEPASS_MECH_SYNC.md` + `MECH/BOARD_PORT_OPENING_S6_FRAME_CALIBER.md` 三处 led_space 机器块 ② S10 换件清单 25 件 (要不要扩)★ | ★**数值已错** (★沙盒实算: 1992/2016/2031/2075 → **1946/1967/1995/2051**★) ★+ ★**需新增件** (★结构侧对这两个位号零判据 ⇒ 若要出装配图/占位清单, 需一条新判据★) | ★`logs/iss442/iss442_led_space_delta_probe.log` (★逐件 bbox 变化 + 四个 sweep 前后对照★) · ★`MECH/check_board_frame_coords.py:995-1009` (`led_space()` 收每一个封装的铜箔外框) · ★`MECH/check_onepass_s10_led_spec_sync.py:82-95` (S10 换件清单)★ |
| 7 | ★`B40_FP_5REF_SWAP` (ISS-354) | ★**5 个 ref 的封装几何 (Q1/Q2→VSON-8 3.3×3.3 · U_BATPROT→WSON-6 1.5×1.5 · U_LDO_S28→X2SON 1.0×1.0 · U_SUPV→SOT-23-6)⇒ 铜箔外框 + courtyard 前提★** | ★板面 5 个 FPID 全为空 (占位封装) · `Q1/Q2` 各 5 pad · `U_BATPROT` 6 pad · `U_LDO_S28` 4 pad · `U_SUPV` 4 pad; ★**铜箔外框实读: Q1/Q2 = 4.34×4.90 · U_BATPROT = 4.34×4.90 · U_LDO_S28 = 3.40×4.90 · U_SUPV = 3.40×4.90**★; ★**MECH 域 `U_BATPROT` / `U_LDO_S28` / `U_SUPV` 命中数 = 0** ★; ★**5 只都不在 S10 90 件集合** ★ | ★**① `MECH/BOARD_ONEPASS_FTS_VS_GENERIC_COURTYARD_DELTA.md` (★ISS-393 已判过的「通用库件 courtyard 当厂件」前提★ ⇒ 这 5 个位号的几何一换, 前提再变) ② 三处 led_space 机器块 ③ S10 换件清单★ | ★**数值已错** (★沙盒实算同 §1-6★) ★+ ★**前提已错** (★courtyard 对照物要重取★) ★+ ★**需新增件** (S10 换件清单要扩) | ★`logs/iss442/iss442_led_space_delta_probe.log` · ★`MECH/BOARD_ONEPASS_FTS_VS_GENERIC_COURTYARD_DELTA.md` + `MECH/check_fts_vs_generic_courtyard_delta.py:36-42` (★本闸只管 `J_DEBUG`/`J_UART` 两件座体★ ⇒ ★**这 5 个位号本来就不在它的射程内★ ⇒ 没人管★) · `MECH/cross_review_check.py:555` (★已按 `U_LDO*` 前缀读这 7 只★)★ |
| 8 | ★`B41_FP_TPS7A20_FAMILY` (ISS-354) | ★**同族 6 只 TPS7A20 LDO 的封装几何 (→ X2SON/DQN 1.0×1.0)⇒ 铜箔外框 + `cross_review_check` 的 U_LDO 读数★** | ★板面 7 只 `U_LDO_*` 的 FPID 全为空 · pads 数 = `U_LDO_S28` 4 / 其余 6 只 5; ★**铜箔外框实读: 6 只全是 4.34×4.90** ★; ★**6 只都不在 S10 90 件集合** ★; ★**结构侧 `MECH/cross_review_check.py:555` 已经在按 `r["ref"].startswith("U_LDO")` 读它们** ⇒ ★**结构侧【已经】在按 `U_LDO*` 读封装★ | ★**① 三处 led_space 机器块 ② S10 换件清单 ③ `MECH/cross_review_check.py` C-5 (LDO 本地损耗 → 皮肤温度) 的输入面★ | ★**数值已错** (★沙盒实算同 §1-6★) ★+ ★**需新增件** (S10 换件清单要扩) | ★`logs/iss442/iss442_led_space_delta_probe.log` (★6 只逐件 bbox 变化★) · `MECH/cross_review_check.py:446` (读的是 `HW/netlist_v1.csv` ⇒ ★**不是板面封装★ ⇒ C-5 的【功耗】结论不受封装几何影响★ ⇒ 但它的【输入面】在网表侧, 落表那一趟会变★) · ★`MECH/BOARD_ONEPASS_S10_FP_SWAP_IMPACT.md` 机器块 `set90.refs` (6 只均不在)★ |
| 9 | ★`B42_Q1Q2_PADNET` (ISS-354) | ★**`Q1/Q2` 的 pad→net 重排 + 拆 `BAT_GATE` 共网 + 符号补 8 脚 ⇒ 网表/脚表★** | ★`Q1` pad2=`BAT_GATE` / `Q2` pad2=`BAT_GATE` (共网) · `grep -c BAT_GATE HW/netlist_v1.csv` = 1; ★**MECH 域 `BAT_GATE` 命中数 = 0** ★ | ★**无 (结构侧零判据直接依赖这条)★** ★(★`Q1/Q2` 的封装几何变更已由 B40 登记, 不重复计★) | ★**仍成立** (不动结构侧几何量; 落表那一趟归落表) | ★`grep -rF BAT_GATE MECH/` = 0 行 · `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` items JSON (`B42` 条) |

★**§1.5 · ★★那 9 条动不了【硬指标】(★一条重要的负结论·别把它漏了★)★★**

★**问**: ★**B39/B40/B41 换封装 (尤其是 6 只 TPS7A20 LDO) ⇒ 结构侧【功耗 / 皮肤温度】判据会不会变?** ★
★**答 (本机实读)**: ★**不会** ★
| 硬指标 | 谁在判 | 读的是板面封装还是网表? | ★**那 9 条动它吗?** ★ |
|---|---|---|---|
| ★**功耗 (W)** + ★**皮肤温度 (°C)** ★ | ★`MECH/cross_review_check.py` C-5 (★7 只 `U_LDO*` 声明最大电流合计 ⇒ 本地损耗 mW ⇒ 镜腿内 P ⇒ 皮肤侧 vs 43 °C 红线★) | ★**读网表** (`load_netlist()` @ `MECH/cross_review_check.py:446` ⇒ `HW/netlist_v1.csv`)★ ⇒ ★**不读板面封装几何** ★ | ★**不动** ★(★B41 换的是板面 land; C-5 消费的是网表里的 `RAIL_*` 电流声明 ⇒ 除非落表那一趟改了 `U_LDO_*` 的电流声明, 否则数不变★) —— ★**但注意: B42 会动网表 (拆 `BAT_GATE` 共网 + 符号补 8 脚) ⇒ 落表那一趟 C-5 的输入面会变 ⇒ 要重跑一次★** ★`[实测]`(代码) + `[推算]`(因果) ★ |
| ★**镜腿/镜脚厚度 (mm)** ★ | ★结构侧 `CRIT 0.60` / `cavity_req 4.50` / 板厚档位 (C2 的 7 档) ★ | ★**板厚/板框** (★`MECH/check_board_frame_coords.py` 的 `EDGE_KEEPOUT 0.80` / `MECH/BOARD_GEOM_30MM.md` §1★) ★ | ★**不动** (★那 9 条都不改板厚与板框★) —— ★**但 C2/C3 两页的【结论】会因 B37 翻面 (A 轴基档 RED→GREEN) ⇒ 结论变, 厚度数不变★** ★`[实测]`(沙盒) ★ |
| ★**FCCSP 球间距 (pitch)** ★ | — | — | ★**本单不涉及** —— ★**B36 说的 0.40 mm 是 `J_SOM_P4` 排针的【针距】, 不是 FCCSP 的球间距; 结构侧的排针 pitch 判据是 B33 (`0.50→1.27`) 那一条, 已认领** ★`[实测]`★ |

★**§1 小结 (★本单的题眼, 一句话★)**:
★**9 条里: ★`B34` / `B42` = 结构侧零影响 (仍成立) · ★`B35`/`B36`/`B37`/`B38`/`B39`/`B40`/`B41` = 7 条结构侧【未裁】⇒ 跨域差集 = 7 条 ⇒ 本单新建的闸现在 rc=1 并逐条点名这 7 条★★** ★`[实测]`★

---

## ★§2 · 结构侧那 18/25 件要不要增减 (★建议 + 依据·一件不代拍★) ★

### §2.1 · 18/25 件清单的实况 (★现读★)

| 件 | 位置 | 条数 |
|---|---|---|
| ★**18 件同批出** ★ | `MECH/BOARD_FRAME_FREEZE_DECISION_PACK.md` §3-1 (★L235~L252★) | M-01 · M-02 · M-03 · M-04 · M-05 · M-05b · M-06 · M-07 · M-08 · M-09 · M-10 · M-11 · M-12 · M-13 · M-14 · M-15 · M-16 · M-17 |
| ★**7 件可后置** ★ | 同上 §3-2 (★L254~L263★) | M-18 · M-19 · M-20 · M-21 · M-22 · M-23 · M-24 |
| ★**合计** ★ | — | ★**25 件** ★ |

### §2.2 · 逐条判: 那 9 条【要不要结构侧新增一件同批出的件 / 要不要作废某件 / 结构侧有没有完全没料到的】★

| 新动作 | ① 要不要**新增**一件同批出的件 | ② 要不要**作废**某件 | ③ 结构侧**完全没料到**的 |
|---|---|---|---|
| `B34_ID_DETECT_ENC` | ★**否** (阻值/网名 ⇒ 不动几何) ★ | ★否** ★ | ★否** ★ |
| `B35_LIGHT_5V_SOURCE` | ★**建议新增 1 件** (★「板面 +1 封装 (5V 源器件) + `D_ESD_LIGHT` 选型后的铜箔外框登记」★ ⇒ ★**`D_ESD_LIGHT` 不在 S10 90 件集合, 结构侧从没算过它★**) ★ | ★否** ★ | ★**是**: ★**结构侧从没算过 `D_ESD_LIGHT` 的铜箔外框对 LED 落位带的影响** ★ |
| `B36_LED_G_ESCAPE` | ★**建议新增 1 件** (★「LED_G 逃逸落地后 `R_LED_G`/`D_LED_G` 落位 + `LED_G_D` 段长的结构侧重出」★ ⇒ 现有 `ONETRIP_D_LED_G_PLACEMENT_CALIBER.md` 里的 93.492727mm 与坐标作废) ★ | ★否** ★ | ★**是**: ★**结构侧把「LED_G 逃逸不归我」写成了分工前提, 而逃逸方式一变, 落位就要重出** ★ |
| `B37_TP_CSI_RELOC` | ★**建议新增 1 件** (★「C2 §6.1/§6.2 + C3 第一断点与 Δy 表 + 三处 led_space 机器块 随 TP 挪位同批重出」★ ⇒ ★**这三份页【不在 18/25 件清单里】⇒ 清单漏了★**) ★ | ★否** ★ | ★**是** (★沙盒已证: C3 的 A 轴基档判决会从 RED 翻成 GREEN★ ⇒ 这不是数字漂移, 是【结论翻面】★) |
| `B38_SOM_PIN1_SILK` | ★**建议新增 1 件** (★「装配标识核验步骤 (4 个 SoM 座 pin-1 丝印 + 40 颗 DNP 标记的到位核验)」★ ⇒ 与 `B17_DNP_43` 合并成一件最省) ★ | ★否** ★ | ★**是** (★结构侧 25 件里【没有一件】承载装配标识核验★) |
| `B39_LOADSW_UQFN4_LAND` | ★**建议新增 1 件** (★「`U_EN_SW`/`U_PWR_SW` 换 UQFN-4 后的结构侧占位/装配判据」★ ⇒ ★**结构侧对这两个位号 0 命中 ⇒ 没有任何判据可跟★**) ★ | ★否** ★ | ★**是** (★bbox 4.10×5.10 → 0.85×0.75 ⇒ 铜箔外框从 3.40×4.90 缩到 0.85×0.75, ★**障碍集变了, 而结构侧的 LED 落位规格只认"换过的 25 件"★**) ★ |
| `B40_FP_5REF_SWAP` | ★**建议扩件 (不是新增件)** ★: ★**S10 换件清单 25 → 30 件** (加 `Q1/Q2/U_BATPROT/U_LDO_S28/U_SUPV`) ★ | ★否** ★ | ★**是** (★ISS-393 判过的「通用库件 courtyard 当厂件」前提, ★**对这 5 个位号从来没成立过 (那页只管 J_DEBUG/J_UART 两件座体)★** ⇒ 换了真封装后谁来判? 没人★) |
| `B41_FP_TPS7A20_FAMILY` | ★**建议扩件**: ★**S10 换件清单 30 → 36 件** (加 6 只 TPS7A20) ★ | ★否** ★ | ★**是** (★6 只 LDO 的铜箔外框从 4.34×4.90 缩到 1.00×1.00 ⇒ ★**障碍集变了 6 处, 结构侧的 LED 落位规格一条没重算★**) ★ |
| `B42_Q1Q2_PADNET` | ★**否** (网表/脚表) ★ | ★否** ★ | ★否** ★ |

★**★②「有没有哪条让结构侧某件的判据作废」—— 本单的答案: ★没有一条建议作废那 25 件里的任何一件★** ★
★**★③「结构侧今天完全没料到的」—— 本单的答案: ★5 条 (B35/B36/B38/B39/B40+B41 合计 6 条中的 5 类), 全部落在【几何/落位】面上, 全部可以在板那一趟之前用一次结构侧重算解决, 代价是【同批多出 3~4 件结构侧产出 + 4 份页重出】★** ★

### §2.3 · ★★18/25 件清单本身【已经漏了】三份结构侧真源级页 (★这条与那 9 条无关, 是本单顺带查出来的★)★★

★**实读 mtime 对照** ★`[实测]`★:

| 结构侧页 | mtime | 在 18/25 件清单里? |
|---|---|---|
| ★`MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md` ★ | ★**2026-11-30 00:39** ★ | ★**不在** ★ |
| ★`MECH/BOARD_ONEPASS_OPTIONC_C2_INNER_LAYER_COST.md` ★ | ★**2026-11-30 02:58** ★ | ★**不在** ★ |
| ★`MECH/BOARD_ONEPASS_S10_LED_SPEC_SYNC.md` ★ | ★**2026-11-23 18:34** ★ | ★**不在** ★ (★比清单页晚 5 小时★) |
| ★`MECH/BOARD_ONEPASS_S10_FP_SWAP_IMPACT.md` (★S10 换件 25 件清单★) ★ | 2026-11-23 17:24 | ★**不在** ★ |

⇒ ★**建议 (给 main, 不代拍)**: ★**把这 4 件补进 18/25 件清单** ⇒ ★**建议新增 1 件 `M-25`「板那一趟后结构侧四份几何/落位页同批重出 (C2 / C3 / S10 LED 规格 / S10 换件影响)」+ 建议扩 S10 换件清单 25 → 36 件** ★
★**理由**: ★**这 4 份页的机器块都是【页内写死 + 实算对拍】型 ⇒ 板一改就红 ⇒ 而它们不在那趟的收尾清单里 ⇒ 板那一趟做完, 结构侧仍然红 ⇒ 【板改第二次】的路重新打开★★** ★

### §2.4 · 建议汇总 (★只给建议, 件数由 main 拍★)

| 建议 | 类型 | 依据 | 代价 (估) |
|---|---|---|---|
| ★**M-25**「C2 / C3 / S10 LED 规格 / S10 换件影响 四份页随板同批重出」 ★ | ★**新增 1 件** ★ | §2.3 + §1-4/§1-6 沙盒实测 | ★低 (4 份页追加式订正, 4 道既有闸自己会指路) ★ |
| ★**M-26**「S10 换件清单 25 → 36 件 (加 B39 的 2 只 + B40 的 5 只 + B41 的 6 只)」 ★ | ★**扩件 (既有件的内容变更)** ★ | §1-6/§1-7/§1-8 + `set90.refs` 实读 | ★低 (只是多换 11 只官方 land) ★ |
| ★**M-27**「装配标识核验步骤 (SoM 座 pin-1 丝印 + 40 颗 DNP 标记) + C-SEAT-5/6 认领句补 pin-1 极性」 ★ | ★**新增 1 件** ★ | §1-5 + `MECH/BOARD_ONEPASS_MECH_CLAIMS.md:193,209` | ★低 (一份工序卡 + 认领句两行) ★ |
| ★**M-28**「`U_EN_SW`/`U_PWR_SW` 换 UQFN-4 后的结构侧占位/装配判据」 ★ | ★**新增 1 件** ★ | §1-6 (MECH 域 0 命中) | ★低 ★ |
| ★**M-29**「`LED_G` 逃逸三选一落地后 `R_LED_G`/`D_LED_G` 落位 + `LED_G_D` 段长的结构侧重出」 ★ | ★**新增 1 件** ★ | §1-3 + `ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:72,98` | ★中 (要等逃逸三选一拍完才能算) ★ |
| ★**作废: 0 件** ★ | ★**不建議作废任何一件** ★ | §2.2 ② | — |
| ★**M-16 期望值 41/41 → 52/52** ★ | ★**既有件的期望值更新 (与那 9 条无关·ISS-436 已登记·归 main)** ★ | §3-γ | ★零 (只改清单正文一行) ★ |

★**★拍板建议 (★本单给建议, 不代拍★)**: ★**18/25 → 建议 25 + 4 = 29 件 (新增 M-25/M-26/M-27/M-28/M-29 中的 4 件 + 扩件 1 件)★** ⇒ ★**但「新增几件 / 哪几件并进哪件」是 main 的地界 ⇒ 本单只给上面的逐条依据★★**

---

## ★§3 · 结构侧那三份判据页的过期审计 (★α/β/γ 三条·逐条现读★) ★

### §3-α · `MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md` (★08:01 的 25 件补牙齿页★)

★**实读**: ★**该页引用的板侧动作 id = 0 个** (★`grep -oE '\bB[0-9]{2}_[A-Z0-9_]+' MECH/BOARD_ONEPASS_ACCEPTANCE_CRITERION_TEETH.md` ⇒ 无输出★) ⇒ ★**它引的板面件只有三张真源表**: `HW/BOM_v1.csv` / `HW/netlist_v1.csv` / `HW/netlist_v1_pins.csv` (★各 1 处★) ★`[实测]`★

| 问 | 答 |
|---|---|
| ★**它对板侧的引用【是否】已过期?** ★ | ★**否** —— ★**它对板侧动作的引用面为空 ⇒ 那 9 条不会让它过期★** (★它引的三张表本单零落表 ⇒ md5 逐字未变★) |
| ★**那它会被什么打中?** ★ | ★**它那 25 件里, 有 9 件的验收命令【读板】** ⇒ 板那一趟做完, 这 9 件的期望值要重锚 ⇒ ★**这正是 M-11~M-15 的职责 (已认领)★** —— ★**换句话说: 这份页【早就知道自己会在板那一趟过期】, 它的过期责任已经挂在 M-11~M-15 上, 不是那 9 条带来的★** ★ |
| ★**那 9 件是哪几件?** ★ | ★M-06 / M-07 / M-08 / M-09 / M-10 / M-12 / M-13 / M-15 / M-17 (★验收命令 = `check_onepass_mech_sync.py` / `check_onepass_struct_crosscheck.py` / `board_port_opening_s6_check.py` / `check_board_frame_coords.py` / `jd_y0_feasibility.py` / `pinset2_mech_check.py`★) —— ★**读板实测 (本单逐个 grep `demo_mainboard` 命中数)**: `check_onepass_mech_sync.py` 2 · `check_onepass_struct_crosscheck.py` 1 · `board_port_opening_s6_check.py` 3 · `check_board_frame_coords.py` 6 · `jd_y0_feasibility.py` 4 · `pinset2_mech_check.py` 4 ★ ⇒ ★**这 9 件的验收命令现在全绿 (★rc=0·本单实跑·`logs/iss442/check_*_rc.log`★) ⇒ ★**板那一趟做完它们会红, 那就是 M-11~M-15 的活** ★ |
| ★**剩下那几件为什么不读板?** ★ | ★M-02 / M-03 / M-04 / M-05 / M-05b / M-11 / M-14 / M-16 —— ★**读的是常量/文档/打印包, 不是板面** (★`service_port_check.py` 与 `check_mech_verdict_freshness.py` 的 `demo_mainboard` 命中数 = 0 ⇒ 它们吃的是【帧常量】⇒ 帧一换就红, 板一改不动它们★) ⇒ ★**⇒ 这 25 件里【真正被板面改动直接打中】的只有那 9 件** ★ |
| ★**α 的结论** ★ | ★**该页【不因那 9 条而过期】; 它的过期机制早已挂在 M-11~M-15 上 (板改 ⇒ 重锚) ⇒ 本单不动它** ★ |

### §3-β · `MECH/BOARD_ONEPASS_PAD_SIZE_COUPLING.md` (★前提量表 4 档: P1000 / P1010 / P1110 / P1218★)

★**实读推导链** (★`:25-27` · `:56-61` · `:99-119`★): ★**环宽 = (焊盘 − 钻孔) / 2, 钻孔 = 规划孔 `Ø0.71`** ⇒ ★**7 个数全是 `3.8100 + pad` / `1.2700 + pad` / `(2.5400 − pad)/2` 这类式子** ⇒ ★**整张表只对【1.27mm 排针 THT 焊盘】成立 (它有钻孔, 才有环宽)★** ★`[实测]`★

| 问 | 答 |
|---|---|
| ★**B39 换 land (双排 1.27 → 单排 0.4 pitch UQFN-4) ⇒ 这个前提量表还管不管?** ★ | ★**不管** —— ★**UQFN-4 是 SMD, 没有钻孔 ⇒ 「环宽」这个量对它不存在 ⇒ 推导链不适用 ⇒ 把它塞进 P1000~P1218 任何一档都是错档★** ★`[推算]`(推导链读数) + `[实测]`(公式原文) ★ |
| ★**那 B39 要不要把前提量表扩一档?** ★ | ★**不要扩** (★扩了是错档★) ⇒ ★**真正该补的是一句【适用范围声明】**: ★**「本表只管 1.27mm 排针 THT 焊盘; SMD land (UQFN-4 / VSON-8 / WSON-6 / X2SON / SOT-23-6) 不在本表管辖 ⇒ 其判据是【land 尺寸 vs 实物封装 + 最小间距】, 另立」★** —— ★**否则下一个读的人会把 B39 当成"要扩一档" ⇒ 去动这张已签收页 ⇒ 违反"板只改一次"的同批纪律** ★ |
| ★**β 的结论** ★ | ★**该页【数值仍然成立】(它算的是 1.27 排针那一族, B39 不碰它) ⇒ 建议只补一句适用范围声明 (★已签收页 ⇒ 改法归 main★), 不扩档** ★ |

### §3-γ · `MECH/check_onepass_acceptance_teeth_fix.py` (★★现在 rc=1 = 按设计红★★)

★**本单实跑的逐字红项** (★`logs/iss442/check_onepass_acceptance_teeth_fix_rc.log`★) ★`[实测]`★:

| 红项 | 逐字内容 | ★**根因是不是「板侧动作变了」?** ★ |
|---|---|---|
| ★**T1c** ★ | ★**8 件 (M-02, M-18, M-19, M-20, M-21, M-22, M-23, M-24) 没有 L1 值层机判判据** ★ | ★**不是** —— ★**这 8 件全是【实物/回填】类 (打印件实物 / 治具实物 / 实测回填) ⇒ 根因 = 【实测还没发生】⇒ 结构侧自己没补 (等打印执行方/装配批)★** ★ |
| ★**T1d** ★ | ★**L2 回填位也补不上 (7 处具体原因: M-02/M-19/M-20/M-22/M-24「现树没有回填槽」· M-18「M-PRINT 回填位仍标未测」· M-21「填没填没有机器标记」· M-23「M-PRINT/M-FIT 仍 kind=推算, M-WEIGHT 无条目」)★** ★ | ★**不是** —— ★**同上, 且逐条原因全是「回填槽/机器标记还没建」, 没有一条提到板侧动作★** ★ |
| ★**T3** ★ | ★**M-16 期望值过期: 清单写 41/41 · 实跑现值 52/52** ★ | ★**不是** —— ★**`MECH/print/verify_pack_revb.py` 全文不读板 (★`grep -n 'demo_mainboard\|kicad_pcb\|pcbnew' MECH/print/verify_pack_revb.py` ⇒ 无输出★) ⇒ 它验的是【打印包 STL ↔ 规格】的一致性 ⇒ 41→52 是★**打印包 Rev B 改版**★带来的 ⇒ 根因 = 结构侧清单没跟上打印包改版 ⇒ 与板侧 9 条无关★** ★ |
| ★**T2** (★任务书没点, 本单补一条★) ★ | ★**4 件恒真断言仍在 (M-03 / M-04 / M-09 / M-15)** ★ | ★**不是** —— ★**这 4 件的根因是【它们各自的脚本 stdout 仍会印判红、但 rc 恒 0】⇒ 结构侧自己没改脚本★** ★ |

★**★γ 的结论 (★本单正面回答任务书的那一问★)**:
★**T1c / T1d / T3 三条红里, 【没有一条】的根因是「板侧动作变了」; 三条全是结构侧自己的账没平。★**
★**⇒ ⇒ 那 9 条【既不会修好 T1c/T1d/T3, 也不会让它们更红】⇒ ⇒ 本单【不碰那道闸】(它按设计红, 红的是现状) ⇒ 本单也不把它改绿、也不把它改得更红★**
★**★但有一条【潜在耦合】必须点名 (★否则下一单会踩★)★**: ★**若 B37/B39/B40/B41 落地 ⇒ 结构侧要重出 `BOARD_ONEPASS_S10_LED_SPEC_SYNC.md` / `BOARD_ONEPASS_MECH_SYNC.md` / `BOARD_PORT_OPENING_S6_FRAME_CALIBER.md` 三份页 ⇒ 而这三份页的机器块正是 `MECH/check_onepass_s10_led_spec_sync.py` 的 L1/L3 判据 ⇒ 那道闸会红 —— ★但那【不是】 T1c/T1d/T3 这三条红 ⇒ 是另一道闸 (`check_onepass_s10_led_spec_sync.py`) 的红, 归 M-25/M-26 那两件新建议管★** ★`[实测]`(闸的 L1/L3 判据原文) + `[推算]`(与那 9 条的因果)★

---

## ★§4 · 跨域差集闸 `MECH/check_onepass_boardside_mech_delta.py` (★本单最值钱的交付物★) ★

### §4.1 · 它守什么 (★六条判据逐条★)

| 判据 | 内容 | 现状 |
|---|---|---|
| ★**T1** ★ | ★**跨域差集**: 读板侧动作清单 (★载体页 items JSON + 生成器 `ITEMS_RAW` 的 id 集合, 两者逐条对拍★) ⇒ 与结构侧登记册求差集 ⇒ ★**未认领 (pending) / 漏登记 / 过期登记 ⇒ 判红并逐条点名**★ | ★**rc=1 · 点名 7 条** ★ |
| ★**T2** ★ | ★**反向用例**: 在板侧清单里加一条动作 ⇒ 闸必须当场判红并点名它 (★证明它真在读盘面, 不是写死的清单★) | ★**--selftest R2 ✔** ★ |
| ★**T3** ★ | ★**fail-closed**: 板侧清单页 / 登记册 / 生成器 / 板文件 / 门禁链 任一读不到 ⇒ 判红 (不许「没读到就当过」)★ | ★**--selftest R3/R4/R5 ✔** ★ |
| ★**T4** ★ | ★**零写板自证**: 板三证 (md5 `611b869e…` / size 4940213 / mtime_ns 1793920037362193413) + 三张真源表 md5 前后逐字未变 ★ | ★**✔** ★ |
| ★**T5** ★ | ★**零挂链自证**: `grep check_onepass_boardside_mech_delta state/gate_check.py` = 0 ★ | ★**✔** ★ |
| ★**T6** ★ | ★**登记册自守**: 每条登记必须【理由非空 + 来源单号非空 + 证据指针非空】; ★**每条登记绑定 `bound_sha1 = sha1(id|source_iss|title)` ⇒ 板侧改了标题/来源单 ⇒ 那条登记自动过期 ⇒ 判红**★; ★**不许把全部板侧动作都豁免 (空壳豁免 ⇒ 判红)★** | ★**--selftest R6/R7/R8/R9 ✔** ★ |

### §4.2 · 结构侧登记册 `MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` (★豁免的口子·登记制·可审计★)

| 字段 | 含义 |
|---|---|
| `status` | ★**`claimed`** (结构侧已有判据覆盖·理由栏给判据载体 file:line) / ★**`exempt`** (已审·不动结构侧几何量·理由 + 证据指针) / ★**`pending`** (★结构侧未裁 ⇒ 闸红并点名★) ★ |
| `reason` | ★**非空必填** (T6 判红) ★ |
| `evidence` | ★**非空必填** (file:line 指针) ★ |
| `source_iss` | ★**非空必填** (来源单号) ★ |
| `bound_sha1` | ★**sha1(id\|source_iss\|title)** ⇒ ★**板侧改一个字 ⇒ 这条登记自动过期 ⇒ 闸判红 ⇒ 强制复审 (★这是「不许空壳豁免」的机械保证★)** ★ |

★**谁来维护**: ★**mech-lead (结构侧)** ⇒ ★**板侧加一条 ⇒ 结构侧要么在登记册里把它裁成 claimed/exempt, 要么它就一直是 pending ⇒ 闸就一直红 ⇒ ★**这条「要么认领要么显式豁免」的强制, 是本闸的全部价值** ★
★**现状计数**: ★**42 条 = claimed 18 + exempt 17 + pending 7** ★`[实测]`★

### §4.3 · 用法

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 MECH/check_onepass_boardside_mech_delta.py --selftest   # rc=0 · 末行 ALL TESTS PASS
python3 MECH/check_onepass_boardside_mech_delta.py                # rc=1 (★现状有差集⇒红的是现状★) · 逐条点名
```
★**env 覆盖 (给反向用例/沙盒用)**: `MECHBM_PREFLIGHT` / `MECHBM_REGISTRY` / `MECHBM_GENERATOR` / `MECHBM_PCB` / `MECHBM_GATECHECK` ★
★**零挂链**: ★**本闸【故意不挂进 `state/gate_check.py`]** ⇒ ★**挂链是 main 的地界 (★ISS-388 的教训: 零挂链的闸 = 没人跑的闸★) ⇒ 本单把「挂不挂」作为一条建议交 main (★见 §5★)★** ★

### §4.4 · 它与既有闸的关系 (★不重复造★)

| 既有闸 | 守的是什么 | 本闸的关系 |
|---|---|---|
| ★`HW/check_onepass_boardside_universe_delta.py` ★ | ★**HW 侧自己那 42 条之间】的双向差集** ★ | ★**本闸是它缺的另一半: 跨到 MECH 侧** ★ |
| ★`HW/check_onepass_veto_to_boardside_gap.py` ★ | 否决项 → 板侧动作 | ★**方向相反 (HW 域内)★ ⇒ 不重复** ★ |
| ★`HW/check_preflight_regen_idempotent.py` (钉板闸⑩) ★ | ★**页 == 生成器产物 (逐字节)** ★ | ★**本闸只做 id 集合对拍 (轻量) ⇒ 不重复, 且本闸不依赖它跑** ★ |
| ★`MECH/check_onepass_s10_led_spec_sync.py` ★ | ★**换官方 land 后 LED 落位规格同趟重算** ★ | ★**本闸【在它之前】: 板侧加一条没被结构侧认领的动作 ⇒ 本闸先红 ⇒ 不用等 S10 那道闸红才发现** ★ |

---

## ★§5 · 给 main 的决策输入 (★本单只给输入, 不代拍★) ★

★**★① 板框三选一 (甲 B160×100 / 乙 F30A 60×30) —— 本单【不代拍】★★**
★**本单给的那条输入**: ★**B37 (TP_CSI 挪位) 会改 C3 页的「第一断点」⇒ 而 C3 页正是【甲/乙两轴的 SOM 下移可行性】那一页 ⇒ ⇒ 老板拍框之前, ★**C3 的可行性表用的是 11-30 00:39 之前那个 TP_CSI 落位算的** ⇒ ⇒ 建议【拍框的输入里加一条: C3 页在 B37 落地后要重出, 重出前它的 Δy 表只是旧基线】⇒ ★**这不影响甲/乙哪个更优 (两轴一起变)★** ★`[推算]`★

★**★② 那 8 条座体口径 —— 本单【不代拍】★★**
★**本单给的那条输入**: ★**B38 (pin-1 丝印) 要落进 C-SEAT-5 / C-SEAT-6 的认领句 ⇒ ⇒ 【座体口径八连问】里至少要加一问: 「SoM 座的 pin-1 极性以谁为准 (板面丝印 / 认领句 / 厂件图)」★ ⇒ ⇒ 这是一条【新问】, 不改已拍的 8 条 ★** ★`[实测]`(认领句无 pin-1 极性项) + `[推算]`★

★**★③ 18/25 件的增减 —— 建议见 §2.4 (新增 4 件 + 扩件 1 件 + 作废 0 件)★** ★

★**★④ 本闸挂不挂链 —— 建议 main 挂 (★但这是 main 的机制地界★)★★**
★**理由**: ★**ISS-388 的教训「零挂链的闸 = 没人跑的闸」★ + ★**本闸【现在就是红的】(7 条 pending) ⇒ 挂上去会让门禁链当场红 ⇒ ⇒ ★**建议: ★【先由 main 决定那 7 条怎么裁 (认领/豁免/新增件), 裁完闸转绿了再挂】★★ ⇒ ★**本单不挂, 也不许别人替我挂★ (T5 自证会红)★** ★

★**★⑤ 本单【没做】什么 (★交 main 决定要不要派下一单★)★★**
| # | 缺口 | 为什么本单不做 | 建议 |
|---|---|---|---|
| 1 | ★**那 7 条 pending 的最终裁定 (claimed / exempt / 新增件)★** | ★**判「要不要增删件」是 main 的地界** ★ | ★**main 裁完 ⇒ 结构侧把登记册改掉 ⇒ 本闸自己转绿** ★ |
| 2 | ★**B35 的 5V 源器件选型 / B36 的逃逸三选一 / B39~B41 的最终 OPN★** | ★**都是【老板/主】的选型活, 本单不代拍** ★ | ★**落表那一趟的前置** ★ |
| 3 | ★**三份页 (C2 / C3 / S10 LED 规格) 的追加式订正★** | ★**本单零改既有页正文** ★ | ★**派给结构侧下一单 (板那一趟的 S9 换基线那一步)★** ★ |
| 4 | ★**C3 页的 A 轴基档判决可能从 RED 翻成 GREEN ⇒ 要不要重跑整个 C3 结论并重交页★** | ★**要等 B37 真正落地才有新数** ★ | ★**板那一趟同批** ★ |
| 5 | ★**`MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION_PACKET.md` 里加「SoM 座 pin-1 极性以谁为准」这一问★** | ★**本单零改既有页正文** ★ | ★**建议 main 或下一单加** ★ |

---

## ★§6 · 证据分级 (★逐条标★) ★

| 证据 | 等级 | 出处 / 复现命令 |
|---|---|---|
| ★板侧清单 42 条 (含 B34~B42 九条原文)★ | ★**`[实测]`** ★ | `python3` 解析 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的 items JSON (★schema `board-onepass-preflight/v1`★) |
| ★9 条 id 在 `MECH/` 命中数 = 0/0/0/0/0/0/0/0/0★ | ★**`[实测]`** ★ | `for id in …; do grep -rF "$id" MECH/ \| wc -l; done` |
| ★9 条 id 在 `SW/` 命中数同为 0★ | ★**`[实测]`** ★ | 同上 (`SW/`) |
| ★各页 mtime (板侧清单 11:42:52 / 牙齿页 08:01:33 / 座体八连问 12:24:16 / 冻结包 11-23 13:46 / 前提量耦合 11-25 00:57)★ | ★**`[实测]`** ★ | `stat -c '%n %y %s' …` |
| ★板三证 (md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime_ns 1793920037362193413)★ | ★**`[实测]`** ★ | `md5sum HW/PCB/demo_mainboard.kicad_pcb` + `os.stat` |
| ★三张真源表 md5 (netlist `6aee500e…` / pins `9174309d…` / BOM `5b999399…`)★ | ★**`[实测]`** ★ | `md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv` |
| ★**B37 沙盒: C2 闸 T8 红 (overlap 1.25 → −0.60)★** | ★**`[实测]`** ★ | `logs/iss442/iss442_sbx_b37_c2_gate.log` (★沙盒 `tmp/iss442/sbx_b37_c2`★) |
| ★**B37 沙盒: C3 闸 T4/T5 红 (bot_gap 0.36 → 2.21 · A 轴基档 RED → GREEN)★** | ★**`[实测]`** ★ | `logs/iss442/iss442_sbx_b37_c3_gate.log` (★沙盒 `tmp/iss442/sbx_b37`★) |
| ★**B37 沙盒: led_space 块数 1992 → 1981 (clr 0.0)★** | ★**`[实测]`** ★ | `logs/iss442/iss442_b37_tp_csi_probe.log` |
| ★**B39/B40/B41 沙盒: led_space 1992/2016/2031/2075 → 1946/1967/1995/2051 (★按真封装 land 尺寸替换铜箔外框的模拟★)★** | ★**`[推算]`** (★机制 `[实测]`·数值 `[推算]`★) ★ | `logs/iss442/iss442_led_space_delta_probe.log` ★(★注意: 模拟用的是【封装体尺寸】当铜箔外框, 真 land 的 pad 分布不同 ⇒ 绝对值会变, 方向与量级不变★) ★ |
| ★`led_space()` 收每一个封装的铜箔外框当障碍 (机制)★ | ★**`[实测]`** ★ | `MECH/check_board_frame_coords.py:1003-1009` |
| ★S10 LED 规格页现值 1992/2016/2031/2075 与实算逐位一致 (⇒ 机制成立)★ | ★**`[实测]`** ★ | `MECH/BOARD_ONEPASS_S10_LED_SPEC_SYNC.md:100-103` + `MECH/check_onepass_s10_led_spec_sync.py` (★现 rc=0★) |
| ★13 只 ref (B39+B40+B41) 与 `D_ESD_LIGHT` 均**不在** S10 90 件集合★ | ★**`[实测]`** ★ | 解析 `MECH/BOARD_ONEPASS_S10_FP_SWAP_IMPACT.md` 的机器块 `set90.refs` |
| ★结构侧 `U_EN_SW` / `U_PWR_SW` / `U_BATPROT` / `U_LDO_S28` / `U_SUPV` / `BAT_GATE` / `ID_DETECT` 命中数 = 0★ | ★**`[实测]`** ★ | `grep -rF <ref> MECH/ \| wc -l` |
| ★`MECH/cross_review_check.py` 已按 `U_LDO*` 前缀读这 7 只 (但读的是**网表**, 不是板面封装)★ | ★**`[实测]`** ★ | `MECH/cross_review_check.py:446,555` |
| ★`MECH/check_onepass_acceptance_teeth_fix.py` 三条红的逐字内容 (T1c / T1d / T3)★ | ★**`[实测]`** ★ | `logs/iss442/check_onepass_acceptance_teeth_fix_rc.log` |
| ★`MECH/print/verify_pack_revb.py` **不读板** ⇒ M-16 的 41→52 与板侧无关★ | ★**`[实测]`** ★ | `grep -n 'demo_mainboard\|kicad_pcb\|pcbnew' MECH/print/verify_pack_revb.py` ⇒ 无输出 |
| ★`MECH/BOARD_ONEPASS_PAD_SIZE_COUPLING.md` 的推导链只含钻孔 (⇒ 不适用 SMD)★ | ★**`[实测]`** ★ | 该页 `:25-27` · `:56-61` · `:99-119` |
| ★C-SEAT-5 / C-SEAT-6 认领句里**没有** pin-1 极性项★ | ★**`[实测]`** ★ | `MECH/BOARD_ONEPASS_MECH_CLAIMS.md:193,209` |
| ★C3 页的第一断点 0.36 与 C2 页的 1.25 重叠 (现状值)★ | ★**`[实测]`** ★ | `MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md:25,151` · `MECH/BOARD_ONEPASS_OPTIONC_C2_INNER_LAYER_COST.md:249` |
| ★「B37 会让 C3 的 A 轴基档判决从 RED 翻成 GREEN」的含义外推★ | ★**`[推算]`** ★ | 沙盒实算 (★bot_gap 0.36→2.21·bind_b 清空·A_dy+0_t0.80 vb RED→GREEN★) + C3 页 §4 的判决口径 |
| ★**18/25 件清单该增几件 / 哪几件并哪件 / 挂不挂链 / 拍不拍框** ★ | ★**不代拍** ★ | 本单只给 §2.4 / §5 的建议与依据 |
| ★**板厂 / 原厂 / 供应商的外部数据 (B39~B41 的 OPN 真封装尺寸、5V 源器件选型)★** | ★**`[0数据]`** ★ | ★**本单不外发 (老板 2026-11-11 19:31 + 2026-11-12 02:02 政策) ⇒ 缺口一律自己网上查/按题面原文引用; 查不到的部分标 [0数据] 并写降级方案 (★降级方案 = 用题面给的尺寸做【方向级】推算, 不做绝对值承诺★)** ★ |

---

## ★§7 · 未决项 (★本单解决不了的·逐条交出去★) ★

| # | 未决项 | 要谁答 | 卡住什么 | 证据等级 |
|---|---|---|---|---|
| ★1 ★ | ★**那 7 条 pending (B35/B36/B37/B38/B39/B40/B41) 结构侧最终裁成 claimed / exempt / 新增件★** | ★**main** ★ | ★**跨域差集闸转绿 (⇒ 才谈得上挂链)★** | `[实测]` |
| ★2 ★ | ★**B36 的 LED_G 逃逸三选一 (换层 / 换过孔 / 让 LED_B 改道)★** | ★**老板 + main** ★ | ★**结构侧算不出 LED_G 落位净空 ⇒ M-29 算不了★** | `[实测]` |
| ★3 ★ | ★**B39/B40/B41 的最终 OPN 与封装映射 (TPS22991RAA? TPS7A2028DQNR? TPS3808G01DBVR? CSD16406Q3/BQ2970?)★** | ★**老板** ★ | ★**结构侧算不出真 land ⇒ 沙盒模拟只能用题面尺寸 (绝对值会变)★** | `[0数据]` |
| ★4 ★ | ★**B35 的 5V 源器件选型 + `D_ESD_LIGHT` 的 ESD 阵列选型★** | ★**老板 + main** ★ | ★**结构侧算不出新封装的外框 ⇒ M-25 的这一支算不了★** | `[0数据]` |
| ★5 ★ | ★**本闸挂不挂进 `state/gate_check.py`★** | ★**main (机制地界)★** | ★**挂链后门禁链会因为 7 条 pending 当场红 ⇒ ⇒ 建议先裁完再挂★** | `[实测]` |
| ★6 ★ | ★**M-16 期望值 41/41 → 52/52 改不改、谁改★** | ★**main (ISS-436 已登记·§5-3)★** | ★**T3 会一直红 (★本单不动那道闸·它按设计红★)★** | `[实测]` |
| ★7 ★ | ★**SoM 座 pin-1 极性以谁为准 (板面丝印 / 认领句 / 厂件图) —— 要不要在【座体八连问】里加这一问★** | ★**main** ★ | ★**B38 的 M-27 做不了★** | `[实测]` |
| ★8 ★ | ★**本单【未完成】的部分 (★按纪律先落盘, 剩下的写在这里★)★★** | — | — | — |
| ★8.1 ★ | ★**没有把 7 条 pending 逐条写成【建议的裁定结果】(只给了建议新增件/扩件, 没写「我建议裁成 claimed 还是 exempt」)★★** | ★**main 裁★** | ★**登记册的 status 字段要 main 拍完才能改 ⇒ 本闸保持红★** | `[实测]` |
| ★8.2 ★ | ★**没有为 7 条 pending 各出一份【结构侧重算后的新页】(本单只证明了「会过期」, 没算「新值是多少」)★** | ★**下一单 (板那一趟 S9)★** | ★**要等板面真的改了才算得出 (本单只能用沙盒模拟)★** | `[推算]` |
| ★8.3 ★ | ★**没有把 §2.4 的 5 条建议正式写进 18/25 件清单 (★本单零改既有页正文★)★** | ★**main 拍 + 下一单执行★** | ★**本单只给建议与依据★** | `[实测]` |
| ★8.4 ★ | ★**B35 的「板面 +1 封装」到底落在哪个位置 (结构侧要登记占位)—— 本单没查 (★因为 5V 源器件还没选型, 位置无从谈起★)★** | ★**等选型★** | ★**M-25 的这一支★** | `[0数据]` |

---

★**★本页到此为止。本页不拍板框、不拍座体口径、不拍 18/25 件的增删、不拍那 7 条 pending 的裁定、不改任何既有页正文、不改任何既有闸。★★**
★**★本单新建的只有四个文件: 本页 + 登记册 + 闸 + 交卷页; 落盘位置 `MECH/` 与 `HANDOFF/` 与 `logs/iss442/`; 沙盒在 `tmp/iss442/` (★项目盘内, 不写 /tmp★)。★★**
