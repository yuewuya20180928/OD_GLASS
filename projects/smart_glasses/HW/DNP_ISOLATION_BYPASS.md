# HW/DNP_ISOLATION_BYPASS.md — 「DNP 装配隔离」双通道旁路审计 (★hw-lead · 2026-12-11 周窗口★)

> **一句话**: ★**「网表标 DNP ⇒ 实物不装」这条装配隔离规则, 在【板文件】和【贴片坐标导出器】
> 两条通道上【同时失效】** ★ ⇒ ★**现役投产包 `HW/PCB/production/` 会把 38 颗 BOM 判「不装」
> 的件, 按 `populate="true"` 发给贴片厂** ★ ⇒ ★**这一条 R3-A4 抓不到 (它只读板文件, 从不读产出包)** ★

| 项 | 值 |
|---|---|
| **触发** | ★**2026-12-11 19:5x hw-lead 周窗口** ★ — 铁律三「'禁止/隔离'类配置要问有没有第二条路能绕开」的自查 ★ |
| **机器闸** | ★**`HW/check_dnp_isolation_bypass.py`** (★6 条判据 · `--selftest` 10/10 rc=0 · 主模式 rc=1★) ★ |
| **一句话结论** | ★**闸红 1/6 通过** ⇒ ★**DNP 装配隔离存在旁路 ⇒ 不许投板** ★ |
| **证据分级** | 全部 **[实测]** (★本机实跑 · 逐条命令见 §B6★) ★ |
| **边界** | ★**零写板** (★三证 611b869e… / 4940213 B / 2026-11-06 07:07:17.362193413 跑前跑后逐字未动★) · ★**零落表** · ★**零改既有闸** (★R3 / gen_bom / gen_pcb_netlist_board / gate_check 一个字未改★) · ★**零挂链** · ★**零写别人的分片** · ★**零外发** · ★**未代拍** ★ |

---

## §0 · 为什么这件事值得单开一页

★**「DNP」是本项目唯一一个【装配隔离】语义**: 网表 `dnp` 列写 `DNP` ⇒ ★**这颗件实物不装** ★
⇒ 它是板侧唯一一条「**禁止装配**」的配置 ⇒ ★**按铁律三, 「禁止/隔离」类配置必须问一句
「有没有第二条路能绕开」, 并且【至少验两条通道】+【实测】** ★

★**本项目的装配隔离有两条通道 (★这是本单的结构性发现★)**:

| 通道 | 载体 | 谁在用 | 现状 |
|---|---|---|---|
| **① 工具层** | ★**板文件 `HW/PCB/demo_mainboard.kicad_pcb` 的 `(attr …)`** ★ | ★**KiCad 导出器 / 装配厂看板图** ★ | ★**0/186 个 footprint 有任何 DNP 标记** ★ |
| **② CLI/exec 层** | ★**`kicad-cli pcb export pos` / `export ipc2581`** ★ | ★**贴片厂真正吃的那两个文件** ★ | ★**现役产出包里 38 颗 DNP 件全在** ★ |

⇒ ★**一条通道绿不等于另一条通道绿** ⇒ ★**R3-A4 只判通道①, 从不读通道②的产物** ★

---

## §1 · 通道① 实测: 板文件里 DNP 标记 = 0

```
$ grep -c "exclude_from_bom"        HW/PCB/demo_mainboard.kicad_pcb   →  0
$ grep -c "exclude_from_pos_files"  HW/PCB/demo_mainboard.kicad_pcb   →  0
$ grep -c "(attr dnp)"               HW/PCB/demo_mainboard.kicad_pcb   →  0
$ grep -c "(attr"                    HW/PCB/demo_mainboard.kicad_pcb   →  0
```

★**板面 186 个 footprint, 连一个 `(attr` 块都没有** ⇒ ★**通道① 完全失效** ★

★**而 R3-A4 早就红着**: `python3 HW/check_netlist_contradiction_r3.py` ⇒
`R3-A4: MAIN_PCB且DNP 51 颗 · 在板上 40 颗 · 零标记 40 颗 ⇒ ❌ 红` ★

> ★★**但 R3-A4 红 ≠ 投产包是安全的** ★★ —— ★★它判的是「板文件里有没有标记」,
> ★★**它从不读 `HW/PCB/production/`** ⇒ ★★「板红着」和「贴片厂会拿到什么」之间,
> ★★**没有任何一道闸** ★★

