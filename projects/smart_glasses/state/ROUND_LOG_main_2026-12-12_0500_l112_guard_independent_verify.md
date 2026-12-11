# ROUND_LOG · main · 2026-12-12 05:0x · L-112 复发守卫【独立复核】+ 真终板基线 + 抢板看门狗

> ★触发: cron `5bd48f25` 05:0x 独立复算 ⇒ 报「L-112 在臂 ad/ae 复发 · 『板那一趟已是一条命令』这句现在不成立」·并请 main 独立复核它改的地界 (执行器)
> ★落盘纪律: 追加式 · 老字节逐字不变 · 零写板 · 零落真源表 · 零改闸判据 · 零写别人的分片 · 零外发

## B1 · 结论摘要 (带数字)

1. ★**cron 的报法成立 ⇒ main 独立复核 PASS (四项全复现)**:
   ① ★**臂根 == 链板**: 臂 z 臂根 `final_clrfix_*.kicad_pcb` md5 `b71590c108d726613a943df99d0d9ba3` == `chain/final_chain.kicad_pcb` 同 md5 ⇒ ★**确实是 clrfix 之前的链板**; 真终板 `clrfix_final/final_clrfix_*.kicad_pcb` md5 `d6e12b3626ada0b730e0a02ba02100a1` ⇒ **两者不同** ✓
   ② ★**DRC 脱节复现**: pre-clrfix **15** 条违规 vs 真终板 **7** 条 ⇒ 与 L-112 历史真值「臂 z 报 15 · 真值 7」**逐字吻合** ✓
   ③ ★**根因定位 (main 独立读源码)**: `state/clrfix_iter.sh` L30 `cp -f "$BOARD" "$WORK"` ⇒ 它改的是 **$WORK 副本**, 不改 $FINAL; L73-75 才把真终板写到 `/tmp/_clrfix_${TAG}_final.kicad_pcb`; 而臂脚本 L369 `cp -f "$FINAL" "$CF"` ⇒ ★**臂根拷的是没被 clrfix 改过的 $FINAL** ✓ ⇒ ★**这与 cron 的结论一致, 且我把机制补全了 (它写了 $WORK 副本)** ✓
   ④ ★**守卫可用**: `tmp/iss449/selftest_final_board_guard.sh` ⇒ **4 用例 ALL PASS** · 真板 md5 前后同 `611b869e…` ✓ · 备份 `apply_final_board.sh.bak_20261212_0500_cron5bd48f25_preclrfix_guard` md5 `91f8765f72fd433d165657ab1168197a` ✓ (与 cron 报的 `91f8765f…` 一致) ✓
2. ★**我另验了 cron 没验的那一步 (rescue 的 DRC 那步会不会静默失败)**: ★**实跑 `state/kicad.sh pcb drc` 到 scratch ⇒ rc=0 · 写出 31,166 B json · 违规 7 · 未连网 30** ⇒ ★**不静默失败** ✓ ★(cron 的脚本那步是 `>/dev/null 2>&1` ⇒ 静默失败是它唯一的技术盲区, 我补验了)✓
3. ★**★建了【真终板基线】(★此前所有臂闸读数都是 pre-clrfix 口径 ⇒ 历史横比全部作废★)**: ★**臂 z 真终板** = T1 **15/21** · 未连网 **24** 网名 · 清单外 **19** · 死腿 **7** · 退铜 **3** (`EN_VIO` `SUPV_CT` `VBUS_DET`) · 落桶硬清单不通 **5** = `{CARRIER_BOARD_EN, CSI_D0_D3_P, I2C_B_SCL, LED_B, LED_G}` ⇒ ★**与 cron 独立算出的数逐字相同** ⇒ ★**集合A 5 条 == 臂 z 真终板落桶失败集, 优先刀打在靶上 (这一条成立)** ✓
   ⇒ ★**基线文件 (★新口径·★后面所有臂都跟它对拍★)**: `state/.verify/20261212_0430_main/gate_trip020z_truefinal.txt` + `rebucket_trip020z_truefinal.txt` + `drc_trip020z_truefinal.json` ★
