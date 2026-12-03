# BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA · 「板那一趟」板侧项全集的【增量差集】审计

> ★**单号**: ISS-431 · ★**派活**: 项目总工 (main / moli) · ★**执笔**: hw-lead (硬件总工) · ★**日期**: 2026-11-30
> ★**性质**: ★**纯查证 + 纯分析 + 新建真相页 + 新建机器闸 + 自有分片收口** ★ ⇒ ★**零写板 · 零落表 · 零改既有闸判据 · 零改既有脚本 · 零改既有页正文 · 零挂链 · 零外发 · 不代拍 · 不自签 `state/issue_log.yaml`** ★
> ★**上游**: ISS-412 (hw-lead, main 2026-11-25 06:40 已签收 · 真相页 `HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` · 闸 `HW/check_onepass_veto_to_boardside_gap.py`) ★
> ★**本单与 ISS-412 的关系**: ★**ISS-412 判的是「否决项 → 板侧项全集」这一个方向 (静态差集) ★ ⇒ ★**本单判的是「★新签收单带来的板侧动作 → 板侧项全集★」这一个方向 (增量差集) ★ ⇒ ★**两者是同一条病 (板侧项全集漏项 ⇒ 板 md5 变第二次) 的两个入口** ★

---

## §0 · 一句话结论 + 本单补的是哪几条

### ★§0-1 · 一句话结论★

★★**「ISS-412 签收之后, 【板侧项全集】又漏了新东西 —— 而且漏的【不止题面说的 2 条】, 是 4 条: ① `ID_DETECT_0`/`ID_DETECT_1` 编码网络重做 (ISS-427) ② `LIGHT_5V` 相机 VCC5V 板面 5V 源缺失 + 走线重画 (ISS-427) ③ `LED_G`/`LED_G_D` 逃逸策略 (ISS-427) ④ `TP_CSI_*` 四只 TP 落位挪出承载区 (ISS-430) ★★ ⇒ ★★这 4 条在【清单页 33 条 items · 作业包 §0.2 ③ 7 子项 · 26 个 MARKERS】三处承载的命中数【全是 0】⇒ ★★现在按「板只改一次」那一趟开工, 这 4 条会【漏做】⇒ 板 md5 变第二次 (2-4 周 + 一批板的钱 + 一轮留证链作废)★★ ★★**

### ★§0-2 · 本单补的是哪几条 (逐条 = §2 主表的 4 条)★

| # | ★**板侧动作 (一句话)** ★ | ★**来源单** ★ | ★**落进步** ★ | ★**板 md5 是否变** ★ | ★**该进哪一处承载** ★ |
|---|---|---|---|---|---|
| ★**Δ1** ★ | ★**`ID_DETECT_0`/`ID_DETECT_1` 的【编码网络】重做: 现状 10k 上拉到 `VDD_3V3_IO` (3.3V) 打进 1.8V 域 SARADC = 过压, 且只有 2 态 ⇒ 改成 0~1.8V 内的分压码** ★ | ★**ISS-427** ★ | ★**S2** (落表) + ★**S6** (板侧同步) ★ | ★**会变** ★ | ★**清单页 items (新 `B34_*`) + `SOURCES` 加 ISS-427** ★ |
| ★**Δ2** ★ | ★**`LIGHT_5V` 相机 VCC5V 板面【无源】: 整网只有 3 个焊盘 (`D_ESD_LIGHT.1` / `CONN_CAM.30` / `CONN_CAM.31`) + 1 段铜 ⇒ 5V 源没落成器件 + 走线要重画** ★ | ★**ISS-427** ★ | ★**S2** (落表) + ★**S6** (落位/走线) ★ | ★**会变** ★ | ★**清单页 items (新 `B35_*`) + `SOURCES` 加 ISS-427** ★ |
| ★**Δ3** ★ | ★**`LED_G` 逃逸策略: `J_SOM_P4` 0.40 mm 针距把 `LED_G` 掐到 0.200 mm 边缘净距 ⇒ 挪 `D_LED_G` 解不了 ⇒ 要换层 / 换过孔 / 让 `LED_B` 改道; 连带 `LED_G_D` 段长 93.492727 mm** ★ | ★**ISS-427** ★ | ★**S6** (落位) + ★**S8** (布线) ★ | ★**会变** ★ | ★**清单页 items (新 `B36_*`) + `SOURCES` 加 ISS-427** ★ |
| ★**Δ4** ★ | ★**`TP_CSI_*` 四只 TP 落位挪出 `SOM_AREA` 承载区 (框外净空 ≥ 0.60 mm) + 3 个已布铜网重布** ★ | ★**ISS-430** ★ | ★**S6** (落位) + ★**S8** (重布) ★ | ★**会变** ★ | ★**清单页 items (新 `B37_*`) + `SOURCES` 加 ISS-430** ★ |

★**★⇒ 与题面的差异 (★本单自曝·不藏★)**: ★**题面说 ISS-427 只带出 1 条 (`ID_DETECT_0/1`) ⇒ 本单实读 ISS-427 交卷页 §5 死因归属表, 发现它把【3 条板侧动作】都归给了 hw-lead (`ID_DETECT_0/1` 编码网络 / `LIGHT_5V` 5V 源 / `LED_G` 逃逸策略) ⇒ ★**本单的 Δ1/Δ2/Δ3 三条都出自 ISS-427, Δ4 出自 ISS-430** ★ ⇒ ★**题面少算了 2 条 (Δ2 / Δ3)★** ★

---

## §1 · 题面基线复现 (★本单自己实跑一遍, 不抄题面读数★)

★**命令 + 逐字输出★**

### ★§1-1 · ① 清单页 items 条数★

```bash
$ grep -o -E '"(B[0-9]{2}_[A-Z0-9_]+)"' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | sort -u | wc -l
33
$ grep -o -E '"(B[0-9]{2}_[A-Z0-9_]+)"' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | sort -u | head -3
"B01_REF_SUFFIX"
"B02_C_VBUS_GND"
"B03_ULDO_S28_PAD3"
$ grep -o -E '"(B[0-9]{2}_[A-Z0-9_]+)"' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | sort -u | tail -3
"B31_P7_TARGET"
"B32_V2_NET_RENAME"
"B33_PIN_LAND_1P27"
$ grep -c -E 'B3[45]' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md
0
```

★**⇒ items = 33 条 (`B01_REF_SUFFIX` … `B33_PIN_LAND_1P27`) ⇒ `B34`/`B35`/`B36`/`B37` 从未被用过** ★

### ★§1-2 · ② 作业包 §0.2 ③ 子项数★

```bash
$ grep -n '板侧改动清单' HW/PCB/BOARD_ONEPASS_WORKPACKET.md | head -1
47:| ★**③** ★ | ★**板侧改动清单 (★一次做完, 板 md5 只变一次★)** ★ | ★**① `Q_PG` 三根线重画 ... ⑦ `corner_radius` 死参数清掉 (★E-2·零板改★)** ★ | ★**本单 (★S1~S13 一次跑完★)** ★ |
```

★**该行长度 = 565 字符 · 逐字含 ①~⑦ 七个编号 ⇒ 7 个子项 (★`⑦` 被既有覆盖度闸 `WP02_ZERO_BOARD_CHANGE` 登记为「零板改项」⇒ 不进板侧项全集★)** ★

★**本单实跑该行逐 token 在位检查 (★`python3` 读行 + 逐字 in 判定★)**:

| token | 在 §0.2 ③ 那一行? |
|---|---|
| `Q_PG` | ★**True** ★ |
| `LIGHT_5V` | ★**False** ★ |
| `D_ESD_LIGHT` | ★**False** ★ |
| `逃逸` | ★**False** ★ |
| `J_SOM_P4` | ★**False** ★ |
| `ID_DETECT` | ★**False** ★ |
| `TP_CSI` | ★**False** ★ |
| `LED_B` | ★**False** ★ |

### ★§1-3 · ③ `MARKERS` 数 + ④ `SOURCES` 集 (★AST 实读, 不抄★)**

```bash
$ python3 -c "import re;src=open('HW/check_onepass_preflight_coverage.py').read();
  m=re.search(r'MARKERS = \[(.*?)\]', src, re.S);
  print('MARKERS count =', len(re.findall(r'\"([^\"]+)\"', m.group(1))))"
MARKERS count = 26
  has U_EN_SW: True | has U_PWR_SW: False
SOURCES count = 11
['ISS-239', 'ISS-241', 'ISS-244', 'ISS-247', 'ISS-266', 'ISS-269', 'ISS-271',
 'ISS-274', 'ISS-276', 'ISS-283', 'ISS-290']
  ISS-354 in SOURCES: False
  ISS-412 in SOURCES: False
  ISS-427 in SOURCES: False
  ISS-430 in SOURCES: False
```

★**⇒ `MARKERS` = 26 个 (含 `U_EN_SW` 不含 `U_PWR_SW`) · `SOURCES` = 11 个 ⇒ ★**`ISS-354`/`ISS-412`/`ISS-427`/`ISS-430` 四个来源单全部不在 `SOURCES` 里** ★

### ★§1-4 · ⑤ 三个页面的 `ID_DETECT_0`+`TP_CSI` 命中数★

```bash
$ for f in HW/PCB/BOARD_ONEPASS_PREFLIGHT.md HW/PCB/BOARD_ONEPASS_WORKPACKET.md \
           HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md HW/PCB/BOARD_ONEPASS_COMMIT_ORDER.md; do
    printf "%-60s %s\n" "$f" "$(grep -c 'ID_DETECT_0\|ID_DETECT_1' $f)"; done
HW/PCB/BOARD_ONEPASS_PREFLIGHT.md                            0
HW/PCB/BOARD_ONEPASS_WORKPACKET.md                           0
HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md          0
HW/PCB/BOARD_ONEPASS_COMMIT_ORDER.md                         0

$ for f in ...同上...; do printf "%-60s %s\n" "$f" "$(grep -c 'TP_CSI' $f)"; done
HW/PCB/BOARD_ONEPASS_PREFLIGHT.md                            0
HW/PCB/BOARD_ONEPASS_WORKPACKET.md                           0
HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md          0
HW/PCB/BOARD_ONEPASS_COMMIT_ORDER.md                         0
```

### ★§1-5 · ⑥ 增量来源面 (★本单自己从台账实读, 不抄题面★)★

```bash
$ python3 -c "import yaml;d=yaml.safe_load(open('state/issue_log.yaml'));..."
```

★**读数**: ★**ISS-412 的 `verify_date` = `2026-11-25 06:40`** ★ ⇒ ★**本单把「增量窗口」定义为「台账里 `status ∈ {verified, closed}` 且 `verify_date` 严格晚于 ISS-412 的 `verify_date` 的单」** ★ ⇒ ★**该窗口内共 14 单签收** ★:

| 来源单 | 签收时间 | owner | 是否带出**新的**板侧动作 (★本单判定★) |
|---|---|---|---|
| ISS-414 | 2026-11-25 07:2x | hw-lead | ★**否** (★是 ISS-412 那 6 处补丁的【沙盒预演】, 不新增板侧动作; 补丁本身已被 ISS-412 记为待落★) ★ |
| ISS-415 | 2026-11-25 07:2x | mech-lead | ★**否** (★板厚档 × 净空口径矩阵, 板厚是板框/叠层口径, 不是板侧改动项★) ★ |
| ISS-416 | 2026-11-25 07:2x | sw-lead | ★**否** (★SW 侧静默跳过兜底闸, 纯软件★) ★ |
| ISS-420 | 2026-11-30 | hw-lead | ★**否** (★S8 布线归零的【可布通性预演】, 是对既有 45 断点的读数与方案, 不新增板侧改动项★) ★ |
| ISS-421 | 2026-11-29 22:3x | mech-lead | ★**否** (★MECH 判决链 fail-closed 化★) ★ |
| ISS-422 | 2026-11-29 22:3x | sw-lead | ★**否** (★改名漂移检测★) ★ |
| ISS-423 | 2026-11-30 | mech-lead | ★**否** (★方案 C1 结构侧可行域 —— 【被 main 判死】★) ★ |
| ISS-424 | 2026-11-30 | sw-lead | ★**部分 (★已被 ISS-427 吸收并展开成 Δ1/Δ2/Δ3★)** ★ |
| ISS-425 | 2026-11-30 | hw-lead | ★**否** (★方案 C3 的板面几何【可行性预演】, 是待老板拍的口径, 不是已定的板侧动作★) ★ |
| ISS-426 | 2026-11-30 | mech-lead | ★**否** (★方案 C3 结构侧代价★) ★ |
| ★**ISS-427** ★ | ★**2026-11-30** ★ | sw-lead | ★**★是 —— Δ1 + Δ2 + Δ3 三条★★** ★ |
| ISS-428 | 2026-11-30 | sw-lead | ★**否** (★C4 死因源去硬编码, SW 侧★) ★ |
| ISS-429 | 2026-11-30 | mech-lead | ★**否** (★方案 C2 结构侧代价★) ★ |
| ★**ISS-430** ★ | ★**2026-11-30** ★ | hw-lead | ★**★是 —— Δ4 一条★★** ★ |

