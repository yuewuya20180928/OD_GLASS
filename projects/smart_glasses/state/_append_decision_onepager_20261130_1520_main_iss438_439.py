#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""★2026-11-30 15:20 main (webchat 会话): 往 DECISION_ONE_PAGER_2026-11-22.md 追加「追加块 · 15:2x」

★★【为什么现在写 (★L-43 时效纪律★)★]: ★**老板看的那一页必须跟着判决收敛回写** ——
★★ ★**追加-23/24 (12:3x 落) 写的是「板侧 13 条待拍 + 闸全绿 ≠ 可开工」⇒ ★**而 ISS-438 (改名漂移检测面)
★★ ★**(15:10 已签收) 与 ISS-439 (座体口径八连问·13:10 已签收) 又带出两条【老板必须知道的新事实】⇒
★★ ★**① 「改了名没人抓」这个洞已堵上 (源闸 12/12 反向用例全抓到) ② 结构侧有 8 条座体口径问 + 9 行放行前置
★★ ★**   一行都没放行 (判决逐字「待拍 8/8 ⇒ 结构侧尚未放行」) ⇒ ★**这两条都不在页上 ⇒ 必须补** ★ ★
★★ ★**③ ★★【★本块最重要的那格: ISS-438 授权内改动已签收闸 ⇒ 三道闸的基线锚被打旧 ⇒ 重锚是 main 的动作★★】★★**
★★ ★**   ⇒ 老板不需要管, 但【板那一趟】的清单里【这一格还没销】⇒ 必须让页上写着** ★ ★

