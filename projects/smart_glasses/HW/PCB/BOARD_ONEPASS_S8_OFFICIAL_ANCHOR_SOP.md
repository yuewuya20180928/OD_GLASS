# BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_SOP · S8 官方锚点臂 (方案 A) 作业包

> ★**单号**: ISS-420 · ★**派活**: 项目总工 (main / moli) · ★**执笔**: hw-lead (硬件总工) · ★**时刻**: 2026-11-29 22:0x (Asia/Shanghai)
> ★**性质**: ★**作业包 · 零写板 · 零落表 · 零改既有闸判据 · 零改生成器代码 · 零外发 · 不代拍** ★
> ★**配套真相页**: ★`HW/PCB/BOARD_ONEPASS_S8_OFFICIAL_ANCHOR_REHEARSAL.md` ★
> ★**配套机器闸**: ★`HW/check_s8_official_anchor_rehearsal.py` ★

---

## §0 · 三句话 (★先看这个★)

1. ★**本作业包描述的是「板那一趟」要干什么 —— 但本单【不执行】那一趟** ★
   ⇒ ★**本单执行的是【沙盒预演 + 机器闸】, 官方板 `HW/PCB/demo_mainboard.kicad_pcb` 一个字节都不许动** ★
2. ★**那一趟的落板坐标 = 官方锚点臂的 20 个钉位** (★19 个官方现读 + `R_SEL_D3_P` 换位到 (122.30, 5.50)★)
3. ★**那一趟能不能开 = 本闸 rc=0** (★T1 锚点 / T2 lane 交叉 / T3 ISS-417 / T4 名单制 / T5 unc / T6 零写板 / T7 零挂链★)

---

## §1 · 执行顺序 (★逐字可粘贴 · 每步期望 rc · 每步产物落哪★)

★**★所有命令都在项目根 `/home/yuewuya/.openclaw/workspace/projects/smart_glasses` 下跑★**

### ★第 0 步 · 开跑前的自证 (★零写板基线)★

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
mkdir -p logs/iss420 tmp/iss420
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv \
  | tee logs/iss420/00_prefix_md5.txt
stat -c '%n size=%s mtime=%y' HW/PCB/demo_mainboard.kicad_pcb \
  | tee logs/iss420/00_prefix_stat.txt
```

★**期望**: ★**rc=0** ★ · ★**基线必须逐字等于** ★

```
611b869e13518c3c023fb178f91a0075  HW/PCB/demo_mainboard.kicad_pcb
6aee500e60ba0732f83a9cf557ba90ab  HW/netlist_v1.csv
9174309df1ec9411ac8e8d9e80ee386a  HW/netlist_v1_pins.csv
5b9993992405904a60ac96a020b375d8  HW/BOM_v1.csv
HW/PCB/demo_mainboard.kicad_pcb size=4940213 mtime=2026-11-06 07:07:17.362193413
```

★**★基线不符 ⇒ 立刻停 ⇒ 【输入问题, 不是判据问题】★**

### ★第 1 步 · 跑 ISS-417 的闸 (★复用·判据一个字不许改★)★

```bash
python3 HW/check_s8_arm_geometry_prescreen.py --selftest | tee logs/iss420/06_iss417_prescreen_selftest.txt
python3 HW/check_s8_arm_geometry_prescreen.py | tee logs/iss420/06_iss417_prescreen_bare.txt
```

★**期望**: ★**selftest rc=0** (★末行 `ALL TESTS PASS`★) · ★**裸跑 rc=1** (★现状红: 除官方锚点臂外的 7 个配方全撞 T4★)
★**产物**: `logs/iss420/06_iss417_prescreen_selftest.txt` + `logs/iss420/06_iss417_prescreen_bare.txt`
★**★看什么**: ★**裸跑输出里 `配方 #N` 的 `阻塞冲突` 一列 ⇒ 官方锚点臂那一条必须是 `阻塞冲突 0`** ★

### ★第 2 步 · 跑名单制闸的自测 (★复用·判据一个字不许改★)★

