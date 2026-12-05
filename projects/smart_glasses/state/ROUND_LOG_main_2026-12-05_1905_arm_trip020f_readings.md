# ROUND LOG · main · 2026-12-05 19:05 · ISS-449 臂 trip020f 读数 + ★7-ref 警告假警报订正★

> 证据 = 本机实读：`logs/iss449/iss449f1g_trip020f/01_arm_route.log`（全文）· `logs/iss449/iss449f1g_trip020f/99_watchdog.log`（全文）· `state/.verify/batch1_dry_1855.log` · 干跑板 grep · 真/投影网表 csv 实读

## B1 结论摘要（带数字）

### 1 · 臂 trip020f（0.20mm）阶段读数 [实测]
| 阶段 | 读数 |
|---|---|
| 精确钉位 | 186 件（含批 1 覆盖后 187）· 精确钉位组 **138** 已落板 |
| 板级过滤 | MAIN_PCB **417/526** 行进板（CHG_BOARD / HINGE 剔除） |
| 真 land 替换 | 12 个封装 |
| GND 下拉过孔 | 92 成功 / 0 失败 |
| 差分对 | **22 对**：双通 **10** · N 未通 **8** · 双边全败 **4** |
| PRIO 优先网 | 23 条：**17 通 / 6 不通** |
| ★电源轨 PWR★ | ★**前 4 条全 `ok=False`**★：`RAIL_DEMO_5V`(失败脚 3) · `SYS_PCB`(w=0.50·失败脚 **14**) · `VDD_3V3_IO`(1) · `VDD_1V8_IO`(1) |
| 看门狗 | 只有第 1 次起跑（16:01:54）· **无死亡/无重启** ⇒ 臂仍在跑（19:02 实测 10823s ≈ 3h00m · 99.9% CPU · 日志块缓冲 ⇒ 阶段快照非终值） |

### 2 · ★★订正：7-ref 警告是【假警报】★★
日志警告「PCB_PART_POS 里 7 个 ref 在板上不存在 / 最终没落板」= `CONN_LIGHT`·`C_VBUS_GND`·`J_SOM_P1~P4`·`J_USB_C`
⇒ **实读推翻**：① 真源表与投影表 **board 列逐字一致**，6/7 个 = `MAIN_PCB`（只有 `C_VBUS_GND`=`CHG_BOARD`）② **18:55 干跑板上 6 个 ref 各出现 1 次**（`C_VBUS_GND` 0 次 = 剔除正确）③ 真生成器里 `add_usb_c`(L1128)/`add_som_connectors`(L1146)/`add_display_fpc`(L1151) **都在排版阶段之后**才加封装 ⇒ **警告的检查点早于对象出现 ⇒ 假红**
⇒ ★**撤回上一轮全部连带结论**：`J_USB_C` 在板上 ⇒ B08 / DRT land / mech-lead 第 5 条 / ★老板拍的 `D=3.00` ⇒ 边开口 X 131.820..148.180★ **全部有效**；4 个 SoM 座在板上 ⇒ B37 / pin-1 丝印 / silk_overlap 8 条有效；臂板**不是**少 7 件
⇒ 唯一真实小不一致：**官方板上有 `C_VBUS_GND`（板列=`CHG_BOARD`）** ⇒ 官方板多画一个充电板的件（不卡板那一趟）

### 3 · ★电源轨失败的归因必须先拆开★
臂日志自述：`[PAIR*] ★MIPI 差分对 20 对已【提前到电源之前】布 (★⇒ 它们先挑走廊 ⇒ ★★代价: 电源要让路★★)`
⇒ **「电源轨 4/4 失败」≠「0.20mm 不可行」** ⇒ 先试便宜实验：电源轨提到差分对之前 / 给电源轨预留走廊

## B2 验收标准自评
| # | 验收线 | 判定 | 证据 |
|---|---|---|---|
| 1 | 臂阶段读数落盘 | 通过 | [实测] B1-1 |
| 2 | 看门狗无静默死亡 | 通过 | [实测] 99_watchdog.log 只有第 1 次起跑 |
| 3 | 7-ref 真相查实 | 通过 | [实测] B1-2（**判为假警报**） |
| 4 | 官方板三证未变 | 通过 | [实测] `611b869e…` / 4940213 / `2026-11-06 07:07:17.362193413` |
| 5 | 真源三表未变 | 通过 | [实测] `6aee500e…` / `9174309d…` / `5b999399…` |
| 6 | 真生成器未变 | 通过 | [实测] `e6e7e0b3…` |
| 7 | sw-lead 补 3 颗 DNP 件脚表 | 未验 | 子会话 `iss449_land_pins_fix` 无完成事件 |
| 8 | 臂终值（PWR 全量+套链+clrfix+闸） | 未验 | 臂仍在跑 |
| 9 | 电源轨顺序实验 | 未做 | 待起新臂 |

## B3 证据分级
[实测] 全部读数与 grep 计数 · [推算] 「少件⇒乐观」的方向判断（**已证伪**）· [0数据] 臂终值 · sw-lead 脚表 · 结构件座体真实高 h 三档 · [官网] 本轮无新增

## B4 接口取值声明
臂线宽 **0.20mm（未放宽）** · 板级过滤 MAIN_PCB 417/526 · 老板已拍 `D=3.00` ⇒ 边开口 X **131.820..148.180**（★**对象在板上·有效**★）· 布线顺序旋钮 = PAIR 提前到 PWR 之前（臂自述代价：电源要让路）

## B5 未决项与卡点
1. ★**0.20mm 不收敛**（电源轨 4/4 失败）⇒ **先做顺序实验再判线宽**；仍失败才回老板的 ①0.15mm+FAB ②C4 分级放行
2. 板面内容未齐：3 颗 DNP 件脚表待补（sw-lead 在飞）+ 第 2 批 land **必须自建+逐颗实测**（套库件两次都坏）⇒ 现在这板不是终板候选
3. 官方板多画 `C_VBUS_GND`（板列 CHG_BOARD）⇒ 定：删 or 改板列
4. 结构件座体真实高 h 三档 `[0数据]` ⇒ 出件前补

## B6 自证复现命令
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
tail -40 logs/iss449/iss449f1g_trip020f/01_arm_route.log; cat logs/iss449/iss449f1g_trip020f/99_watchdog.log
grep -nE "在板上不存在|最终没落板|精确钉位组" state/.verify/batch1_dry_1855.log
for r in CONN_LIGHT C_VBUS_GND J_SOM_P1 J_SOM_P2 J_SOM_P3 J_SOM_P4 J_USB_C; do
  echo "$r 干跑板=$(grep -c "property \"Reference\" \"$r\"" tmp/iss449/iss449f1g_trip020_dry/iss449f1g_trip020_dry.kicad_pcb) 官方板=$(grep -c "property \"Reference\" \"$r\"" HW/PCB/demo_mainboard.kicad_pcb)"; done
grep -n "add_usb_c\|add_som_connectors\|add_display_fpc" state/gen_pcb_netlist_board.py
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv state/gen_pcb_netlist_board.py
```
★零写官方板 · 零落真源表 · 零改闸判据 · 零改 C4 桶值 · 零外发 · 未替老板拍板★
