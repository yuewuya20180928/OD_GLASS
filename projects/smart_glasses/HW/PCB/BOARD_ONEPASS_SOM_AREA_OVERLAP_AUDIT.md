# BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT · `SOM_AREA` 真源框 × `TP_CSI_*` 焊盘带 打架审计

> ★**派活**: 项目总工 (main) · **执行**: 硬件总工 (hw-lead) · **日期**: 2026-11-30 · **单号**: ISS-430
> ★**本单性质**: 登记 + 纯查证 + 纯分析 ⇒ **排进「板那一趟」的板侧清单** · **不单独动板**
> ★**零写板** · **零落表** · **零改既有闸** · **零改既有页正文** · **零挂链** · **零外发** · **不代拍** · **不自签 `state/issue_log.yaml`**

---

## §0 · 一句话结论

> ★★**这 1.25 mm 不是「铜压焊盘」, 也不是「真源框画大了」—— 是【真源框下沿 56.00 与焊盘带 54.75..55.65 的【口径错位】+ 落位算法把 4 只 TP 放进了 SoM 承载区内部】; 板面铜零冲突 (`kicad-cli` DRC `violations=0`), 但 4 只 CSI 差分测试点被压在 SoM 模块正下方 ⇒ 打样探针够不到 ⇒ 属【布局/可达性缺陷】, 必须并进「板那一趟」, 不能只改真源框。** ★★

★**三句话拆开 (★机器读数见 §1★)**:

| # | 命题 | 机器读数 | 判定 |
|---|---|---|---|
| ① | 「板面上真的有一块铜压在 `TP_CSI_*` 焊盘带里」 | `kicad-cli pcb drc` = **violations 0** · unconnected 45 · 同层(F.Cu)异网铜最近净空 **0.4250 mm** (阈值 0.20) | ★**不成立** ★ |
| ② | 「纯真源框画大了」 | `SOM_AREA` 真源 = `(8.0, 6.0, 68.0, 50.0)` ⇒ 框 `x[8..76] y[6..56]`; 与 `HW/PCB/som_btb_params.json` 的 `soM_size=[68,50]` / `som_origin=[8,6]` **逐字一致** ⇒ 框**没画大** | ★**不成立** ★ |
| ③ | 那到底是什么 | **① 口径错位**: `56.00 − 54.75 = 1.25` 算的是【框下沿到带上沿】, 不是【重叠深度】—— 实占带上沿→下沿 = **0.90 mm**, 带下沿距框下沿 = **0.35 mm** ⇒ ★**带的 100% 都在框内**, 1.25 mm 这个数本身不是重叠量★ **② 真缺陷**: 生成器 TP 落位候选表 (`state/gen_pcb_netlist_board.py:1080`) 的 12 个偏移里, 4 只 `TP_CSI_*` **全部命中 `(+0.0,−3.2)`** ⇒ 落到 `y=55.30` ⇒ **焊盘带整条落在 SoM 承载区框内**, 距 `J_SOM_P2` 真铜排下沿 **0.360 mm** | ★**成立 (真缺陷在板面侧·不是真源侧)★** |

★**⇒ 落到「修哪一边」的答案 (★一行数各一条·§2·拍不拍是 boss 的★)**:

| 修法 | 一行代价 | 我的建议 (★不代拍★) |
|---|---|---|
| ★① 改真源框 `SOM_AREA`★ | **改 1 行 `:97`; 板面改动 0; 但 `SOM_AREA` 在生成器里只喂 `:1120` 解包 + `:1138-1139` 画 F.Fab 上边 ⇒ 改 `h` 对板面零效果; 且与 `som_btb_params.json` 的 `soM_size=[68,50]` 打架 ⇒ 承载区不再覆盖真实模块 ⇒ 后续结构判据全错** | ★**否决**★ —— 它把【真缺陷】藏起来而不是修掉, 且会污染下游全部承载区判据 |
| ★② 改板面 (把 4 只 TP 挪出承载区)★ | **改 1 处生成器落位逻辑 + 重跑 S6 ⇒ 板 md5 变 1 次 ⇒ Gerber/钻孔/CPL/装配/3D/D356 全套重出 (★那一趟本来就要重出 ⇒ 不加趟★); 3 个已布铜网要重布 (CK_P 229 段 / CK_N 198 段 / D0_P 165 段) + `TP_CSI_D0_N` 本就在 45 断点里; 合法空位已算出: 距伙伴最近 **1.50 mm** (框外)**★** | ★**建议 (待 boss 拍)★** |
| ★③ 两个都不改 (记成已知偏差)★ | **0 板改 0 产物改; 代价 = 4 个 CSI 差分测试点被 SoM 模块盖住 ⇒ 打样阶段探针够不到 ⇒ CSI 差分对调试能力丧失; + 与 `J_SOM_P2` 真铜 0.360 mm (DRC 合法但 < 项目自用 0.60 结构净空); + 框下沿余量只剩 0.350 mm** | ★**兜底项 (仅当 boss 否决 ② 且接受丧失 CSI 调试能力)★** |

---

## §1 · 实读证据 (★本机现读·零抄任何 agent 报告★)

### §1-1 · 源文件与三证

| 项 | 值 | 取法 |
|---|---|---|
| 板文件 | `HW/PCB/demo_mainboard.kicad_pcb` | ★**只读**★ |
| 板三证 (收工前复核) | md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` / mtime `2026-11-06 07:07:17.362193413` | ★逐字未变★ |
| 读板工具 | KiCad **10.0.8** (`bash state/pcbnew_py.sh <script>`) | 载入 `tmp/iss430/board_copy_readonly.kicad_pcb` ★**沙盒副本, 零 SaveBoard 到真板**★ |
| DRC 工具 | `bash state/kicad.sh pcb drc` (kicad-cli 10.0.8) | 跑 `tmp/iss430/drc_copy.kicad_pcb` ★**副本**★ |

### §1-2 · 真源框 (★现读, 不抄任何报告★)

```
state/gen_pcb_netlist_board.py:97
  SOM_AREA = (8.0, 6.0, 68.0, 50.0)   # SOM 承载区 x,y,w,h
  ⇒ 框 = x[8.00 .. 76.00]  y[6.00 .. 56.00]  (下沿 y = 56.00)
