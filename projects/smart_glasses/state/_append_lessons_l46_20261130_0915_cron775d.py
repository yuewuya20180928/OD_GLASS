#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加 · state/LESSONS.md · L-46 · 2026-11-30 09:1x · main (job 775d9893)

纪律: 只追加 · 老字一字未删 · 幂等 (marker 已存在 ⇒ 跳过) · 写前备份 · 写后 marker + 前缀自证
"""
import os
import shutil
import sys

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
PAGEP = os.path.join(ROOT, "state", "LESSONS.md")
MARKER = "## ★L-46 · ★★"

BLOCK = r'''

## ★L-46 · ★★「签收归派活方」+ ★★「internal = 0 ≠ 无事可做 ⇒ 真正的动作是【签收已交卷的单】」★★ ★★
★★**实测 (★2026-11-30 08:5x~09:1x, cron 775d9893 (本 job) 现场·零抄任何 agent 报告★)★**: ★★**`advance.py --json` 的 internal = 0** ⇒ ★**三个总工名下【一条 open 单都没有】⇒ 按「步骤 2 只处理 internal」的机械读法, 本轮应该【零动作】** ★
★★**但盘上的实况是: 本 job 07:48 / 08:0x 派出去的 ISS-431 (hw-lead) / ISS-432 (mech-lead) 已在 08:0x 前后【交卷完毕】, 而台账还停在 `fixing` ⇒ ⇒ 派活方不签收, 这两单就永远吊在 `fixing`, 也就永远占着该 agent 的「在飞」名额** ★
★★**⇒ 通则一 (★地界★)**: ★★**两个 job 同时在跑时, 【谁派的单谁签收】—— 兄弟 job `fb67af40` 派的单 (本轮 ISS-433) 由它签, 本 job 派的单 (本轮 ISS-431 / ISS-432) 由本 job 签; ★跨地界签收 = 改别人的判据 = 破 L-37 (队列地界要写进文件)★** ★
★★**⇒ 通则二 (★动作优先级★)**: ★★**`internal = 0` 不是「本轮无事可做」, 而是「本轮【没有新的可派单】」⇒ 本轮真正该做的是【签收已经交卷、但台账还停在 fixing 的那几条】—— ★★台账的 `fixing` 语义是【在飞】, 一旦交卷它就【过期】, 而这个过期只有派活方会去修** ★ ★
★★**⇒ 通则三 (★签收 = 独立复核, 不是转述★)**: ★★**签收不能抄 agent 报告的机器读数 ⇒ 必须自己跑一遍**: 本轮对 ISS-431 / ISS-432 各跑了 ① 新闸 `--selftest` (★rc=0 + 末行 `ALL TESTS PASS` + 反向用例 15/15 与 4/4★) ② 同闸裸跑 (★rc=1 = 红的是现状, 不是闸坏★) ③ `grep -c` 零挂链 ④ 交付物 md5 本机实算 ⑤ 板三证 + 三张真源表逐字未变 ⑥ 分片命中数 + 【别人的分片命中 = 0】的跨域污染检查 ⇒ ★★再签** ★
★★**⇒ 通则四 (★老板看的那一页 = 唯一入口★)**: ★★**判决一变, 那一页必须【当轮回写】, 否则「覆盖闸全绿」只是【覆盖没漏】, 不代表【内容没过期】(★L-43 的延续★) ⇒ 本轮追加块 追加-19/20 把「ISS-431 在跑」这句过期话术换成了「板侧清单还差 9 条 / MECH 验收清单只有 12/25 有牙齿」两个精确数, 并且落盘后复跑闭环闸 rc=0** ★
★★**⇒ 与 L-36 / L-37 / L-40 / L-43 / L-45 合看 (★共性补一句★)**: ★**L-36 internal=0 分三档 · L-37 队列地界写进文件 · L-40 闸红先验真伪 · L-43 覆盖 ≠ 新鲜 · L-45 签收 ≠ 口径成立 ⇒ ⇒ ★★【共性 = 【凡是由【另一个 job / 另一个 agent】产生的东西, 都必须【现读它 + 现跑它】再落自己的判据; 【自己派出去的单】也一样 —— 派活不是交出去的活, 交卷也不是签收】★★ ★★**
'''


def main() -> int:
    with open(PAGEP, "r", encoding="utf-8") as f:
        txt = f.read()
    if MARKER in txt:
        print("SKIP: marker 已存在 (幂等)")
        return 0
    bak = PAGEP + ".bak_20261130_0915_cron775d_l46"
    shutil.copy2(PAGEP, bak)
    with open(PAGEP, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    with open(PAGEP, "r", encoding="utf-8") as f:
        txt2 = f.read()
    if MARKER not in txt2:
        print("FAIL: marker 未落盘", file=sys.stderr)
        return 2
    if not txt2.startswith(txt):
        print("FAIL: 老字被改动 (前缀对不上)", file=sys.stderr)
        return 3
    print("OK: 已追加 %d 字节 (bak=%s)" % (len(BLOCK.encode("utf-8")), os.path.basename(bak)))
    print("总字节: %d → %d" % (len(txt.encode("utf-8")), len(txt2.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
