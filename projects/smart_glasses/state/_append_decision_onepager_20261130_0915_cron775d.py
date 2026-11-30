#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加块 · 2026-11-30 09:1x · main (job 775d9893) · 「本轮签收 ISS-431/432 ⇒ 板侧清单还差 9 条 + MECH 验收清单只有 12/25 有牙齿」

纪律:
  * 只追加 · 老字一字未删 · 不代拍 · 建议默认值只写「建议」
  * 幂等 (marker 已存在 ⇒ 直接退出)
  * 写前备份 · 写后立刻 marker 自证 · 老字前缀自证
  * ★★L-43 时效纪律: 老板看的那一页必须跟着判决收敛回写, 否则【覆盖闸全绿 ≠ 内容没过期】★★
"""
import os
import shutil
import sys

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
PAGEP = os.path.join(ROOT, "DECISION_ONE_PAGER_2026-11-22.md")
MARKER = "追加块 · 2026-11-30 09:1x · main (job 775d9893)"

BLOCK = r'''

---

## ★★【★追加块 · 2026-11-30 09:1x · main (job 775d9893) · ★★「本轮不是派活, 是签收 ⇒ 板那一趟的前置清单还差 9 条 + MECH 验收清单只有 12/25 有牙齿」★★】★★

★**★本块只写【main 09:0x 本机实跑出来的机器读数】· 一件没代拍 · 板面一律不动 (★台账 §T-2 口径★)★**
★**★本块由 cron job `775d9893` (ARS45 继续执行后继计划) 落的盘 ★**

### ★追加-19 · ★★【★取代关系: 追加-18 那句「ISS-431 在跑」已过期 (★它不是漏跑, 是 08:0x 交卷完·main 09:0x 补签收★)⇒ 本条取代它★★】★★★

★**追加-18 (07:4x 落) 逐字写的是**: 「★**板侧项全集本身还没审完 (ISS-431 在跑) ⇒ 甲/乙 两问【不用急着回】, 等这两条交卷后, 页上会给出【板那一趟的完整清单】再一起拍★★**」
★**⇒ 那个「在跑」现已过期 (★ISS-431 / ISS-432 08:0x 前后都已交卷·main 09:0x 本机实跑复核后签收 ⇒ 台账 status = `verified`★)⇒ 本条取代它, 并把结论落到「还差几条 / 差在哪」★** ★

| 项 | ★**机器读数 (★main 09:0x 本机实跑签收·零抄 agent 报告★)** ★ |
|---|---|
| ★**待拍板条数** ★ | ★**40 (★`advance.py --json` 实读 · 与追加-15 / 追加-18 记的一致·无漂移★) · 分片分布 = hw 12 / mech 15 / pm 9 / sw 4 · 已逾期 **21** 条 · 剩 0 天 1 条 (`boss_optionC_board_shape_layer_decision_20261129`)** ★ |
| ★**闭环闸当刻自证** ★ | ★**`python3 state/check_boss_decision_onepager_closure.py` rc=0 全绿 (T0 同源 40/40 · T1 覆盖 40/40 · T2 闭环后仍挂 0 条 · T3b 可回 1/1 · T3 查不到 0 条 · T0b 一致 · 板 md5 一致 · 挂链声明 vs 实际一致)** ★ |
| ★**本轮队列** ★ | ★**internal = 0 · approvals = 0 · waiting = 0 (★三个总工名下无 open 单 ⇒ 本 job 本轮【零派活】· 签收是本轮唯一动作★)** ★ |
| ★**ISS-431 签收读数 (hw-lead · 本 job 07:48 派出)** ★ | ★**新闸 `HW/check_onepass_boardside_universe_delta.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS` · 反向用例 **15/15** 通过 · 同闸裸跑 rc=1 (★T1/T5/T6/T7 ✅ · T2/T3/T4 ❌ = 红的是现状★) · 零挂链 (`grep -c` = 0) · 交付物 md5 main 实算: 真相页 60,104 B `0da04083…` · 闸 47,062 B `7deed00f…` · 交卷页 48,249 B `e1f4f0c9…`** ★ |
| ★**ISS-432 签收读数 (mech-lead · 本 job 08:0x 派出)** ★ | ★**新闸 `MECH/check_onepass_acceptance_teeth.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS` · 反向用例 **4/4** 通过 · 同闸裸跑 rc=1 (★T2 红 6 件「stdout 判红但 rc=0」· T3 红 12 件「恒真断言 / 缺命令」· T4/T5/T6 ✅★) · 零挂链 (`grep -c` = 0) · 交付物 md5 main 实算: 真相页 55,590 B `62d699e2…` · 闸 39,865 B `7bf339a1…` · 交卷页 42,937 B `9fbc1ab1…`** ★ |
| ★**板三证 (签收前后一致)** ★ | ★**md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` / mtime `2026-11-06 07:07:17.362193413` (★零写板★) · 网表 `6aee500e…` / 脚表 `9174309d…` / BOM `5b999399…` 逐字未变** ★ |
| ★**分片只动自己的** ★ | ★**`hw.yaml` (08:06) 命中 `iss431` 15 处 · `mech.yaml` (08:05) 命中 `iss432` 9 处 · pm.yaml / sw.yaml 命中 = 0 (★零跨域污染★)** ★ |
| ★**ISS-433 (sw-lead)** ★ | ★**已交卷 (08:4x) 但台账仍 `fixing` ⇒ 它是兄弟 job `fb67af40` 派的地界 ⇒ ★**本 job 不碰它的台账**★ (★事实登记, 不是催★)** ★ |
| ★**一件没代拍** ★ | ★**ISS-431 的 8 问 / ISS-432 的 10 问全部登记在 needs_from (★to=main★) · 板框三选一未拍 · 恒真闸走方案 A(包装闸)还是 B(加 `--strict`) 未选 · 两道新闸挂不挂未决** ★ |

### ★追加-20 · ★★【★本轮唯一影响老板判断的两条事实 (★不改任何建议默认值·只补「不回的后果」栏的精确数★)★★】★★★

| # | 事实 (★机器读数★) | 对「板那一趟」的影响 | 不拍/不补的后果 |
|---|---|---|---|
| ★**1** ★ | ★**ISS-431 实测: 「板侧项全集」比 ISS-412 的老账还差 ★★9 条 (4 条新板侧动作 + 5 条老账一条未销)★★** · 新闸 T2/T3/T4 三条同时红 (★T4 = 「来源单」不在 `SOURCES` 里 ⇒ ★★就算 main 现在把 item 加进清单页, 也会被 P4 挡回来★)★ | ★**板那一趟的板侧动作清单【还没齐】⇒ 「板只改一次」的前置未满足** ★ (★补 `SOURCES` 是与 ISS-412 §7.1 的 P1 同一个动作★) | ★**现在就开板 ⇒ 漏做 ⇒ 板 md5 变第 2 次 ⇒ Gerber / 投产包 / 留证链全作废重做** ★ |
| ★**2** ★ | ★**ISS-432 实测: MECH 侧 25 件验收清单里真正有牙齿的只有 ★★12 件 (46%)★★** · ★**4 件是恒真断言 (★脚本默认路径判决可达 rc = {0} ⇒ 「跑绿即通过」永远绿★) + 1 件期望值过期 (★清单写 `41/41`, 实跑 `52/52`★)** ★ | ★**「板那一趟」的验收清单目前【不能当关卡用】⇒ 要先补牙齿 (★包装闸 还是 加 `--strict` 是待拍项·★main 未拍★)★** | ★**板那一趟的「验收通过」= 假绿 ⇒ 出问题查不出来 ⇒ 投板后返工** ★ |

★**★⇒ 对老板那 4 句的影响 (★事实·不是催★)★**: ★**零 ⇒ 追加-18 的结论维持: ★★板框第一问 (甲/乙) 仍【不用急着回】, 等这 9 条板侧动作 + 12 件验收判据补齐后再一起拍★★** ★
★**★⇒ 对「剩 0 天」那一条 (`boss_optionC_board_shape_layer_decision_20261129` = C1 加宽 / C2 加内层 / C3 SoM 下移 / C4 分级放行) 的影响 (★事实★)★**: ★**C1 / C3 的代价本轮没有新变化 (★C1 = ISS-423 · C3 = ISS-425 + ISS-426, 三单均已签收, 结论分别是「结构侧判死」与「板面侧 + 结构侧都死」·追加-12 已记★) · C4 的清单数已定 (★真死因 4 条, 追加-16 已记★) · ★**C2 (加内层 8→10 铜层 / 6→8 内层) 本轮由 main 独立复核过一次: 新闸 `MECH/check_optionc_c2_layer_cost.py --selftest` rc=0 · 末行逐字 `ALL TESTS PASS` · 裸跑 rc=1 且 T1~T9 全 ✅ ⇒ ★★rc=1 = 现状判决「C2 在结构侧不成立」, 不是闸坏★★ ⇒ 「C2 也死」这个结论 (追加-12) 本轮复核成立****★** ⇒ ★**⇒ 四个选项里 C1 / C2 / C3 三条已被实测判死, 只剩 C4 ⇒ 这条「剩 0 天」的待拍项, 实质上只差【甲/乙 上位轴】+【C4 方向认可】两句 ⇒ 上位轴那一句 = `boss_u1_upper_axis_board_trip_physical_product` (★建议默认值 = 甲, 见上面表第 1 行·★建议·非已决定★)****★**

★**★⇒ 本轮【零派活】的实情 (★不是漏派★)★**: ★**`advance.py --json` 的 internal = 0 (三个总工名下没有任何 open 单) · approvals = 0 (★老板 2026-11-12 02:02「不再发信」政策 ⇒ 本段恒为空★) · waiting = 0** ★ ⇒ ★**09:0x 三个总工的写会话全部已结束 (ISS-431 / ISS-432 / ISS-433 都交卷了) ⇒ 三个槽位空出来 ⇒ 按 L-37「开新单 = 兄弟 job `fb67af40` 的地界」⇒ ★**本 job 让路不抢, 本轮只签收, 不开新单**★** ★

★**★附: 本块落的当刻闭环闸自证 (★`python3 state/check_boss_decision_onepager_closure.py` ⇒ rc=0 ★全绿★·由 cron job `775d9893` 本机实跑·本块落盘【之后】复跑★)★**:
★**T0 口径同源 (复刻 40 / advance 40 · 差集空) · T1 覆盖 (面上可见 40/40 · 缺无) · T2 闭环 (模拟后仍挂 0 条) · T3b 可回 (页上指示 1 条 · 可回 1 · 缺无) · T3 可回 (查不到 0 条) · T0b 口径同源 (不一致 0 条) · 板 md5 前后一致 (611b869e… ⇒ 611b869e…) · 挂链声明 vs 实际一致 (命中 1 处)** ★
★**★老字一字未删 (★本块是纯追加★) · 建议默认值一个方向都没改 (★只补了「不回的后果」那一栏的精确数·并标明取代关系★) · 一件没代拍 ★** ★
'''


def main() -> int:
    with open(PAGEP, "r", encoding="utf-8") as f:
        txt = f.read()
    if MARKER in txt:
        print("SKIP: marker 已存在 (幂等)")
        return 0
    bak = PAGEP + ".bak_20261130_0915_cron775d_iss431_432_signed"
    shutil.copy2(PAGEP, bak)
    before_mtime = os.path.getmtime(PAGEP)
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
    print("mtime 前后: %.3f → %.3f" % (before_mtime, os.path.getmtime(PAGEP)))
    print("总字节: %d → %d" % (len(txt.encode("utf-8")), len(txt2.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
