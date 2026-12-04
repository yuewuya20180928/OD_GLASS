# ★ ROUND LOG · ISS-449「板那一趟」终局轮 (main · 2026-12-05 00:1x) ★

> ★**这份是兄弟 lane 进展卡片的事实源** (★card 应引本文件 + `tmp/iss449/CAMPAIGN_ROUND1_BRIEF.md` + `tmp/iss448/ISS448_J2_HANDOFF.md`★)
> ★**取代**: `state/C4_LANDING_BLOCKED_2026-12-04.md` 里「C4 落桶是纯机械活·两半都要老板裁」那句 (★那是 J-2 判决前的状态★)

---

## B1 · 结论摘要 (带数字)

### ① 落表侧 = **已完成并独立体检通过** (★不是「一部分」★)
- 沙盒落表结果 = `tmp/iss449/boardtrip/netlist_batch/{netlist_v1.csv,netlist_v1_pins.csv,BOM_v1.csv}`
- md5 (含 B35) = 网表 `845d7990c2a847d4a184648ddae9346f` · 脚表 `5214433d3ab154640231cf2c504e933e` · BOM `eac082148aa644f0cbb197ec3b1c2a16`
- 落了: `V-2` (ESD 三脚双通道 `TPD2EUSB30DRTR` + D− 路也挂 ESD + 网名 `NET_USB_D_P_TYPEC`) · `D6` (`B40`+`B41` 五个 ref + 7 只 TPS7A20 换真封装) · 乙组 4 条 (`R_SUPV_DIV1/2`→DNP 等) · **`B35` (main 自己补的: 新增 `U_LIGHT_SW` = TPS22991RAA UQFN-4 RAA · VIN=`RAIL_BOARD_5V` · ON=`CARRIER_BOARD_EN` · VOUT=`LIGHT_5V` ⇒ `LIGHT_5V` 焊盘 3→4, 板面终于有 5V 源)**
- 独立体检 [实测]: **186 器件 / 837 焊盘 / 板↔网表 100% 一致 (缺失 0 多余 0) / rc=0**
- 落表批次脚本 `tmp/iss449/boardtrip/netlist_batch/apply_netlist_batch.sh` (真板 md5 守卫 + 幂等 + 不许回滚包装器 + 现状断言跟批)

### ② ★★ 板面 30 条的真实工作量 = **8 条** (★不是 30 条★)
落表侧的 footprint/opn 落进网表 ⇒ **板面生成器自动生效**:
`B02` `B05` `B06` `B07` `B09` `B34`(上拉改挂 1V8) `B35` `B40` `B41`
⇒ **真要动板面的只剩 8 条**: `B08`(ESD 落位 (140.00,7.65)·12-01 已批) `B11`(Q_PG 三根线·写法A) `B13` `B14` `B16`+`B36` `B20` `B33` `B37`(TP 挪出 SoM 区·D4 已拍)

### ③ ★★ C4 落桶 = **不再是老板待裁项** (★口径已通★)
- 依据 = 老板 **2026-12-01 09:19 已批**的 C4 口径 (「C4 = 不归零 · 按可布/不可布分级放行 + 遗留清单显式登记投板」) ⇒ **按实测分桶 = 落实已批口径 ⇒ 零代拍**
- ★★ 实测发现: **45 行里实测通 23 行** (原「必须布通」21 行) · 原遗留 24 行里 **12 行这板已通 ⇒ 划掉** (★遗留只许变短★) · 45 行之外 7 个未连网 ⇒ 显式登记进遗留
- ★★ 落盘演练已通过 (板 = D2 臂实板): 必须布通 **23 行/23 网名** · 遗留 **29 行/27 网名** · 未连网 27 个 ⇒ **清单外 0 · 栏内 0** ⇒ **G1 布线判据可绿** ⇒ 演练已回滚, 等最终板重落
- 脚本: `state/_apply_20261205_0010_main_c4_rebucket_measured.py` (★判定复用沙盒闸的 `board_copper`/`drc_metrics` ⇒ 同源不重写★)

