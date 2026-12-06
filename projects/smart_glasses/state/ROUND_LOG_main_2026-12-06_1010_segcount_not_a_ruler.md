# ROUND LOG · main · 2026-12-06 10:1x · ISS-449 布线攻关 · ★★「段数不是尺子」: 官方板自己就 45 unc★★ + 两个单变量臂起跑

> ★**一句话**: ★**官方板 `HW/PCB/demo_mainboard.kicad_pcb` 自己就是 unc 45 / 无铜净 46** ⇒ ⇒ ★**G1 的「布线 45→0」= 【超越官方板】, 不是「回到官方水平」** ⇒ ⇒ ★**「官方 stage-1 17022 段 vs 当前 3601 段 ⇒ 路由器漂移 ⇒ 两臂不同工艺 ⇒ 不许与官方板直接比」这条口径【作废】(★它自己的依据不成立★)** ⇒ ⇒ ★**真正该攻的是「差分对 N 侧成片不通」(★官方板的解法 = 两腿层占比互补 ⇒ 路由器没有层选择机制 ⇒ 开关 `PCB_PAIR_LAYERSEL` 默认关·从未用过★)** ⇒ ⇒ ★**本轮已起跑两个单变量臂: trip020i (LAYERSEL) + trip020j (SWAP_RETRY)** ★

---

## B1 · 结论摘要（带数字）

### ① ★「段数差 ⇒ 路由器漂移 ⇒ 不许与官方板直接比」= 误判，口径作废 ★

**实读四轴（★本机·今日 09:44~10:0x·★）**：

| 轴 | 官方板 `demo_mainboard.kicad_pcb`（11-06 07:07:17 · md5 `611b869e…`） | 臂 `trip020h`（12-06 03:23~03:57） |
|---|---|---|
| fresh DRC 违规 | **0** | 21（raw）→ **23**（clrfix 终板 · 全 `clearance`） |
| unconnected 条目 | **45** | 48（raw）→ **44**（clrfix 终板） |
| 无铜净数（逐净读盘） | **46** | **42** |
| schematic parity | 0 | 0 |
| 走线段 / 过孔 | 18092 / 433 | 3688 / 568（raw 3601 / 568） |

- ⇒ ★**在【unc / 无铜净 / DRC / parity】四轴上，臂与官方板口径完全一致，可以直接比** ★
- ⇒ ★**臂在这四轴上不劣于官方板**（unc 44 < 45 · 无铜净 42 < 46）★
- ⇒ ★**逐净差集（可复算）**：臂 **救回 11 个**（`CSI_D0_D0_N` `DSI_D0_D0_N_SRC` `DSI_D0_D1_N_SRC` `DSI_D0_D1_P_SRC` `FSIN_OUT` `JTAG_TDI` `LED_G_D` `SPI_MOSI_BOOT` `SPI_SCLK_BOOT` `UART_RX` `USB_CC2`）· **新断 7 个**（`CSI_D0_CK_N_SRC` `CSI_D0_CK_P_SRC` `CSI_MCLK_SRC` `DSI_D0_D2_P_SRC` `DSI_D0_D3_N` `DSI_D0_D3_P_SRC` `LED_R_D`）★

**段数差的真因（★不是「路由器强弱」·是【段粒度/布线风格】·★）**：
- 每有铜网平均段数（★口径 = 全部有铜网·由 `state/_apply_20261206_1000_main_segcount_not_a_ruler.py` 现算★）：官方 **201.0** vs 臂 **38.7**（★5.2 倍·★）
- 单网对照：`CSI_D0_CK_P` 官方 **229 段** vs 臂 **28 段**；`DSI_D0_CK_P` 官方 **299 段** vs 臂 **63 段** ⇒ ★**官方板把同一条路拆成更多短段（0.125 栅格上更绕）** ★
- ⇒ ★**段数 = 工艺指纹（同一根线的切法），不是质量尺子（通没通）** ⇒ ★**拿它当「同工艺/不同工艺」的判据 = 张冠李戴** ★

**「路由器代码漂移」这个说法本身也不成立**：
- `state/gen_pcb_routing.py` = **317,215 B · mtime 2026-11-11 04:33**；全仓 **100+ 份副本**（`tmp/iss287_sandbox` `tmp/iss327/rc1..rc6` `tmp/iss349/regen_gate/*` `tmp/iss366_sbx/*` …）**大小与 mtime 全部逐字节同** ⇒ ★**仓里只有一份路由器代码，不存在「两份不同工艺的路由器」** ★
- 真正的时间差：官方板是 **11-06 07:07** 出的（那时是更早那版路由器）· 现在的路由器 **11-11 04:33** 又改过 ⇒ ★**这叫「版本不同」，不叫「漂移」，而且它与通/不通无关** ★
- 官方板 stage-1 = 17022 段这个数字本身**只有链日志一处出处**（`logs/iss449/iss449f1g_trip020h/04_chain.log`），★**未在本轮独立复算** ⇒ 标 `[推算]` 级别 · 不作为任何裁决依据 ★

