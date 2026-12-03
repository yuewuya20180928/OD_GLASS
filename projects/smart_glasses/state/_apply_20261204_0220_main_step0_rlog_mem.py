#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★【2026-12-04 02:2x · 补跑 round log + 记忆两件】
   ★★自曝: 我今天第二次把「路径变量」和「内容变量」用同一个名字 (RLOG) ⇒ atomic_write(path, text) 把内容当路径传 ⇒ File name too long
   ⇒ 本脚本用 RLOG_PATH / RLOG_TEXT 两个名字, 并把这个坑写进 round log (★自曝留证★)★"""

import hashlib
import io
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
WS = os.path.abspath(os.path.join(PROJ, "..", ".."))
RLOG_PATH = os.path.join(PROJ, "state", "ROUND_LOG_main_2026-12-04_0205_boardtrip_step0_o1_o2.md")
MEM_PATH = os.path.join(WS, "memory", "2026-12-04.md")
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


RLOG_TEXT = """# ★★ROUND LOG · 2026-12-04 02:0x~02:2x · main (boss webchat lane) · 「板那一趟」第 0 步: O1/O2 修在产生点 ★★

★**一句话**: ★**把两处会让执行者「照抄抄错」的硬伤修在产生点 (生成器 + 页 + 作业包执行面 + 一个闸的夹具 + 一个哈希指针) ⇒ 9 道闸 rc/selftest 与基线逐条相同 ⇒ 板 + 三张真源表逐字节未动 ⇒ 第 0 步完成, 那一趟可以从「落表侧」起步** ★

★**边界 (★跑前跑后逐字核对★)**: ★**零写板 · 零落表 (三张真源表未动) · 闸的判据一字未改 (★只改了一个 selftest 夹具★) · 零碰回函工具 · 零外发 · 未代老板拍任何桶值** ★

---

## ★★1 · ★★改了什么 (★5 处·★4 处事实 + 1 处哈希指针★)★★

| ★**#** ★ | ★**文件** ★ | ★**改动** ★ |
|---|---|---|
| ★**1** ★ | ★`state/_iss277_build_preflight.py` (★产生点★) ★ | ★**O1**: B40 action 里 `U_BATPROT = TPS3808G01DBVR` ⇒ `BQ2970` (★DSE/WSON-6·1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V−★), `U_SUPV` 补回 `TPS3808G01DBVR` (★SOT-23-6/DBV★), `Q1/Q2` 补 `VSON-CLIP (DQG) 8 脚 + 中心散热 EP` · ★**O2**: B42 的 title/action/criterion/blocked_by 的 pad 目标 ⇒ `pad1-3=源极(S)侧 · pad4=栅极(G)侧 · pad5-8+中心EP=漏极(D)侧` (★依据 `CSD16406Q3` = 1=S/2=S/3=S/4=G/5..8=D + EP=D★) · 并注明 `BQ2970` 属 `U_BATPROT` 不在 B42★ |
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

- ★**L-75**: ★**「页上的错」和「闸里的错」可能是【同一串】⇒ 改页之前先 grep 闸源码 ⇒ 才知道该改的是【夹具】还是【判据】** ★
- ★**L-76**: ★**内容哈希型守卫 (`bound_sha1`) 的过期 = 强制复审, 不是故障 ⇒ 复审要留三项证据 (substance 不变 / evidence 仍成立 / 其它条目不受影响) 才重登指针** ★
- ★**L-77**: ★**★改一个【被闸读的事实】前, 先把【所有相关闸的基线 rc / selftest rc】取下来 ⇒ ★★改完逐条对拍 ⇒ ★★「红/绿」不是证据, 「与基线同不同」才是★★** ★

★**★外加一条自曝 (★不属于铁律·属于「今天第二次踩同一个坑」·★留证备查★)★★**: ★**我把「文件路径变量」和「文件内容变量」用了同一个名字 (`RLOG`) ⇒ `atomic_write(path, text)` 把整篇正文当路径传 ⇒ `OSError: [Errno 36] File name too long` ⇒ ★**同一个坑今天第二次踩 (★前一次在 01:4x 那个脚本·★)⇒ 补跑脚本里路径/内容变量彻底分开 (`RLOG_PATH` / `RLOG_TEXT`) ⇒ ★**教训: 落盘器的【参数顺序】要防呆 (★要么断言 path 不含换行·要么用不同类型签名·★)**** ★

---

## ★★4 · ★★下一刀 ★★

