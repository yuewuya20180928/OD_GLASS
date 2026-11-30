#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★2026-11-30 13:20 main (webchat 会话): 往 projects/smart_glasses/state/LESSONS.md 追加 L-51

★★【★为什么值得单独一条★】★★
★★ ★**同一个错我犯了两次 (ISS-436 的 cont1 任务书 + ISS-439 的 cont1/cont2 任务书), 都是被 agent 纠正的**
★★ ★**⇒ 它不是「agent 跑偏」, 是【main 写任务书时的系统性误判】⇒ 必须落成铁律, 否则下一次续派还会犯**
★★ ★**⇒ 而且它同时暴露一个更隐蔽的问题: 【我写错的东西, 被写进【任务书】这个【权威载体】⇒
★★ ★**   下一个读任务书的人 (agent 或另一个 job) 会把它当【题面口径】照抄】★★ ★ ★

★★【★L-51 · 「to=main」不等于「waiting_on=main」⇒ needs_from 落【等 main 裁】时 `waiting_on` 必须写 `agent`★★】★★
★★**实测 (★2026-11-30 10:35 与 12:35, main (webchat 会话) 两次派活·两次被 agent 纠正·★自曝·★)★**: ★
★★ ★**第一次 (ISS-436 cont1)**: ★**main 在任务书里写「needs_from (key 用 `iss436_` 前缀 · `to=main` ·
★★ ★**   `waiting_on=main`)」⇒ ★**mech-lead 落成 `to=main` + `waiting_on=agent`, 并在交卷页 §B4.2 逐字说明理由** ★
★★ ★**第二次 (ISS-439 cont1/cont2)**: ★**同一处写法 ⇒ 同一处纠正 ⇒ 「这是 agent 第二次改对 main 派活书里的
★★ ★**   同一个缺陷 (★第一次是 ISS-436★)」** ★ ★
★★ ★**★main 实读 `state/merge.py` 逐字核实了它的理由 (★零抄 agent 报告★)★**: ★**
★★ ★**   L310 注释逐字: 「waiting_on: agent(等另一个总工) | boss | vendor | jbd (等外部)」** ★
★★ ★**   L324 判据逐字: `"waiting_external" if waiting_on != "agent" else "pending"`** ★
★★ ★**   ⇒ ⇒ ★**`waiting_on=main` ⇒ 因为 `main != "agent"` ⇒ 会被判成「等外部」** ★
★★ ★**   ⇒ ⇒ ★**那几条会落进「等外部(老板/原厂/JBD, 不算谁的锅)」桶** ★
★★ ★**   ⇒ ⇒ ★**反过来让 main 看着像在等外部 —— 而等的人正是 main 自己** ★
★★ ★**   ⇒ ⇒ ★**落 `agent` 才是对的** ★ ★
★★ ★**★main 本机实跑验证 (ISS-439 cont2 交卷后)★**: ★**merge 后那 2 条 need 的读数 =
★★ ★**   `state=pending` + `waiting_on=agent` ⇒ 落「等另一个总工」桶 · 等外部桶仍 27 条未变 · 未新增** ★ ★
★★ ★**★⇒ 纪律 (★本轮实跑有效★)★**: ★
★★ ★**① 「谁拍」有两层, 别混**: ★**`to` = 【这条 need 交给谁答】; `waiting_on` = 【它在等哪一类对象】**
★★ ★**   ⇒ ★**归 main 裁 ⇒ `to=main` + `waiting_on=agent` (main 是另一个总工)** ★
★★ ★**   ⇒ ★**归老板 ⇒ `to=boss` + `waiting_on=boss`** ★
★★ ★**   ⇒ ★**归外部 (原厂/供应商/JBD) ⇒ `waiting_on ∈ {vendor, jbd}`** ★
★★ ★**   ⇒ ★**`waiting_on` 的取值域只有 4 个 (agent / boss / vendor / jbd) —— 【main 不在取值域里】** ★ ★
★★ ★**② ★**写任务书时, 凡是要 agent 登记 needs_from, 必须把 `waiting_on` 的取值域写清 (★用 `agent`·不要写 main★)★**
★★ ★**   ⇒ ★**否则 agent 照抄任务书就会落错桶 (★或者像这两次一样, 靠 agent 自己纠正★)** ★
★★ ★**③ ★**任务书是【权威载体】⇒ 【main 自己写错的口径会被当成题面照抄】⇒ ★**派活前必须自己跑一遍 merge 看落桶** ★
★★ ★**   (★这与 L-48 同源: 【我写的东西会变成别人的输入】★) ★ ★
★★ ★**④ ★**agent 纠正派活书时, 【要核它的理由再采纳】(★不能因为"它说得有道理"就采★)** ★
★★ ★**   ⇒ ★**本轮 main 实读 merge.py 的注释行 + 判据行逐字核实 ⇒ 确认它对 ⇒ 采纳并登记 (★台账 note 里写清
★★ ★**   「派活书那一格是 main 写错的·不是 agent 跑偏」★)** ★ ★
★★ ★**★⇒ 一句话通则★**: ★**★「要 main 答」有两个字段, 一个说【交给谁】(to), 一个说【等哪类对象】
★★ ★**(waiting_on) ⇒ ★**把 to 的值抄进 waiting_on 是最自然的一种错, 而它恰好会改变【等外部 vs 等总工】
★★ ★**的落桶 ⇒ ⇒ 落表前必须【现读 merge.py 的判据行】, 不能靠直觉推断★★ ★ ★
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(HERE, "LESSONS.md")
BAK = LESSONS + ".bak_20261130_1320_main_l51"

