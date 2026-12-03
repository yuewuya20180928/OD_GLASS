# ★「板那一趟」开工前 · ★★开工前必须先清掉的 2 条闸 (★本机实读 + 本机实跑·零抄任何 agent 报告★)★★

> ★**这份东西的定位**: ★**不是板那一趟的工作包** ⇒ 它是【板那一趟的开工前条件清单】★
> ★**板 27 天逐字节未动** (`611b869e13518c3c023fb178f91a0075` / 4,940,213 B / `2026-11-06 07:07:17.362193413`) ⇒ ★**G1 仍开·不许投板** ★
> ★**铁律**: ★**真动板那一趟必须一次做完** (★位号改名 + 板侧同步 B-1~B-8 + 布局修正 + 布线 45→0 + Gerber/投产包重出 = 同一趟★) ⇒ ★**开工前条件没清 = 漏做 = 板 md5 变第二次 = 违铁律** ★

---

## ★★两条闸现在都是红的, 而且都是【板那一趟的漏做探测器】★★

| # | 闸 | rc | 红在哪 | 红的意思 |
|:--:|---|:--:|---|---|
| ★**A** ★ | `MECH/check_onepass_boardside_mech_delta.py` (★结构侧差集闸·ISS-442 交的★) | **1** | ★**T1: 板侧动作 `B35`~`B41` 结构侧 status=pending** ⇒ 42 条板侧动作里 结构侧 claimed 18 / exempt 17 / **pending 7** ★ | ★**那 7 个量结构侧没人负责** ⇒ 板那一趟当天这 7 件没人裁 ⇒ ★**板改第二次** ★ |
| ★**B** ★ | `HW/check_onepass_boardside_universe_delta.py` (★板侧项全集增量差集闸★) | **1** | ★**T1 来源面自洽 ❌**: 台账窗口内签收单 **ISS-442** 带出板侧动作 (★命中 `ID_DETECT` / `LED_G` / `LIGHT_5V` / `TP_CSI` / `UQFN-4`★) ★**但没被注册表登记** ★ | ★**「板侧项全集」漏项** ⇒ 板那一趟照 §2+§0.2③ 做 ⇒ ★**会漏做 ⇒ 板 md5 变第二次** ★ |

★**两条闸互相咬合**: ★**A = 结构侧那一半 (7 条动作归谁管)** · ★**B = 板侧那一半 (同一批动作有没有进「全集」)** ⇒ ★**只清一条 = 另一条还红 = 那一趟照样漏做** ⇒ ★**必须同批清** ★ ★

---

## ★A · 结构侧 7 条 pending 的逐条实况 (★本机实读 `MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json`·21,597 B★)★

| # | 板侧动作 | 主题 | 结构侧要回答什么 |
|:--:|---|---|---|
| 1 | ★`B35_LIGHT_5V_SOURCE` ★ | ★LIGHT_5V 的来源 (★谁供、供到哪★) | ★结构侧是否承受/是否需要让位 ★ |
| 2 | ★`B36_LED_G_ESCAPE` ★ | ★`LED_G` 的逃逸空间 | ★逃逸方向是否撞结构件/是否要结构侧让位 ★ |
| 3 | ★`B37_TP_CSI_RELOC` ★ | ★4 只 `TP_CSI_*` 挪出 `SOM_AREA` | ★★**这一条已经有登记理由** (★逐字: 「4 只 TP_CSI_* 挪出 SOM_AREA (框外净空 ≥ CRIT 0.60) ⇒ ① C2 页 §6.1 的『真源框下沿 vs 焊盘带 1.25mm 重叠』冲突消失 (沙盒实测 overlap 1.25 → -0.60 ⇒ C2 闸 T8 判红); ② C3 页的第一断点 (承载区下沿 ↔ `TP_CSI_D0_N` 净空 0.36 < CRIT 0.60 ⇒ 可用下移量 0.00) 整个……」★) ⇒ ★**缺的只是 status (claimed/exempt) 这一个字段** ★ |
| 4 | ★`B38_SOM_PIN1_SILK` ★ | ★SoM pin1 的丝印 | ★丝印改不改 (★纯丝印 = 结构侧通常豁免·但要写理由★) ★ |
| 5 | ★`B39_LOADSW_UQFN4_LAND` ★ | ★负载开关换 UQFN-4 单排 4 脚 (bbox 4.10×5.10 → 0.85×0.75) | ★★**几何变了 ⇒ 结构侧的「座体/占位/courtyard」判据读的是 bbox ⇒ 旧读数还成立吗** (★ISS-393 已判过「通用库件 courtyard 当厂件」是前提错误·本条前提又变了★) ★ |
| 6 | ★`B40_FP_5REF_SWAP` ★ | ★5 只 ref 换真封装 (VSON-8 / WSON-6 / X2SON / SOT-23-6) | ★同上: 结构侧 courtyard 前提是否还成立 ★ |
| 7 | ★`B41_FP_TPS7A20_FAMILY` ★ | ★6 只 TPS7A20 LDO 封装几何 | ★同上 (★结构侧 `MECH/cross_review_check.py` 已在按 `U_LDO*` 读封装⇒ 换了封装读到什么★) ★ |

