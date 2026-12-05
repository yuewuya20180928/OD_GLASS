# ROUND LOG · main · 2026-12-06 01:10 · ★老板拍板「甲」执行完毕★（C4 硬清单 + 布线旋钮 + 执法）

> ★**决策来源**: 老板 2026-12-06 00:54 原话「按照建议的甲执行」⇒ 口径 = 把**上电链 + 差分对 N 侧 + 其它实测未连网** 共 **29 网名** 纳入 C4「必须布通」**硬清单**
> ★**依据**: 干净臂 `trip020g` clrfix 终板实测未连网 **29 网名** ⇒ 其中 `CARRIER_BOARD_EN`(底板上电许可) / `BOOT_N` / `PG_AND` 断着 ⇒ **板不通电** ⇒ 「C4 分级放行 + 遗留清单登记」对本板**不成立**

## B1 结论摘要（带数字）

### 1 · 硬清单落盘
`logs/iss428/c4_hard_must_networks.json` · **29 网名** · 含 `decision=甲` / `decision_verbatim` / `basis` / `source_readings`
29 网名 = `BOOT_N CAM_RESET_N CARRIER_BOARD_EN CSI_D0_CK_N CSI_D0_D0_N CSI_D0_D0_N_SRC CSI_D0_D0_P CSI_D0_D1_N CSI_D0_D1_N_SRC CSI_D0_D1_P CSI_D0_D3_N CSI_D0_D3_P CSI_MCLK_SRC DSI_D0_CK_N DSI_D0_CK_P DSI_D0_D0_N DSI_D0_D0_N_SRC DSI_D0_D1_N I2C_A_SCL I2C_B_SCL ID_DETECT_0 KEY_VOL_M KEY_VOL_P LED_B LED_G LIGHT_3V3 PG_AND SPI_MISO_BOOT USB_CC1`

### 2 · C4 分桶脚本改口径（★闸判据改动·main 地界·有依据·有反向用例★）
`state/_apply_20261205_0010_main_c4_rebucket_measured.py`：
- ① 新增 `disposition_for(net, routed, hard)` **单点判定**（落桶表 / 盖章层 / 补行 三处共用）
- ② **硬清单里的网名【不许因实测不通而降级为遗留】** ⇒ 落桶时若硬清单有未连网 ⇒ 末尾 `assert not missed` ⇒ **ABORT 不落**
- ③ **硬清单不许进遗留清单**（`legacy_set()`）⇒ ⇒ `stage_gate` 的「必须布通栏里有未连网 ⇒ 判红」这条 ⇒ **自动生效**
- ④ dry 路径也报**红名单**（`★★★硬清单里实测不通 …`)
- ⑤ 新增 `--selftest`：**4 正向 + 4 反向**，末行 `★ALL TESTS PASS`（rc=0）
  ★反向 4 = 「降级逻辑若被改回去 ⇒ 本自测必须失败」⇒ **证明自测有牙齿**

**甲口径 dry-run 实测（干净臂 clrfix 终板）**：
```
★硬清单 (老板 2026-12-06 拍板甲): 29 网名 ⇒ 不许因实测不通降级为遗留
  必须布通 (实测通): 25 行
  45 行内实测不通 → 遗留: 20 行
  45 行之外实测未连网 → 补行登记: 11 个
  新遗留网名数: 0 (原 23)          ← ★硬清单把遗留清单清空★
  ★★★硬清单里实测不通 (★甲口径 ⇒ 落桶 ABORT / stage_gate 判红★): 29 个
```
⇒ ★**C4 落桶现在被正确地「锁住」**：那 29 个网名不布通 ⇒ 桶落不下去 ⇒ G1 关不掉 ⇒ 逼布线器布通 = 甲的执法 ✔

### 3 · 布线旋钮（臂 `trip020h` 01:0x 起跑）
| 旋钮 | 值 | 理由 |
|---|---|---|
| `PCB_PAIR_BEFORE_PWR` | **0**（原 1） | ★臂日志自述「MIPI 差分对 20 对已提前到电源之前布 ⇒ 代价: 电源要让路」⇒ 这就是那条代价的根★ ⇒ **实测日志里「MIPI 提前」行数 = 0** ✔ |
| `PCB_PRIORITY_NETS` | **29 网名前置** + 原名单 | ★路由器自述「调优先网名单只调谁先走, 管不到这条走廊上挤着几个网」⇒ 所以优先名单**只当辅助**, 真正的杠杆是上面那个旋钮★ |
| `PCB_W_MIN` | 0.20（未放宽） | 项目规则 + FAB 口径 |
| 布局基线 | 官方板 186 件坐标 | 机械真源 |
| 网表 | 补完 3 颗 DNP 件脚表的新网表（848 焊盘） | 甲口径前置 |