```bash
python3 state/compare_arm_official.py --self-test | tee logs/iss420/07_nameplate_selftest.txt
```

★**期望**: ★**rc=0** (★末行 `ALL TESTS PASS`★) · ★**产物**: `logs/iss420/07_nameplate_selftest.txt`

### ★第 3 步 · 跑本单的新闸自测 (★6 条反向用例必须真能打红★)★

```bash
python3 HW/check_s8_official_anchor_rehearsal.py --selftest | tee logs/iss420/08_iss420_gate_selftest.txt
```

★**期望**: ★**rc=0** (★末行逐字 `ALL TESTS PASS`★)
★**产物**: `logs/iss420/08_iss420_gate_selftest.txt`
★**★看什么**: ★**6 条反向用例 (a)..(f) 必须全是 `PASS` 行 —— ★`PASS` 的含义是【该反向用例真能把对应判据打红】★** ★

### ★第 4 步 · 跑沙盒臂 (★零写板·产物落项目盘·★这一步就是本单的工作量★)★

```bash
bash state/iss420_s8_official_anchor_arm.sh | tee logs/iss420/00_arm_driver.log
```

★**期望**: ★**rc=0** (★链跑完 + 产物拷回项目盘★)
★**产物落点 (★全部项目盘, 一律不许落 `/tmp`★)** ★:

| 产物 | 路径 |
|---|---|
| 路由产物板 | `tmp/iss420/iss420_official_anchor_R.kicad_pcb` |
| 链产物板 | `tmp/iss420/chain/final_chain.kicad_pcb` |
| 链产物 DRC json | `tmp/iss420/chain/final_chain.kicad_pcb.drc.json` |
| 路由日志 | `logs/iss420/01_arm_route.log` |
| 裸板 DRC json | `logs/iss420/02_arm_drc.json` |
| env 快照 (★交卷要用★) | `logs/iss420/03_arm_env_snapshot.txt` |
| 链日志 | `logs/iss420/04_chain.log` |

★**★沙盒纪律 (★三条硬红线★)** ★:
① ★**绝不许设 `PCB_ALLOW_OFFICIAL=1`** (★它会覆盖 `HW/PCB/PCB_NETLIST_FILL.txt`★) ★
② ★**绝不许让 `PCB_REPORT` 指向 `HW/PCB/PCB_NETLIST_FILL.txt`** ★
③ ★**官方板一个字节都不许动** ⇒ ★**收工必须再跑一次第 5 步的 md5 三证比对** ★

### ★第 5 步 · 跑本单的新闸裸跑 (★判决★)★

```bash
python3 HW/check_s8_official_anchor_rehearsal.py | tee logs/iss420/09_iss420_gate_bare.txt
```

★**期望**: ★**rc=0** ★ (★T1..T7 全 PASS★) —— ★**rc=1 ⇒ 官方锚点臂 REJECT ⇒ 走 §3 回滚阶梯★**
★**产物**: `logs/iss420/09_iss420_gate_bare.txt`

### ★第 6 步 · 名单制闸对【候选板 vs 官方板】直接跑一次 (★留证·不改判据★)★

```bash
python3 state/compare_arm_official.py \
  tmp/iss420/chain/final_chain.kicad_pcb HW/PCB/demo_mainboard.kicad_pcb \
  | tee logs/iss420/10_nameplate_candidate_vs_official.txt
echo "rc=$?" | tee -a logs/iss420/10_nameplate_candidate_vs_official.txt
```

★**期望**: ★**rc=0 (ACCEPT)** ★ ⇒ ★**退铜名单空 + 差分死腿空** ★
★**★注意 (★读数口径★)**: ★**本臂是【同工艺对照臂】(★与 `iss325_s8ctl` 同一天同代码★), 官方链 stage-1 板是 2026-11-06 的产物 ⇒ ★**与官方板直接比会有【工艺漂移造成的假退铜/假死腿】★ ⇒ ★**判【官方锚点臂好不好】要跟同工艺对照臂比, 判【能不能落板】才跟官方板比 (★口径由 main 拍, 见真相页 §5 Q5★)** ★

