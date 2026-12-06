# ROUND LOG · main · 2026-12-07 02:4x · ISS-449 · ★臂 p = 晋级臂 + DSI 簇根因 = CONN_LIGHT 的 GND 孔栅栏★

> ★**一句话**: ★**臂 o/p 于 01:59 / 02:01 收工: 臂 o (预算升级) 无效; 臂 p (臂 m 配方 + ring 4) = DRC 10 / unc 35 / 硬清单 27/29 / 甲口径不通 8 个 ⇒ 全轴最好 ⇒ 晋级臂 p; 而逐网邻域取证把 DSI 簇的根因钉到 `CONN_LIGHT` 的 GND 孔栅栏 (净距 0.175~0.275mm) ⇒ 而源码注释里现成的两个正解 (`PCB_GND_SHARE_ROW=1` / `PCB_CONN_GND_ESCAPE=…;CONN_LIGHT:2.0:DOWN`) 从未启用 ⇒ 已起臂 q/r 各单变量对拍** ★

## B1 · 结论摘要（带数字）

### ① ★五臂终值总表（★同一口径：C4 甲口径 dry + clrfix 终板 fresh DRC + 逐净读盘 + 新闸★）★

| 臂 | 唯一变量 | DRC | unc 条 | 无铜净 | 硬清单有铜 | 甲口径「必须布通」 | 甲口径不通 | 差分对闸红项 |
|---|---|---|---|---|---|---|---|---|
| `trip020h` | 基线 | 23 | 44 | 41 | 21 | 20 行 | 19 | 1 (USB 0.1000) |
| `trip020m` | 顺序刀 + 几何刀 | 18 | 36 | **33** | **27** | **27 行** | 9 | 1 |
| `trip020n` | + 再改序 | **12** | 38 | 40 | 25 | 24 行 | 11 | 2 |
| `trip020o` | + 预算升级 | 19 | 36 | **33** | **27** | **27 行** | 9 | 1 |
| ★**`trip020p`** | ★+ `PCB_PAIR_RING_MIN=4`★ | ★**10**★ | ★**35**★ | 34 | ★**27**★ | ★**27 行**★ | ★**8**★ | 1 |
| 官方板 | — | **0** | 45 | 46 | 20 | — | — | **0** |

⇒ ★**晋级 = 臂 p（多轴并列：DRC 最好 / unc 最好 / 硬清单持平最好 / 甲口径不通最少）** ★
⇒ ★**臂 o 的 `PCB_BUDGET_ESCALATE=1` 无效**（`I2C_B_SCL` 仍不通）⇒ ⇒ **预算型那一簇得换别的治法** ★

### ② ★ring 4 的判决：它没能修好 USB 出脚区 ★
- 新闸（`HW/check_diff_pair_copper_gap.py`）三方：**官方板 0 红 · m / o / p 各 1 红，全是 `NET_USB_D_P_TYPEC|NET_USB_D_N_TYPEC` = 0.1000mm**
- ⇒ ★**⇒ ring 4 没改变 USB 两腿的间距 ⇒ ⇒ 根因在【USB 连接器出脚区几何】, 不在环形参数** ★
- 臂 p 的 10 条 DRC 分类：**6 条属 USB 出脚区**（0.1000×3 / 0.1140 / 0.1250 / `D_ESD_USB_D.pad2` 0.1500）· **4 条差分对过孔↔走线边际**（0.1937×3 / 0.1760）
- ⇒ ★**⇒ USB 这簇是【布局问题】⇒ 可以在最终板一次改掉, 不需要再开布线臂** ★

