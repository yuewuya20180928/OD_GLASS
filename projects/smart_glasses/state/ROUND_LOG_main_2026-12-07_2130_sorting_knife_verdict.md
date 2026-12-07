# ROUND_LOG · main · 2026-12-07 21:30 · ISS-449 排序刀判决 + 两处订正

> ★**本轮性质**: ★**臂 u 的干净单变量读数 ⇒ 「排序刀」终判 + 过时待办订正 + 下一刀定案** ★
> ★**板只改一次纪律**: ★**零写板 · 零落真源表 · 零改真生成器 · 零外发 · 未替老板拍板** ★

---

## B1 · 结论摘要 (带数字)

### ★★① 排序刀终判 = 【负收益】(不是"无效") ★★

★**臂 u = 臂 r 完整配方 (★含 `CONN_LIGHT:2.0:DOWN`·★臂 s 漏掉的就是这把★) + 只把优先名单按出脚敏感度重排** ⇒ ★★**干净单变量 (★名单集合 40 项逐项相同·零新增零删除·脚本 diff + 运行时回显三重坐实★)⇒ ⇒ 排序刀【第一次被单独判】★★ ★

| 差分段读数 (22 对) | 臂 r | 臂 u | Δ |
|---|---|---|---|
| ★**全通对数** ★ | ★**9 / 22**★ | ★**6 / 22**★ | ★**−3**★ |
| ★**单边(死腿)对数** ★ | ★**3**★ | ★**7**★ | ★**+4**★ |
| ★**净变化 (变好 − 变坏)** ★ | — | ★**4 − 5**★ | ★★**−1 对**★★ |

- ★**变好 4 对**: `CSI_D0_CK_P` (F/F→T/F) · `CSI_D0_D3_P` (F/F→T/F) · ★**`DSI_D0_D1_P_SRC` (F/F→T/T·唯一一对变全通)**★ · `DSI_D0_D2_P_SRC` (F/F→T/F) ★
- ★**变坏 5 对**: `CSI_D0_D2_P_SRC` (T/T→F/F) · `CSI_D0_D3_P_SRC` (T/T→F/F) · `DSI_D0_CK_P_SRC` (T/T→T/F) · `DSI_D0_D0_P_SRC` (T/F→F/F) · `DSI_D0_D2_P` (T/T→T/F) ★
- ★**★机理**: ★**排序 = 零和的走廊分配 ⇒ 把 7 个难网提到最前 ⇒ 它们多占走廊 ⇒ 而它们自己也没通成 ⇒ ⇒ 代价由【本来能通的网】承担 ⇒ ⇒ 净负** ★

⇒ ★★**⇒ L-97 的「型 A 用排序可解」已被实测判死 (★测了·负收益·不是"没测"★)★★** ★
⇒ ★**型 A 的正解只剩两条: 【几何让位】与【出脚走廊感知 rip-up (★臂 t 已证实有效★)】** ★

### ★★② 两处订正 (★播报清单里的两条是过时的★)★★

| # | 播报待办 | 实读结论 |
|---|---|---|
| ① | "C4 那 45 行 `c4_disposition` 机械落表 (挂起条件已全解除·不需再拍)" | ★★**已落完, 12-03 20:39 就落了** ★★ (`c4_disposition_landing_45.json` 45 行 = **21 必须布通 + 24 进遗留清单**; `c4_legacy_list_45.json` 24 行) ⇒ ★**`stage_gate` 已在消费它 (★读不到会报「读不到一致的 C4 基准」·实读 0 处★)** ⇒ ⇒ ★**这条待办【不存在】** ★ |
| ③ | "布线 unc 45→0" | ★★**旧口径** ★★ (★12-03 21:4x 已按老板 12-01 09:19「A组3=C4」改写★) ⇒ ★**真判据 = ① DRC=0 ② 留证逐条给 `unconnected_nets` (fail-closed) ③ 未连网 ⊆ C4 遗留清单 (23 网名) ④ 必须布通 21 条里不许有未连网** ★ |

### ★★③ 臂 u 静默的位置 ≠ 臂 t ⇒ 同一根因的两个入口 ★★

- ★**臂 t 卡在【收尾 rip-up 循环体内】(★日志无 rip-up 汇总行★)· 臂 u 卡在【PAIR-LAST 末尾换边段】(★已出 6 行「换边没赢」·臂 r 同段 4 对+汇总★)★ ★
- ★**⇒ 两处都是「差分对重布 / rip-up 重布」这同一个动作 ⇒ ⇒ ★★A* 无墙钟 deadline 这个洞, 在两个入口都会踩到★★** ★
- ★**⇒ ⇒ 修必须按【根因】修进 A* 本体, 不能加在某个调用点★ ⇒ ⇒ 但那要改 `state/gen_pcb_routing.py` ⇒ ⇒ ★**零改真生成器红线·★须走 diff + 别人验·★main 不擅自改★** ★

