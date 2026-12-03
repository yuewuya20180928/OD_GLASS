#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 02:0x~02:1x · main (boss webchat lane) · 第 0 步 (O1/O2 修事实) 已完成 · 落文档★★

落四件 (★全部追加式·老字一字未删★):
  ① `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md` 追加 §2ter (★给老板看的: 第 0 步已完成 + 更省的一点 + 仍等那 7 条★)
  ② `state/BOARD_TRIP_WORKPACKET_2026-12-03.md` 追加 §G-7 (★工程版记录★)
  ③ 新建 `state/ROUND_LOG_main_2026-12-04_0205_boardtrip_step0_o1_o2.md`
  ④ 追加工作区记忆 `memory/2026-12-04.md` §6

★**边界**: 零写板 · 零落表 (三张真源表未动) · 零改闸判据 (★只改了一个闸的 selftest 夹具★) · 零外发
"""

import hashlib
import io
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
WS = os.path.abspath(os.path.join(PROJ, "..", ".."))
PAGE = os.path.join(PROJ, "state", "BOARD_TRIP_LAST_DECISIONS_2026-12-04.md")
WP = os.path.join(PROJ, "state", "BOARD_TRIP_WORKPACKET_2026-12-03.md")
RLOG = os.path.join(PROJ, "state", "ROUND_LOG_main_2026-12-04_0205_boardtrip_step0_o1_o2.md")
MEM = os.path.join(WS, "memory", "2026-12-04.md")
LESSONS = os.path.join(PROJ, "state", "LESSONS.md")
BOARD = os.path.join(PROJ, "HW", "PCB", "demo_mainboard.kicad_pcb")
TS = time.strftime("%Y%m%d_%H%M%S")
PID = os.getpid()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def atomic_write(path, text):
    d = os.path.dirname(path)
    tmp = os.path.join(d, ".tmp_%s_%d_%s" % (os.path.basename(path), PID, TS))
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


PAGE_ADD = """

---

## ★★§2ter · ★★【★2026-12-04 02:0x · ★★第 0 步 (O1/O2) 已完成 —— 而且比原先说的更省: 闸的判据一个字都不用改★★】★★

★**★原先我在这页写的是「三道闸的期望文本同批修」⇒ ★★本轮实跑后: 那是多虑了——三道闸的【判据侧】探针全是「要求页里出现这些 OPN 串」, 改完事实后那些串一个都不少 ⇒ 判据侧【零改动】★★** ★
★**⇒ 只动了 5 个地方 (★其中 4 个是「事实」, 1 个是「哈希指针」★)** ★

| ★**#** ★ | ★**文件** ★ | ★**改了什么** ★ | ★**性质** ★ |
|---|---|---|---|
| ★**1** ★ | ★`state/_iss277_build_preflight.py` (★生成器 = 板侧项全集页的【产生点】★) ★ | ★**B40 的 action**: ★`U_BATPROT = TPS3808G01DBVR` ⇒ 改成 `U_BATPROT = BQ2970` (★DSE/WSON-6·1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V−★) · `U_SUPV` 补回 `TPS3808G01DBVR` (★SOT-23-6/DBV·1=RESET/2=GND/3=MR/4=CT/5=SENSE/6=VDD★) · `Q1/Q2` 补 `VSON-CLIP (DQG) 8 脚 + 中心散热 EP` · **B42 的 title/action/criterion/blocked_by**: ★pad 目标从 `pad2=G/pad3=S/pad4=G/pad5-8=D` ⇒ 改成 `pad1-3=源极(S)侧 · pad4=栅极(G)侧 · pad5-8+中心EP=漏极(D)侧` (★依据 `CSD16406Q3` = 1=S/2=S/3=S/4=G/5..8=D + EP=D★) · 并注明 `BQ2970` 是 `U_BATPROT` 的料·不在 B42 ★ | ★**事实订正 (产生点)★** ★ |
| ★**2** ★ | ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` (★页 = 生成器产物·★不能手改·★) ★ | ★**重跑生成器重出** ⇒ 页与生成器仍同源 (★钉板闸 `check_preflight_regen_idempotent.py` rc=0·重跑零差异★) ★ | ★**产物 (自动带出)★** ★ |
| ★**3** ★ | ★`HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ⑫ ★ | ★**同一个错的 pad 目标** (★`pad2=G/pad3=S/pad4=G/pad5-8=D`★) ⇒ 同批订正 ⇒ **★执行者照抄的那一行也不错了★** ★ | ★**事实订正 (执行面)★** ★ |
| ★**4** ★ | ★`HW/check_onepass_veto_to_boardside_gap.py` ★ | ★**只改它的 `--selftest` 夹具里那两行同源错误** (★842/846 行·假页面里的假 action 文本★) ⇒ **★判据侧 (`probe_tokens` / `boardside_action` / 绑定表) 一行未动** ★ ⇒ diff 可查: 该文件只有这 2 行变化 ★ | ★**夹具订正 (按 L-47: 只改夹具·判据方向不动)★** ★ |
| ★**5** ★ | ★`MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` ★ | ★**B42 登记的 `bound_sha1` 重登** (`e70beb23…` ⇒ `a22aa2c8…`) ⇒ ★**`status` / `reason` / `evidence` 一个字未动** ★ (★新哈希用闸自己的 `bound_sha1()` 函数算·零手写哈希★) ★ | ★**哈希指针同步 (真值同步·非落表)★** ★ |