### ★第 7 步 · 收工自证 (★零写板 / 零落表★)★

```bash
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv \
  | tee logs/iss420/11_post_md5.txt
stat -c '%n size=%s mtime=%y' HW/PCB/demo_mainboard.kicad_pcb \
  | tee logs/iss420/11_post_stat.txt
diff <(sort logs/iss420/00_prefix_md5.txt) <(sort logs/iss420/11_post_md5.txt) \
  && echo "★零写板 + 零落表 三证逐字相同★" | tee logs/iss420/12_zero_write_proof.txt
```

★**期望**: ★**rc=0** (★diff 无输出 + 打出「三证逐字相同」★)

### ★第 8 步 · 合并 + 门禁 (★★改了分片必须跑★★)★

```bash
python3 state/merge.py | tee logs/iss420/13_merge.txt
python3 state/gate_check.py | tee logs/iss420/14_gate_check.txt
```

★**期望**: ★**两个都 rc=0** ★

---

## §2 · 「本趟不动板」的边界声明

★**★本单 (ISS-420) = 沙盒 + 分析 + 新闸 ⇒ 零写板★**

| 动作 | ★**本单 (ISS-420) 做不做** ★ | ★**「那一趟」做不做** ★ | 说明 |
|---|---|---|---|
| ★**写 `HW/PCB/demo_mainboard.kicad_pcb`** ★ | ★**不做** ★ | ★**做 (只做一次)** ★ | ★**本单只读** ★ |
| ★**改 `PCB_PART_POS` 跑真板** ★ | ★**不做** ★ | ★**做** ★ | ★**本单跑的是沙盒臂, `PCB_OUT` 指向 `tmp/iss420/`★ ★ |
| ★**设 `PCB_ALLOW_OFFICIAL=1`** ★ | ★**绝不做** ★ | ★**由 main 授权后做** ★ | ★**它会覆盖 `HW/PCB/PCB_NETLIST_FILL.txt`★ ★ |
| ★**改 `HW/PCB/PCB_NETLIST_FILL.txt`** ★ | ★**不做** ★ | ★**做 (★那才是落表★)** ★ | ★**本单 `PCB_REPORT` 指向沙盒** ★ |
| ★**改网表 / 脚表 / BOM** ★ | ★**不做** ★ | ★**做 (★A1/A2/A3 落表★)** ★ | ★**本单三个 md5 前后逐字相同** ★ |
| ★**改 `state/gen_pcb_netlist_board.py` / `gen_pcb_routing.py`** ★ | ★**不做** ★ | ★**做 (★若要改路由器, 另开一单★)** ★ | ★**本单只读** ★ |
| ★**改 `HW/check_s8_arm_geometry_prescreen.py` / `state/compare_arm_official.py`** ★ | ★**不做 (只调用)** ★ | ★**不许改** ★ | ★**判据不许为了放行而改** ★ |
| ★**改 `HW/PCB/LAYOUT_FIX_SPEC.md` / `BOARD_ONEPASS_S8_GEOMETRY_PRESCREEN.md`** ★ | ★**不做 (只引用)** ★ | ★**不许改** ★ | ★**既有页正文一字未动** ★ |
| ★**改历史臂脚本** ★ | ★**不做** ★ | ★**不许改** ★ | ★**本单只新增 `state/iss420_s8_official_anchor_arm.sh`★ ★ |
| ★**挂新闸进 `state/gate_check.py`** ★ | ★**不做 (零挂链)** ★ | ★**由 main 拍** ★ | ★**本单 T7 会自己查这件事** ★ |
| ★**写 `state/issue_log.yaml` (自签)** ★ | ★**不做** ★ | ★**由 main 签** ★ | ★**本单不代拍** ★ |
| ★**外发邮件 / 询价 / 采购** ★ | ★**绝不做** ★ | ★**绝不做** ★ | ★**老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信** ★ |
| ★**写别的 agent 的分片** ★ | ★**不做** ★ | ★**不做** ★ | ★**本单只写 `state/fragments/hw.yaml`** ★ |