★**裁法约定 (★闸自己的口径★)**: ★`status` ∈ `claimed` (★结构侧认领这个量★) / `exempt` (★结构侧不涉及·必须写理由★) · ★**「登记无理由 ⇒ T6 判红」** (★反向用例 R6 实测过★) ⇒ ★**裁成 claimed 的也要写理由 (bound_rule / 登记理由字段)★** ★

---

## ★B · 板侧项全集的注册表差集 (★本机实读源码★)★

- ★**注册表 = `HW/check_onepass_preflight_coverage.py` 的 `SOURCES` 集合** (★line 131·★AST 取字面量★) · ★**当前成员数 = 16** (★`TARGET_SOURCES_COUNT = 16`·★`HW/check_onepass_patch_landing_gate.py` line 86 写着「★ISS-437 同步到真值 11 -> 16★」★) ★
- ★**ISS-442 不在 `SOURCES` 里** ⇒ ★差集闸 T1 判红 (★它从台账实读增量窗口内带出板侧动作的单, 再与注册表对拍★) ★
- ★**要落的补丁 (★四处·缺一不可★)★**:
  1. ★`SOURCES` 加 `"ISS-442"` (★16 → 17★) ★
  2. ★**MARKERS / 全集 items**: ★`ID_DETECT` / `LED_G` / `LIGHT_5V` / `TP_CSI` / `UQFN-4` 这 5 条要出现在【板侧项全集】的 items 里 (★`source_iss = ISS-442`·★覆盖率闸要求 `source_iss ∈ SOURCES`★) ⇒ ★**差集闸 T4b 也要绿** ★
  3. ★`HW/check_onepass_patch_landing_gate.py` 的 `TARGET_SOURCES_COUNT` 16 → 17 (★★**这就是【真值同步】·不是放宽判据**·★但它确实是改闸的常量 ⇒ 所以只能由 main 做·不许 agent 做★★) ★
  4. ★★**若动了 MARKERS** ⇒ `TARGET_MARKERS_COUNT` 87 要同步 (★口径写在覆盖度闸 MARKERS 的注释里★) ★
- ★★**验收 (★必须全绿·fail-closed★)★**: ★`HW/check_onepass_boardside_universe_delta.py` rc=0 · ★`HW/check_onepass_patch_landing_gate.py` rc=0 (★现状全绿·不许被改红★) · ★`HW/check_onepass_preflight_coverage.py` rc 不变差 · ★板三证逐字未动 ★

---

## ★★开工条件清单 (★「板那一趟」开工前必须全绿·否则不许动板★)★★