★**★⇒ 本单实读结论: 增量窗口 14 单里, 【只有 ISS-427 和 ISS-430 带出了新的板侧动作】⇒ 与题面口径一致; ★**但 ISS-427 带出的是 3 条不是 1 条 ⇒ 题面少算 Δ2 / Δ3 两条**★ ★

### ★§1-6 · ⑦ 板指纹基线 (★收工前必须逐字复核★)★

```bash
$ md5sum HW/PCB/demo_mainboard.kicad_pcb
611b869e13518c3c023fb178f91a0075  HW/PCB/demo_mainboard.kicad_pcb
$ stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb
4940213 2026-11-06 07:07:17.362193413 +0800
$ md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
6aee500e60ba0732f83a9cf557ba90ab  HW/netlist_v1.csv
9174309df1ec9411ac8e8d9e80ee386a  HW/netlist_v1_pins.csv
5b9993992405904a60ac96a020b375d8  HW/BOM_v1.csv
```

---

## §2 · ★增量差集主表 (★本单的核心交付物★)★

### ★§2-1 · 主表 (逐条: 板侧动作 × 该进哪一处承载 × 判据命令 × 落进步 × 板 md5 是否变 × 来源单 × 证据等级)★

| ★**#** ★ | ★**板侧动作** ★ | ★**该进哪一处承载** ★ | ★**判据命令 (可实跑)** ★ | ★**落进步** ★ | ★**板 md5 是否变** ★ | ★**来源单** ★ | ★**证据等级** ★ |
|---|---|---|---|---|---|---|---|
| ★**Δ1** ★ | ★**`ID_DETECT_0`/`ID_DETECT_1` 编码网络重做**: 现状 `R_PU_ID0`/`R_PU_ID1` = 10k 上拉到 `VDD_3V3_IO` (3.3V) ⇒ 打进 1.8V 域 SARADC = 过压; 且「上拉 + 0Ω 跳线到 GND」只有 2 态 ⇒ 要改成 0~1.8V 内的分压码 (网表语义同时从「GPIO 编码 (2 位) / 电平 3.3V」改成「ADC 电压码 / 1.8V 域」)** ★ | ★**① 清单页 items ⇒ 新增 `B34_ID_DETECT_ENC` (★`source_iss` = `ISS-427`★) ★<br>★**② `SOURCES` ⇒ 加 `ISS-427` (★否则 T4 判「来源不明」★) ★<br>★**③ `MARKERS` ⇒ 加 `R_PU_ID0` (★`R_ID_JMP0` 已被 `R_BAT_DET_1` 之外的判据覆盖不到★) ★<br>★**④ 作业包 §0.2 ③ ⇒ 建议加第 8 子项 ⑧** ★ | ★`bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('R_PU_ID0','R_PU_ID1','R_ID_JMP0','R_ID_JMP1')])"`<br>★+ `grep -n 'ID_DETECT' HW/netlist_v1.csv` ★ | ★**S2** (网表/BOM 落表) ★<br>★**S6** (板侧同步: 值改 ⇒ 铜不变·但 Value 属性写进 pcb) ★ | ★**会变** ★<br>★(`Value` 属性写进 `.kicad_pcb`, 已在盘上逐字验证: `(property "Value" "10k ±1%"` ★L2216/2735/3291★) ★ | ★**ISS-427** ★ | ★**[实测]** (板面读数 + 官网 Table 3-16) ★<br>★**[官网]** (RK3572 datasheet §3.10 Table 3-16 `Anglog Input Range AIN AVSS18 NA AVDD18 V`) ★ |
| ★**Δ2** ★ | ★**`LIGHT_5V` 相机 VCC5V 板面【无源】+ 走线要重画**: 整网只有 3 个焊盘 (`D_ESD_LIGHT.1` / `CONN_CAM.30` / `CONN_CAM.31`) + **1 段铜** ⇒ 相机 VCC5V 没有 5V 源落焊盘 ⇒ 要在板面补一颗真 5V 源器件 + 走线重画; 连带 `D_ESD_LIGHT` 现为「ESD 阵列 [待选型]」2 脚 DNP 件** ★ | ★**① 清单页 items ⇒ 新增 `B35_LIGHT_5V_SOURCE` (★`source_iss` = `ISS-427`★) ★<br>★**② `SOURCES` ⇒ 加 `ISS-427`** ★<br>★**③ `MARKERS` ⇒ 加 `LIGHT_5V` + `D_ESD_LIGHT`** ★<br>★**④ 作业包 §0.2 ③ ⇒ 建议加第 8 子项 ⑧ (与 Δ1 合并为一条, 或拆两条)** ★ | ★`bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference()=='D_ESD_LIGHT']); print('LIGHT_5V segs =', sum(1 for t in b.GetTracks() if t.GetNetname()=='LIGHT_5V'))"`<br>★+ `grep -n 'LIGHT_5V' HW/netlist_v1.csv` ★ | ★**S2** (落表: 补 5V 源器件) ★<br>★**S6** (落位 + 走线) ★ | ★**会变** ★<br>★(新器件 ⇒ 封装数 +1 ⇒ 重出板) ★ | ★**ISS-427** ★ | ★**[实测]** (板面读数: 3 焊盘 + 1 铜段) ★<br>★**[推算]** (「补一颗真 5V 源」是死因归属, 具体选型未拍) ★ |
| ★**Δ3** ★ | ★**`LED_G` 逃逸策略**: `J_SOM_P4` 0.40 mm 针距把 `LED_G` 掐到 **0.200 mm 边缘净距** ⇒ 挪 `D_LED_G` 一根汗毛都解不了 ⇒ 要换层 / 换过孔 / 让 `LED_B` 改道; 连带 `LED_G_D` 段长 **93.492727 mm** (且 `LED_G_D` 铜段数 = 0)** ★ | ★**① 清单页 items ⇒ 新增 `B36_LED_G_ESCAPE` (★`source_iss` = `ISS-427`★) ★<br>★**② `SOURCES` ⇒ 加 `ISS-427`** ★<br>★**③ `MARKERS` ⇒ 加 `LED_G_D`** ★<br>★**④ 作业包 §0.2 ③ ⇒ 建议加第 8 子项 ⑧ (或 ⑨)** ★ | ★`bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(p.GetNumber(), p.GetNetname(), round(p.GetBoundingBox().GetLeft()/1e6,4), round(p.GetBoundingBox().GetRight()/1e6,4)) for f in b.GetFootprints() if f.GetReference()=='J_SOM_P4' for p in f.Pads() if p.GetNumber() in ('19','21')])"`<br>★+ `grep -c 'LED_G_D' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` ★ | ★**S6** (落位/层分配) ★<br>★**S8** (布线归零 45→0) ★ | ★**会变** ★<br>★(换层/过孔/走线改道 ⇒ 重出板) ★ | ★**ISS-427** ★ | ★**[实测]** (板面读数: 中心距 0.4000 mm / 边缘净距 0.2000 mm; `LED_G_D` 铜段 = 0) ★<br>★**[推算]** (逃逸方式三选一未拍) ★ |
| ★**Δ4** ★ | ★**`TP_CSI_*` 四只 TP 落位挪出 `SOM_AREA` 承载区** (框外, 净空 ≥ CRIT 0.60 mm) + 3 个已布铜网重布: `CSI_D0_CK_P` 229 段 / `CSI_D0_CK_N` 198 段 / `CSI_D0_D0_P` 165 段; `CSI_D0_D0_N` 自身网 **0 铜** ⇒ 挪它零额外代价** ★ | ★**① 清单页 items ⇒ 新增 `B37_TP_CSI_RELOC` (★`source_iss` = `ISS-430`★) ★<br>★**② `SOURCES` ⇒ 加 `ISS-430`** ★<br>★**③ `MARKERS` ⇒ 加 `TP_CSI_D0_N` (★`TP_CSI` 四只里挑一只进标记集, 否则四只都抓不到★) ★<br>★**④ 作业包 §0.2 ③ ⇒ 建议加第 8 子项 ⑧ (或 ⑨)** ★ | ★`bash state/pcbnew_py.sh -c "import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetPosition().x/1e6, f.GetPosition().y/1e6) for f in b.GetFootprints() if f.GetReference().startswith('TP_CSI')])"`<br>★+ `python3 HW/check_som_area_overlap.py` ★ | ★**S6** (落位: 改生成器 TP 落位候选表) ★<br>★**S8** (重布 3 网) ★<br>★**S9/S10** (基线 + Gerber 重出) ★ | ★**会变** ★<br>★(4 个封装位置变 ⇒ 重出板 ⇒ Gerber/钻孔/CPL/装配/3D/D356 全套重出) ★ | ★**ISS-430** ★ | ★**[实测]** (板面读数: 四只 TP 全在 y=55.300 / 框内; 三网铜段 229/198/165; `CSI_D0_D0_N` = 0 段) ★ |

### ★§2-2 · 每条落在三处承载的实测命中数 (★全部 0 ⇒ 就是差集★)★

| ★**动作** ★ | ★**清单页 33 items** ★ | ★**作业包 §0.2 ③ 7 子项** ★ | ★**26 个 MARKERS** ★ | ★**`SOURCES`** ★ |
|---|---|---|---|---|
| ★**Δ1** `ID_DETECT_0`/`ID_DETECT_1` ★ | ★**0** ★ (`grep -c 'ID_DETECT'` = 0) | ★**0** ★ | ★**0** ★ | ★**无 `ISS-427`** ★ |
| ★**Δ2** `LIGHT_5V` / `D_ESD_LIGHT` ★ | ★**0** ★ (`grep -c 'LIGHT_5V'` = 0 · `D_ESD_LIGHT` = 0) | ★**0** ★ | ★**0** ★ | ★**无 `ISS-427`** ★ |
| ★**Δ3** `LED_G` 逃逸 / `LED_G_D` ★ | ★**部分命中 13/3/5** ★ (★但那是 B16 `LED_G_OPTO` 与 B30 `LED_BRIGHTNESS` 在讲【别的事】—— 见下方说明★) | ★**0** ★ | ★**0** ★ (`LED_G` 不在 26 个 MARKERS 里; 在的是 `D_LED_G`) | ★**无 `ISS-427`** ★ |
| ★**Δ4** `TP_CSI_*` ★ | ★**0** ★ | ★**0** ★ | ★**0** ★ | ★**无 `ISS-430`** ★ |

★**★⇒ Δ3 要特别说明 (★防误判★)**: ★**清单页里 `LED_G`/`LED_B`/`LED_G_D`/`R_LED_G` 确实有命中 (13/5/3/6 次) ⇒ 但逐条读过那几条 item 之后, 它们讲的是【别的事】: `B16_LED_G_OPTO` 讲的是「把 `D_LED_G` 落位归一到 LED 落位带」, `B30_LED_BRIGHTNESS` 讲的是「R 值已落表, 板那一趟只须重出 BOM」⇒ ★**没有一条讲「`J_SOM_P4` 0.40 mm 针距 ⇒ 逃逸策略」⇒ 这是一条【同位号 · 不同动作】的差集 (★与 ISS-412 的 GAP-2 同型★)** ★ ⇒ ★**⇒ Δ3 判定为差集, 依据是【逐条读过 item 正文】而不是【只看命中数】★★ ★

### ★§2-3 · Δ1/Δ2 的板面实读证据 (★本机 pcbnew 10.0.8 现读, 零抄报告★)★

```bash
$ bash state/pcbnew_py.sh tmp/iss431/probe_id_detect.py
  R_PU_ID1: value='10k ±1%' pos=(93.30, 17.50)
      pad1: net='ID_DETECT_1'   pad2: net='VDD_3V3_IO'
  R_PU_ID0: value='10k ±1%' pos=(83.70, 17.50)
      pad1: net='ID_DETECT_0'   pad2: net='VDD_3V3_IO'
  TP_ID: value='测试点' pos=(75.70, 17.50)
      pad1: net='ID_DETECT_0'
  R_ID_JMP0: value='0Ω (跳线位)' pos=(78.90, 17.50)
      pad1: net='ID_DETECT_0'   pad2: net='GND'
  R_ID_JMP1: value='0Ω (跳线位)' pos=(88.50, 17.50)
      pad1: net='ID_DETECT_1'   pad2: net='GND'
  → ID_DETECT_0: seg=42  ID_DETECT_1: seg=20   ★(两网【已经部分布了铜】, 不是零铜★)
  → 1.8V 域候选网名实读 = ['LIGHT_1V8', 'VDD_1V8_IO']
  → J_SOM_P1 pad32: net='ID_DETECT_0'   pad36: net='ID_DETECT_1'
```

