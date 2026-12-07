# ROUND_LOG · main · 2026-12-07 18:20 · ISS-449 臂 t 判词 + 臂 u 起跑

> ★**本轮性质**: ★**臂 t 收工 (rc=124) 的判词 + 空转根因定位 + 下一刀起跑** ★
> ★**板只改一次纪律**: ★**零写板 · 零落真源表 · 零改真生成器 · 零外发 · 未替老板拍板** ★

---

## B1 · 结论摘要 (带数字)

### ★★① 臂 t 收工 = rc=124 (8h 超时) · 零产物 —— 但【它成功验证了机制】★★

| 项 | 读数 |
|---|---|
| 收工 | ★**rc=124** (★`timeout 28800` 掐的·★10:02:13 → 18:02:13★)· ★**没出板**· ★**零产物** (★`tmp/iss449/iss449f1g_trip020t/` 只有 `route.pid`★) |
| ★**rip-up 回收 (臂 r 对照)** ★ | ★**0 / 31** (★收尾★) + ★**0 / 35** (★第二轮★)★ |
| ★**rip-up 回收 (臂 t)** ★ | ★★**4 条逐条报出**★★: `CARRIER_BOARD_EN` · `CSI_D0_CK_P` · `CSI_D0_D0_P_SRC` · `CSI_D0_D1_P_SRC` ★★各「拆了 6 条线 ⇒ 重布成功」★★ |
| ★**那 4 条在臂 r 里是不是本来就能通** ★ | ★**逐条实读: 全是失败的** ⇒ `CARRIER_BOARD_EN` 臂 r `[PRIO] ok=False`; 其余 3 条臂 r `[PAIR] ok=False/False` ⇒ ⇒ ★★**刀真实有效, 不是"本来就能通"**★★ |
| 空转 | ★**日志 mtime 15:38:06 → 收工 18:02:13 = 2h24m 零输出** ★ |
| 卡在哪 | ★**臂 t 日志里【连 rip-up 汇总行都没有】(★臂 r 有「收尾:」「第二轮:」两行★)⇒ ⇒ 卡在【第一轮 rip-up 的循环体内部】** ★ |

### ★★② 空转根因 = A* 没有墙钟 deadline ★★

★**源码逐行读出**: ★`state/gen_pcb_routing.py` `ripup_and_reroute()` (L3603) ⇒ ★**每个失败网都要 `route_net()` 重布 = 一次完整 A*** ⇒ ★**而 `_astar_core()` 的退出只有两个: 「找到目标」或「`nexp > limit` 步数预算耗尽」(L1335-1337)⇒ ⇒ ★★**没有墙钟 deadline ⇒ 单网可无限膨胀地搜下去★★** ⇒ ★**⇒ 臂 t 救回 4 条后, 第 5 个网的 A* 吃掉了剩下 2h24m** ★

### ★★③ 下一刀: 臂 u = 臂 r 完整配方 + 只重排优先名单 (★干净单变量·★已起跑 PID 673989★)★★

★**臂 u vs 臂 r 的全部差异 (★脚本 diff 实读★)**: ★**只有 1 个实质变量 = 优先名单顺序** (★名单集合 40 项逐项相同·零新增零删除·已实算核过★) ⇒ ★**臂 r 的 `CONN_LIGHT:2.0:DOWN` 逃逸【完整继承】(★这正是臂 s 漏掉的那一步★)⇒ ⇒ ★★**⇒ 排序刀终于第一次被单独判**★★ ★

★**为什么这一刀没带 `PCB_RIPUP_ESC`**: ★**改 `state/gen_pcb_routing.py` = 碰「零改真生成器」红线** (★那不是 main 单方面能落的一刀·★要过 diff + 别人验★) ⇒ ⇒ ★**下一臂只能【不改源码】绕开它** ★

---

## B2 · 验收标准自评 (逐条 通过|不通过|未验)

