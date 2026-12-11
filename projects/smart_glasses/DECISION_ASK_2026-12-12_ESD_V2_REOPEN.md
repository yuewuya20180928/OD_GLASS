# DECISION_ASK · 2026-12-12 · 重开 V-2（USB-C 入口 ESD 方案）⇒ ★**唯一能同时解掉 DRC 7 与落板拦路虎的选项**★

> 拍板人: boss · 提出人: main (项目总工 / moli) · 日期: 2026-12-12 05:4x
> 依据件: `state/.verify/20261212_0430_main/drc7_esd_area_rootcause.md` (main 实测) · `HANDOFF/2026-12-12_hw-lead_esd_area_decision_inputs.md` (hw-lead 交卷, main 已独立复核)
> ★**性质: 重开已拍决策 (2026-12-01 A3 = 1/arch=2/model=TPD2EUSB30DRTR) ⇒ 因为它被本轮实测证伪为【几何上不可实现】** ★

## 一句话结论

★**V-2 的「方案① = 3 脚双通道 `TPD2EUSB30DRTR`(DRT, 1/2 脚中心距 0.35mm)」在本项目自己的规则（0.20mm 线宽 + 0.20mm 间距）下【几何上不可能布出来】⇒ 必须换成【方案② = 2 只单通道 ESD】⇒ ⇒ 这一换, 臂板 DRC 的 7 条 clearance（= 目前 DRC 的全部）结构性消失, 且 Cd 判据/原理图符号/.net 链【全都不用动】。** ★

## 三个选项（数字全部实测或官网）

| | ① 3脚双通道 C1 `TPD2EUSB30DRTR` (DRT) | ② 3脚双通道 C2 `TPD2E2U06DCKR` (DCK) | ③ **2只单通道 `TPD1E05U06DPYR` (X1SON-2)** |
|---|---|---|---|
| 1-2 脚中心距 | **0.35 mm** ✗ | 0.65 mm ✓ | **不适用（无并行对）** ✓ |
| 官方 land 净缝 | 0.200mm（自建 `__DRT_SOT9X3__`·零余量） | 0.250mm（TI EXAMPLE BOARD LAYOUT·有 0.05 余量） | 现成封装·小 |
| 判据「两条 0.2mm 铜 + 0.2mm 间距 ⇒ 中心距 ≥0.400mm」 | **0.35 < 0.400 ⇒ ✗ 不过** | ✓ | ✓ |
| Cd / 线 | 0.7 pF ✓ | 1.5 pF ✗（破「≤1.0 pF/线」） | **0.42 pF ✓（判据不动）** |
| 原理图符号 | 需改（现符号是 2 脚 ⇒ 必改 + 重跑 .net 链） | 需改 + 重跑 .net 链 | **现成 2 脚符号·链不动** |
| ESD 贴接口 ≤3.0mm 余量 | 臂 z 实测 2.0275mm（余量 0.9725） | 换 DCK 后窗口下移到 y≈8.05..8.25 ⇒ **余量 0.00~0.20mm** | **封装最小 ⇒ 余量最好** |
| 器件数 | 1 | 1 | **2** |
| ⇒ 结论 | **★作废（几何不可能）★** | 可行但代价大（破 Cd 判据 + 改符号链 + 挤落位） | **★推荐★** |

## 为什么「方案②」能解掉问题（机理）

★两条 0.2mm 的铜要并行 + 0.2mm 净距 ⇒ 中心距必须 ≥ **0.400mm**; 并行段的中心距被**焊盘脚距**钉死 ⇒ ⇒ **单信号脚的器件根本没有并行对 ⇒ 这条约束整个消失** ⇒ ⇒ 「2 只单通道, 一只跨 D+/地, 一只跨 D−/地」⇒ 既满足 D− 也要 ESD 的原始要求, 又不触犯间距判据 ★

## 代价（全部落在「板那一趟」里, 不额外拆趟）