4. ★**抢真终板看门狗已起 (PID 129471 · 05:00:14 起 · 轮询 45s · 上限 3h)**: ★**三重触发 (不许抢半成品)**: ① 该臂 python 已退出 ② 该臂 `run_arm_*.sh` 已退出 (★否则它自己的 `cp` 会把真终板覆盖回 pre-clrfix 板★) ③ `/tmp/_clrfix_<TAG>_final.kicad_pcb` 存在且 md5 连续两次读数一致 ⇒ ★**然后一条龙**: rescue 抢板 → 真终板 fresh DRC → 真终板闸读数 → C4 dry → `_judge_arm_two_criteria.py` 三套口径终判 (★基线 = 臂 z **真终板**★) ⇒ 产物落 `state/.verify/20261212_0430_main/judge_<TAG>_truefinal.txt` ★**⇒ 不用等我 07:05 才动手** ✓
5. ★**臂 ad/ae 进度 (main 自读)**: ad [PRIO] 38/56 · 净 +2 (修好 6 弄坏 4) · 集合A **5/5 全通**; ae 42/56 · 净 +1 · 集合A 轮 5/5 只通 1/5 ⇒ ★**「优先刀真在起作用」成立 (不是「还没轮到」造成的假象)** ✓

## B2 · 验收标准自评

| 判据 | 结果 | 证据 |
|---|---|---|
| cron 报的 L-112 复发 | 成立 | 臂根 md5 == 链板 md5 (逐字) |
| DRC 脱节 | 成立 | 15 vs 7 (与 L-112 历史真值吻合) |
| 根因 | 成立 + 补全 | `clrfix_iter.sh` L30 改 $WORK 副本 · L73-75 写 /tmp 真终板 · 臂脚本 L369 拷未改的 $FINAL |
| 守卫 fail-closed | 通过 | selftest 4/4 ALL PASS · 真板 md5 不变 |
| rescue 的 DRC 步不静默失败 | 通过 | 实跑 rc=0 · 违规 7 · 未连网 30 |
| 真终板基线 | 通过 | 臂 z 真终板 T1 15/21 · 未连网 24 · 落桶 5 · 与 cron 独立数逐字相同 |
| 抢板自动化 | 通过 | 看门狗在跑 (129471) + 三重触发 + 产物路径已定 |
| 板面零写 | 通过 | 板 `611b869e…` / 4,940,213 B / `2026-11-06 07:07:17` · 网表 `6aee500e…` 未动 |

## B3 · 证据分级

- [实测] 臂 z 三处 md5 (臂根 / 链板 / 真终板) · DRC 15 vs 7 · selftest 4/4 · rescue DRC 步 rc=0
- [实测] 臂 z 真终板闸读数: T1 15/21 · 未连网 24 · 清单外 19 · 死腿 7 · 退铜 3
- [实测] 臂 ad/ae 的 [PRIO] 逐条对拍 (net +2 / +1 · 集合A 5/5)
- [实测] 看门狗存活 + 日志首行
- [推算] 臂 ad/ae 收工时刻 (~06:20~07:10) ⇒ 抢板看门狗在收工后 1 分钟内触发
- [0数据] 臂 ad/ae 的真终板三套口径终值 (未收工 ⇒ 不许提前下判词)

## B4 · 接口取值声明