```bash
$ bash state/pcbnew_py.sh tmp/iss431/probe_light5v_ledg.py
  D_ESD_LIGHT.1 net=LIGHT_5V bbox x[89.100..89.700] y[56.150..57.050]
  CONN_CAM.30   net=LIGHT_5V bbox x[93.263..93.537] y[50.950..51.850]
  CONN_CAM.31   net=LIGHT_5V bbox x[93.763..94.037] y[50.950..51.850]
  LIGHT_5V 铜段数 = 1
  D_ESD_LIGHT value='ESD 阵列 [待选型]' at (89.85,56.80) pad1=LIGHT_5V pad2=GND
  → 板上【没有任何一颗 5V 源器件的焊盘挂在这张网上】⇒ 相机 VCC5V 无源 (★[实测]★)

$ bash state/pcbnew_py.sh tmp/iss431/probe_tp_frame.py
  J_SOM_P4 pad19: net='LED_G' x[31.1000..31.3000] center=31.2000
  J_SOM_P4 pad21: net='LED_B' x[30.7000..30.9000] center=30.8000
  ⇒ 中心距 = 0.4000 mm ; 边缘净距 = 0.2000 mm
  TP_DSI_D3_P: net='DSI_D0_D3_P' ⇒ 距 x=76.00 框边 0.0100 mm
  TP_ID:       net='ID_DETECT_0'  ⇒ 距 x=76.00 框边 0.0100 mm
  TP_PG_VCORE: net='PG_AND'       ⇒ 距 x=76.00 框边 0.0100 mm
```

### ★§2-4 · DRC 现状 (★沙盒副本跑, 真盘零写★)★

```bash
$ cp HW/PCB/demo_mainboard.kicad_pcb tmp/iss431/drc/board.kicad_pcb
$ kicad-cli pcb drc --format json -o tmp/iss431/drc/drc.json tmp/iss431/drc/board.kicad_pcb
Found 0 violations
Found 45 unconnected items
```

★**逐字读数**: ★**`violations` = 0 · `unconnected_items` = 45** ★ ★**`ID_DETECT_0` / `ID_DETECT_1` / `LIGHT_5V` / `LED_G` / `LED_G_D` / `PWR_GOOD` / `Q_PG` 全部在 45 断点里 (逐条命中见下)** ★:

| # | 断点两端 |
|---|---|
| #2 | ★`Pad 30 [LIGHT_5V] of CONN_CAM` ‖ `Pad 1 [LIGHT_5V] of D_ESD_LIGHT`★ |
| #5 | ★`Pad 2 [PWR_GOOD] of R_PU_PG` ‖ `Pad 3 [PWR_GOOD] of Q_PG`★ |
| #8 | ★`Pad 36 [ID_DETECT_1] of J_SOM_P1` ‖ `Track [ID_DETECT_1] on F.Cu`★ |
| #12 | ★`Via [ID_DETECT_0] on F.Cu - B.Cu` ‖ `Pad 32 [ID_DETECT_0] of J_SOM_P1`★ |
| #28 | ★`Pad 19 [LED_G] of J_SOM_P4` ‖ `Track [LED_G] on F.Cu, length 3.0067 mm`★ |
| #37 | ★`Pad 2 [LED_G_D] of R_LED_G` ‖ `Pad 1 [LED_G_D] of D_LED_G`★ |

★**★⇒ 45 断点里有 6 条直接落在这 4 条新动作上 ⇒ 「板只改一次」那一趟的 S8 (unconnected 45→0) 要靠这 4 条动作才可能归零 ⇒ ★★这 4 条不是「可选项」, 是「S8 的前置」★★ ★

---

## §3 · ISS-412 那 5 条差集的现状复核 (★今天还在不在全集里? ★逐条机器读★)

### ★§3-1 · 逐条复核 (★本单自己实跑, 用 ISS-412 真相页机器块里的 `probe_tokens` 现读三处承载★)★

```bash
$ python3 tmp/iss431/probe_legacy5.py
  A-SILK-SOM-PIN1 (GAP-1): item=None wp02_3=False markers=False ⇒ 覆盖=False
  A-LAND-LOADSW  (GAP-2): item=None wp02_3=False markers=False ⇒ 覆盖=False
  A-FP-5REF-SWAP  (GAP-3): item=None wp02_3=False markers=False ⇒ 覆盖=False
  A-FP-6LDO-TPS7A20 (GAP-4): item=None wp02_3=False markers=False ⇒ 覆盖=False
  A-PADNET-Q1Q2  (GAP-5): item=None wp02_3=False markers=False ⇒ 覆盖=False
```

★**⇒ 5 条差集【至今一条都没进全集】⇒ 与 ISS-412 签收时完全一致 (★没有任何一条被 main 或任何人补进去★)** ★

### ★§3-2 · ISS-412 闸的裸跑读数 (★rc 用 `> 文件 2>&1; echo $?` 捕获, 不用管道尾巴★)★

```bash
$ python3 HW/check_onepass_veto_to_boardside_gap.py > /tmp/iss431_veto_bare.txt 2>&1; echo "rc=$?"
rc=1
```

★**逐字读数 (末段)**: ★**`差集项 4 字段 (板侧动作/判据命令/落进步/板 md5 是否变) 齐全: ✔` · `T4 覆盖度闸盲区点名 ❌` · 盲区 5 条 (GAP-1~GAP-5) 逐条点名 · `T5 零挂链 + 板指纹自证 ✔ 通过` · 末行 `❌ 不通过 —— ★★板侧项全集漏了否决项的板侧动作 ⇒ 板那一趟照 §2+§0.2③ 做会漏做 ⇒ 板 md5 变第二次★★`** ★

### ★§3-3 · 与本单新发现的关系: ★是同型复发还是不同型?★

★**结论: ★同型复发 (★病根同一个, 入口不同★)★★

| 维度 | ★**ISS-412 的 5 条** ★ | ★**本单的 4 条 (Δ1~Δ4)** ★ | ★**同型?** ★ |
|---|---|---|---|
| 病根 | ★**板侧动作没进「板侧项全集」三处承载** ★ | ★**同一个** ★ | ★**是** ★ |
| 入口 | ★**「否决项 → 全集」 (静态差集: 下料前一票否决项本来就在清单页里, 只是没被展开成板侧动作)** ★ | ★**「新签收单 → 全集」 (增量差集: 板侧动作是新单【新带出来的】, 从来没人把它登记过)** ★ | ★**否 (入口不同)** ★ |
| 触发时机 | ★**ISS-412 交卷时 (11-25)** ★ | ★**ISS-427 (11-30 01:55) + ISS-430 (11-30 03:15) 签收之后** ★ | ★**否** ★ |
| 后果 | ★**同一句: 板 md5 变第二次** ★ | ★**同一句** ★ | ★**是** ★ |
| ★**能不能靠「只查新单」糊过去** ★ | ★**不能** ★ | ★**不能** ★ | ★**是 ⇒ 这就是本闸 T3 必须把老 5 条一并纳入判据的原因** ★ |

★**★⇒ 所以本单的新闸必须【双向】判: ★**T2 判增量 (Δ1~Δ4) + T3 判老账 (ISS-412 的 5 条) ★★⇒ ★★只做增量那一半 = 放过老账 = 那 5 条照样漏做 ⇒ 板 md5 照样变第二次★★ ★

★**★⇒ 再叠一层 (★本单实读台账发现的病★)**: ★**增量窗口里 14 个签收单, 只有 2 个带出新板侧动作 ⇒ 【「带出板侧动作的单」在台账里【没有任何字段标记】** ★ ⇒ ★**今天的台账结构【无法机器区分】哪些签收单带出了板侧动作 ★★ ⇒ ★★这是本闸 T1 必须【自己从台账实读 + 自己判】的根本原因 (★不许手抄来源单清单★) ★★ ★

---

## §4 · ★`SOURCES` 结构性阻塞的机器复现 (★实跑, 不许推理★)★

### ★§4-1 · 复现方法★

★**在沙盒里把一条带 `source_iss=ISS-427` / `ISS-430` 的 item 加进清单页 items 的【副本】(★真盘文件一个字节没动★) ⇒ 拿覆盖度闸 `--checklist` 指过去 ⇒ 看它怎么判★**

### ★§4-2 · 逐字读数★

```bash
$ python3 tmp/iss431/repro_sources_block.py
==============================================================================
  §4 沙盒复现: 副本1 = 加一条 source_iss=ISS-427 的 item (★SOURCES 里没有 ISS-427★)
==============================================================================
★命令: python3 HW/check_onepass_preflight_coverage.py --checklist .../tmp/iss431/sb_sources/preflight_with_iss427_item.md
★真 rc = 1
   ❌ id=B34_ID_DETECT_ENC 的 source_iss='ISS-427' 不在来源单全集里 ⇒ 来源不明
   FAIL  P4
   ❌ rc=1: ★★有板侧项漏在清单外, 或清单现状已过期 ⇒ 那一趟会漏做 ★★

==============================================================================
  §4 沙盒复现: 副本2 = 加一条 source_iss=ISS-430 的 item (★SOURCES 里没有 ISS-430★)
==============================================================================
★命令: python3 HW/check_onepass_preflight_coverage.py --checklist .../tmp/iss431/sb_sources/preflight_with_iss430_item.md
★真 rc = 1
   ❌ id=B35_TP_CSI_RELOC 的 source_iss='ISS-430' 不在来源单全集里 ⇒ 来源不明
   FAIL  P4
   ❌ rc=1: ★★有板侧项漏在清单外, 或清单现状已过期 ⇒ 那一趟会漏做 ★★

★★ 结论: rc(ISS-427副本)=1  rc(ISS-430副本)=1 ⇒ 两者都判红 = 『来源不明』结构性阻塞坐实★★
```

### ★§4-3 · 结论★

★★**`SOURCES` 结构性阻塞【坐实】: 现在就算 main 照本单 §5 的建议把 `B34_*`/`B35_*`/`B36_*`/`B37_*` 加进清单页 items ⇒ 覆盖度闸 P4 的反向判据「每条 `source_iss` 必须落在来源单全集里」会【立刻判红】⇒ 「来源不明」⇒ ★★这 4 条一条都落不进清单 ⇒ 落不进清单 = 板那一趟看不见 = 漏做 = 板 md5 变第二次★★ ★★

★★**⇒ 所以本单 §5 的补丁建议里, `SOURCES` 加成员这一步【是前置依赖, 不是可选项】: ★**必须先加 `ISS-427` / `ISS-430` (★以及 ISS-412 的 `ISS-354` —— 它是 ISS-412 那 5 条的 `source_iss`★) ⇒ 才能让 `B34_*`~`B37_*` 落得进清单页★★ ★

★**★⇒ 顺序依赖 (★给 main 的硬约束★)**: ★**`SOURCES` 加成员【必须先于】清单页加 item ⇒ 否则中间那一步 P4 假红 ⇒ ★**而且这与 ISS-412 交卷页 §7.1 的 P1 (SOURCES 加 ISS-354) 是【同一个动作】⇒ ★★main 落补丁时可以一次性把 `ISS-354` + `ISS-427` + `ISS-430` 三个一起加 (★只加成员、不放宽任何判据★)★★ ★

---

## §5 · 给 main 的补丁建议 (★精确到行 · 但一律不落盘 · 那是 main 的地界★)

> ★**★本节全部是【建议】, 一个字节都没落进既有文件 ★ ⇒ ★**落不落 / 什么时候落 / 顺序怎么排 = main 的地界, 本单不代拍 ★**

### ★§5-1 · 建议 ①: 清单页 items 新增 4 条 (★`source_iss` 字段必须填, 且必须先落 §5-3 的 `SOURCES`★)★

