# HANDOFF · 2026-12-12 · hw-lead · V-2 方案②（arch3 = 2 只单通道 ESD）**沙盒侧预备件**

> ★**状态: ★★待 Q25 拍板 ⇒ 拍板前一件都不许做★★** (★派活/交卷时间: Q25 一落 ⇒ 立即开做★)
> ★**提出人: main (项目总工 / moli) · 目标执行人: hw-lead · 日期: 2026-12-12 07:2x★**
> ★**依据件: `DECISION_ASK_2026-12-12_ESD_V2_REOPEN.md`（含附三订正）· `state/.verify/20261212_0430_main/esd_c1_zero_margin_solution_measured.md` · `HANDOFF/2026-12-12_hw-lead_esd_area_decision_inputs.md`（你上一单交卷，main 已独立复核通过）★**

---

## 0. ★为什么要这单 (★背景, 别重读一堆旧页★)

★**C1（3 脚双通道 `TPD2EUSB30DRTR` / DRT）已被实测判死 —— 但不是「几何无解」, 是「实务不可用」★**
⇒ [实测] 存在 DRC=0 的落点组合（拆 4 条落点桩 + 2 个落点各外挪 0.05~0.07mm）⇒ 但它要**手工改铜**、落点精度 25µm 量级、最紧净距裕度 18.7µm、且 DRT land 自身 pad1↔pad2 = 0.2000mm **零裕度** ⇒ ⇒ **不可投板**
⇒ ★**所以 V-2 改拍【方案② = 2 只单通道 `TPD1E05U06DPYR`（X1SON-2）】⇒ 本单 = 把「方案② 在沙盒侧做通」, 好让「板那一趟」一次写完★**

---

## 1. ★★本单的边界 (★最重要的一条★★)

★**本单只做【沙盒/生成器侧】, 不许碰任何真源交付件★** ⇒ 因为 **V-2 不许单独先落**（网表↔板不许留中间态）

| 分类 | 文件 | 本单可否动 |
|---|---|---|
| ★**沙盒三表** | `tmp/iss449/boardtrip/netlist_batch/netlist_v1.csv` · `netlist_v1_pins.csv` · `BOM_v1.csv` | ★**可写**★ |
| ★**生成器** | `tmp/iss449/boardtrip/gen_pcb_netlist_board_batch.py` | ★**可写**（★臂 ad/ae 的副本已在 04:15 生成 ⇒ 改真源不影响在跑的两臂★） |
| ★**落位表** | `tmp/iss449/boardtrip/boardtrip_batch1.py` | ★**可写**（新增一条落位, 不许动别的件的位置）★ |
| ★**官方三表** | `HW/netlist_v1.csv` · `HW/netlist_v1_pins.csv` · `HW/BOM_v1.csv` | ★**不许动**（★那是「板那一趟」的事★）★ |
| ★**原理图** | `HW/PCB/demo_mainboard_p1.kicad_sch` · `HW/PCB/production/doc/sch_src/demo_mainboard_p1.kicad_sch` · `state/gen_kicad_sch.py` | ★**不许动**（★原理图由表生成 ⇒ 也在「板那一趟」★）★ |
| ★**板** | `HW/PCB/demo_mainboard.kicad_pcb` | ★**绝对不许写**（★板只改一次铁律★）★ |
| ★**路由器** | `state/gen_pcb_routing.py` | ★**不许动**（★臂在跑·L-93★）★ |
| ★**台账/状态** | `state/*.yaml` · `STATE.yaml` · 任何 issue_log | ★**不许动**（★那是 main 的活★）★ |

★**验收时会机器核这一条: 官方三表 + 原理图 + 板的 md5 与基线逐字一致 ⇒ 你越界了就红★**

---

## 2. 目标产物 (★四块, 逐块给判据★)

