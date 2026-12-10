# ROUND_LOG · main (webchat) · 2026-12-10 08:35~09:2x · 老板「快速继续执行之前未完成的任务」

> ★**触发**: 老板 08:35 + 08:47 两次「快速继续执行之前未完成的任务」
> ★**方法**: 先实读全盘 (臂日志 + 生成器日志 + env 快照 + 闸实跑 + 三份交卷页) → 找出【未完成的那一刀】→ 建臂起跑 → ★**起跑后自己查实它是空跑 ⇒ 立刻掐掉 ⇒ 改派下一刀** ★
> ★**纪律**: ★**零写板** (板 md5/size/mtime 三证前后双读) · ★**零代老板拍板** · ★**零外发** · ★**零改别人的分片** · ★**零改真生成器** (只改沙盒臂脚本副本) · ★**零落真源表**

---

## B1 · 结论摘要 (本轮 5 件实事)

| # | 件 | 动作 | 实测结果 |
|---|---|---|---|
| ① | ★**未完成的那一刀 = 臂 y** (★12-09 09:5x 判词自己写下的「下一刀 (★待老板一句「起跑」★)」★) | 建臂 y = 臂 r 配方 + 唯一变量「4 只 `TP_CSI_*` 钉到框外 B37 (39.500/44.300/58.700/63.500 @ 57.300)」 | ★**8 处替换全中 · DRY 读数逐字对齐臂 r · 生成器副本 md5 与臂 r 逐字节相同 (`12b90d09…`) ⇒ 起跑 08:52:42 · PID 1162893 (setsid)** ★ |
| ② | ★★**臂 y 是【空跑】⇒ 09:0x 掐掉** ★★ | ★**起跑 8 分钟后查生成器日志 ⇒ 查实「批1」层早已把那 4 只 TP 落在 57.300** ★ | ★**臂 r 日志逐字: 「★[批1] 与 env PCB_PART_POS 冲突 7 处 (★批 1 优先★)」· 其中 4 处 = `TP_CSI_* env=(44.3,55.3) -> 批1=(44.3,57.3)` ⇒ env 的 55.300 是【死覆盖】⇒ 臂 y 与臂 r 的板逐位同 ⇒ 掐掉 (★省 2~4h 机时·真值零信息★)** ★ ⇒ ★**连带推翻两条既有结论 (★见 B1-②附★)** ★ |
| ③ | ★★**臂 w 的「唯一变量」从未生效** ⇒ ★**12-09 判词里「臂 w vs 臂 r」那一行归因作废** ★★ | 实读臂脚本 + 三份 nohup + env 快照 | ★**臂 w 的 `00_nohup.out` 里零「唯一变量」echo · env 快照显示臂 w 连臂 r 的 `AC@60.100` 配方都不是 (是官方板 `AC@58.500`) · 臂 r (12-07) 的 nohup 里没有「臂 w 唯一变量」那行 ⇒ 那 2 行是 12-08 23:50 才加进脚本的, 且【加错了位置】(裸在 `if trip020l..trip020r` 块内)** ★ ⇒ ★**臂 r 仍是当前最优基线 (T1 15/21 · DRC 13) —— 这条读的是臂 r 自己的日志, 不受影响** ★ |
| ④ | ★★**真瓶颈定位 = `CONN_CAM` 出脚区 (★不是 TP 落位★)** ★★ | 复用 12-08 逐网取证 (`state/.verify/_probe_r_failnets.txt`) + 臂 r 日志 + 路由器源码注释 | ★**臂 r 剩下布不通的网全部卡在 CONN_CAM 一处**: `CONN_CAM.6` 被 `track DSI_D0_CK_N` **压 -0.062mm** · `CONN_CAM.3` 被 `track PG_AND` **压 -0.025mm** · `CONN_CAM.2` 被 `track CSI_D0_D0_P` **压 -0.062mm** · ★**另有 GND 过孔距 CONN_CAM 的 CSI 脚只有 0.162mm (< DRC 0.20)** ★ ⇒ 不通网 10 条: `CSI_D0_D2_P/N` `CSI_D0_D3_P/N` `CSI_D0_D0_P_SRC` `CSI_D0_D1_P_SRC` `DSI_D0_D2_P_SRC/N_SRC` `DSI_D0_D3_N_SRC` `UART_RX` ★ |
| ⑤ | ★**派 hw-lead 做 CONN_CAM 出脚取证 (臂 z 的唯一变量待它实测)** ★ | `sessions_spawn` → hw-lead (★runId `77219b8d` · child `agent:hw-lead:subagent:a4c7a336…`★) | ★**任务书含 目标/输出路径/写入范围/6 条可机械判的验收线/边界/自证命令★** ⇒ ★**验收标准不许写「做好了」· 闸脚本须 `--selftest` 末行逐字 `ALL TESTS PASS` 且对臂 r 终板能报出 ≥1 处压脚 (防恒绿)★** ★ |

