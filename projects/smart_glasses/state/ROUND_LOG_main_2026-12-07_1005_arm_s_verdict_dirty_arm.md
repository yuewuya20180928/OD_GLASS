# ROUND_LOG · main · 2026-12-07 10:05 · ISS-449 臂 s 判决 + 下一刀

> ★**本轮性质**: ★**复核 10 分钟播报 job (5bd48f25) 的「臂 s 收工 + 下一步」卡片** ⇒ ★**核对终值 + 查下一刀** ★
> ★**板只改一次纪律**: ★**零写板 · 零落真源表 · 零外发 · 未替老板拍板** ★

---

## B1 · 结论摘要 (带数字)

### ★★① 臂 s 终值 = 播报说的那个数, 但【"排序刀无效"这个结论不成立】★★

| 臂 | 配方 (★逐行 diff 脚本坐实★) | unc | DRC | T1 必须布通 | 差分死腿 | 单边零铜 | 硬清单不通 |
|---|---|---|---|---|---|---|---|
| 臂 p | m + `PCB_PAIR_RING_MIN=4` | 35 | **10** | 18/21 | 8 | — | 8 |
| 臂 q | m + `PCB_GND_SHARE_ROW=1` | **29** | 22 | 15/21 | **6** | 6 对 | 6 |
| ★**臂 r**★ | ★m + `CONN_LIGHT:2.0:DOWN`★ | ★**29**★ | ★**13**★ | ★**15/21**★ | ★**6**★ | ★6 对★ | ★**6**★ |
| ★**臂 s**★ | ★**★丢了 `CONN_LIGHT` 逃逸★ + 排序重排**★ | 35 | 18 | 14/21 | 11 | 11 对 | 8 |

★**臂 s 相对臂 r = 两变量 (少一把刀 + 多一把刀) ⇒ ⇒ 它的终值不能单独归因给排序刀 ⇒ ⇒ ★★"排序刀无效"不成立★★** ★

### ★★② 播报的"下一步"有一处自相矛盾, 不能照抄 ★★

★**播报写**: "臂 s 反退 ⇒ 排序刀无效" + "下一步: ★**5 个型 A「异网铜压脚」先布即可**" ⇒ ★**这两句互相打脸**: ★**"型 A 用排序" = L-97 的处方 = 臂 s 干的正是这件事 ⇒ ⇒ 照抄 = 再跑一遍刚被宣称无效的实验** ★

### ★★③ 臂 r 的失败根因 = 48 个"真被堵死"脚, 排序和预算都治不了 ★★

★**臂 r 路由日志 [FAIL] 段逐字**: `布不动的脚 73 个 (其中 **A* 预算耗尽** 25 个 / **真被堵死 48** 个)` ★
★**臂 r 两轮 rip-up 逐字**: `尝试 31 个失败网 ⇒ **重布成功 0 个**` + `尝试 35 个失败网 ⇒ **重布成功 0 个**` ★
★**⇒ 根因 = 【rip-up 拆不到封死出脚走廊的那条铜】⇒ ⇒ 这正是源码里写好但【默认关】的 `PCB_RIPUP_ESC`** ★

### ★★④ 下一刀已起: 臂 t = 臂 r 配方 + `PCB_RIPUP_ESC=1` (★干净单变量·★零重复·★PID 634922·10:1x 起跑★)★★

---

## B2 · 验收标准自评 (逐条 通过|不通过|未验)