### ① 自建 X1SON-2 land（★唯一真正的新东西★）
- ★**必须从 TI 官方 PDF 实读尺寸, 不许抄我口述的假设★**: `tmp/iss317_tmp/web/TPD1E05U06_ti_official.pdf`（2,801,483 B）⇒ ★**取 X1SON-2 的机械图: 本体尺寸 + 焊盘编号/形状 + 建议 land** ⇒ ★**把你实读的每个数字写进交卷页（附页码/图号）** ★
- ★**不许直接用 KiCad 官方库的 `Package_SON` 里的 X1SON-2**: ★**本项目所有封装都是生成器自建 land**（★现役 DRT 就是自建 `_make_drt_sot9x3`★）⇒ ⇒ ★**照 `gen_pcb_netlist_board_batch.py` L601 `_make_drt_sot9x3` 的写法新增 `_make_x1son2`（★同风格: 同函数、同一注册点★）★**
- ★**注册点 (★两个都要改, 漏一个 = 板上是占位封装★)**: ① 封装映射表（★`gen_pcb_netlist_board_batch.py` L543 现有一行 `"D_ESD_USB_D": ("Package_TO_SOT_SMD", "__DRT_SOT9X3__")` ⇒ 改成 X1SON-2 并**新增 `D_ESD_USB_D2` 一行**★）② 落板分发处（★L1483 `elif _fpname == "__DRT_SOT9X3__":` 那一支 ⇒ 加 `__X1SON2__` 那一支★）
- ★**焊盘命名/编号**: 2 个焊盘 = pad1(I/O) + pad2(GND); ★**焊盘 1 必须能接 D+ 或 D−, 2 接 GND** ⇒ ★**两只件的焊盘 1 都要能单独接不同网** ⇒ ★**两只件不许共用同一网名** ★

### ② 沙盒三表改行/加行（★batch 三张★）
- ★**`D_ESD_USB_D` 从 3 脚回退成 2 脚** ⇒ ★**直接照抄官方表的 2 脚形态**（★官方表现状本来就是 2 脚 X1SON-2★）: `HW/netlist_v1.csv` L417-418 · `HW/netlist_v1_pins.csv` L172-173 · `HW/BOM_v1.csv` L62 ⇒ ★**batch 三表改成同形态（pin1=D+ / pin2=GND）★**
- ★**新增 `D_ESD_USB_D2`**（★第二只, 护 D−★）: 网表 2 行（pin1=NET_USB_D_N_TYPEC / pin2=GND）· 脚表 2 行 · BOM 1 行 ⇒ ★**型号 `TPD1E05U06DPYR` · 封装 = 同一个 X1SON-2 land ★**
- ★**Cd 判据不动**: 0.42 pF/线 ⇒ 仍满足「≤1.0 pF/线」⇒ **不许写「Cd 需放宽」这种话**

### ③ 落位（★我已实测放得下, 你照抄坐标, 但要自己复核★）
- ★**`D_ESD_USB_D` → (139.20, 7.00)** · ★**`D_ESD_USB_D2` → (140.20, 7.00)**（★间距 1.00mm, 中心距 ≥0.95mm 不重叠★）
- ★**依据**: main 在臂 z 真终板上做网格扫描（步长 0.05mm, 判据 = 不压 J_USB_C courtyard + 距外来铜 ≥0.2mm + 距 D+/D− 焊盘 ≤3.0mm）⇒ 单只可行格点 1835 个 ⇒ ★**这两点距 D+/D− 均 1.751mm ⇒ 距 ≤3.0mm 规则还剩 1.249mm 余量** ★
- ★**落位写进 `boardtrip_batch1.py`**: 现有 B08 那条（`B08_D_ESD_USB_D_POS = (140.00, 7.65)`）★**改成上表两条坐标**（★位置表里 D_ESD_USB_D 的旧值是 94.950,21.800 那个 48mm 外的占位, 一并作废★）· ★**不许动别的件的落位★**

### ④ 符号（★本单【不许动】原理图, 只报事实★）
- ★**已核实**: `D_ESD_USB_D` 用的是 KiCad 官方库符号 `Power_Protection.kicad_symdir/TPD1E05U06DPY.kicad_sym`（★2 脚 X1SON-2·`state/gen_kicad_sch.py` L874★）⇒ ★**加第二只 = 加第二个同符号实例 ⇒ 符号文件本身不用改** ⇒ ★**但原理图由表生成 ⇒ 实例的落笔属「板那一趟」** ⇒ ★**你本单只要在交卷页写清「第二只 = 同符号第二个实例, 生成器侧要加哪一条」即可★**