★**落点**: ★**`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 的 items JSON 块 (★`schema` / `frame` / `items` 三键, 33 → 37 条★)** ★

★**★9 个字段逐字建议 (★`id` / `source_iss` / `title` / `current_state` / `action` / `criterion` / `step` / `blocked_by` / `evidence`★)★**

```json
[
 {
 "id": "B34_ID_DETECT_ENC",
 "source_iss": "ISS-427",
 "title": "`ID_DETECT_0`/`ID_DETECT_1` 编码网络重做 (★终点是 SoC 的 SARADC 通道, 不是 GPIO; 10k 上拉到 3.3V 打进 1.8V 域 = 过压; 且只有 2 态★)",
 "current_state": "[实测] 板面读 (bash state/pcbnew_py.sh): `R_PU_ID0` at (83.70,17.50) value='10k ±1%' pad1=ID_DETECT_0 / pad2=VDD_3V3_IO; `R_PU_ID1` at (93.30,17.50) 同型; `R_ID_JMP0` at (78.90,17.50) value='0Ω (跳线位)' pad1=ID_DETECT_0 / pad2=GND (DNP); `R_ID_JMP1` at (88.50,17.50) 同型; `TP_ID` at (75.70,17.50) pad1=ID_DETECT_0; `J_SOM_P1.pin32`=ID_DETECT_0 (SARADC_VIN2_HW_ID 球位 1AE19) / `.pin36`=ID_DETECT_1 (SARADC_VIN4 球位 1AD17); 网表 `HW/netlist_v1.csv:193/194/197/198` 语义写的是「GPIO 编码 (2 位) / 电平 3.3V」⇒ 与 SoM 引脚表 `gpio` 列 = `——` 矛盾; [官网] RK3572 datasheet §3.10 Table 3-16 逐字 `Anglog Input Range AIN AVSS18 NA AVDD18 V` ⇒ 输入上限 1.8V ⇒ 跳线不装时 3.3V 打进 1.8V 域 ADC = 过压",
 "action": "编码网络改成 0~1.8V 内的分压码 (★10k 上拉 + 0Ω 跳线这套只有 2 态且 1 态过压★): ① 网表 note 语义从「GPIO 编码 (2 位) / 电平 3.3V」改成「ADC 电压码 / 1.8V 域」② 上拉电阻阻值/上拉电源域按 1.8V 域重定 (板面 1.8V 域候选网名实读 = ['LIGHT_1V8', 'VDD_1V8_IO']) ③ `R_ID_JMP0/1` 的跳线方案按分压码重定; ★**板侧同步: `Value` 属性写进 `.kicad_pcb` ⇒ 值改 = 板 md5 变** ★; ★**两网已部分布铜 (ID_DETECT_0 = 42 段 / ID_DETECT_1 = 20 段) ⇒ 改电阻要重跑 S8 布线** ★",
 "criterion": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('R_PU_ID0','R_PU_ID1','R_ID_JMP0','R_ID_JMP1')])\" ⇒ 上拉电源域 ∈ 1.8V 域 且 跳线态电压 ∈ [0, 1.8] V",
 "step": "S6",
 "blocked_by": "-",
 "evidence": "[实测]+[官网]"
},
{
 "id": "B35_LIGHT_5V_SOURCE",
 "source_iss": "ISS-427",
 "title": "`LIGHT_5V` 相机 VCC5V 板面无源 ⇒ 补一颗真 5V 源器件 + 走线重画",
 "current_state": "[实测] 板面读 (bash state/pcbnew_py.sh): `LIGHT_5V` 全网只有 3 个焊盘 = `D_ESD_LIGHT.1` (at 89.85,56.80) / `CONN_CAM.30` / `CONN_CAM.31` + **1 段铜** ⇒ 板上没有任何一颗 5V 源器件的焊盘挂在这张网上 ⇒ 相机 VCC5V 无源; `D_ESD_LIGHT` 现为 value='ESD 阵列 [待选型]' 2 脚 DNP 件 (pad1=LIGHT_5V / pad2=GND); DRC 沙盒跑: `Found 0 violations` + `Found 45 unconnected items`, 其中断点 #2 = `Pad 30 [LIGHT_5V] of CONN_CAM` ‖ `Pad 1 [LIGHT_5V] of D_ESD_LIGHT`",
 "action": "① 在板面补一颗真 5V 源器件 (★选型未拍 ⇒ 归 main/老板★) ⇒ 封装数 +1 ⇒ 重出板 ② `LIGHT_5V` 走线重画 (现状 1 段铜, 且断点 #2 未连) ③ `D_ESD_LIGHT` 若选型为 ESD 则封装 + VRWM ≥5V 要重画 land (作业包 §… 已给候选 PESD5V0S1BA SOD-323); ★**网表/脚表/BOM 同批落表 (S2)** ★",
 "criterion": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); n='LIGHT_5V'; print('pads =', [(f.GetReference(), p.GetNumber()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()==n]); print('segs =', sum(1 for t in b.GetTracks() if t.GetNetname()==n))\" ⇒ 该网上至少有一颗 5V 源器件焊盘 + 该网断点归零",
 "step": "S6",
 "blocked_by": "main (5V 源选型)",
 "evidence": "[实测]+[推算]"
},
{
 "id": "B36_LED_G_ESCAPE",
 "source_iss": "ISS-427",
 "title": "`LED_G` 逃逸策略: `J_SOM_P4` 0.40 mm 针距把 `LED_G` 掐到 0.200 mm 边缘净距 ⇒ 挪 `D_LED_G` 解不了 ⇒ 要换层/换过孔/让 `LED_B` 改道",
 "current_state": "[实测] 板面读 (bash state/pcbnew_py.sh): `J_SOM_P4.pad19` (net=LED_G) x[31.1000..31.3000] center=31.2000 · `J_SOM_P4.pad21` (net=LED_B) x[30.7000..30.9000] center=30.8000 ⇒ **中心距 0.4000 mm / 边缘净距 0.2000 mm**; `LED_G` 铜段 = 13 · `LED_B` 铜段 = 167 · **`LED_G_D` 铜段 = 0**; `D_LED_G` at (101.25,56.80) · `R_LED_G` at (5.90,62.50) value='1k ±1%' ⇒ `LED_G_D` 段长 93.492727 mm (ISS-324 两套独立实现逐位吻合); DRC 沙盒跑断点 #28 (`Pad 19 [LED_G] of J_SOM_P4`) + #37 (`Pad 2 [LED_G_D] of R_LED_G` ‖ `Pad 1 [LED_G_D] of D_LED_G`); ★**main 2026-11-25 已锁死 `D_LED_G` 位置 (假设 B) ⇒ 落位不动 ⇒ 这条只剩逃逸策略可动** ★",
 "action": "三选一 (★归 main 拍, 本单不代拍★): ① `LED_G` 换层逃逸 ② 挪/改 `LED_G` 过孔位置 ③ 让 `LED_B` 改道让出走廊; ★**连带 `LED_G_D` 93.492727 mm 段长要么认 (进遗留清单) 要么随落位改 (⇒ 推翻 main 的假设 B)** ★",
 "criterion": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(p.GetNumber(), p.GetNetname(), round(p.GetBoundingBox().GetLeft()/1e6,4), round(p.GetBoundingBox().GetRight()/1e6,4)) for f in b.GetFootprints() if f.GetReference()=='J_SOM_P4' for p in f.Pads() if p.GetNumber() in ('19','21')])\" ⇒ LED_G 有合法逃逸通道 + DRC 该网断点归零",
 "step": "S6",
 "blocked_by": "main (逃逸方式三选一)",
 "evidence": "[实测]+[推算]"
},
{
 "id": "B37_TP_CSI_RELOC",
 "source_iss": "ISS-430",
 "title": "`TP_CSI_*` 四只 TP 落位挪出 `SOM_AREA` 承载区 (框外净空 ≥ 0.60 mm) + 3 个已布铜网重布",
 "current_state": "[实测] 板面读 (bash state/pcbnew_py.sh): 四只 TP 全部落在 y=55.300 且落在框内 —— `TP_CSI_CK_P` (39.50,55.30) pad x[39.6100..39.7900] / `TP_CSI_CK_N` (44.30,55.30) / `TP_CSI_D0_P` (58.70,55.30) / `TP_CSI_D0_N` (63.50,55.30); 焊盘带并集 y[54.7500..55.6500] (高 0.90 mm) ⇒ 整条在 `SOM_AREA` (框下沿 56.00) 内, 距框下沿 0.35 mm; 距 `J_SOM_P2` 真铜排下沿 54.390 = **0.360 mm** (< CRIT 0.60) ⇒ 探针够不到; DRC 沙盒跑 `Found 0 violations` / `Found 45 unconnected items`; 铜段实读: `CSI_D0_CK_P`=229 / `CSI_D0_CK_N`=198 / `CSI_D0_D0_P`=165 / **`CSI_D0_D0_N`=0 (自身网零铜 ⇒ 已在 45 断点里 ⇒ 挪它零额外代价)** ★",
 "action": "① 改生成器 `state/gen_pcb_netlist_board.py` 的 TP 落位候选表 (★现 12 候选里 4 只 TP 全部命中第 4 项 `(+0.0,−3.2)`; `SOM_AREA` 不在 `_KO_BOX` 里 ⇒ 载体区对 TP 落位零约束★) ⇒ 四只挪到框外合法空位 (★ISS-430 已算出离伙伴最近 1.50 mm★) ② 重布 3 个已布铜网 (`CSI_D0_CK_P` / `CSI_D0_CK_N` / `CSI_D0_D0_P`) ③ `TP_CSI_D0_N` 可作首个验证 (自身网零铜); ★**S6 落位 ⇒ S8 重布 ⇒ S9/S10 基线 + Gerber/钻孔/CPL/装配/3D/D356 全套重出 (投产包 73 + 清单 1 = 74 文件)** ★",
 "criterion": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetPosition().x/1e6, f.GetPosition().y/1e6) for f in b.GetFootprints() if f.GetReference().startswith('TP_CSI')])\" ⇒ 四只全部 y > 56.00 且离 `J_SOM_P2` 真铜 ≥ 0.60 mm; python3 HW/check_som_area_overlap.py ⇒ rc=0",
 "step": "S6",
 "blocked_by": "-",
 "evidence": "[实测]"
 }
]
```

### ★§5-2 · 建议 ②: 作业包 §0.2 ③ 要不要加第 8 个子项★

★**结论: ★要加, 但建议【只加 1 个 (⑧)】, 把 Δ1/Δ2/Δ3/Δ4 合并成一条「★ISS-427/ISS-430 新增板侧项 (4 条)★」—— 理由如下★**

| 论点 | 内容 |
|---|---|
| **为什么不加 4 个子项** | ★**既有覆盖度闸的 `WP02_BINDING` 表是【逐子项 → 逐 item】的硬绑定 (①→B11 · ②→B07/B08 · ③→B33 · ④→B01 · ⑤→B02 · ⑥→B07/B08/B09 · ⑦→零板改) ★ ⇒ ★**加 1 个子项 = 加 1 条 `WP02_BINDING` 记录 (绑到 B34~B37 四条) ★; 加 4 个子项 = 加 4 条绑定 + 改 `WP02_ORDINALS` 上界 (`"①②③④⑤⑥⑦⑧⑨⑩"`) ★ ⇒ 改动面大一倍** ★ |
| **为什么不能不加** | ★**既有覆盖度闸 P4 的加严块 (`check_P4_workpack_coverage`) 判据是「作业包 §0.2 ③ 的每一条板侧改动都必须有对应 item」⇒ ★**新子项若不登记进 §0.2 ③, 覆盖度闸对这 4 条【零敏感】⇒ 漏做没人知道** ★ |
| **加子项的顺序** | ★**必须【先】加 `SOURCES` 成员 (★ISS-427/ISS-430/ISS-354★) + 【再】加清单页 items (★B34~B37★) + 【再】加 §0.2 ③ 第 8 子项 + 【再】加 `WP02_BINDING["⑧"]` + 【再】加 `MARKERS` ⇒ ★**中间任何一步反过来做 ⇒ P4 假红** ★ |

★**建议的第 8 子项逐字 (★给 main 的措辞建议, 未落盘★)★**:

> ★**⑧ `ID_DETECT_0/1` 编码网络改 0~1.8V 分压码 + `LIGHT_5V` 补 5V 源 + `LED_G` 逃逸策略 + `TP_CSI_*` 四只挪出承载区 (★ISS-427 / ISS-430 新增, 11-30 签收★)** ★

### ★§5-3 · 建议 ③: `MARKERS` 要加哪几个★

| 加什么 | 加在哪 (源单) | 为什么 |
|---|---|---|
| ★**`R_PU_ID0`** ★ | ISS-427 | ★**`R_PU_ID0`/`R_PU_ID1` 是 Δ1 的板侧载体; 26 个 MARKERS 里一个都没有 ⇒ 覆盖度闸对 Δ1 零敏感** ★ |
| ★**`LIGHT_5V`** ★ | ISS-427 | ★**同上, Δ2 零敏感** ★ |
| ★**`LED_G_D`** ★ | ISS-427 | ★**注意: MARKERS 里已有 `D_LED_G`, 但那是【器件位号】; Δ3 的动作在【网】上 (`LED_G`/`LED_G_D`) ⇒ 同位号不同动作 ⇒ 加 `LED_G_D` (网名) 才抓得到** ★ |
| ★**`TP_CSI_D0_N`** ★ | ISS-430 | ★**四只 TP 里挑一只进标记集 (★`TP_CSI_D0_N` 是零额外代价那只 ⇒ 用它做首个验证最省事★) ⇒ 否则四只都抓不到** ★ |

★**★⇒ 注意 (★与 ISS-412 §7.1 P2 同源的一条老账★)**: ★**ISS-412 的 P2 要加 `U_PWR_SW` (26→27) ★ ⇒ ★**main 若一起落, `MARKERS` 最终应是 30 个 (26 + U_PWR_SW + R_PU_ID0 + LIGHT_5V + LED_G_D + TP_CSI_D0_N) ⇒ ★★本单的建议数是【加 4 个】(不含 ISS-412 那 1 个)★★ ★

### ★§5-4 · 建议 ④: `SOURCES` 要加哪几个 (★这一步是【前置依赖】★)★

| 加什么 | 为什么 |
|---|---|
| ★**`ISS-427`** ★ | ★**Δ1 / Δ2 / Δ3 三条的 `source_iss`; 不加 ⇒ 这三条落不进清单页 (P4 判「来源不明」· §4 已实跑复现)** ★ |
| ★**`ISS-430`** ★ | ★**Δ4 的 `source_iss`; 同上** ★ |
| ★**`ISS-354`** ★ | ★**ISS-412 那 5 条差集的 `source_iss` (★ISS-412 §7.1 P1 已建议过, 至今未落★) ⇒ 加了才能让那 5 条落进清单页** ★ |
| ★**`ISS-412`** ★ | ★**[推算·建议加]**: `ISS-412` 本身是「差集审计」的来源单, 若将来给它自己出一条「复核项」条目, 没有它会被判来源不明 ⇒ ★**但本单【不】把它列为必加 (它今天没有对应 item)** ★ |

★**★⇒ 只加成员, 不放宽任何判据 (★与 ISS-412 §7.1 P1 同款理由★)★**

---

## §6 · 给 main 的问句 (★一条都不代拍★)

| # | ★**问句** ★ | ★**归谁** ★ | ★**为什么必须问** ★ | ★**不答的后果** ★ |
|---|---|---|---|---|
| ★**Q1** ★ | ★**§5 的 6 处补丁 (清单页 +4 条 item / §0.2 ③ 加第 8 子项 / `MARKERS` 加 4 个 / `SOURCES` 加 3 个 / `WP02_BINDING` 加 ⑧) 落不落? 什么时候落?** ★ | ★**main** ★ | ★**补丁落不落是 main 的地界; 不落 ⇒ 板那一趟按现状执行必漏 4+5 = 9 条** ★ | ★**板 md5 变第二次** ★ |
| ★**Q2** ★ | ★**落盘顺序要不要严格按 §5-2 说的「`SOURCES` → 清单页 items → §0.2 ③ → `WP02_BINDING` → `MARKERS`」? 还是允许并行?** ★ | ★**main** ★ | ★**中间任一步反过来 ⇒ 覆盖度闸 P4 假红 ⇒ 那一步卡住整条链** ★ | ★**P4 假红 ⇒ 闸失去信息 ⇒ 淹没真红** ★ |
| ★**Q3** ★ | ★**Δ1 (`ID_DETECT_0/1`) 的编码方案到底怎么定? 4 个电压码需要几颗电阻? 上拉电源域走 `VDD_1V8_IO` 还是别的?** ★ | ★**main / boss** ★ | ★**本单只查到「现在错在哪」(3.3V 打进 1.8V + 只有 2 态), 没查到「该改成什么」⇒ 具体拓扑要落表才能定** ★ | ★**Δ1 落不进清单页 ⇒ 板那一趟不改 ⇒ 3.3V 打进 1.8V 域 ADC 过压上板** ★ |
| ★**Q4** ★ | ★**Δ2 (`LIGHT_5V`) 的 5V 源用哪颗? 落哪个位号? 还是改成「相机由铰链另一侧供电」?** ★ | ★**main / boss** ★ | ★**ISS-427 交卷页明写「若 hw-lead 改『相机由铰链另一侧供电』⇒ 终点要重写 ⇒ 桶退回不可判」⇒ 两条路差别很大** ★ | ★**相机 VCC5V 无源上板 ⇒ 相机不工作** ★ |
| ★**Q5** ★ | ★**Δ3 (`LED_G`) 的逃逸方式三选一 (换层 / 换过孔 / `LED_B` 改道) 拍哪个? `LED_G_D` 那 93.492727 mm 段长是认还是改?** ★ | ★**main / boss** ★ | ★**main 2026-11-25 已锁死 `D_LED_G` 位置 (假设 B) ⇒ 若要改段长就得推翻那个裁决** ★ | ★**`LED_G`/`LED_G_D` 两网断点 #28/#37 归不了零 ⇒ S8 归零做不到** ★ |
| ★**Q6** ★ | ★**Δ4 (`TP_CSI_*`) 挪不挪? 若挪, `TP_CSI_D0_N` 是否作首个验证? 框右沿那 3 只 (`TP_DSI_D3_P`/`TP_ID`/`TP_PG_VCORE`, 距框边 0.010 mm) 是否同批?** ★ | ★**main / boss** ★ | ★**ISS-430 Q5/Q6 两条问句本单原样转交 (★本单不代裁★) ⇒ ★**注意 `TP_ID` 同时挂在 `ID_DETECT_0` 上 ⇒ Δ1 与 Δ4 有交集, 同批处理更省趟** ★ | ★**探针够不到 ⇒ 产测工装不上 ⇒ 产线卡住** ★ |
| ★**Q7** ★ | ★**★台账要不要加一个字段标明「本单带出了板侧动作」? ★** ★ | ★**main** ★ | ★**本单实读: 增量窗口 14 个签收单里只有 2 个带出新板侧动作, 但台账里【没有任何字段能区分它们】⇒ ★★本闸 T1 只能【自己判】⇒ 判据就只能是【启发式】⇒ ★★main 若加一个 `boardside_actions` 字段, T1 就能从【启发式】升级成【字段级 fail-closed】★★ ★ | ★**T1 永远是启发式 ⇒ 漏一条签收单看不出来** ★ |
| ★**Q8** ★ | ★**本单的新闸 `HW/check_onepass_boardside_universe_delta.py` 挂不挂进 `state/gate_check.py`?** ★ | ★**main** ★ | ★**本单按纪律【零挂链】(挂不挂是 main 的地界) ⇒ ★**但本单要提醒: 不挂 ⇒ 每天的巡检链跑不到它 ⇒ 漏项不会被任何人发现 (★这与 ISS-412 当时同款: `grep -c check_onepass_veto_to_boardside_gap state/gate_check.py` = 0**) ★** ⇒ ★**另: 挂进去今天就恒红 (★本闸裸跑 rc=1, 红的是现状★) ⇒ 恒红的闸不传递信息 ⇒ 反而淹没真红 ⇒ ★**建议: 落完 §5 的补丁后再挂** ★** ★ | ★**差集继续无人盯** ★ |

---

## §7 · 证据分级 + 复现命令 + 边界自证 + 板三证对照

### ★§7-1 · 证据分级 (★逐条标★)★

| ★**结论** ★ | ★**证据等级** ★ | ★**依据 (本机实读·零抄报告)** ★ |
|---|---|---|
| 清单页 items = 33 条 | ★**[实测]** ★ | `grep -o -E '"(B[0-9]{2}_[A-Z0-9_]+)"' … \| sort -u \| wc -l` = 33 |
| 作业包 §0.2 ③ = 7 子项 | ★**[实测]** ★ | 作业包 L47 逐字含 ①~⑦; 既有覆盖度闸 `WP02_BINDING` 6 键 + `WP02_ZERO_BOARD_CHANGE` 1 键 = 7 |
| `MARKERS` = 26 · `SOURCES` = 11 | ★**[实测]** ★ | AST 实读 `HW/check_onepass_preflight_coverage.py` |
| `ISS-354/412/427/430` 不在 `SOURCES` | ★**[实测]** ★ | AST 实读 |
| `ID_DETECT`/`TP_CSI`/`LIGHT_5V`/`D_ESD_LIGHT` 在三处承载命中 = 0 | ★**[实测]** ★ | §1-4 / §2-2 逐字 grep 读数 |
| ISS-412 那 5 条差集至今未进全集 | ★**[实测]** ★ | `tmp/iss431/probe_legacy5.py` 逐条 5 行读数 (§3-1) |
| ISS-412 闸裸跑 rc=1 | ★**[实测]** ★ | `python3 … > file 2>&1; echo $?` |
| 增量窗口 = 14 单, 其中带新板侧动作的只有 ISS-427/ISS-430 | ★**[实测]** ★ | 台账实读 + 逐单读 `title`/`desc` |
| ★**ISS-427 带出 3 条板侧动作 (不是 1 条)** ★ | ★**[实测]** ★ | `SW/BOARD_ONEPASS_UNC45_UNJUDGEABLE_CLOSURE.md` §5 死因归属表逐行: 5=`ID_DETECT_0`/6=`LIGHT_5V`/7=`LED_G` 三行 `owner` 均写 `hw-lead` |
| `R_PU_ID0/1` = 10k 上拉到 `VDD_3V3_IO` | ★**[实测]** ★ | pcbnew 现读 pad2 = `VDD_3V3_IO` |
| SARADC 输入上限 = 1.8V | ★**[官网]** ★ | RK3572 datasheet §3.10 Table 3-16 逐字 `Anglog Input Range AIN AVSS18 NA AVDD18 V` (`:2864`) |
| `ID_DETECT_0/1` 终点 = `SARADC_VIN2_HW_ID` / `SARADC_VIN4` (1.8V 域, 不可 mux GPIO) | ★**[实测]** ★ | `HW/PCB/FET3572C_PIN_TABLE.csv:33/37` 逐字 `gpio` 列 = `——`; datasheet `:1845/:1849` 球位对得上 |
| `LIGHT_5V` 板面无源 (3 焊盘 + 1 铜段) | ★**[实测]** ★ | pcbnew 现读 |
| `LED_G` 边缘净距 0.2000 mm (J_SOM_P4 0.40 mm 针距) | ★**[实测]** ★ | pcbnew 现读 pad19/pad21 bbox |
| `LED_G_D` 段长 93.492727 mm | ★**[推算]** ★ | ★**本单未独立复算段长 (只实读了 `LED_G_D` 铜段数 = 0 与两端坐标) ⇒ ★**该数来自 ISS-427 交卷页 (转述 ISS-324 两套独立实现逐位吻合) ⇒ ★**本单标 [推算] 并把「本单自己复算」列入 §7-4 未完成项 ★★ ★ |
| `TP_CSI_*` 四只全在 y=55.300 且框内 | ★**[实测]** ★ | pcbnew 现读 |
| `CSI_D0_D0_N` 自身网零铜 (0 段) + 在 45 断点里 | ★**[实测]** ★ | ★**本单自己复算**: pcbnew 逐网计数 `CSI_D0_D0_N: segments=0 arcs=0 vias=0 zones=0`; DRC JSON 里 `CSI_D0_D0_N` 命中 3 条 unconnected (逐条含 `Pad 1 [CSI_D0_D0_N] of TP_CSI_D0_N`) ★ |
| `CSI_D0_CK_P`=229 / `CSI_D0_CK_N`=198 / `CSI_D0_D0_P`=165 铜段 | ★**[实测]** ★ | ★**本单自己复算** (pcbnew 逐网计数) ★ |
| 三网重布代价 | ★**[推算]** ★ | 段数是实读, 「重布要多久」是推算 |
| `SOURCES` 结构性阻塞 | ★**[实测]** ★ | §4 沙盒两次实跑 rc=1 + 逐字判红行 |
| 框右沿 3 只 TP 距框边 0.010 mm | ★**[实测]** ★ | pcbnew 现读 (含 `TP_ID` 也在 `ID_DETECT_0` 上 ⇒ Δ1/Δ4 有交集) |
| 「补一颗真 5V 源」「逃逸三选一」具体方案 | ★**[推算]** ★ | ★**死因归属是实测; 具体改法未拍 ⇒ 归 main/boss (§6 Q4/Q5) ★** |
| 板指纹三证未变 | ★**[实测]** ★ | §1-6 + §7-3 |

### ★§7-2 · 复现命令 (★全部只读 · 全部落项目盘 · 零写板★)★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ★① 题面基线复现 (§1)★
grep -o -E '"(B[0-9]{2}_[A-Z0-9_]+)"' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md | sort -u | wc -l      # ⇒ 33
grep -c -E 'B3[45]' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md                                          # ⇒ 0
grep -n '板侧改动清单' HW/PCB/BOARD_ONEPASS_WORKPACKET.md | head -1                            # ⇒ L47 (7 子项)
grep -c 'ID_DETECT_0\|ID_DETECT_1' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md                          # ⇒ 0
grep -c 'TP_CSI' HW/PCB/BOARD_ONEPASS_PREFLIGHT.md                                             # ⇒ 0

# ★② ISS-412 老 5 条复核 (§3)★
python3 tmp/iss431/probe_legacy5.py                                                            # ⇒ 5 行 覆盖=False
python3 HW/check_onepass_veto_to_boardside_gap.py > /tmp/v.txt 2>&1; echo "rc=$?"              # ⇒ rc=1

# ★③ 板侧实读 (§2-3)★
bash state/pcbnew_py.sh tmp/iss431/probe_tp_csi_copper.py     # ⇒ 四只 TP 坐标 + 逐网铜段 (D0_N=0)
bash state/pcbnew_py.sh tmp/iss431/probe_id_detect.py         # ⇒ R_PU_ID0/1 + R_ID_JMP0/1 + ID_DETECT_0/1 铜段
bash state/pcbnew_py.sh tmp/iss431/probe_id_detect2.py        # ⇒ VDD_3V3_IO 铜段 + 1.8V 域候选网名
bash state/pcbnew_py.sh tmp/iss431/probe_light5v_ledg.py      # ⇒ LIGHT_5V 3 焊盘 + 1 铜段 + J_SOM_P4 pad19/21
bash state/pcbnew_py.sh tmp/iss431/probe_tp_frame.py          # ⇒ 0.2000 mm 净距 + 框右沿 3 只 TP 0.0100 mm

# ★④ DRC 沙盒 (§2-4)★
cp HW/PCB/demo_mainboard.kicad_pcb tmp/iss431/drc/board.kicad_pcb
kicad-cli pcb drc --format json -o tmp/iss431/drc/drc.json tmp/iss431/drc/board.kicad_pcb
# ⇒ Found 0 violations / Found 45 unconnected items

# ★⑤ SOURCES 结构性阻塞复现 (§4)★
python3 tmp/iss431/repro_sources_block.py                                                      # ⇒ rc=1 ×2 + 逐字判红

# ★⑥ 新闸 (★零挂链·不进 gate_check.py★)★
python3 HW/check_onepass_boardside_universe_delta.py --selftest    # ⇒ rc=0 · 末行 ALL TESTS PASS
python3 HW/check_onepass_boardside_universe_delta.py              # ⇒ rc=1 (★红的是现状★)

# ★⑦ 收工自跑 (★交卷页必须贴输出★)★
python3 state/merge.py                                              # ⇒ rc=0
python3 state/gate_check.py                                        # ⇒ rc=0 · Q1 18/18
grep -c check_onepass_boardside_universe_delta state/gate_check.py  # ⇒ 0 (★零挂链自证★)

# ★⑧ 板三证 + 三张真源表 md5 (§7-3)★
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb
```

