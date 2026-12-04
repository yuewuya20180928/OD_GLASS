# ★★「板那一趟」第 0.5 步 · ★条件模式★ 零写板沙盒臂 · ★★第 2 版任务书 (★2026-12-04 06:1x·main 签发·★替换 06:2x 那一版·★)★★

> ★**本版 = 追加式 DELTA·前面的书逐字继续有效** ★: ★**`state/BOARD_TRIP_SANDBOX_ARM_BRIEF_2026-12-04.md` (★13,633 B @02:56·§0~§7★)** + ★**`state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_2026-12-04.md` (★9,487 B @06:3x·★条件模式 + 暂定值表 + 判决口径 + 交卷清单·★)** ⇒ ★**本文件只加「§0 事故复盘 + §1 三条新纪律 + §2 上一趟的侦察结论 + §4 本趟步骤 + §5 本趟交卷清单」** ★ ⇒ ★**冲突时以本文件为准★**

---

## ★0 · ★★上一趟怎么死的 (★main 06:1x 实读 transcript·★)★★
- ★**现象**: ★**06:2x 派出的臂 (ISS-448 · childSessionKey `agent:hw-lead:subagent:493c312c-590e-4c2b-b799-d59ea03c298e` · runId `79629965…`) 在 13m44s / 429.7k tokens 后**会话结束 (compaction)** ⇒ ★**盘上零产出** (★`tmp/iss448/` 里只有 main 06:0x 抽出来的 `items42.json` · `logs/iss448/` 空 · 没有板副本 · 没有交卷页 · `state/fragments/hw.yaml` 里 `iss448_` 前缀 key = 0 条·mtime 还停在 12-04 00:40★) ⇒ ★**它最后一条 transcript 是「Now let me check for existing footprint geometry truth sources and the components table.」⇒ 全程在侦察, 一个文件都没写** ★
- ★**根因 (main 判, 三条)★**:
  1. ★**侦察优先 ⇒ 写盘为零** ⇒ ★**上下文被侦察吃满 (429.7k) ⇒ compaction ⇒ 全部工作蒸发** ★
  2. ★**单趟 scope 超一个上下文窗口** ⇒ ★**板面内容 42 条 + 布局 + 布线(★单臂 ≈3h★) + fresh DRC + 4 项判决 = ≥4h 的活塞进一个子会话 = 必死** ★
  3. ★**布线那 3 小时是「生成器一次运行」的一部分** (★见 §2·★) ⇒ ★**它必须从一开始就在后台跑, 不能等前面都做完再串行跑** ★

---

## ★1 · ★★★三条新纪律 (★硬·违反即废件·★)★★★

### ★★D-a · 「写盘优先」: ★**前 10 分钟必须落 3 个文件, 不许先读后做** ★★
★**开跑后第 10 分钟内, 项目盘 `tmp/iss448/` 下必须已经有这 3 个文件 (★哪怕都是空骨架★)★**:
1. ★**`tmp/iss448/iss448_overlay.py`** (★板面内容 overlay 模块·★先写函数头 + TODO 列表★) ★
2. ★**`tmp/iss448/run_arm_iss448.sh`** (★布线运行脚本·★先写 env 块 + 落盘路径 + 后台启动语句·★) ★
3. ★**`tmp/iss448/ISS448_HANDOFF.md`** (★交卷页骨架·★先写抬头 + 「待填」占位 + 判决行留空★) ★
⇒ ★**理由: 子会话随时可能被共因掐死 ⇒ 落盘才活得下来 (★ISS-447 跑满 7200s 被掐·★上一趟 compaction 秒死·★)** ⇒ ★**每完成一件交付物立刻追加落盘, 不许攒到最后一次性写** ★

### ★★D-b · 「侦察预算」: ★**不许把大文件整读进上下文** ★★
| ★**文件** ★ | ★**大小** ★ | ★**只许这样读** ★ |
|---|---|---|
| ★**`HW/PCB/demo_mainboard.kicad_pcb`** ★ | ★**4.9 MB** ★ | ★**禁止整读** ★ ⇒ ★**只许 `grep -n` + `sed -n 'A,Bp'` 窗口★** |
| ★**`state/issue_log.yaml`** ★ | ★**6.3 MB** ★ | ★**禁止读** ★ (★这一趟与它无关★) ★ |
| ★**`state/gen_pcb_netlist_board.py`** ★ | ★**~500 KB** ★ | ★**禁止整读** ★ ⇒ ★**`grep -n "def \|PCB_PART_POS\|derive\|footprint" ` 定位后再窗口读★** |
| ★**`HW/netlist_v1_pins.csv` / `HW/netlist_v1.csv` / `HW/BOM_v1.csv`** ★ | ★**~50 KB each** ★ | ★**可 `grep` 单行, 不许整读进上下文★** |
| ★**`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md`** ★ | ★**~150 KB** ★ | ★**可读 (★这是你的作业面·★) ⇒ 但只把你要做的条目的动作抄进 overlay, 别把整页复述进交卷页★** ★ |
★**⇒ 自检: ★如果你读了超过 8 个文件的全文 ⇒ 你在走上一趟的老路 ⇒ 立刻停下来落第一个文件★** ★