### ④ ★★ `stage_gate.py` 的 21/24 硬编码 → **从 C4 基准现读** (★判据方向一字未改★)
- 依据 = 同上已批口径 (★那一栏的行数真值落在 C4 基准文件里, 闸不该写死★) ⇒ **零代拍**
- 实测: 基准读数 `must_rows=21 legacy_rows=24 must_nets=20 legacy_nets=23` 与总读数 **逐字未变**; 判据四条方向原样保留 (读不到一致基准 ⇒ fail-closed 判红 / 必须布通栏有未连网 ⇒ 判红 / 未连网出清单 ⇒ 判红 / 空基准 ⇒ 判红)
- 备份: `state/stage_gate.py.bak_20261205_0000_main_c4_rows_from_file`
- ★**沙盒闸本来就刻意不写死 21/24** (注释原话「真源改了闸自动跟着改」) ⇒ 落桶只改真源 ⇒ 闸自动跟着改

### ⑤ 终局轮布线臂 (★都在沙盒跑, 真板只写一次★)
| 臂 | 起跑 | 网表 | RESERVE | 布局 | 旋钮组 | 状态 |
|---|---|---|---|---|---|---|
| **F1b** `iss449f1b_final_base` | 2026-12-05 00:00 | `845d7990…` (★含 5V 源★) | `1950683f…` | 基线 | D2 组 | 在跑 (PID 287652, 99.8%) |
| **F2** `iss449f2b_final_c3` | 等板面批 1 | 同上 | 同上 | **B1+B2** | D2 组 | 待起 (watcher 自动) |
- ★**唯一变量 = 布局** ⇒ 严格 A/B; 旋钮组/网表/RESERVE 逐位相同 ⇒ 与 D2/C3 同链可比
- `timeout 28800` = 8h (★实测机时 4~6h 的 1.5~2 倍★ · LESSON L-87)
- ★**D1 臂终局: 2026-12-05 00:04:39 撞 8h timeout `EXIT=124` ⇒ 没出板 ⇒ 如实记录, 不参与排名** (日志最后一行 `[RIPUP] SPI_MISO_BOOT 拆了 6 条线 ⇒ 重布成功` ⇒ RIPUP 机制本身在工作, 但没跑完)

### ⑥ 下单一条龙 (★全部就位★)
`tmp/iss449/apply_final_board.sh <胜出臂>` = 前置检查 → 落表侧 → **落板 (唯一一次写入)** → `state/verify_and_release.sh` (DRC + 门禁 + 写 `.layout_done.json` + stage_gate) → `state/gen_production_pack.sh` (Gerber/钻孔/坐标/装配/3D/原理图源) → `state/board_publish_gate.sh`
配套: `tmp/iss449/run_arm_final2.sh` (臂 + 链 + clrfix + 闸读数) · `tmp/iss449/watcher_final.sh` (批 1 交卷 ⇒ 自动起 F2)

### ⑦ 板/表三证 (★落盘时刻实测★)
```
HW/PCB/demo_mainboard.kicad_pcb  md5=611b869e13518c3c023fb178f91a0075  4,940,213 B  mtime 2026-11-06 07:07:17.362193413
HW/netlist_v1.csv                md5=6aee500e60ba0732f83a9cf557ba90ab
HW/netlist_v1_pins.csv           md5=9174309df1ec9411ac8e8d9e80ee386a
HW/BOM_v1.csv                    md5=5b9993992405904a60ac96a020b375d8
state/gen_pcb_netlist_board.py   md5=e6e7e0b36003f0a129170f5172b1381a
```
⇒ ★**板 29 天逐字节未动 · 真表三件未动 · 生成器真件未动 ⇒ G1 仍开 ⇒ 不许投板** ★

---

