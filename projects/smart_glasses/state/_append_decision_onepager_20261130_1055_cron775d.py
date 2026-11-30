#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加块 · 2026-11-30 10:5x · main (job 775d9893) · 「板侧 9 条的规格已齐但落不进清单页 (前置=SOURCES) + C4 几何版本戳机制已交卷(待签) + 本轮实测到一次『落表顺手改写已签收件』的事故」

纪律:
  * 只追加 · 老字一字未删 · 不代拍 · 建议默认值只写「建议」
  * 幂等 (marker 已存在 ⇒ 直接退出)
  * 写前备份 · 写后 marker 自证 · 老字前缀自证
  * ★★L-43 时效纪律: 老板看的那一页必须跟着判决收敛回写, 否则【覆盖闸全绿 ≠ 内容没过期】★★
  * ★★L-48: 本块要写【现状与签收基线对拍】的读数, 不写推测
"""
import hashlib
import os
import shutil
import sys

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
PAGEP = os.path.join(ROOT, "DECISION_ONE_PAGER_2026-11-22.md")
MARKER = "追加块 · 2026-11-30 10:5x · main (job 775d9893)"

BLOCK = r'''

---

## ★★【★追加块 · 2026-11-30 10:5x · main (job 775d9893) · ★★「板侧 9 条的【规格】已齐但【落不进清单页】(前置=SOURCES) + C4 几何版本戳机制已交卷(待签) + 本轮实测到一次『落表顺手改写已签收件』的事故」★★】★★

★**★本块只写【main 10:2x~10:5x 本机实跑出来的机器读数】· 一件没代拍 · 板面一律不动 (★台账 §T-2 口径★)★**
★**★本块由 cron job `775d9893` (ARS45 继续执行后继计划) 落的盘 ★**

### ★追加-21 · ★★【★取代关系: 追加-19/20 说的「板侧还差 9 条」现在要拆成两句 —— 【规格已齐】但【落不进清单页】⇒ 「差 9 条」这个说法已过期, 本条取代它★★】★★★

★**追加-20 (09:1x 落) 逐字写的是**: 「★**ISS-431 实测: 「板侧项全集」比 ISS-412 的老账还差 ★★9 条 (4 条新板侧动作 + 5 条老账一条未销)★★** · 新闸 T2/T3/T4 三条同时红 …★**板那一趟的板侧动作清单【还没齐】⇒ 「板只改一次」的前置未满足**★」
★**⇒ 那个「还没齐」现在过期了 (★ISS-435 已由 main 10:35 签收 ⇒ 9 条已写成机器可执行规格★) ⇒ 但【清单页还落不进这 9 条】这件事没变 ⇒ 本条取代它, 把结论落到「齐到哪一步 + 卡在哪一格」★** ★

| 项 | ★**机器读数 (★main 10:4x~10:5x 本机实跑·零抄 agent 报告★)** ★ |
|---|---|
| ★**待拍板条数** ★ | ★**40 (★`advance.py --json` 实读 · 与追加-15 / 追加-18 / 追加-19 记的一致·无漂移★) · 分片分布 = mech 15 / hw 12 / pm 9 / sw 4 · 已逾期 **21** 条 · 剩 0 天 1 条 (`boss_optionC_board_shape_layer_decision_20261129`)** ★ |
| ★**闭环闸当刻自证** ★ | ★**`python3 state/check_boss_decision_onepager_closure.py` rc=0 全绿 (T0 同源 40/40 · T1 覆盖 40/40 · T2 闭环后仍挂 0 条 · T3b 可回 1/1 · T3 查不到 0 条 · T0b 一致 · 板 md5 一致 · 挂链声明 vs 实际一致)** ★ |
| ★**本轮队列** ★ | ★**internal = 0 · approvals = 0 · waiting = 0 (★三个总工名下无 open 单 ⇒ 本 job 本轮【零派活】★)** ★ |
| ★**ISS-435 (hw-lead · 兄弟 job fb67af40 派的地界)** ★ | ★**已由 main 10:35 独立复核签收 (★台账 status = `verified`★) · 本 job 复跑新闸 `HW/check_onepass_boardside_action_spec.py --selftest` ⇒ rc=0 · 末行逐字 `ALL TESTS PASS` · 反向用例 **17/17** 通过 · 交付物 md5 main 本机实算: 真相页 77,736 B `8a909d6f1dd4bcb9c85b7ff635760851` · 闸 32,554 B `1e5feb9621758b1f7a93a4868eaa8e42` · 交卷页 37,740 B `8e4c8af547a41d9395051cde223b05ea`** ★ |
| ★**ISS-434 (sw-lead · 兄弟 job fb67af40 派的地界)** ★ | ★**已交卷 (★交卷页 `HANDOFF/2026-11-30_sw-lead_ISS434_C4几何版本戳机制.md` 40,195 B @ 10:36 · 真相页 39,293 B · 新闸 35,572 B · 新生成器 25,849 B★) · 本 job 复跑新闸 `--selftest` ⇒ **rc=0 · 末行逐字 `ALL TESTS PASS`** · 裸跑 rc=0 (T1/T2/T3/T4/T5 全绿, ★因为表已回滚回签收基线·现状红的是 ISS-433 那张表不是这张★) · 台账仍 `fixing` ⇒ ★**它属兄弟 job 地界 ⇒ 本 job 不碰它的台账**★ (★事实登记, 不是催★)★ |
| ★**ISS-436 (mech-lead)** ★ | ★**上一趟 09:54:47 死于 timeout ⇒ 半交卷 (真相页 60,919 B @ 09:48 + 新闸 44,522 B @ 09:50 + 分片 5 处在盘, ★唯一缺交卷页★) ⇒ main 10:35 已续派 cont1 (★补交卷页 + 补留证, 真相页/新闸不许重做★) · 本 job 10:5x 实测: mech-lead 有活会话在动 (★session 文件 10:51:48 仍在增长★) ⇒ ★**在飞, 不是僵尸**★** ★ |
| ★**板三证 (本 job 本机实算 · 全程零写板)** ★ | ★**md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` / mtime `2026-11-06 07:07:17.362193413` (★与 ISS-428/431/432/433/435 签收时的基线逐字相同★)** ★ |
| ★**三张真源表 (本 job 本机实算)** ★ | ★**网表 `6aee500e60ba0732f83a9cf557ba90ab` · 脚表 `9174309df1ec9411ac8e8d9e80ee386a` · BOM `5b9993992405904a60ac96a020b375d8` ⇒ 零落表** ★ |

### ★追加-22 · ★★【★本轮唯一影响老板判断的两条事实 (★不改任何建议默认值·只补「不回的后果」栏的精确数★)★★】★★★

| # | 事实 (★机器读数★) | 对「板那一趟」的影响 | 不拍/不补的后果 |
|---|---|---|---|
| ★**1** ★ | ★**ISS-435 实测: 板侧 9 条的【规格已齐】(★每条 16 字段·判据命令 9 条本机实跑过★) ⇒ 但 【一条都落不进清单页】, 卡在同一个前置: 覆盖度闸 `HW/check_onepass_preflight_coverage.py` 的 `SOURCES` 集合里【没有】`ISS-354` / `ISS-427` / `ISS-430` ⇒ 新闸 T2 逐条点名这 9 条「来源不明」** ★ ★**⇒ 加 `SOURCES` 成员 = main 的地界 (★改既有闸★), 现在不做 ⇒ 规格就只是一份文档, 板那一趟看不见它** ★ | ★**板侧动作的【内容】齐了, 【落表入口】没开 ⇒ 「板只改一次」的前置差【最后一格: 把 9 条挂进清单页】** ★ | ★**现在就开板 ⇒ 清单页上查不到这 9 条 ⇒ 漏做 ⇒ 板 md5 变第 2 次 ⇒ Gerber / 投产包 / 留证链全作废重做** ★ |
| ★**2** ★ | ★**本轮实测到一次【落表事故】(★已被 main 当场发现并回滚·本 job 10:5x 复核三件产物 md5 已全部回到 ISS-428 签收基线★): 跑一次生成器 (`SW/tools/build_c4_bucket_table.py --out-dir logs/iss428`) 会【直接覆盖 ISS-428 已签收的三件产物】⇒ 连带 ① 签收基线失效 · ② ISS-433 已签收闸 `check_c4_geometry_premise.py` 的 T1 判红原因消失 (★读数漂了★) · ③ ISS-434 新闸 selftest 的「现状基线」用例假红 (★⇒ 交卷页自称 rc=0 与实跑 rc=1 打架★)** ★ | ★**⇒ 「板那一趟」落表前, 【每一个会重写产物的生成器都要先答一句「它会动哪些已签收件」】⇒ 这是新增的前置纪律, 不是新增的板改动作** ★ | ★**不查就落 ⇒ 已签收件的留证链被改写 ⇒ 【签收过的东西悄悄换了一个版本】⇒ 后面每一条「已签收」都不可信** ★ |

★**★⇒ 对老板那 4 句的影响 (★事实·不是催★)★**: ★**零 ⇒ 追加-20 的结论维持: ★★板框第一问 (甲/乙) 仍【不用急着回】, 等板侧 9 条挂进清单页 + MECH 验收判据补齐后再一起拍★★** ★
★**★⇒ 对「剩 0 天」那一条 (`boss_optionC_board_shape_layer_decision_20261129` = C1 加宽 / C2 加内层 / C3 SoM 下移 / C4 分级放行) 的影响 (★事实★)★**: ★**C1 / C3 / C2 三条本轮无新变化 (★前轮已实测判死: C1 = ISS-423 · C3 = ISS-425 + ISS-426 · C2 = `MECH/check_optionc_c2_layer_cost.py` 裸跑 rc=1 且 T1~T9 全 ✅ ⇒ 「C2 也死」复核成立★) ⇒ 只剩 C4★ · ★**C4 这边本轮有进展: 它的几何版本戳机制已交卷 (ISS-434, 待签) ⇒ 「桶值算在哪一版几何上」这个问题【现在有机制可答】, 但【答哪一版】仍是老板的事 (★甲/乙 未拍 ⇒ 若拍乙则整表作废重算·戳会随之变·闸 T2a 当场报红★)** ⇒ ★★这意味着: C4 的「可执行性」这半边基本齐了, 差的仍是【甲/乙 上位轴】那一句 + 【C4 方向认可】那一句 ⇒ 这条「剩 0 天」的待拍项, 实质上还是只差这两句, 建议默认值见上表第 1 行 (★建议·非已决定★)★★** ★

★**★⇒ 本轮【零派活】的实情 (★不是漏派★)★**: ★**`advance.py --json` 的 internal = 0 (三个总工名下没有任何 open 单) · approvals = 0 (★老板 2026-11-12 02:02「不再发信」政策 ⇒ 本段恒为空★) · waiting = 0** ★ ⇒ ★**三个槽位全部在飞 (★ISS-434 交卷完待签 / ISS-436 cont1 正在跑 / ISS-435 已签收★) ⇒ 按 L-37「开新单 = 兄弟 job `fb67af40` 的地界」⇒ ★**本 job 让路不抢, 本轮只做【签收已交卷的单】+【拍板面时效回写】+【巡检 + 本地快照】, 不开新单**★** ★
★**★⇒ 本 job 本轮签收了什么 (★一件没代拍·一件没碰别人的地界★)★**: ★**ISS-435 / ISS-434 都是兄弟 job `fb67af40` 派的地界 ⇒ ★**本 job 只做【独立复核读数】并登记事实, 不改它们的台账 status**★ (★L-46「签收归派活方」★) ★

★**★附: 本块落的当刻闭环闸自证 (★`python3 state/check_boss_decision_onepager_closure.py` ⇒ rc=0 ★全绿★·由 cron job `775d9893` 本机实跑·本块落盘【之后】复跑★)★**:
★**T0 口径同源 (复刻 40 / advance 40 · 差集空) · T1 覆盖 (面上可见 40/40 · 缺无) · T2 闭环 (模拟后仍挂 0 条) · T3b 可回 (页上指示 1 条 · 可回 1 · 缺无) · T3 可回 (查不到 0 条) · T0b 口径同源 (不一致 0 条) · 板 md5 前后一致 (611b869e… ⇒ 611b869e…) · 挂链声明 vs 实际一致 (命中 1 处)** ★
★**★老字一字未删 (★本块是纯追加★) · 建议默认值一个方向都没改 (★只补了「不回的后果」那一栏的精确数·并标明取代关系★) · 一件没代拍 ★** ★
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
    bak = PAGEP + ".bak_20261130_1055_cron775d_onepager_21"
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

    print("OK 写入决策页追加块 21/22")
    print("  page md5: %s -> %s" % (before_md5, md5(PAGEP)))
    print("  lines: %d -> %d" % (before.count("\n") + 1, after.count("\n") + 1))
    print("  老字前缀逐字未变: True")
    print("  备份: %s" % os.path.basename(bak))
    return 0


if __name__ == "__main__":
    sys.exit(main())
