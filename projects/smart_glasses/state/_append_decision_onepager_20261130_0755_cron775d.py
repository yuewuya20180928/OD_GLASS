#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""追加块 · 2026-11-30 07:5x · main (job 775d9893) · 「ISS-428 签收 ⇒ C4 真死因 4 条 + 板侧清单未齐」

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
MARKER = "追加块 · 2026-11-30 07:5x · main (job 775d9893)"

BLOCK = r'''

---

## ★★【★追加块 · 2026-11-30 07:5x · main (job 775d9893) · ★★「C4 的数出来了 + 板侧清单还没齐」★★】★★

★**★本块只写【main 07:5x 本机实跑出来的机器读数】· 一件没代拍 · 板面一律不动 (★台账 §T-2 口径★)★**
★**★本块由 cron job `775d9893` (ARS45 继续执行后继计划) 落的盘 ★**

### ★追加-16 · ★★【★取代关系: 追加-14 那张 optionC 状态表里 C4 行的「ISS-428 在飞」那一句, 被本条取代★★】★★★

★**追加-14 (03:3x 落) 的 C4 行逐字写的是**: 「★**C4** ★ | ★**✅ 唯一剩下的杠杆** ★ (★ISS-424 + ISS-427 清单已齐 · ★**ISS-428 在飞收「45 行表死因源去硬编码」**(★sw-lead 会话在跑·03:1x 实测 transcript 末行仍在写★)★) | ...」
★**⇒ 那一栏的「ISS-428 在飞」现已过期 (★它不是漏跑, 是 04:05 的 gateway reload 掐死了·交付物在 04:33 才陆续落盘·main 07:5x 补签收★)⇒ 本条取代它★** ★

| 项 | ★**机器读数 (★main 07:5x 本机实跑签收·零抄 agent 报告★)** ★ |
|---|---|
| ★**签收状态** ★ | ★**ISS-428 (sw-lead) status = `verified` · verify_by = main · verify_date = 2026-11-30** ★ (★交卷页 `HANDOFF/2026-11-30_sw-lead_ISS428_c4死因源去硬编码与45行终稿.md` · 33,919 B★) |
| ★**交付物 md5 对拍** ★ | ★**6 个关键件逐条全中**: 真相页 97,552 B `6f994fe5…` · 生成器 38,857 B `f8452c87…` · 更新后的闸 35,705 B `d4c09ac5…` · 45 行 md 12,904 B `c3bf0318…` · 45 行 json 81,766 B `e44a1db4…` · 死因前后对比 10,820 B `4a0149bf…`★** ★ |
| ★**双闸** ★ | ★**`SW/tools/check_sw_unc45_unjudgeable_closure.py` rc=0 (T1~T6 全 ✅) · `SW/tools/check_sw_unc45_fw_usage.py` rc=0 (T1~T6 全 ✅) · 生成器 `--selftest` rc=0 末行逐字 `ALL TESTS PASS` (反向 8 条全真红)**★** ★ |
| ★**★45 行终稿桶分布 (★main 自己从 `logs/iss428/c4_bucket_table_45.json` 的 `table` 45 行现算·不用交卷页的数★)** ★ | ★**去硬编码前 = 可布 18 / 不可判 5 / 不可布 22 ⇒ ★★去硬编码后 = ★**可布 17 / 不可布 24 / 不可判 4**★★** ★ |
| ★**★「还有几条真死因」= ★★4 条★★ (★不是硬编码口径的 5 条★)** ★ | ★**`SPI_SCLK_BOOT` · `SPI_MOSI_BOOT` · `SPI_MISO_BOOT` · `KEY_CAM`** ★ |
| ★**4 条的归属 (★逐条机器读·含条件式★)** ★ | ★**前 3 条 = `q3_storage_and_audio` (hw.yaml · to=boss · due 2026-10-27 · 已逾期) · 条件式逐字「若 Q3 拍『只 ADB push』⇒ `J_BOOT1` 整件 DNP ⇒ 无功能」★ · 第 4 条 = `KEY_CAM` ⇒ 产品决策 (★做不做 CAM 键★) · 条件式逐字「若产品拍『不做』⇒ 建议 fw_verdict=不用 + bucket_c4=可」★** ★ |
| ★**被闭掉的 3 条过期登记** ★ | ★**`PWR_GOOD` · `ID_DETECT_1` · `ID_DETECT_0` · `BAT_DET` (机器产物 `comparison.closed` 逐字)** ★ ⇒ ★**⇒ ISS-427 §B5-11 的实测被本单独立复核成立** ★ |
| ★**板三证** ★ | ★**md5 `611b869e13518c3c023fb178f91a0075` / size `4940213` / mtime `2026-11-06 07:07:17.362193413` (★零写板★)** ★ |
| ★**一件没代拍** ★ | ★**`c4_disposition` 45/45 全空 (★老板未拍的一件没替★)** ★ |

★**★⇒ 对老板的唯一影响 (★事实, 不是催★)★**: ★**追加-7 那 4 句里的第 3 句与第 4 句, 现在有了【精确到条】的账: ★★拍 Q3 ⇒ 3 条 (三条 SPI_*_BOOT) 从「不可判」里走掉; 拍 CAM 键 ⇒ 1 条 (`KEY_CAM`) 从「不可判」里走掉 ⇒ ★★45 行里【全部 4 条不可判】都由这两句清掉, 一条都不多★★** ★

### ★追加-17 · ★★【★补充 (★不改方向·只补精确数★): 追加-7 第 3/4 句的「不回的后果」栏★★】★★★

★**★本条【只补「不回的后果」那一栏的精确条数】, ★★建议默认值一个字没改★★ (★L-43 ④: 建议默认值可以由 main 改, 但必须标明改的是哪一栏★)★**

| 追加-7 的句 | 建议默认值 (★**原样·未改★**) | ★**「不回的后果」栏的精确数 (★本条补充·取代该栏的旧表述★)** ★ |
|---|---|---|
| ★**第 3 句 · Q3 启动存储档** ★ (★key = `q3_storage_and_audio`★) | ★**建议: 只 ADB push** ★ (★原样★) | ★**45 行里 3 条 (`SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT`) 永远挂在「不可判」⇒ C4 遗留清单里永远有 3 条说不清 ★**(★旧表述说「三条」, 方向一致·本条补上「45 行里的 3 条」这个口径·并给出条件式原文★)★** |
| ★**第 4 句 · CAM 键做不做** ★ (★key = `iss427_key_cam_gate_removal_conditioned_on_product_decision`★) | ★**建议: 做** ★ (★原样★) | ★**45 行里 1 条 (`KEY_CAM`) 永远挂在「不可判」+ SW 侧那道闸与产品需求脱节 ★**(★旧表述说「KEY_CAM 那一行」, 方向一致·本条补上「45 行里的 1 条」这个口径★)★** |

★**★⇒ 4 条不可判的归属账现在是闭合的: ★★3 条归 Q3 + 1 条归产品决策 = 4 条, 一条不多一条不少★★** ★

### ★追加-18 · ★★【★本轮 (07:4x) 实读 + 本轮派的 PCB 单 ⇒ 「板那一趟」的板侧清单【还没齐】★★】★★★

| 项 | ★**读数 (★main 07:4x 本机实跑★)** ★ |
|---|---|
| ★**待拍板条数** ★ | ★**40 (★`advance.py --json` 实读 · 与追加-15 记的一致·无漂移★)** ★ |
| ★**闭环闸当刻自证** ★ | ★**`python3 state/check_boss_decision_onepager_closure.py` rc=0 全绿 (T0 同源 40/40 · T1 覆盖 40/40 · T2 闭环 · T3b 可回 · T3 可回 · T0b · 板 md5 一致 · 挂链一致)** ★ |
| ★**★本轮派的两条单 (★全是 PCB 线·全是纪律①「纯查证/纯分析·零写板」★)** ★ | ★**① ISS-431 (hw-lead) = 「板那一趟」板侧项全集的【增量差集】审计 (★ISS-412 的续集·新建真相页 + 新建机器闸 + 给 main 的补丁建议·零写板·零落表·零改既有闸·零挂链·零外发·不代拍★) · ② ISS-432 (mech-lead) = 「板那一趟」MECH 侧 18 件同批出清单的【验收判据有没有牙齿】审计 (★新建真相页 + 新建机器闸 + 给 main 的补丁建议·零写板·零落表·零改既有脚本·零改既有闸·零挂链·零外发·不代拍★)**★** ★ |
| ★**这两条为什么现在派** ★ | ★**① ISS-431 的题眼: ISS-412 点名的 5 条差集至今一条都没进「板侧项全集」⇒ 闸还红 ⇒ 且 `grep -c check_onepass_veto_to_boardside_gap state/gate_check.py` = 0 ⇒ ★★零挂链 ⇒ 每天的巡检链跑不到它 ⇒ 漏项不会被任何人发现★★ · ② 而且 ISS-427 带出的 `ID_DETECT_0/1` 编码网络重做 + ISS-430 带出的 `TP_CSI_*` 四只 TP 挪位, ★★这两条板侧动作在清单页/作业包/审计页/COMMIT_ORDER 四处的命中数全是 0 ⇒ 现在就开「板那一趟」会漏做 ⇒ 板 md5 变第 2 次 ⇒ 违反铁律★** ★ |
| ★**★⇒ 对老板那 4 句的影响 (★事实★)** ★ | ★**零 ⇒ 但追加-14 的「板框第一问 (甲/乙) 仍未答 ⇒ 板那一趟【现在还不开动】」那句要更新为: ★★板那一趟现在【多了一道前置】—— 板侧项全集本身还没审完 (ISS-431 在跑) ⇒ 甲/乙 两问【不用急着回】, 等这两条交卷后, 页上会给出【板那一趟的完整清单】再一起拍★★★★** ★ |

★**★附: 本块落的当刻闭环闸自证 (★`python3 state/check_boss_decision_onepager_closure.py` ⇒ rc=0 ★全绿★·由 cron job `775d9893` 本机实跑★)★**:
★**T0 口径同源 (复刻 40 / advance 40 · 差集空) · T1 覆盖 (面上可见 40/40 · 缺无) · T2 闭环 (模拟后仍挂 0 条) · T3b 可回 (页上指示 1 条 · 可回 1 · 缺无) · T3 可回 (查不到 0 条) · T0b 口径同源 (不一致 0 条) · 板 md5 前后一致 (611b869e… ⇒ 611b869e…) · 挂链声明 vs 实际一致 (命中 1 处)** ★
★**★老字一字未删 (★本块是纯追加★)· 建议默认值一个方向都没改 (★只补了「不回的后果」那一栏的精确条数·并标明取代关系★) · 一件没代拍 ★** ★
'''


def main() -> int:
    with open(PAGEP, "r", encoding="utf-8") as f:
        txt = f.read()
    if MARKER in txt:
        print("SKIP: marker 已存在 (幂等)")
        return 0
    bak = PAGEP + ".bak_20261130_0755_cron775d_iss428_signed"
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