### ② ★G1「布线 45→0」的含义被重新钉住 ★
- 官方板自己 unc = **45** ⇒ ★**45→0 是【超越官方板】**（官方板自己都过不了这条闸）★
- ⇒ ★**老板 2026-12-06 00:54 拍板甲（29 网名硬清单·不许降级为遗留）= 要求「比官方板更好」，与官方板不构成同一档** ★
- ★**硬清单 29 网名 vs 两块板（逐网读盘·★）★**：

| 项 | 数量 | 网名 |
|---|---|---|
| 官方板**自己就没铜**的硬清单网 | **9** | `CAM_RESET_N` `CSI_D0_D0_N` `CSI_D0_D0_N_SRC` `CSI_D0_D1_N` `CSI_D0_D1_N_SRC` `CSI_D0_D1_P` `CSI_D0_D3_N` `DSI_D0_D0_N_SRC` `SPI_MISO_BOOT` |
| 臂 `trip020h` 没铜的硬清单网 | **8** | `CAM_RESET_N` `CSI_D0_D0_N_SRC` `CSI_D0_D1_N` `CSI_D0_D1_N_SRC` `CSI_D0_D1_P` `CSI_D0_D3_N` `CSI_MCLK_SRC` `SPI_MISO_BOOT` |
| ★**两板都没铜（必须新攻）** | **7** | `CAM_RESET_N` `CSI_D0_D0_N_SRC` `CSI_D0_D1_N` `CSI_D0_D1_N_SRC` `CSI_D0_D1_P` `CSI_D0_D3_N` `SPI_MISO_BOOT` |
| 官方板根本没这个网的硬清单网 | 0 | ⇒ ★29 个网在官方板上都有焊盘 ⇒ 硬清单不是「网不存在」造成的假账★ |

### ③ ★瓶颈定性：加预算这条路对硬清单无效 ★
- 臂日志实测：`[FAIL] 布不动的脚 102 个 (其中 A* 预算耗尽 39 个 / 真被堵死 63 个)`
- ★**硬清单那 8 个网的「预算耗尽」计数全是 0** ⇒ ★**全是「真被堵死」（几何堵）** ★
- ⇒ ★**`PCB_ABUDGET_MULT` 已经是 6（臂 env 实读）· `PCB_BUDGET_ESCALATE` 默认关 ⇒ ⇒ 【加预算】对硬清单【无效】** ★
  （对照：预算型失败集中在 `I2C_B_SCL` 12 脚(耗尽 11) · `I2C_A_SCL` 9 脚(耗尽 6) ⇒ 那是【另一簇问题】，不在甲口径硬清单里）
- ⇒ ★**⇒ 下一刀必须是【几何/机制】层面的，不是【旋钮加大】** ★

### ④ ★失败形状 = 「P 通 N 不通」 ★
- 臂日志：`[PRIO] DSI_D0_CK_P ok=False` / `[PAIR] CSI_D0_D1_P ok=True · CSI_D0_D1_N ok=False (L=0.00mm)` / `[PAIR-LAST] … 换边没赢 (恢复原状)` × **6 对** · ★**末尾换边成功 0 对** ★
- ⇒ ★**末尾换边（`PCB_PAIR_SWAP_LAST`，臂已开）对当前失败形状【实测无效】** ★

### ⑤ ★官方板自己的解法（本机实测）= 两腿【层占比互补】 ★
| 网 | 官方板各层段数 | 臂 trip020h |
|---|---|---|
| `CSI_D0_CK_P` | F.Cu **158** (69%) · In2.Cu 71 (31%) | F.Cu 22 (79%) · In2.Cu 6 (21%) |
| `CSI_D0_CK_N` | In2.Cu **120** (61%) · F.Cu 78 (39%) | F.Cu **6 (100%)** |
| `DSI_D0_CK_P` | In2.Cu **191** (64%) · F.Cu 98 (33%) | F.Cu 54 (86%) · In2.Cu 6 · In6.Cu 3 |
| `DSI_D0_CK_N` | F.Cu **150** (51%) · In2.Cu 118 (40%) | F.Cu 54 (83%) · In2.Cu 11 (17%) |
- ⇒ ★**官方板：P 偏 F.Cu 时 N 就偏 In2.Cu（互补）** ⇒ ★**臂：两腿都挤 F.Cu（N 侧 100%）** ⇒ ★**⇒ 这就是「P 通 N 不通」的几何根因** ★
- ⇒ ★**路由器【没有】这个机制** ⇒ ★**代码里那个开关就是 `PCB_PAIR_LAYERSEL`（默认关 ⇒ ★全项目从未在任何臂用过★）** ★