```

★**交叉验证 (★第二真源·不冲突★)**:

```
HW/PCB/som_btb_params.json
  "soM_size":    [68.0, 50.0]        ← 与 SOM_AREA 的 w/h 逐字一致
  "som_origin":  [8.0, 6.0]          ← 与 SOM_AREA 的 x/y 逐字一致
  "soM_holes":   [[2,2],[66,2],[2,48],[66,48]]  (SoM 原点系 ⇒ 板面 x 10..74 / y 8..54)
  "carrier_board_size": [160.0, 100.0]  ← 与板 160×100 一致
```

⇒ ★**`SOM_AREA` 框 = FET3572-C 模块真实占位 (68×50 @ 原点 8,6), 不是画大了**★

★**板面上 `SOM_AREA` 派生图元 = 只有 1 条 (★只有上边!★)**:

```
HW/PCB/demo_mainboard.kicad_pcb:23741-23748
  (gr_line
    (start 8 6)
    (end 76 6)
    (stroke (width 0.1) (type default))
    (layer "F.Fab")
  )
```

★`y∈[55,57]` 的 `gr_` 图元 = **0 条** ⇒ ★**板面上根本没有 "y=56.00" 这条边**★ (生成器 `:1134-1139` 只画上边一条, 注释逐字「★**只作装配参考, 不是铜**★」)

### §1-3 · `TP_CSI_*` 焊盘 (★pcbnew 现读·绝对坐标★)

| 位号 | footprint at | 焊盘绝对坐标 | 焊盘尺寸 | 层 | 网名 | 绝对焊盘盒 |
|---|---|---|---|---|---|---|
| `TP_CSI_CK_P` | (39.50, 55.30) | (39.700, 55.200) | 0.180 × 0.900 | F.Cu / F.Mask / F.Paste | `CSI_D0_CK_P` | x[39.610..39.790] y[**54.750..55.650**] |
| `TP_CSI_CK_N` | (44.30, 55.30) | (44.500, 55.200) | 0.180 × 0.900 | F.Cu / F.Mask / F.Paste | `CSI_D0_CK_N` | x[44.410..44.590] y[**54.750..55.650**] |
| `TP_CSI_D0_P` | (58.70, 55.30) | (58.900, 55.200) | 0.180 × 0.900 | F.Cu / F.Mask / F.Paste | `CSI_D0_D0_P` | x[58.810..58.990] y[**54.750..55.650**] |
| `TP_CSI_D0_N` | (63.50, 55.30) | (63.700, 55.200) | 0.180 × 0.900 | F.Cu / F.Mask / F.Paste | `CSI_D0_D0_N` | x[63.610..63.790] y[**54.750..55.650**] |

⇒ ★**带并集 = x[39.610..63.790] y[54.750..55.650] (高 0.900 mm) —— 与 ISS-426 逐字引用的 "焊盘带 (54.75..55.65)" 完全吻合** ★

★**文本级行号锚 (★纯 python 解析·不依赖 pcbnew★)★**:

| 图元 | 行号 |
|---|---|
| `TP_CSI_D0_P` footprint 块起始 | **L1293** (`property "Reference" "TP_CSI_D0_P"`), 块头 `(at 58.7 55.3)` |
| `TP_CSI_CK_N` footprint 块起始 | **L2419** (`property "Reference" "TP_CSI_CK_N"`), 块头 `(at 44.3 55.3)` |
| `TP_CSI_D0_N` footprint 块起始 | **L2518** (`property "Reference" "TP_CSI_D0_N"`), 块头 `(at 63.5 55.3)` |
| `TP_CSI_CK_P` footprint 块起始 | **L22063** (`property "Reference" "TP_CSI_CK_P"`), 块头 `(at 39.5 55.3)` |
| `SOM_AREA` 派生 `gr_line (8,6)-(76,6)` | **L23741-23748** |

### §1-4 · 口径纠正: 「1.25 mm」不是重叠深度 (★三种口径逐条算★)

| 口径 | 算式 | 值 | 含义 |
|---|---|---|---|
| ★**A (ISS-426 原写法)**★ | 框下沿 56.00 − 带上沿 54.75 | **1.250 mm** | ★**这是【框下沿到带上沿】的跨度, 不是重叠深度**★ |
| ★**B (真实包含)**★ | 带上沿 54.75 → 框下沿 56.00 的跨度 = 1.250; 其中带高 = 55.65 − 54.75 = **0.900** | **100% 的带在框内** (0.900 / 1.250 = 72% 的口径A跨度是带本身) | ★带整条落在框内, 只剩 0.350 mm 到框下沿★ |
| ★**C (净空)**★ | 框下沿 56.00 − 带下沿 55.65 | **0.350 mm** | ★框下沿在带【下方】(板坐标 y 越大越下)⇒ 不是「压上去」, 是「框还差 0.35 mm 才到底」★ |
| ★**D (真铜障碍)**★ | `J_SOM_P2` 焊盘排下沿 = 排心 54.040 + 焊盘长 0.700/2 = **54.390**; 带上沿 54.75 − 54.390 | **0.360 mm** | ★**这才是真正挨着的东西**★ —— 4 只 TP 中 2 只 (`D0_P`/`D0_N`) 与 `J_SOM_P2` 真铜排只差 0.360 mm ★ |

⇒ ★**"重叠 1.25 mm" 这句话在几何上不成立 (没有部分重叠, 是全包含); 真正该盯的数是 0.360 mm (对 `J_SOM_P2` 真铜) 和 0.350 mm (到框下沿)** ★

### §1-5 · 板面铜面实况 (★判 "有没有铜压焊盘" ★)

**逐层铜元素计数 (★落在带区 x[39.61..63.79] y[54.75..55.65] 内★)**:

| 层 | 元素数 | 网名 |
|---|---|---|
| **F.Cu** | **49 段 track** | `CSI_D0_CK_N` / `CSI_D0_CK_N_SRC` / `CSI_D0_CK_P` / `CSI_D0_D0_P` / `RESET_N_SOC` |
| In2.Cu | 75 段 track | `CSI_D0_D1_P_SRC` / `DSI_D0_D3_N` / `DSI_D0_D3_P` / `I2C_B_SDA` / `UART_TX` |
| In4.Cu | 82 段 track | `CSI_D0_D0_P` / `CSI_MCLK_SRC` / `I2C_A_SCL` / `I2C_A_SDA` / `KEY_VOL_P` / `LED_B` |
| In6.Cu | 3 段 track | `LED_B` |
| B.Cu / In1.Cu / In3.Cu / In5.Cu | zone (GND, 全板铺) | `GND` |
| via (全层) | 2 个 | `CSI_D0_D0_P` / `LED_B` |

★**F.Cu 在该 x 带【没有 zone】★** —— 板面唯一的 F.Cu zone 是 `RAIL_DEMO_5V`, bbox = x[12.40..144.90] **y[0.20..13.39]** (板顶那条), 离本带十万八千里 ⇒ ★**"一块铜压在焊盘带里" 在 F.Cu 上无实体** ★

**逐焊盘同层(F.Cu)异网铜净空 (★DRC clearance 阈值 0.20 mm★)**:

| 焊盘 | 最近异网铜 | 净空 | 判定 |
|---|---|---|---|
| `TP_CSI_D0_N.pad1` | track `VDD_1V8_IO` | **0.4250 mm** | ★PASS★ |
| `TP_CSI_D0_P.pad1` | track `VDD_1V8_IO` | **0.4637 mm** | ★PASS★ |
| `TP_CSI_CK_P.pad1` | track `CSI_D0_CK_N_SRC` | **0.5350 mm** | ★PASS★ |
| `TP_CSI_CK_N.pad1` | track `RESET_N_SOC` | **0.8720 mm** | ★PASS★ |
| `TP_CSI_D0_P.pad1` | pad `J_SOM_P2.pad52` | **0.3600 mm** | ★PASS (但 ★< 项目自用 0.60 结构净空★)★ |
| `TP_CSI_D0_N.pad1` | pad `J_SOM_P2.pad28` | **0.3600 mm** | ★PASS (同上)★ |

**`kicad-cli pcb drc --severity-all` (★沙盒副本·全严重度★)**:

```
Found 0 violations
Found 45 unconnected items
Saved DRC Report to tmp/iss430/drc_report.json
  → violations = 0 ; unconnected_items = 45 ; schematic_parity = 0