---

## §2 · 通道② 实测: 贴片厂真正吃的两个文件里, 38 颗 DNP 件全在里面

### §2-1 · 贴片坐标文件 CPL

```
$ wc -l HW/PCB/production/pos/demo_mainboard-pos.csv      →  187 行 (1 表头 + 186 数据行)
$ head -1 HW/PCB/production/pos/demo_mainboard-pos.csv    →  Ref,Val,Package,PosX,PosY,Rot,Side
```

★**★CPL 的表头里【根本没有 DNP 那一列】★** ⇒ ★**贴片厂拿到这份坐标, 无从知道哪 186 颗里
有 38 颗「不装」** ★ ⇒ ★**它会照着坐标全贴** ★

★**实测交叉核对 (★BOM 判 DNP ∩ CPL★)**: ★**38 颗** ★

| 位号 | BOM dnp | 在 CPL? | IPC-2581 populate |
|---|---|---|---|
| `BT_432243` | DNP | ✔ 在 | ★**true** ★ |
| `U_BATPROT` (BQ2970 电池保护) | DNP | ✔ 在 | ★**true** ★ |
| `U_SUPV` (电压监控 + 复位) | DNP | ✔ 在 | ★**true** ★ |
| `Q1` / `Q2` (电池链 N-MOS) | DNP | ✔ 在 | ★**true** ★ |
| `X1` (晶振焊盘位, 明写「不装」) | DNP | ✔ 在 | ★**true** ★ |
| ★**其余 32 颗** ★ | DNP | ✔ 在 | ★**true** ★ |

### §2-2 · IPC-2581 装配指令

```
$ python3 HW/check_dnp_isolation_bypass.py   ⇒ T3: BOM 判 DNP 却 populate="true" 的 = 38
```

★**38 颗 DNP 件在 IPC-2581 里全部是 `populate="true"`** ⇒ ★**装配端会按「装上」执行** ★

### §2-3 · ★★同一份投产包里, 三件套互相矛盾★★

| 产物 | 对 `BT_432243` 的判定 | 口径 |
|---|---|---|
| ★**`doc/demo_mainboard-kicad-bom.xml`** ★ | ★**DNP** (第 5 格) ★ | ★**原理图口径** (★它带 DNP 列, 43 颗★) ★ |
| ★**`pos/demo_mainboard-pos.csv`** ★ | ★**在, 且无 DNP 列可辨** ★ | ★**板面口径** ★ |
| ★**`assembly/demo_mainboard-ipc2581.xml`** ★ | ★**populate="true"** ★ | ★**板面口径** ★ |

★**★原理图说「不装」, 坐标文件和装配指令说「装上」⇒ 装配端拿到的是两份互相矛盾的指令★★** ★

★**实测数**: ★**38 颗** 位号在 kicad-bom 里判 DNP, 同时出现在 CPL 里 ★

---

## §3 · 铁律三实测: `--exclude-dnp` 是真的第二条路 —— 但零标记时它也救不了

★**这是本单的核心实测**: ★**在沙盒板上用 pcbnew 打标记, 逐档测 `--exclude-dnp` 的效果** ★
(★全程只写项目盘沙盒 `tmp/iss451_sbx/dnp/`, 真板三证前后未动★)

★**★实测真值表 (★本机实跑 · 每格都是 CPL 数据行数★)★★:

| 板上打的标记 | ★**不加 `--exclude-dnp`** ★ | ★**加 `--exclude-dnp`** ★ | IPC-2581 populate |
|---|---|---|---|
| ★**零标记 (★现役真板★)** ★ | ★**186 (全漏)** ★ | ★**186 (全漏)** ★ | ★**true** ★ |
| `(attr dnp)` 单标 | ★**186 (全漏)** ★ | ★**183 (拦住 3)** ★ | ★**false** ★ |
| `(attr exclude_from_bom)` 单标 | ★**186 (全漏)** ★ | ★**186 (全漏)** ★ | ★**false** ★ |
| `(attr exclude_from_pos_files)` 单标 | ★**183 (拦住 3)** ★ | ★**183 (拦住 3)** ★ | ★**true** ★ |
| ★**三件套 (★生成器现状写法★)** ★ | ★**183 (拦住 3)** ★ | ★**183 (拦住 3)** ★ | ★**false** ★ |