### ③ ★★DSI 簇根因 = `CONN_LIGHT` 的 GND 孔栅栏（★逐网邻域取证·★臂 p 终板·★）★★
- `DSI_D0_CK_N` / `DSI_D0_CK_P` 的**第三只焊盘都在 `CONN_LIGHT`**（`pad5` / `pad6` 相邻 ⇒ 该连接器 **0.5mm pitch**）⇒ **两腿从 0.5mm pitch 出来，边缘净距天然只有 0.25mm**
- ★**那附近的异网铜/孔净距实测**: **0.175 / 0.225 / 0.246 / 0.250 / 0.255 / 0.275mm**（GND 的 track 与 via）⇒ ⇒ **差分对的出脚被 GND 栅栏挤死**
- ⇒ ★**而 `state/gen_pcb_routing.py` 的源码注释里现成写着正解（2026-11-06 01:0x~01:5x 的 v45/v46/v47 三连改）**: ★
  - **v46**：`PCB_CONN_GND_ESCAPE="REF:MIN:DOWN"`（★**必须带方向**：★对称规则会把上排孔赶到更上面 ⇒ 更堵 ⇒ 打地鼠★）⇒ ★源码实测：**对 CONN_LIGHT，差分脚是往上逃（TP 行 / AC 电容行都在上方，SoM P4 挡住垂直通路）⇒ 上方的 GND 孔才是拦路的 ⇒ 孔必须往 y 增大方向躲** ★
  - **v47**：`PCB_GND_SHARE_ROW=1`（★同排相邻 GND 焊盘**合并下拉** ⇒ **8 个孔变 1~2 个 ⇒ 栅栏从根上消失** ⇒ 不是「挪孔」是「少落孔」⇒ 不会打地鼠★）
- ⇒ ★**⇒ 这两个开关在当前臂的 env 里都没设（实读：`PCB_CONN_GND_ESCAPE={'CONN_CAM': 4.0}`，无 CONN_LIGHT；`PCB_GND_SHARE_ROW` 未设⇒默认关）⇒ ⇒ 二十多天来一直默认关着** ★

### ④ 新起两臂（各单变量对拍臂 p）
| 臂 | 唯一额外变量 | 目标 | PID |
|---|---|---|---|
| `trip020q` | ★`PCB_GND_SHARE_ROW=1`★ | ★CONN_LIGHT 的 8 个 GND 孔 → 1~2 个 ⇒ 栅栏消失 ⇒ DSI/CSI 差分对出脚有地方★ | 594520 |
| `trip020r` | ★`PCB_CONN_GND_ESCAPE="CONN_CAM:4.0;CONN_LIGHT:2.0:DOWN"`★ | ★CONN_LIGHT 逃逸走廊 + 方向（源码实测：方向版才对，对称版打地鼠）★ | 594657 |

⇒ ★**两臂都用臂 p 的完整配方作基线（顺序刀 + 几何刀 + ring 4）⇒ 相对臂 p 各只差一个变量** ★ ⇒ ETA ≈ 3.5h（两臂并行）⇒ **~06:00**

### ⑤ 臂 p 仍不通的 8 个（★下一轮要拿下的全部★）
`CSI_D0_D3_N` `CSI_D0_D3_P` `DSI_D0_CK_N` `DSI_D0_CK_P` `DSI_D0_D0_N` `I2C_B_SCL` `LED_B` `LED_G`

## B2 · 验收标准自评
| # | 验收线 | 判定 | 证据 |
|---|---|---|---|
| 1 | 臂 o/p 收工并出终板 + 链 + clrfix 终板 | **通过** | o 3,418,272 B @01:59 · p 3,464,476 B @02:01 + 各自 `.drc.json` |
| 2 | 五臂四轴同口径总表 | **通过** | 上表（DRC json + 逐净读盘 + C4 甲口径 dry ×5） |
| 3 | 晋级判决（多轴并列） | **通过** | 臂 p 在 DRC / unc / 硬清单 / 甲口径四轴均不劣且三轴最优 |
| 4 | ring 4 的判决（USB 间距是否改善） | **通过** | 新闸 m/o/p 三个读数同为 0.1000 ⇒ 未改善 |
| 5 | 臂 p 10 条 DRC 分类 | **通过** | DRC json 逐条 `actual` + items |
| 6 | DSI 簇根因（CONN_LIGHT 栅栏） | **通过** | 逐网邻域取证（净距 0.175~0.275mm）+ 源码注释 v45/v46/v47 |
| 7 | 两臂 env 单变量自证 | **通过** | `/proc/<pid>/environ` 实读（q: `PCB_GND_SHARE_ROW=1`） |
| 8 | 臂 q/r 终值 | **未验** | ★在飞 ⇒ 待出★ |
| 9 | 板三证未动 | **通过** | `611b869e…` / 4,940,213 B / `2026-11-06 07:07:17` |