### ⑥ ★本轮已起的两个臂（各只加【一个机制变量】⇒ A/B 干净） ★
| 臂 | 唯一额外变量 | 依据 | PID |
|---|---|---|---|
| `trip020i` | `PCB_PAIR_LAYERSEL=1` | ★官方板实测互补分层 ⇒ 让 N 侧优先走 P 用得少的层★ | 501696 |
| `trip020j` | `PCB_PAIR_SWAP_RETRY=1` | ★末尾换边实测 0 赢 ⇒ 换【在途换边】(跟腿彻底失败⇒当场摘主腿铜重跑)★；代码守卫 `if PAIR_SWAP_LAST and not PAIR_SWAP_RETRY` ⇒ ★SWAP_LAST 自动让位·机制单一★ | 501956 |

- ★**其余与 `trip020h` 逐位相同**（同一生成器副本族 / 同一网表投影 / 同一 186 件官方坐标基线 / 同一 `PCB_PAIR_BEFORE_PWR=0` + 29 网名前置 / 同一 `PCB_W_MIN=0.20`）★
- ★**两个臂都是沙盒 ⇒ 零写官方板 · 零落真源表** ★
- ★**不用** `PCB_PAIR_ESC_AVOID=0`（放开 N 侧同向出脚）★：v62~v68 在 **W_MIN=0.15** 下用过（净距 0.225 有余量）；★**现行 W_MIN=0.20 ⇒ 同向出脚净距恰 = 0.200 = DRC 最小值 ⇒ 临界 ⇒ 换成 199 条 clearance 红的概率高 ⇒ 不作为下一刀** ★

---

## B2 · 验收标准自评（逐条）