| # | 判据 | 结论 | 依据 |
|---|---|---|---|
| 1 | 臂 s 终值与播报一致 | ✅**通过** | 闸文件 `gate_iss449f1g_trip020s.txt`: T1 通 14/21 · T5 违规 18 条 · T11 死腿 11 条 · T6 未连网 31 网名; 日志 `00_nohup.out` `unc = 35` · `违规 = 10`(clrfix 循环) ⇒ 逐项命中 |
| 2 | 臂 s 是臂 r 的干净单变量 | ❌**不通过** | 脚本 `run_arm_trip020{s,r}.sh` 逐行 diff: 臂 s 第 176 行 `if [ "$V" = "trip020r" ]` ⇒ **条件里没有 trip020s** ⇒ 臂 s **没有** `CONN_LIGHT:2.0:DOWN` |
| 3 | 臂 s 日志侧交叉验证 | ✅**通过** | 臂 r `00_nohup.out` 第 5 行有 `PCB_CONN_GND_ESCAPE 加 CONN_LIGHT:2.0:DOWN`; 臂 s 第 5 行只有「优先名单按出脚敏感度重排」⇒ **臂 s 日志里一句 CONN_LIGHT 都没有** |
| 4 | 臂 r 失败根因是几何封死 | ✅**通过** | `logs/iss449/iss449f1g_trip020r/01_arm_route.log` L173 逐字: `布不动的脚 73 个 (其中 **A* 预算耗尽** 25 个 / 真被堵死 48 个)` |
| 5 | 臂 r 的 rip-up 是空转 | ✅**通过** | 同日志 L139 `收尾: 尝试 31 个失败网 ⇒ 重布成功 0 个` · L157 `第二轮: 尝试 35 个失败网 ⇒ 重布成功 0 个` |
| 6 | `PCB_RIPUP_ESC` 正是打这一刀的 env | ✅**通过** | `state/gen_pcb_routing.py` L489-497 注释逐字: 「旧 rip-up 只拆'起步格附近的铜' ⇒ 拆不到封死出脚走廊的那条 ⇒ 实测 19 个候选网 **一根线都没拆**」; L3628 `if not bl and RIPUP_ESC: bl = self._escape_blockers(...)` |
| 7 | 该 env 在 trip020 系列零重复 | ✅**通过** | 逐臂 grep `run_arm_trip020*.sh` 的 `PCB_RIPUP_ESC`: **仅臂 o 开了 `PCB_BUDGET_ESCALATE`**(别的 env)⇒ p/q/r/s 全未开过 |
| 8 | 臂 t 是干净单变量 | ✅**通过** | 脚本 diff (臂 t vs 臂 r, 归一化后) 只多: case 行 1 条 + 三个条件串各加 `|| [ "$V" = "trip020t" ]` + **一个 env 行 `export PCB_RIPUP_ESC=1`**; 臂 r 的 `CONN_LIGHT` 逃逸**已完整继承** |
| 9 | 臂 t 已在跑 | ✅**通过** | `ps` 实读: PID 634922 (setsid 脱离进程组) + 635064 (timeout 28800) + 635065 (python3.11 **100% CPU**) |
| 10 | 板面零变化 | ✅**通过** | 起臂前后 `md5sum HW/PCB/demo_mainboard.kicad_pcb` = `611b869e13518c3c023fb178f91a0075` · size 4940213 · mtime `2026-11-06 07:07:17.362193413` ⇒ **逐字节未动 (31 天)** |

---

## B3 · 证据分级

- ★**[实测]** ★臂 s/r 全部终值读数 (闸文件 + 路由日志 + `00_nohup.out` · 本机逐行实读) ★
- ★**[实测]** ★臂 s 丢 `CONN_LIGHT` 逃逸 (脚本逐行 diff + 两臂日志回显行双向坐实) ★
- ★**[实测]** ★臂 r 失败分布 25 预算 / 48 堵死 + rip-up 回收 0/31 与 0/35 (路由日志逐字) ★
- ★**[官方]** ★`PCB_RIPUP_ESC` 的语义与默认关闭状态 (源码 `state/gen_pcb_routing.py` 注释 + 代码路径) ★
- ★**[推算]** ★**"臂 s 的排序刀本身是否有害" ⇒ ★【未验】** ⇒ ★**臂 s = 两变量 ⇒ 排序刀单独的正负【至今没被单独测过】⇒ ⇒ 臂 t 跑完后仍需一条【臂 r + 排序重排 + CONN_LIGHT 逃逸】的干净臂才能给排序刀定论 (★那是【下一臂】, 不是本轮结论★)** ★

---

## B4 · 接口取值声明

- ★**本轮零接口变更** ⇒ ★**板侧 / 网表 / 脚表 / BOM 全部零改动** ★
- ★**臂 t 唯一新增 env**: ★`PCB_RIPUP_ESC=1` (★默认 0 ⇒ 逐位不变 ⇒ 老臂可复现★) ★
- ★**臂 t 继承臂 r 的**: ★`PCB_CONN_GND_ESCAPE="CONN_CAM:4.0;CONN_LIGHT:2.0:DOWN"` ★`PCB_PRIO_SPAN_SORT=0` ★`PCB_PRIORITY_NETS`(臂 r 原序) ★`PCB_PAIR_BEFORE_PWR=0` ★29 网名前置 ★KPOS(AC 电容下移) ★`PCB_PAIR_RING_MIN=4`★`PCB_W_MIN=0.20`★

---

## B5 · 未决项与卡点

