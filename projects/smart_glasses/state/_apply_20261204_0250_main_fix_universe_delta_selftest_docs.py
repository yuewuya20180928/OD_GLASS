#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★【2026-12-04 02:4x · main (boss webchat lane) · 修掉一条【既有红】: universe_delta 的 selftest 两个反向用例过期★★

★**病灶** ★
  `HW/check_onepass_boardside_universe_delta.py --selftest` = ★**16/18**★ ⇒ 两条挂链自证(T6)的反向用例「没抓到」
  ⇒ 但 ★**T6 的判据实现是对的** ★ —— 用例的【前提】过期了:
    · 反向⑤  期望「零挂链」那一行出现 ⇒ ★**真登记册已从「待 main 挂链」变成「已挂链」** ⇒ T6 根本不打那一行 ⇒ 抓不到
    · 反向⑤b 期望「链上找不到本闸」⇒ ★**链上现在真的有** (main 已挂·真 gate_check.py 命中 2 次) ⇒ n≥1 ⇒ T6 绿 ⇒ 抓不到
  ⇒ ★**这不是判据漏, 是【用例不再测它了】★** ⇒ 修法 = 按【新前提】重写夹具 (★按 L-47: 只改夹具·判据方向不动★)

★**改完** ★
  · selftest **16/18 ⇒ 18/18 ALL TESTS PASS** · 裸跑 rc=0 (不变) · T6 实现 diff = ★**逐字未动**★
  · 全闸复跑全绿 (7 道 onepass + gate_check 0 + merge 0 + closure 0) · issue_check 24 条老账
  · 板 + 三张真源表逐字节未动

★**纪律** ★
  追加式 (LESSONS 追加 / round log 新建 / 记忆追加) · 备份带秒+pid · 原子写 · 写后回读自证 · 零写板 · 零落表 · 零改闸判据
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
LESSONS = os.path.join(PROJ, "state", "LESSONS.md")
RLOG_PATH = os.path.join(PROJ, "state", "ROUND_LOG_main_2026-12-04_0240_main_fix_universe_delta_selftest.md")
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


LESSONS_ADD = """

## ★L-78 · ★★【★【反向用例】也会过期: 当【前提状态】变了 ⇒ ★★那些假设旧前提的反向用例会【静默失效】⇒ 判据没漏, 是用例不再测它了★★】★★
★★**实测 (★2026-12-04 02:3x~02:4x, main 本机实跑★)★**: ★**`HW/check_onepass_boardside_universe_delta.py --selftest` 长期 16/18 ⇒ 两条挂链自证 (T6) 的反向用例「没抓到」** ⇒ ★**但 T6 的判据实现是对的** ⇒ ★**真因: 两条用例的【前提】过期了** ★
- ★**反向⑤**: ★**它期望输出里出现「零挂链」那一行 ⇒ 而真登记册 (★`HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json`★) 已从「待 main 挂链」变成「已挂链」⇒ ★**T6 只在 `status == 待挂链` 时才打「零挂链」那一行 ⇒ 期望的字符串根本不会出现 ⇒ 用例永远「没抓到」** ★
- ★**反向⑤b**: ★**它只改登记册副本、不动链上副本 ⇒ 而链上现在【真的有】本闸 (★main 已挂·真 `gate_check.py` 里本闸名命中 2 次★) ⇒ n ≥ 1 ⇒ 「已挂链 ⇒ 期望命中 ≥1 次」成立 ⇒ T6 绿 ⇒ 用例永远「没抓到」** ★
⇒ ★**⇒ 这不是「判据漏了」, 是「用例不再测它了」★** —— ★**若照着「反向用例失败 = 判据有问题」去修判据, 就会把一条对的判据改坏 (★而且改完 selftest 变绿, 但那绿是假的★)** ★
★★**⇒ 通则 (★三条★★)★**:
1. ★**★反向用例失败 ⇒ 先分清三种: ① 判据真漏 (★要修判据★) · ② 用例前提过期 (★要按【新前提】重写夹具★) · ③ 用例本身写错了 (★要重写用例★) —— ★判别办法 = 看【前提状态有没有变】(★登记册状态 / 链上命中数 / 现状数值★)★** ★
2. ★**★修夹具的方向 = 让夹具显式构造【那个前提】, 而不是依赖真盘的当前状态 ★** ⇒ ★**本轮: 反向⑤ 改成「登记册副本写『待 main 挂链』+ gate_check 副本里加上本闸名」; 反向⑤b 改成「登记册副本写『已挂链』+ gate_check 副本里把本闸名删干净」⇒ 两条都在【前提成立】的前提下测【预期不成立 ⇒ 必须红】⇒ 18/18** ★
3. ★**★修完必须证明【判据侧逐字未动】(★用 diff 卡住 `check_T6` 那段函数★) ⇒ 否则「selftest 变绿」也可能是「把判据改松了」** ★ ★
★★**⇒ 与 L-70 / L-47 合看**: ★**L-70 = 「现状前提」型断言会过期; L-78 = ★★「反向用例」里那些【隐含的前提】也会过期, 而且过期方式是【静默】的 (用例还在跑, 只是再也抓不到东西)★★ ⇒ ★**⇒ 凡是 selftest 长期 16/18 这类【固定分数】的红, 都要当成「前提漂移」去查, 而不是当成「判据漏」去修判据** ★ ★
★★**⇒ 附带一条纪律**: ★**自测失败时先读【用例的名字与断言的字符串】, 再读【判据的实现】—— 顺序反了就会去修判据** ★ ★
"""

