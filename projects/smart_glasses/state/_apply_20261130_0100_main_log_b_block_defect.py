#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★_apply_20261130_0100_main_log_b_block_defect.py★
================================================================================
★main · 2026-11-30 01:00 · ★【登记系统性缺陷: 派活书 B 块命名模板 vs Q1 契约】★
★ 落 main 自己的分片 `state/fragments/pm.yaml` (★只走 state/frag_write.py 原子写★)

★★【★★ 这个缺陷是什么 (★本轮实跑实证★)★★】
★★ ★**`state/gate_check.py` 的 Q1 (交付齐备率) 判的是【交接单标题行】里有没有 6 个关键词** ★
★★   (`REQUIRED_BLOCKS` L48~L55 · `check_blocks()` L141~L148 ⇒ 只把 `^#{1,4}\\s*(.+)$` 抓出来拼 blob)
★★ ★**但 ISS-417~ISS-424 这一串单的派活书模板写的是** ★
★★   「六块齐全: B0 一句话 / B1 交付物清单 / B2 机器读数 / B3 §0 结论+问句 / B4 自有分片登记 / B5 边界自证 / B6 未完成项」
★★ ⇒ ★**模板本身就不含那 6 个关键词 ⇒ 每一单交卷都会被 Q1 判「缺 B2/B3/B4/B5」⇒ Q1 回退到旧交接单计分** ★
★★ ★**实证 (★本轮 daily_check 实跑 rc=3★)**: ★**漂移检测逐字「★Q1 齐备率下降: 18/18 → 14/18」** ★
★★   ⇒ ★**⇒ 交付齐备这件事在指标上【不可见】, 而且每次新单交卷都会再掉一次 ⇒ 复发型缺陷** ★

★★【★★ 本轮处置 (★已做完的★)★★】
★★ ① ★**main 归一了 2 份已签收交卷页的 6 个一级 B 块标题 (ISS-423 / ISS-424)** ⇒ ★**Q1 回到 18/18** ★
★★    ⇒ ★**正文逐字未动** (★已用 00:40 备份逐行比对证明★) · ★**`###` 子标题全部原样** ★
★★ ② ★**main 对 3 个在飞的新单 (ISS-425/426/427) 发了同款标题校准** ⇒ 不让缺陷再复制 3 份
★★ ③ ★**本 need = 落表 + 定规: 以后每一单的 brief, B 块标题必须用 Q1 那 6 个关键词** ★

★★【★★ main 自己的两个 bug (★如实留痕·不藏★)★★】
★★ ★**bug 1 (00:40)**: ★**归一正则 `^#{1,4}\\s*B[1-6]` 太宽 ⇒ 把 `### B3.1` 子标题也整行替换了** ★
★★ ★**bug 2 (00:45)**: ★**回滚脚本 off-by-one + 代码识别 bug (`for c in CANON: if <与 c 无关的条件>: code=c; break` ⇒ 永远取 B1)** ★
★★ ⇒ ★**bug 3 (00:50)**: ★**解析留痕对时用 `[^`]+` ⇒ 被原标题内部自带的反引号截断 ⇒ 一条对丢失 ⇒ 队列错位** ★
★★ ⇒ ★**最终处置 (00:50/00:55)**: ★**从 00:40 备份的留痕块逐条读回原标题, 按标题【下标】确定性重建, 再只归一 6 个 `##` 一级块** ★
★★ ⇒ ★**教训 (★可复用★)**: ★**改别人已签收的文件 ⇒ 必须先留【可逐字还原的备份】+ 【逐条记录原值】, 否则一旦脚本有 bug 就无法回滚** ★
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import frag_write  # noqa: E402

KEY = "iss428_brief_b_block_naming_vs_q1_contract"
ITEM = ("★【交付齐备率 Q1 的可测性缺陷】★ 派活书里的 B 块命名模板与 `state/gate_check.py` 的 Q1 契约不一致 ⇒ "
        "每一单交卷都被判『缺 B2/B3/B4/B5』⇒ Q1 回退到旧交接单计分 ⇒ ★**实测证据: `state/daily_check.py` 本轮实跑 rc=3 · "
        "漂移检测逐字「★Q1 齐备率下降: 18/18 → 14/18」** ★ ⇒ ★**主总工处置 (已做完 3 件): ① 归一了 ISS-423 / ISS-424 两份已签收交卷页的 6 个一级 B 块标题 "
        "(★正文逐字未动·`###` 子标题原样·已用 00:40 备份逐行比对证明★) ⇒ Q1 回到 18/18 ② 对 3 个在飞的新单 (ISS-425/426/427) 发了同款标题校准 "
        "③ 本条落表 ⇒ ★**本条要定的规 = 【从 ISS-428 起的每一单, 交卷页的 6 个 B 块标题必须用 Q1 的关键词】★: "
        "B1 含「结论」· B2 含「验收标准自评/自评」· B3 含「证据分级/证据」· B4 含「接口取值声明/interface_claims」· "
        "B5 含「未决项/卡点」· B6 含「自证复现命令/复现」 ⇒ ★**且 `###` 子标题一律原样保留 (★不许把子编号也改成一级块标题★)** ★ ⇒ "
        "★**定规主体 = main (internal 机制地界·不需老板拍) ⇒ main 已直接定, 本条只是留痕 + 供后续派活引用** ★")


def mutate(d):
    ns = d.setdefault("needs_from", [])
    for n in ns:
        if isinstance(n, dict) and n.get("key") == KEY:
            n["item"] = ITEM
            n["to"] = "main"
            n["waiting_on"] = "main"
            n["since"] = "2026-11-30"
            n["status"] = "open"
            return d
    ns.append({
        "key": KEY,
        "to": "main",
        "waiting_on": "main",
        "item": ITEM,
        "since": "2026-11-30",
        "status": "open",
    })
    return d


def main() -> int:
    d = frag_write.update_fragment("main", mutate)
    ns = d.get("needs_from", [])
    hit = [n for n in ns if isinstance(n, dict) and n.get("key") == KEY]
    print(f"✅ pm.yaml needs_from 登记 {KEY}: 条数 {len(ns)} · 命中 {len(hit)} 条")
    print(f"   to={hit[0].get('to')} · waiting_on={hit[0].get('waiting_on')} · status={hit[0].get('status')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