### ★★D-c · 「本趟只做 J-1」: ★**本趟不许判 J1~J4, 不许等布线** ★★
★**本趟 = 板面内容 overlay + 布局修正 + ★【把布线启动成后台任务】★ + 交卷页骨架** ★ ⇒ ★**布线那 3 小时不许在前台等 (★等 = 上下文被挂住 = 必死★)** ★ ⇒ ★**布线完成后的 chain / clrfix / fresh DRC / J1~J4 判决 = 下一趟 (J-2) 的活, 由 main 在板副本出现后另派** ★

---

## ★2 · ★★上一趟的侦察结论 (★省你的时间·不用重读·★)★★
★**这是上一趟死前已经查清的事实 (main 已核过 transcript) ⇒ 直接用, 不必自己重新查**: ★
- ★**① 板面内容必须在【生成器侧】做, 而且零落表可行**: ★**生成器 `state/gen_pcb_netlist_board.py` 从网表推 pad → 程序化画封装 → 布线 ⇒ ★**「pad→net 重排 + 加网 + 换封装」可以在生成器的 `tmp/` 副本上用一个 overlay 模块实现 (★在内存里加行/改行, 不碰 CSV ⇒ 零落表成立★)** ⇒ ★**真件 `state/gen_pcb_netlist_board.py` 一个字节都不许改 ⇒ 必须 `cp` 到 `tmp/` 下改副本★** ★
- ★**② 本机没有本地 KiCad 库件**: ★**封装全是生成器程序化画的 ⇒ 「换封装」= 改生成器里的几何/焊盘数逻辑, 不是换 .kicad_mod 文件** ★
- ★**③ 布局真源 = 环境变量 `PCB_PART_POS`** (★`state/gen_pcb_netlist_board.py:160` 读它·★格式 `REF:x,y[,rot]` · 分号隔开·★) ⇒ ★**臂脚本里设这个变量 ⇒ 不用改生成器★** ★
- ★**④ ★【布线配方逐字照抄 `tmp/iss447/run_arm_fix.sh`】★** (★那是 ISS-447 跑出 `tmp/iss447/chain/final_chain.kicad_pcb` 的脚本·★env 逐位可抄·★) ⇒ ★**它的 env = 官方锚点 20 个 `PCB_PART_POS` (R_SEL_* 回右上 + TP_DSI_* 回官方位) + `PCB_LAYERS=8` `PCB_HALO_MARGIN=0.0625` `PCB_BOARD_W=160` `PCB_BOARD_H=100` `PCB_AREA_BOT=5,58,70,97` `PCB_AREA_TOP=78,5,120,36` `PCB_AREA_RES=78,38,157,97` `PCB_W_MIN=0.15` `PCB_GRID=0.125` `PCB_PRIORITY_NETS=FSIN_OUT;LIGHT_5V;…;LED_B_D` + `PCB_ROUTE_RESERVE=$(cat state/.lastgood/v76mg_reserve.txt)` + `PCB_PRIO_SPAN_SORT=1` + `PCB_MERGE_FIX=1` + `PCB_MEANDER_EDGE=1` + `PCB_ESC_ROWNORM=2` + `PCB_PAIR_ESCAPE_EXEMPT=1` + `PCB_PIN_CONN_CAM=1` + `PCB_SKIP_PAD_CELLS=1` + `PCB_GND_FIRST=1` + `PCB_CONN_GND_ESCAPE=CONN_CAM:4.0` + `PCB_VIA_HALO_CENTER=1` + `PCB_KEEPOUT=24.0,56.1,35.6,59.6` + `PCB_PART_POS` + `PCB_OUT` + `PCB_REPORT` ⇒ 跑 `timeout 21600 bash state/pcbnew_py.sh state/gen_pcb_netlist_board.py` (★★这就是那 3 小时的布线★·★它就在这一次运行里★) ★**★**
- ★**⑤ 工程文件必须同名拷过来** (★`.kicad_pro` + `.kicad_prl` ⇒ 否则规则回落 0.20 ⇒ 0.15mm 走线全成假违规 199 条★) ⇒ ★**板规则还要 `m_TrackMinWidth = 0.15e6`★**
- ★**⑥ 链 + 净距修复 = 下一趟 (J-2)** (★`PCB_CHAIN_LOOSE_MARGIN=0.03125 bash state/replay_patch_chain.sh "$OUT" "$TAG"` ⇒ 产物在 `/tmp/chain_${TAG}/` ⇒ 必须拷回项目盘 + `bash state/clrfix_iter.sh "$FINAL" "${FINAL}.drc.json" --max 5 --tag "$TAG"`★) ⇒ ★**本趟只要把 `PCB_OUT` / `PCB_REPORT` 指到项目盘 + 把 `TAG` 定好 (★J-2 要用同一 TAG 找 `/tmp/chain_${TAG}`★)★** ★
- ★**⑦ 上一趟的判读: 「42 条 item 里多数是落表侧阻塞 ⇒ 零落表下做不了」这个推断 ★【是错的】★** ⇒ ★**板面那半全部可在生成器副本上做出来 (★overlay·★) ⇒ 本趟不许拿「落表侧阻塞」当不做板面那半的理由 (★逐条都要在交卷页的「做了/没做」表里给出原因★) ★