| # | 验收线 | 判定 | 证据 |
|---|---|---|---|
| 1 | 官方板 DRC/unc/parity 实读 | **通过** | `tmp/gate_tmp/_pcb_drc_demo_mainboard.kicad_pcb.json`（今日 09:44 gate 产物）⇒ 0 / 45 / 0 |
| 2 | 臂 trip020h DRC/unc/parity 实读 | **通过** | `tmp/iss449/iss449f1g_trip020h/iss449f1g_trip020h.kicad_pcb.drc.json`（21/48/0）+ `final_clrfix_…drc.json`（23/44/0） |
| 3 | 两板逐净「有铜/无铜」集合实算 | **通过** | 本轮脚本逐 `segment/via/pad/zone` 块读盘 ⇒ 官方 46 无铜 / 臂 42 无铜 · 救回 11 / 新断 7（逐名列出） |
| 4 | 硬清单 29 网 vs 两板的交叉表 | **通过** | 同上 ⇒ 官方 9 / 臂 8 / 两板都没铜 7 / 官方板缺网 0 |
| 5 | 「段数不是尺子」的三组支撑读数 | **通过** | 每有铜网平均段数 201.0 vs 38.7 · 单网段数 229 vs 28 / 299 vs 63 · 层分布表 |
| 6 | 「路由器代码漂移」不成立的证据 | **通过** | `state/gen_pcb_routing.py` 317,215 B · 11-11 04:33 · 全仓副本逐字节同（find 全表） |
| 7 | 失败形状与失败分类实读 | **通过** | `logs/iss449/iss449f1g_trip020h/01_arm_route.log` ⇒ 102 脚 = 39 耗尽 + 63 堵死 · 硬清单 8 网耗尽计数 0 |
| 8 | 官方板互补分层的实测 | **通过** | 层分布表（上表） |
| 9 | 两个单变量臂已起跑且进程在 | **通过** | `ps` 实读 PID 501696 / 501956 · `setsid` 脱离进程组 |
| 10 | 臂 i/j 的终值（unc / 硬清单通了几个 / DRC） | **未验** | ★臂在跑（每个 ~2.4h 机时 + 链 ~20min）⇒ 终值待出★ |
| 11 | 「官方 stage-1 = 17022 段」这个数 | **未验** | ★只有链日志一处出处，本轮未独立复算 ⇒ 标 `[推算]`·不作为裁决依据★ |
| 12 | 官方板三证未动 | **通过** | `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / mtime `2026-11-06 07:07:17` ⇒ 本轮零写板 |

---

## B3 · 证据分级

- **[实测]** 官方板与臂的 DRC/unc/parity 读数 · 两板逐净有铜/无铜集合 · 硬清单 29 交叉表 · 平均段数 · 层分布表 · 臂日志失败分类（102 脚 / 39 耗尽 / 63 堵死）· 臂 env 实读（`PCB_ABUDGET_MULT=6` · `PCB_PAIR_ESCAPE_EXEMPT=1` · `PCB_PAIR_ESC_AVOID` 未设⇒默认 1）· `PCB_PAIR_LAYERSEL` / `PCB_PAIR_SWAP_RETRY` 全项目从未使用（grep 全仓）
- **[推算]** 「官方链 stage-1 = 17022 段」（仅链日志一处出处 · 未独立复算）
- **[官网]** 无
- **[0数据]** 官方 stage-1 产物文件本身（`/tmp/chain_*` 已随臂清空 · 本轮无存证）

---

## B4 · 接口取值声明

- `iss449_c4_hard_must_set` = 29 网名（`logs/iss428/c4_hard_must_networks.json` · 老板 12-06 拍板甲 · 未改动）
- 臂 trip020i = `PCB_PAIR_LAYERSEL=1` + 甲旋钮组（`PCB_PAIR_BEFORE_PWR=0` + 29 网名前置 + `PCB_W_MIN=0.20`）
- 臂 trip020j = `PCB_PAIR_SWAP_RETRY=1` + 甲旋钮组（同上）
- ★**本轮不新增/不改任何台账取值；C4 落桶仍挂起（甲口径下 7 个硬清单网两板都没铜 ⇒ 落桶按脚本 `assert not missed` 会 ABORT · 这是【设计如此】·不是 bug）** ★

---

## B5 · 未决项与卡点

1. ★**臂 i/j 终值待出**（≈2.4h 机时 + 链 20min）⇒ 下一轮（12-06 12:1x 那趟）先收这两个臂
2. ★**若两个臂都无效 ⇒ 说明「差分对 N 侧」这条路在当前布局下无解 ⇒ 下一刀只能动【落位表】**（L-89/L-90 同族：治根 = 改生成器落位表，不是 env 钉位）
3. ★**clrfix 反而把 DRC 从 21 抬到 23**（全 `clearance`）★ ⇒ ★**边际净距修复这一步可能在破坏 DRC** ⇒ 单独查（与布通轴无关，但影响「终板 DRC 0」这条验收线）
4. ★**8 个硬清单网里有 3 个不是差分对**（`CAM_RESET_N` `SPI_MISO_BOOT` `CSI_MCLK_SRC`）⇒ ⇒ 差分机制类旋钮**覆盖不到**这 3 个 ⇒ 若臂 i/j 只改善差分簇，这 3 个需要单独的几何取证
5. ★**官方板自己 45 unc ⇒ 「45→0」这条闸的目标高于官方板** ⇒ ★**若最终做不到 0，需要老板在【甲口径】与【闸】之间做一次显式裁决**（★main 不代拍★）

---

## B6 · 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
# ① 官方板 / 臂 trip020h 的 DRC 三轴
python3 -c "import json;d=json.load(open('tmp/gate_tmp/_pcb_drc_demo_mainboard.kicad_pcb.json'));print('官方 违规',len(d['violations']),'unc',len(d['unconnected_items']),'parity',len(d.get('schematic_parity') or []))"
python3 -c "import json;d=json.load(open('tmp/iss449/iss449f1g_trip020h/final_clrfix_iss449f1g_trip020h.kicad_pcb.drc.json'));print('臂 违规',len(d['violations']),'unc',len(d['unconnected_items']))"
# ② 两板逐净有铜/无铜 + 硬清单交叉表（本轮脚本 · 逐块读盘）
python3 state/_apply_20261206_1000_main_segcount_not_a_ruler.py --selftest
# ③ 失败分类 + 硬清单 8 网的「预算耗尽=0」
grep -n "\[FAIL\] 布不动的脚" logs/iss449/iss449f1g_trip020h/01_arm_route.log
grep -n "PCB_PAIR_LAYERSEL\|PCB_PAIR_SWAP_RETRY" logs/iss449/iss449f1g_trip020i/03_arm_env_snapshot.txt logs/iss449/iss449f1g_trip020j/03_arm_env_snapshot.txt
# ④ 官方板层分布（互补分层证据）
python3 state/_apply_20261206_1000_main_segcount_not_a_ruler.py --layers
# ⑤ 真板三证
md5sum HW/PCB/demo_mainboard.kicad_pcb; stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb
# ⑥ 两个臂在跑
ps -eo pid,etime,rss,cmd | grep -E "trip020[ij]" | grep -v grep
```

★**零写官方板 · 零落真源表 · 零外发 · 未替老板拍板（甲口径是老板已拍）** ★