BLOCK = '''

## ★L-51 · ★★【★「to=main」不等于「waiting_on=main」⇒ needs_from 落【等 main 裁】时 `waiting_on` 必须写 `agent`★★】★★
★★**实测 (★2026-11-30 10:35 与 12:35, main (webchat 会话) 两次派活·两次被 agent 纠正·★自曝·★)★**: ★
★★ ★**第一次 (ISS-436 cont1)**: ★**main 在任务书里写「needs_from (key 用 `iss436_` 前缀 · `to=main` ·
★★ ★**   `waiting_on=main`)」⇒ ★**mech-lead 落成 `to=main` + `waiting_on=agent`, 并在交卷页 §B4.2 逐字说明理由** ★
★★ ★**第二次 (ISS-439 cont1/cont2)**: ★**同一处写法 ⇒ 同一处纠正 ⇒ 「这是 agent 第二次改对 main 派活书里的
★★ ★**   同一个缺陷 (★第一次是 ISS-436★)」** ★ ★
★★ ★**★main 实读 `state/merge.py` 逐字核实了它的理由 (★零抄 agent 报告★)★**: ★**
★★ ★**   L310 注释逐字: 「waiting_on: agent(等另一个总工) | boss | vendor | jbd (等外部)」** ★
★★ ★**   L324 判据逐字: `"waiting_external" if waiting_on != "agent" else "pending"`** ★
★★ ★**   ⇒ ⇒ ★**`waiting_on=main` ⇒ 因为 `main != "agent"` ⇒ 会被判成「等外部」** ★
★★ ★**   ⇒ ⇒ ★**那几条会落进「等外部(老板/原厂/JBD, 不算谁的锅)」桶** ★
★★ ★**   ⇒ ⇒ ★**反过来让 main 看着像在等外部 —— 而等的人正是 main 自己** ★
★★ ★**   ⇒ ⇒ ★**落 `agent` 才是对的** ★ ★
★★ ★**★main 本机实跑验证 (ISS-439 cont2 交卷后)★**: ★**merge 后那 2 条 need 的读数 =
★★ ★**   `state=pending` + `waiting_on=agent` ⇒ 落「等另一个总工」桶 · 等外部桶仍 27 条未变 · 未新增** ★ ★
★★ ★**★⇒ 纪律 (★本轮实跑有效★)★**: ★
★★ ★**① 「谁拍」有两层, 别混**: ★**`to` = 【这条 need 交给谁答】; `waiting_on` = 【它在等哪一类对象】**
★★ ★**   ⇒ ★**归 main 裁 ⇒ `to=main` + `waiting_on=agent` (main 是另一个总工)** ★
★★ ★**   ⇒ ★**归老板 ⇒ `to=boss` + `waiting_on=boss`** ★
★★ ★**   ⇒ ★**归外部 (原厂/供应商/JBD) ⇒ `waiting_on ∈ {vendor, jbd}`** ★
★★ ★**   ⇒ ★**`waiting_on` 的取值域只有 4 个 (agent / boss / vendor / jbd) —— 【main 不在取值域里】** ★ ★
★★ ★**② ★**写任务书时, 凡是要 agent 登记 needs_from, 必须把 `waiting_on` 的取值域写清 (★用 `agent`·不要写 main★)★**
★★ ★**   ⇒ ★**否则 agent 照抄任务书就会落错桶 (★或者像这两次一样, 靠 agent 自己纠正★)** ★
★★ ★**③ ★**任务书是【权威载体】⇒ 【main 自己写错的口径会被当成题面照抄】⇒ ★**派活前必须自己跑一遍 merge 看落桶** ★
★★ ★**   (★这与 L-48 同源: 【我写的东西会变成别人的输入】★) ★ ★
★★ ★**④ ★**agent 纠正派活书时, 【要核它的理由再采纳】(★不能因为"它说得有道理"就采★)** ★
★★ ★**   ⇒ ★**本轮 main 实读 merge.py 的注释行 + 判据行逐字核实 ⇒ 确认它对 ⇒ 采纳并登记 (★台账 note 里写清
★★ ★**   「派活书那一格是 main 写错的·不是 agent 跑偏」★)** ★ ★
★★ ★**★⇒ 一句话通则★**: ★**★「要 main 答」有两个字段, 一个说【交给谁】(to), 一个说【等哪类对象】
★★ ★**(waiting_on) ⇒ ★**把 to 的值抄进 waiting_on 是最自然的一种错, 而它恰好会改变【等外部 vs 等总工】
★★ ★**的落桶 ⇒ ⇒ 落表前必须【现读 merge.py 的判据行】, 不能靠直觉推断★★ ★ ★
'''


def main() -> int:
    with open(LESSONS, "r", encoding="utf-8") as f:
        txt = f.read()
    if "L-51" in txt:
        print("SKIP: L-51 已存在 (幂等)")
        return 0
    shutil.copy2(LESSONS, BAK)
    before_len = len(txt)
    with open(LESSONS, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    with open(LESSONS, "r", encoding="utf-8") as f:
        txt2 = f.read()
    if not txt2.startswith(txt):
        shutil.copy2(BAK, LESSONS)
        print("FAIL: 老字被改动 ⇒ 已回滚", file=sys.stderr)
        return 2
    if "L-51" not in txt2:
        shutil.copy2(BAK, LESSONS)
        print("FAIL: L-51 未落盘 ⇒ 已回滚", file=sys.stderr)
        return 3
    print("OK: 已追加 %d 字节 · 备份 %s" % (len(txt2) - before_len, os.path.basename(BAK)))
    print("新增: L-51 (to=main 不等于 waiting_on=main ⇒ 等 main 裁必须写 agent)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