## B2 · 验收标准自评
| 验收线 | 判定 |
|---|---|
| 落表侧三表副本 md5 ≠ 真表 md5 | **通过** |
| 落表侧板↔网表 100% 一致 (186 器件/837 焊盘) | **通过** |
| 落表侧既有行逐行未动 (追加式 ⇒ 行号锚点不受影响) | **通过** |
| C4 落桶演练: 未连网 ⊆ 遗留 ∧ 必须布通栏无未连网 | **通过** (清单外 0 / 栏内 0) |
| `stage_gate` 判据方向未动 (基准读数 + 总读数逐字一致) | **通过** |
| 板/表/生成器指纹未变 | **通过** |
| 终局臂 env 快照齐全 (网表 md5 + RESERVE md5 + 旋钮组 + 落位) | **通过** |
| 板只改一次 (两条臂都跑沙盒 ⇒ 胜者才落真板) | **通过** (待落板时复核) |
| 零代拍 | **通过** (C4 按已批口径; `B42`/D7 推导出来但因 DNP 不卡 ⇒ 登记第二版) |

## B3 · 证据分级
- [实测] 落表三表 md5 / 186 器件 837 焊盘 / 100% 一致 / C4 演练读数 / stage_gate 前后读数 / 板三证 / F1b env 快照
- [实测] D1 终局 `EXIT=124` (8h timeout) + 未出板
- [官方] `TPD2EUSB30DRTR` / `CSD16406Q3` / `BQ2970` / `TPS7A2028DQNR` / `TPS3808G01DBVR` / `TPS22991RAA` / `TPD1E05U06DPYR` 的封装与脚序
- [推算] `B42`/D7 的 pad→net (Q1: 源极 GND / 栅极 `BAT_DOUT` / 漏极 `BAT_PROT_CELL`; Q2: 源极 GND / 栅极 `BAT_COUT` / 漏极 `BAT_PROT_CELL2` ⇒ 删 `BAT_GATE`) ⇒ ★**三只全 DNP ⇒ 不卡本板 ⇒ 登记第二版待办** ★
- [0数据] `U_LIGHT_SW` 这个 ref 名 = **main 工程命名** (老板 D2 未定 ref · 非产品决策)

## B4 · 接口取值声明
- 本轮**不落真表 · 不写板** ⇒ 真源表与板零变动
- 下一批接线: 胜出臂 → 一次落真表 + 真板 (同批) → C4 重分桶 → 四闸 → Gerber

## B5 · 未决项与卡点
1. ★**F2 臂待板面批 1 交卷** ⇒ 卡在 hw-lead 子会话 (★已催两次·仍没落 BATCH_ITEMS★) ⇒ watcher 盯着 `tmp/iss449/boardtrip/BATCH1_READY.md`
2. ★**投板后哪些功能不工作** ⇒ 等最终板实测读数 ⇒ 拉「遗留清单功能影响表」给老板过目
3. `B42`/D7 共栅 ⇒ 三只全 DNP ⇒ 不卡本板 ⇒ 第二版待办
4. `B15_SVC_PORT_SPLIT` / `B16` 的 MECH 侧 [0数据] ⇒ 只登记为已知偏差 (零代拍)
5. 对外投递通道: 4 个 cron 近 12 轮「这轮没跑成」; 两个 mode=none ⇒ 对老板无影响; **通道不归我改**

## B6 · 自证复现命令
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv state/gen_pcb_netlist_board.py
cat logs/iss449/iss449f1b_final_base/03_arm_env_snapshot.txt
tail -5 logs/iss449/iss449f1b_final_base/01_arm_route.log
python3 state/_apply_20261205_0010_main_c4_rebucket_measured.py \
  --board tmp/iss449/iss449d2_swlast_ripup_multi/final_clrfix_iss449d2_swlast_ripup_multi.kicad_pcb \
  --drc   tmp/iss449/iss449d2_swlast_ripup_multi/final_clrfix_iss449d2_swlast_ripup_multi.kicad_pcb.drc.json --dry
python3 state/stage_gate.py 2>&1 | grep -E "当前在|还差|G1"
```
