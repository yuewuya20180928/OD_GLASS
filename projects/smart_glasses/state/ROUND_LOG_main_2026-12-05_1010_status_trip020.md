# ★ ROUND LOG · main 本机实跑 · 「发板条件」体检 (2026-12-05 09:53~10:10) ★

> ★**这一轮 = 老板 09:53 问「当前进展如何了, 是否满足发板条件」⇒ 本机实跑体检 + 起一条新臂★**
> ★**结论: 不满足发板条件** (G1 仍开 + 4 道红线) ⇒ 详见 B1 ★

---

## B1 · 结论摘要 (★全部 [实测] · 本机实跑 2026-12-05 09:53~10:01★)

### ① 官方板三证 = **30 天逐字节未动**
```
md5sum HW/PCB/demo_mainboard.kicad_pcb  ⇒ 611b869e13518c3c023fb178f91a0075
stat -c '%s %y'                        ⇒ 4940213 2026-11-06 07:07:17.362193413 +0800
```
⇒ ★**「板只改一次」纪律保持中 · G1 未开前不许投板** ★

### ② 官方板 fresh DRC (★main 实跑 `state/kicad.sh pcb drc`★)
`state/.verify/official_drc.json` ⇒ **违规 0 · 未连网 45** (★同 11-06 那版一致 ⇒ 板面本身没退化★)

### ③ 阶段门 + 独立闸 (★实跑★)
- `python3 state/stage_gate.py` ⇒ **当前 G1 原理图/PCB 定稿, 还差 1 项** = 布线留证 (`unconnected_nets`)
- `python3 state/gate_check.py` ⇒ rc=0 · Q1 18/18 · Q7 10/10 · 缺口 3 条 (都是「306/74/176 条需求等另一总工」)
- `python3 HW/check_netlist_selfconsistency.py --expect-resolved` ⇒ **rc=1** · 4 条未落表:
  R3 (`U_EN_SW` Value 还是脚级功能串) / R4 (D− 侧无 ESD) / R4 (`D_ESD_USB_D` 仍 2 焊盘) / R9 (ESD 距 `J_USB_C` 47.99mm > 3.0mm)
- `python3 state/chain_gate.py` ⇒ **2 个环节红** ⇒ 下游产物不许用:
  ③ PCB 准入红 (板是 11-06 旧网表的板 · 网表 480 vs 板 482 个 (ref,焊盘)→net 绑定) · ⑤ 投产包准入红 (Gerber 比原理图旧 ⇒ 现在的投产包是旧板的)

### ④ ★昨晚沙盒臂 F1b 的板 (★main 本轮实测 ★修正了「00:15 交卷页」的读数★)
`tmp/iss449/iss449f1b_final_base/iss449f1b_final_base.kicad_pcb` (03:26 布完, 板↔网表 100% 一致 186 器件/837 焊盘)
- fresh DRC (裸板, `state/.verify/f1b_drc.json`) ⇒ **违规 212** = 199 `track_width` + 10 `clearance` + 2 `track_dangling` + 1 `silk_over_copper`; 未连网 **44** (38 网名)
- ★**199 条 track_width 的根因 = 单参数**: 路由器 `PCB_W_MIN=0.15` ⇒ 309 段 0.15mm 走线 ⇒ 项目规则 `min_track_width=0.2` ⇒ 全红
  ⇒ ★**臂链自己的做法是把板规则改成 0.15 再判绿 (L-86)** ⇒ **等于放宽判据让产物过关** ⇒ main 不认
  ⇒ ★**官方板对照**: 18092 段走线宽度分布 0.25×17627 / 0.5×303 / 0.2×116 / 0.3×46 ⇒ **全部 ≥0.2** ⇒ 官方板口径 = 0.2mm
  ⇒ ★**FAB 口径**: JLCPCB 1oz 多层 推荐 0.20mm / 绝对下限 0.15mm ⇒ **0.2 是推荐值, 官方板也是 0.2** ⇒ ⇒ ★**裁定: 本项目板规则维持 0.2mm, 不许放宽** ★
