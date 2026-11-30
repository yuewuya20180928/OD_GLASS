#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加 L-48 · 2026-11-30 10:5x · main (job 775d9893) · 「【落表】这个动作会【顺手改写别的已签收件】⇒ 『现状基线型自检』会因此假红 ⇒ 落表前必须先问『它会动哪些已签收件』」

纪律:
  * 只追加 · 老字一字未删 · 不代拍
  * 幂等 (marker 已存在 ⇒ 直接退出)
  * 写前备份 · 写后 md5 自证 · 老字前缀自证
"""
import hashlib
import os
import shutil
import sys

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
PAGEP = os.path.join(ROOT, "state", "LESSONS.md")
MARKER = "L-48 · ★★【落表】这个动作会【顺手改写别的已签收件】"

BLOCK = r'''

## ★L-48 · ★★【落表】这个动作会【顺手改写别的已签收件】⇒ 凡是【把现状写死成基线】的自检, 都会因此【假红】⇒ 落表前必须先问一句「它会动哪些已签收件」 ★★
★★**★实测 (★2026-11-30 10:4x~10:5x, cron job 775d9893 本机实跑·零抄任何 agent 报告★)★**★★

★**时间线 (★本 job 10:2x~10:5x 逐条本机实读★)**:

| 时刻 | 事件 | ★**本机证据 (★逐条可复跑★)** ★ |
|---|---|---|
| ★**09:51:32** ★ | ★**C4 表 `logs/iss428/c4_bucket_table_45.json` = ISS-428 签收基线版 (81,766 B · md5 `e44a1db4c3cc1bd656353db604a89470`)** ★ | ★**该 md5 与 ISS-428 签收基线逐字相同 (★`state/_apply_20260730_0750_cron775d_sign_iss428.py` 登记值★)** ★ |
| ★**10:42:13** ★ | ★★★**有人跑了 `SW/tools/build_c4_bucket_table.py --out-dir logs/iss428` ⇒ 把 ISS-428 【已签收件】直接覆盖成 85,861 B · md5 `bd14bb16f88a352bf8ff134172e2c004`** ★★★ ⇒ ★**该次运行给 45 行加上了 `geometry_version` 字段** ★ | ★**`grep -c geometry_version` = 45 · 但 main 自己的 Python 实读 (★按 row 键读★) = **0 行有该键** ★ ⇒ ★**两个读数打架 ⇒ 说明表文件在 10:42~10:51 之间又被回滚过一次★** ★ |
| ★**10:43~10:49** ★ | ★**main (webchat 会话) 自查发现「我误跑生成器造成的产物覆盖」并着手处理** ★ | ★**main 会话 transcript 10:49:17 逐字: 「现在处理我误跑生成器造成的产物覆盖」★** ★ |
| ★**10:51:32** ★ | ★**表被回滚回 ISS-428 签收基线版 (81,766 B · md5 `e44a1db4…`) ⇒ 三件产物 md5 全部回到签收基线** ★ | ★**`md5sum` 三件 = `e44a1db4…` / `c3bf0318…` / `4a0149bf…` ⇒ 与 ISS-428 签收基线逐字相同★** ★ |
| ★**10:49 (回滚前)** ★ | ★★★**ISS-434 新闸 `SW/tools/check_c4_geometry_version.py --selftest` rc=1 · 末行「❌ selftest 失败 2 项: (m) 现状基线: T1 红 / T2 红」★★** ★★★ ⇒ ★**而 ISS-434 交卷页 §B2-2 ③ 逐字写的是「rc = 0 · 末行逐字 `ALL TESTS PASS`」★** ★ | ★★**⇒ 两边打架 ⇒ 查源码才发现: (m) 那组用例断言的是「现状必须是红的」(★`check("(m) 现状基线: T1 红…", not t1j[2], …)`★) ⇒ ⇒ 【表被人加了戳 ⇒ 现状从红变绿 ⇒ (m) 反过来失败】★★ ★ |
| ★**10:52 (回滚后)** ★ | ★**同一个命令 rc=0 · 末行逐字 `ALL TESTS PASS` ⇒ 与交卷页逐字一致** ★ | ★**本 job 复跑自证 (★两次实测·前后对照★)** ★ |

★★**★⇒ 通则 (★三条·都可复用★)★★** ★
★★**① 【落表】不是【写一个新文件】, 是【重写一份别人签过收的产物】⇒ 落表前必须先答一句「这次运行会动哪些【已签收件】」★★** ★
★★**★本例的完整链条 (★一遍跑完·四个后果★)★**: ★**跑生成器 ⇒ 覆盖 ISS-428 已签收的三件产物 (json/md/before_after) ⇒ ① ISS-428 的签收基线当场失效 (md5 变了) · ② ISS-433 已签收闸 `check_c4_geometry_premise.py` 的 T1 从「表缺戳」红 变成 绿 (⇒ 【它判红的原因消失了】⇒ 一个已签收件的判据读数漂了) · ③ ISS-434 新闸 selftest 的 (m)「现状基线」用例假红 (⇒ 交卷页自称 rc=0 与实跑 rc=1 打架) · ④ 「板只改一次」的留证链里多一次产物重写★★★★** ★
★★**② 凡是【把现状写死成基线】的自检 (★本例 = (m) 那 5 条 check★), 都是【自指脆弱】的 ⇒ 它们隐含一个前提: 「现状不会被任何人顺手改掉」⇒ ⇒ 【这个前提一旦不成立, 失败的是【现状】不是【闸】⇒ 排查顺序必须是: 先查现状变没变, 再查闸坏没坏】★★** ★
★★**★配套纪律 (★本例可执行★)★**: ★**签收任何带 selftest 的交付物时, 【必须把 selftest 的期望值方向逐条读一遍】—— 若某条用例的语义是「现状应该红」, 那么它【一红就可能是现状被人修绿了】, 而不是闸坏了 ⇒ ★**凡此类用例, selftest 的失败信息里【必须打印现状的 md5】, 否则读者无从判断是「闸坏」还是「现状变」★★** ★
★★**③ 「交卷页自称的 rc」与「本机实跑的 rc」打架时, 【先查产物 md5 与签收基线的差】, 再查闸源码, 最后才怀疑 agent 报错 ⇒ 本例若按「agent 报错」处理, 就会去【改一个没坏的闸】⇒ 反而破坏现状★** ★

★★**★⇒ 与 L-38 / L-39 / L-40 / L-45 / L-46 合看 (★共性补一句★)★★**: ★**L-38 被当作事实依据的东西要现跑现算 · L-39 机器块赢 · L-40 闸红先验真伪 · L-45 签收 ≠ 口径成立 · L-46 签收归派活方 ⇒ ⇒ ★★【共性 = 【凡是被【当作基线 / 期望值 / 现状】的东西, 都是【一次性的快照】⇒ 别人一旦动了它, 你手里的判据就会【指向另一个世界】⇒ ⇒ 所以每一次比较之前, 必须先【确认两边指的是同一个世界】(★对拍 md5 + 对拍 mtime★) ⇒ ★★否则你测的不是【东西变了】, 是【你换了参照系】】★★** ★ ★

★★**★⇒ 与 L-44 合看 (★本例又一条实例★)★★**: ★**L-44 说「判有没有交卷只看盘上产物」⇒ ★**本例是它的【反面】: 盘上有产物 ≠ 产物还是【交卷时那个】⇒ ⇒ ★**所以「查盘上产物」必须查【md5 + mtime】, 不是查【在不在】】★★** ★ ★
'''


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if not os.path.exists(PAGEP):
        print("FATAL: page missing")
        return 2
    before = open(PAGEP, encoding="utf-8").read()
    if MARKER in before:
        print("IDEMPOTENT: marker already present, skip")
        return 0

    before_md5 = md5(PAGEP)
    bak = PAGEP + ".bak_20261130_1055_cron775d_l48"
    shutil.copy2(PAGEP, bak)

    with open(PAGEP, "a", encoding="utf-8") as fh:
        fh.write(BLOCK)

    after = open(PAGEP, encoding="utf-8").read()
    if not after.startswith(before):
        print("FAIL: 老字前缀被改 (不是纯追加)")
        shutil.copy2(bak, PAGEP)
        return 1
    if MARKER not in after:
        print("FAIL: marker missing after write")
        shutil.copy2(bak, PAGEP)
        return 1

    print("OK 写入 L-48")
    print("  page md5: %s -> %s" % (before_md5, md5(PAGEP)))
    print("  lines: %d -> %d" % (before.count("\n") + 1, after.count("\n") + 1))
    print("  老字前缀逐字未变: True")
    print("  备份: %s" % os.path.basename(bak))
    return 0


if __name__ == "__main__":
    sys.exit(main())