---

## §3 · 三档回滚阶梯 (★官方锚点臂 REJECT ⇒ 退到哪一档★)

★**★触发条件 (★任一条成立就退档★)**: ★**新闸 rc=1** ★ · ★**名单制闸 REJECT** ★ · ★**unc 变多 (＞45)** ★ · ★**DRC ≠ 0** ★

| 档 | ★**退到哪** ★ | ★**这一档做什么** ★ | ★**这一档的代价 / 风险** ★ | ★**谁拍** ★ |
|---|---|---|---|---|
| ★**档① (最近)** ★ | ★**方案 B: `R_SEL_D3_P` 留在官方板原位 (78.90, 9.50)** ★ | ★**20 个钉位里只有 19 个换位, `R_SEL_D3_P` 不动** ★ ⇒ ★**lane 交叉 = 8 (与官方板现状完全一致·零新增风险)★** ★ ⇒ ★**T2 会判红 (★本闸 T2 目标 = 0★) ⇒ ★**这一档要 main 明确改判据目标, 不许悄悄跑** ★ | ★**保住现状的 8 处交叉 ⇒ 官方板本来就布不通的那 8 条 SRC 腿大概率还是布不通 ⇒ unc 归不了零** ★ | ★**main** ★ |
| ★**档②** ★ | ★**回到 ISS-417 的结论: 【现盘不许开臂】** ★ | ★**不动布局, 不跑本臂; 把本单产出登记成【方案 A 的几何可行性已验证, 但unc 归零要方案 C】⇒ ★**把 45 条按「可布 / 不可布」分级放行 (带遗留清单投板) = 方案 C4** ★ | ★**带未布线投板 ⇒ 必须在 Gerber 评审页显式登记, 不许默默带过** ★ | ★**老板** ★ |
| ★**档③ (最远)** ★ | ★**方案 C: 动板形 / 层数** ★ | ★**C1 板加宽 (x 方向 +10..20mm)** ★ · ★**C2 层数 4→6 (加 2 个内层)** ★ · ★**C3 SoM 下移 (y 6→12)** ★ | ★**C1/C3 ⇒ 板框变 ⇒ `HW/PCB/demo_mainboard_params.json` 板段要同步改 ⇒ 结构侧要确认边框; C3 ⇒ SoM 座 4 个要整体挪 ⇒ 牵动 400 脚映射 ⇒ 风险最大; C2 ⇒ 叠层/阻抗要重算 (`HW/PCB/STACKUP.md` · `STACKUP_IMPEDANCE.md`) + 成本↑** ★ | ★**老板 (板框 / 层数) + mech + hw** ★ |

★**★退档纪律★**: ★**退档不是「改判据让它绿」** ★ ⇒ ★**每一档退档都要 main 在 `STATE.yaml` / 派活单上留一条书面口径, 且新闸的判据目标 (★T2 = 0 还是 = 8★) 必须同步改, 否则闸与口径脱节 = 闸门形同虚设** ★

---

## §4 · 「那一趟」要同批做的清单 (★★这才是这一趟真正要落板的东西★★)

★**★铁律: 「板只改一次」⇒ 下列全部要在同一趟落, 不许分两趟 (★分两趟 = 板 md5 变两次 = 2-4 周 + ¥4-8K 返工★)** ★