- ★**10 条 clearance 的净距差 = 0.0010~0.0370mm** (0.1634 / 0.1899 / 0.1937 / 0.1962 / 0.1990 vs 需 0.2000) ⇒ 属可机修 (clrfix 链有现成工具)
- ★**C4 实测分桶 (main 已批口径 · 12-01 09:19) 实跑** (`state/_apply_20261205_0010_main_c4_rebucket_measured.py --dry`):
  必须布通 **23 行实测通** / 45 行内实测不通 → 遗留 **22 行** / 45 行之外未连网 → 补登记 **17 个** / 原遗留本板已通 → 划掉 **10 个**
  ⇒ 新遗留 38 网名 vs 未连网 38 网名 ⇒ **清单外 0 · 栏内 0 ⇒ 布线项按 C4 口径能过** (★不是必须归零★)

### ⑤ ★本轮新起一条臂 `iss449f1g_trip020` (★沙盒 · 零写官方板★)
脚本 `tmp/iss449/run_arm_trip020.sh` (★由 `run_arm_final2.sh` 派生 · `bash -n` 通过★)
变量 = ①落表投影网表 (`netlist_batch/netlist_v1.csv` · `PCB_TRIP_TRUTH`) ②板面批 1 内容 (`gen_pcb_netlist_board_batch.py`) ③**`PCB_W_MIN=0.20`** (★不放宽★) ④收尾把 `m_TrackMinWidth` 设 **0.20** (★不是 0.15★) ⑤收尾加 C4 分桶读数
布局底 = D2 快照 (同 F1b) · RESERVE md5 `1950683f…` · 旋钮组 = D2 组 ⇒ **与 F1b 严格可比**
起跑 10:08 · PID 357087 (99.9% CPU) · 输出 `tmp/iss449/iss449f1g_trip020/` · 日志 `logs/iss449/iss449f1g_trip020/01_arm_route.log`

### ⑥ ★派活 (★先落盘再 spawn★ · ISS-449 本来就是 fixing/owner=main ⇒ 无撞车窗口★)
`hw-lead` 子会话 `agent:hw-lead:subagent:5efcb07c-…` · taskName `iss449_batch1`
任务 = 交卷 **板面批 1 的 8 条** (`B08/B11/B13/B14/B16+B36/B20/B33/B37`) → **`tmp/iss449/boardtrip/BATCH1_READY.md`** (★这个文件至今不存在 ⇒ watcher 空转了 9 小时★)
★**边界**: 零写官方板 / 零落真源表 / 零改闸判据 / 零改 C4 桶值 / 零外发 / 零代拍 ★

### ⑦ 顺带查实 (★cron 侧★)
- `775d9893` (推进器) / `fb67af40` (队列派活) 仍 **disabled** (老板 11-30「先暂停」)
- 仍 enable 的 5 个 cron **最近全在报错**: `5bd48f25` 播报 (1) / `ebbb9be3` 巡检 (1) / `8669436c` 速报 (2) / `13699a48` GitHub 同步 (2) / `ba77b4ca` 周窗口 (4) ⇒ 共同错因 = `session file changed while embedded prompt lock was released` + timeout ⇒ ★**老板手机上看状态的那条链现在半瘫** ★
- `tmp/iss449/watcher_final2.sh` 进程还活着 (PID 295600) 但只会刷「log 静默 N 分钟」⇒ 已无信息量

---