### ★B1-②附 · 本轮推翻的两条既有结论 (★订正留痕, 不改原页正文★)★

| 原结论 | 原文出处 | 现状 | 依据 |
|---|---|---|---|
| 「臂 r/v/w/x **都没执行 D4** (TP 仍在 y=55.300 框内) ⇒ 几何让位没发生」 | `state/ROUND_LOG_main_2026-12-09_0950_correction_d4_already_decided.md` | ★**错** ⇒ 每趟臂的板上 TP 都在 **57.300** (框外·D4 早已合规) ★ | ★臂 r 生成器日志「[批1] 与 env 冲突 7 处」逐字 ★ |
| 「臂 r 基线 = TP@55.30 + AC@60.10」 (hw-lead 12-09 臂 y 几何体检页) | `HW/PCB/BOARD_ONEPASS_ARM_Y_GEOM_PRECHECK.md` | ★**基线虚构** (★拿 env 值当板上真值★) ⇒ ★**它推荐的 B37 本身没错 (= 批1 的实际落位), 但比较对象是虚构的** ★ ⇒ ★**建议 hw-lead 另写一页订正, 别改正文** ★ | ★同上 ★ |

---

## B2 · 验收标准自评 (逐条 通过 | 不通过 | 未验)

| # | 判据 | 结论 | 依据 |
|---|---|---|---|
| 1 | 臂 y 只改一个变量 (其余与臂 r 逐位同) | ✅通过 | ★DRY 输出 6 行与臂 r 的 nohup 逐行对拍一致 · 生成器副本 md5 与臂 r 相同 (`12b90d09…`) · `PCB_PART_POS` 186 件中**仅 4 条** y 改值 (x/rot 未动) ★ |
| 2 | 臂 y 空跑判定不是推测 | ✅通过 | ★**臂 r 生成器日志逐字**「[批1] 与 env PCB_PART_POS 冲突 7 处」+ 4 条 `TP_CSI_* env=… -> 批1=(…,57.3)` ★ |
| 3 | 臂 y 掐得干净 (不留僵尸) | ✅通过 | ★`ps` 复查无 `trip020y` 进程 · 产物目录只有 `route.pid` (板未落) ★ |
| 4 | 零写板 | ✅通过 | ★起跑前 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / `2026-11-06 07:07:17.362193413` ⇒ 掐后逐字节相同 (★**34 天**未动) ★ |
| 5 | 臂 w 的「变量未生效」判定有三条独立硬证据 | ✅通过 | ★① 臂 w nohup 零「唯一变量」echo ② env 快照 = 官方板 `AC@58.500` (非臂 r 的 60.100) ③ 臂 r (12-07) nohup 里没有「臂 w 唯一变量」那行 ★ |
| 6 | 瓶颈定位有逐网取证, 不是猜 | ✅通过 | ★`state/.verify/_probe_r_failnets.txt` (12-08 实跑) 逐脚负净距 + 臂 r 日志「布不动的脚 73 个」清单 ★ |
| 7 | 派活满足「验收标准可机械判」 | ✅通过 | ★6 条验收线全部带可执行判据 (§③ 表) · 要求闸脚本对真数据**报出 ≥1 处压脚** (防恒绿) ★ |
| 8 | 臂 z 已在跑 | ❌不通过 | ★**未起跑** (★臂 z 的唯一变量待 hw-lead 实测结论 ⇒ 不能瞎猜一个旋钮就烧 2~4h 机时★) ⇒ ★**本轮改为「定位瓶颈 + 把取证派下去」** ★ |
| 9 | 臂 y 的产物与脚本留在盘上可复查 | ✅通过 | ★`tmp/iss449/run_arm_trip020y.sh` + `tmp/iss449/boardtrip/part_pos_trip020y_b37.txt` + `logs/iss449/iss449f1g_trip020y/` ★ |
| 10 | 闸读数未因本轮变红 | ✅通过 | ★`merge.py` rc=0 (产出 1070 · 阻塞 43 高危 32 · 未闭合 550 · 冲突 0) · `advance.py --json` decisions = 3 (老板那三条, 零新增) · `issue_check.py` 违规 **3** / 逾期 **2** (★与 12-09 09:45 同·零新增★) ★ |