- 真终板解析器 (cron 新增, main 已复核): `tmp/iss449/resolve_final_board.sh <TAG> [--promote]` ⇒ 取值顺序 `/tmp/_clrfix_<TAG>_final.kicad_pcb` → `<臂>/clrfix_final/` → 臂根 (仅当 md5 ≠ 链板 md5) ⇒ 否则 **rc=3 fail-closed**
- 执行器守卫 (cron 加装, main 已复核): `tmp/iss449/apply_final_board.sh` 第 0 步 ⇒ 解析失败即 `exit 3` · 若真终板不在规范名则自动 promote
- 抢板后手: `tmp/iss449/rescue_true_final.sh <TAG>` ⇒ 抢板 + 真终板 fresh DRC + `gate_<TAG>_truefinal.txt` + C4 dry
- 判词器: `state/_judge_arm_two_criteria.py` (三套口径 + 总闸「落桶 5→0 且 T6 净 ≥ 0」· selftest 23/23)
- ★**基线口径换版**: ★**从此所有臂的闸读数一律用【真终板】口径** ⇒ ★此前 16 臂横比 (`--matrix`) 全部是 pre-clrfix 口径 ⇒ ★**那批横比数字只作历史参考, 不可再用于判词** ★

## B5 · 未决项与卡点

1. ★**臂 ad/ae 真终板终判未出** ⇒ 不许提前下判词 (看门狗会自动出 `judge_<TAG>_truefinal.txt`)
2. ★**历史横比口径作废** ⇒ 若要把 16 臂全部换成真终板口径, 需重跑各臂 clrfix 产物抢救 + 闸 + rebucket (★臂 z/q/r 的 clrfix_final/ 已在盘上·其余臂要另抢★) ⇒ ★**本轮不做 (机器时间优先给 ad/ae)·下一窗口决定** ★
3. ★**C4 45 行落表**仍被落桶 ABORT 卡住 (落桶 ≠ 0 ⇒ 不许落·不许悄悄降级)
4. ★**「板那一趟」唯一写板入口已加守卫** ⇒ 现在它**只可能**落真终板 ⇒ ★**但要真落板, 仍需先有落桶 = 0 的胜出臂** ★
5. ★**LED_G 几何 (hw-lead 的 (乙))** 降级为备份方案 (★臂 ad 的 [PRIO] 阶段 LED_G 已通★)

## B6 · 自证复现命令

```bash
cd /home/yuewuya/.openclaw/workspace/projects/smart_glasses
# ① L-112 复发 (臂根 == 链板 ≠ 真终板)
md5sum tmp/iss449/iss449f1g_trip020z/final_clrfix_*.kicad_pcb \
       tmp/iss449/iss449f1g_trip020z/chain/final_chain.kicad_pcb \
       tmp/iss449/iss449f1g_trip020z/clrfix_final/final_clrfix_*.kicad_pcb
# ② DRC 脱节 (15 vs 7)
python3 -c "import json;print(len(json.load(open('tmp/iss449/iss449f1g_trip020z/final_clrfix_iss449f1g_trip020z.kicad_pcb.drc.json'))['violations']))"
python3 -c "import json;print(len(json.load(open('tmp/iss449/iss449f1g_trip020z/clrfix_final/final_clrfix_iss449f1g_trip020z.kicad_pcb.drc.json'))['violations']))"
# ③ 根因 (clrfix 改的是副本)
sed -n '30p;73,75p' state/clrfix_iter.sh; sed -n '369p' tmp/iss449/run_arm_trip020ad.sh
# ④ 守卫 selftest
bash tmp/iss449/selftest_final_board_guard.sh 2>&1 | tail -3
# ⑤ 真终板基线
grep -E "通 [0-9]+ / 21|未连网 |清单外|死腿|退铜" state/.verify/20261212_0430_main/gate_trip020z_truefinal.txt | head -8
grep "硬清单里实测不通" state/.verify/20261212_0430_main/rebucket_trip020z_truefinal.txt
# ⑥ 抢板看门狗
pgrep -f watch_rescue_ad_ae.sh; tail -5 logs/iss449/watch_rescue_ade.log
# ⑦ 板面零写
md5sum HW/PCB/demo_mainboard.kicad_pcb HW/netlist_v1.csv HW/netlist_v1_pins.csv HW/BOM_v1.csv
```

★**本轮零写板 · 零落真源表 · 零改闸判据 · 零改既有页正文 · 零写别人的分片 · 零外发 · 未代老板拍板** ★