★**① 等老板回那 7 条** (★回「D1~D7 全过」⇒ `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md`·★)★ ⇒ ★**② 老板过目工作包** (★同一件事★)★ ⇒ ★**③ 开板那一趟**: ★**落表侧 (V-2 ESD 3 脚 + C1 `TPD2EUSB30DRTR` + B04/B21/B24/B30 随批) ⇒ 板面内容 (甲组 30 条) ⇒ 布局修正 ⇒ 布线 45→0 ⇒ Gerber/投产包重出** ⇒ ★**中间态板一律不许拿去布线/验板/出 Gerber** ★
★**④ 机制活 (不卡开工)**: ★**`check_onepass_boardside_universe_delta --selftest` rc=1 (★既有·★)· MECH 的 [0数据] (座体真实高度 / LED 光孔)· 7 道自断言零挂链的绿闸加 hook_status 判据** ★
"""

MEM_TEXT = """
## §6 · 2026-12-04 02:0x~02:2x · 「板那一趟」第 0 步 (O1/O2) 完成

- **两处硬伤修在产生点**: 生成器 `state/_iss277_build_preflight.py` (B40 action: `U_BATPROT = TPS3808G01DBVR` ⇒ **`BQ2970`** (DSE/WSON-6·1=NC/2=COUT/3=DOUT/4=VSS/5=BAT/6=V−), `U_SUPV` 补回 `TPS3808G01DBVR` (SOT-23-6/DBV), `Q1/Q2` 补 `VSON-CLIP (DQG) 8 脚 + 中心散热 EP`; B42 title/action/criterion/blocked_by 的 pad 目标 ⇒ **`pad1-3=源极(S)侧 · pad4=栅极(G)侧 · pad5-8+中心EP=漏极(D)侧`** (依据 `CSD16406Q3` = 1=S/2=S/3=S/4=G/5..8=D + EP=D)) ⇒ 重跑生成器重出页 (diff 6 处定点改动, 章节结构逐字未变, 无追加块被冲掉) ⇒ 同批订正 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` §0.2 ⑫ (执行者照抄的那一行) + `HW/check_onepass_veto_to_boardside_gap.py` **只改 842/846 行的 selftest 夹具** (判据侧 probe_tokens 一行未动) + `MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` **B42 `bound_sha1` 重登** (`e70beb23…` ⇒ `a22aa2c8…`, status/reason/evidence 一字未动, 新哈希用闸自己的函数算)。
- **被动触发值得记**: MECH A 闸 T6 = 「板侧改了标题 ⇒ 登记自动过期 ⇒ 判红 (强制复审)」⇒ 改 B42 标题 ⇒ 中途 rc=1 ⇒ 复审三项过 (substance 不变 / evidence 仍成立 / B40 哈希未变) ⇒ 重登 ⇒ 回 rc=0。
- **闸全绿**: 9 道 onepass 闸 rc/selftest **与基线逐条相同** (唯一 `universe_delta --selftest` rc=1 是**既有**状态, 登记为待办) + merge 0 + gate_check 0 (Q1 18/18) + closure 0 (T1 覆盖 7/7) + advance decisions=7 + issue_check 24 条老账 + stage_gate G1 仍开。
- **板 + 三张真源表跑前跑后逐字节未动**: 板 `611b869e…`/4,940,213 B · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ G1 仍开不许投板。
- **⇒ 那一趟现在从「落表侧」起步 (第 0 步不再是前置)**, 但仍等那 7 条 (第 0 步修的是「照抄会抄错」, 不是「谁来拍」)。
- **新铁律 L-75~L-77** (页与闸同源错 → 先 grep 再分夹具/判据 · bound_sha1 过期 = 强制复审要留三项证据 · 改被闸读的事实前先取全闸基线 rc, 改完逐条对拍) 写进 `projects/smart_glasses/state/LESSONS.md`。
- **自曝**: 今天第二次把「路径变量」与「内容变量」用同一个名字 ⇒ `atomic_write(path, text)` 把正文当路径传 ⇒ `OSError: File name too long` ⇒ 补跑脚本里彻底分开 (`RLOG_PATH` / `RLOG_TEXT`)。
"""


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    if os.path.exists(RLOG_PATH):
        shutil.copy2(RLOG_PATH, "%s.bak_%s_%d_main_rlog_retry" % (RLOG_PATH, TS, PID))
    atomic_write(RLOG_PATH, RLOG_TEXT)
    got = open(RLOG_PATH, encoding="utf-8").read()
    assert got == RLOG_TEXT, "round log 回读不一致"
    print("ROUND_LOG: 新建 %d B" % os.path.getsize(RLOG_PATH))

    mt = open(MEM_PATH, encoding="utf-8").read() if os.path.exists(MEM_PATH) else ""
    if "## §6 · 2026-12-04 02:0x" in mt:
        print("memory §6 已存在 ⇒ 跳过")
    else:
        atomic_write(MEM_PATH, mt + MEM_TEXT)
        assert open(MEM_PATH, encoding="utf-8").read().startswith(mt[:200]), "memory 前缀自证失败"
        print("memory: 追加 §6 (%d -> %d 字符)" % (len(mt), len(open(MEM_PATH, encoding='utf-8').read())))

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 2
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