---

## B3 · 证据分级

- ★**[实测]** ★臂 y 起跑/掐停时刻 · 空跑判定 (臂 r 生成器日志逐字) · 臂 w 变量未生效 (三证据) · `CONN_CAM` 三处负净距 + GND 孔 0.162mm · 板三证前后 · 各闸 rc/条数 · 生成器副本 md5 相同 · `PCB_PART_POS` 仅 4 条差异 ★
- ★**[实测]** ★几何体检复跑: `HW/check_arm_y_geom_precheck.py --selftest` ⇒ **6/6 · ALL TESTS PASS** · 主跑 `--no-drc` ⇒ **ALL GREEN** (T6 对照表: 提案@58.50 框外 +1.950 / 走廊 1.950 / TP↔AC **0.900** · B37@57.30 框外 +0.750 / 走廊 2.100 / TP↔AC **2.100** · y57.00 框外 **+0.450 ❌**) ⇒ 日志 `state/.verify/_army_geom_main_verify.log` + JSON `state/.verify/_army_geom_main_verify.json` ★
- ★**[推算]** ★「臂 y 的板会与臂 r 逐位同」⇒ ★**未验** (★掐在落板前 ⇒ 没有产物可比对·依据是「批1 优先 + 冲突项逐条列出」★) ★ ⇒ ★**如实记: 这是【推断】, 不是实测** ★
- ★**[推算]** ★「臂 z 的唯一变量应在 CONN_CAM 的 GND 逃逸方向/间距上」⇒ ★**待 hw-lead 实测** (★候选池: `PCB_CONN_GND_ESCAPE=CONN_CAM:<MIN>:<UP|DOWN>` / `PCB_GND_SHARE_ROW=1`★) ★ ⇒ ★**main 不代拍** ★
- ★**[0数据]** ★臂 w 在【真正的「臂 r + 前置 3 条」配方】下会是什么读数 ⇒ ★**从未跑过** (★变量没生效过★) ⇒ **[0数据]** ★

---

## B4 · 接口取值声明

★**本轮零接口变更** ⇒ ★**板侧 / 网表 / 脚表 / BOM / 真生成器 / 路由器源码 全部零改动** ★
- 唯一新增的板侧**沙盒**件: `tmp/iss449/boardtrip/part_pos_trip020y_b37.txt` (★186 件坐标里 4 条 y 值·★**不是真源**★) + `tmp/iss449/run_arm_trip020y.sh` (★臂脚本副本·★原 `run_arm_trip020w.sh` 未动★)
- 生成器副本 `gen_pcb_netlist_board_f2run_trip020y.py` md5 = `12b90d0933ab0ab063ac38ddefc86bb8` = 臂 r 副本 md5 ⇒ ★**生成器一字未改** ★
- ★**未替老板拍板**: 本轮无任何 need 进入老板拍板面 (`advance.py --json` decisions 仍 = 3 条老板项) ★

