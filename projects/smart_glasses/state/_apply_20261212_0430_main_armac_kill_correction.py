#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ 2026-12-12 04:3x main · 臂 ac 提前停机【自我翻案】 + 臂 ad/ae 起跑 留证落盘 ★
  写盘纪律: 全部【追加式】(老字节逐字不变) · 只碰 main 自己的三个文件 + 一个新 round log
  零写板 · 零落真源表 · 零改闸判据 · 零改既有页面正文 · 零写别人的分片 · 零外发
"""
import hashlib
import os

PROJ = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
os.chdir(PROJ)


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def append(path, text, must_grow=True):
    before_size = os.path.getsize(path)
    before_md5 = md5(path)
    with open(path, "a", encoding="utf-8") as f:
        f.write(text)
    after_size = os.path.getsize(path)
    # ★老前缀逐字不变的硬证据: 前 before_size 字节的 md5 必须与写前一致★
    with open(path, "rb") as f:
        head = f.read(before_size)
    prefix_same = hashlib.md5(head).hexdigest() == before_md5
    print("写:", path, "| %d -> %d B | 老前缀逐字不变=%s" % (before_size, after_size, prefix_same))
    assert prefix_same, "老前缀被改 ⇒ 停手"
    return before_size, after_size


# ───────────────────────────── ① LESSONS.md · L-127 ─────────────────────────────
L127 = """
## ★★L-127 (★2026-12-12 04:3x main · ★★★【停机前必须先证「这条臂本来会不会出板」—— ★本轮我把自己的臂 ac 在 45 分钟时杀了, 而它本来 ~2h40m 就能出板★★】★★★ + 【不许用【别的臂】的失败形状外推【这条臂】的命运】★★)★★
★**自曝: 这条错在 main 自己 (★亲手下的 `kill -TERM`★), 不怪环境 · 不怪工具 · 不怪 agent** ★
★★**① 事实 (★本机实测·逐字★)**: 臂 ac `iss449f1g_trip020ac` 03:11:08 起跑 → **04:00:58 被 `kill -TERM`** (★main 自己下的·有意停机★) ⇒ `timeout` rc=143 ⇒ 臂脚本走「❌ 没出板 ⇒ exit 2」⇒ 三 PID 全退 ⇒ `[SAVE]` **0 行** · 零板 ⇒ 存活 **49m50s** (★原硬截止 11:11★)
★★**② 我当时给的三条停机理由里, 第②条是错的 (★错在【外推】★)**:
   ★我当时写: 「轮1 rip-up 无候选上限 (`gen_pcb_routing.py` L4954) ⇒ 第一落盘点 L4968 (MIPI 后) 不可达 ⇒ 收工也拿不到落桶 dry / T1 / T6 终判词 ⇒ 继续 = 纯烧墙钟」
   ★★**反证 (★本机实测·日志逐行★)**: ★**臂 z / 臂 q / 臂 r 三臂走【完全同一条代码路径】(★L4952-4957 轮1 → L4968 `[SAVE]`★)·全部跑完了轮1 并落到 `[SAVE]`** ★
     · 臂 z 日志 L138 `  [RIPUP] 收尾: 尝试 24 个失败网 ⇒ 重布成功 0 个` ⇒ L139 `  [SAVE] 阶段性 commit: 4159 个图元 (MIPI 后)` ★
     · 臂 q 日志 L140/L141 同型 (4212 图元) · 臂 r 日志 L139/L140 同型 (4104 图元) ★
     · 机时: ★臂 z 10:42:55→13:32:26 = **2h49m31s** · 臂 q 02:15:21→04:57:14 = **2h41m53s** · 臂 r 02:15:21→04:55:10 = **2h39m49s** ★
   ⇒ ★★**⇒ 臂 ac 被杀在 49m50s (★[PRIO] 阶段刚跑完·日志 98 行@03:56★) ⇒ 它离 `[SAVE]` 还差 ~2 小时 ⇒ ★它本来会出板★ ⇒ ★★**我的第②条理由是假的** ★★