## B3 · 证据分级
- **[实测]** 五臂四轴读数 · 新闸五方读数 · 臂 p 10 条 DRC 的 `actual` 值 · 逐网邻域净距（0.175~0.275mm）· 源码注释原文 · 两臂 env
- **[推算]** 「CONN_LIGHT 的 GND 孔栅栏 ⇒ DSI 差分对出脚不通」这一因果（★邻域事实是实测的，因果待臂 q/r 终值验证★）
- **[官网]** 无 · **[0数据]** `USB` 出脚区在官方板上的实际铜几何（★官方板 USB 两腿 0.2500mm 已知，但出脚区细节未取·下一轮补★）

## B4 · 接口取值声明
- `iss449_c4_hard_must_set` = 29 网名（未改动）· ★**晋级臂 = `trip020p`**（配方：顺序刀 + 几何刀「10 只 `C_AC_CSI_*` y 58.5→60.1」+ `PCB_PAIR_RING_MIN=4`）★
- 臂 q/r 基线 = 臂 p 配方，各加一个 env（`PCB_GND_SHARE_ROW=1` / `PCB_CONN_GND_ESCAPE` 加 `CONN_LIGHT:2.0:DOWN`）

## B5 · 未决项与卡点
1. ★**臂 q/r 终值**（~06:00）⇒ 攻 DSI/CSI_D3 簇的出脚栅栏
2. ★**USB 出脚区**（臂 p 那 10 条 DRC 的 6 条）⇒ **最终板阶段一次改布局**，不必再开布线臂
3. ★**`I2C_B_SCL`**：臂 o 的预算升级无效 ⇒ 需更大预算（`PCB_ABUDGET_MULT`）或几何治法
4. ★**`LED_B` / `LED_G`**：与 `LED_R_D` 同族，几何取证未做
5. ★**离闸还有多远**：硬清单 27/29（差 2）· unc 35（闸要 0）· DRC 10（官方板 0）⇒ ⇒ **若臂 q/r 拿下 DSI 簇 ⇒ 硬清单 29/29 可期, 但 unc 35 → 0 仍需逐簇收 ⇒ ⇒ 终局大概率要老板在【闸】与【甲口径】之间裁决**（★main 不代拍★）

## B6 · 自证复现命令
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
for t in trip020h trip020m trip020n trip020o trip020p; do
  B=tmp/iss449/iss449f1g_$t/final_clrfix_iss449f1g_$t.kicad_pcb
  echo "--- $t"; python3 state/_apply_20261205_0010_main_c4_rebucket_measured.py --board "$B" --drc "$B.drc.json" --dry 2>&1 | grep -E "必须布通|硬清单里实测不通"
  bash state/pcbnew_py.sh HW/check_diff_pair_copper_gap.py --board "$B" 2>&1 | grep -E "红项"
done
# DSI 簇邻域取证
bash state/pcbnew_py.sh tmp/iss449/probe_net_escape.py --board tmp/iss449/iss449f1g_trip020p/final_clrfix_iss449f1g_trip020p.kicad_pcb --nets "DSI_D0_CK_N,DSI_D0_CK_P"
# 源码里的正解
grep -n "PCB_GND_SHARE_ROW\|CONN_LIGHT" state/gen_pcb_routing.py | head -8
md5sum HW/PCB/demo_mainboard.kicad_pcb
```
★**零写官方板 · 零落真源表 · 零外发 · 未替老板拍板** ★