---

## ★3 · ★★输入 (★路径 main 06:1x 已逐条核对在盘★)★★
★**照旧书 §1 + 上一版任务书 §2 全部有效 (★暂定值表 / 42 条 item / 布局根因 / 基线臂 / 判据载体★)** ⇒ ★**下面只加一样: main 06:5x 的板面差异裁决 (★逐字照抄·★)** ★

### ★★§3-③ · ★★板面差异 5 条 + G1a-4 两条 ⇒ main 已裁决「哪一侧错」 (★06:5x·本机实读★)★★
★**★全部落在板侧 ⇒ 你在副本上做板面那半 ⇒ ★零落表★ ⇒ ★不许改网表 / 脚表 / BOM / `state/fragments/pm.yaml` 的任何一行★ ★**

| ★**#** ★ | ★**项** ★ | ★**裁决 (★逐字★)** ★ |
|---|---|---|
| ★**①** ★ | ★**`B02_C_VBUS_GND`** (★多余 2 焊盘★) ★ | ★**板侧错 ⇒ 把这只 footprint 从主板拿掉 (★B-1★)** ★★**不许改网表**★★ ⇒ ★**依据: 网表那两行 `board=CHG_BOARD` (★充电板件·★11-03 老板口径「这块板子就是 demo 主板」⇒ 网表按 board 过滤后它不在主板网里★) ⇒ 板上 pad2 挂的 `VBUS_5V_CHG` 全板只出现这 1 次 ⇒ 悬空网★** ★ |
| ★**②** ★ | ★**`B11_Q_PG_LAND`** (★pad1/pad3 同号异网★) ★ | ★**板侧错 ⇒ 重画这 3 根线** ⇒ ★**pad1 = `PWR_GOOD`(G) / pad2 = `BAT_SW`(S) / pad3 = `PWR_ON`(D)·★pad2 本来就对, 别动★** ★★**依据: `DMP3098L` 厂商引脚序 1=G/2=S/3=D (★[官网]·台账 `HW/SCHEMATIC_LANDING_V1_LANDED.md` §16.2 链头 12:30:23·pm.yaml `boss_a4_v5_qpg_topology_20261117` = 老板 11-17 09:49 拍「写法 A」·★网表侧早已落对★)★** ★ |
| ★**③** ★ | ★**`B32_V2_NET_RENAME`** (`D_ESD_USB_D` pad1) ★ | ★**板侧错 ⇒ ★只改这一处★: `D_ESD_USB_D.pad1` → `NET_USB_D_P_TYPEC`** ★★**preflight 页 §③-1 那句「板面 3 处焊盘还挂旧名 `USB_D_P_SRC`」已过期★★** ⇒ ★**`R_SER_USB_D_P.pad1` 与 `J_SOM_P1.pin92` 的【网表行】本来就是 `USB_D_P_SRC` (★串阻的 SoM 侧⇒ 旧名才对·板面与网表一致★) ⇒ 那两处不许改 (★改了反而造出新的不一致★)★** ★ |
| ★**④** ★ | ★**`B07_ESD_USB_D_3PIN` + `B08_ESD_USB_D_NEAR`** (★= G1a-4 的 R4/R9★) ★ | ★**老板 2026-12-01 09:19 逐字「A组4按建议的默认值设置」已拍定 (★pm.yaml `boss_esd_model_axis_pending_20261117` 的 decision·★) ⇒ ★**W-2 = 补 (D− 侧也补) ⇒ 架构轴 arch=2 = 3 脚双通道 (pin1=D+ / pin2=D− / pin3=GND·逐字命中台账 B-3) + 型号 C1 = `TPD2EUSB30DRTR` (TI · DRT/SOT-3 · 1.00×0.80mm)★ ⇒ ★**preflight 页里 B07/B08 的 blocked_by「W-1/W-2 老板」已过期 (★main 会在臂跑完后修生成器+页·你不用管, 也不许去改那个页★)★ ⇒ ★**板面那半 = 3 焊盘 land (pin1 = `NET_USB_D_P_TYPEC` / pin2 = `NET_USB_D_N_TYPEC` / pin3 = `GND`) + 挪到 J_USB_C 旁 ≤3.0mm (★决策页给的落位窗口 x 138.25..141.75 / y 7.65..8.25 @ (140.00, 7.65) ⇒ 距 J_USB_C (140.00, 5.25) = 2.400mm★)** ★★**落表那半 (网表/脚表/BOM 改 3 脚双通道 + 型号) 不做 ⇒ 零落表 ⇒ 留在板那一趟第 1 步★ ⇒ ★`HW/check_netlist_selfconsistency.py --expect-resolved` 的 R4/R9 在你的臂板上仍会红 (★那是落表侧口径·★) ⇒ 如实标「板级已达成 / 闸仍红 = 落表侧未落」·不许把红的闸写成绿的★** ★ |
| ★**⑤** ★ | ★**臂板目标读数** ★ | ★**C1 焊盘级等价 (缺失 0 / 多余 0 / 同号异网 0 / 非法 NC 0) ⇒ ★但要对着【网表真值】读, 不是对着 preflight 页的旧文字读★** ★ |