### ★★三条结论★★

1. ★**★「第二条路」确实存在**: `kicad-cli pcb export pos --exclude-dnp` ★**是真的独立拦阻机制** ★
   ⇒ ★**(attr dnp) 单标时: 不加 ⇒ 186 行漏, 加 ⇒ 183 行拦住** ⇒ ★**这个开关不是摆设** ★
2. ★**★但零标记时它【也拦不住】**: 现役真板 (零标记) 加不加 `--exclude-dnp` ⇒ ★**都是 186 行** ★
   ⇒ ★**★它只认板上的 DNP 标记 ⇒ 通道② 的开关救不了通道① 的缺失★★** ★
3. ★**★「只打 `exclude_from_bom`」是半截修法**: 那一栏进 BOM (不进备料清单) 但 ★**不进 CPL** ★
   ⇒ ★**贴片厂照样照坐标贴上** ⇒ ★**⇒ 三件套必须【一起打】, 少一个都不行** ★

★**⇒ 修复方向 (★不代拍·交 main 裁决★)**: ★**① 板面补齐三件套标记 (通道①)
+ ② `state/gen_production_pack.sh` 的 `pcb export pos` 加 `--exclude-dnp` (通道② 兜底)
+ ③ 语义差集 (见 §4) 一并解** ★

---

## §4 · ★★第三件更危险的事: 生成器与 BOM 的 DNP 语义不一致 ⇒ 会【少贴必装件】★★

★**★两边都在读同一个 `dnp` 列, 但聚合规则不同★★:

| 产生点 | 规则 | 结果 |
|---|---|---|
| ★**`state/gen_pcb_netlist_board.py::dnp_refs_from_rows`** ★ (★写进板文件★) | ★**逐行 ANY**: ★**该行 dnp=='DNP' ⇒ 整个 ref 算 DNP** ★ | ★**51 个位号** ★ |
| ★**`state/gen_bom.py`** ★ (★L225~L234★) | ★**逐器件 ALL**: ★**所有脚都 DNP 才算整器 DNP; ★有一脚必装 ⇒ 整器标必装** ★ | ★**47 个位号** ★ |

★**★差集里【在板上】的 = 3 颗 —— 而这 3 颗 BOM 明写「必装」★★**:

| 位号 | BOM dnp | 网表 dnp 列逐行 | 后果 |
|---|---|---|---|
| ★**`U_DCDC_VCORE`** ★ | ★**必装** ★ | ★**['必装'(EN_VCORE), 'DNP'(V_CORE)]** ★ | ★**V_CORE 轨的 DC-DC 会被踢出 CPL + 踢出 BOM** ★ |
| ★**`U_DCDC_VIO`** ★ | ★**必装** ★ | ★**['必装'(EN_VIO), 'DNP'(V_SOC_IO)]** ★ | ★**V_SOC_IO 轨的 DC-DC 同上** ★ |
| ★**`Q_ENVC`** ★ | ★**必装** ★ | ★**['DNP'(PG_AND), '必装'(GND), '必装'(EN_VCORE)]** ★ | ★**EN_VCORE 的 AND 门会被踢出** ★ |

★**★为什么这颗比 §2 的 38 颗更危险★★:
★**38 颗 = 多贴「不装」的件** ⇒ ★**占料 + 可能短接** (★但贴片厂看得到 BOM 里有 DNP 标★)
★**3 颗 = 【少贴「必装」的件】** ⇒ ★**板子装出来【缺 DC-DC】⇒ 整板不工作** ⇒ ★**而且
BOM 上写着「必装」⇒ 备料齐了、坐标里没有 ⇒ 谁都不会发现, 直到上电没电压** ★

★**★注意: 这 3 颗现在【还没出事】—— 因为板面一个标记都没有 (通道① 已失效) ⇒
生成器那套 ANY 语义【根本没被执行过】。★** ★
★**⇒ 一旦有人按 §3 的方向去补标记, 这 3 颗会【同时】被误标 ⇒ ★
⇒ ★★所以 §3 的修复必须【连 §4 的语义一起修】, 否则修好通道① 就踩中通道① 的新坑★★** ★

### ★★§4-1 · ★★与 ISS-190 的耦合 (★本单实测查出的·交叉登记·不改他人单★)★★

★**★本单实测时发现: §3 的修复【单独做不够】—— 它会踩到另一条已登记的缺陷★★**