---

## B2 · 验收标准自评 (逐条 通过|不通过|未验)

| # | 判据 | 结论 | 依据 |
|---|---|---|---|
| 1 | 臂 u 是干净单变量 | ✅**通过** | 脚本 diff (归一化后) 唯一实质变量 = 名单顺序; 名单集合与臂 r **40/40 逐项相同·零新增零删除** (实算核过); `00_nohup.out` 回显两把刀都在位 |
| 2 | 排序刀净效果 | ✅**通过** | 逐对读臂 r / 臂 u 的 `[PAIR]` 行: 全通 9→6 · 死腿 3→7 · 变好 4 · 变坏 5 ⇒ **净 −1** |
| 3 | 变好/变坏名单 | ✅**通过** | 4 对变好 + 5 对变坏逐条点名 (见 B1) · 唯一变全通 = `DSI_D0_D1_P_SRC` |
| 4 | C4 45 行已落完 | ✅**通过** | `c4_disposition_landing_45.json` (12-03 20:39, 45 行 = 21/24) + `c4_legacy_list_45.json` (24 行) + `stage_gate` 实读 **0 处**「读不到一致的 C4 基准」 |
| 5 | G1 判据不是 unc=0 | ✅**通过** | `state/stage_gate.py` L265-305 逐行读; 当前 G1 缺口实读 = 「布线留证缺 `unconnected_nets`」 |
| 6 | 臂 u 卡点位置 | ✅**通过** | 臂 u 日志末 = `[PAIR-LAST] DSI_D0_D2_P_SRC` (第 6 行); 臂 r 同段 4 对 + 「末尾换边成功 0 对」汇总 ⇒ 差 1-2 对 |
| 7 | 两处卡点同根因 | ✅**通过** | 源码: 臂 t 入口 = `ripup_and_reroute()` L3603; 臂 u 入口 = `PAIR_SWAP_LAST` 段 L4899+ ⇒ 两者最终都走 `route_net()` → `_astar_core()` (★退出只有「找到目标」/「`nexp > limit`」★) |
| 8 | 板面零变化 | ✅**通过** | 本轮 `md5sum` = `611b869e13518c3c023fb178f91a0075` · 4,940,213 B · `2026-11-06 07:07:17` ⇒ **31 天逐字节未动** |
| 9 | 真生成器零改动 | ✅**通过** | `state/gen_pcb_routing.py` md5 `cc758508ea9dcd6be79a8645aeae770f` · `gen_pcb_netlist_board.py` md5 `e6e7e0b36003f0a129170f5172b1381a` ⇒ 本轮**未编辑** |
| 10 | 下一刀已定案 | ✅**通过** | 下一刀 = **臂 r 配方 + `PCB_RIPUP_ESC=1` + 墙钟预算** ⇒ ★**墙钟预算须改 `state/gen_pcb_routing.py` ⇒ 零改真生成器红线 ⇒ 须走 diff + 别人验·★main 本轮不擅自改★** |

---

## B3 · 证据分级

- ★**[实测]** ★排序刀的全部读数 (★22 对逐对读臂 r / 臂 u 的 `[PAIR]` 行★) ★
- ★**[实测]** ★C4 45 行落表实况 (★两个 JSON + `stage_gate` 消费实读★) ★
- ★**[实测]** ★臂 u 卡点位置 + 与臂 t 卡点不同 (★日志行 + 源码行号★) ★
- ★**[实测]** ★板三证 + 真生成器两处 md5 未动 ★
- ★**[推算]** ★**"臂 u 最终终值 (unc / DRC / T1)" ⇒ ★【未验】· ★臂 u 仍在跑 (★还剩约 5h timeout 余量·★已过 PAIR-LAST 6 行·差 1-2 对★)⇒ ★**让它跑完拿完整读数, 不半途判死**★ ★
- ★**[推算]** ★**"墙钟预算修完就能跑完" ⇒ ★【未验】· ★那一步还没落 (★须先过 diff + 别人验★)★ ★

---

## B4 · 接口取值声明

- ★**本轮零接口变更** ⇒ ★**板侧 / 网表 / 脚表 / BOM / 真生成器 全部零改动** ★
- ★**臂 u 相对臂 r 的唯一变量**: ★`PCB_PRIORITY_NETS` 的**顺序** (★集合 40 项逐项相同★) ★
- ★**下一刀待定变量**: ★`PCB_RIPUP_ESC=1` (★臂 t 已证实有效·★回收 0→4★) + ★**墙钟预算 (★须先改真生成器·★走流程★)★** ★

---

## B5 · 未决项与卡点