1. ★**臂 t 终值待收** (★≈2.5~3h 机时 + 链 20min·★10:1x 起跑 ⇒ 约 12:40~13:10★) ⇒ ★**收工判据: ① rip-up 回收数 (★臂 r = 0/31 + 0/35·★本臂看它有没有 >0★) ② unc (臂 r = 29) ③ DRC (臂 r = 13) ④ T1 (臂 r = 15/21) ⑤ 差分死腿 (臂 r = 6)** ★
2. ★**排序刀仍未被单独判死** ⇒ ★**臂 t 之后若 rip-up 有效 ⇒ 下一臂 = 臂 t + 排序重排 (★干净单变量★)⇒ 才能给排序刀定论** ★
3. ★**G1 判据口径**: ★**`state/stage_gate.py` L265-305 实读** ⇒ ★**12-03 21:4x 已按老板 12-01 09:19「A组3 = C4」改写** ⇒ ★**G1 现在的布线判据【不是「unc = 0」】, 而是「① DRC=0 ② 留证逐条给出 `unconnected_nets` (fail-closed) ③ 未连网 ⊆ C4 遗留清单 (24 行/23 网名·老板已批) ④ C4 判必须布通的 21 条里不许出现未连网」** ⇒ ★**★⇒ 「unc 45→0」是【旧口径】(★MEMORY 待办③ 与 10 分钟播报卡片都还在用它·★本轮【不订正 MEMORY】(★MEMORY 由 job 整块重写·★属 main 地界·★下轮一并订★) ⇒ ★**⇒ 真正的离闸距离 = 「必须布通 21 条全通 + 未连网全落在 23 网名遗留清单内 + DRC=0」· ★臂 r 当前: T1 15/21 · 未连网 28 网名(清单外 21 个) · DRC 13** ★
4. ★**板框第一问 (甲/乙) 仍未答** ⇒ ★**老板侧最要紧的一句·★本轮不代拍** ★

---

## B6 · 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ★① 臂 s 终值 (逐项命中播报) ★
sed -n '105,120p' tmp/iss449/iss449f1g_trip020s/gate_iss449f1g_trip020s.txt
grep -nE "unc = |违规 = " logs/iss449/iss449f1g_trip020s/00_nohup.out | tail -4

# ★② 臂 s 丢了 CONN_LIGHT 逃逸 (本轮最硬的一条) ★
diff <(sed 's/trip020r/trip020X/g' tmp/iss449/run_arm_trip020r.sh) \
     <(sed 's/trip020s/trip020X/g' tmp/iss449/run_arm_trip020s.sh) | grep -A3 CONN_GND_ESCAPE
head -6 logs/iss449/iss449f1g_trip020s/00_nohup.out   # ★无 CONN_LIGHT 行★
head -6 logs/iss449/iss449f1g_trip020r/00_nohup.out   # ★有 CONN_LIGHT 行★

# ★③ 臂 r 失败根因 + rip-up 空转 ★
grep -nE "布不动的脚|RIPUP" logs/iss449/iss449f1g_trip020r/01_arm_route.log | tail -6

# ★④ 源码注释 (正解就在注释里·默认关) ★
sed -n '489,497p' state/gen_pcb_routing.py

# ★⑤ 臂 t 在跑 + 单变量核对 ★
ps -eo pid,etimes,pcpu,args | grep trip020t | grep -v grep
diff <(sed 's/trip020t/trip020X/g' tmp/iss449/run_arm_trip020t.sh) \
     <(sed 's/trip020r/trip020X/g' tmp/iss449/run_arm_trip020r.sh)

# ★⑥ 板三证未动 ★
md5sum HW/PCB/demo_mainboard.kicad_pcb   # 611b869e13518c3c023fb178f91a0075
stat -c '%s B %y' HW/PCB/demo_mainboard.kicad_pcb   # 4940213 B 2026-11-06 07:07:17
```

---

## 落盘清单

| 件 | 动作 |
|---|---|
| `state/LESSONS.md` | ★**追加 L-98** (★老前缀 md5 `a62c2a9329ee0f117116b5ac4077b8b6` 233,374 B 逐字节未变·★全文 238,249 B★) ★ |
| `state/.bak_LESSONS_20261207_1002_pre_l98.md` | ★备份 ★ |
| `state/ROUND_LOG_main_2026-12-07_1005_arm_s_verdict_dirty_arm.md` | ★本文件 ★ |
| `state/issue_log.yaml` | ★ISS-449 追加式注记 (★走 `state/issue_edit.py`·★其余条目逐字不变★) ★ |
| `state/dispatch_log.yaml` | ★追加 1 条 (★臂 t 派活记录★) ★ |
| `state/CURRENT_TASK.md` | ★追加 1 行 (★老行逐字保留★) ★ |
| `tmp/iss449/run_arm_trip020t.sh` | ★**新** (★臂 r 脚本副本 + 单变量·★按 L-93「每个臂一个独立脚本副本, 落盘后不再动」★) ★ |
| `tmp/iss449/iss449f1g_trip020t/` + `logs/iss449/iss449f1g_trip020t/` | ★臂 t 产物目录 ★ |

★**零写板 · 零落真源表 · 零外发 · 零改既有闸判据 · 零改既有页面正文 · 未替老板拍板 · 不改 PROJECT_TRACKER §0 · 未写别的 agent 的分片** ★
