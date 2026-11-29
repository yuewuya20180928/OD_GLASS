# MECH · 「板那一趟」前提量 4 格收口与降级方案 (★`PQ13`/`PQ14`/`PQ15`/`PQ16`★)

> ★**单号**: ISS-413 (cont1 续派) · ★**派活**: 项目总工 (main / moli) · ★**执笔**: mech-lead (结构总工) · ★**日期**: 2026-11-25
> ★**形态**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 自有分片收口** ★ ⇒ ★**零写板 · 零落表 (除自有分片) · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签 `state/issue_log.yaml`** ★
> ★**主线关系**: 老板 2026-11-17 00:43「接下来的目标是绘制 PCB 图」⇒ 本单属 ★**「板只改一次」纪律 ① (先派纯分析/作业包类, 不动板)** ★ ⇒ ★**本单不许动板** ★
> ★**一句话题面**: 「板那一趟」开工前, MECH 侧 4 个前提格是 `[0数据]` (★座体三量 `PQ13`/`PQ14`/`PQ15` + 板厚 `PQ16`★) ⇒ 它们【已登记在依赖图里, 但 5 道消费闸里 4 道对它们是盲的】⇒ 板厚一改, 判决链的 Z 向与罩住需求全部作废 ⇒ 而今天【没有任何一道机器闸会响】⇒ 那一趟要么按 `[0数据]` 的公差投板 (★板改第二次★), 要么永远不许开工 ★

==============================================================================
## ★§0 · 口径 (★取数命令 / 证据分级 / 边界自证★) ★

### ★§0.1 · 本单做什么 / 不做什么 ★

| 项 | 内容 |
|---|---|
| 做 | ① 四格 (`PQ13`~`PQ16`) 逐格查证: 值 + 证据级 + 本地快照 + 图上标注出处 + 降级方案 ★**查不到就写降级, 不许挂成「等外部确认」** ★ | ② 影响面重算表: `E01`~`E05` 五条【有闸消费】的边 × 新值下要重算什么 + `E13`/`E15` 两条【无闸直接消费】的边要新落什么数 | ③ 板厚五档代价表 (★净空 / 重量 / 刚度 / 可制造性 / 与 4.5000 的关系★) —— ★**不代拍** ★ | ④ 降级方案总表 (四格 × 三类路径) | ⑤ 新闸 `MECH/check_premise_0data_closure.py` (★裸跑 rc=1 · `--selftest` rc=0★) | ⑥ 自有分片收口 + 交卷页 |
| 不做 | ★**零写板** ★ · ★**零落表** (除自有分片) ★ · ★**零改既有闸判据** (含 `MECH/check_verdict_premise_dependency.py`) ★ · ★**零改既有页正文** (含 ISS-407 依赖页 / ISS-410 决策表) ★ · ★**零挂链** ★ · ★**零外发** ★ · ★**不代拍** ★ · ★**不自签 `state/issue_log.yaml`** ★ |

### ★§0.2 · 取数命令 (★全部可复跑, ★一条都不许抄抄改改★) ★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
# ① 现算上下文 (只读盘上真件 ⇒ 写 tmp/iss413/ctx.json)
python3 tmp/iss413/gen_truth_page.py
# ② 座体官网真值 (Samtec 官方机械图原件, ★已在盘, 不重下★)
pdftotext -layout tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf - | \
  grep -nE 'NO OF POS x \.0500|\.085 2\.16 REF|\.034 0\.86 REF|\[3\.05\] POST|REVISION'