1. ★**臂 u 仍在跑** (★PID 673989·★已跑 ~3h·★timeout 还剩 ~5h·★已静默 34 分钟但卡在 PAIR-LAST 段·差 1-2 对就出终值★) ⇒ ★**处置: 让它跑完拿完整读数·★不半途 kill (★半途 kill = 又一次零产物·★白烧 3h 机时★)** ★
2. ★**墙钟预算 (★根因修法★)**: ★**改 `state/gen_pcb_routing.py` = 零改真生成器红线 ⇒ 须走 diff + 别人验 ⇒ ★本轮不擅自改** ★ ⇒ ★**下一臂的前置条件就是这个** ★
3. ★**C4 那 45 行** ⇒ ★**已落完 (12-03)·★播报待办①【已过时】⇒ ★本轮订正, 不重做** ★
4. ★**G1 判据口径** ⇒ ★**沿用 12-03 改写后的 C4 分级放行口径·★不是 unc=0** ⇒ ★**臂 r 当前: T1 15/21 · 未连网 28 网名 (清单外 21 个) · DRC 13** ★
5. ★**板框第一问 (甲/乙) 仍未答** ⇒ ★**老板侧最要紧的一句·★本轮不代拍** ★
6. ★**V-2 网表侧落表** (★ESD 改 3 脚 + `TPD2EUSB30DRTR`★) ⇒ ★**随「板那一趟」同批·★不许单独先落 (★网表写 3 脚而板仍 2 脚 = 中间态⇒ 违「板只改一次」★)** ★

---

## B6 · 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses

# ★① 排序刀净效果 (全通 9→6 · 死腿 3→7 · 净 −1) ★
python3 - <<'PY'
import re
def pairs(p):
    d={}
    for ln in open(p,encoding="utf-8"):
        m=re.match(r"\s*\[PAIR\]\s+(\S+)\s+/\s+(\S+)\s+ok=(\w+)/(\w+)", ln)
        if m: d[m.group(1)]=(m.group(3),m.group(4))
    return d
r=pairs("logs/iss449/iss449f1g_trip020r/01_arm_route.log")
u=pairs("logs/iss449/iss449f1g_trip020u/01_arm_route.log")
full=lambda d:sum(1 for v in d.values() if v==("True","True"))
half=lambda d:sum(1 for v in d.values() if v[0]!=v[1])
print(f"全通 臂r {full(r)}/22 → 臂u {full(u)}/22 ; 死腿 臂r {half(r)} → 臂u {half(u)}")
PY

# ★② C4 45 行已落完 (播报待办①过时) ★
python3 -c "
import json
d=json.load(open('logs/iss428/c4_disposition_landing_45.json'))
import collections
print(collections.Counter(r['disposition'] for r in d['rows']))"

# ★③ G1 判据不是 unc=0 ★
sed -n '265,270p' state/stage_gate.py

# ★④ 两个卡点同根因 (A* 无墙钟 deadline) ★
sed -n '1332,1340p' state/gen_pcb_routing.py     # ★_astar_core 退出条件★
sed -n '4899,4903p' state/gen_pcb_routing.py     # ★PAIR-LAST 段★
grep -n "def ripup_and_reroute" state/gen_pcb_routing.py   # ★臂 t 卡在这★

# ★⑤ 板三证 + 真生成器 md5 未动 ★
md5sum HW/PCB/demo_mainboard.kicad_pcb state/gen_pcb_routing.py state/gen_pcb_netlist_board.py

# ★⑥ 臂 u 还在跑 ★
ps -eo pid,etimes,pcpu,args | grep trip020u | grep -v grep
tail -3 logs/iss449/iss449f1g_trip020u/01_arm_route.log
```

---

## 落盘清单

| 件 | 动作 |
|---|---|
| `state/LESSONS.md` | ★**追加 L-100** (★判定刀的正负看净变化 + 零和资源上的优先级刀默认负收益 + 播报待办也要实读复核·★老前缀 md5 `a62c2a9329ee0f117116b5ac4077b8b6` 233,374 B 逐字节未变★) ★ |
| `state/.bak_LESSONS_20261207_2130_pre_l100.md` | ★备份 ★ |
| `state/ROUND_LOG_main_2026-12-07_2130_sorting_knife_verdict.md` | ★本文件 ★ |
| `state/issue_log.yaml` | ★ISS-449 追加式注记 (★走 `state/issue_edit.py`·★其余条目逐字不变★) ★ |
| `state/dispatch_log.yaml` | ★追加 1 条 ★ |
| `state/CURRENT_TASK.md` | ★追加 1 行 (★老行逐字保留★) ★ |

★**零写板 · 零落真源表 · 零改真生成器 · 零改闸 · 零外发 · 未替老板拍板 · 不改 PROJECT_TRACKER §0 · 未写别的 agent 的分片** ★