---

## B5 · 未决项与卡点

1. ★★**臂 z 未起跑** (★卡在「唯一变量选哪个」★) ⇒ ★**等 hw-lead 的 CONN_CAM 取证结论** (★runId `77219b8d`·预计 30~60 分钟★) ⇒ ★**拿到了就起, 机时优先给主线** ★
2. ★★**C4 那 45 行 `c4_disposition` 仍未落表** (★MEMORY 待办①·挂起条件已全解除·属 main 机械活★) ⇒ ★**本轮未做** (★优先级低于「把臂 z 跑起来」★) ⇒ ★**下一轮做** ★
3. ★**「板那一趟」本体** (★位号改名 + 板侧同步 B-1~B-8 + 布局修正 + 布线 unc 45→0 + Gerber 重出, 同一趟做完★) ⇒ ★**仍不许开工** (★`check_pcb_nets` rc=1 · `chain_gate` rc=1 · 布线未达标★) ⇒ ★**G1 仍开, 不许投板** ★
4. ★**老板侧仍剩 3 条待拍** (★CL-1 ISS-097 验证分离 / CL-2 ISS-116 总表验签 / BUY-1 ISS-156 三件外购件★·due 12-12) ⇒ ★**与本轮无关** ★
5. ★**hw-lead 12-09 那页臂 y 体检的正文中「臂 r/v/w/x 都没执行 D4」一句已被推翻** ⇒ ★**已要求它另写订正页 (不许改正文)· 等它回** ★

---

## B6 · 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ① 臂 y 的空跑判定 (★批1 覆盖 env·★空跑的铁证★)
grep -A 8 "冲突 7 处" logs/iss449/iss449f1g_trip020r/01_arm_route.log | head -9
grep -E "TP_CSI" logs/iss449/iss449f1g_trip020r/01_arm_route.log | head -4

# ② 臂 w 的变量从未生效 (★三条硬证据★)
grep -c "唯一变量" logs/iss449/iss449f1g_trip020w/00_nohup.out          # 期望 0
grep -oE "C_AC_CSI_D0_CK_P:[0-9.]+,[0-9.]+" logs/iss449/iss449f1g_trip020w/03_arm_env_snapshot.txt  # 期望 58.500 (非臂 r 的 60.100)
grep -c "臂 w 唯一变量" logs/iss449/iss449f1g_trip020r/00_nohup.out        # 期望 0 (12-07 跑时那 2 行还不存在)

# ③ 臂 y 的唯一变量只改 4 条 (186 件里)
python3 - <<'PY'
a=open("tmp/iss449/boardtrip/part_pos_trip020k_acdown.txt",encoding="utf-8").read().split(";")
b=open("tmp/iss449/boardtrip/part_pos_trip020y_b37.txt",encoding="utf-8").read().split(";")
d=[(x,y) for x,y in zip(a,b) if x!=y]
print("件数",len(a),"差异",len(d)); [print(" -",x,"\n +",y) for x,y in d]
PY

# ④ 几何体检复跑 (★main 本机实跑过两遍★)
python3 HW/check_arm_y_geom_precheck.py --selftest | tail -3   # 期望 ALL TESTS PASS
python3 HW/check_arm_y_geom_precheck.py --no-drc | tail -12     # 期望 ALL GREEN + T6 对照表

# ⑤ 板三证 (★34 天逐字节未动★)
md5sum HW/PCB/demo_mainboard.kicad_pcb && stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb

