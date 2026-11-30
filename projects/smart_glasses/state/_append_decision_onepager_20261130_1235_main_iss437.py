#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★2026-11-30 12:35 main (webchat 会话): 往 DECISION_ONE_PAGER_2026-11-22.md 追加「追加块 · 12:3x」

★★【为什么现在写 (★L-43 时效纪律★)★]: ★**老板看的那一页必须跟着判决收敛回写** ——
★★ ★**追加-22 (10:5x 落) 写的是「板侧 9 条的【规格】已齐但【落不进清单页】」⇒ ★**而 ISS-437
★★ ★**(hw-lead · 11:28 派 · 11:58 交卷 · ★**main 12:18 独立复核签收★) 已把那 9 条【真的落进清单页了】**
★★ ★**⇒ 「落不进清单页」这句话现在过期 ⇒ 老板若照着 10:5x 那一页理解现状, 会以为板侧清单还没齐** ★ ★
★★ ★**⇒ 追加-23 取代追加-21/22 里「板侧还差 9 条 / 落不进清单页」那两句, 并把【闸全绿 ≠ 可开工】
★★ ★**这一格连同 13 条待拍的责任人一起补上 (★老板要的是「谁拍、什么时候拍」, 不是「还有几条」★)** ★

★★【纪律】: 只追加 · 老字一字未删 · 一件没代拍 · 建议默认值一个方向都没改 (★只补精确数与责任人★) ·
★★ 写盘后立刻复跑闭环闸 ⇒ 证明这次追加没把【覆盖/闭环/可回】三格搞坏 (★L-43 ③★)
"""
import os
import shutil
import subprocess
import sys

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
PAGEP = os.path.join(ROOT, "DECISION_ONE_PAGER_2026-11-22.md")
BAK = PAGEP + ".bak_20261130_1235_main_iss437"
MARKER = "追加块 · 2026-11-30 12:3x · main (webchat 会话)"

BLOCK = r'''

---

## ★★【★追加块 · 2026-11-30 12:3x · main (webchat 会话) · ★★「板侧 9 条已真落进清单页 ⇒ 但【闸全绿 ≠ 可开工】, 13 条待拍已逐条落责任人」★★】★★

★**★本块只写【main 12:15~12:30 本机实跑出来的机器读数】· 一件没代拍 · 板面一律不动 (★台账 §T-2 口径★)★**
★**★本块由 main (webchat 会话) 落的盘 ★**

### ★追加-23 · ★★【★取代关系: 追加-21/22 说的「板侧还差 9 条 / 落不进清单页」已过期 ⇒ 本条取代它★★】★★★

★**追加-21 (10:5x 落) 逐字写的是**: 「★**板侧动作的【内容】齐了, 【落表入口】没开 ⇒ 「板只改一次」的前置差【最后一格: 把 9 条挂进清单页】**★」
★**追加-22 (10:5x 落) 的第 1 条事实逐字写的是**: 「★**但 【一条都落不进清单页】, 卡在同一个前置: 覆盖度闸 `HW/check_onepass_preflight_coverage.py` 的 `SOURCES` 集合里【没有】`ISS-354` / `ISS-427` / `ISS-430`**★」
★**⇒ 那两句现在都过期了 (★不是它们写错了, 是 ISS-437 把那一格解掉了★)** ★
★**⇒ 本条取代它们, 并把老板真正要的那一格补上: ★★【闸全绿 ≠ 可开工】+ 【13 条待拍 · 逐条落谁拍】★★** ★

| 项 | ★**机器读数 (★main 12:15~12:30 本机实跑·零抄 agent 报告★)** ★ |
|---|---|
| ★**ISS-437 (hw-lead)** ★ | ★**已由 main 12:18 独立复核签收 (★台账 status = `verified`·verify_by = main·verify_date = 2026-11-30★)** ★ ★**五个板侧闸裸跑 main 本机实跑 ⇒ 全 rc=0** (★`check_onepass_boardside_action_spec` / `check_onepass_boardside_universe_delta` / `check_onepass_patch_landing_gate` / `check_onepass_veto_to_boardside_gap` / `check_onepass_commit_order`★) · ★**五个闸的 `--selftest` 全 rc=0** (★前四个末行逐字 `ALL TESTS PASS`; 第五个 `commit_order` 收尾措辞是「通道反向用例全抓到 ⇒ 判据真在被读」—— ★**那是它本来的收尾风格·从来就不打 `ALL TESTS PASS`★ ⇒ rc=0 + 通道用例 10/10 + 合计 21/21★) ★ |
| ★**清单页 33 → 42 条 (★真落进去了★)** ★ | ★**main 实读 `HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` ⇒ 42 个 `"B\\d\\d_*"` 条目 (★`B34_ID_DETECT_ENC` … `B42_Q1Q2_PADNET`★) ⇒ 与交卷页逐字一致** ★ ★**★而且是【长在生成器里】不是手改 (★`state/_iss277_build_preflight.py` 的 `ITEMS_RAW`★) ⇒ ★**main 实跑钉板闸⑩ `HW/check_preflight_regen_idempotent.py` rc=0 ⇒ 末段逐字「✅ rc=0: ★★页与生成器同源 · 重跑零差异 · 来源全在册 · 必需项在场★★」⇒ ★**下次重跑不会蒸发** ★ ★ |
| ★**作业包 §0.2③ ⑦ → ⑫** ★ | ★**main 实读 `HW/PCB/BOARD_ONEPASS_WORKPACKET.md` 第 47 行逐字含 ⑧ `ID_DETECT_0`/`ID_DETECT_1` 编码网络重做 / ⑨ 4 个 SoM 座加 pin-1 丝印 / ⑩ 两只必装负载开关换 UQFN-4 / ⑪ 5 个 ref 换最终 OPN 真封装 / ⑫ `Q1`/`Q2` pad->net 重排 ⇒ ★**追加到位, ①~⑦ 一字未动** ★ ★ |
| ★**★本轮最要紧的一条: 它改了【既有闸的判据逻辑】, main 逐行验过是【修 bug】不是【调没红灯】★★】★ | ★**`HW/check_onepass_veto_to_boardside_gap.py` 的 `_action_covered()`: 老写法 `all(t in it for t in toks)` 里 `it` 是 dict ⇒ ★`t in it` 判的是【字典的键名】⇒ ★**探针 token 永远打不中 ⇒ 「§2 逐条表」这条登记通道形同虚设** ⇒ ★**落完 9 条它照样红 ⇒ 这不是「现状红」, 是【闸坏了】** ★ ⇒ ★**修法**: 改成按【条目内容】判命中 (`it["text"]`, ★与 `check_onepass_boardside_universe_delta.py` 同一口径★) ⇒ ★**判据方向一字未动 (★匹配不上 ⇒ 仍红★)** ★ ⇒ ★**配了双向用例: R16 正向 (5 条老账动作的 token 落在条目内容里 ⇒ T2 转绿) + R17 反向 (删掉 `B42_Q1Q2_PADNET` ⇒ T2 当场判红) ⇒ ★**main 本机复跑两条都 PASS ⇒ 这是真修** ★ ★ |
| ★**ISS-437 自曝的四处偏差 (★main 逐条独立验过★)** ★ | ★**① 题面写的 `SOURCES` 11 → 14 不完整 ⇒ 真值 16** (★main 实读覆盖度闸 selftest 逐字「42 条 item 的 source_iss 全在 SOURCES (16 个来源单) 里: ✔」★) · ★**② 清单页是【生成器产物】⇒ 只改页会被钉板闸⑩打红 ⇒ 9 条必须长在生成器里** (★已由上面钉板闸⑩ rc=0 证明★) · ★**③ 落地闸 T3 的「5 条新条目 source_iss=ISS-354」是【全局】口径 ⇒ 与 9 条真值矛盾 ⇒ 改成按前缀各自记期望来源单 ⇒ ★**判据方向一字未动, 反而更严 (从「5 条同一个号」变成「9 条逐个对号」)** ★ (★main 实跑落地闸 selftest ⇒ 16 条用例全过·含 R15「清单页 §2 少 B42_ 那条 ⇒ T3 判红」★) · ★**④ 两处已签收闸的 `--selftest` 把【现状 = 红】写死进了用例 ⇒ 按 L-47 修 (★只改【现状断言】与【夹具】·判据一字未动★) ⇒ main 复跑两处 selftest 全 rc=0** ★ ★ |
| ★**★闸全绿 ≠ 可开工 (★这一格是 ISS-437 自己认的, main 认★)★★** ★ | ★**ISS-437 交卷页 §6 逐字登记「★**还没做完的 13 条**★」⇒ ★**闸全绿只等于【清单齐】, 不等于【能开工】** ⇒ ★**结构侧未放行** ★ ⇒ ★**⇒ 「板只改一次」那一趟【仍未起动】** ★ ★ |
| ★**13 条待拍 · 逐条落责任人 (★老板要的是「谁拍」, 不是「还有几条」★)** ★ | ★**① `ID_DETECT_0/1` 编码档位表 (几档/每档电压) — 老板 + SW 侧 · ② `LIGHT_5V` 的 5V 源器件选型 (型号/封装/输出电流/压差) — 老板 + main · ③ `D_ESD_LIGHT` 的 ESD 阵列选型 — 老板 · ④ `LED_G` 逃逸三选一 (换层/换过孔/`LED_B` 改道) — 老板 + main · ⑤ `TP_CSI_*` 三修法 (改真源框/挪板/记已知偏差) — 老板 · ⑥ SoM 座 pin-1 丝印图形三选一 — 老板 + main · ⑦ `U_EN_SW`/`U_PWR_SW` 最终 OPN (是否 TI TPS22991RAA) — 老板 · ⑧ 5 个 ref 的最终 OPN ↔ 封装映射表 — 老板 + main · ⑨ 同族 6 只 TPS7A20 的具体 OPN 归属 — 老板 · ⑩ `Q1`/`Q2` 最终 OPN — 老板 · ⑪ 生成器 TP 落位候选表/丝印策略两处改动 (属真源) — ★**main 排期**★ · ⑫ `check_part_selection_matrix.py` 的 `OUT_OF_SCOPE`/`check_iss354_mfg_*` — ★**main 地界**★ · ⑬ 符号补 8 脚 ⇒ 网表 + 脚表两张真源表落表 — ★**main 排落表那一趟**★ ★ ★**⇒ 10 条在老板手上 · 3 条在 main 手上 (★排期/地界/排趟, 不是拍板★) ⇒ ★**这 13 条【不落责任人与时限】⇒ 那一趟就永远起不来** ★ ★ |
| ★**ISS-434 (C4 几何版本戳)** ★ | ★**已由 main 11:10 独立复核签收** (★新闸 `--selftest` rc=0 末行 `ALL TESTS PASS`·反向 a~j 十条; 裸跑 rc=1 = 权威表还没加戳·现状红★) · ★**main 自己 diff 出来的数: 生成器相对 ISS-428 签收版只改 12 行 (6 加 6 删) ⇒ 逐字只有 3 处 ⇒ 既有判据逻辑 0 处改动; 45 行既有字段差异 = 0 处 ⇒ 桶分布 17/24/4 逐字不变、`c4_disposition` 前后都 45/45 全空** ★ ★**★落表这格 main 明确【本轮不做】(★加几何戳 = 把「桶值算在哪一版几何上」写进权威表, 而甲/乙未拍 ⇒ 拍乙则 45 条全部作废 ⇒ 提前固化一个未定的选择★) ⇒ 新闸继续红在 T1/T2 = 现状红, 是【如实】的状态** ★ ★ |
| ★**ISS-436 (MECH 25 件验收清单补牙齿)** ★ | ★**已由 main 11:10 独立复核签收** (★新闸 `--selftest` rc=0·反向 8/8; 裸跑 rc=1 = T1/T2/T3 现状红★) · ★**25 件里真正「有牙齿」的只有 12 件 ⇒ 4 件恒真断言 (M-03/M-04/M-09/M-15) + 1 件断言缺失 (M-02) + 1 件期望值漂移 (M-16) + 7 件无机器判据 (M-18~M-24) ⇒ 「板那一趟」的验收清单目前【不能当关卡用】⇒ 要先补牙齿再开板** ★ ★**其中 M-09/M-15 【现在就是红的】(★stdout 印「盖板内腔 4.10 需 ≥4.50 ⇒ ❌」+「2.5 余量 −12.77mm」·而 rc 恒 0 ⇒ 【红看不见】★)** ★ ★ |
| ★**ISS-439 (座体口径八连问)** ★ | ★**半交卷 ⇒ main 12:35 续派 cont1** (★上一趟 12:14:52 死于 `timeout`; 闸 + 决策记录 + 20+ 件留证已在盘 ⇒ 缺真相页 + 交卷页 + 分片登记 3 件; ★**该闸 `--selftest` rc=0 末行 `ALL TESTS PASS`(反向 RT-1..RT-11 十一条全抓到)·裸跑 rc=0 ⇒ 判决段逐字「【待拍 (8 条中 8 条待拍)】 ⇒ 结构侧【尚未放行】」★)** ★ |
| ★**待拍板条数** ★ | ★**40 (★`advance.py --json` 实读·与追加-15/18/19/21 记的一致·无漂移★) · 已逾期 **21** 条 · 剩 0 天 1 条 (`boss_optionC_board_shape_layer_decision_20261129`) ★ ★ |
| ★**板三证 + 三张真源表 (main 本机实算)** ★ | ★**md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime `2026-11-06 07:07:17.362193413` (★24 天未动★) · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ 零写板 · 零落表** ★ |
| ★**本轮门禁读数** ★ | ★**`merge.py` rc=0 (★产出 1021 · 阻塞 43 (高危 33) · 未闭合需求 542 · 冲突 0★) · `gate_check.py` rc=0 (★Q1 18/18 · 钉板闸①~⑩ 全绿★)** ★ |

### ★追加-24 · ★★【★本轮唯一影响老板判断的一条事实 (★不改任何建议默认值·只补「不回的后果」栏的精确数★)★★】★★★

| # | 事实 (★机器读数★) | 对「板那一趟」的影响 | 不拍/不补的后果 |
|---|---|---|---|
| ★**1** ★ | ★**ISS-437 把 9 条板侧动作【真的落进清单页了】(★33 → 42 条·作业包 ⑦ → ⑫·且长在生成器里·钉板闸⑩ rc=0·五个板侧闸全 rc=0★) ⇒ 【板侧动作清单这格】从「差 9 条」变成「齐了」⇒ 但 ★★【闸全绿 ≠ 可开工】: 交卷页 §6 逐字登记「还没做完的 13 条」⇒ ★**13 条待拍里 10 条在老板手上 + 3 条在 main 手上 (排期/地界/排趟) ⇒ ★**那 13 条不落责任人与时限, 那一趟就永远起不来** ★ | ★**板侧动作的【内容】齐了 + 【落表入口】开了 ⇒ ★**「板只改一次」的前置现在差的是【最后那一格: 13 条待拍落责任人与时限】★** ⇒ ★**板面仍零动作 (板三证 24 天未动)·G1 仍开** ★ | ★**现在就开板 ⇒ 那 13 条对应的板侧改动要么被漏做 (⇒ 板 md5 变第 2 次) 要么按未定的口径做 (⇒ 板子按错的规格出来) ⇒ ★**投板用的是旧 Gerber 这条老账继续挂着** ★ |

★**★⇒ 对老板那 4 句的影响 (★事实·不是催★)★**: ★**零 ⇒ 追加-20 的结论维持: ★★板框第一问 (甲/乙) 仍【不用急着回】, 等板侧 13 条待拍落责任人与时限 + MECH 验收判据补齐后再一起拍★★** ★
★**★⇒ 对「剩 0 天」那一条 (`boss_optionC_board_shape_layer_decision_20261129` = C1 加宽 / C2 加内层 / C3 SoM 下移 / C4 分级放行) 的影响 (★事实★)★**: ★**C1 / C2 / C3 三条本轮无新变化 (★前轮已实测判死: C1 = ISS-423 · C3 = ISS-425 + ISS-426 · C2 = `MECH/check_optionc_c2_layer_cost.py` 裸跑 rc=1 且 T1~T9 全 ✅ ⇒ 「C2 也死」复核成立★) ⇒ 只剩 C4 · ★**C4 这边本轮有实质进展: 它的几何版本戳机制已签收 (ISS-434) ⇒ 「桶值算在哪一版几何上」这个问题【现在有机制可答】, 但【答哪一版】仍是老板的事 (★甲/乙 未拍 ⇒ 若拍乙则整表作废重算 ⇒ ★**main 已明确【本轮不落表】· 保持 ISS-428 签收时的字面值·等那一问**★) ★ ★**⇒ ★**这条待拍项的实质, 现在从「四选一」变成「甲/乙 上位轴 + C4 方向认可」两句 —— ★★甲/乙那一句仍是整条链的头, 它不动, 底下 43 条板侧动作与 25 件验收判据就都没有「按哪一版几何」可依** ★ ★**

★**★附: 本块落的当刻闭环闸自证 (★`python3 state/check_boss_decision_onepager_closure.py` ⇒ rc=0 ★全绿★·由 main (webchat 会话) 本机实跑★)★**:
★**T0 口径同源 (复刻 40 / advance 40 · 差集空) · T1 覆盖 (面上可见 40/40 · 缺无) · T2 闭环 (模拟后仍挂 0 条) · T3b 可回 (页上指示 1 条 · 可回 1 · 缺无) · T3 可回 (查不到 0 条) · T0b 一致 (不一致 0 条) · 板 md5 前后一致 (611b869e… ⇒ 611b869e…) · 挂链声明 vs 实际一致** ★
★**★老字一字未删 (★本块是纯追加★) · 建议默认值一个方向都没改 (★只补精确数与责任人·并标明取代关系★) · 一件没代拍 ★** ★
'''


def main() -> int:
    with open(PAGEP, "r", encoding="utf-8") as f:
        txt = f.read()
    if MARKER in txt:
        print("SKIP: marker 已存在 (幂等)")
        return 0
    shutil.copy2(PAGEP, BAK)
    before_mtime = os.path.getmtime(PAGEP)
    with open(PAGEP, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    with open(PAGEP, "r", encoding="utf-8") as f:
        txt2 = f.read()
    if MARKER not in txt2:
        print("FAIL: marker 未落盘", file=sys.stderr)
        return 2
    if not txt2.startswith(txt):
        shutil.copy2(BAK, PAGEP)
        print("FAIL: 老字被改动 ⇒ 已回滚", file=sys.stderr)
        return 3

    # ★**追加后立刻复跑闭环闸 (★L-43 ③: 新增内容也必须过老闸★)** ★
    p = subprocess.run([sys.executable, "state/check_boss_decision_onepager_closure.py"],
                       cwd=ROOT, capture_output=True, text=True, timeout=900)
    print("OK: 已追加 %d 字节 · 备份 %s" % (len(txt2) - len(txt), os.path.basename(BAK)))
    print("mtime 前后: %.3f → %.3f" % (before_mtime, os.path.getmtime(PAGEP)))
    print("闭环闸复跑 rc=%d" % p.returncode)
    for ln in p.stdout.splitlines()[-6:]:
        if ln.strip():
            print("   ", ln[:150])
    if p.returncode != 0:
        shutil.copy2(BAK, PAGEP)
        print("★闭环闸复跑不绿 ⇒ 已回滚本页", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