★★**③ 这条错误推断的根因 (★比错本身更值钱★)**: ★**我把【带 `PCB_RIPUP_ESC=1` 的臂 t / 臂 ab】的失败形状 (★每网 42min ⇒ 21h ⇒ 墙钟必然超 ⇒ `[SAVE]` 0 行★), 外推成了【不带 ESC 的臂 ac】的命运** ★ ⇒ ★★**两个臂的差别不在「轮1 有没有上限」, 而在【轮1 里那一刀贵不贵】(★ESC = 拆异网铜重走 ⇒ 42min/网; 非 ESC = 常规 rip-up ⇒ 几秒/网·实测「重布成功 0 个」⇒ 整轮几乎不花钱★)★★ ⇒ ★**我拿"贵的臂"的成本模型去套"便宜的臂"★**
★★**④ 铁律 (★本条可机械执行★)】**: ★**判「这条臂会不会出板」不许用【别的臂】的失败形状外推 ⇒ 必须去读【同一条代码路径】上【已经成功出过板】的臂的日志, 逐段对齐到行号 + 机时; 并且【停机】之前必须先算出「它离最近的落盘点还差多少机时」★** ⇒ ★**判据源 = 【同配方历史臂的 [SAVE] 行位置 + 机时】, 不许是【印象】或【别的臂的 rc】★**
★★**⑤ 同条铁律的第二面 (★判停机不许只看 rc★)】**: ★**rc=143 = 【我杀的】≠ 【它跑不动】★ ⇒ ★**任何「臂为什么死」的结论, 必须先分清【谁杀的】★ (★本轮: 04:08 journal 实读 `kill -TERM python ⇒ timeout rc=143` ⇒ 凶手 = main 自己·★不是墙钟/不是 OOM/不是外部杀手★)**
★★**⑥ 顺带留证 (★本轮实跑出来的三个新数★)**: ★**落桶口径 (★硬清单 29 网·`state/_apply_20261205_0010_main_c4_rebucket_measured.py --dry` 实跑★)**: 臂 z = **5** (`CARRIER_BOARD_EN` `CSI_D0_D3_P` `I2C_B_SCL` `LED_B` `LED_G`) · 臂 q = **6** · 臂 r = **6** · ★**官方板 = 18** (★官方板自己 T1 0/21·未连网 43 网名·清单外 20 ⇒ ★官方板在布线维度比【所有臂】都差 ⇒ 「拿官方板当布线底」这条路已被数据否掉★)★ ⇒ ★**★集合A 5 条 = 臂 z 的落桶失败集【逐字相同】⇒ 集合A 是【落桶口径】的靶子, 不是【T1 口径】的靶子 (★两套判据的可见网名集合不同 ⇒ L-124/L-126 同族★)★★ ⇒ ★**臂 ac 的 [PRIO] 阶段其实已把落桶从 5 打到 2 (★集合A 里 3 条修好: `CSI_D0_D3_P`/`LED_B`/`CARRIER_BOARD_EN`; 剩 `I2C_B_SCL`(预算型) + `LED_G`(0.4mm pitch 几何型)★)⇒ 【落桶 5→0】在配方层面【不是死结】★★**
"""

# ───────────────────────────── ② CURRENT_TASK.md ─────────────────────────────
CT = """
★★【本 job · main (webchat 会话 · 由 5bd48f25 播报触发) · 2026-12-12 04:3x · task_name main_iss449_armac_kill_correction_arm_ad_ae★★】★★ ★**① 【臂 ac 的「死因未定位」已定位 = ★★main 自己 04:00:57 的 `kill -TERM`★★ (★journal 实读 `kill -TERM python ⇒ timeout rc=143` ⇒ 凶手 = main·★不是墙钟/不是 OOM/不是外部杀手★) ⇒ ★**播报里那条「非墙钟非 OOM · 死因未定位」到此结案**★ ★**② 【★但我自己的停机理由②是错的★ ⇒ 已自我翻案 (★L-127★)**: ★**臂 z/q/r 三臂走同一条代码路径都在 ~2h40m 落了 `[SAVE]` ⇒ 臂 ac 在 49m50s 时【离落盘点还差 ~2h】⇒ ★它本来会出板★ ⇒ ★**我杀早了 ⇒ ★这次停机是「我把别人的臂按错误的模型提前砍掉」的一次自曝, 不是环境问题★★ ★**③ 【新起两臂 (配方合并臂·机器不再空转)】**: ★**臂 ad** = acdown 底 + 臂 z 旋钮 (GND_ESC_FIX + CONN_LIGHT:2.0:DOWN) + PAIR_RING_MIN=4 + **GND_SHARE_ROW=1** + **集合A 提到最前** + **PCB_BUDGET_ESCALATE=1** (PID 120382) · ★**臂 ae** = 臂 ad − 集合A 次序 − 预算刀 (★保持臂 z 的名单次序·PID 120662) ★ ⇒ ★**两臂互相仍可 A/B (恰好 2 个变量差) ⇒ 起跑 04:15·setsid·timeout 28800(8h)⇒ 预计收工 ~07:05·收工判词走 `state/_judge_arm_two_criteria.py` (★落桶 5→0 且 T6 净 ≥ 0★)★** ★**④ 【本轮新读数 (★全本机实跑★)】**: ★**落桶口径**: 臂 z = **5** · 臂 q = **6** · 臂 r = **6** · **官方板 = 18** (★官方板 T1 0/21 ⇒ 「官方板当布线底」这条路被数据否掉★) · ★**T6 口径全臂横比** (`--matrix tmp/iss449`): ★**16 臂无一 T6 净 > 0** (最好 = 臂 z 净 0 / 臂 aa·q 各 −2) ⇒ ★**顺序类刀到顶 ⇒ 下一把刀必须是【几何】(LED_G 0.4mm pitch) 而非【次序】★★ ★**⑤ 【臂 ac 其实已把落桶从 5 打到 2】** (★集合A 里 3 条修好: `CSI_D0_D3_P`/`LED_B`/`CARRIER_BOARD_EN`; 剩 `I2C_B_SCL` = 预算型 + `LED_G` = 几何型★) ⇒ ★**落桶 5→0 在配方层面不是死结 ⇒ 臂 ad 带预算刀专打 `I2C_B_SCL`; `LED_G` 等 hw-lead 的几何方案 ⇒ 落进「臂 af」★★ ★**⑥ 【hw-lead 已 steer (★口径订正 + 边界收紧★)】**: ★**它的 (甲)【轮1 上限】重新定位 = 【时间节省器】不是【出板钥匙】**(★依据 = 上面 z/q/r 的 [SAVE] 行位置与机时★) ⇒ ★**硬要求: 只许 env 门控默认关 + 交卷写清改前改后 md5 (`cc758508ea9dcd6be79a8645aeae770f`)·不许改 `part_pos_trip020k_acdown.txt` (★臂 ad/ae 正引用它★)·板面零写·只写 hw.yaml★★ ★**⑦ 【板面零写】**: 板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / mtime `2026-11-06 07:07:17` (★36 天·G1 仍开·不许投板★) · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` 全未动 ⇒ ★**落盘 3 件**: `state/LESSONS.md` (+L-127) · 本行 · `state/ROUND_LOG_main_2026-12-12_0430_armac_kill_correction.md` ⇒ ★**零写板 · 零落真源表 · 零改闸判据 · 零改既有页正文 · 零写别人的分片 · 零外发 · 未代老板拍板** ★
"""

# ───────────────────────────── ③ 臂 ac 终判词 · 追加订正 ─────────────────────────────
VERDICT = """
━━ ★★★ 订正 (★2026-12-12 04:3x main · ★★上面 §⑦ 第 2 条理由是错的★★) ★★★ ━━
★**停机经过**: 04:00:57 main 自己下 `kill -TERM` (★journal 实读: `kill -TERM python ⇒ timeout rc=143`★) ⇒ ★**凶手 = main 自己·有意停机·不是墙钟/不是 OOM/不是外部杀手** ⇒ ★**播报里的「死因未定位」到此结案** ★
★★**被订正的那一条**: ★**「轮1 rip-up 无候选上限 ⇒ 第一落盘点 L4968 不可达 ⇒ 零板必然」= ★错的★** ★
   ★**反证 (★本机实测·同一条代码路径★)**: ★**臂 z / 臂 q / 臂 r 都跑完轮1 并落到 `[SAVE]`** (★臂 z 日志 L138 `  [RIPUP] 收尾: 尝试 24 个失败网 ⇒ 重布成功 0 个` ⇒ L139 `  [SAVE] 阶段性 commit: 4159 个图元 (MIPI 后)`★; 臂 q L140/L141; 臂 r L139/L140) ★
   ★**机时**: 臂 z **2h49m31s** · 臂 q **2h41m53s** · 臂 r **2h39m49s** ⇒ ★**臂 ac 被杀在 49m50s ⇒ 离 `[SAVE]` 还差 ~2 小时 ⇒ ★它本来会出板★** ★
   ★**错因**: ★**把【带 `PCB_RIPUP_ESC=1` 的臂 t / 臂 ab】的失败形状 (42min/网 ⇒ 21h) 外推成了【不带 ESC 的臂 ac】的命运 ⇒ ★实际差别在【轮1 里那一刀贵不贵】, 不在【轮1 有没有上限】★** ★
★★**其余各条仍成立**: ① [PRIO] 阶段已 100% 完成 (56/56) ⇒ 排序刀 (集合A 提到最前) 在 [PRIO] 阶段 = **修好 5 弄坏 10 净 −5 ⇒ 判负** (★这条不变★) · ⑥ 零板 (★本臂确实零板·但原因是【被杀早了】而不是【出不了板】★) ★
★★**本条订正的用处**: ★**下一臂 ad = 同一配方 + 集合A + 预算刀 + ring4 + SHARE_ROW + CONN_LIGHT 逃逸 ⇒ 目标 = 【落桶 5→0】(臂 ac 已把它打到 2) 而非【出板】(出板本就会发生)★** ★
"""

append("state/LESSONS.md", L127)
append("state/CURRENT_TASK.md", CT)
append("state/.verify/20261212_0300_main/armac_final_verdict_0400.txt", VERDICT)

# ───────────────────────────── ④ 新 round log (B1~B6) ─────────────────────────────
LOG = """# ROUND_LOG · main · 2026-12-12 04:3x · 臂 ac 提前停机自我翻案 + 配方合并臂 ad/ae 起跑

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
  grep -n "RIPUP\\] 收尾\\|SAVE\\] 阶段性 commit" logs/iss449/iss449f1g_$a/01_arm_route.log | head -4
  grep -E "▶ 起跑|◀ 布线收工" logs/iss449/iss449f1g_$a/00_nohup.out
done
# ③ 落桶四组读数
for a in trip020z trip020q trip020r; do
  python3 state/_apply_20261205_0010_main_c4_rebucket_measured.py \\
    --board tmp/iss449/iss449f1g_$a/final_clrfix_iss449f1g_$a.kicad_pcb \\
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
"""

with open("state/ROUND_LOG_main_2026-12-12_0430_armac_kill_correction.md", "w", encoding="utf-8") as f:
    f.write(LOG)
print("写: state/ROUND_LOG_main_2026-12-12_0430_armac_kill_correction.md",
      os.path.getsize("state/ROUND_LOG_main_2026-12-12_0430_armac_kill_correction.md"), "B (新文件)")