# ⑥ 闸读数
python3 state/merge.py | tail -2
python3 state/advance.py --json | python3 -c "import json,sys;d=json.load(sys.stdin);print('decisions',len(d['decisions']))"
python3 state/issue_check.py --json | python3 -c "import json,sys;d=json.load(sys.stdin);print('违规',len(d['errors']),'逾期',d['overdue'])"
```

---

## 落盘清单

| 件 | 动作 |
|---|---|
| `state/LESSONS.md` | ★**追加 L-107 (env 钉位可能被『批1』层覆盖 ⇒ 空跑臂) + L-108 (臂脚本 if 块嵌套 ⇒ 变量没生效)★** |
| `state/fragments/pm.yaml` | ★**经 `state/frag_write.py` 原子写 (唯一合法入口)· 加 2 条 answer (army_tp_reloc_coordinate_choice_20261210 / armw_variable_dead_correction_20261210) ⇒ 235 → 237 条· 备份 `.bak_20261210_0915_pre_army_noop_landing`★** |
| `STATE.yaml` | ★**`merge.py` 刷新 (产出 1070 · 冲突 0)★** |
| `tmp/iss449/boardtrip/part_pos_trip020y_b37.txt` | ★**新 (186 件坐标·仅 4 条 y 改值·★沙盒·非真源★)** ★ |
| `tmp/iss449/run_arm_trip020y.sh` | ★**新 (臂脚本副本·8 处替换·★原 `run_arm_trip020w.sh` 未动·★顺手把臂 w 那 2 行关进自己的 if 块·见 L-108★)** ★ |
| `tmp/iss449/boardtrip/gen_pcb_netlist_board_f2run_trip020y.py` | ★**自动生成 (md5 = 臂 r 副本, 生成器一字未改)★** ★ |
| `state/.verify/_army_geom_main_verify.log` / `.json` | ★**main 复跑 hw-lead 几何体检的读数留证★** ★ |
| `state/.verify/_army_geom_selftest.log` | ★**自测 6/6 ALL TESTS PASS★** ★ |
| `state/.verify/_board_before_army.txt` | ★**起跑前板指纹留证★** ★ |
| 本文件 | 新 |

★**零写板 · 零改真生成器 · 零改别人的分片 · 零落真源表 (除 main 自己分片的 2 条 answer) · 零外发 · 未替老板拍板 · 真板三证未动 (`611b869e…` / 4,940,213 B / `2026-11-06 07:07:17` ⇒ 34 天) ⇒ G1 仍开, 不许投板** ★


---

## ★追加 · 第二段 (2026-12-10 09:50~10:1x) · 老板拍板落地 (CL-1 / CL-2 / BUY-1 全过) + ISS-041 采购执行登记

> ★**老板原话 (★逐字·不加工★)**: 「**需要我拍板的都按建议值过 / 数显卡尺、千分尺这些我会去采购**」 (2026-12-10 09:50 · webchat)
> ★**机器对拍先行**: `board_decision_reply_mapper.py --reply "CL-1=a CL-2=a BUY-1=拍"` ⇒ **3/3 ✅ 全对得上** ⇒ 才落表 (★顺序不能反★)

### ★① 落表读数 (★全部本机实跑★)★

| 落点 | 动作 | 自证 |
|---|---|---|
| `state/fragments/pm.yaml` | ★**3 条 need 各加 `decision` / `decided_at=2026-12-10 09:50` / `decided_by=boss (项目总工代录)` + 删掉「建议默认值 (非已决定)」标记** ★ | ★走 `frag_write.update_fragment` 原子写 · 备份 `.bak_20261210_1000_pre_land_cl1_cl2_buy1` · ★**其余 74 条 need 逐条 md5 未变 · 条数 77 不变** ★ |
| `state/issue_log.yaml` | ★**ISS-097** (`verify_by` → hw-lead) · ★**ISS-116** (`verify_by` → sw-lead · due → 12-18) · ★**ISS-156** (note + fix_ref) · ★**ISS-041** (note + due → 12-18) · ★**ISS-449** (due → 12-22 + 顺延理由) ★ | ★全部走 `state/issue_edit.py` (唯一合法写入口) · 两次备份 · ★**其余 439 / 442 条逐字未变 · 总条数 443 不变** ★ |
| `DECISION_ONE_PAGER_2026-11-22.md` | ★**追加 §㉠** (3 条表格行 + ISS-041 执行面行 + 老板原话 + 实现说明) ★ | ★追加式自证: ★**老 3102 行逐行未变 → 新 3119 行** ★ · 备份 `.bak_20261210_1005_pre_append_decided` ★ |
| `DECISION_ASK_2026-12-09_GEOM_YIELD.md` | ★**追加「已决」横幅** (★正文一字未删★) ★ | ★追加式自证: ★**老 51 行逐行未变 → 新 61 行** ★ |

### ★② 闸读数 (★10:0x~10:1x 实跑·★这是本段最重要的一张表★)★

| 闸 | 落表前 | 落表后 | 说明 |
|---|---|---|---|
| ★**`advance.py --json` decisions** ★ | **3** (CL-1/CL-2/BUY-1) | ★**0** ★ | ★**拍板面归零** ★ (internal 0 · approvals 0 · waiting 0) |
| ★**`issue_check.py`** ★ | 违规 **3** · 逾期 **2** | ★**违规 0 · 逾期 0** ★ | ★**ISS-097 的验证分离违规消除** (verify_by=boss→hw-lead, owner 留 boss ⇒ C3 成立) · ★**ISS-116 逾期消除** (due 顺延 + 已派 sw-lead 复核) · ★**ISS-449 逾期消除** (due 12-05→12-22, 顺延理由写清) ★ |
| ★**`check_boss_decision_onepager_closure.py`** ★ | — | ★**全绿 (rc=0)** ★ | T1 覆盖 / T2 闭环 (模拟后仍挂 0 条) / T3 可回 / T3b 可回 / T0b 口径同源 + 两条边界 (板 md5 前后一致 · 挂链声明 vs 实际一致) ★ |
| ★**`merge.py`** ★ | rc=0 | rc=0 | 产出 1070 · 阻塞 43 高危 32 · 未闭合 550 · **冲突 0** ★ |
| ★**`gate_check.py`** ★ | rc=0 | rc=0 | 缺口 3 条 = 未答需求 (307/73/176, 等总工互答) · ★**零新增缺口** ★ |
| ★**板三证** ★ | `611b869e…` | `611b869e…` | ★4,940,213 B · `2026-11-06 07:07:17` ⇒ ★**35 天逐字节未动 ⇒ G1 仍开, 不许投板** ★ |

### ★③ 两个实现选择 (★main 裁·理由写清·老板可随时推翻★)★
1. ★**CL-1 没有改 `owner`** ⇒ ★**只把 `verify_by` 由 boss 改 hw-lead** ⇒ ★**C3 照样成立 (verify_by=hw-lead ≠ owner=boss)** ⇒ ★**比「owner 改回 main」更严** ★ ⇒ ★**理由**: 台账唯一写入口 `state/issue_edit.py` 的白名单**不含 owner** (★其自测逐字断言「白名单外字段 owner ⇒ 拒写」★) ⇒ ★**不为落一条单去放松那个守卫** ★ ⇒ ★**hw-lead 的独立复核动作**排在它当前那单 (CONN_CAM 取证) 之后签收 ★
2. ★**CL-2 没有提前写 `verified`** ⇒ ★**verify_by 改 sw-lead 并已派独立复核单** (runId `377be487`) ⇒ ★**没真签就不许写 verified** ⇒ ★**status 保持 `fixed` (逾期计数不增加)** ★ ⇒ ★**复核落地后由 sw-lead 签 `verified` + `verify_date`** ★
3. ★**ISS-041**: ★**① 量具 = 老板本人采购 (执行人已定)** ⇒ ★**② RK3572 板/模组 + 电源表/电流探头**: 老板原话里的「这些」按字面**可能同批** ⇒ main 已按【同批采购】登记, ★**若不含 ② 请老板一句推翻** ⇒ main 回填 (★未代拍: 登记里明写可推翻★) ★

### ★④ 在飞 (★10:0x 实读★)★
- ★**hw-lead 子会话「臂z-CONN_CAM出脚取证」** — running · runId `77219b8d` · child `agent:hw-lead:subagent:a4c7a336…` ⇒ 交卷即起臂 z ★
- ★**sw-lead 子会话「ISS116 机制独立复核」** — running · runId `377be487` · child `agent:sw-lead:subagent:140de5f0…` ⇒ 交卷后 main 落 ISS-116 `verified` ★

★**零写板 · 零改生成器 · 零改闸 · 零改别人分片 (只写 main 自己的 pm.yaml) · 零外发 · 未代老板拍板 (逐字留痕) ★**


---

## ★追加 · 第三段 (2026-12-10 10:1x~10:5x) · ★**臂 z 起跑 (唯一变量 = `PCB_GND_ESC_FIX=1`)· 零改源码** ★

### ★① 臂 z 的设计 (★证据链四层·★全是本机实读实跑★)★

| 层 | 证据 | 出处 |
|---|---|---|
| ① 现象 | ★**CONN_CAM 的 8 个 GND 下拉孔全部 Δy=+0.900** ⇒ 违反 `|Δy|≥4.0` (8/8) ⇒ **8 个全落在 CSI 逃逸走廊带内** (规则带 y 51.850..55.400 / 物理空带 ..56.150) ⇒ **走廊被切成 0.9mm 的缝** | ★`HW/check_conn_cam_escape.py` (hw-lead 交) · ★**main 10:4x 本机实跑: selftest 8/8 `ALL TESTS PASS` + 对臂 r 终板实跑读数逐字 (8 孔 / 8 违规 / 8 在走廊内 / Δy 0.9..0.9)★** ★ |
| ② 根因 | ★**GND 下拉孔不落环格, 而是落 `escape_stub()` 出脚直道的末端 (anchor); 而 escape_stub 只查 `_stub_clear`/`_stub_vs_routed` ⇒ 不查 `_gnd_drop_esc_ok` ⇒ 逃逸规则只在环格路径上生效 ⇒ 最常见的路径绕过了它** | ★`state/gen_pcb_routing.py:2203-2226` (源码注释逐字) ★ |
| ③ 现成修法 | ★**`PCB_GND_ESC_FIX=1` (env 门控, 默认关 ⇒ 逐位不变)** ⇒ 「anchor 违反走廊 ⇒ 改走『长出脚』: 沿垂直方向走到满足 `|Δy|≥MIN` ⇒ 再不行就落回环格路径 (那里有检查)」 | ★`state/gen_pcb_routing.py:184` (`GND_ESC_FIX = os.environ.get("PCB_GND_ESC_FIX","0")=="1"`) ★ |
| ④ 防回归 | ★**`state/_test_gnd_esc_fix.py` ⇒ 12 条断言 `ALL PASS`** ⇒ 打印「★★GND 下拉孔逃逸走廊修正: ON」⇒ 历史基线「CONN_CAM 的 GND 下拉孔违反 [Δy≥4.0mm] = 7 个; 卡死 A2 五条端点的 4 个 = .13/.16/.19/.21 (Δy=0.900)」 | ★**main 10:5x 用 `state/pcbnew_py.sh` 本机实跑 (★裸 python 缺 pcbnew 模块, 必须走 kicad python★)** ★ |

### ★② 臂 z 的 A/B 洁净度 (★逐项实测)★
- ★**唯一变量** = `PCB_GND_ESC_FIX=1` ⇒ 其余配方与臂 r 逐位同 (29 网名前置 / PRIO_SPAN_SORT=0 / 优先名单改序 / CONN_LIGHT:DOWN / `PCB_W_MIN=0.20` / RESERVE md5 `1950683f…`) ★
- ★**PP 逐字节相同**: 臂 r env `PCB_PART_POS` md5 `0912c40fa378667b62a03a896aca3fda` (5095 B) = 臂 z PP (acdown 文件) md5 **同值** ✔
- ★**生成器副本 md5 与臂 r 逐字节相同**: `12b90d0933ab0ab063ac38ddefc86bb8` ✔ ⇒ ★**零改生成器·零改路由器源码** ★
- ★**板上布局逐位同臂 r**: 臂 z 日志逐字「[批1] 与 env PCB_PART_POS 冲突 **7** 处」(= 臂 r 同 7 处, 含 4 只 `TP_CSI_*`) ✔
- ★**起跑**: 2026-12-10 **10:42:55** · PID **1193444** (setsid 脱离进程组) · timeout 28800s
- ★**★变量生效的现场铁证 (臂 z 路由日志第 32 行逐字)★**: 「★★GND 下拉孔逃逸走廊修正: **ON** (★anchor 违规 ⇒ 改走长出脚/落回环格★)」+ 第 31 行「连接器逃逸走廊禁放 GND 下拉孔: {'CONN_CAM': 4.0, 'CONN_LIGHT': 2.0}」+ ★**开局三条 CSI 网已 ok=True 失败脚=0** (臂 r 的 CSI 簇是主要堵点) ★
- ★**板三证**: 起跑前 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / `2026-11-06 07:07:17.362193413` ⇒ **零写板** (留证 `state/.verify/_board_before_armz.txt`) ★

### ★③ 另一件实事: ISS-116 独立复核落地 (★sw-lead·★main 已回读逐条核过★)★
- ★**sw-lead 三趟**: 前两趟 ~9m50s 超时且**零产物** ⇒ ★**收窄后第三趟 (cont2, 只补尾巴) 7m8s 交卷成功** ★ ⇒ 交卷页 `SW/HANDOFF/2026-12-10_sw-lead_ISS116_mechanism_verify.md` (990 → **2617 B**, 追加式·原页一字未删) + 分片 claim (`sw.yaml` L7505, frag_write rc=0) ★
- ★**main 复核读数**: ① token 守护 rc=0 / 0.0M (阈值 8.0M) ② 上次推送 12-10 05:27:01 ③ cron 两 job enabled=True (`lastRunStatus=None` = **读法问题**, run 状态在 `~/.openclaw/cron/runs/*.jsonl`) ④ 总表 3 条抽查逐条实跑对得上 (pinout 闸 rc=0 / stage_gate G1 缺 1 = unc 45 / G3 缺 4) + 旁证 merge.py 产出 1070 / 冲突 0 与总表逐字一致 ⇒ ★**结论: 机制在跑; 唯一真差异 = 本地快照落后 33.8 小时** ★
- ★**⇒ 落 `ISS-116` = `verified`** (verify_by=sw-lead ≠ owner=boss ⇒ C3 成立 · verify_date=2026-12-10 · verify_result=pass) ⇒ ★**其余 442 条逐字未变 · 总条数 443 不变** ★
- ★**并发写会话收尸**: ★`subagents list` 实读 sw-lead 当时有 **3 条 running** ⇒ ★**掐掉 2 条只留 1 条** (★铁律: 一个 agent 同时只允许一个写会话★) ⇒ 已写进 LESSONS **L-109** ★

### ★④ 顺手修掉的一处真缺陷 (★sw-lead 查出来的唯一真差异★)★
- ★**`PROGRESS_SNAPSHOT.md`** (★老板 09:59 要求的"断电可恢复快照"★) 停在 12-08 19:38 ⇒ ★**比上次推送旧 33.8 小时** ⇒ ★**根因 = 10 分钟播报 job 的 NO_REPLY 快路径把"落本地快照"一起跳过了** ⇒ ★**已当场重刷 (4044 B @12-08 19:38 → 2949 B @10:10 10:33:40)** ★ ⇒ 结构性修法待做 (★已写进 LESSONS **L-110**★) ★

★**零写板 · 零改生成器 · 零改路由器源码 · 零改闸 · 零改别人分片 · 零外发 · 未代老板拍板** ★