| # | 判据 | 结论 | 依据 |
|---|---|---|---|
| 1 | 臂 t 收工 rc / 产物实况 | ✅**通过** | `logs/iss449/iss449f1g_trip020t/00_nohup.out` 逐字: `◀ 布线收工 rc=124 2026-12-07 18:02:13` + `❌ 没出板 ⇒ 如实记录`; `tmp/iss449/iss449f1g_trip020t/` 只有 `route.pid` |
| 2 | rip-up 回收 0 → 4 | ✅**通过** | 臂 t 日志 L139-142 逐条 `拆了 6 条线 ⇒ 重布成功`; 臂 r 日志 L139/L157 `重布成功 0 个` ×2 |
| 3 | 那 4 条在臂 r 里本来不通 | ✅**通过** | 逐条 grep 臂 r 日志: `CARRIER_BOARD_EN` `[PRIO] ok=False`; `CSI_D0_CK_P` / `CSI_D0_D0_P_SRC` / `CSI_D0_D1_P_SRC` `[PAIR] ok=False/False` |
| 4 | 空转时段实测 | ✅**通过** | `stat` 日志 mtime `2026-12-07 15:38:06` vs 收工 `18:02:13` ⇒ **2h24m 零输出** |
| 5 | 卡在 rip-up 循环体内 | ✅**通过** | 臂 t 日志**无**「收尾:」「第二轮:」汇总行; 臂 r **有** ⇒ 臂 t 未跑到循环结束 |
| 6 | 空转根因 = A* 无墙钟 deadline | ✅**通过** | 源码 `state/gen_pcb_routing.py`: `_astar_core()` L1335-1337 退出条件仅 `cur in goalset` / `nexp > limit`; `ripup_and_reroute()` L3603 每网一次 `route_net()` |
| 7 | 臂 u 是干净单变量 | ✅**通过** | 脚本 diff (归一化后) 全部差异 = case 行 + 3 个条件串 + escape 条件串 + **1 条名单顺序**; 名单集合与臂 r 逐项相同 (40/40, 零新增零删除) |
| 8 | 臂 u 两把刀都在位 | ✅**通过** | `logs/iss449/iss449f1g_trip020u/00_nohup.out` 回显: `★trip020r/u 变量: PCB_CONN_GND_ESCAPE 加 CONN_LIGHT:2.0:DOWN` + `★trip020u 唯一额外变量: 优先名单按【出脚敏感度】重排` |
| 9 | 臂 u 在跑 | ✅**通过** | `ps`: PID 673989 (setsid) + 674135 (timeout 28800) + 674136 (python3.11 **100% CPU**) |
| 10 | 板面零变化 | ✅**通过** | 起臂 u 前后 `md5sum` = `611b869e13518c3c023fb178f91a0075` · size 4940213 · mtime `2026-11-06 07:07:17.362193413` ⇒ **逐字节未动 (31 天)** |
| 11 | 真生成器零改动 | ✅**通过** | `state/gen_pcb_routing.py` 本轮**未编辑** (★只读不写★)⇒ 臂 u 用的是原版路由器 |

---

## B3 · 证据分级

- ★**[实测]** ★臂 t 收工 rc=124 · 零产物 · rip-up 回收 4 条 · 空转 2h24m · 卡点位置 (★日志 + `stat` + `ps` 逐行读★) ★
- ★**[实测]** ★那 4 条在臂 r 里全不通 (★逐条 grep 臂 r 日志★) ⇒ ⇒ **`PCB_RIPUP_ESC` 刀有效** ★
- ★**[实测]** ★A* 无墙钟 deadline (★源码 L1335-1337 + L3603 逐行读★) ★
- ★**[实测]** ★臂 u 单变量性 (★脚本 diff + 名单集合实算 + 运行时回显 三重坐实★) ★
- ★**[推算]** ★**"臂 u 的排序刀会好/会坏" ⇒ ★【未验】· ★必须等它出板才有终值** ★
- ★**[推算]** ★**"臂 t 若加 deadline 就能跑完" ⇒ ★【未验】· ★改源码那一步还没走 (★须先过 diff + 别人验★)★ ★

---

## B4 · 接口取值声明

- ★**本轮零接口变更** ⇒ ★**板侧 / 网表 / 脚表 / BOM / 真生成器 全部零改动** ★
- ★**臂 u 唯一变量**: ★`PCB_PRIORITY_NETS` 的**顺序** (★集合 40 项逐项与臂 r 相同·★零新增零删除★) ★
- ★**臂 u 继承臂 r**: ★`PCB_CONN_GND_ESCAPE="CONN_CAM:4.0;CONN_LIGHT:2.0:DOWN"` ★`PCB_PRIO_SPAN_SORT=0` ★`PCB_PAIR_BEFORE_PWR=0` ★29 网名前置 ★KPOS(AC 电容下移) ★`PCB_PAIR_RING_MIN=4` ★`PCB_W_MIN=0.20` ★
- ★**臂 u 【不带】**: ★`PCB_RIPUP_ESC` (★★零改真生成器红线·★另起一臂·★不混★★) ★

---

## B5 · 未决项与卡点