RLOG_TEXT = """# ★★ROUND LOG · 2026-12-04 02:3x~02:4x · main (boss webchat lane) · 修掉一条【既有红】: universe_delta selftest 16/18 ⇒ 18/18 ★★

★**一句话**: ★**巡检里那条「selftest rc=1」不是判据漏, 是【两条反向用例的前提过期了】⇒ 按新前提重写夹具 (★判据 T6 一行未动·★)⇒ selftest 18/18 ALL TESTS PASS, 裸跑 rc=0 不变, 板 + 三张真源表逐字节未动** ★

★**边界**: ★**零写板 · 零落表 · 零改闸判据 (★只改 selftest 夹具·★diff 可查★) · 零外发** ★

---

## ★★1 · ★★病灶 (★全部本机实读★)★★

| ★**用例** ★ | ★**它期望** ★ | ★**真盘现状** ★ | ★**后果** ★ |
|---|---|---|---|
| ★**反向⑤** ★ | ★输出里出现「零挂链」那一行 + ❌ (★即登记册说「待挂链」但链上却有本闸 ⇒ 必须红★) ★ | ★**登记册已从「待 main 挂链」变成「已挂链」⇒ T6 只在 `status == 待挂链` 时才打「零挂链」那一行** ★ | ★期望的字符串根本不会出现 ⇒ **永远「没抓到」** ★ |
| ★**反向⑤b** ★ | ★「已挂链」那一行 + ❌ (★即登记册说「已挂链」但链上找不到本闸 ⇒ 必须红★) ★ | ★**链上现在真的有** (★真 `state/gate_check.py` 里本闸名命中 2 次·main 已挂★) ⇒ n ≥ 1 ⇒ 期望成立 ⇒ T6 绿 ★ | ★**永远「没抓到」** ★ |

⇒ ★**结论: 判据 (T6) 是对的; 是【用例不再测它了】** ⇒ ★**若照「反向用例失败 = 判据漏」去改判据, 就会把对的判据改坏, 而且改完 selftest 还变绿 (★那绿是假的★)** ★

---

## ★★2 · ★★修法 (★按 L-47: 只改夹具·判据方向一字不动★)★★

| ★**用例** ★ | ★**改成 (★显式构造前提, 不依赖真盘当前状态★)** ★ |
|---|---|
| ★**反向⑤** ★ | ★**登记册副本写「待 main 挂链」+ gate_check 副本里加上本闸名** ⇒ 「命中 0 次」的期望不成立 ⇒ 必须红 ★ |
| ★**反向⑤b** ★ | ★**登记册副本写「已挂链」+ gate_check 副本里把本闸名删干净** ⇒ n = 0 ⇒ 「命中 ≥1 次」的期望不成立 ⇒ 必须红 ★ |

★**★判据侧证明**: ★**`diff` 卡住 `check_T6()` 那段函数 ⇒ 逐字未动** (★输出: `T6 实现逐字未动 ✔`★) ★
★**★修完读数**: ★**selftest 16/18 ⇒ ★★18/18 ALL TESTS PASS★★ (★rc 0→0★) · 裸跑 rc=0 (不变) ★**
★**★全闸复跑**: ★**7 道 onepass 闸 rc 全 0 · `gate_check.py` 0 · `merge.py` 0 · `check_boss_decision_onepager_closure.py` 0 · `issue_check.py` 1 (★24 条老账·零新增★)** ★
★**★板 + 三张真源表**: ★**板 `611b869e13518c3c023fb178f91a0075` / 网表 `6aee500e…` / BOM `5b999399…` 逐字节未动** ★

---

## ★★3 · ★★新铁律 ★★

★**L-78**: ★**★【反向用例】也会过期: 前提状态一变 ⇒ 假设旧前提的反向用例【静默失效】⇒ 判据没漏, 是用例不再测它了 ★** ★**(自测长期固定分数的红 = 前提漂移的信号, 不是判据漏的信号)★** ⇒ ★**修夹具的方向 = 让夹具显式构造那个前提, 不依赖真盘当前状态; 修完必须 diff 证明判据侧逐字未动** ★

---

## ★★4 · ★★下一刀 ★★

★**① 等老板回那 7 条** ⇒ ★**② 老板过目工作包** (★同一件事★) ⇒ ★**③ 开板那一趟** (★第 0 步已完成, 顺序从落表侧起步★) ★
★**④ 机制活 (不卡开工)**: ★**7 道自断言零挂链的绿闸加 hook_status 判据 · 20 份判据页缺口 · 37 道新闸未登记 · MECH 的 [0数据] (座体高度/LED 光孔)** ★
"""