★**★第 5 件是被动触发的 (★值得你知道·★这是那道闸的设计意图★)★★**: ★**MECH A 闸的 T6 = 「板侧改了标题/来源单 ⇒ 那条登记自动过期 ⇒ 判红 (强制复审)」** ⇒ ★**我改了 B42 的标题 ⇒ 那条登记的哈希就过期了 ⇒ 当场判红** ⇒ ★**⇒ 复审三项 (★① 登记 substance = `exempt` 不变 (BAT_GATE 在 MECH 域 0 命中 ⇒ 结构侧零判据过期) · ② evidence 仍成立 · ③ B40 的哈希没变 ⇒ 不动它★) ⇒ 重登指针** ★
★**★⇒ 现在页上与作业包上写的, 就是官网真值 (★TI SLPS202B / BQ2970 / TPS7A20 / TPS3808G01 原厂读数★) ⇒ ★**照着做 ⇒ `U_BATPROT` 不会画成别人的脚号 · `Q1`/`Q2` 不会把栅极接回源极**★★ ★

★**★闸的前后逐条对比 (★9 道 onepass 闸 + 3 道主门禁★)★★**: ★**基线 rc / selftest rc 与改后【逐条相同】** ★
- ★`check_onepass_preflight_coverage` 0/0 · `check_onepass_boardside_universe_delta` 0/1 (★★selftest rc=1 是【既有】状态·基线就 1·本轮未恶化也未改善·已登记为待办★) · `check_onepass_boardside_mech_delta` 0/0 (★中间一度翻红 1 ⇒ 那是第 5 件的哈希过期 ⇒ 重登后回 0·已留证★) · `check_onepass_veto_to_boardside_gap` 0/0 · `check_onepass_patch_landing_gate` 0/0 · `check_onepass_commit_order` 0/0 · `check_preflight_regen_idempotent` 0/0 · `check_iss354_mfg_closure` 0/0 · `check_onepass_boardside_action_spec` 0/0★ ★
- ★主门禁: ★`merge.py` rc=0 · `gate_check.py` rc=0 (★Q1 18/18★) · `check_boss_decision_onepager_closure.py` rc=0 (★T1 覆盖 7/7★) · `advance.py --json` decisions=7 · `issue_check.py` rc=1 (★24 条老账·零新增★) · `stage_gate.py` rc=1 (★G1 仍开·正确红★)★ ★
★**★板 + 三张真源表: 跑前跑后逐字节未动** ★: ★**板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B · 网表 `6aee500e60ba0732f83a9cf557ba90ab` · 脚表 `9174309df1ec9411ac8e8d9e80ee386a` · BOM `5b9993992405904a60ac96a020b375d8`** ★

★**★⇒ 第 0 步已完 ⇒ 那一趟的顺序从「落表侧」开始 (★不用再先修页了★) · 但【仍然等那 7 条】—— ★第 0 步修的是「照抄会抄错」, 不是「谁来拍」★★ ★
"""

WP_ADD = """

### ★★§G-7 · ★★【★2026-12-04 02:0x~02:1x · ★★第 0 步 (O1/O2) 已完成: 修在产生点, 闸的判据零改动★★】★★