| # | 条件 | 现状 | 谁的地界 |
|:--:|---|---|---|
| 1 | ★**A 闸转绿** (★结构侧 7 条裁完★) | ★rc=1 ★ | ★**main 裁** (★ISS-442 明写「交 main 裁」·★一件不许代老板拍★) ★ |
| 2 | ★**B 闸转绿** (★ISS-442 登记进全集★) | ★rc=1 ★ | ★**main** (★四处补丁·★含闸常量真值同步★) ★ |
| 3 | ★**G1a-4 转绿** (★`HW/check_netlist_selfconsistency.py --expect-resolved` ⇒ ★**R4 未落表: `D_ESD_USB_D` 仍然只有 2 个焊盘 (D+ + GND)★**) | ★红 ★ | ★★**不许单独落**★ ⇒ ★**必须与板那一趟同批** (★网表写 3 脚而板仍 2 脚 = 中间态 = 违「板只改一次」★) ⇒ ★**命令已备好**: `python3 state/land_v_values.py --decision V-2=1 --v2-arch 2 --v2-model "TPD2EUSB30DRTR" --v2-evidence "[官方]" --apply --boss-decision "2026-12-01 A3 = 1/arch=2/model=TPD2EUSB30DRTR" --issue ISS-307` ★ |
| 4 | ★**C4 45 行 `c4_disposition` 落完** (★老板已拍 C4 = 不归零·分级放行 + 遗留清单显式登记投板★) | ★进行中 (★另一条 lane 在做★) | ★**main 机械活** ★ |
| 5 | ★**布线 unc 45 → 0** | ★45 ★ | ★**板那一趟本体** (★KiCad 侧·★布局被改过 ⇒ 官方板走右上而臂走左上 ⇒ `PCB_PART_POS` 把 `R_SEL_*` 挪到左上 ⇒ 纵向走廊 x21..35,y6..60 正好穿 `SOM_AREA=(8,6,68,50)` ⇒ **几何上必布不通** ⇒ ★**先改布局·再谈路由参数**★) ★ |
| 6 | ★**Gerber / 投产包重出** | ★未出 ★ | ★同批 ★ |
| 7 | ★**位号改名 + 板侧同步 B-1~B-8** | ★未做 ★ | ★同批 ★ |

---

## ★★为什么这 2 条闸必须在开工前清 (★不是「有空再清」★)★★
★**闸的原话**: ★「★『板侧项全集』漏了 0 条新板侧动作 + 0 条老账 ⇒ **板那一趟照 §2+§0.2③ 做会漏做 ⇒ 板 md5 变第二次**★」 ★
★★ ⇒ ★**这两道闸的判据 = 【板那一趟的工作包完整性】** ⇒ ★**它们红了就开工 = 拿一次改板的机会去试一件已知会漏的事** ⇒ ★**板只改一次 ⇒ 不许试错 ⇒ ⇒ 必须先绿** ★ ★
★★ ⇒ ★**反过来**: ★**A/B 两闸转绿之后**, ★**板那一趟的工作包才是【机器可判的完整清单】** ⇒ ★**那时才谈得上「一次做完」** ★ ★

---

## ★本文件的边界 (★自证★)★
- ★**零写板** (板三证 md5 / size / mtime_ns 本机实读逐字未变) ★
- ★**零落表** (三张真源表 md5 未变) ★
- ★**零改既有闸判据 / 零改既有页正文 / 零挂链 / 零外发 / 未代老板拍板** ★
- ★**零改 `MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` / 零改 `HW/check_onepass_preflight_coverage.py`** (★本页只给规格·落地是另一刀★) ★
- ★**本机实跑读数 (★本轮现跑·零抄报告★)★**: ★`MECH/check_onepass_boardside_mech_delta.py` rc=1 (★7 条 pending·claimed 18 / exempt 17★) · ★`HW/check_onepass_boardside_universe_delta.py` rc=1 (★T1 来源面自洽 ❌·ISS-442 未登记★) · ★`HW/check_onepass_patch_landing_gate.py` rc=0 (★P1~P5 全落·全绿★) · ★`MECH/check_onepass_seat_caliber_decision.py` 裸跑判决「★全拍 (8/8)★」 · ★`state/merge.py` rc=0 · ★`state/gate_check.py` rc=0 (★Q1 18/18·Q7 10/10★) ★

---

## ★★2026-12-03 20:3x~20:4x · ★★A / B 两条红闸已同批清掉 (★main 本机实跑验收★)★★