### 4 · 决策落盘
`DECISIONS.md`（追加老板拍板行）· `state/fragments/pm.yaml`（`interface_claims[iss449_c4_hard_must_set]` + `answers[iss449_c4_caliber_jia_execute]`）· merge rc=0 **冲突 0**

## B2 验收标准自评
| # | 验收线 | 判定 | 证据 |
|---|---|---|---|
| 1 | 硬清单落盘（29 网名 + 决策来源 + 依据） | **通过** | `logs/iss428/c4_hard_must_networks.json` |
| 2 | 落桶不许降级硬清单 | **通过** | 脚本 `disposition_for()` + dry 读数「新遗留 0」 |
| 3 | 硬清单不进遗留清单 | **通过** | `legacy_set()` + dry 读数 |
| 4 | 硬清单不通 ⇒ 落桶 ABORT / 闸判红 | **通过** | 脚本末尾 `assert not missed` + `stage_gate` 读盖章层 |
| 5 | 自测有牙齿（4 正向 + 4 反向） | **通过** | `--selftest` rc=0 末行 `★ALL TESTS PASS` |
| 6 | 闸链未破 | **通过** | merge rc=0 冲突 0 · gate_check **Q1 18/18 · Q7 10/10** |
| 7 | G1 仍开（未误关） | **通过** | `stage_gate`：**当前关 · 缺 1 项**（PCB 布线未达标·unconnected=45） |
| 8 | 臂 trip020h 起跑 + MIPI 不再提前 | **通过** | 日志「MIPI 提前」行数 = 0 |
| 9 | 29 网名在臂上布通 | **未验** | ★臂在跑 (01:0x 起) ⇒ 终值待出★ |
| 10 | 3 类 land 自建（X2SON×7 / VSON-8+EP×2 / WSON-6×1） | **未验** | ★等 DQN land 第二来源★ |

## B3 证据分级
[实测] 臂读数 / 干跑 / clrfix / DRC / 闸读数 · [老板拍板] 甲口径（原话已录）· [官网] TPS7A20 X2SON 脚号 OUT=1/GND=2/EN=3/IN=4/EP=5 · [推算] DQN land 的 pad↔EP 0.092mm（与图上 0.22 对不上 ⇒ 不采信）· [0数据] 立柱外径 D / 座体高 h / DQN land 第二来源

## B4 接口取值声明
`iss449_c4_hard_must_set` = 硬清单 29 网名（见 JSON）· `PCB_PAIR_BEFORE_PWR=0`（臂 trip020h 起）· `PCB_PRIORITY_NETS` 前置 29 网名 · `PCB_W_MIN=0.20`

## B5 未决项与卡点
1. ★**29 网名在臂上是否全通** ⇒ 终值待出 ⇒ 若仍不通 ⇒ 须挪件（结构侧再复核一轮）
2. ★**3 类 land 自建**（DQN land 需第二来源 ⇒ 可能要老板拍 A/B/C）
3. 14 条剩余 clearance 边缘项（clrfix 后 25→14；收窄会跌破最小宽度 0.202）
4. `C_VBUS_GND` 官方板多画（网表板列=CHG_BOARD）⇒ 待定删/改板列
5. 结构件座体真实高 h 三档 `[0数据]` ⇒ 出件前必须补（不卡投板）

## B6 自证复现命令
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
python3 state/_apply_20261205_0010_main_c4_rebucket_measured.py --selftest
python3 state/_apply_20261205_0010_main_c4_rebucket_measured.py \
  --board tmp/iss449/iss449f1g_trip020g/clrfix/clrfix_final.kicad_pcb \
  --drc   tmp/iss449/iss449f1g_trip020g/clrfix/clrfix_final.kicad_pcb.drc.json --dry
cat logs/iss428/c4_hard_must_networks.json | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['decision'],d['hard_must_count'])"
grep -c "MIPI 差分对" logs/iss449/iss449f1g_trip020h/01_arm_route.log     # 期望 0
python3 state/gate_check.py | grep -E "Q1|Q7"
python3 state/stage_gate.py | grep -E "G1|还差"
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
```
★零写官方板 · 零落真源表 · 零外发 · 未替老板拍板（除老板已拍甲）★