★**本段 = §G-4 那一步的执行记录 (★追加式·★老字一字未删★)★**

★**★先订正 §G-4 的一处说法 (★我原先写「三道闸的期望文本同批改」·★实测结论: 判据侧一个字都不用改★)★**: ★**三道闸的判据侧全是「探针 token 必须出现在绑定 item 的文本里」⇒ 事实改对后, 那 4 个 OPN 串一个都不少 ⇒ ★`check_onepass_preflight_coverage` 的 ⑪/⑫ extra tokens (`TPS7A20`/`CSD16406Q3`/`BQ2970`/`TPS3808G01DBVR`/`TPS7A2028DQNR`/`BAT_GATE 共网`) 与 ★`check_onepass_veto_to_boardside_gap` 的 `A-FP-5REF-SWAP` / `A-PADNET-Q1Q2` 的 `probe_tokens` ★** ⇒ ★**判据侧零改动 ⇒ 只改了 veto 闸的【selftest 夹具】(★842/846 行·假页面里的假 action 文本·★按 L-47 只改夹具★)** ★

★**改动的 5 处 (★4 处事实 + 1 处哈希指针★)★**
1. ★**产生点** ★`state/_iss277_build_preflight.py`: ★**B40 action** = `U_BATPROT = TPS3808G01DBVR` ⇒ **`BQ2970`** (★DSE/WSON-6·1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V−★) + `U_SUPV` 补回 `TPS3808G01DBVR` (★SOT-23-6/DBV★) + `Q1/Q2` 补 `VSON-CLIP (DQG) 8 脚 + 中心散热 EP`; ★**B42 title/action/criterion/blocked_by** = pad 目标 `pad2=G/pad3=S/pad4=G/pad5-8=D` ⇒ **`pad1-3=源极(S)侧 · pad4=栅极(G)侧 · pad5-8+中心EP=漏极(D)侧`** (★依据 `CSD16406Q3` = 1=S/2=S/3=S/4=G/5..8=D + EP=D★) + 注明 `BQ2970` 属 `U_BATPROT` 不在 B42★ ★
2. ★**产物** ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md`: ★**重跑生成器重出** (★diff = 6 处定点改动·章节结构逐字未变·无任何追加块被冲掉★) ⇒ ★**钉板闸 rc=0 (页与生成器同源·重跑零差异)★** ★
3. ★**执行面** ★`HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ⑫: ★**同一个错的 pad 目标** ⇒ 同批订正 (★★执行者照抄的那一行也不错了★★) ★
4. ★**夹具** ★`HW/check_onepass_veto_to_boardside_gap.py` 842/846 行: ★**只改 selftest 夹具里的同源错误** ⇒ ★**判据侧 (`probe_tokens`/`boardside_action`/绑定表) 一行未动** ★ ⇒ diff 可查 ★
5. ★**哈希指针** ★`MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json`: ★**B42 的 `bound_sha1` 重登** (`e70beb23…` ⇒ `a22aa2c8…`) ★ ⇒ **★被动触发: MECH A 闸 T6 = 「板侧改了标题 ⇒ 登记自动过期 ⇒ 判红 (强制复审)」★** ⇒ ★**复审三项**: ★① 登记 substance 不变 (`status=exempt` · reason/evidence 仍写 `BAT_GATE` · MECH 域 `BAT_GATE` 0 命中 ⇒ 结构侧零判据过期) · ② B40 的哈希未变 ⇒ 不动它 · ③ 新哈希用闸自己的 `bound_sha1()` 函数算 (★零手写哈希★) ⇒ ★**`status`/`reason`/`evidence` 一个字未动** ★