### ★§7-3 · 边界自证 (★本单一个字节都没碰过的清单★)★

| ★**边界** ★ | ★**自证命令 + 逐字读数** ★ | ★**结果** ★ |
|---|---|---|
| ★**零写板** ★ | `md5sum HW/PCB/demo_mainboard.kicad_pcb` ⇒ `611b869e13518c3c023fb178f91a0075`<br>`stat -c '%s' …` ⇒ `4940213`<br>`stat -c '%y' …` ⇒ `2026-11-06 07:07:17.362193413 +0800` | ★**✔ 三证逐字节未动 (24 天)** ★ |
| ★**零落表** ★ | `md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv` ⇒ `6aee500e…` / `9174309d…` / `5b999399…` | ★**✔ 三张真源表未动** ★ |
| ★**零改既有闸判据** ★ | `md5sum HW/check_onepass_preflight_coverage.py HW/check_onepass_veto_to_boardside_gap.py state/gate_check.py` ⇒ 见交卷页 B2-3 逐字读数 | ★**✔ 三个文件未动** ★ |
| ★**零改既有页正文** ★ | `md5sum HW/PCB/BOARD_ONEPASS_PREFLIGHT.md HW/PCB/BOARD_ONEPASS_WORKPACKET.md HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md` ⇒ 见交卷页 B2-4 | ★**✔ 三个文件未动** ★ |
| ★**零挂链** ★ | `grep -c check_onepass_boardside_universe_delta state/gate_check.py` ⇒ `0` | ★**✔ 零挂链** ★ |
| ★**零改既有页正文 (新增真相页不算改旧页)** ★ | 本页是【新建】文件, 不覆盖任何既有页 | ★**✔** ★ |
| ★**零外发** ★ | 本单无任何邮件 / 询价 / 问询 / 采购动作 | ★**✔** ★ |
| ★**不代拍** ★ | §6 的 8 条问句全部留给 main / boss, 本单无一拍板 | ★**✔** ★ |
| ★**不自签** ★ | `state/issue_log.yaml` 一个字未写 | ★**✔** ★ |
| ★**零写别人的分片** ★ | 只写 `state/fragments/hw.yaml` (走 `state/frag_write.py --agent hw-lead`) | ★**✔** ★ |
| ★**沙盒只写项目盘** ★ | 全部沙盒落在 `tmp/iss431/` (★`tmp/iss431/drc/` · `tmp/iss431/sb_sources/`★) · 留证落在 `logs/iss431/` | ★**✔** ★ |

