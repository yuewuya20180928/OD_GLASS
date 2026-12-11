# ROUND_LOG · main · 2026-12-12 04:3x · 臂 ac 提前停机自我翻案 + 配方合并臂 ad/ae 起跑

> ★项目: ARS45 智能眼镜 · ISS-449「板那一趟」· main / moli
> ★触发: cron `5bd48f25` 进展播报 (04:00) ⇒ 播报里写「臂 ac 被 SIGTERM 杀掉 · 死因未定位」⇒ 本轮把它结案 + 续做
> ★落盘纪律: 追加式 · 老字节逐字不变 · 零写板 · 零落真源表 · 零改闸判据 · 零写别人的分片 · 零外发 · 未代老板拍板

## B1 · 结论摘要 (带数字)

1. ★**臂 ac 的「死因未定位」已结案**: 凶手 = ★**main 自己 04:00:57 的 `kill -TERM`** (journal 实读 `kill -TERM python ⇒ timeout rc=143`) ⇒ ★**不是墙钟 / 不是 OOM / 不是外部杀手** ⇒ rc=143 是我主动停机的结果。
2. ★★**但我的停机理由②被自己的数据推翻** (L-127): ★**臂 z / 臂 q / 臂 r 走同一条代码路径 (L4952-4957 轮1 → L4968 `[SAVE]`) 全部跑完轮1 并出板**, 机时 **2h49m31s / 2h41m53s / 2h39m49s** ⇒ ★**臂 ac 被杀在 49m50s ⇒ 它本来会出板 ⇒ ★我杀早了** ★
3. ★**机器不再空转**: ★**臂 ad (PID 120382) + 臂 ae (PID 120662) 已起跑** (04:15 · setsid · timeout 28800) ⇒ ★**配方合并臂**: ad = acdown + 臂 z 旋钮 + ring4 + `GND_SHARE_ROW=1` + 集合A 提到最前 + `PCB_BUDGET_ESCALATE=1`; ae = 同一底但**去掉集合A 次序与预算刀** ⇒ ★**两臂恰好 2 个变量差 ⇒ 互为 A/B** ★
4. ★**落桶口径新读数 (本机实跑 `--dry`)**: 臂 z = **5** (`CARRIER_BOARD_EN` `CSI_D0_D3_P` `I2C_B_SCL` `LED_B` `LED_G`) · 臂 q = **6** · 臂 r = **6** · ★**官方板 = 18** (T1 0/21 · 未连网 43 网名) ⇒ ★**「拿官方板当布线底」被数据否掉** ★
5. ★**臂 ac 其实已把落桶从 5 打到 2** (集合A 里 3 条修好) ⇒ ★**「落桶 5→0」不是死结** ⇒ 臂 ad 带预算刀专打 `I2C_B_SCL`; `LED_G` (0.4mm pitch 几何型) 等 hw-lead 方案 ⇒ 进「臂 af」 ★
6. ★**T6 口径横比**: 16 臂无一净 > 0 (最好 = 臂 z 净 0) ⇒ ★**顺序类刀已到顶 ⇒ 下一把刀必须几何** ★

## B2 · 验收标准自评

| 判据 | 结果 | 证据 |
|---|---|---|
| 臂 ac 死因定位 | 通过 | `journalctl` 04:08:39 实读 `kill -TERM python ⇒ timeout rc=143` ⇒ main 自杀 |
| 停机理由复核 | 不通过 → 已订正 | 臂 z/q/r 日志 `[SAVE]` 行位置 + 机时 ⇒ 「零板必然」被推翻 (L-127) |
| 机器不空转 | 通过 | `ps` 实读 ad/ae 各 3 PID, 各 ~99% CPU; 旧重复进程已 kill |
| 新臂变量真生效 | 通过 | 两臂 `00_nohup.out` 运行时回显逐行含 acdown 底 / CONN_LIGHT:DOWN / ring 4 / GND_ESC_FIX / 集合A 次序 / SHARE_ROW / BUDGET_ESCALATE |
| 两臂可 A/B | 通过 | 两臂差 = 集合A 次序 + 预算刀, 共 2 个变量 |
| 落桶读数 | 通过 | 臂 z/q/r/官方板 4 次 `--dry` 实跑 |
| 板面零写 | 通过 | 板 md5 `611b869e…` / 4,940,213 B / mtime `2026-11-06 07:07:17` 未动; 网表/脚表/BOM md5 未动 |
| 闸判据未改 | 通过 | 本轮只读 `state/_judge_arm_two_criteria.py` (`--matrix`/`--selftest` 23/23 ALL TESTS PASS) |
| hw-lead 口径对齐 | 通过 | 已 steer: (甲) 重新定位 = 时间节省器 + env 门控默认关 + md5 留证; (乙) 不许改布局表 (臂 ad/ae 正引用) |

## B3 · 证据分级