★**★闸的前后逐条对比 (★基线 vs 改后·★全部本机实跑★)★★**
| ★**闸** ★ | ★**基线 rc/selftest** ★ | ★**改后 rc/selftest** ★ | ★**说明** ★ |
|---|---|---|---|
| ★`check_onepass_preflight_coverage` ★ | ★0 / 0 ★ | ★0 / 0 ★ | ★同 ★ |
| ★`check_onepass_boardside_universe_delta` ★ | ★0 / **1** ★ | ★0 / **1** ★ | ★★selftest rc=1 是【既有】状态 (★基线就 1★) ⇒ 本轮未恶化也未改善 ⇒ 登记为待办★★ ★ |
| ★`check_onepass_boardside_mech_delta` ★ | ★0 / 0 ★ | ★0 / 0 ★ | ★★中间一度 rc=1 (= B42 哈希过期) ⇒ 重登后回 0★ ★ |
| ★`check_onepass_veto_to_boardside_gap` ★ | ★0 / 0 ★ | ★0 / 0 ★ | ★同 (判据侧未动) ★ |
| ★`check_onepass_patch_landing_gate` ★ | ★0 / 0 ★ | ★0 / 0 ★ | ★同 ★ |
| ★`check_onepass_commit_order` ★ | ★0 / 0 ★ | ★0 / 0 ★ | ★同 ★ |
| ★`check_preflight_regen_idempotent` ★ | ★0 / 0 ★ | ★0 / 0 ★ | ★同 (页 ≡ 生成器) ★ |
| ★`check_iss354_mfg_closure` ★ | ★0 / 0 ★ | ★0 / 0 ★ | ★同 ★ |
| ★`check_onepass_boardside_action_spec` ★ | ★0 / 0 ★ | ★0 / 0 ★ | ★同 ★ |
| ★`merge` / `gate_check` / `closure` ★ | ★0 / 0 / 0 ★ | ★0 / 0 / 0 ★ | ★gate_check Q1 18/18 · closure T1 覆盖 7/7 ★ |

★**★板 + 三张真源表 (★跑前跑后逐字节未动★)★**: ★**板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B · 网表 `6aee500e60ba0732f83a9cf557ba90ab` · 脚表 `9174309df1ec9411ac8e8d9e80ee386a` · BOM `5b9993992405904a60ac96a020b375d8`** ★ ⇒ ★**G1 仍开, 不许投板** ★

★**★⇒ 那一趟的顺序现在从【落表侧】开始 (★第 0 步已不再是前置★) · 但仍等那 7 条 (★第 0 步修的是「照抄会抄错」, 不是「谁来拍」★)** ★
★**★待办 (★本轮顺手查实·★登记·★)★**: ★**`HW/check_onepass_boardside_universe_delta.py --selftest` rc=1 (★基线就 1·本轮未碰·★) ⇒ 它自身有一处 selftest 现状断言过期 (★同类于 L-70 讲的「现状前提型断言会过期」★) ⇒ 归机制活, 不卡板那一趟** ★
"""

RLOG = """# ★★ROUND LOG · 2026-12-04 02:0x~02:1x · main (boss webchat lane) · 「板那一趟」第 0 步: O1/O2 修在产生点 ★★

★**一句话**: ★**把两处会让执行者「照抄抄错」的硬伤修在产生点 (生成器 + 页 + 作业包执行面 + 一个闸的夹具 + 一个哈希指针) ⇒ 9 道闸 rc/selftest 与基线逐条相同 ⇒ 板 + 三张真源表逐字节未动 ⇒ 第 0 步完成, 那一趟可以从「落表侧」起步** ★

★**边界 (★跑前跑后逐字核对★)**: ★**零写板 · 零落表 (三张真源表未动) · 闸的判据一字未改 (★只改了一个 selftest 夹具★) · 零碰回函工具 · 零外发 · 未代老板拍任何桶值** ★

---

## ★★1 · ★★改了什么 (★5 处·★4 处事实 + 1 处哈希指针★)★★