```
$ 网表实测链 (HW/netlist_v1.csv 逐行):
  R_SUPV_DIV1   RAIL_V_SOC_IO --[0Ω ±1% 跳线 (首版装 0Ω)]--> R_SUPV_DIV1    dnp=必装
  R_SUPV_DIV2   R_SUPV_DIV1   --[0Ω ±1% 跳线 (首版装 0Ω)]--> R_SUPV_DIV2    dnp=必装
  R_SUPV_DIV2   R_SUPV_DIV2   --[0Ω ±1% 跳线 (首版装 0Ω)]--> GND           dnp=必装
  U_SUPV        U_SUPV pin5   --SUPV_SENSE--> U_SUPV                       dnp=DNP
```

★**⇒ `RAIL_V_SOC_IO` 经两颗 0Ω 直通 `GND` (★与 U_SUPV 装不装【无关】★)** ★
★**⇒ 这正是 hw-lead 上周答复 sw-lead 的 `iss190_netlist_supv_divider_0R_short`
(★verdict: ★**两颗 0Ω 位随 U_SUPV 改 DNP, 零成本**★)★ ★

★**★★两条耦合的后果 (★本单必须写清楚, 否则会有人只修一条★)★★:

| 情形 | U_SUPV | 两颗 0Ω | V_SOC_IO | 板 |
|---|---|---|---|---|
| ★**现况 (CPL 现状)** ★ | ★**被贴 (CPL 说装)** ★ | ★**被贴** ★ | ★**0Ω 直通地 ⇒ 短路** ★ | ★**死** ★ |
| ★**只修 DNP 隔离 (按 ALL 语义)** ★ | ★**被正确踢出** ★ | ★**仍被贴 (必装)** ★ | ★**0Ω 直通地 ⇒ 短路** ★ | ★**仍然死** ★ |
| ★**★两条同批解 (0Ω 随 U_SUPV 改 DNP)★★** ★ | ★**不贴** ★ | ★**不贴** ★ | ★**不断** ★ | ★**活** ★ |

⇒ ★★**⇒ §3 的修复必须与 ISS-190 的落表批【同批】, 否则「修好装配隔离」这一趟
会把板推进一个【看起来更干净、实际照样死】的状态★★** ★

★**★边界: 本单【不改】sw-lead 的 ISS-190 单, 【不代拍】落表批, 只登记耦合关系 (→ U-6)★★** ★

★**★附: `Q_ENVC` 这条还有第三层 (★ISS-190 已登记·本单只补一个数★)★★:
`state/gen_pcb_netlist_board.py` 1159 行附近 + `HW/check_netlist_contradiction_r3.py` R3-A4
★**用的也是 ANY 语义** ⇒ ★**R3-A4 判红时用的是生成器同一套口径 ⇒
⇒ ★★它【抓不到】这个语义差集 (★它只会说「零标记 38 颗」, 不会说「你补标记后会误标 3 颗必装件」)★★ ★

---

## §5 · 为什么这条以前没被拦下 (★病根分析★)

| # | 原因 | 证据 |
|---|---|---|
| 1 | ★**R3-A4 只读板文件, 从不读产出包** ★ | `HW/check_netlist_contradiction_r3.py::rule_A4` 只查 `(attr …)` 三件套 ★ |
| 2 | ★**投产包生成脚本没有 `--exclude-dnp`** ★ | `state/gen_production_pack.sh` L39: `$KC pcb export pos -o … --side both --format csv --units mm` ★ |
| 3 | ★**产出包没有任何闸** ★ | 全仓 `grep -rl "pos.csv\|demo_mainboard-pos"` ⇒ ★**只有 `state/chain_gate.py`** ★ (★它只是被调用, 不判内容★) ★ |
| 4 | ★**板面标记的「修法」从没落过盘** ★ | ★**生成器 2026-11-17 (ISS-269 X-4) 就写好了打标记的代码, 但那之后板一次没重生成过 ⇒ 标记一行没落** ★ |

★**⇒ 病根: 「DNP 标记」这条链的【产生点】写好了, 但【落盘动作】没发生;
【检查点】只覆盖产生点, 不覆盖产物 ⇒ ★★链条中段整段没人看★★** ★

---