★**★另外 3 条纪律 (★来自 main 06:5x·★)★**: ★**① 七条暂定值的口径不变 (★条件性标注 + 敏感度表照旧★) ⇒ ★上面 ①②③④ 不是 D1~D7 ⇒ 它们是老板早已拍定的板面项 ⇒ 不受条件性限制 (★但读数要标来源 = pm.yaml key★)** ★ **② ★不许为了让 C1 变绿去动三张真源表⇒ 若你认为某条该改网表侧 ⇒ 写进交卷页「未决项」交回 main★** ★ **③ ★main 在你跑完前不会改 preflight 页 / 生成器 (★避免移动靶★) ⇒ 页面文字与 main 裁决冲突时以 main 裁决为准, 并在交卷页注明★** ★

---

## ★4 · ★★本趟 (J-1) 步骤 (★每步落盘·不许攒到最后·★)★★
1. ★**落 3 个骨架文件** (★D-a·★10 分钟内★) ⇒ `tmp/iss448/iss448_overlay.py` + `tmp/iss448/run_arm_iss448.sh` + `tmp/iss448/ISS448_HANDOFF.md` ★
2. ★**写 overlay 模块** (★板面内容·★**优先级序**: **P0 = §3-③ ①②③④ 五条板面差异 + D4 (四只 TP 挪出 `SOM_AREA`, 净空 ≥0.60mm) + D5 (`R_LED_G` 挪到 LED 行) + D7 (Q1/Q2 8 脚 land + pad→net 重排 + 拆 `BAT_GATE` 共网) ★→ P1 = D1 (上拉挂 `VDD_1V8_IO`) + D2 (加 `U_LIGHT_SW` TPS22991RAA + `D_ESD_LIGHT` 换封装) + D6 (12 只换封装) + D3 (丝印三角) ★→ P2 = 其余 35 条 item (★照 preflight 页逐字动作★)★)** ⇒ ★**每个 P0/P1 条目做完就在交卷页的「做了/没做」表里记一行 (★条目号 + 动作 + 落在哪个文件的哪个函数·★)★** ⇒ ★**P0 做不完就交卷页写明「P0 未做完 = 哪几条 + 为什么」★ (★不许静默跳过★) ★
3. ★**写臂脚本 + 布局修正**: ★**`PCB_PART_POS` 用 §2-④ 那 20 个官方锚点 (★`R_SEL_*` 回右上 + `TP_DSI_*` 回官方位·★这本身就是「布局修正」★) ⇒ ★**布局修正的落点是【臂脚本里那串环境变量】, 不是改生成器★** ★★**但 D4 的四只 TP 挪出 `SOM_AREA` / D5 的 `R_LED_G` 挪位 = 落位改动 ⇒ 若生成器里的落位表是硬编码, 就只能在 overlay 里改 (★改副本·★) ⇒ ★**先查生成器里落位怎么来的 (★grep `PCB_PART_POS` 附近 + `TP_CSI` / `R_LED_G` / `SOM_AREA`·★), 再决定走哪条路, 并在交卷页写明★** ★
4. ★**★启动布线 = 后台 (★不许前台等·★)★**: ★**用 §2-④ 的 env (★`PCB_OUT` / `PCB_REPORT` 指到 `tmp/iss448/`, ★`TAG=iss448_cond`★) + ★**跑 overlay 版生成器副本 (★不是真件!★)★ ⇒ ★**用 `nohup ... &` + `echo $!` 记 PID + 重定向日志到 `logs/iss448/01_route.log` + 立刻落盘 (PID / 日志路径 / 板副本路径 / TAG)★** ⇒ ★**★注意: `state/replay_patch_chain.sh` 会把 WORK 写死成 `/tmp/chain_${TAG}` ⇒ TAG 必须是 `iss448_cond` 这种干净串, J-2 靠它找链产物★** ★★**J-2 需要的是「链后终板」, 而 §2-④ 的脚本里链是生成之后立刻跑的 ⇒ ★**本趟把链也一起在后台脚本里串上 (★生成 → 链 → clrfix → 拷回项目盘·全在同一个后台脚本里·★) ⇒ J-2 只等产物 + fresh DRC + 判决** ★**
5. ★**交卷 (★本趟交卷 = 6 件·★)**: ★**① 判决行留空 (★本趟不判 J1~J4·★) ★② overlay 文件路径 + 它实现了哪些 item ★③ 「做了 / 没做」表 (★逐条·★没做的写原因·★) ★④ 后台布线任务的 PID + 日志路径 + 板副本路径 + TAG + 启动时刻 ★⑤ 真板三证回读 (★md5 / size / mtime 跑前跑后逐字一致·★) ★⑥ 分片 (★`state/frag_write.py --agent hw-lead` 原子写·key 前缀 `iss448_`·★写前查 `state/fragments/hw.yaml` mtime·写后回读确认自己 key 还在盘上·★)** ★