| ★**#** ★ | ★**文件** ★ | ★**改动** ★ |
|---|---|---|
| ★**1** ★ | ★`state/_iss277_build_preflight.py` (★产生点★) ★ | ★**O1**: B40 action 里 `U_BATPROT = TPS3808G01DBVR` ⇒ `BQ2970` (★DSE/WSON-6·1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V−★), `U_SUPV` 补回 `TPS3808G01DBVR` (★SOT-23-6/DBV★), `Q1/Q2` 补 `VSON-CLIP (DQG) 8 脚 + 中心散热 EP` · ★**O2**: B42 的 title/action/criterion/blocked_by 的 pad 目标 ⇒ `pad1-3=源极(S)侧 · pad4=栅极(G)侧 · pad5-8+中心EP=漏极(D)侧` (★依据 `CSD16406Q3` = 1=S/2=S/3=S/4=G/5..8=D + EP=D★) · 并注明 `BQ2970` 属 `U_BATPROT` 不在 B42 ★ |
| ★**2** ★ | ★`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` (★产物★) ★ | ★**重跑生成器重出** ⇒ diff = 6 处定点改动 · 章节结构逐字未变 (★无追加块被冲掉★) · 钉板闸 rc=0 ★ |
| ★**3** ★ | ★`HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ⑫ (★执行面★) ★ | ★**同一个错的 pad 目标** ⇒ 同批订正 ★ |
| ★**4** ★ | ★`HW/check_onepass_veto_to_boardside_gap.py` (★夹具★) ★ | ★**只改 842/846 行的 selftest 夹具** ⇒ **判据侧 (`probe_tokens`/`boardside_action`/绑定表) 一行未动** ★ |
| ★**5** ★ | ★`MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` (★哈希指针★) ★ | ★**B42 `bound_sha1` 重登** (`e70beb23…` ⇒ `a22aa2c8…`) · `status`/`reason`/`evidence` 一字未动 · 新哈希用闸自己的 `bound_sha1()` 算 ★ |

★**★第 5 件是被动触发的 (★设计意图·★不是闸坏了★)★**: ★**MECH A 闸 T6 = 「板侧改了标题/来源单 ⇒ 那条登记自动过期 ⇒ 判红 (强制复审)」⇒ 我改了 B42 的标题 ⇒ 它的哈希就过期了 ⇒ 当场 rc=1** ⇒ ★**复审三项全过才重登 (★① substance 不变: `exempt` + `BAT_GATE` 在 MECH 域 0 命中 ⇒ 结构侧零判据过期 · ② evidence 仍成立 · ③ B40 哈希未变 ⇒ 不动★)** ★

---

## ★★2 · ★★闸的前后逐条对比 (★全部本机实跑·★基线 vs 改后★)★★

★**9 道 onepass 闸的 rc/selftest rc 与基线【逐条相同】** ★ (`check_onepass_boardside_universe_delta --selftest` rc=1 是★**既有**★状态·基线就 1·未恶化 ⇒ 登记为待办)
★**主门禁**: ★`merge.py` 0 · `gate_check.py` 0 (★Q1 18/18★) · `check_boss_decision_onepager_closure.py` 0 (★T1 覆盖 7/7★) · `advance.py --json` decisions=7 · `issue_check.py` 1 (★24 条老账·零新增★) · `stage_gate.py` 1 (★G1 仍开·正确红★)★

★**★板 + 三张真源表 (★跑前跑后逐字节未动★)★**: ★**板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…`** ★ ⇒ ★**G1 仍开, 不许投板** ★

---

## ★★3 · ★★本轮新增的 3 条铁律 (★已写进 `state/LESSONS.md` L-75~L-77·★durable·★)★★

- ★**L-75**: ★**「页上的错」和「闸里的错」可能是同一串 ⇒ 改页之前先 grep 闸源码 ⇒ 找到了才知道该改的是【夹具】还是【判据】** ★
- ★**L-76**: ★**内容哈希型守卫 (`bound_sha1`) 的过期 = 强制复审, 不是故障 ⇒ 复审要留三项证据 (substance 不变 / evidence 仍成立 / 其它条目不受影响) 才重登指针** ★
- ★**L-77**: ★**★改一个被闸读的事实前, 先把【所有相关闸的基线 rc/selftest rc】取下来 ⇒ 改完逐条对拍 ⇒ 「红/绿」不是证据, 「与基线同不同」才是★** ★

---

## ★★4 · ★★下一刀 ★★

★**① 等老板回那 7 条** (★回「D1~D7 全过」⇒ `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md`·★)★ ⇒ ★**② 老板过目工作包** (★同一件事★)★ ⇒ ★**③ 开板那一趟**: ★**落表侧 (V-2 ESD 3 脚 + C1 `TPD2EUSB30DRTR` + B04/B21/B24/B30 随批) ⇒ 板面内容 (甲组 30 条) ⇒ 布局修正 ⇒ 布线 45→0 ⇒ Gerber/投产包重出** ⇒ ★**中间态板一律不许拿去布线/验板/出 Gerber** ★
★**④ 机制活 (不卡开工)**: ★**`check_onepass_boardside_universe_delta --selftest` rc=1 (★既有·★)· MECH 的 [0数据] (座体高度/LED 光孔)· 7 道自断言零挂链的绿闸加 hook_status 判据** ★
"""

LESSONS_ADD = """