MEM_TEXT = """
## §7 · 2026-12-04 02:3x~02:4x · 修掉一条既有红 (universe_delta selftest 16/18 ⇒ 18/18)

- **巡检里那条 selftest rc=1 不是判据漏**: `HW/check_onepass_boardside_universe_delta.py --selftest` 长期 **16/18** ⇒ 两条挂链自证 (T6) 的反向用例「没抓到」⇒ **真因是两条用例的前提过期**: 反向⑤ 期望输出出现「零挂链」那一行, 而**真登记册已从「待 main 挂链」变成「已挂链」⇒ T6 只在 `status==待挂链` 时才打那一行**; 反向⑤b 期望「链上找不到本闸」, 而**链上现在真的有** (真 `gate_check.py` 命中 2 次) ⇒ n≥1 ⇒ T6 绿。
- **修法 (按 L-47 只改夹具, 判据方向一字不动)**: 反向⑤ ⇒ 「登记册副本写『待 main 挂链』+ gate_check 副本里加上本闸名」; 反向⑤b ⇒ 「登记册副本写『已挂链』+ gate_check 副本里把本闸名删干净」⇒ 两条都在【前提成立】下测【预期不成立 ⇒ 必须红】⇒ **selftest 18/18 ALL TESTS PASS**, 裸跑 rc=0 不变, `diff` 卡 `check_T6()` **逐字未动**。
- **闸**: 7 道 onepass rc 全 0 · gate_check 0 · merge 0 · closure 0 · issue_check 24 条老账。板 + 网表 + BOM 逐字节未动 ⇒ G1 仍开。
- **新铁律 L-78**: 反向用例也会过期 (前提状态一变 ⇒ 假设旧前提的反向用例**静默失效**) ⇒ **自测长期固定分数的红 = 前提漂移的信号, 不是判据漏的信号**; 修夹具要让夹具显式构造前提, 不依赖真盘当前状态; 修完必须 diff 证明判据侧逐字未动。
"""


def main():
    before = (md5(BOARD), os.path.getsize(BOARD))

    lt = open(LESSONS, encoding="utf-8").read()
    if "## ★L-78 ·" not in lt:
        shutil.copy2(LESSONS, "%s.bak_%s_%d_main_add_l78" % (LESSONS, TS, PID))
        atomic_write(LESSONS, lt + LESSONS_ADD)
        assert open(LESSONS, encoding="utf-8").read().startswith(lt[:200]), "LESSONS 前缀自证失败"
    lt2 = open(LESSONS, encoding="utf-8").read()
    assert lt2.count("## ★L-78 ·") == 1, "L-78 计数不对"
    print("LESSONS: L-78 已追加 (各 1 次) · %d B" % os.path.getsize(LESSONS))

    if os.path.exists(RLOG_PATH):
        shutil.copy2(RLOG_PATH, "%s.bak_%s_%d_main_rlog" % (RLOG_PATH, TS, PID))
    atomic_write(RLOG_PATH, RLOG_TEXT)
    assert open(RLOG_PATH, encoding="utf-8").read() == RLOG_TEXT, "round log 回读不一致"
    print("ROUND_LOG: 新建 %d B" % os.path.getsize(RLOG_PATH))

    mt = open(MEM_PATH, encoding="utf-8").read() if os.path.exists(MEM_PATH) else ""
    if "## §7 · 2026-12-04 02:3x" not in mt:
        atomic_write(MEM_PATH, mt + MEM_TEXT)
        assert open(MEM_PATH, encoding="utf-8").read().startswith(mt[:200]), "memory 前缀自证失败"
    print("memory: %s (§7)" % ("已追加" if "## §7 · 2026-12-04 02:3x" in open(MEM_PATH, encoding='utf-8').read() else "跳过"))

    after = (md5(BOARD), os.path.getsize(BOARD))
    if after != before:
        print("FATAL: 板三证变了 %s -> %s" % (before, after), file=sys.stderr)
        return 2
    print("板三证跑前跑后逐字一致: md5=%s size=%d" % after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