### ★§7-4 · 未完成项 (★如实登记★)★

| # | 未完成项 | 为什么没做完 | 补做口径 |
|---|---|---|---|
| ★**1** ★ | ★**`LED_G_D` 段长 93.492727 mm 本单未独立复算** ★ | ★**本单只实读了 `LED_G_D` 铜段数 = 0 与两端器件坐标 (`R_LED_G` at 5.90,62.50 / `D_LED_G` at 101.25,56.80); ★**逐段铜的路径长度复算需要走 pcbnew 的 `GetConnectivity()`/铜条遍历, 本单时间盒内未做 ⇒ ★**故 §7-1 把该数标为 [推算] 而非 [实测] ★** | ★**补做命令**: `bash state/pcbnew_py.sh -c "…算 R_LED_G.2 → D_LED_G.1 的实际铜条总长…"` ★ |
| ★**2** ★ | ★**增量窗口的 14 单「是否带出板侧动作」是本单逐单人读判定的, 不是机器判定的** ★ | ★**台账里没有「本单带出板侧动作」的字段 (见 §6 Q7) ⇒ 本单只能读 `title`/`desc`/`note` 判 ⇒ ★**这是启发式 ⇒ §6 Q7 交 main** ★ | ★**main 加 `boardside_actions` 字段后, 本闸 T1 可升级成字段级 fail-closed** ★ |
| ★**3** ★ | ★**本单没有落 §5 的任何一条补丁** ★ | ★**边界明写「只出建议, 一律不落盘 (那是 main 的地界)」** ★ | ★**等 main 拍 Q1 / Q2** ★ |
| ★**4** ★ | ★**Δ3 的三选一逃逸方案、Δ2 的 5V 源选型、Δ1 的编码拓扑都还没定** ★ | ★**本单是纯查证单, 不代拍** ★ | ★**§6 Q3/Q4/Q5** ★ |

### ★§7-5 · 板三证对照 (★收工前逐字复核★)★

| ★**项** ★ | ★**开工前 (题面基线)** ★ | ★**收工时 (本单实读)** ★ | ★**一致?** ★ |
|---|---|---|---|
| ★**md5** ★ | `611b869e13518c3c023fb178f91a0075` ★ | `611b869e13518c3c023fb178f91a0075` ★ | ★**✔** ★ |
| ★**size** ★ | `4940213` ★ | `4940213` ★ | ★**✔** ★ |
| ★**mtime** ★ | `2026-11-06 07:07:17.362193413` ★ | `2026-11-06 07:07:17.362193413` ★ | ★**✔** ★ |

---

## §8 · 机器块 (★闸与页对拍用★)