1. ★**臂 u 终值待收** (★≈2.5~3h 机时·★18:1x 起跑 ⇒ 约 20:45~21:15★) ⇒ ★**判据 = T1 必须布通 (臂 r = 15/21) · unc (臂 r = 29) · DRC (臂 r = 13) · 差分死腿 (臂 r = 6) · 硬清单不通 (臂 r = 6)** ★
2. ★**臂 t 的"跑完"那一刀 (★给 rip-up 加墙钟 deadline + 轮数上限 + 心跳日志★)还没落** ⇒ ★**它要改 `state/gen_pcb_routing.py` ⇒ ★**零改真生成器红线·★须走 diff + 别人验·★本轮不擅自改** ★ ⇒ ★**⇒ 下一臂若要跑 RIPUP_ESC, 得先把这道护栏走完** ★
3. ★**G1 判据口径 (★上轮已订正·★本轮沿用★)**: ★**不是「unc = 0」** (★12-03 21:4x 已按老板 12-01「A组3=C4」改写★) ⇒ ★**真判据 = ① DRC=0 ② 留证逐条给 `unconnected_nets` ③ 未连网 ⊆ C4 遗留清单 (24 行/23 网名) ④ 必须布通 21 条里不许有未连网** ⇒ ★**臂 r 当前: T1 15/21 · 未连网 28 网名 (清单外 21 个) · DRC 13** ★
4. ★**板框第一问 (甲/乙) 仍未答** ⇒ ★**老板侧最要紧的一句·★本轮不代拍** ★
5. ★**C4 那 45 行 `c4_disposition`** (★main 机械活·★挂起条件已全解除·★播报待办①★) ⇒ ★**本轮未做** (★本轮优先级 = 臂 t 判词 + 下一刀·★机械活下一轮做·★它不需要老板拍★) ★

---

## B6 · 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ★① 臂 t 收工实况 (rc=124 · 零产物) ★
tail -4 logs/iss449/iss449f1g_trip020t/00_nohup.out
ls tmp/iss449/iss449f1g_trip020t/          # ★只有 route.pid★

# ★② rip-up 0 → 4 (臂 r 对照) ★
grep -nE "\[RIPUP\]" logs/iss449/iss449f1g_trip020r/01_arm_route.log | tail -3
grep -nE "\[RIPUP\]" logs/iss449/iss449f1g_trip020t/01_arm_route.log | tail -5

# ★③ 那 4 条在臂 r 里全不通 (⇒ 刀真实有效) ★
for n in CARRIER_BOARD_EN CSI_D0_CK_P CSI_D0_D0_P_SRC CSI_D0_D1_P_SRC; do
  echo "-- $n --"; grep -E "($n)" logs/iss449/iss449f1g_trip020r/01_arm_route.log | head -2
done

# ★④ 空转时段 + 卡点 (臂 t 无 rip-up 汇总行) ★
stat -c '%y' logs/iss449/iss449f1g_trip020t/01_arm_route.log   # 15:38:06 vs 收工 18:02:13
grep -cE "收尾:|第二轮" logs/iss449/iss449f1g_trip020t/01_arm_route.log   # ★0★

# ★⑤ A* 无墙钟 deadline (源码) ★
sed -n '1332,1340p' state/gen_pcb_routing.py

# ★⑥ 臂 u 单变量 + 在跑 ★
diff <(sed 's/trip020u/trip020X/g' tmp/iss449/run_arm_trip020u.sh) \
     <(sed 's/trip020r/trip020X/g' tmp/iss449/run_arm_trip020r.sh)
ps -eo pid,etimes,pcpu,args | grep trip020u | grep -v grep

# ★⑦ 板三证未动 ★
md5sum HW/PCB/demo_mainboard.kicad_pcb   # 611b869e13518c3c023fb178f91a0075
stat -c '%s B %y' HW/PCB/demo_mainboard.kicad_pcb   # 4940213 B 2026-11-06 07:07:17
```

---

## 落盘清单

| 件 | 动作 |
|---|---|
| `state/LESSONS.md` | ★**追加 L-99** (★A* 需墙钟预算·★零产物的臂也要留机制级读数·★老前缀 md5 `a62c2a9329ee0f117116b5ac4077b8b6` 233,374 B 逐字节未变★) ★ |
| `state/.bak_LESSONS_20261207_1820_pre_l99.md` | ★备份 ★ |
| `state/ROUND_LOG_main_2026-12-07_1820_arm_t_verdict_and_arm_u.md` | ★本文件 ★ |
| `state/issue_log.yaml` | ★ISS-449 追加式注记 (★走 `state/issue_edit.py`·★其余条目逐字不变★) ★ |
| `state/dispatch_log.yaml` | ★追加 1 条 (★臂 u 派活★) ★ |
| `state/CURRENT_TASK.md` | ★追加 1 行 (★老行逐字保留★) ★ |
| `tmp/iss449/run_arm_trip020u.sh` | ★**新** (★臂 r 脚本副本 + 单变量·★按 L-93「每臂一个独立脚本副本, 落盘后不再动」★) ★ |

★**零写板 · 零落真源表 · 零改真生成器 · 零改闸 · 零外发 · 未替老板拍板 · 不改 PROJECT_TRACKER §0 · 未写别的 agent 的分片** ★