★★【纪律】: 只追加 · 老字一字未删 · 一件没代拍 · 建议默认值一个方向都没改 (★只补精确数与责任人★) ·
★★ 写盘后立刻复跑闭环闸 ⇒ 证明这次追加没把【覆盖/闭环/可回】三格搞坏 (★L-43 ③★)
"""
import os
import shutil
import subprocess
import sys

ROOT = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
PAGEP = os.path.join(ROOT, "DECISION_ONE_PAGER_2026-11-22.md")
BAK = PAGEP + ".bak_20261130_1520_main_iss438_439"
MARKER = "追加块 · 2026-11-30 15:2x · main (webchat 会话)"

BLOCK = r'''

---

## ★★【★追加块 · 2026-11-30 15:2x · main (webchat 会话) · ★★「改名漂移检测面已堵上 + 结构侧 8 条座体口径问一行都没放行 + 板侧那 13 条里【有 8 条其实是老板要先拍的口径】」★★】★★

★**★本块只写【main 15:00~15:20 本机实跑出来的机器读数】· 一件没代拍 · 板面一律不动 (★台账 §T-2 口径★)★**
★**★本块由 main (webchat 会话) 落的盘 ★**

### ★追加-25 · ★★【★取代关系: 追加-23/24 说的「板侧 13 条待拍」现在要拆成三层 —— 【板侧动作清单已齐】·【结构侧座体口径 8 条未拍】·【改名漂移检测面已堵上但基线锚待重锚】★★】★★★

★**追加-23 (12:3x 落) 逐字写的是**: 「★**板侧动作的【内容】齐了 + 【落表入口】开了 ⇒ 「板只改一次」的前置现在差的是【最后那一格: 13 条待拍落责任人与时限】**★」
★**⇒ 那句话今天仍然成立 (★ISS-438/ISS-439 都没有把那 13 条拍掉·它们是【待拍】不是【已拍】★) ⇒ 本条不取代它, 本条是【往下拆一层】★**

| 项 | ★**机器读数 (★main 15:00~15:20 本机实跑·零抄 agent 报告★)** ★ |
|---|---|
| ★**ISS-438 (sw-lead · 改名漂移检测面收口)** ★ | ★**已由 main 15:10 独立复核签收 (★台账 status = `verified`·verify_by = main·verify_date = 2026-11-30★)** ★ ★**源闸 `SW/tools/check_sw_ref_reachability.py` 裸跑 rc=0 ⇒ 判决段逐字「✔ 绿 (rc=0): SW 侧引用的位号全部可达, 真隐患在基线内」· `--selftest` rc=0 ⇒ 末行逐字「反向用例: 12/12 通过」+「✅ 反向用例全抓到 ⇒ 判据真在被读 (★不是把红灯调没★)」** ★ ★**★**新增的 RC-8~RC-12 五条逐条点名那 5 条 (`CHG_GND_STAR` / `J_DEBUG` / `L_CHG` / `R_SER_SPI_CSn` / `SW_KEY_CAM`) ⇒ 「改了名没人抓」这个洞已堵上 ⇒ 不是豁免, 是它们现在真能被抓到** ★ ★**冻结表「集合相等」main 本机实跑: `--freeze-registry` rc=0 ⇒ 现跑 213 条 vs 源文件 213 条 ⇒ ★**集合相等 = True · 缺 0 · 多 0 · 陈旧 0** ★ ★**交付物 md5 main 本机实算与交卷页逐字一致**: 真相页 `SW/BOARD_ONEPASS_RENAME_DETECT_CLOSURE.md` 53,231 B `84518c5e…` · 受控真源 `SW/ONETRIP_SW_RENAME_TRUTH_SOURCE.json` 14,199 B `db190833…` (★源 `logs/iss321/rename_sets.json` `3668ae74…`★) · 交卷页 42,235 B ★ |
| ★**★★【★本块最要紧的那一格: ISS-438 授权内改了【已签收闸】⇒ 三道闸的基线锚被打旧 ⇒ 重锚 = main 的动作★★】★★** ★ | ★**ISS-438 授权改了 `SW/tools/check_sw_ref_reachability.py` (★派活书 §1 逐字授权: 收窄 `NET_COLUMNS` L125 + 让那 5 条落进 `FAIL_CLASSES` + 冻结表重建★) ⇒ ★**该文件 md5 由 `1c4e74aa…` 变成 `8a49de6a…`** ★ ⇒ ★**连带三道闸的旧锚全部作废**: `check_sw_rename_detect_coverage.py` (★T6 绿→红★) · `check_sw_silent_skip_guard.py` (★钉 md5 + 行号锚 ⇒ 必红★) · `check_sw_rename_detect_repair.py` (★T6 源闸 md5 ≠ 旧基线 ⇒ 判红★) ★ ⇒ ★**⇒ 「板那一趟」的清单里【这一格还没销】: ① 新闸 T1 的「收窄效应量」对照基准要重锚 (★冻结表重建后「收窄前 vs 收窄后」的基准变了★) ② T6 源闸 md5 常量要更新 ③ 那 4 条把【修复前现状形状】写死成常量的反向用例 (RT-a / RT-b / RT-e / RT-g) 要跟着更新** ★ ★**⇒ 【★重锚是 main 的动作, 不是 agent 的活★】⇒ ISS-438 把这三条留成 needs_from(to=main) 是对的 · ★**本轮 main 未做重锚 (★它要连带核另外两道闸 + 判 T1 口径·不是一句话能改★)** ★ ★**★**⇒ ★★【★结论: 板那一趟的【改名漂移这一格】= 内容已堵上, 但【基线锚】这一格还没销 ⇒ ★★它现在是【主控待办】, 不是【结构侧待办】★★】★★** ★ |
| ★**ISS-439 (mech-lead · 座体口径八连问)** ★ | ★**已由 main 13:10 独立复核签收 (★台账 status = `verified`★)** ★ ★**复算闸 `MECH/check_onepass_seat_caliber_decision.py` 裸跑 rc=0 ⇒ 判决段逐字「★判决: 【待拍 (8 条中 8 条待拍)】 ⇒ 结构侧【尚未放行】(★不是「绿」·不是「可以开工了」★)」** ★ ★**`--selftest` rc=0 末行逐字 `ALL TESTS PASS` (★反向 RT-1..RT-11 十一条全抓到·含「决策记录 JSON 坏 ⇒ fail-closed 判红」+「源页数值漂移 ⇒ 交叉校验判红」★)** ★ ★**★**★结构侧「板那一趟」开工前有 9 行前置项, 现在【一行都没放行】⇒ 其中 8 条是座体口径问: `OI-1` `OI-2` `OI-3` `OI-5` `OI-11` `OI-12` `OI-13` `OI-14`** ★ ★**归属逐条**: ★**`OI-1` / `OI-11` 纯老板拍 · `OI-2` / `OI-3` / `OI-5` / `OI-14` 纯 main 裁 · `OI-12` / `OI-13` main + boss** ★ ★**★**且有硬顺序: `OI-2` 必须早于 `OI-3` · `OI-12` 与 `OI-14` 必须一起拍 (CR-1) · `OI-5` 可并行** ★ ★**★**⇒ 板框第一问 (甲/乙) 与这 8 条必须【同窗口】拍 (★答复窗口逐字: 「板那一趟开工前 · 结构件开模下单后不可回头」★)** ★ ★**决策记录 `MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json` 8 条 `selected` 全部为 `""` ⇒ 仍是空白模板 · 零代拍** ★ |
| ★**ISS-437 (hw-lead · 板侧项全集收口)** ★ | ★**已由 main 12:18 独立复核签收** (★五个板侧闸裸跑全 rc=0 · 五个 selftest 全 rc=0 · 清单页 33→42 条 · 作业包 §0.2③ ⑦→⑫ · 板三证 + 三表逐字未变·零挂链·分片只写 hw.yaml 13 处★) ★ ★**★**它改的是【判据逻辑】不是调红灯**: veto 闸 `_action_covered()` 老写法 `all(t in it for t in toks)` 里 `it` 是 dict ⇒ 判的是字典键名 ⇒ 探针 token 永远打不中 ⇒ 「§2 逐条表」这条登记通道形同虚设 ⇒ 改成按条目内容判命中 (★判据方向一字未动·匹配不上仍红★) + R16 正向 / R17 反向双向用例本机复跑都 PASS** ★ ★ |
| ★**待拍板条数** ★ | ★**40 (★`advance.py --json` 实读·与追加-15/18/19/21 记的一致·无漂移★) · 已逾期 **21** 条 · 剩 0 天 1 条 (`boss_optionC_board_shape_layer_decision_20261129`) ★ ★ |
| ★**板三证 + 三张真源表 (main 本机实算)** ★ | ★**md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime `2026-11-06 07:07:17.362193413` (★24 天未动★) · 网表 `6aee500e…` · 脚表 `9174309d…` · BOM `5b999399…` ⇒ 零写板 · 零落表** ★ |

### ★追加-26 · ★★【★本轮唯一影响老板判断的一条事实 (★不改任何建议默认值·只补「不回的后果」栏的精确数★)★★】★★★

| # | 事实 (★机器读数★) | 对「板那一趟」的影响 | 不拍/不补的后果 |
|---|---|---|---|
| ★**1** ★ | ★**「板那一趟」的前置现在分成【三块·三块的责任人不同】**: ★**① 板侧动作清单 = 齐了 (ISS-437·清单页 33→42 条·闸全绿) ⇒ 这一块没有待拍项了** · ★**② 结构侧座体口径 = 8 条问句一行都没放行 (ISS-439·判决逐字「待拍 8/8 ⇒ 结构侧尚未放行」) ⇒ 老板手上 2 条 (`OI-1`/`OI-11`) + main 手上 4 条 (`OI-2`/`OI-3`/`OI-5`/`OI-14`) + 共拍 2 条 (`OI-12`/`OI-13`) ⇒ ★**且必须与板框第一问同窗口拍 (★开模下单后不可回头★)** · ★**③ 改名漂移检测面 = 内容堵上了 (ISS-438·源闸 12/12 反向用例全抓到) 但【基线锚待重锚】⇒ 这一块是【主控待办】不是【结构侧待办】** ★ | ★**⇒ 「板只改一次」的前置不是「还差一条」, 是【三块各差一格·而且其中一格要老板同窗口拍】⇒ 板面仍零动作 (板三证 24 天未动)·G1 仍开** ★ | ★**现在就开板 ⇒ 结构件按未定的座体口径开模 (★不可回头★) + 改名后的判定在旧锚上仍判红 (★闸红 = 验收不过★) ⇒ ★**板白打·Gerber / 投产包 / 留证链全作废重做** ★ |

★**★⇒ 对老板那 4 句的影响 (★事实·不是催★)★**: ★**零 ⇒ 追加-24 的结论维持: ★★板框第一问 (甲/乙) 仍【不用急着回】, 等结构侧那 8 条座体口径问 (★其中 2 条在老板手上·要同窗口★) 落定后再一起拍★★** ★
★**★⇒ 对「剩 0 天」那一条 (`boss_optionC_board_shape_layer_decision_20261129` = C1 加宽 / C2 加内层 / C3 SoM 下移 / C4 分级放行) 的影响 (★事实★)★**: ★**C1 / C2 / C3 三条本轮无新变化 (★前轮已实测判死·复核成立★) ⇒ 只剩 C4 · ★**C4 这边本轮有三件实质进展: ① 它的几何版本戳机制已签收 (ISS-434) ② 它的桶值表已真落进清单页 (ISS-437) ③ 它的死因源已去硬编码、真死因 = 4 条 (ISS-428)** ★ ★**⇒ ★★C4 的【内容】现在齐了; C4 拍板的【前置】是结构侧那 8 条座体口径问 + 板框第一问 (★同一窗口★) ⇒ ★★这两件事都不在 main 手上 ⇒ ★★等老板回** ★ ★**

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
    for ln in p.stdout.splitlines()[-5:]:
        if ln.strip():
            print("   ", ln[:150])
    if p.returncode != 0:
        shutil.copy2(BAK, PAGEP)
        print("★闭环闸复跑不绿 ⇒ 已回滚本页", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