| # | ★**项** ★ | ★**内容** ★ | ★**谁** ★ | ★**判据** ★ |
|---|---|---|---|---|
| 1 | ★**A0 · 布局落板** ★ | ★**`PCB_PART_POS` 显式钉 20 个器件 (★19 个官方现读 + `R_SEL_D3_P` → (122.30, 5.50)★) ⇒ ★**真实位移只有 1 个 (`R_SEL_D3_P`), 其余 19 个是固化钉位** ★ | ★**hw** ★ | ★**逐个 ±0.01mm (新闸 T1)** ★ |
| 2 | ★**A1 · `BAT_DET` 落表** ★ | ★**`BAT_DET` 网 (45 条里的第 27 条) 终点没定义 ⇒ 布不了** ★ (★`LAYOUT_FIX_SPEC.md` §6 第 1 条·未决项★) | ★**老板拍 + hw 落** ★ | ★**网表里有终点** ★ |
| 3 | ★**A2 · ESD 决策落表 (W-1 / W-2)** ★ | ★**实测 `D_ESD_CAM.2` 挂在 `CSI_D0_CK_P` (高速差分正线) 上 ⇒ 负线没 ESD, 但配置没拍 ⇒ 这条腿的器件钉位定不下来** ★ | ★**老板拍 + hw 落** ★ | ★**配置页有书面结论** ★ |
| 4 | ★**A3 · `Q_PG` 极性 (W-4)** ★ | ★**`PWR_GOOD` (第 5 条) 的 `Q_PG.3` 极性没定** ★ | ★**老板拍 + hw 落** ★ | ★**网表极性对得上** ★ |
| 5 | ★**A4 · `D_LED_G` 物理位置** ★ | ★**`LED_G_D` 走线 93.49mm (`R_LED_G.2`@7.5,62.6 ↔ `D_LED_G.1`@100.8,56.6) ⇒ 要么挪 LED, 要么改网表** ★ | ★**mech + 老板** ★ | ★**结构图有 LED 位置** ★ |
| 6 | ★**A5 · `FSIN_OUT` 3.01mm 布不通** ★ | ★**`R_SER_FSIN.1`@93.30,46.60 ↔ `TP_FSIN.1`@93.50,49.60 ⇒ 3mm 都接不上 ⇒ 疑似逃逸方向 bug, 不是布局问题** ★ | ★**hw + 路由器作者** ★ | ★**要么修路由器 (另开一单), 要么显式登记为遗留** ★ |
| 7 | ★**A6 · 落表 (网表 / 脚表 / BOM)** ★ | ★**三个表的 md5 在那一趟【必须变】(★因为改了布局/极性/网表★) ⇒ ★**落表要跟布局同批, 不许事后补** ★ | ★**hw** ★ | ★**`state/check_pcb_nets.py` parity rc=0** ★ |
| 8 | ★**A7 · 闸链复跑** ★ | ★**① 新闸 `HW/check_s8_official_anchor_rehearsal.py` rc=0 ② `HW/check_s8_arm_geometry_prescreen.py` rc=0 (★落板后配方集合变了, 必须重跑★) ③ `state/compare_arm_official.py` rc=0 (★退铜名单空 + 差分死腿空★) ④ `state/check_pcb_drc.py` C3=0 / C7=0 ⑤ `state/merge.py` rc=0 ⑥ `state/gate_check.py` rc=0** ★ | ★**hw** ★ | ★**全 rc=0** ★ |
| 9 | ★**A8 · 显式登记未布通的腿** ★ | ★**若走方案 C4 (不归零带遗留清单投板) ⇒ ★**Gerber 评审页必须逐条登记 45 条(或归零后的剩余条)未布通的网 + 原因 + 谁认** ★ ⇒ ★**不许默默带过** ★ | ★**hw + 老板** ★ | ★**评审页有清单** ★ |

★**★A1/A2/A3/A4/A5 是【拍板项】, 不是【hw 能自己解决的项】⇒ ★**这一趟开工前它们必须全部有书面结论, 否则这一趟必然要改第二次板** ★**

---

## §5 · 本作业包的边界 (★逐条自证★)

- ★**零写板** ★ · ★**零落表** ★ · ★**零改既有闸判据** ★ · ★**零改既有页面正文** ★ · ★**零改生成器代码** ★ · ★**零改历史臂** ★ · ★**零挂链** ★ · ★**零外发** ★ · ★**不代拍** ★ · ★**不自签** ★ · ★**不写别人的分片** ★