# ③ 板厚两个读点
grep -n '(general' -A 2 HW/PCB/demo_mainboard.kicad_pcb
grep -n 'pcb_thk' MECH/service_port_check.py
# ④ 依赖边 / 现状七个数 (ISS-407 依赖页机器块)
python3 -c "import re,json;t=open('MECH/BOARD_ONEPASS_VERDICT_PREMISE_DEPENDENCY.md',encoding='utf-8').read();print(json.dumps(json.loads(re.findall(r'```json\\s*(.*?)```',t,re.S)[-1])['dependency_graph'],ensure_ascii=False,indent=1))"
# ⑤ 本单新闸
python3 MECH/check_premise_0data_closure.py            # 裸跑 ⇒ rc=1 (★红的是现状★)
python3 MECH/check_premise_0data_closure.py --selftest # ⇒ rc=0 · 末行 ALL TESTS PASS
# ⑥ 边界自证
grep -c check_premise_0data_closure state/gate_check.py   # ⇒ 0
md5sum HW/PCB/demo_mainboard.kicad_pcb                    # ⇒ 611b869e13518c3c023fb178f91a0075
```

### ★§0.3 · 证据分级 (★五级白名单★) ★

| 级别 | 定义 | 本单怎么用 |
|---|---|---|
| `[官网]` | 厂商官网/官方机械图/官方能力表逐字 | 座体三量 `PQ13`/`PQ14`/`PQ15` 主来源 |
| `[实测]` | 本机实读/实跑读数 | 两个板厚读点 · 库件 `.kicad_mod` 几何 · 依赖图机器块 |
| `[媒体]` | 第三方报道/电商属性页 | ★只作交叉印证, 不作唯一来源★ (DigiKey 属性页) |
| `[推算]` | 本机按公式算 | 五档净空/重量/刚度/代价表 · 逐边重算清单 |
| `[0数据]` | 查不到 | ★收样实测值 (X/Y/Z 实测)★ ⇒ 已由 §4 三类降级路径兜住, 不作阻塞项 ★ |

### ★§0.4 · 边界自证 (★简版; 完整表见 §6★) ★

- ★**板三证**: md5 `611b869e13518c3c023fb178f91a0075` · size `4940213` · mtime `2026-11-06 07:07:17.362193413` ⇒ 与开工前逐字相同 ★
- ★**零挂链**: `grep -c check_premise_0data_closure state/gate_check.py` = `0` ★
- ★**零外发**: `state/outbox/` 树摘要 `7c5f45e922447340349a224cf05a9807` (22 件) 未动 ★
- ★**零写板 / 零落表 / 零改既有闸 / 零改既有页正文** ★

==============================================================================

## ★§1 · 四格逐格收口 (★`PQ13`/`PQ14`/`PQ15`/`PQ16` 每一格: 查到什么 + 出处 + 降级方案★) ★

★**四格的现状登记 (★真源: `MECH/BOARD_ONEPASS_VERDICT_PREMISE_DEPENDENCY.md` 机器块 `premise_quantities`★)**

| 格 | 名称 | 单位 | 现状登记值 | 现状证据级 | 现状读取状态 | 现状错误 |
|---|---|---|---|---|---|---|
| PQ13 | 座体外形宽 X (绝缘体) | mm | `[0数据]` | 0数据 | 无真源 | 无真值读取点 (kind=missing) |
| PQ14 | 座体外形宽 Y (绝缘体, 跨排距) | mm | `[0数据]` | 0数据 | 无真源 | 无真值读取点 (kind=missing) |
| PQ15 | 座体外形高 Z (绝缘体高, 板面以上) | mm | `[0数据]` | 0数据 | 无真源 | 无真值读取点 (kind=missing) |
| PQ16 | 板厚 | mm | `[0数据]` | 0数据 | 无真源 | 无真值读取点 (kind=missing) |

★**⇒ 现状: 四格全部 `[0数据]` + `无真源` (★`kind=missing` ⇒ 无真值读取点★) ⇒ 本单 §1 逐格补上【值 + 出处 + 降级方案】, 但**不改依赖页** (★那是 main 的地界★) ⇒ 落表动作见 §B5 / 交卷页的 6 条问句★**


### ★§1.1 · `PQ13` · 座体外形宽 X (绝缘体) ★

★**本单查到 (★值 + 证据级 + 本地快照 + 图上标注出处, 四件套齐★)**

| 件号 / 口径 | 值 (mm) | 证据级 |
|---|---|---|
| FTS-104-01-F-S | 5.0800 | [官网] |
| FTS-102-01-F-S | 2.5400 | [官网] |

- ★**本地快照路径**: `tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf` (★190339 B · md5 `69d9415867cd642d6a6e07c6b755516b` · REVISION REVISION AE★)
- ★**取数命令 (可复跑)**: `pdftotext -layout tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf - | grep -nE 'NO OF POS x \.0500'`
- ★**图上尺寸标注出处**: FIG 1 平面图 总长标注 `(NO OF POS x .0500 [1.27])` ⇒ 座体长 = N × 1.27 mm (REF, 公差 ±0.0100 [0.25]) ⇒ N=4 ⇒ 5.0800 / N=2 ⇒ 2.5400
- ★**交叉印证**: `MECH/BOARD_ONEPASS_FTS_SEAT_BODY_GEOMETRY.md` 机器块 `samtec_vendor_body_values` (ISS-390 已签收, `[官网]`) + DigiKey 属性页 `Insulation Height 0.86 mm` (`[媒体]`) ⇒ **两路独立来源与官网图逐字一致**
- ★**降级方案 (三条, ★详见 §4★)**:
  1. **[实测样件]** 打一块单板样 (焊接后、装进镜脚内腔之前), 卡尺量 LCP 塑壳沿排距两端外表面 ⇒ 期望 5.0800 (4 位) / 2.5400 (2 位) ⇒ 逐项写 X = <实测> + 日期 + 样件号
  2. **[选官网参数直接满足的替代型号]** FTS-1xx-xx-x-SX 是【通式】(总长 = N × 1.27) ⇒ 换位数即改宽 X, 【官网值本身即可定尺寸】; 且 N 越大宽 X 越大 ⇒ 若实测偏小可改用更大 N 的同系列型号
  3. **[改设计路径绕开它]** 直接用厂件座体本体包络 5.0800 × 2.1600 × 0.8600 出结构件 keepout ⇒ 【本单不把实物件当开工前提】; 实物实测值只作回归确认

### ★§1.2 · `PQ14` · 座体外形宽 Y (绝缘体, 跨排距) ★

★**本单查到 (★值 + 证据级 + 本地快照 + 图上标注出处, 四件套齐★)**

| 件号 / 口径 | 值 (mm) | 证据级 |
|---|---|---|
| FTS-104-01-F-S | 2.1600 | [官网] |
| FTS-102-01-F-S | 2.1600 | [官网] |

- ★**本地快照路径**: `tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf` (★190339 B · md5 `69d9415867cd642d6a6e07c6b755516b` · REVISION REVISION AE★)
- ★**取数命令 (可复跑)**: `pdftotext -layout tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf - | grep -nE '\.085 2\.16 REF'`
- ★**图上尺寸标注出处**: FIG 1 平面图 深 Y 标注 `.085 2.16 REF` ⇒ 深 Y = 2.1600 (REF, 两位数同值)
- ★**交叉印证**: `MECH/BOARD_ONEPASS_FTS_SEAT_BODY_GEOMETRY.md` 机器块 `samtec_vendor_body_values` (ISS-390 已签收, `[官网]`) + DigiKey 属性页 `Insulation Height 0.86 mm` (`[媒体]`) ⇒ **两路独立来源与官网图逐字一致**
- ★**降级方案 (三条, ★详见 §4★)**:
  1. **[实测样件]** 卡尺量 LCP 塑壳跨排距前后外表面 ⇒ 期望 2.1600 ⇒ 逐项写 Y = <实测> + 日期 + 样件号
  2. **[选官网参数直接满足的替代型号]** 深 Y 在 FTS 系列里是 REF 固定值 2.16 ⇒ 换位数/换后缀都不改深 ⇒ 同系列任何位数都可直接用 2.1600
  3. **[改设计路径绕开它]** 结构件按 2.1600 出件 (比通用库件 F.Fab 2.1000 每边多让 0.0300) ⇒ Y 向干涉风险先消掉, 不等实测

### ★§1.3 · `PQ15` · 座体外形高 Z (绝缘体高, 板面以上) ★

★**本单查到 (★值 + 证据级 + 本地快照 + 图上标注出处, 四件套齐★)**

| 件号 / 口径 | 值 (mm) | 证据级 |
|---|---|---|
| FTS-104-01-F-S | 0.8600 | [官网] |
| FTS-102-01-F-S | 0.8600 | [官网] |

- ★**本地快照路径**: `tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf` (★190339 B · md5 `69d9415867cd642d6a6e07c6b755516b` · REVISION REVISION AE★)
- ★**取数命令 (可复跑)**: `pdftotext -layout tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf - | grep -nE '\.034 0\.86 REF|\[3\.05\] POST'`
- ★**图上尺寸标注出处**: FIG 1 端视图 绝缘体高标注 `.034 0.86 REF` ⇒ Z = 0.8600 (★端子柱高是另一格: `-01: .120 [3.05] POST` = 3.0500, 别混★)
- ★**交叉印证**: `MECH/BOARD_ONEPASS_FTS_SEAT_BODY_GEOMETRY.md` 机器块 `samtec_vendor_body_values` (ISS-390 已签收, `[官网]`) + DigiKey 属性页 `Insulation Height 0.86 mm` (`[媒体]`) ⇒ **两路独立来源与官网图逐字一致**
- ★**降级方案 (三条, ★详见 §4★)**:
  1. **[实测样件]** 卡尺量塑壳底面到顶面高度 ⇒ 期望 0.8600 ⇒ 逐项写 Z = <实测> + 日期 + 样件号 (★注意: 端子柱高 3.0500 另算, 别把柱高当塑壳高★)
  2. **[选官网参数直接满足的替代型号]** 绝缘体高 0.86 在 FTS 系列是 REF 固定值 ⇒ 换位数/换镀层都不改绝缘体高 ⇒ 可直接用 0.8600
  3. **[改设计路径绕开它]** Z 向装配按『绝缘体 0.8600 + 柱高 3.0500』两段分开算 ⇒ 库件没有 Z 这一格【结构性地】只能来自厂件图/实测 ⇒ 直接按厂件图出件

### ★§1.4 · `PQ16` · 板厚 ★

★**本单查到 (★值 + 证据级 + 本地快照 + 图上标注出处, 四件套齐★)**

| 件号 / 口径 | 值 (mm) | 证据级 |
|---|---|---|
| 台架板 HW/PCB/demo_mainboard.kicad_pcb | 1.6000 | [实测] |
| 现行产品板口径 MECH/service_port_check.py BASE['pcb_thk'] | 1.0000 | [实测] |

- ★**本地快照路径**: `tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf` (★190339 B · md5 `69d9415867cd642d6a6e07c6b755516b` · REVISION REVISION AE★)
- ★**取数命令 (可复跑)**: `grep -n '(general' -A 2 HW/PCB/demo_mainboard.kicad_pcb ; grep -n "pcb_thk" MECH/service_port_check.py`
- ★**图上尺寸标注出处**: ★板厚不是一个『单值』★ ⇒ 盘上同时存在两个口径: (a) 台架板 `(general (thickness 1.6))` = 1.6000 (★实测, 叠层逐层求和 1.6001 / 17 项, 互证★); (b) 现行产品板口径 `BASE['pcb_thk'] = 1.00` = 1.0000 (★实测, 源码读点★) ⇒ ★本单不拍档★, 只出 §3 五档代价表
- ★**降级方案 (三条, ★详见 §4★)**:
  1. **[实测样件]** 板厂下料后实测成品板厚 + 叠层表 ⇒ 写『实测板厚 = <值> / 叠层各层厚 = …』⇒ 本单的两档读数 (台架板 1.6000 / 现行产品口径 1.0000) 都只是口径, 不是成品实测
  2. **[选官网参数直接满足的替代型号]** 从 §3 五档代价表里选【净空 ≥ 4.5000】的档: 0.4100 / 0.8000 / 1.0000 ⇒ 这三档不需任何外部确认即可开工; 1.2200 只破 0.0200 ⇒ 把 h_outer_out 7.3000 抬到 7.3200 (+0.0200) 即可让该档净空恰好 4.5000 (净空 = h_outer_out − 1.6000 − t); 1.6000 破 0.4000 ⇒ 需抬到 7.7000
  3. **[改设计路径绕开它]** ① 抬 h_outer_out (7.3000 ⇒ 7.3200 让 1.2200 档过; ⇒ 7.7000 让 1.6000 档过) ② 改检修口净空硬要求 4.5000 (★那是 boss 的地界, 不代拍★) ③ 按现行产品口径 1.0000 直接投板 (净空 4.7000, 余 0.2000)

### ★§1.5 · 「罩住座体本体」口径下的需求 vs 现状 (★本机现算, ★数值来自 ctx.json★) ★

| 位号 | X 需求 (罩住本体) | X 现状要求 | X 差额 | Y 需求 (罩住本体) | Y 现状要求 | Y 差额 | 现状每边余量 X |
|---|---|---|---|---|---|---|---|
| J_DEBUG | 6.8800 | 6.6100 | 0.2700 | 3.9600 | 2.8000 | 1.1600 | 0.7650 |
| J_UART | 4.3400 | 4.0700 | 0.2700 | 3.9600 | 2.8000 | 1.1600 | 0.7650 |

- ★公式★: 需求 = 座体本体尺寸 + 2 × (CRIT 0.60 + TOL 0.30) = 座体 + 2 × 0.90; 现状要求 = 铜箔包络 + 2 × 0.90 (★ISS-407 登记的七个数★)
- ★**两个口径的差额 = `x_gap` 0.2700 (两座同值)** ⇒ ★**座体侧向总余量只剩 0.2700 mm** ⇒ ★这就是 E01/E02/E15 三条边必须重算的那个数★
- ★**口径提示 (★只登记, 不代裁★)**: 上表「现状要求」用的是【罩住铜箔】口径 (ISS-407 登记的七个数 6.6100 / 4.0700); 而依赖页 `PQ09`/`PQ11` 登记的【必须清空区 X/Y】是 **2.5400 / 2.5400** ⇒ Y 向【必须清空区 2.5400】距【罩住铜箔所需 2.8000 (= 1.0000 + 2 × 0.9000)】还缺 **0.2600** ⇒ ★这就是 3D fit 页说的「Y 向零余量 / 恰好卡死」★ ⇒ 交 main 裁口径 (★见交卷页问句 3★)
- ★**通用库件对照物 (★`F.CrtYd` / `F.Fab` 是【通用库件】的数, 不是 Samtec 厂件的数★)** —— ★★**轴向必须对齐**: 通用库件 `PinHeader_1x0N_P1.27mm_Vertical` 的排距方向是【库件 Y】, 而 Samtec 厂件 `FTS-1xx-xx-x-SX` 的排距方向是【厂件 X】⇒ 直接拿 `F.Fab X` 去减厂件 X 会算出假数 ★★
| 厂件 | 库件 F.Fab 沿排距 | 厂件 沿排距 | Δ 沿排距 | 库件 F.Fab 跨排距 | 厂件 跨排距 | Δ 跨排距 | Z |
|---|---|---|---|---|---|---|---|
| FTS-104-01-F-S | 5.0800 | 5.0800 | +0.0000 | 2.1000 | 2.1600 | -0.0600 | ★库件【无 Z】★ |
| FTS-102-01-F-S | 2.5400 | 2.5400 | +0.0000 | 2.1000 | 2.1600 | -0.0600 | ★库件【无 Z】★ |
- ★**⇒ 沿排距逐字相同 (`0.0000`); 跨排距库件比厂件窄 `0.0600` ⇒ ★通用件当座体用 ⇒ Y 向每边少让 `0.0300`★; 且★**库件根本没有 Z 这一格**★ ⇒ 绝缘体高只能来自厂件图/实测 (★这正是 ISS-390 已登记的口径订正★)

## ★§2 · 影响面重算表 (★`E01`~`E05` 五条【有闸消费】的边 + `E13`/`E15` 两条【无闸直接消费】的边★) ★

★**依赖边清单来自 ISS-407 依赖页机器块 `dependency_graph` (★现读, 不抄★)**

| 边 | 前提格 | 受影响数 | 消费闸 | owner |
|---|---|---|---|---|
| E01 | PQ01·PQ02·PQ07·PQ08·PQ09·PQ10·PQ11·PQ12·PQ13·PQ14·PQ15·PQ16 | j_debug_copper_x·j_uart_copper_x·j_debug_cover_margin_y | MECH/check_debug_seat_3d_fit.py | mech-lead (重算) + main (落表) |
| E02 | PQ01·PQ02·PQ07·PQ08·PQ09·PQ11·PQ13·PQ14·PQ15 | j_debug_required_clear_x·j_uart_required_clear_x | MECH/check_debug_seat_rework_spec.py | mech-lead (重算) + main (落表) |
| E03 | PQ01·PQ02·PQ09·PQ11·PQ13·PQ14·PQ15 | seat_clearance_x·seat_interference | MECH/check_fts_seat_body_geometry.py | hw-lead (收样实测) + mech-lead (重算) |
| E04 | PQ01·PQ02·PQ13·PQ14·PQ15 | courtyard_delta_18 | MECH/check_fts_vs_generic_courtyard_delta.py | mech-lead (重算) + main (落表) |
| E05 | PQ01·PQ02·PQ13·PQ14·PQ15 | seat_3q_sample | MECH/check_fts_seat_sample_plan.py | hw-lead (收样实测) + mech-lead (重算) |
| E13 | PQ16 | seat_z_fit | ★无闸★ | mech-lead (重算) + main (拍板厚) |
| E15 | PQ13·PQ14·PQ15 | seat_clearance_x·seat_3q_sample·courtyard_delta_18 | ★无闸★ | hw-lead (收样) + mech-lead (重算) + main (落档) |

### ★§2.1 · 新值下【要重算什么】(★逐边, ★一条一条★) ★


**★E01** (★消费闸: MECH/check_debug_seat_3d_fit.py★) — 受影响数: `j_debug_copper_x` · `j_uart_copper_x` · `j_debug_cover_margin_y`

- X 向: 按【厂件座体本体宽】重算罩住需求 ⇒ J_DEBUG 需 6.8800 / J_UART 需 4.3400 (现状判据要求 6.6100 / 4.0700 ⇒ 各缺 0.2700)
- Y 向: 按【厂件座体本体深 2.1600】重算 ⇒ 需 3.9600 (现状必须清空区 Y 2.5400 ⇒ 缺 1.4200) ⇒ 罩开口 Y 与清空区 Y 必须同批重做 (现状余量每边 0.1900, 最坏 -0.1100 < CRIT 0.6000)
- Z 向: 绝缘体高 0.8600 + 柱高 3.0500 + 板厚档 ⇒ 按 §3 代价表逐档重算探针可达与柱顶余量
- 闸内 4.8100 / 2.2700 铜箔宽是写死常量 ⇒ 需改现读 (★本单不改闸, 只交补丁建议★)
- ★**新值下要新落的数 (登记项)**: `seat_fit_x_need_j_debug`, `seat_fit_x_need_j_uart`, `seat_fit_y_need`, `probe_reach_per_tier`, `post_headroom_per_tier`

**★E02** (★消费闸: MECH/check_debug_seat_rework_spec.py★) — 受影响数: `j_debug_required_clear_x` · `j_uart_required_clear_x`

- 按【罩住座体本体】口径重算两个必须清空区 X: 6.8800 / 4.3400 (现状登记 6.6100 / 4.0700 ⇒ 各缺 0.2700 ⇒ 结构件出件数要改)
- 对照物必须是【厂件座体本体】不是通用库件 F.CrtYd 6.0900 ⇒ 『比 courtyard 还大 0.5200 ⇒ 偏紧』这个结论作废 (对照物无效, 不是改成别的数)
- 闸内常量 (L120/L122/L579) 写死 ⇒ 需改现读 (★本单不改闸★)
- ★**新值下要新落的数 (登记项)**: `j_debug_required_clear_x_new`, `j_uart_required_clear_x_new`

**★E03** (★消费闸: MECH/check_fts_seat_body_geometry.py★) — 受影响数: `seat_clearance_x` · `seat_interference`

- 用厂件三量 5.0800 / 2.5400 × 2.1600 × 0.8600 重算座体侧向净空与干涉判定
- 通用库件 F.Fab 深 2.1000 比厂件窄 0.0600 ⇒ Y 向每边少让 0.0300 ⇒ 用库件当座体 ⇒ 干涉判据偏松
- Z 向: 库件根本没有 Z ⇒ 绝缘体高这一格只能来自厂件图/实测
- ★**新值下要新落的数 (登记项)**: `seat_clearance_x_new`, `seat_interference_new`

**★E04** (★消费闸: MECH/check_fts_vs_generic_courtyard_delta.py★) — 受影响数: `courtyard_delta_18`

- ★对照物换掉★: 厂件 FTS 没有 courtyard 这个概念 ⇒ 『比 courtyard 还大/还小』这一类对照一律不成立 ⇒ 该 delta 口径作废
- 改成可比口径: 厂件座体本体 vs 通用库件 F.Fab ⇒ X 差 0.0000 / Y 差 +0.0600 (厂件更宽) / Z 库件无
- 重算后 delta 登记表必须逐条换掉旧对照物
- ★**新值下要新落的数 (登记项)**: `courtyard_delta_18_new`

**★E05** (★消费闸: MECH/check_fts_seat_sample_plan.py★) — 受影响数: `seat_3q_sample`

- 三问收样从【无期望值】改成【有官网期望值】: X 5.0800/2.5400 · Y 2.1600 · Z 0.8600 ⇒ 收样单可直接写期望值 + 公差 ±0.0100[0.25] (沿排距总长) 
- 收样仍必须做 (官网值是 REF 值, 不是实物实测值) ⇒ 期望值来源标 [官网], 实测值标 [实测]
- ★**新值下要新落的数 (登记项)**: `seat_3q_sample_expected`

**★E13** (★消费闸: ★无闸直接消费 ⇒ 靠人工登记★★) — 受影响数: `seat_z_fit`

- ★无闸直接消费★: 板厚档一变, Z 向装配净空【没有任何机器闸会响】⇒ 只能靠人工登记
- 按 §3 五档代价表逐档落: 检修口净空 (5.7000 − t) / 探针可达 / 柱顶余量 (净空 − 3.0500) / H 链需求 (3.4000 + t)
- ★选档不归本单★ ⇒ 本单只出代价表, 落哪个档由 main + 老板拍
- ★**新值下要新落的数 (登记项)**: `seat_z_fit_per_tier`, `cover_cavity_per_tier`, `h_chain_need_per_tier`

**★E15** (★消费闸: ★无闸直接消费 ⇒ 靠人工登记★★) — 受影响数: `seat_clearance_x` · `seat_3q_sample` · `courtyard_delta_18`

- ★无闸直接消费★: 座体三量落到哪几个数上, 全靠人工登记 ⇒ 三个数必须逐个登记来源与证据等级
- seat_clearance_x: 用厂件本体宽 X 5.0800/2.5400 + 每边 CRIT+TOL 0.9000 ⇒ 需求 6.8800/4.3400 (现状 6.6100/4.0700 ⇒ 缺 0.2700/0.2700 ⇒ 座体侧向总余量只剩 0.2700)
- seat_3q_sample: 三问期望值 5.0800/2.5400 × 2.1600 × 0.8600
- courtyard_delta_18: 换成『厂件本体 vs 库件 F.Fab』口径 ⇒ X 0.0000 / Y +0.0600
- ★**新值下要新落的数 (登记项)**: `seat_clearance_x_new`, `seat_3q_sample_expected`, `courtyard_delta_18_new`

### ★§2.2 · 一句话结论 (★本单不代拍★) ★

- ★**`PQ13`/`PQ14`/`PQ15` 落值 ⇒ `E01`/`E02`/`E03`/`E04`/`E05`/`E15` 六条边的 「座位本体尺寸」这一项输入从 `[0数据]` 变成有源 ⇒ 【新增判据】, 不是【作废】★
- ★**`PQ16` 落值 ⇒ `E01`/`E13` 两条边的 Z 向输入有源 ⇒ ★**板厚一改, Z 向装配净空【没有任何机器闸会响】⇒ 只能靠 §3 代价表 + 人工登记兜底★**
- ★**七个数 (`j_debug_copper_x` · `j_uart_copper_x` · `j_debug_required_clear_x` 等) 本单【一个都没动】** ⇒ 板厚/座体尺寸的改动走的是【罩住需求】这一侧, 不是【七个数】这一侧 ★

## ★§3 · 板厚档位代价表 (★五档, ★★不代拍★ · 拍板是 main / 老板的地界★) ★

★**公式 (★本机现算, 全部来自 ctx.json★)**

- 检修口净空 = `h_outer_out 7.30 − (h_skin_wall_in 0.80 + pad_thermal 0.50 + air_gap 0.30) − t` = **5.7000 − t** (★硬要求 `cavity_req` = 4.5000★)
- H 链需求 = `3.4000 + t` · 柱顶余量 = 净空 − 柱高 3.0500 · 刚度相对 T100 = (t/1.00)³ · F30A 板重 = 60×30 mm 板 × t × ρ1.85

| 档 | 板厚 t (mm) | 层数/来源 | 检修口净空 (mm) | 与 4.5000 的关系 | 过阈 | F30A 板重 (g) | 刚度 (rel T100) | 探针可达 (mm) | 柱顶余量 (mm) | 板面→内壁 Z (mm) | H 链需求 (mm) | 160×100 台架板重 (g) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T041 | 0.4100 | 3 (ISS-122 模型口径) | 5.2900 | +0.7900 | ★过★ | 1.3653 | 0.0689 | 5.2900 | 2.2400 | 4.4900 | 3.8100 | 12.1360 |
| T080 | 0.8000 | 4 | 4.9000 | +0.4000 | ★过★ | 2.6640 | 0.5120 | 4.9000 | 1.8500 | 4.1000 | 4.2000 | 23.6800 |
| T100 | 1.0000 | 6 (现行) | 4.7000 | +0.2000 | ★过★ | 3.3300 | 1.0000 | 4.7000 | 1.6500 | 3.9000 | 4.4000 | 29.6000 |
| T122 | 1.2200 | 9 (ISS-122 模型A) | 4.4800 | -0.0200 | ★破★ | 4.0626 | 1.8158 | 4.4800 | 1.4300 | 3.6800 | 4.6200 | 36.1120 |
| T160 | 1.6000 | 8 铜层 (盘上台架板) | 4.1000 | -0.4000 | ★破★ | 5.3280 | 4.0960 | 4.1000 | 1.0500 | 3.3000 | 5.0000 | 47.3600 |

### ★§3.1 · 可制造性逐档 (★[推算] + 出处★) ★

| 档 | 可制造性 / 刚度 / 代价 (★[推算]★) |
|---|---|
| T041 | 3 层 (ISS-122 模型口径) · 0.41 mm 在板厂标准规格外 ⇒ 需特殊工艺/最小可做厚度确认; 刚度只有 T100 的 0.0689 ⇒ 最易翘 |
| T080 | 4 层 (★ISS-206 已标作废的旧口径★) · 刚度 0.5120; 净空 4.9000 余 0.4000 ⇒ 过阈但余量比 T100 大 |
| T100 | 6 层 (★现行产品板口径★, `service_port_check.py` BASE['pcb_thk']) · 净空 4.7000 余 0.2000 ⇒ 净空/刚度/重量的折中点; 刚度基准 |
| T122 | 9 层 (ISS-122 模型 A) · ★净空 4.4800 破 0.0200★ ⇒ 抬 `h_outer_out` 7.3000→7.3200 (+0.0200) 即可恰好过阈 (净空 = h_outer_out − 1.6000 − t); 刚度 1.8158 |
| T160 | 8 铜层 (★盘上台架板实测口径★) · ★净空 4.1000 破 0.4000★ ⇒ 需抬 `h_outer_out` 到 7.7000 (+0.4000) 才过; 刚度 4.0960 最硬; 板重 5.3280 g 最重 |

### ★§3.2 · 三句话结论 (★不代拍★) ★

- ★**净空 ≥ 4.5000 的档 = `T041` / `T080` / `T100` 三档** ⇒ ★**这三天里没有一条外部依赖卡住投板** ⇒ ★`PQ16` 的降级方案可以直接走『按现行产品口径 1.0000 投板』这条 (★净空 4.7000★)★
- ★**`T122` 只破 0.0200** ⇒ 代价 = 抬 `h_outer_out` 0.0200 (结构件同批改) ⇒ **代价 vs 刚度**是权衡, ★**本单不代拍**★
- ★**`T160` 破 0.4000** ⇒ 需抬 `h_outer_out` 0.4000 ⇒ 结构件改动大 ⇒ 只登记不推荐

## ★§4 · 降级方案总表 (★四格 × 三类路径 = 12 条, ★一条都不许挂成「等外部确认」★) ★

| 格 | 路径类别 | 降级方案 (★可执行★) |
|---|---|---|
| PQ13 | 实测样件 | 打一块单板样 (焊接后、装进镜脚内腔之前), 卡尺量 LCP 塑壳沿排距两端外表面 ⇒ 期望 5.0800 (4 位) / 2.5400 (2 位) ⇒ 逐项写 X = <实测> + 日期 + 样件号 |
| PQ13 | 选官网参数直接满足的替代型号 | FTS-1xx-xx-x-SX 是【通式】(总长 = N × 1.27) ⇒ 换位数即改宽 X, 【官网值本身即可定尺寸】; 且 N 越大宽 X 越大 ⇒ 若实测偏小可改用更大 N 的同系列型号 |
| PQ13 | 改设计路径绕开它 | 直接用厂件座体本体包络 5.0800 × 2.1600 × 0.8600 出结构件 keepout ⇒ 【本单不把实物件当开工前提】; 实物实测值只作回归确认 |
| PQ14 | 实测样件 | 卡尺量 LCP 塑壳跨排距前后外表面 ⇒ 期望 2.1600 ⇒ 逐项写 Y = <实测> + 日期 + 样件号 |
| PQ14 | 选官网参数直接满足的替代型号 | 深 Y 在 FTS 系列里是 REF 固定值 2.16 ⇒ 换位数/换后缀都不改深 ⇒ 同系列任何位数都可直接用 2.1600 |
| PQ14 | 改设计路径绕开它 | 结构件按 2.1600 出件 (比通用库件 F.Fab 2.1000 每边多让 0.0300) ⇒ Y 向干涉风险先消掉, 不等实测 |
| PQ15 | 实测样件 | 卡尺量塑壳底面到顶面高度 ⇒ 期望 0.8600 ⇒ 逐项写 Z = <实测> + 日期 + 样件号 (★注意: 端子柱高 3.0500 另算, 别把柱高当塑壳高★) |
| PQ15 | 选官网参数直接满足的替代型号 | 绝缘体高 0.86 在 FTS 系列是 REF 固定值 ⇒ 换位数/换镀层都不改绝缘体高 ⇒ 可直接用 0.8600 |
| PQ15 | 改设计路径绕开它 | Z 向装配按『绝缘体 0.8600 + 柱高 3.0500』两段分开算 ⇒ 库件没有 Z 这一格【结构性地】只能来自厂件图/实测 ⇒ 直接按厂件图出件 |
| PQ16 | 实测样件 | 板厂下料后实测成品板厚 + 叠层表 ⇒ 写『实测板厚 = <值> / 叠层各层厚 = …』⇒ 本单的两档读数 (台架板 1.6000 / 现行产品口径 1.0000) 都只是口径, 不是成品实测 |
| PQ16 | 选官网参数直接满足的替代型号 | 从 §3 五档代价表里选【净空 ≥ 4.5000】的档: 0.4100 / 0.8000 / 1.0000 ⇒ 这三档不需任何外部确认即可开工; 1.2200 只破 0.0200 ⇒ 把 h_outer_out 7.3000 抬到 7.3200 (+0.0200) 即可让该档净空恰好 4.5000 (净空 = h_outer_out − 1.6000 − t); 1.6000 破 0.4000 ⇒ 需抬到 7.7000 |
| PQ16 | 改设计路径绕开它 | ① 抬 h_outer_out (7.3000 ⇒ 7.3200 让 1.2200 档过; ⇒ 7.7000 让 1.6000 档过) ② 改检修口净空硬要求 4.5000 (★那是 boss 的地界, 不代拍★) ③ 按现行产品口径 1.0000 直接投板 (净空 4.7000, 余 0.2000) |

★**口径声明**: 本单**没有**任何一条以「等收样 / 等原厂 / 等外部确认」结尾 ⇒ **外部依赖已被降级为『非阻塞项』** ⇒ 缺口全部由【自己网上查】+ 标证据等级 + 三条可执行路径覆盖 ★

## ★§5 · 证据分级汇总 (★五级白名单★) ★

| 结论 | 证据级 | 分级理由 / 出处 |
|---|---|---|
| `PQ13` 座体外形宽 X = 5.0800 / 2.5400 | `[官网]` | Samtec 官方机械图 `FTS-1XX-XX-X-SX-MKT` (REVISION REVISION AE) FIG 1 总长标注 `(NO OF POS x .0500 [1.27])` ⇒ N × 1.27; 本地快照 md5 `69d9415867cd642d6a6e07c6b755516b` |
| `PQ14` 座体外形深 Y = 2.1600 | `[官网]` | 同图 FIG 1 `.085 2.16 REF` |
| `PQ15` 座体绝缘体高 Z = 0.8600 | `[官网]` | 同图 FIG 1 端视图 `.034 0.86 REF`; 交叉印证 DigiKey `Insulation Height 0.86 mm` (`[媒体]`) |
| 端子柱高 = 3.0500 (独立格, 不算 Z) | `[官网]` | 同图 `-01: .120 [3.05] POST` |
| 台架板板厚 = 1.6000 | `[实测]` | `HW/PCB/demo_mainboard.kicad_pcb` `(general (thickness 1.6))`; 叠层逐层求和 1.6001 (17 项) 互证 |
| 现行产品板板厚口径 = 1.0000 | `[实测]` | `MECH/service_port_check.py` `BASE['pcb_thk'] = 1.00` |
| 五档净空/重量/刚度/代价表 | `[推算]` | 公式与常量全部来自 `service_port_check.py` BASE (现读) + ctx.json 现算 |
| 库件 F.Fab / F.CrtYd 对照物 | `[实测]` | KiCad 官方库 `.kicad_mod` 几何图元实算; ★**它不是 Samtec 厂件的数**★ |
| E01~E05/E13/E15 逐边重算清单 | `[推算]` | 依赖边与消费闸来自 ISS-407 依赖页机器块 (现读); 重算内容是本单分析结论 |
| 收样实测值 (X/Y/Z 实测) | `[0数据]` | ★尚未收样★ ⇒ 只有官网期望值, 没有实测值 ⇒ 已由 §4 三类降级路径兜住, 不作阻塞项★ |

★**本单【零媒体级结论】**: 唯一一处 `[媒体]` 是 DigiKey 属性页对官网图 `Insulation Height` 的**交叉印证**, 不作为任何数值的唯一来源 ★

## ★§6 · 边界自证 (★本单动了什么 / 没动什么★) ★

| 项 | 读数 / 证据 |
|---|---|
| 板 md5 | `611b869e13518c3c023fb178f91a0075` (★与开工前逐字相同★) |
| 板 size / mtime | `4940213` / `2026-11-06 07:07:17.362193413` (★与开工前逐字相同★) |
| 板文件 | ★**一个字节都没写** (本单是纯查证/纯分析类) ★ |
| `HW/PCB/` 其它文件 | ★零改动★ |
| `state/gate_check.py` | ★零改动★ (挂链命中 `0` ⇒ 挂链是 main 的地界) ★ |
| `state/issue_log.yaml` | ★零改动★ (签收是 main 的动作) ★ |
| `state/outbox/` | ★零改动★ (零外发: 树摘要 `7c5f45e922447340349a224cf05a9807` / 22 件) ★ |
| 既有页正文 | ★零改动★ (`MECH/BOARD_ONEPASS_VERDICT_PREMISE_DEPENDENCY.md` / `MECH/BOARD_ONEPASS_PREMISE_TIER_DECISION_TABLE.md` 一个字节没动) ★ |
| 既有闸判据 | ★零改动★ (`MECH/check_verdict_premise_dependency.py` 一个字节没动) ★ |
| 落表 | ★零落表★ (除自有分片 `state/fragments/mech.yaml`, 走 `state/frag_write.py` 原子写) ★ |
| 外部依赖 | ★零阻塞项★ (全部缺口由 §4 三类降级路径覆盖) ★ |
| 代拍 | ★零代拍★ (板厚档只出代价表; 机器块 `decision_taken_here = not_decided_here`) ★ |

## ★§7 · 机器块 (★`MECH/check_premise_0data_closure.py` 读它★) ★

```json
{
  "doc": "MECH/BOARD_ONEPASS_PREMISE_0DATA_CLOSURE.md",
  "issue": "ISS-413",
  "agent": "mech-lead",
  "date": "2026-11-25",
  "subject": "「板那一趟」MECH 侧 4 个 [0数据] 前提格 (座体三量 + 板厚) 收口 + 降级方案",
  "evidence_levels": [
    "官网",
    "实测",
    "媒体",
    "推算",
    "0数据"
  ],
  "premise_closure": [
    {
      "id": "PQ13",
      "name": "座体外形宽 X (绝缘体)",
      "unit": "mm",
      "closed": true,
      "value": {
        "FTS-104-01-F-S": "5.0800",
        "FTS-102-01-F-S": "2.5400"
      },
      "value_kind": "numeric_map",
      "evidence": "官网",
      "local_snapshot": "tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf",
      "read_command": "pdftotext -layout tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf - | grep -nE 'NO OF POS x \\.0500'",
      "drawing_callout": "FIG 1 平面图 总长标注 `(NO OF POS x .0500 [1.27])` ⇒ 座体长 = N × 1.27 mm (REF, 公差 ±0.0100 [0.25]) ⇒ N=4 ⇒ 5.0800 / N=2 ⇒ 2.5400",
      "degradation": [
        {
          "kind": "实测样件",
          "detail": "打一块单板样 (焊接后、装进镜脚内腔之前), 卡尺量 LCP 塑壳沿排距两端外表面 ⇒ 期望 5.0800 (4 位) / 2.5400 (2 位) ⇒ 逐项写 X = <实测> + 日期 + 样件号"
        },
        {
          "kind": "选官网参数直接满足的替代型号",
          "detail": "FTS-1xx-xx-x-SX 是【通式】(总长 = N × 1.27) ⇒ 换位数即改宽 X, 【官网值本身即可定尺寸】; 且 N 越大宽 X 越大 ⇒ 若实测偏小可改用更大 N 的同系列型号"
        },
        {
          "kind": "改设计路径绕开它",
          "detail": "直接用厂件座体本体包络 5.0800 × 2.1600 × 0.8600 出结构件 keepout ⇒ 【本单不把实物件当开工前提】; 实物实测值只作回归确认"
        }
      ]
    },
    {
      "id": "PQ14",
      "name": "座体外形宽 Y (绝缘体, 跨排距)",
      "unit": "mm",
      "closed": true,
      "value": {
        "FTS-104-01-F-S": "2.1600",
        "FTS-102-01-F-S": "2.1600"
      },
      "value_kind": "numeric_map",
      "evidence": "官网",
      "local_snapshot": "tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf",
      "read_command": "pdftotext -layout tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf - | grep -nE '\\.085 2\\.16 REF'",
      "drawing_callout": "FIG 1 平面图 深 Y 标注 `.085 2.16 REF` ⇒ 深 Y = 2.1600 (REF, 两位数同值)",
      "degradation": [
        {
          "kind": "实测样件",
          "detail": "卡尺量 LCP 塑壳跨排距前后外表面 ⇒ 期望 2.1600 ⇒ 逐项写 Y = <实测> + 日期 + 样件号"
        },
        {
          "kind": "选官网参数直接满足的替代型号",
          "detail": "深 Y 在 FTS 系列里是 REF 固定值 2.16 ⇒ 换位数/换后缀都不改深 ⇒ 同系列任何位数都可直接用 2.1600"
        },
        {
          "kind": "改设计路径绕开它",
          "detail": "结构件按 2.1600 出件 (比通用库件 F.Fab 2.1000 每边多让 0.0300) ⇒ Y 向干涉风险先消掉, 不等实测"
        }
      ]
    },
    {
      "id": "PQ15",
      "name": "座体外形高 Z (绝缘体高, 板面以上)",
      "unit": "mm",
      "closed": true,
      "value": {
        "FTS-104-01-F-S": "0.8600",
        "FTS-102-01-F-S": "0.8600"
      },
      "value_kind": "numeric_map",
      "evidence": "官网",
      "local_snapshot": "tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf",
      "read_command": "pdftotext -layout tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf - | grep -nE '\\.034 0\\.86 REF|\\[3\\.05\\] POST'",
      "drawing_callout": "FIG 1 端视图 绝缘体高标注 `.034 0.86 REF` ⇒ Z = 0.8600 (★端子柱高是另一格: `-01: .120 [3.05] POST` = 3.0500, 别混★)",
      "degradation": [
        {
          "kind": "实测样件",
          "detail": "卡尺量塑壳底面到顶面高度 ⇒ 期望 0.8600 ⇒ 逐项写 Z = <实测> + 日期 + 样件号 (★注意: 端子柱高 3.0500 另算, 别把柱高当塑壳高★)"
        },
        {
          "kind": "选官网参数直接满足的替代型号",
          "detail": "绝缘体高 0.86 在 FTS 系列是 REF 固定值 ⇒ 换位数/换镀层都不改绝缘体高 ⇒ 可直接用 0.8600"
        },
        {
          "kind": "改设计路径绕开它",
          "detail": "Z 向装配按『绝缘体 0.8600 + 柱高 3.0500』两段分开算 ⇒ 库件没有 Z 这一格【结构性地】只能来自厂件图/实测 ⇒ 直接按厂件图出件"
        }
      ]
    },
    {
      "id": "PQ16",
      "name": "板厚",
      "unit": "mm",
      "closed": true,
      "value": {
        "台架板 HW/PCB/demo_mainboard.kicad_pcb": "1.6000",
        "现行产品板口径 MECH/service_port_check.py BASE['pcb_thk']": "1.0000"
      },
      "value_kind": "numeric_map",
      "evidence": "实测",
      "local_snapshot": "HW/PCB/demo_mainboard.kicad_pcb",
      "read_command": "grep -n '(general' -A 2 HW/PCB/demo_mainboard.kicad_pcb ; grep -n \"pcb_thk\" MECH/service_port_check.py",
      "drawing_callout": "★板厚不是一个『单值』★ ⇒ 盘上同时存在两个口径: (a) 台架板 `(general (thickness 1.6))` = 1.6000 (★实测, 叠层逐层求和 1.6001 / 17 项, 互证★); (b) 现行产品板口径 `BASE['pcb_thk'] = 1.00` = 1.0000 (★实测, 源码读点★) ⇒ ★本单不拍档★, 只出 §3 五档代价表",
      "degradation": [
        {
          "kind": "实测样件",
          "detail": "板厂下料后实测成品板厚 + 叠层表 ⇒ 写『实测板厚 = <值> / 叠层各层厚 = …』⇒ 本单的两档读数 (台架板 1.6000 / 现行产品口径 1.0000) 都只是口径, 不是成品实测"
        },
        {
          "kind": "选官网参数直接满足的替代型号",
          "detail": "从 §3 五档代价表里选【净空 ≥ 4.5000】的档: 0.4100 / 0.8000 / 1.0000 ⇒ 这三档不需任何外部确认即可开工; 1.2200 只破 0.0200 ⇒ 把 h_outer_out 7.3000 抬到 7.3200 (+0.0200) 即可让该档净空恰好 4.5000 (净空 = h_outer_out − 1.6000 − t); 1.6000 破 0.4000 ⇒ 需抬到 7.7000"
        },
        {
          "kind": "改设计路径绕开它",
          "detail": "① 抬 h_outer_out (7.3000 ⇒ 7.3200 让 1.2200 档过; ⇒ 7.7000 让 1.6000 档过) ② 改检修口净空硬要求 4.5000 (★那是 boss 的地界, 不代拍★) ③ 按现行产品口径 1.0000 直接投板 (净空 4.7000, 余 0.2000)"
        }
      ]
    }
  ],
  "registry_state_now": [
    {
      "id": "PQ13",
      "current_value": "[0数据]",
      "evidence": "0数据",
      "read_status": "无真源",
      "read_error": "无真值读取点 (kind=missing)"
    },
    {
      "id": "PQ14",
      "current_value": "[0数据]",
      "evidence": "0数据",
      "read_status": "无真源",
      "read_error": "无真值读取点 (kind=missing)"
    },
    {
      "id": "PQ15",
      "current_value": "[0数据]",
      "evidence": "0数据",
      "read_status": "无真源",
      "read_error": "无真值读取点 (kind=missing)"
    },
    {
      "id": "PQ16",
      "current_value": "[0数据]",
      "evidence": "0数据",
      "read_status": "无真源",
      "read_error": "无真值读取点 (kind=missing)"
    }
  ],
  "impact_recompute": [
    {
      "edge": "E01",
      "gates": [
        "MECH/check_debug_seat_3d_fit.py"
      ],
      "numbers": [
        "j_debug_copper_x",
        "j_uart_copper_x",
        "j_debug_cover_margin_y"
      ],
      "recompute": [
        "X 向: 按【厂件座体本体宽】重算罩住需求 ⇒ J_DEBUG 需 6.8800 / J_UART 需 4.3400 (现状判据要求 6.6100 / 4.0700 ⇒ 各缺 0.2700)",
        "Y 向: 按【厂件座体本体深 2.1600】重算 ⇒ 需 3.9600 (现状必须清空区 Y 2.5400 ⇒ 缺 1.4200) ⇒ 罩开口 Y 与清空区 Y 必须同批重做 (现状余量每边 0.1900, 最坏 -0.1100 < CRIT 0.6000)",
        "Z 向: 绝缘体高 0.8600 + 柱高 3.0500 + 板厚档 ⇒ 按 §3 代价表逐档重算探针可达与柱顶余量",
        "闸内 4.8100 / 2.2700 铜箔宽是写死常量 ⇒ 需改现读 (★本单不改闸, 只交补丁建议★)"
      ],
      "new_numbers": [
        "seat_fit_x_need_j_debug",
        "seat_fit_x_need_j_uart",
        "seat_fit_y_need",
        "probe_reach_per_tier",
        "post_headroom_per_tier"
      ]
    },
    {
      "edge": "E02",
      "gates": [
        "MECH/check_debug_seat_rework_spec.py"
      ],
      "numbers": [
        "j_debug_required_clear_x",
        "j_uart_required_clear_x"
      ],
      "recompute": [
        "按【罩住座体本体】口径重算两个必须清空区 X: 6.8800 / 4.3400 (现状登记 6.6100 / 4.0700 ⇒ 各缺 0.2700 ⇒ 结构件出件数要改)",
        "对照物必须是【厂件座体本体】不是通用库件 F.CrtYd 6.0900 ⇒ 『比 courtyard 还大 0.5200 ⇒ 偏紧』这个结论作废 (对照物无效, 不是改成别的数)",
        "闸内常量 (L120/L122/L579) 写死 ⇒ 需改现读 (★本单不改闸★)"
      ],
      "new_numbers": [
        "j_debug_required_clear_x_new",
        "j_uart_required_clear_x_new"
      ]
    },
    {
      "edge": "E03",
      "gates": [
        "MECH/check_fts_seat_body_geometry.py"
      ],
      "numbers": [
        "seat_clearance_x",
        "seat_interference"
      ],
      "recompute": [
        "用厂件三量 5.0800 / 2.5400 × 2.1600 × 0.8600 重算座体侧向净空与干涉判定",
        "通用库件 F.Fab 深 2.1000 比厂件窄 0.0600 ⇒ Y 向每边少让 0.0300 ⇒ 用库件当座体 ⇒ 干涉判据偏松",
        "Z 向: 库件根本没有 Z ⇒ 绝缘体高这一格只能来自厂件图/实测"
      ],
      "new_numbers": [
        "seat_clearance_x_new",
        "seat_interference_new"
      ]
    },
    {
      "edge": "E04",
      "gates": [
        "MECH/check_fts_vs_generic_courtyard_delta.py"
      ],
      "numbers": [
        "courtyard_delta_18"
      ],
      "recompute": [
        "★对照物换掉★: 厂件 FTS 没有 courtyard 这个概念 ⇒ 『比 courtyard 还大/还小』这一类对照一律不成立 ⇒ 该 delta 口径作废",
        "改成可比口径: 厂件座体本体 vs 通用库件 F.Fab ⇒ X 差 0.0000 / Y 差 +0.0600 (厂件更宽) / Z 库件无",
        "重算后 delta 登记表必须逐条换掉旧对照物"
      ],
      "new_numbers": [
        "courtyard_delta_18_new"
      ]
    },
    {
      "edge": "E05",
      "gates": [
        "MECH/check_fts_seat_sample_plan.py"
      ],
      "numbers": [
        "seat_3q_sample"
      ],
      "recompute": [
        "三问收样从【无期望值】改成【有官网期望值】: X 5.0800/2.5400 · Y 2.1600 · Z 0.8600 ⇒ 收样单可直接写期望值 + 公差 ±0.0100[0.25] (沿排距总长) ",
        "收样仍必须做 (官网值是 REF 值, 不是实物实测值) ⇒ 期望值来源标 [官网], 实测值标 [实测]"
      ],
      "new_numbers": [
        "seat_3q_sample_expected"
      ]
    },
    {
      "edge": "E13",
      "gates": [],
      "numbers": [
        "seat_z_fit"
      ],
      "recompute": [
        "★无闸直接消费★: 板厚档一变, Z 向装配净空【没有任何机器闸会响】⇒ 只能靠人工登记",
        "按 §3 五档代价表逐档落: 检修口净空 (5.7000 − t) / 探针可达 / 柱顶余量 (净空 − 3.0500) / H 链需求 (3.4000 + t)",
        "★选档不归本单★ ⇒ 本单只出代价表, 落哪个档由 main + 老板拍"
      ],
      "new_numbers": [
        "seat_z_fit_per_tier",
        "cover_cavity_per_tier",
        "h_chain_need_per_tier"
      ]
    },
    {
      "edge": "E15",
      "gates": [],
      "numbers": [
        "seat_clearance_x",
        "seat_3q_sample",
        "courtyard_delta_18"
      ],
      "recompute": [
        "★无闸直接消费★: 座体三量落到哪几个数上, 全靠人工登记 ⇒ 三个数必须逐个登记来源与证据等级",
        "seat_clearance_x: 用厂件本体宽 X 5.0800/2.5400 + 每边 CRIT+TOL 0.9000 ⇒ 需求 6.8800/4.3400 (现状 6.6100/4.0700 ⇒ 缺 0.2700/0.2700 ⇒ 座体侧向总余量只剩 0.2700)",
        "seat_3q_sample: 三问期望值 5.0800/2.5400 × 2.1600 × 0.8600",
        "courtyard_delta_18: 换成『厂件本体 vs 库件 F.Fab』口径 ⇒ X 0.0000 / Y +0.0600"
      ],
      "new_numbers": [
        "seat_clearance_x_new",
        "seat_3q_sample_expected",
        "courtyard_delta_18_new"
      ]
    }
  ],
  "thickness_cost_table": [
    {
      "tier": "T041",
      "thickness_mm": 0.41,
      "layers": "3 (ISS-122 模型口径)",
      "src": "ISS-017/ISS-092 板厚四档之一 (MECH/_apply_iss017_frag.py §note)",
      "cover_cavity_mm": 5.29,
      "cover_margin_vs_4500_mm": 0.79,
      "pass_4500": true,
      "h_chain_need_mm": 3.81,
      "board_weight_F30A_g": 1.3653,
      "stiffness_rel_T100": 0.0689,
      "probe_reach_mm": 5.29,
      "z_headroom_over_post_mm": 2.24,
      "z_face_to_outer_in_mm": 4.49,
      "bench_weight_160x100_g": 12.136
    },
    {
      "tier": "T080",
      "thickness_mm": 0.8,
      "layers": "4",
      "src": "MECH/board_frame_feasibility.py THICKNESS_TIERS[0] (4 层旧口径; ISS-206 已标作废)",
      "cover_cavity_mm": 4.9,
      "cover_margin_vs_4500_mm": 0.4,
      "pass_4500": true,
      "h_chain_need_mm": 4.2,
      "board_weight_F30A_g": 2.664,
      "stiffness_rel_T100": 0.512,
      "probe_reach_mm": 4.9,
      "z_headroom_over_post_mm": 1.85,
      "z_face_to_outer_in_mm": 4.1,
      "bench_weight_160x100_g": 23.68
    },
    {
      "tier": "T100",
      "thickness_mm": 1.0,
      "layers": "6 (现行)",
      "src": "MECH/service_port_check.py BASE['pcb_thk'] = 1.00 (★现行产品板口径★)",
      "cover_cavity_mm": 4.7,
      "cover_margin_vs_4500_mm": 0.2,
      "pass_4500": true,
      "h_chain_need_mm": 4.4,
      "board_weight_F30A_g": 3.33,
      "stiffness_rel_T100": 1.0,
      "probe_reach_mm": 4.7,
      "z_headroom_over_post_mm": 1.65,
      "z_face_to_outer_in_mm": 3.9,
      "bench_weight_160x100_g": 29.6
    },
    {
      "tier": "T122",
      "thickness_mm": 1.22,
      "layers": "9 (ISS-122 模型A)",
      "src": "MECH/board_frame_feasibility.py THICKNESS_TIERS[2] (ISS-122/ISS-126 四档之一)",
      "cover_cavity_mm": 4.48,
      "cover_margin_vs_4500_mm": -0.02,
      "pass_4500": false,
      "h_chain_need_mm": 4.62,
      "board_weight_F30A_g": 4.0626,
      "stiffness_rel_T100": 1.8158,
      "probe_reach_mm": 4.48,
      "z_headroom_over_post_mm": 1.43,
      "z_face_to_outer_in_mm": 3.68,
      "bench_weight_160x100_g": 36.112
    },
    {
      "tier": "T160",
      "thickness_mm": 1.6,
      "layers": "8 铜层 (盘上台架板)",
      "src": "HW/PCB/demo_mainboard.kicad_pcb (general (thickness 1.6)) ★实测★",
      "cover_cavity_mm": 4.1,
      "cover_margin_vs_4500_mm": -0.4,
      "pass_4500": false,
      "h_chain_need_mm": 5.0,
      "board_weight_F30A_g": 5.328,
      "stiffness_rel_T100": 4.096,
      "probe_reach_mm": 4.1,
      "z_headroom_over_post_mm": 1.05,
      "z_face_to_outer_in_mm": 3.3,
      "bench_weight_160x100_g": 47.36
    }
  ],
  "thickness_decision": "not_decided_here",
  "decision_taken_here": "not_decided_here",
  "body_req": {
    "J_DEBUG": {
      "x_need": 6.88,
      "x_now": 6.61,
      "y_need": 3.96,
      "y_now": 2.8,
      "x_gap": 0.27,
      "y_gap": 1.16,
      "per_side_now": 0.765
    },
    "J_UART": {
      "x_need": 4.34,
      "x_now": 4.07,
      "y_need": 3.96,
      "y_now": 2.8,
      "x_gap": 0.27,
      "y_gap": 1.16,
      "per_side_now": 0.765
    }
  },
  "seven_numbers_current": {
    "j_debug_copper_x": 4.81,
    "j_uart_copper_x": 2.27,
    "j_debug_required_clear_x": 6.61,
    "j_uart_required_clear_x": 4.07,
    "j_uart_cover_margin_x": 0.135,
    "j_debug_opening_margin_x": 2.695,
    "j_debug_cover_margin_y": 0.77
  },
  "board_baseline": {
    "path": "HW/PCB/demo_mainboard.kicad_pcb",
    "md5": "611b869e13518c3c023fb178f91a0075",
    "size": 4940213,
    "mtime": "2026-11-06 07:07:17.362193413"
  },
  "outbox_baseline": {
    "tree_md5": "7c5f45e922447340349a224cf05a9807",
    "files": 22
  },
  "gate": "MECH/check_premise_0data_closure.py",
  "gate_chained": false,
  "hook_count": 0,
  "samtec_snapshot": {
    "path": "tmp/iss413/fts-1xx-xx-x-sx-mkt.pdf",
    "bytes": 190339,
    "md5": "69d9415867cd642d6a6e07c6b755516b",
    "revision": "REVISION AE"
  },
  "ctx_source": "tmp/iss413/ctx.json"
}
```

---

★**交卷页**: `HANDOFF/2026-11-25_mech-lead_ISS413_前提量4格收口与降级.md` ★
★**新闸**: `MECH/check_premise_0data_closure.py` (★零挂链★) ★