---

## 3. ★验收标准（★必须机械可判, 别写「做好了」★）

| # | 判据 | 怎么判 |
|---|---|---|
| A1 | 生成器里有 X1SON-2 land 函数 + 映射表里 **两只件** 都指向它 | grep `__X1SON2__` ⇒ **恰好 2 条映射**（D_ESD_USB_D / D_ESD_USB_D2） |
| A2 | land 尺寸 = TI 官方 PDF 实读 | 交卷页给 PDF 页码 + 每个数字; ★**我方无法核对 ⇒ 你必须给得出处** ★ |
| A3 | batch 三表自洽 | ★**自写一个只读校验脚本**: D_ESD_USB_D 恰好 2 脚 / D_ESD_USB_D2 恰好 2 脚 / 脚表共 4 行 / BOM 共 2 行 / ★**D_ESD_USB_D2 的 pad1 网名 ≠ D_ESD_USB_D 的 pad1 网名** ★ |
| A4 | 落位 | 脚本从生成器产出的板里读两只件的坐标 ⇒ **在 (139.20,7.00)±0.05 与 (140.20,7.00)±0.05** |
| A5 | 几何判据 | ★**距 D+/D− 焊盘 ≤3.0mm**（实测应 ~1.751mm）· ★**courtyard 不压 J_USB_C**（实测余量 1.249mm） ★ |
| A6 | ★**越界检查** | ★**官方三表 + 原理图 + 板的 md5 与基线逐字一致**（基线见 §4） ★ |
| A7 | ★**不许跑布线** | ★**本单【不许】起臂**（★arm af 由 main 起, 因为臂脚本/配方/判词归 main★）⇒ 你只交「生成器 + 表 + 落位」三件, ★**并交一个能自证 A1~A5 的只读校验脚本** ★ |

★**交卷页按 B1~B6 写**: B1 结论摘要(带数字) · B2 逐条自评(A1~A7 各 判 通过/不通过/未验) · B3 证据分级([官网]/[官网brief]/[媒体]/[推算]/[0数据]) · B4 接口取值声明 · B5 未决项与卡点 · B6 自证复现命令 ★

---

## 4. 基线 (★越界检查要用★)

```
611b869e13518c3c023fb178f91a0075  HW/PCB/demo_mainboard.kicad_pcb   (4,940,213 B · 2026-11-06 07:07:17)
6aee500e60ba0732f83a9cf557ba90ab  HW/netlist_v1.csv
9174309df1ec9411ac8e8d9e80ee386a  HW/netlist_v1_pins.csv
5b9993992405904a60ac96a020b375d8  HW/BOM_v1.csv
cc758508ea9dcd6be79a8645aeae770f  state/gen_pcb_routing.py            (★不许动★)
```

---

## 5. ★自证复现命令 (★写进交卷页 B6★)

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
# ① 越界检查 (★这 6 个数必须与 §4 逐字一致★)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv state/gen_pcb_routing.py
# ② 两只件都映射到 X1SON-2
grep -n "D_ESD_USB_D\|__X1SON2__" tmp/iss449/boardtrip/gen_pcb_netlist_board_batch.py
# ③ batch 三表
grep -n "D_ESD_USB_D" tmp/iss449/boardtrip/netlist_batch/netlist_v1.csv tmp/iss449/boardtrip/netlist_batch/netlist_v1_pins.csv tmp/iss449/boardtrip/netlist_batch/BOM_v1.csv
# ④ 落位
grep -n "D_ESD_USB_D" tmp/iss449/boardtrip/boardtrip_batch1.py
# ⑤ 你的自证脚本 (★自己写一个只读的★)
python3 <你的校验脚本> ; echo "rc=$?"
```

---

## 6. ★一句话交卷标准

★**「两只 X1SON-2 落进生成器 + 沙盒三表改好 + 落位钉到 (139.20,7.00)/(140.20,7.00) + 官方侧零改动 + 附一个能自判 A1~A5 的脚本」= 这单就成立; 少一条 = 不成立。** ★
★**边界重申: ★本单不碰板 · 不碰官方三表 · 不碰原理图 · 不起臂 · 不写台账★ ★**