```

⇒ ★**板面铜零冲突: "铜压焊盘" 不成立** ★

### §1-6 · 根因 (★生成器落位逻辑·逐条复现★)

**生成器 TP 落位候选表 (★逐字抄 `state/gen_pcb_netlist_board.py:1080-1083★)`**:

```python
for (ox, oy) in ((3.2, 0), (-3.2, 0), (0, 3.2), (0, -3.2),
                 (3.2, 3.2), (3.2, -3.2), (-3.2, 3.2), (-3.2, -3.2),
                 (5.0, 0), (0, 5.0), (-5.0, 0), (0, -5.0)):
```

**落位判据只有两条 (★同段源码逐字★)**:
1. **器件间碰撞**: `abs(ix-nx) < (ih+w)/2 + 0.8` 且 `abs(iy-ny) < (ih+h)/2 + 0.8`
2. **禁放框 `_KO_BOX`**: `:1026` `_KO_BOX = []` · `:1028` 仅当 `MOVE_AREA` 非 None 才入 (默认 None) · `:1035` `_KO_BOX.extend(KEEPOUT_BOXES)` 而 `KEEPOUT_BOXES` 来自 env `PCB_KEEPOUT` ★**默认空**★
   ⇒ ★**`_KO_BOX` 实际为空 ⇒ `SOM_AREA` 从来不是 TP 落位的禁放框** ★

**复现 (★本机按上述判据跑 4 只 TP 的 12 个候选·结果与板面逐位吻合★)**:

| TP | 伙伴件 (同网) | 候选 1 `(3.2,0)` | 候选 2 `(-3.2,0)` | 候选 3 `(0,3.2)` | ★候选 4 `(0,-3.2)`★ | 板面实况 |
|---|---|---|---|---|---|---|
| `TP_CSI_CK_P` | `C_AC_CSI_D0_CK_P` @(39.50, 58.50) | ✗ `C_AC_CSI_D0_CK_N` | ✗ `CONN_LIGHT` | ✗ `CONN_LIGHT` | ★✓ (39.50, **55.30**) ★ | **(39.50, 55.30)** ★命中候选 4★ |
| `TP_CSI_CK_N` | `C_AC_CSI_D0_CK_N` @(44.30, 58.50) | ✗ `C_AC_CSI_D0_D1_P` | ✗ `C_AC_CSI_D0_CK_P` | ✗ `R_PU_I2CA_SDA` | ★✓ (44.30, **55.30**) ★ | **(44.30, 55.30)** ★命中候选 4★ |
| `TP_CSI_D0_P` | `C_AC_CSI_D0_D0_P` @(58.70, 58.50) | ✗ `C_AC_CSI_D0_D0_N` | ✗ `C_AC_CSI_D0_D1_N` | ✗ `C_KEY_VP` | ★✓ (58.70, **55.30**) ★ | **(58.70, 55.30)** ★命中候选 4★ |
| `TP_CSI_D0_N` | `C_AC_CSI_D0_D0_N` @(63.50, 58.50) | ✗ `R_LED_B` | ✗ `C_AC_CSI_D0_D0_P` | ✗ `SW_KEY_VP` | ★✓ (63.50, **55.30**) ★ | **(63.50, 55.30)** ★命中候选 4★ |

★**★时序补充 (★为什么候选 4 在生成器里能过, 复现时必须排除座才能对上★)**:
`state/gen_pcb_netlist_board.py` 里 TP 落位循环在 **:1043-1115**, 而 4 个 SoM 座 `J_SOM_P1..P4` 由 **`add_som_connectors()` 在 :1146** 才画出来 ⇒ **TP 落位时 `PLACE_INFO` 里还没有座** ⇒ 复现时若把座算进去, 候选 4 会被 `J_SOM_P2` 挡住而对不上板面 ⇒ ★**排除座后, 4/4 逐位命中, 根因链闭合** ★

**⇒ 根因一句话 (★机器可判★)**:
> ★**`SOM_AREA` 在生成器里对 TP 落位零约束 (不在 `_KO_BOX`), 4 只 `TP_CSI_*` 的候选表第 4 项 `(+0.0, −3.2)` 恰好是唯一一个既不撞器件又落在 SoM 承载区内的位置 ⇒ 落进框内 (y=55.30, 距框下沿 0.70 mm) ⇒ 板面零铜冲突, 但 TP 被压在 SoM 模块正下方。** ★

### §1-7 · 落位后果的物理确认 (★板面几何自证★)

- `SOM_AREA` 框内 (x[8..76] y[6..56]) 的器件位号 (★pcbnew 现读·逐焊盘中心在框内★): `J_SOM_P1` `J_SOM_P2` `J_SOM_P3` `J_SOM_P4` `TP_CSI_CK_N` `TP_CSI_CK_P` `TP_CSI_D0_N` `TP_CSI_D0_P` `TP_DSI_D3_P` `TP_ID` `TP_PG_VCORE`
- ★**4 只 `TP_CSI_*` 是【唯一落在框内、又不在 SoM 座上、又是高速差分测试点】的一组** ★
- 另 3 只 (`TP_DSI_D3_P` / `TP_ID` / `TP_PG_VCORE`) 落在框内但 x = 75.81..75.99 ⇒ ★**紧贴框右沿 x=76.00, 距框边 0.010 mm** ★ (⇒ 框右沿同样吃紧, 但这 3 只不在本单范围 (ISS-426 只点了 `TP_CSI_*`), 一并登记待 main 裁)
- `TP_CSI_D0_N` 的自身网 `CSI_D0_D0_N` **零铜** (未布) ⇒ ★它本就在 45 条 unconnected 里 ⇒ 挪位几乎零额外代价★

### §1-8 · 合法空位搜索 (★为修法 ② 备料·焊盘级判据·guard 0.8mm★)

★搜索范围 = 伙伴件周围 ±12 × 12 mm, 步长 0.5 mm, 判据 = ① 不撞 `SOM_AREA` 框 ② 不撞任何器件焊盘 (含 guard 0.8)★

| TP | 框外最近合法位 | 离伙伴距离 | 备注 |
|---|---|---|---|
| `TP_CSI_CK_P` | **(38.00, 58.50)** (或 (39.50, 57.00) / (39.50, 60.00)) | **1.50 mm** | ★框外 (y>56)★ |
| `TP_CSI_CK_N` | **(42.80, 58.50)** (或 (44.30, 57.00) / (44.30, 60.00)) | **1.50 mm** | 同上 |
| `TP_CSI_D0_P` | **(57.20, 58.50)** (或 (58.70, 57.00) / (58.70, 60.00)) | **1.50 mm** | 同上 |
| `TP_CSI_D0_N` | **(62.00, 58.50)** (或 (63.50, 57.00) / (63.50, 60.00)) | **1.50 mm** | 同上 |

⇒ ★**框外有位, 不必把 TP 甩到 x≥92 的"其余区"** ★ (若只把 `SOM_AREA` 加进 `_KO_BOX` 而不改候选表, 12 个候选会全灭 ⇒ TP 被甩到 `x>=92` ⇒ 引线从 3.20 mm 拉长到 **28.5~52.5 mm** ⇒ ★这是必须避开的坑★)

---

## §2 · 三个修法的代价对照 (★各一行数 + 副作用★)

| 修法 | 板面改动 | 产物改动 | 副作用 / 风险 | 一行代价 |
|---|---|---|---|---|
| ★**① 改真源框 `SOM_AREA`** | **0** (改 `:97` 一个数) | **0** | ★**① `SOM_AREA` 在生成器里只喂 `:1120` 解包 + `:1138-1139` 画 F.Fab 上边 ⇒ 改 `h` 对板面零效果, 重跑生成器板面不变 ⇒ 改完这条打架【依然在】★ ★**② 与 `HW/PCB/som_btb_params.json` 的 `soM_size=[68,50]` / `som_origin=[8,6]` 逐字打架 ⇒ 承载区不再覆盖真实模块 ⇒ 后续所有结构/承载判据 (ISS-425 / ISS-429 / C1~C4) 全部失真★ ★**③ 等于把板面缺陷改写成真源缺陷 ⇒ 掩盖问题★** | **1 行源码; 板 0 改; 产物 0 改; 但真源被改小 ⇒ 承载区不再覆盖真实模块 ⇒ 下游判据全错** |
| ★**② 改板面 (挪 4 只 TP)** | **4 个 footprint 位置** (`TP_CSI_CK_P` `TP_CSI_CK_N` `TP_CSI_D0_P` `TP_CSI_D0_N`) | **板 md5 变 1 次 ⇒ Gerber 32 + 钻孔 4 + CPL 1 + 装配 3 + 3D 1 + D356 + `MANIFEST.md5` 全套重出** (★投产包 73 + 清单 1 = 74 文件★) | ★**① 重布 3 个已布铜网: `CSI_D0_CK_P` 229 段 / `CSI_D0_CK_N` 198 段 / `CSI_D0_D0_P` 165 段; `CSI_D0_D0_N` 未布 ⇒ 本就在 45 断点里 ⇒ 挪它几乎零代价★ ★**② 改法要选对: 只加 `_KO_BOX` ⇒ 12 候选全灭 ⇒ 引线拉长到 28.5~52.5 mm ⇒ 必须同时扩候选表或用 `PCB_PART_POS` 钉位 (合法空位已算好, 离伙伴 1.50 mm)★ ★**③ 生成器时序: 座在 `:1146` 才画 ⇒ 判据若要卡座, 须显式用 `SOM_AREA` 或把座提前算入★** | **板 md5 变 1 次 + 全套投产包重出; 但「板只改一次」那一趟本来就要重出 ⇒ 并进去【不加趟】; 引线仍 1.50 mm 级 (不拉长)** |
| ★**③ 两个都不改 (记成已知偏差)** | **0** | **0** | ★**① 4 个 CSI 差分测试点 (CK_P / CK_N / D0_P / D0_N) 位于 SoM 模块投影正下方 (框内 0.35 mm) ⇒ 打样阶段探针够不到 ⇒ CSI 差分对调试能力丧失★ ★**② 与 `J_SOM_P2` 真铜排 0.360 mm (DRC 合法, 但 < 项目自用 0.60 结构净空)★ ★**③ 框下沿余量仅 0.350 mm ⇒ SoM 装配公差/叠层误差无余量★ ★**④ 真相页与板面继续互相矛盾 ⇒ 下一轮审计还会再撞一次★** | **0 板改 0 产物改; 代价 = 丧失 CSI 差分对现场调试能力 + 0.360 mm 结构余量 + 真源↔板面继续矛盾** |

★**★成本对照一句话 (★给老板选方案用★)**:
> **① = 1 行源码但【什么都没修好】且【污染下游全部承载区判据】; ② = 板 md5 变 1 次 + 全套投产包重出 (但那一趟本来就要重出 ⇒ 不加趟) + 3 个网重布, 是【真修】; ③ = 0 改动, 代价是【丧失 4 个 CSI 差分测试点的现场可达性】+ 0.360 mm 结构余量。**

---

## §3 · 落进「板那一趟」时要改哪几件产物的清单 (★只列清单·不执行·不改板★)

> ★**本单【不许】改 `state/gen_pcb_netlist_board.py` 的 `SOM_AREA` (★那 = 动板 = 硬红线★) ⇒ 以下全部是「逐字改法建议 + 会动到哪几件产物」, 落到板面要等「板那一趟」** ★

### §3-1 · 板侧动作 (★建议并进同一趟·★建议是我的, 拍不拍由 main/boss★)**

| # | 板侧动作 | 改哪个真源 / 哪一行 | 板面影响 | 备注 |
|---|---|---|---|---|
| ★**P-1**★ | ★**把 `SOM_AREA` 加进 TP 落位的禁放框**★ | `state/gen_pcb_netlist_board.py:1035` 附近 (★`_KO_BOX.extend(KEEPOUT_BOXES)` 之后★) ⇒ ★**加一行 `_KO_BOX.append((sx, sy, sx+sw, sy+sh))`, 并把 `sx,sy,sw,sh = SOM_AREA` 的解包提前到 TP 落位之前 (现解包在 `:1120`, 落位在 `:1043-1115` ⇒ 顺序要倒过来)★ | 4 只 TP 强制出框 | ★**必须同时扩候选表** (见 P-2), 否则 12 候选全灭 |
| ★**P-2**★ | ★**扩 TP 落位候选表 (加框外候选)**★ | `:1080-1083` 候选表 ⇒ ★**追加 `(0, +3.2)` 已在表内; 需追加 `(±1.5, 0)` / `(0, +1.5)` 等半格候选, 或直接用 `PCB_PART_POS` 钉位★** | 只影响 TP 落位 | ★**已算出合法空位 (§1-8) ⇒ 离伙伴 1.50 mm, 引线不拉长★ |
| ★**P-3**★ | ★**钉位 (可选, 与 P-1/P-2 二选一或叠加)**★ | `PCB_PART_POS` env (`:161` 逐字用法: `REF:x,y[,rot]` · ★**x,y = 封装原点 = pad1 位置**★) ⇒ ★**`TP_CSI_CK_P:39.50,57.00` / `TP_CSI_CK_N:44.30,57.00` / `TP_CSI_D0_P:58.70,57.00` / `TP_CSI_D0_N:63.50,57.00`** (★离伙伴 1.50 mm, y=57.00 在框外 1.00 mm★) | 4 只 TP 位置固定 | ★**注意 `:165` 的语义: x,y = 封装原点 = pad1 位置 ⇒ 板面 pad1 落在 (39.50, 57.00) ⇒ 焊盘盒 y[56.55..57.45] ⇒ 距框下沿 0.55 mm★** |
| ★**P-4**★ | ★**挪 TP 后重布 3 个网**★ | 布线段 (★`CSI_D0_CK_P` / `CSI_D0_CK_N` / `CSI_D0_D0_P` 三网★) | 3 网重布 | ★`CSI_D0_D0_N` 本就未布 ⇒ 无额外代价 |
| ★**P-5**★ | ★**顺带登记 (不在本单范围·待 main 裁)**★ | ★**框右沿 x=76.00 处的 3 只 TP (`TP_DSI_D3_P` / `TP_ID` / `TP_PG_VCORE`, 焊盘右沿 x=75.990 ⇒ 距框边 0.010 mm) 是否也要挪**★ | 待定 | ★**ISS-426 只点了 `TP_CSI_*` ⇒ 本单只登记, 不代裁★ |

### §3-2 · 会动到的产物清单 (★逐件·★板那一趟才产生★)

| 产物 | 动否 | 说明 |
|---|---|---|
| `HW/PCB/demo_mainboard.kicad_pcb` | ★**动**★ | 4 个 footprint 位置 + 3 网重布 ⇒ ★**md5 变 1 次 (★板只改一次铁律: 变更次数 ≤ 1★)**★ |
| `HW/PCB/demo_mainboard.kicad_pro` | ★**动**★ | 随板重出 |
| `HW/PCB/gerbers/*` (Gerber **32** 个) | ★**动**★ | S10 重出 |
| `HW/PCB/production/` 钻孔 (**4**) / CPL (**1**) / 装配 (**3**) / 3D (**1**) / D356 | ★**动**★ | S10 重出 |
| `HW/PCB/production/MANIFEST.md5` | ★**动**★ | ★`BOARD_MD5` 必须 == S6 重出后的板 md5 (★`HW/PCB/BOARD_ONEPASS_S10_MANIFEST_SPEC.md` 契约·`HW/check_onepass_s10_manifest.py` M1~M4★)★ |
| 投产包文件总数 | ★**74** (73 + 清单 1) | ★`find HW/PCB/production -type f | wc -l` = 74★ |
| `HW/netlist_v1.csv` / `HW/netlist_v1_pins.csv` / `HW/BOM_v1.csv` | ★**不动**★ | ★挪位不改网表/脚表/BOM ⇒ 三张真源表 md5 应保持 `6aee500e…` / `9174309d…` / `5b999399…`★ |
| `HW/BOM_pseudo_refs_v1.csv` | ★**不动**★ | 同上 |
| `state/gen_pcb_netlist_board.py` | ★**动 (1~2 处)**★ | P-1 / P-2 / P-3 · ★**改的是落位逻辑, 不是 `SOM_AREA` 的值**★ |
| `HW/PCB/BOARD_ONEPASS_MD5_LEDGER.md` | ★**动 (加 1 行)**★ | 板 md5 变更台账 (★现 0 行★) |
| 本页 `HW/PCB/BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT.md` | ★**不动**★ | ★本页只记录真相, 改完不回改 (★零改既有页正文铁律★)★ |
| 新闸 `HW/check_som_area_overlap.py` | ★**不动**★ | ★零挂链 ⇒ 本闸不进 `state/gate_check.py`★ |

### §3-3 · 板那一趟的先后顺序 (★依赖关系·零新增趟★)

```
S6 (重出板: P-1/P-2/P-3 落位 + P-4 重布)  ⇒  S8 (板侧同步 B-1~B-8)  ⇒  S9  ⇒  S10 (Gerber/投产包全套重出)  ⇒  S11 准入  ⇒  S12 留证盖章
   ★P-1/P-2/P-3 必须在 S6 之前定稿 (改生成器落位)★   ★落位一变, B-1~B-8 里凡引用 TP 坐标的都要跟着核★
```

★**⇒ 本项【不额外推迟那一趟】: 它是「板只改一次」那一趟里 S6 之前的一个【落位参数】, 不是一趟新的板改** ★

---

## §4 · 给 main 的问句 (★一件不许代拍★)

| # | 问句 | 我能给的数 (★供 main/boss 选方案★) | 我的建议 (★建议不是拍板★) |
|---|---|---|---|
| ★**Q1**★ | ★**这 1.25 mm 到底是真源框画大还是板面真压 ⇒ 机器读数是什么?** ★ | ★**两个都不成立**: ① 板面真压 = **不成立** (`kicad-cli` DRC `violations=0`, 同层异网铜最近 0.4250 mm > 0.20 阈值, F.Cu 在该带无 zone); ② 真源框画大 = **不成立** (`SOM_AREA` 与 `som_btb_params.json` 的 `soM_size=[68,50]`/`som_origin=[8,6]` 逐字一致); ③ ★**真读数 = "1.25" 是口径错位** (56.00−54.75 = 框下沿到带上沿, 真实带高 0.90 mm, 带整条在框内, 距框下沿 0.35 mm) + "4 只 TP 落在承载区内部" (距 `J_SOM_P2` 真铜 0.360 mm)★ ★**根因 = 生成器 TP 落位候选表第 4 项 `(+0.0,−3.2)` + `SOM_AREA` 不在 `_KO_BOX` (4/4 逐位复现命中)★** | ★**判它是【板面布局缺陷】, 不是【真源缺陷】⇒ 修法 ② (挪板) 而不是 ① (改框)★** |
| ★**Q2**★ | ★**三个修法 (改真源 / 改板面 / 记成已知偏差) 各自的代价与副作用各是多少?** ★ | ★**① = 1 行源码 / 板 0 改 / 产物 0 改 / 但什么都没修好 + 污染下游承载区判据; ② = 板 md5 变 1 次 + 全套投产包重出 (74 文件) + 3 网重布 (229/198/165 段) + 引线仍 1.50 mm / 那趟本来就要重出 ⇒ 不加趟; ③ = 0 改动 / 代价 = 丧失 4 个 CSI 差分测试点现场可达性 + 0.360 mm 结构余量 + 真源↔板面继续矛盾**★ | ★**建议 ②, 否决 ①, ③ 只作兜底★** |
| ★**Q3**★ | ★**它能不能在「板那一趟」里一并解决 (⇒ 会不会额外推迟那一趟)?** ★ | ★**能, 且不加趟**: 它是「板只改一次」那一趟 S6 之前的一个【落位参数】(改生成器落位逻辑 ⇒ 重跑 S6 ⇒ 板 md5 变 1 次 ⇒ S10 全套照常重出) ⇒ ★**板 md5 变更次数仍是 1 (铁律不破)**★ | ★**并进去, 别单开一趟★** |
| ★**Q4**★ | ★**要不要把 ISS-424/ISS-427 里那几条板侧动作 (5V 源 / `Q_PG` 三根线按写法 A 重画 / `ID_DETECT` 编码网络改 0~1.8V 分压码 / `LED_G` 逃逸策略) 一并写成「板那一趟板侧清单」的同一份真源清单?** ★ | ★**建议: 并** —— 理由: ① 四条全部落在同一批网 (`LIGHT_5V` / `PWR_GOOD` / `ID_DETECT_0` / `ID_DETECT_1` / `LED_G`) 上, 都在 45 条 unconnected 里 ⇒ **改板一趟里一起做, 板 md5 变更次数仍是 1**; ② 若分两趟 ⇒ 板 md5 变 2 次 ⇒ ★**违反「板只改一次」铁律 = 白跑两遍留证链/Gerber/投产包 + 作废两批历史读数**★; ③ `Q_PG` 写法 A 已在 2026-11-17 09:49 落表 (ISS-283) ⇒ 板侧动作已定义好, 只差并进去; ④ `ID_DETECT_0/1` 死因是【网表语义写错 + 编码网络要重做】⇒ ★**这条要改网表 (落表) 不只是改板** ⇒ 并清单时必须把【网表落表】和【板侧重跑】两件事写在一起, 不能只写板侧★** | ★**建议并成一份「板那一趟板侧清单」真源页, 但【拍不拍 + 由谁维护】请 main/boss 定; 我只出清单条目与代价, 不代拍**★ |

★**★另两条我【没被问到但必须登记】的 (★不代拍·只登记★)★**:
- ★**Q5 (★登记·待裁★)** ★**框右沿 x=76.00 处还有 3 只 TP (`TP_DSI_D3_P` / `TP_ID` / `TP_PG_VCORE`, 焊盘右沿 x=75.990 ⇒ 距框边 0.010 mm) 在承载区内 —— 要不要与 `TP_CSI_*` 同批处理?** ★
- ★**Q6 (★登记·待裁★)** ★**`TP_CSI_D0_N` 的自身网 `CSI_D0_D0_N` 零铜且本就在 45 条 unconnected 里 ⇒ 若决定挪 TP, 它是【零额外代价】的那一只 ⇒ 是否优先用它做首个验证? (不代拍) ★

---

## §5 · 证据分级与复现命令

### §5-1 · 证据分级

| 级别 | 含义 | 本单用到的结论 |
|---|---|---|
| ★**[实测]**★ | 本机工具直接读出的数 (板面几何 / DRC / 生成器源码 / 文件 md5) | ★TP_CSI_* 四只焊盘绝对坐标与盒 · 带并集 x[39.610..63.790] y[54.750..55.650] · `SOM_AREA` 框 x[8..76] y[6..56] · DRC `violations=0` / `unconnected=45` · 同层异网净空 0.4250/0.4637/0.5350/0.8720 mm · `J_SOM_P2` 真铜排下沿 54.390 · 板面 `SOM_AREA` 派生图元 = 1 条 (仅上边) · `_KO_BOX` 实际为空 · 4 只 TP 候选表复现 4/4 命中候选 4 · 合法空位 (38.00/42.80/57.20/62.00, 58.50) 离伙伴 1.50 mm · 板三证 md5/size/mtime★ |
| ★**[推算]**★ | 由实测数推导 (推导链在本页写明) | ★"带的 100% 在框内" (0.900 mm 带宽 vs 1.250 mm 跨度) · "口径 A 的 1.25 不是重叠深度" · "TP 被压在 SoM 模块下方 ⇒ 探针够不到" (依 `SOM_AREA` = 真实模块占位 + `som_btb_params.json` `soM_size`/`soM_holes` 交叉验证) · 三修法的产物级联数 (Gerber 32 / 钻孔 4 / CPL 1 / 装配 3 / 3D 1 / 投产包 74) ★ |
| ★**[查得]**★ | 从仓内既有真相页/登记页读到的历史口径 (非本机实测) | ★ISS-426 B6-6 登记的 "重叠 1.25 mm" 原始措辞 · ISS-426 自定 CRIT 0.60 mm 结构净空 · ISS-425 判定 C3 板面几何侧不成立 (12 格全红) · ISS-424/427 的 5 条 "不可判" 与 4 条板侧条件 · `BOARD_ONEPASS_WORKPACKET.md` 的 S6~S13 步骤与 "板 md5 只允许变一次" 铁律 · S10 清单契约 (73+1=74) ★ |
| ★**[未做]**★ | 本单【没做】的事 (★如实登记★) | ★**没动板** (零写板) · ★**没改 `SOM_AREA`** · ★**没跑生成器** · ★**没算结构侧** (承载区/骨架/石墨片 = ISS-429 的地界) · ★**没判 C3 / 没拍板框** · ★**没查 `TP_DSI_D3_P`/`TP_ID`/`TP_PG_VCORE` 的结构后果** · ★**没出 Gerber / 没签投产包** ★ |

### §5-2 · 复现命令 (★全部只读·全部落项目盘·零写板★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
mkdir -p tmp/iss430 logs/iss430

# ★① 板三证 (收工前必须逐字复核)★
md5sum HW/PCB/demo_mainboard.kicad_pcb
stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb
#   ⇒ 期望: 611b869e13518c3c023fb178f91a0075 / 4940213 / 2026-11-06 07:07:17.362193413

# ★② 真源框现读 (AST 级, 不抄报告)★
grep -n "SOM_AREA" state/gen_pcb_netlist_board.py
sed -n '1120p;1134,1140p' state/gen_pcb_netlist_board.py

# ★③ 第二真源交叉验证★
python3 -c "import json;d=json.load(open('HW/PCB/som_btb_params.json'));print(d['soM_size'],d['som_origin'],d['soM_holes'])"

# ★④ 板面 SOM_AREA 派生图元 (只有 1 条 = 只有上边)★
grep -n -A6 "gr_line" HW/PCB/demo_mainboard.kicad_pcb | grep -E "start|end|layer"

# ★⑤ TP_CSI_* 焊盘 (纯 python 文本解析, 行号锚)★
python3 tmp/iss430/parse_tp_csi.py | sed -n '1,40p'

# ★⑥ 几何实读 (pcbnew 10.0.8, 沙盒副本)★
bash state/pcbnew_py.sh tmp/iss430/scan_geom.py 2>/dev/null | head -40
bash state/pcbnew_py.sh tmp/iss430/scan_pad_clearance.py 2>/dev/null | tail -25
bash state/pcbnew_py.sh tmp/iss430/scan_rootcause.py 2>/dev/null
bash state/pcbnew_py.sh tmp/iss430/scan_offsets.py 2>/dev/null
bash state/pcbnew_py.sh tmp/iss430/scan_free_space.py 2>/dev/null

# ★⑦ DRC (kicad-cli 10.0.8, 沙盒副本)★
cp HW/PCB/demo_mainboard.kicad_pcb tmp/iss430/drc_copy.kicad_pcb
cp HW/PCB/demo_mainboard.kicad_pro tmp/iss430/drc_copy.kicad_pro
bash state/kicad.sh pcb drc --format json --severity-all --units mm \
    -o tmp/iss430/drc_report.json tmp/iss430/drc_copy.kicad_pcb
#   ⇒ 期望: "Found 0 violations" / "Found 45 unconnected items"

# ★⑧ 新闸 (★零挂链·不进 gate_check.py★)★
python3 HW/check_som_area_overlap.py --selftest     # ⇒ 末行 ALL TESTS PASS
python3 HW/check_som_area_overlap.py                # ⇒ rc=1 (现状红 = 真缺陷在)

# ★⑨ 三张真源表 md5 (收工前逐字复核)★
md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
#   ⇒ 期望: 6aee500e60ba0732f83a9cf557ba90ab / 9174309df1ec9411ac8e8d9e80ee386a / 5b9993992405904a60ac96a020b375d8

# ★⑩ 零挂链自证★
grep -c "check_som_area_overlap" state/gate_check.py state/*.yaml 2>/dev/null
#   ⇒ 期望: 0 / 0
```

### §5-3 · 沙盒纪律自证

```
本单所有产物落点:
  tmp/iss430/   ← 脚本 + JSON + txt 中间证据 (★零字节落系统 /tmp★)
  logs/iss430/  ← (若需留日志)
HW/PCB/BOARD_ONEPASS_SOM_AREA_OVERLAP_AUDIT.md   ← 本页 (新建)
HW/check_som_area_overlap.py                     ← 新闸 (新建)
HANDOFF/2026-11-30_hw-lead_ISS430_*.md          ← 交卷页 (新建)
state/fragments/hw.yaml                          ← 自有分片 (★只走 state/frag_write.py 原子写★)
```

---

## §6 · 机器块 (★闸与页对拍用★)

```json cal:ISS430_FACTS
{
  "board_md5": "611b869e13518c3c023fb178f91a0075",
  "board_size": 4940213,
  "board_mtime": "2026-11-06 07:07:17.362193413",
  "som_area_source": "state/gen_pcb_netlist_board.py:97",
  "som_area": [8.0, 6.0, 68.0, 50.0],
  "som_box": {"x0": 8.0, "y0": 6.0, "x1": 76.0, "y1": 56.0},
  "som_crosscheck": {"soM_size": [68.0, 50.0], "som_origin": [8.0, 6.0],
                     "soM_holes": [[2,2],[66,2],[2,48],[66,48]],
                     "source": "HW/PCB/som_btb_params.json"},
  "som_derived_board_graphics": 1,
  "som_derived_board_graphic_detail": "gr_line (start 8 6)(end 76 6) F.Fab @L23741-23748; y=56 边零图元",
  "tp_csi_band": {"x0": 39.61, "y0": 54.75, "x1": 63.79, "y1": 55.65, "h": 0.9},
  "tp_csi_pads": [
    {"ref": "TP_CSI_CK_P", "at": [39.70, 55.20], "net": "CSI_D0_CK_P", "line": 22063},
    {"ref": "TP_CSI_CK_N", "at": [44.50, 55.20], "net": "CSI_D0_CK_N", "line": 2419},
    {"ref": "TP_CSI_D0_P", "at": [58.90, 55.20], "net": "CSI_D0_D0_P", "line": 1293},
    {"ref": "TP_CSI_D0_N", "at": [63.70, 55.20], "net": "CSI_D0_D0_N", "line": 2518}
  ],
  "kou_A_iss426_span": 1.25,
  "kou_B_band_inside_frame": 1.0,
  "kou_C_clear_to_frame_bottom": 0.35,
  "kou_D_clear_to_jsom_p2_copper": 0.36,
  "crit_clearance": 0.6,
  "crit_clearance_source": "ISS-426 交卷页自定 CRIT 0.60 mm 结构净空 (★闸现读, 零自造★)",
  "jsom_p2_pad_row_bottom_edge": 54.39,
  "drc_violations": 0,
  "drc_unconnected": 45,
  "min_foreign_clearance_fcu": {"TP_CSI_D0_N": 0.425, "TP_CSI_D0_P": 0.4637,
                                 "TP_CSI_CK_P": 0.535, "TP_CSI_CK_N": 0.872},
  "drc_clearance_threshold": 0.2,
  "root_cause": "TP 落位候选表第4项 (+0.0,-3.2) + SOM_AREA 不在 _KO_BOX (实际为空)",
  "root_cause_repro_hits": "4/4 命中候选 (+0.0,-3.2)",
  "generator_exclude_from_place_info": ["J_SOM_P1","J_SOM_P2","J_SOM_P3","J_SOM_P4"],
  "generator_order_note": "TP 落位 :1043-1115 早于 add_som_connectors :1146",
  "legal_positions_frame_out": {
    "TP_CSI_CK_P": [38.00, 58.50], "TP_CSI_CK_N": [42.80, 58.50],
    "TP_CSI_D0_P": [57.20, 58.50], "TP_CSI_D0_N": [62.00, 58.50]
  },
  "legal_positions_min_dist_to_partner_mm": 1.5,
  "ko_only_fix_trap": {"candidates_all_fail": true,
                        "lead_length_mm": [28.5, 52.5],
                        "note": "只加 _KO_BOX 不扩候选表 ⇒ TP 落 x>=92 ⇒ 引线拉长"},
  "reroute_track_counts": {"CSI_D0_CK_P": 229, "CSI_D0_CK_N": 198, "CSI_D0_D0_P": 165,
                            "CSI_D0_D0_N": 0},
  "other_tp_in_frame_at_right_edge": ["TP_DSI_D3_P", "TP_ID", "TP_PG_VCORE"],
  "other_tp_right_edge_gap": 0.01,
  "production_file_count": 74,
  "gerber_count": 32
}
```

---

> ★**ISS-430 真相页交完 (hw-lead · 2026-11-30) · 零写板 · 零落表 · 零改既有闸 · 零改既有页正文 · 零挂链 · 零外发 · 未代拍 · 不自签 `state/issue_log.yaml`** ★