## ★L-75 · ★★【★「页上的错」和「闸里的错」可能是【同一串】⇒ ★★改页之前先 grep 闸源码 ⇒ 才知道该改的是【夹具】还是【判据】★★】★★
★★**实测 (★2026-12-04 02:0x~02:1x, main 本机实跑★)★**: ★**本轮要修的两处清单页硬伤 (`B40` 把 `U_BATPROT` 的 OPN 写成 `U_SUPV` 的料号 · `B42` 的 pad 目标把源极写成栅极), 同样的错串也出现在三道闸里** ⇒ ★**但逐道拆开看: 三道闸的【判据侧】全是「探针 token 必须出现在绑定 item 的文本里」⇒ 事实改对后那些串一个都不少 ⇒ 【判据侧一个字都不用改】⇒ 真正要改的只有 ① 一个闸的 `--selftest` 夹具 (★假页面里的假 action 文本★) 与 ② 一个登记册里的内容哈希** ★
★★**⇒ 通则 (★三条★★)★**:
1. ★**★改任何一份【被闸读的页】之前, 先 `grep` 闸源码里有没有同一串 ⇒ 找到了 ⇒ 先分清三处: 【判据侧】(★要求内容的那些 token/阈值/规则★) / 【夹具】(★selftest 里的假数据★) / 【真值登记】(★登记册里指向页内容的哈希★) ⇒ ★**只有第一处才叫「改判据」; 后两处是【数据】★** ★
2. ★**★事实改对之后, 判据侧往往【一个都不用动】—— 这是好消息, 别一上来就准备改闸 ★** ⇒ ★**判据侧的 token 通常是「要求页里出现这些串」, 而改对事实只会让页里多出正确的串** ★
3. ★**改夹具时必须能证明【判据方向没动】** ⇒ ★**本轮的做法: diff 出来只有那 2 行夹具变化 (★判据侧 `probe_tokens` / `boardside_action` / 绑定表一行未动★) ⇒ 把这个 diff 写进 round log** ★ ★
★★**⇒ 与 L-47 合看**: ★**L-47 = 修现状断言与夹具时判据一字不动; L-75 = ★★动手前先分清【哪个是判据】★★ ⇒ 判据在哪 ⇒ 决定能不能动 / 要不要留 diff 证据** ★ ★

## ★L-76 · ★★【★内容哈希型守卫的过期 = 【强制复审】, 不是故障 ⇒ ★★重登指针前要留三项证据★★】★★
★★**实测 (★2026-12-04 02:0x, main 本机实跑★)★**: ★**`MECH/check_onepass_boardside_mech_delta.py` 的 T6 = `bound_sha1 = sha1(id|source_iss|title)` ⇒ ★**板侧那条 item 的标题一改, 登记册里那条登记就自动过期 ⇒ 当场判红** (★本轮: 我把 `B42` 的标题从错的 pad 目标改成官网真值 ⇒ A 闸中途 rc=1★) ★
★★**⇒ 这不是闸坏了, 是它设计的【强制复审】在起作用** ⇒ ★**⇒ 重登指针前必须自己走一遍复审 (★三项·★缺一不可★)★**:
1. ★**substance 不变** (★登记的 `status` 与 `reason` 是否还成立 ⇒ 本例: `exempt` + 「`BAT_GATE` 在 MECH 域 0 命中 ⇒ 结构侧零判据过期」⇒ 我改的是 pad 脚号语义, 没碰 MECH 侧任何几何量 ⇒ substance 仍成立★)
2. ★**evidence 仍成立** (★登记里写的证据文件/事实还在不在 ⇒ 本例: `MECH/` 目录 grep `BAT_GATE` = 0 命中 仍在★)
3. ★**其它条目不受影响** (★本例: `B40` 的标题没改 ⇒ 闸自己算出的哈希仍 = 登记值 ⇒ 不动它★)
⇒ ★**再: 新哈希【用闸自己的函数算】(★import 闸模块后调它·零手写哈希★) ⇒ 替换用【单串文本替换】⇒ 登记册其余逐字节不动 (★不重排 JSON·不改别人的 reason★) ⇒ 写后回读 + JSON 解析 + 三项语义自证** ★ ★
★★**⇒ 通则**: ★**★「哈希过期」的第一反应不是「把哈希改回去」, 是「按那道闸的意思复审一遍」★ ⇒ 复审留了证据, 再改指针 ⇒ 才叫合规; 否则就是把守卫焊死** ★ ★
★★**⇒ 与 L-70 / L-34 合看**: ★**L-70 = 落表必须落到产生点; L-76 = ★★登记指针也要落到产生点算 (★闸的函数就是产生点★)★★** ★ ★