## §6 · 自证复现命令 (★一条命令跑完★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 -B HW/check_dnp_isolation_bypass.py --selftest   # rc=0 · 10/10 · ALL TESTS PASS
python3 -B HW/check_dnp_isolation_bypass.py                # rc=1 · 1/6 通过 (★闸红 = 真有旁路★)
```

★**★关键读数 (★本机实跑·逐条可复现★)★★:

| 读数 | 值 | 出处 |
|---|---|---|
| 板面 footprint 总数 | ★**186** ★ | T1 |
| ★**BOM 判 DNP 且在板的位号** ★ | ★**38** ★ | T1 |
| ★**板面已打 DNP 标记的** ★ | ★**0** ★ | T1 |
| ★**CPL 数据行数** ★ | ★**186** ★ | T2 |
| ★**BOM 判 DNP 却出现在 CPL 的** ★ | ★**38** ★ | T2 |
| ★**BOM 判 DNP 却 populate=true 的** ★ | ★**38** ★ | T3 |
| ★**kicad-bom.xml 标 DNP 的** ★ | ★**43** ★ | T4 |
| ★**kicad-bom 判 DNP 却出现在 CPL 的** ★ | ★**38** ★ | T4 |
| ★**生成器语义 DNP 位号** ★ | ★**51** ★ | T6 |
| ★**gen_bom 语义 DNP 位号** ★ | ★**47** ★ | T6 |
| ★**语义差集里在板的** ★ | ★**3** ★ | T6 |
| ★**零标记板加不加 `--exclude-dnp`** ★ | ★**186 / 186 (都漏)** ★ | T5① |
| ★**(attr dnp) 单标加不加** ★ | ★**186 / 183** ★ | T5② |
| ★**exclude_from_bom 单标加不加** ★ | ★**186 / 186 (都漏)** ★ | T5③ |

---

## §7 · 未决项与卡点 (★需要谁回答什么★)

| # | 未决 | 需要谁 | 期望时限 | 备注 |
|---|---|---|---|---|
| U-1 | ★**§4 的 3 颗语义差集怎么解**: ★**改 `dnp_refs_from_rows` 成 ALL 语义 (★与 gen_bom 对齐★) · ★还是改网表那 6 行的 `dnp` 列** ★ | ★**main** ★ (★★`state/gen_pcb_netlist_board.py` 是生成器 = 板那一趟的地界★★) | ★**2026-12-14** ★ | ★**hw-lead 不代拍** ★ — ★**两条路都有代价**: ★改语义 ⇒ 别的行语义跟着动; ★改网表 ⇒ 要走落表链 (★板 md5 会变★) ★ |
| U-2 | ★**§3 的修复要不要连 `--exclude-dnp` 一起加** (★`state/gen_production_pack.sh` L39★) | ★**main** ★ (★投产包脚本是 main 的地界★) | ★**2026-12-14** ★ | ★**hw-lead 只给实测证据** ★ — ★**实测: 零标记时加了也白加; 三件套打齐后加了是冗余兜底** ★ |
| U-3 | ★**本闸要不要挂进门禁链** (★`state/gate_check.py` 的 `PINNED_MD5_GATES` / `EXTRA_GATES`★) | ★**main** ★ (★挂链是 main 的机制地界·ISS-446★) | ★**2026-12-14** ★ | ★**hw-lead 零挂链** ★ — ★**挂上去会红 (rc=1) ⇒ 需要 main 同时决定「挂不挂」与「红了怎么办」** ★ |
| U-4 | ★**现役 `HW/PCB/production/` 那一版要不要作废重出** (★它已经带着 38 颗 populate=true★) | ★**main** ★ | ★**2026-12-14** ★ | ★**★这一版千万别直接发给贴片厂★★** ★ |
| U-5 | ★**★「BOM 的 `dnp` 列」到底是不是 demo 板的装配真值★**: ★**那 38 颗的 memo 多写「方案A/B 二选一或预留位; 板上有位置但首版不贴」** ★ ⇒ ★**「不装」可能指的是【产品首版】, 而 demo 板是 Type-C 供电不装电池 (ISS-169 已定) ⇒ 这批件在 demo 板上「该不该贴」是个独立问题** ★ ⇒ ★**本单的判据只主张【同一份投产包内部不许自相矛盾】(kicad-bom 说 DNP vs CPL/IPC 说装), 不主张「这 38 颗在 demo 板上一律不该贴」** ★ | ★**main** ★ (★装机形态与备料口径★) | ★**2026-12-18** ★ | ★**hw-lead 不代拍** ★ — ★**★这一条决定 §2 的后果是「占料 + 可能短接」还是「只是坐标冗余」★** ★ |
| U-6 | ★**★与 ISS-190 的耦合 (★本单实测查出的, 交叉登记·不改他人单★)★**: ★**两颗 `R_SUPV_DIV1/DIV2` 都是 0Ω 且 BOM 标「必装」** ★ ⇒ ★**网表链 = `RAIL_V_SOC_IO → R_SUPV_DIV1(0Ω) → R_SUPV_DIV2(0Ω) → GND`** ★ ⇒ ★**⇒ V_SOC_IO 经 0Ω 直通地 (★与 U_SUPV 装不装无关★)** ★ ⇒ ★**★这正是我上周答复 sw-lead 的 `iss190_netlist_supv_divider_0R_short` 那一条 (★verdict: 两颗 0Ω 位随 U_SUPV 改 DNP, 零成本★)** ★ ⇒ ★**★⇒ 两条必须同批解: 只修 DNP 隔离 (按 ALL 语义 ⇒ U_SUPV 被正确踢出 CPL) 而不动两颗 0Ω ⇒ V_SOC_IO 照样短路 ⇒ 板照样死** ★ | ★**main** ★ (★两条同属「板那一趟」落表批★) | ★**2026-12-14** ★ | ★**hw-lead 只登记耦合关系, 不动 sw-lead 的单, 不代拍落表批** ★ |

---

## §8 · 边界声明

### §8-1 · 改了什么

| # | 文件 | 动作 | 性质 |
|---|---|---|---|
| 1 | ★**`HW/check_dnp_isolation_bypass.py`** ★ | ★**新建** (★20 KB · 6 条判据 · `--selftest` 10/10★) ★ | ★**新机器闸 (零挂链)** ★ |
| 2 | ★**`HW/DNP_ISOLATION_BYPASS.md`** ★ | ★**新建 (本文件)** ★ | ★**真相页** ★ |
| 3 | ★**`state/fragments/hw.yaml`** ★ | ★**只加** (status / answers / interface_claims / needs_from / artifacts) ★ | ★**走 `frag_write.py` 原子写** ★ |
| 4 | ★**`state/issue_log.yaml`** ★ | ★**只改 owner==hw-lead 的行** ★ | ★**flock + 锁内重读 + 原子写** ★ |
| 5 | ★**`HANDOFF/2026-12-11_hw-lead_周更新.md`** ★ | ★**新建** ★ | ★**交卷页 (B1~B6)** ★ |

### §8-2 · 没改什么 (★逐条自证★)

| # | 没动的东西 | 自证命令 | 读数 |
|---|---|---|---|
| 1 | ★**板文件** ★ | `md5sum HW/PCB/demo_mainboard.kicad_pcb` | ★**611b869e13518c3c023fb178f91a0075 / 4940213 B / 2026-11-06 07:07:17.362193413 (跑前跑后逐字未动)** ★ |
| 2 | ★**网表 / 脚表 / BOM** ★ | `md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv` | ★**逐字节未动 (本单零落表)** ★ |
| 3 | ★**既有闸脚本** ★ | `git diff --stat HW/check_netlist_contradiction_r3.py state/gen_bom.py state/gen_pcb_netlist_board.py state/gate_check.py` | ★**零改动** ★ |
| 4 | ★**门禁链** ★ | `grep -c check_dnp_isolation_bypass state/gate_check.py` | ★**0 (零挂链)** ★ |
| 5 | ★**别人的分片** ★ | `md5sum state/fragments/{pm,sw,mech}.yaml` | ★**逐字节未动** ★ |
| 6 | ★**投产包** ★ | `md5sum HW/PCB/production/MANIFEST.md5` | ★**未动 (本单只读, 不重出)** ★ |
| 7 | ★**外部动作** ★ | — | ★**零外发 · 零联系供应商 · 零采购单 · 零放行 RFQ** ★ |

### §8-3 · 未代拍

★**本单没有替 main 拍任何一条** ★ —— §7 的 U-1~U-5 **全部交 main 裁决** ★
★**尤其是 U-1 (语义差集怎么解)**: ★**hw-lead 给了两条路的代价, 但没选** ★