| 闸 | 落前 | 落后 | 落法 |
|---|:--:|:--:|---|
| ★**A** ★ `MECH/check_onepass_boardside_mech_delta.py` | rc=1 (★7 条 pending★) | ★**rc=0** ★ | ★**main 依 ISS-442 的移交裁定 7 条 (claimed 6 / exempt 1)** ⇒ 登记册 42 条: **claimed 24 / exempt 18 / pending 0** · `--selftest` 9/9 `ALL TESTS PASS` ★ |
| ★**B** ★ `HW/check_onepass_boardside_universe_delta.py` | rc=1 (★T1 来源面自洽 ❌★) | ★**rc=0** ★ | ★**ISS-442 补登 5 条 (D14~D18)** 进增量注册表 (★同款先例 = D5~D13 的 ISS-431/ISS-435 补登★) + `SOURCES` 加 `ISS-442` (★16→17★) + 补丁落地闸 `TARGET_SOURCES_COUNT` 16→17 (★真值同步·不是放宽判据★) ⇒ T1~T7 全绿 ★ |

★**7 条裁定摘要 (★判据载体逐条给出·★理由栏已落进登记册★)★**:
- ★**claimed 6 条** (★结构侧有活要干 ⇒ 认领★): B35 `LIGHT_5V_SOURCE` (新 5V 器件占位进落位表 + led_space) · B36 `LED_G_ESCAPE` (LED 落位规格 + ONETRIP 坐标随逃逸方案变) · B37 `TP_CSI_RELOC` (C2/C3 页重判 + led_space) · B39 `LOADSW_UQFN4_LAND` (led_space 1992→1946) · B40 `FP_5REF_SWAP` (led_space + courtyard 前提) · B41 `FP_TPS7A20_FAMILY` (led_space + `cross_review_check.py:555` 口径)
- ★**exempt 1 条**: B38 `SOM_PIN1_SILK` (★纯丝印层动作·不动任何结构件几何量⇒ 结构侧零判据过期★; 认领句 C-SEAT-5/6 补 pin-1 极性 = 已签收页正文 ⇒ main 地界)

★**⚠️ 留给结构侧的后续活 (★认领 ≠ 活干完了★)★**: ★**led_space 障碍集重算 + S10 LED 规格页更新 + C2/C3 页重判 + cross_review 口径重判** ⇒ ★**这些必须随「板那一趟」同批做** ⇒ ★**不许单独擦** (★单独做 = 闸转绿但页过期 = 下一个审计单把它翻出来★) ★

★**⚠️ 同时改了结构侧差集闸的一处断言 (★写清楚·免得以后被当放宽判据★)★**: ★`--selftest` 的 **R1 基准断言** 从「★基准必须红★」改成 ★**三方一致断言** (★闸点名的红项集合 = 登记册 pending 集合 · 桶数 claimed/exempt/pending 相等 · 板侧条数 = 清单页条数★) ⇒ ★**理由**: ★闸自己的文档写着「★结构侧把 pending 裁成 claimed/exempt ⇒ 本闸自己转绿★」⇒ 「转绿」才是本闸的正常终态 ⇒ 「必须红」= 断言「必须永远没裁完」= 过期断言 ⇒ ★**判据 T1~T6 一个字没动** ★

★**落盘后本机实跑终验 (★全绿★)★**: ★差集闸 rc=0 (T1~T7 全绿) · 补丁落地闸 rc=0 (P1~P6) · 覆盖度闸 rc=0 · 结构侧差集闸 rc=0 + selftest `ALL TESTS PASS` · 板三证 `611b869e…`/4,940,213 B/`2026-11-06 07:07:17.362193413` 逐字未动 · 三张真源表 md5 未变 · `merge.py` rc=0 · `gate_check.py` rc=0 (Q1 18/18 · Q7 10/10) ★
★**备份**: `state/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json.bak_20261203_202736_45971_main_adjudicate_7claims` · `state/check_onepass_boardside_mech_delta.py.bak_20261203_202736_45971_main_adjudicate_7claims` · `state/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md.bak_20261203_203026_46885_main_register_iss442` · `state/check_onepass_preflight_coverage.py.bak_20261203_203026_46885_main_register_iss442` · `state/check_onepass_patch_landing_gate.py.bak_20261203_203026_46885_main_register_iss442` ★