## ★L-77 · ★★【★改一个【被闸读的事实】前, 先把【所有相关闸的基线 rc / selftest rc】取下来 ⇒ ★★改完逐条对拍 ⇒ ★★「红/绿」不是证据, 「与基线同不同」才是★★】★★
★★**实测 (★2026-12-04 01:4x~02:1x, main 本机实跑★)★**: ★**本轮改了板侧项全集页 (生成器 + 页) + 作业包 + 一个闸的夹具 + 一个登记册哈希 ⇒ 涉及 9 道 onepass 闸** ⇒ ★**若只看「改完 rc=0」, 分不清【本来就绿】与【被我改绿】, 也分不清【本来就红】与【被我改红】** ⇒ ★**⇒ 先跑一遍基线 (★9 道闸 × (rc + selftest rc)·★存盘★) ⇒ 改完同样跑一遍 ⇒ 逐条对比 ⇒ 只有差异项才是我造成的影响** ★ ★
★★**本轮的收获 (★两条真实差异·★都被抓到了★)★**:
- ★**差异①**: ★**`MECH/check_onepass_boardside_mech_delta` rc 0→1** ⇒ ★**不是我的改错, 是 T6 的哈希过期** ⇒ 走复审 + 重登 ⇒ 回 0 ★
- ★**差异② (★本来就在红·★差点被当成我造成的★)★**: ★**`HW/check_onepass_boardside_universe_delta --selftest` rc=1** ⇒ ★**基线就是 1** ⇒ ★**不是我改坏的 ⇒ 但也不能装作没看见 ⇒ 登记为待办 (★同类于 L-70 的「现状前提型断言会过期」★)** ★
★★**⇒ 通则**: ★**★凡是要动【被闸读的东西】, 第一步先把基线 rc/selftest rc 全部落盘 ★** ⇒ ★**⇒ 收工时只需回答一个问题: 【与基线相比, 哪些变了? 每一条变了的, 是我的责任还是既有状态?】** ★ ★
★★**⇒ 配套**: ★**基线落盘别落 /tmp (★本仓 /tmp 用户配额会打满 ⇒ 出假读数·★见 MEMORY 记过的坑★) ⇒ 落项目盘 `state/.verify/`** ★ ★
"""

MEM_ADD = """
## §6 · 2026-12-04 02:0x~02:1x · 「板那一趟」第 0 步 (O1/O2) 完成