---

## ★5 · ★★铁律 (★照旧书 §0 的 T1~T7 逐字执行·★)★★
★**T1 零写板 (★全程副本·跑前跑后回读真板三证·★)** · ★**T2 零落表 (★三张真源表 + `state/fragments/pm.yaml` decisions 段·★)** · ★**T3 零改既有闸判据 (★只许新建本臂专用闸 + selftest·★)** · ★**T4 零改 C4 桶值 / 零改「必须布通」清单 / 零往遗留清单加东西 (★遗留只许变少·★)** · ★**T5 零外发 · 零采购 · 不代老板拍板** · ★**T6 不许自行降标准** · ★**T7 不许把中间态板当结果 (★臂板只作读数用·不许出 Gerber·不许进投产包·★)** ★
★**★本单专属三条 (★硬·★)★**: ★**⑧ 生成器侧改动只许在沙盒副本上做 (★真件 `state/gen_pcb_netlist_board.py` 一个字节都不许改·★) ⇒ ★**并且不许手改板文件 (★板面内容必须从生成器侧出来·★)** ★**⑨ 每件交付物做完立刻落盘 (★D-a·★)** ★**⑩ 本趟不判 J1~J4 (★D-c·★判决是 J-2 的活·★) ⇒ ★**也不许在本趟交卷页里写「达标 / 不达标」这种结论句★** ★

## ★6 · ★★边界 (★随本单一起记下·★)★★
★**零写板** · ★**零落表** · ★**零改既有闸判据** · ★**零挂链 (★`state/gate_check.py` 里 grep 本臂专用闸名 = 0·★)** · ★**零外发 · 零采购** · ★**未代拍 (★七条暂定值一律带【条件性】标注·★)** · ★**零改 C4 桶值 / 零改「必须布通」清单** · ★**不自签 `state/issue_log.yaml`** · ★**沙盒只落项目盘 `tmp/` (★不许写系统 `/tmp`·★链条产物除外·★那是指令指定的·★拷回项目盘才算留证·★)** · ★**臂板只作读数用** ★