## B2 · 验收标准自评 (★本轮自己跑的★)
| 验收线 | 判定 |
|---|---|
| 官方板三证逐字节未变 | **通过** |
| 官方板 fresh DRC 实跑 (0 / 45) | **通过** |
| stage_gate / gate_check / check_netlist_selfconsistency / chain_gate 四闸实跑读数 | **通过** |
| F1b 臂 fresh DRC 实跑 + 违规类型分类 + 根因定位 | **通过** (★根因 = 单参数 W_MIN 0.15 vs 项目规则 0.2★) |
| C4 实测分桶实跑 (23/22/17/10) | **通过** (★未连网 38 ⊆ 遗留 38 ⇒ 清单外 0★) |
| 官方板 vs 沙盒臂线宽口径对拍 (0.2 vs 0.15) | **通过** (★官方板 18092 段全 ≥0.2★) |
| 新臂脚本 `bash -n` + `--dry` 环境快照 | **通过** |
| 新臂起跑 (PID 357087 在跑) | **通过** (★产出未到 ⇒ 判「在跑」不算「跑通」★) |
| 派活落盘 (ISS-449 fixing/owner=main → 无撞车) | **通过** |

## B3 · 证据分级
- [实测] 全部板/表指纹 · 四个闸 rc · DRC json (212/44 与 0/45) · C4 分桶读数 · 官方板 18092 段宽度分布 · 新臂 PID/env
- [官方] JLCPCB 1oz 多层 PCB capabilities (推荐 0.20mm / 绝对下限 0.15mm)
- [推算] 0.2mm 线宽下可布通 (依据: 官方板本身就是 0.2 布出来的 · 同引擎 `gen_pcb_routing.py` 注释「W=0.20 与 W=0.15 全部物理可行」)
- [0数据] 本轮新臂的实际 DRC 读数 (臂在跑 ⇒ 尚无)

## B4 · 接口取值声明
本轮 **零落表 / 零写板 / 零改闸** ⇒ 真源表与官方板零变动
下一批接线 = 板面批 1 交卷 → 新臂读数 → 胜出臂一次落真表 + 真板 (同批) → C4 分桶 → 四闸 → Gerber/投产包

## B5 · 未决项与卡点
1. ★**新臂读数未知** ⇒ 0.2mm 线宽下的 DRC/unc 仍是待验 (臂 3~4 小时机时)
2. ★**板面批 1 的 8 条内容/落位** = 唯一硬卡点 (hw-lead 在交卷)
3. ★**G1a-4 的 4 条** (R3/R4×2/R9) 必须随那一趟同批落
4. ★**C4 口径已批但「分级放行 ⇒ 投板时看得见哪几条没布」** ⇒ 遗留清单的功能影响表要给老板过目
5. ★**5 个 cron 在报错** ⇒ 状态推送链半瘫 (★通道问题归老板扫码那类, 不归我乱修★)
6. ★**21 条拍板项**: `state/board_decision_reply_mapper.py` 列 21 行 (含 2 组重复 key + 3 条已用别的 key 答掉的) ⇒ **实质未答 ≈ 14 条**; 其中卡「板那一趟」的 = 0 (老板 12-02 09:47 甲 / 12-03 01:43 A组 / 12-03 23:51 7 条 都已落表) ⇒ **不卡投板**

## B6 · 自证复现命令
```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
md5sum HW/PCB/demo_mainboard.kicad_pcb; stat -c '%s %y' HW/PCB/demo_mainboard.kicad_pcb
md5sum HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv state/gen_pcb_netlist_board.py
bash state/kicad.sh pcb drc --output state/.verify/official_drc.json --severity-error --severity-warning --format json HW/PCB/demo_mainboard.kicad_pcb
python3 state/stage_gate.py 2>&1 | grep -E "当前在|还差|G1a"
python3 state/gate_check.py 2>&1 | tail -8
python3 HW/check_netlist_selfconsistency.py --expect-resolved
python3 state/chain_gate.py 2>&1 | tail -12
bash state/kicad.sh pcb drc --output state/.verify/f1b_drc.json --severity-error --severity-warning --format json tmp/iss449/iss449f1b_final_base/iss449f1b_final_base.kicad_pcb
python3 state/_apply_20261205_0010_main_c4_rebucket_measured.py --board tmp/iss449/iss449f1b_final_base/iss449f1b_final_base.kicad_pcb --drc state/.verify/f1b_drc.json --dry
tail -5 logs/iss449/iss449f1g_trip020/01_arm_route.log
```