```json
{
 "schema": "board-boardside-universe-delta/v1",
 "issue": "ISS-431",
 "generated_by": "hw-lead",
 "generated_at": "2026-11-30",
 "anchor_issue": "ISS-412",
 "anchor_verify_date": "2026-11-25 06:40",
 "baselines": {
  "board_md5": "611b869e13518c3c023fb178f91a0075",
  "board_size": 4940213,
  "board_mtime": "2026-11-06 07:07:17.362193413",
  "preflight_item_count": 33,
  "markers_count": 26,
  "sources_count": 11,
  "wp02_3_subitems": 7,
  "netlist_md5": "6aee500e60ba0732f83a9cf557ba90ab",
  "pins_md5": "9174309df1ec9411ac8e8d9e80ee386a",
  "bom_md5": "5b9993992405904a60ac96a020b375d8"
 },
 "delta_actions": [
  {
   "id": "D1_ID_DETECT_ENC",
   "delta_ref": "Δ1",
   "source_iss": "ISS-427",
   "boardside_action": "ID_DETECT_0/ID_DETECT_1 编码网络重做: 10k 上拉到 VDD_3V3_IO (3.3V) 打进 1.8V 域 SARADC = 过压 + 只有 2 态 ⇒ 改成 0~1.8V 内分压码",
   "probe_tokens": [
    "ID_DETECT_0",
    "R_PU_ID0"
   ],
   "refdes": [
    "R_PU_ID0",
    "R_PU_ID1",
    "R_ID_JMP0",
    "R_ID_JMP1",
    "TP_ID"
   ],
   "nets": [
    "ID_DETECT_0",
    "ID_DETECT_1",
    "TP_ID",
    "VDD_3V3_IO"
   ],
   "kind": "netlist_value_and_topology",
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('R_PU_ID0','R_PU_ID1','R_ID_JMP0','R_ID_JMP1')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "evidence": "[实测]+[官网]",
   "covered_by_item": null
  },
  {
   "id": "D2_LIGHT_5V_SOURCE",
   "delta_ref": "Δ2",
   "source_iss": "ISS-427",
   "boardside_action": "LIGHT_5V 相机 VCC5V 板面无源 (全网 3 焊盘 + 1 铜段) ⇒ 补一颗真 5V 源器件 + 走线重画",
   "probe_tokens": [
    "LIGHT_5V",
    "D_ESD_LIGHT"
   ],
   "refdes": [
    "D_ESD_LIGHT"
   ],
   "nets": [
    "LIGHT_5V"
   ],
   "kind": "missing_power_source",
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); n='LIGHT_5V'; print([(f.GetReference(), p.GetNumber()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()==n]); print('segs =', sum(1 for t in b.GetTracks() if t.GetNetname()==n))\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "evidence": "[实测]+[推算]",
   "covered_by_item": null
  },
  {
   "id": "D3_LED_G_ESCAPE",
   "delta_ref": "Δ3",
   "source_iss": "ISS-427",
   "boardside_action": "LED_G 逃逸策略: J_SOM_P4 0.40mm 针距 ⇒ 0.200mm 边缘净距 ⇒ 挪 D_LED_G 解不了 ⇒ 换层/换过孔/LED_B 改道; 连带 LED_G_D 段长 93.492727mm",
   "probe_tokens": [
    "LED_G_D",
    "J_SOM_P4"
   ],
   "refdes": [
    "J_SOM_P4",
    "R_LED_G",
    "D_LED_G",
    "D_LED_B"
   ],
   "nets": [
    "LED_G",
    "LED_B",
    "LED_G_D"
   ],
   "kind": "routing_escape_strategy",
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(p.GetNumber(), p.GetNetname(), round(p.GetBoundingBox().GetLeft()/1e6,4), round(p.GetBoundingBox().GetRight()/1e6,4)) for f in b.GetFootprints() if f.GetReference()=='J_SOM_P4' for p in f.Pads() if p.GetNumber() in ('19','21')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "evidence": "[实测]+[推算]",
   "covered_by_item": null
  },
  {
   "id": "D4_TP_CSI_RELOC",
   "delta_ref": "Δ4",
   "source_iss": "ISS-430",
   "boardside_action": "TP_CSI_* 四只 TP 落位挪出 SOM_AREA 承载区 (框外净空 >= 0.60mm) + 3 个已布铜网重布",
   "probe_tokens": [
    "TP_CSI_D0_N",
    "SOM_AREA"
   ],
   "refdes": [
    "TP_CSI_CK_P",
    "TP_CSI_CK_N",
    "TP_CSI_D0_P",
    "TP_CSI_D0_N"
   ],
   "nets": [
    "CSI_D0_CK_P",
    "CSI_D0_CK_N",
    "CSI_D0_D0_P",
    "CSI_D0_D0_N"
   ],
   "kind": "placement_relocation",
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetPosition().x/1e6, f.GetPosition().y/1e6) for f in b.GetFootprints() if f.GetReference().startswith('TP_CSI')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh",
    "HW/check_som_area_overlap.py"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "evidence": "[实测]",
   "covered_by_item": null
  },
  {
   "id": "D5_ISS431_CATALOG_D1",
   "source_iss": "ISS-431",
   "delta": "ISS-431 目录化登记 (Δ1)",
   "origin": "★ISS-431 交卷页 §2-1 主表 Δ1 (★ISS-431 自己带出板侧动作·它自己写不出「自己」⇒ 本条是补登★)",
   "boardside_action": "ID_DETECT_0 / ID_DETECT_1 编码网络重做 (★ISS-431 带出·现已落进清单页 B34_ID_DETECT_ENC★)",
   "nets": [
    "ID_DETECT_0",
    "ID_DETECT_1"
   ],
   "refdes": [
    "R_PU_ID0",
    "R_PU_ID1"
   ],
   "probe_tokens": [
    "ID_DETECT_0",
    "R_PU_ID0"
   ],
   "kind": "net_reshape",
   "blind_class": [
    "same_marker_different_action"
   ],
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue()) for f in b.GetFootprints() if f.GetReference() in ('R_PU_ID0','R_PU_ID1')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "covered_by_item": null
  },
  {
   "id": "D6_ISS431_CATALOG_D2",
   "source_iss": "ISS-431",
   "delta": "ISS-431 目录化登记 (Δ2)",
   "origin": "★ISS-431 交卷页 §2-1 主表 Δ2 (★同上·补登★)",
   "boardside_action": "LIGHT_5V 相机 VCC5V 板面无源 ⇒ 补一颗真 5V 源器件 (★现已落进清单页 B35_LIGHT_5V_SOURCE★)",
   "nets": [
    "LIGHT_5V"
   ],
   "refdes": [
    "D_ESD_LIGHT",
    "CONN_CAM"
   ],
   "probe_tokens": [
    "LIGHT_5V",
    "D_ESD_LIGHT"
   ],
   "kind": "power_source_add",
   "blind_class": [
    "same_marker_different_action"
   ],
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print(sum(1 for t in b.GetTracks() if t.GetNetname()=='LIGHT_5V'))\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "covered_by_item": null
  },
  {
   "id": "D7_ISS431_CATALOG_D3",
   "source_iss": "ISS-431",
   "delta": "ISS-431 目录化登记 (Δ3)",
   "origin": "★ISS-431 交卷页 §2-1 主表 Δ3 (★同上·补登★)",
   "boardside_action": "LED_G 逃逸策略 (★现已落进清单页 B36_LED_G_ESCAPE★)",
   "nets": [
    "LED_G",
    "LED_G_D"
   ],
   "refdes": [
    "J_SOM_P4",
    "R_LED_G",
    "D_LED_G"
   ],
   "probe_tokens": [
    "LED_G_D",
    "J_SOM_P4"
   ],
   "kind": "escape_reroute",
   "blind_class": [
    "same_marker_different_action"
   ],
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print(sum(1 for t in b.GetTracks() if t.GetNetname()=='LED_G_D'))\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "covered_by_item": null
  },
  {
   "id": "D8_ISS431_CATALOG_D4",
   "source_iss": "ISS-431",
   "delta": "ISS-431 目录化登记 (Δ4)",
   "origin": "★ISS-431 交卷页 §2-1 主表 Δ4 (★同上·补登★)",
   "boardside_action": "TP_CSI_* 四只 TP 落位挪出 SOM_AREA 承载区 (★现已落进清单页 B37_TP_CSI_RELOC★)",
   "nets": [
    "CSI_D0_D0_N"
   ],
   "refdes": [
    "TP_CSI_CK_P",
    "TP_CSI_CK_N",
    "TP_CSI_D0_P",
    "TP_CSI_D0_N"
   ],
   "probe_tokens": [
    "TP_CSI_D0_N",
    "SOM_AREA"
   ],
   "kind": "relocate",
   "blind_class": [
    "same_marker_different_action"
   ],
   "criterion_cmd": "python3 HW/check_som_area_overlap.py",
   "criterion_scripts": [
    "HW/check_som_area_overlap.py"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "covered_by_item": null
  },
  {
   "id": "D9_ISS435_CATALOG_OLDB1",
   "source_iss": "ISS-435",
   "delta": "ISS-435 规格化登记 (老账1)",
   "origin": "★ISS-435 交卷页 §8 机器块 B38_SOM_PIN1_SILK (★ISS-435 带出·补登★)",
   "boardside_action": "4 个 SoM 座加 pin-1 极性丝印 (★现已落进清单页 B38_SOM_PIN1_SILK★)",
   "nets": [],
   "refdes": [
    "J_SOM_P1",
    "J_SOM_P2",
    "J_SOM_P3",
    "J_SOM_P4"
   ],
   "probe_tokens": [
    "F.SilkS",
    "极性",
    "pin-1 丝印",
    "J_SOM_P1"
   ],
   "kind": "silkscreen_annotation",
   "blind_class": [
    "no_refdes_marker_blind"
   ],
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len([g for g in f.GraphicalItems() if g.GetLayer()==pcbnew.F_SilkS])) for f in b.GetFootprints() if f.GetReference().startswith('J_SOM_')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S7",
   "changes_board_md5": true,
   "covered_by_item": null
  },
  {
   "id": "D10_ISS435_CATALOG_OLDB2",
   "source_iss": "ISS-435",
   "delta": "ISS-435 规格化登记 (老账2)",
   "origin": "★ISS-435 交卷页 §8 机器块 B39_LOADSW_UQFN4_LAND (★补登★)",
   "boardside_action": "U_EN_SW / U_PWR_SW 的 land 换 UQFN-4 (★现已落进清单页 B39_LOADSW_UQFN4_LAND★)",
   "nets": [
    "BAT_SW",
    "PWR_ON"
   ],
   "refdes": [
    "U_EN_SW",
    "U_PWR_SW"
   ],
   "probe_tokens": [
    "U_PWR_SW",
    "UQFN-4",
    "TPS22991RAA land"
   ],
   "kind": "footprint_swap",
   "blind_class": [
    "same_marker_different_action"
   ],
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len(list(f.Pads()))) for f in b.GetFootprints() if f.GetReference() in ('U_EN_SW','U_PWR_SW')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "covered_by_item": null
  },
  {
   "id": "D11_ISS435_CATALOG_OLDB3",
   "source_iss": "ISS-435",
   "delta": "ISS-435 规格化登记 (老账3)",
   "origin": "★ISS-435 交卷页 §8 机器块 B40_FP_5REF_SWAP (★补登★)",
   "boardside_action": "5 个 ref 换最终 OPN 的真封装 (★现已落进清单页 B40_FP_5REF_SWAP★)",
   "nets": [
    "BAT_GATE"
   ],
   "refdes": [
    "Q1",
    "Q2",
    "U_BATPROT",
    "U_LDO_S28",
    "U_SUPV"
   ],
   "probe_tokens": [
    "CSD16406Q3",
    "BQ2970",
    "TPS3808G01DBVR",
    "TPS7A2028DQNR"
   ],
   "kind": "footprint_swap",
   "blind_class": [
    "same_marker_different_action"
   ],
   "criterion_cmd": "python3 HW/check_iss354_mfg_closure.py",
   "criterion_scripts": [
    "HW/check_iss354_mfg_closure.py"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "covered_by_item": null
  },
  {
   "id": "D12_ISS435_CATALOG_OLDB4",
   "source_iss": "ISS-435",
   "delta": "ISS-435 规格化登记 (老账4)",
   "origin": "★ISS-435 交卷页 §8 机器块 B41_FP_TPS7A20_FAMILY (★补登★)",
   "boardside_action": "同族 6 只 TPS7A20 LDO 封装几何一并改正 (★现已落进清单页 B41_FP_TPS7A20_FAMILY★)",
   "nets": [],
   "refdes": [
    "U_LDO_IO18",
    "U_LDO_L18",
    "U_LDO_S12",
    "U_LDO_IO33",
    "U_LDO_S18B",
    "U_LDO_L33"
   ],
   "probe_tokens": [
    "TPS7A20 封装几何",
    "U_LDO_IO18",
    "U_LDO_S18B"
   ],
   "kind": "footprint_swap",
   "blind_class": [
    "same_marker_different_action"
   ],
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetFPIDAsString()) for f in b.GetFootprints() if f.GetReference().startswith('U_LDO_')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "covered_by_item": null
  },
  {
   "id": "D13_ISS435_CATALOG_OLDB5",
   "source_iss": "ISS-435",
   "delta": "ISS-435 规格化登记 (老账5)",
   "origin": "★ISS-435 交卷页 §8 机器块 B42_Q1Q2_PADNET (★补登★)",
   "boardside_action": "Q1/Q2 板面 pad->net 重排 + 拆 BAT_GATE 共网 (★现已落进清单页 B42_Q1Q2_PADNET★)",
   "nets": [
    "BAT_GATE"
   ],
   "refdes": [
    "Q1",
    "Q2"
   ],
   "probe_tokens": [
    "BAT_GATE 共网",
    "CSD16406Q3",
    "pad->net 重排"
   ],
   "kind": "padnet_remap",
   "blind_class": [
    "same_marker_different_action"
   ],
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), [(p.GetNumber(), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference() in ('Q1','Q2')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "covered_by_item": null
  },
  {
   "id": "D14_ISS442_CATALOG_D2",
   "delta_ref": "Δ2",
   "source_iss": "ISS-442",
   "boardside_action": "LIGHT_5V 相机 VCC5V 板面无源 (全网 3 焊盘 + 1 铜段) ⇒ 补一颗真 5V 源器件 + 走线重画 (★ISS-442 侧同款登记·现已落进清单页 B35_LIGHT_5V_SOURCE★)",
   "probe_tokens": [
    "LIGHT_5V",
    "D_ESD_LIGHT"
   ],
   "refdes": [
    "D_ESD_LIGHT"
   ],
   "nets": [
    "LIGHT_5V"
   ],
   "kind": "missing_power_source",
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); n='LIGHT_5V'; print([(f.GetReference(), p.GetNumber()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()==n]); print('segs =', sum(1 for t in b.GetTracks() if t.GetNetname()==n))\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "evidence": "[实测]+[推算]",
   "covered_by_item": "B35_LIGHT_5V_SOURCE",
   "delta": "ISS-442 目录化登记 (Δ2 (LIGHT_5V 板面无源))",
   "origin": "★ISS-442 = 【结构侧跨域差集单】(它把同 5 条板侧动作从台账侧目录化带出·★与 ISS-431 / ISS-435 同型·★所以同样要补登进增量注册表·否则差集闸 T1 判红⇒ 板那一趟会漏做⇒ 板 md5 变第二次★)★"
  },
  {
   "id": "D15_ISS442_CATALOG_D3",
   "delta_ref": "Δ3",
   "source_iss": "ISS-442",
   "boardside_action": "LED_G 逃逸策略: J_SOM_P4 0.40mm 针距 ⇒ 0.200mm 边缘净距 ⇒ 挪 D_LED_G 解不了 ⇒ 换层/换过孔/LED_B 改道; 连带 LED_G_D 段长 93.492727mm (★ISS-442 侧同款登记·现已落进清单页 B36_LED_G_ESCAPE★)",
   "probe_tokens": [
    "LED_G_D",
    "J_SOM_P4"
   ],
   "refdes": [
    "J_SOM_P4",
    "R_LED_G",
    "D_LED_G",
    "D_LED_B"
   ],
   "nets": [
    "LED_G",
    "LED_B",
    "LED_G_D"
   ],
   "kind": "routing_escape_strategy",
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(p.GetNumber(), p.GetNetname(), round(p.GetBoundingBox().GetLeft()/1e6,4), round(p.GetBoundingBox().GetRight()/1e6,4)) for f in b.GetFootprints() if f.GetReference()=='J_SOM_P4' for p in f.Pads() if p.GetNumber() in ('19','21')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "evidence": "[实测]+[推算]",
   "covered_by_item": "B36_LED_G_ESCAPE",
   "delta": "ISS-442 目录化登记 (Δ3 (LED_G 逃逸策略))",
   "origin": "★ISS-442 = 【结构侧跨域差集单】(它把同 5 条板侧动作从台账侧目录化带出·★与 ISS-431 / ISS-435 同型·★所以同样要补登进增量注册表·否则差集闸 T1 判红⇒ 板那一趟会漏做⇒ 板 md5 变第二次★)★"
  },
  {
   "id": "D16_ISS442_CATALOG_D4",
   "delta_ref": "Δ4",
   "source_iss": "ISS-442",
   "boardside_action": "TP_CSI_* 四只 TP 落位挪出 SOM_AREA 承载区 (框外净空 >= 0.60mm) + 3 个已布铜网重布 (★ISS-442 侧同款登记·现已落进清单页 B37_TP_CSI_RELOC★)",
   "probe_tokens": [
    "TP_CSI_D0_N",
    "SOM_AREA"
   ],
   "refdes": [
    "TP_CSI_CK_P",
    "TP_CSI_CK_N",
    "TP_CSI_D0_P",
    "TP_CSI_D0_N"
   ],
   "nets": [
    "CSI_D0_CK_P",
    "CSI_D0_CK_N",
    "CSI_D0_D0_P",
    "CSI_D0_D0_N"
   ],
   "kind": "placement_relocation",
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetPosition().x/1e6, f.GetPosition().y/1e6) for f in b.GetFootprints() if f.GetReference().startswith('TP_CSI')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh",
    "HW/check_som_area_overlap.py"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "evidence": "[实测]",
   "covered_by_item": "B37_TP_CSI_RELOC",
   "delta": "ISS-442 目录化登记 (Δ4 (TP_CSI_* 挪出 SOM_AREA))",
   "origin": "★ISS-442 = 【结构侧跨域差集单】(它把同 5 条板侧动作从台账侧目录化带出·★与 ISS-431 / ISS-435 同型·★所以同样要补登进增量注册表·否则差集闸 T1 判红⇒ 板那一趟会漏做⇒ 板 md5 变第二次★)★"
  },
  {
   "id": "D17_ISS442_CATALOG_D1",
   "source_iss": "ISS-442",
   "delta": "ISS-442 目录化登记 (Δ1 (ID_DETECT 编码网络重做))",
   "origin": "★ISS-442 = 【结构侧跨域差集单】(它把同 5 条板侧动作从台账侧目录化带出·★与 ISS-431 / ISS-435 同型·★所以同样要补登进增量注册表·否则差集闸 T1 判红⇒ 板那一趟会漏做⇒ 板 md5 变第二次★)★",
   "boardside_action": "ID_DETECT_0 / ID_DETECT_1 编码网络重做 (★ISS-431 带出·现已落进清单页 B34_ID_DETECT_ENC★) (★ISS-442 侧同款登记·现已落进清单页 B34_ID_DETECT_ENC★)",
   "nets": [
    "ID_DETECT_0",
    "ID_DETECT_1"
   ],
   "refdes": [
    "R_PU_ID0",
    "R_PU_ID1"
   ],
   "probe_tokens": [
    "ID_DETECT_0",
    "R_PU_ID0"
   ],
   "kind": "net_reshape",
   "blind_class": [
    "same_marker_different_action"
   ],
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), f.GetValue()) for f in b.GetFootprints() if f.GetReference() in ('R_PU_ID0','R_PU_ID1')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "covered_by_item": "B34_ID_DETECT_ENC"
  },
  {
   "id": "D18_ISS442_CATALOG_OLDB2",
   "source_iss": "ISS-442",
   "delta": "ISS-442 目录化登记 (老账2 (负载开关换 UQFN-4))",
   "origin": "★ISS-442 = 【结构侧跨域差集单】(它把同 5 条板侧动作从台账侧目录化带出·★与 ISS-431 / ISS-435 同型·★所以同样要补登进增量注册表·否则差集闸 T1 判红⇒ 板那一趟会漏做⇒ 板 md5 变第二次★)★",
   "boardside_action": "U_EN_SW / U_PWR_SW 的 land 换 UQFN-4 (★现已落进清单页 B39_LOADSW_UQFN4_LAND★) (★ISS-442 侧同款登记·现已落进清单页 B39_LOADSW_UQFN4_LAND★)",
   "nets": [
    "BAT_SW",
    "PWR_ON"
   ],
   "refdes": [
    "U_EN_SW",
    "U_PWR_SW"
   ],
   "probe_tokens": [
    "U_PWR_SW",
    "UQFN-4",
    "TPS22991RAA land"
   ],
   "kind": "footprint_swap",
   "blind_class": [
    "same_marker_different_action"
   ],
   "criterion_cmd": "bash state/pcbnew_py.sh -c \"import pcbnew; b=pcbnew.LoadBoard('HW/PCB/demo_mainboard.kicad_pcb'); print([(f.GetReference(), len(list(f.Pads()))) for f in b.GetFootprints() if f.GetReference() in ('U_EN_SW','U_PWR_SW')])\"",
   "criterion_scripts": [
    "state/pcbnew_py.sh"
   ],
   "step": "S6",
   "changes_board_md5": true,
   "covered_by_item": "B39_LOADSW_UQFN4_LAND"
  }
 ],
 "legacy_gap_source": {
  "audit_page": "HW/PCB/BOARD_ONEPASS_VETO_TO_BOARDSIDE_GAP_AUDIT.md",
  "note": "★T3 从 ISS-412 真相页的机器块【实读】那 5 条差集 (★不许手抄★) ⇒ 老账一并纳入判据★"
 },
 "patch_proposals_for_main": [
  {
   "id": "P1",
   "target": "HW/check_onepass_preflight_coverage.py",
   "line_hint": "L98-L100 (SOURCES)",
   "change": "SOURCES 加 ISS-427 + ISS-430 (+ ISS-354)",
   "why": "★前置依赖: 不加 ⇒ B34~B37 落不进清单页 (P4 判「来源不明」· §4 已实跑复现)★",
   "risk_if_not_done": "4 条新板侧动作一条都进不了全集"
  },
  {
   "id": "P2",
   "target": "HW/PCB/BOARD_ONEPASS_PREFLIGHT.md",
   "line_hint": "items JSON 块 (33 -> 37)",
   "change": "新增 B34_ID_DETECT_ENC / B35_LIGHT_5V_SOURCE / B36_LED_G_ESCAPE / B37_TP_CSI_RELOC (9 字段逐字见 §5-1)",
   "why": "★§2 逐条表 = 板侧项全集的真源; 不加 ⇒ 板那一趟照 §2 执行必然漏 4 条★",
   "risk_if_not_done": "★板 md5 变第二次★"
  },
  {
   "id": "P3",
   "target": "HW/PCB/BOARD_ONEPASS_WORKPACKET.md",
   "line_hint": "§0.2 ③ 那一行",
   "change": "板侧改动清单 7 项 -> 8 项 (加 ⑧ = ISS-427/ISS-430 新增板侧项 4 条合并一条)",
   "why": "★覆盖度闸 P4 加严块只认 §0.2③ 的子项; 不登记 ⇒ 对这 4 条零敏感★",
   "risk_if_not_done": "4 条即使进了 §2, 也没有绑定约束"
  },
  {
   "id": "P4",
   "target": "HW/check_onepass_preflight_coverage.py",
   "line_hint": "L251-L258 (WP02_BINDING)",
   "change": "WP02_BINDING 加 ⑧ 键, 绑到 B34~B37 四条",
   "why": "★与 P3 配对; 只改作业包不改绑定表 ⇒ 覆盖度闸 P4 会因「子项集合与绑定表不一致」判红★",
   "risk_if_not_done": "覆盖度闸假红"
  },
  {
   "id": "P5",
   "target": "HW/check_onepass_preflight_coverage.py",
   "line_hint": "L86-L92 (MARKERS)",
   "change": "MARKERS 加 R_PU_ID0 + LIGHT_5V + LED_G_D + TP_CSI_D0_N (26 -> 30; 若同时落 ISS-412 的 P2 则 U_PWR_SW 也在内)",
   "why": "★没有标记 ⇒ 覆盖度闸对这 4 条零敏感★",
   "risk_if_not_done": "4 条新动作零标记保护"
  },
  {
   "id": "P6",
   "target": "HW/check_onepass_boardside_universe_delta.py",
   "line_hint": "本页 §8 机器块",
   "change": "★本单不挂链; 是否挂进 state/gate_check.py 由 main 拍 (建议: 落完 P1~P5 后再挂, 挂进去今天恒红)★",
   "why": "挂链是 main 的地界; 本单零挂链",
   "risk_if_not_done": "增量差集继续无人盯"
  },
  {
   "id": "P6",
   "target": "HW/check_onepass_preflight_coverage.py",
   "line_hint": "SOURCES (16 -> 17)",
   "change": "SOURCES 加 ISS-442 (★ISS-442 = 结构侧跨域差集单·它把 5 条板侧动作目录化带出 ⇒ 差集闸 T1 要求登记 ⇒ T4b 反向要求 source_iss ∈ SOURCES★)",
   "why": "★不加 ⇒ 差集闸 T1/T4b 判红 ⇒ 板那一趟照 §2+§0.2③ 做会漏做 ⇒ 板 md5 变第二次★",
   "risk_if_not_done": "★板 md5 变第二次★"
  }
 ],
 "closure_iss437": {
  "issue": "ISS-437",
  "generated_by": "hw-lead",
  "generated_at": "2026-11-30",
  "note": "★★ISS-437 ·「板那一趟」板侧项全集收口 · 追加块 (★追加式·老字一字未删★)★★ ★这一块把 ISS-431 / ISS-435 登记进【增量注册表】(★L-47: 假红修在【产生点】·闸的判据一字未动★)★ ⇒ 连带覆盖度闸 SOURCES 11 -> 16 (★多出来的 ISS-431 / ISS-435 是这两个单自己的号★)★",
  "what_changed": [
   "① 本页 §8 机器块的 `delta_actions` 由 4 条 (D1~D4) 增到 13 条: ★新增 9 条 = 9 个板侧项一一对应★",
   "★ 新增的 9 条 source_iss = ISS-431 (4 条: Δ1~Δ4 的目录化登记) / ISS-435 (5 条: 老账 5 条的规格化登记)★",
   "★**为什么必须登记**: 本闸 T1 要求「台账增量窗口内带出板侧动作的签收单, 必须全部在注册表里」⇒ ISS-431 (11-30 09:0x) 与 ISS-435 (11-30 10:35) 的 title 含 ID_DETECT / TP_CSI / SARADC / LIGHT_5V / R_PU_ID / U_PWR_SW ⇒ 被启发式判成「带出板侧动作的单」⇒ 但注册表写在 ISS-431 自己的交卷时 ⇒ ★**写不出「自己」, 也写不出后来的 ISS-435** ⇒ T1 假红★",
   "★**为什么这是产生点而不是闸**: 本闸的 token 启发式没有错 (ISS-431/435 确实带出了板侧动作) ⇒ 错的是【注册表没把它们登记进来】⇒ 按 L-47 假红修在产生点 ★",
   "★**连带**: 本闸 T4b 要求注册表声明的 source_iss ∈ 覆盖度闸 `SOURCES` ⇒ ★ISS-431 / ISS-435 必须进 SOURCES★ ⇒ 覆盖度闸 SOURCES 11 -> 16 (★真值, 不是拍出来的数★)",
   "② 覆盖度闸 `MARKERS` 26 -> 87 (★9 条动作的【全部位号载体 32 个→新增 28】+【全部网名载体 33 个】★)",
   "③ 清单页 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` 33 -> 42 条 (★B34~B42★) (★该页是 `state/_iss277_build_preflight.py` 的产物 ⇒ 必须同批改生成器并重跑, 否则钉板闸⑩ C2 逐字节对拍判红★)",
   "④ 作业包 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ③ 7 -> 12 个子项 (⑧~⑫)",
   "⑤ `HW/check_onepass_veto_to_boardside_gap.py` 的 T2 登记通道修 bug (★`t in it` 里 it 是 dict ⇒ 判的是键名 ⇒ 落完 9 条它照样红★)"
  ],
  "post_closure_truth": {
   "preflight_item_count": 42,
   "markers_count": 87,
   "sources_count": 16,
   "wp02_3_subitems": 12,
   "delta_actions_count": 13,
   "board_md5": "611b869e13518c3c023fb178f91a0075",
   "board_size": 4940213
  },
  "note_on_baselines": "★`baselines` 那一块是【ISS-431 交卷时的快照】(33 条 / 26 markers / 11 sources / 7 子项) ⇒ ★**保持原样不删不改** (★那是历史记录★) ⇒ 收口后的真值看 `post_closure_truth`★"
 },
 "main_catalog_addition": {
  "at": "2026-12-03 20:30",
  "by": "main",
  "what": "★ISS-442 补登 5 条 (D14~D18) + SOURCES 加 ISS-442 (16->17) + 补丁落地闸 TARGET_SOURCES_COUNT 16->17★",
  "why": "★差集闸 T1 判红 (ISS-442 带出板侧动作但没登记) ⇒ 板那一趟开工前硬条件★"
 }
}
```

---

## ★★§9 · ISS-437 收口追加块 (★追加式 · 老字一字未删 ★)★★

★**一句话**: ★**「板那一趟」板侧项全集已从 33 条收口到 42 条 (B34~B42) · 四个机器闸的【红项来源】全部消失 · 顺带修掉一处闸的真 bug (ISS-412 闸的 T2 登记通道) ★**★

★**为什么本页 §8 要补登记 ISS-431 / ISS-435** (★L-47: 假红修在【产生点】★): ★
★ 本闸的 T1 = 「台账增量窗口内【结构化字段】带出板侧动作的签收单, 必须全部在注册表里」· 锚点单 = ISS-412 (verify_date 2026-11-25 06:40) ⇒ ★**ISS-431 (11-30 09:0x 签收) 与 ISS-435 (11-30 10:35 签收) 的 title 含 `ID_DETECT` / `TP_CSI` / `SARADC` / `LIGHT_5V` / `R_PU_ID` / `U_PWR_SW` ⇒ 被启发式判成「带出板侧动作的单」**★
★ ⇒ ★**但注册表是在 ISS-431 自己的交卷时写的 ⇒ 它写不出「自己」, 更写不出后来的 ISS-435 ⇒ T1 恒红 ⇒ ★**这是假红, 不是现状漏项** (★L-47: 新产物把已签收的闸打红 ⇒ 假红修在产生点, 不许改判据逻辑去迁就新产物★)★
★ ⇒ ★**本单把 9 个板侧项一一登记进 `delta_actions`** (ISS-431 四条 Δ1~Δ4 + ISS-435 五条老账) ⇒ ★**闸的判据一个字都没改**, 反向用例照样能把它打红 ★**★

★**连带的一条 (★机器读数, 不是拍脑袋★)**: ★本闸 T4b 要求「注册表声明的 source_iss ∈ 覆盖度闸 SOURCES」⇒ ★**ISS-431 / ISS-435 这两个号必须进 SOURCES** ⇒ ★**覆盖度闸 SOURCES 11 -> 16** (★真值★)★

★**收口后的真值** (★全部本机实跑·见 `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_CLOSURE.md§2★): ★
★ 清单页条目 **42** (B01~B42) · `SOURCES` **16** · `MARKERS` **87** · 作业包 §0.2 ③ **12** 个子项 · 增量注册表 **13** 条 action · 板 md5 `611b869e13518c3c023fb178f91a0075` (★零写板★)★