- **两处硬伤修在产生点**: 生成器 `state/_iss277_build_preflight.py` (B40 action: `U_BATPROT = TPS3808G01DBVR` ⇒ **`BQ2970`** (DSE/WSON-6), `U_SUPV` 补回 `TPS3808G01DBVR` (SOT-23-6/DBV), `Q1/Q2` 补 `VSON-CLIP (DQG) 8 脚 + 中心散热 EP`; B42 title/action/criterion/blocked_by 的 pad 目标 ⇒ **`pad1-3=源极(S)侧 · pad4=栅极(G)侧 · pad5-8+中心EP=漏极(D)侧`** (依据 `CSD16406Q3` = 1=S/2=S/3=S/4=G/5..8=D + EP=D)) ⇒ 重跑生成器重出页 (diff 6 处定点改动, 章节结构逐字未变, 无追加块被冲掉) ⇒ 同批订正 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ⑫ (执行者照抄的那一行) + `HW/check_onepass_veto_to_boardside_gap.py` **只改 842/846 行的 selftest 夹具** (判据侧 probe_tokens 一行未动) + `MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` **B42 `bound_sha1` 重登** (`e70beb23…` ⇒ `a22aa2c8…`, status/reason/evidence 一字未动, 新哈希用闸自己的函数算)。
- **被动触发值得记**: MECH A 闸 T6 = 「板侧改了标题 ⇒ 登记自动过期 ⇒ 判红 (强制复审)」⇒ 改 B42 标题 ⇒ 中途 rc=1 ⇒ 复审三项过 (substance 不变 / evidence 仍成立 / B40 哈希未变) ⇒ 重登 ⇒ 回 rc=0。
- **闸全绿**: 9 道 onepass 闸 rc/selftest **与基线逐条相同** (唯一 `universe_delta --selftest` rc=1 是**既有**状态) + merge 0 + gate_check 0 (Q1 18/18) + closure 0 (T1 覆盖 7/7) + advance decisions=7 + issue_check 24 条老账 + stage_gate G1 仍开。
- **板 + 三张真源表跑前跑后逐字节未动**: 板 `611b869e…`/4,940,213 B · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ G1 仍开不许投板。
- **⇒ 那一趟现在从「落表侧」起步 (第 0 步不再是前置)**, 但仍等那 7 条 (第 0 步修的是「照抄会抄错」, 不是「谁来拍」)。
- **新铁律 L-75~L-77** (页与闸同源错 → 先 grep 再分夹具/判据 · bound_sha1 过期 = 强制复审要留三项证据 · 改被闸读的事实前先取全闸基线 rc, 改完逐条对拍) 写进 `projects/smart_glasses/state/LESSONS.md`。
"""


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    pt = open(PAGE, encoding="utf-8").read()
    if "## ★★§2ter ·" not in pt:
        shutil.copy2(PAGE, "%s.bak_%s_%d_main_add_page_2ter" % (PAGE, TS, PID))
        atomic_write(PAGE, pt + PAGE_ADD)
        assert open(PAGE, encoding="utf-8").read().startswith(pt[:200]), "页前缀自证失败"
    print("页: %s (§2ter) · %d B" % ("已追加" if "## ★★§2ter ·" in open(PAGE, encoding='utf-8').read() else "跳过", os.path.getsize(PAGE)))

    wt = open(WP, encoding="utf-8").read()
    if "### ★★§G-7 ·" not in wt:
        shutil.copy2(WP, "%s.bak_%s_%d_main_add_wp_g7" % (WP, TS, PID))
        atomic_write(WP, wt + WP_ADD)
        assert open(WP, encoding="utf-8").read().startswith(wt[:200]), "工作包前缀自证失败"
    print("工作包: %s (§G-7) · %d B" % ("已追加" if "### ★★§G-7 ·" in open(WP, encoding='utf-8').read() else "跳过", os.path.getsize(WP)))

    # ---- LESSONS L-75~L-77 (★先写, 免得 round log 声称了没做过的事★) ----
    lt = open(LESSONS, encoding="utf-8").read()
    if "## ★L-75 ·" not in lt:
        shutil.copy2(LESSONS, "%s.bak_%s_%d_main_add_l75_l77" % (LESSONS, TS, PID))
        atomic_write(LESSONS, lt + LESSONS_ADD)
        assert open(LESSONS, encoding="utf-8").read().startswith(lt[:200]), "LESSONS 前缀自证失败"
    lt2 = open(LESSONS, encoding="utf-8").read()
    for n in (75, 76, 77):
        assert lt2.count("## ★L-%d ·" % n) == 1, "L-%d 计数不对" % n
    print("LESSONS: L-75~L-77 各 1 次 · %d B" % os.path.getsize(LESSONS))

    if os.path.exists(RLOG):
        shutil.copy2(RLOG, "%s.bak_%s_%d_main_rlog" % (RLOG, TS, PID))
    atomic_write(RLOG, RLOG)
    assert open(RLOG, encoding="utf-8").read() == RLOG, "round log 回读不一致"
    print("ROUND_LOG: 新建 %d B" % os.path.getsize(RLOG))

    mt = open(MEM, encoding="utf-8").read() if os.path.exists(MEM) else ""
    if "## §6 · 2026-12-04 02:0x" not in mt:
        atomic_write(MEM, mt + MEM_ADD)
        assert open(MEM, encoding="utf-8").read().startswith(mt[:200]), "memory 前缀自证失败"
    print("memory: %s (§6)" % ("已追加" if "## §6 · 2026-12-04 02:0x" in open(MEM, encoding='utf-8').read() else "跳过"))

    after = (md4 if False else md5)(BOARD), os.path.getsize(BOARD)
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 2
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