★**① 三表加行**: 网表/脚表/BOM 各加一只（`D_ESD_USB_D2`）+ 改 note（现表只有 `D_ESD_USB_D` 一只跨 D+ 与地）⇒ ★**改三行、加三行** · ★**② 布局**: 两只都要落在 J_USB_C 的 3.0mm 圈内 ⇒ 实测圈内可用面积 **4.662 mm²（16.5%）** ⇒ 放得下 ⇒ ★**③ 布线**: D+/D− 各自单线进各自器件 ⇒ 无并行对约束 ⇒ 现役布线器能力足够 ⇒ ★**④ 不需要**: 改原理图符号 / 重跑 .net 链 / 放宽 Cd 判据 / 新封装建库 ★

## 不选会怎样（★必须让老板看到这一条★）

★**继续按 C1 走 ⇒ 臂板 DRC 永不为 0 ⇒ G1 那一关（DRC=0）永远打不开 ⇒ 板那一趟永远不许落板 ⇒ 这条线会一直卡在「布线攻关」上（31 臂已证明：布线旋钮解决不了它）** ★

## 证据等级

- [实测] 7 条 clearance 的坐标/类型/净距 (main, DRC json + pcbnew) · rot90 实验 (7→12) · clrfix `--max 14` 仍是 7 条 · 官方板 ESD 实测 (94.950,21.800)/2 焊盘/47.99mm · 臂 z ESD 实测 (140.100,7.275)/3 焊盘/2.0275mm · 圈内可用 4.662 mm² · 算式 0.200+0.200=0.400
- [官网] DRT0003A/4206292-2 (1/2 中心距 0.35, 端子宽 0.15) · DCK0003A/4220745-F (0.65 · land 3X(0.95)×3X(0.4)@(0.65)) · TPD1E05U06DPYR (Cd 0.42 pF · IEC 61000-4-2 lvl4) · TI 官方只说 "as close as possible"（**3.0mm 是项目自己的数, 非 TI 原文**）
- [推算] 「方案② ⇒ DRC 7 → 0」⇒ 未实跑（下一臂验证）
- [0数据] 方案② 的实跑板读数（待下一臂）

## 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
# ① 7 条违规坐标 (全在 ESD 区)
python3 -c "import json;[print(i['description'],'::',[(it['pos']) for it in i['items']]) for i in json.load(open('state/.verify/20261212_0430_main/drc_trip020z_truefinal.json'))['violations']]"
# ② 判据算式 + 三候选脚距 (hw-lead 交卷 §)
grep -nE "0\.400|0\.35 mm|0\.65 mm" HANDOFF/2026-12-12_hw-lead_esd_area_decision_inputs.md | head -6
# ③ 官方表现状 (2 脚单通道) vs 臂板 (3 脚 DRT)
grep -n "D_ESD_USB_D" HW/netlist_v1.csv HW/netlist_v1_pins.csv
bash state/pcbnew_py.sh tmp/iss449/_probe_esd_cmp.py 2>&1 | grep -E "===|pad |pos="
# ④ 板面零写 (任何时候都必须是这三个数)
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
```

## main 的建议

★**重开 V-2 ⇒ 拍【方案② = 2 只单通道 `TPD1E05U06DPYR`】** · ★若坚持 3 脚双通道, 那就只能在 **C2/C3** 里选（放弃 Cd ≤1.0 判据 + 改符号链 + 接受落位余量 ~0.1mm）, 而 **C1 必须废**（几何不可能）★

> ★**附**: hw-lead 另报三个新卡点 (★已登记为 need★): ① C1 的 TI 官方 land 仍是 [0数据]（SLVSAC2G 正文无机械页·0.35/0.15 属转引）⇒ ★**这也是废掉 C1 的一条独立理由**★ ② 原理图符号仍是 2 脚 ⇒ 只改 CSV 会与 .net 脱钩 ⇒ 必须整链重跑 ③ 官方表 L417 写 pad1=`NET_USB_D_P_TYPEC` 而官方板 pad1=`USB_D_P_SRC` ⇒ **表↔板早已不一致（另一半是位号改名未落, 与「板那一趟」同一件）** ★