- [实测] 臂 ac rc=143 / 停机时刻 / 凶手 = main (`journalctl` 实读)
- [实测] 臂 z/q/r 的 `[SAVE]` 行位置与总机时 (日志逐行实读)
- [实测] 落桶 4 组读数 (z=5 / q=6 / r=6 / 官方板=18, `--dry` 实跑)
- [实测] T6 口径 16 臂横比 (`--matrix` 实跑, selftest 23/23)
- [实测] 臂 ad/ae 起跑 PID + 运行时回显
- [推算] 臂 ad 预计收工 ~07:05 (按 z/q/r 的 2h40m~2h50m + 8h 墙钟)
- [0数据] 臂 ad/ae 的落桶/T1/T6 终值 (未收工 ⇒ 不许提前下判词)

## B4 · 接口取值声明

- 判据器: `state/_judge_arm_two_criteria.py` (★main 自建 · 零写板 · 纯读+解析★) ⇒ 三套口径 (a) 落桶 29 网 (b) T1 21 行 (c) T6 未连网全名单 + 总闸「落桶 5→0 且 T6 净 ≥ 0」
- 落桶源: `state/_apply_20261205_0010_main_c4_rebucket_measured.py --dry` (★硬清单 29 网 = 老板 2026-12-06 拍板甲★)
- 臂配方底本: `tmp/iss449/run_arm_trip020ac.sh` ⇒ 新副本 `run_arm_trip020ad.sh` / `run_arm_trip020ae.sh` (★L-93: 一臂一副本·落盘后不再动★)
- 布局底: `tmp/iss449/boardtrip/part_pos_trip020k_acdown.txt` (★臂 ad/ae 正在引用 ⇒ 任何人此刻不许改★)
- 路由器源码: `state/gen_pcb_routing.py` md5 `cc758508ea9dcd6be79a8645aeae770f` (★mtime 2026-12-06 21:13 ⇒ 本轮零改源码★)

## B5 · 未决项与卡点

1. ★**臂 ad/ae 终值未出** ⇒ ★**不许提前下判词** (★L-113 同族: 判词只认收工读数★) ⇒ 收工后跑 `python3 state/_judge_arm_two_criteria.py --gate <gate_臂>.txt --rebucket <rebucket_臂>.txt --base-gate <gate_臂z>.txt --base-rebucket <rebucket_臂z>.txt`
2. ★**`LED_G` 是几何型 (0.4mm pitch BTB 邻脚互挤) ⇒ 顺序刀救不了** ⇒ ★**等 hw-lead 的 (乙) 方案 ⇒ 落进「臂 af」** ★
3. ★**C4 那 45 行 `c4_disposition` 落表仍被落桶 ABORT 卡住** (★落桶 ≠ 0 ⇒ 不许落·不许悄悄降级★) ⇒ ★**落桶读数本轮已补齐 (z=5/q=6/r=6/官方板=18) ⇒ 落表仍未解禁** ★
4. ★**「板那一趟」本体** (位号改名 + B-1~B-8 板侧同步 + 布局修正 + 布线 + Gerber/投产包重出) 仍等布线达标 ⇒ ★**同趟做完铁律不变** ★
5. ★**老板待拍板面** 本轮零变化 (★未代拍★)

## B6 · 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
# ① 臂 ac 的死因 = main 自杀 (journal 实读)
journalctl --since "2026-12-12 04:00" --until "2026-12-12 04:15" | grep -i "kill -TERM"
# ② 「零板必然」被推翻: 臂 z/q/r 的 [SAVE] 行 + 机时
for a in trip020z trip020q trip020r; do
  grep -n "RIPUP\] 收尾\|SAVE\] 阶段性 commit" logs/iss449/iss449f1g_$a/01_arm_route.log | head -4
  grep -E "▶ 起跑|◀ 布线收工" logs/iss449/iss449f1g_$a/00_nohup.out
done
# ③ 落桶四组读数
for a in trip020z trip020q trip020r; do
  python3 state/_apply_20261205_0010_main_c4_rebucket_measured.py \
    --board tmp/iss449/iss449f1g_$a/final_clrfix_iss449f1g_$a.kicad_pcb \
    --drc  tmp/iss449/iss449f1g_$a/final_clrfix_iss449f1g_$a.kicad_pcb.drc.json --dry 2>&1 | grep "硬清单里实测不通"
done
# ④ T6 口径 16 臂横比 (含 23/23 selftest)
python3 state/_judge_arm_two_criteria.py --selftest
python3 state/_judge_arm_two_criteria.py --matrix tmp/iss449
# ⑤ 新臂在飞 + 变量真生效
ps -eo pid,etime,cmd | grep trip020a[de] | grep -v grep
grep -E "配方合并臂|唯一变量|BUDGET_ESCALATE" logs/iss449/iss449f1g_trip020ad/00_nohup.out
# ⑥ 板面零写
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
```

★**本轮零写板 · 零落真源表 · 零改闸判据 · 零改既有页正文 · 零写别人的分片 · 零外发 · 未代老板拍板 · 不改 PROJECT_TRACKER §0** ★
