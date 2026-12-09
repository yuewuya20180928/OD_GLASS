#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261209_0935_main_append_onepager_3rows.py
======================================================================
★把【真正还要老板拍】的 3 条 (CL-1 / CL-2 / BUY-1) 以【表格行】追加进决策一页纸
★为什么必须追加 (★不是可选项★):
  `state/check_boss_decision_onepager_closure.py` 的 T1 判「advance.py 列出的每条待拍板 key
  必须出现在一页页的【表格行】里」· T2 判「老板答完面上看得见的 ⇒ 清单归零」
  ⇒ 只登记 need 而不落页 ⇒ 闭环闸恒红 (★09:15 实测 rc=1★)
★纪律: ★追加式★ —— 老文件每一行都必须还在新文件里且顺序不变 (★落盘后逐行对拍自证★)
"""
import os
import shutil
import sys

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGER = os.path.join(PROJ, "DECISION_ONE_PAGER_2026-11-22.md")
DRY = "--dry" in sys.argv

BLOCK = """
---

## ★㉟ 2026-12-09 09:3x 追加 · 真正还要老板拍的 3 条 (★main 登记 · 老板回函码见「回函码」列★)

> ★**为什么只有 3 条**: ★**几何让位 (四只 `TP_CSI_*` 挪不挪) 老板 2026-12-04 08:50 已拍** (`boss_boardtrip_tp_csi_reloc_method_20261204` = D4 = ② 挪板 · 框外净空 ≥ 0.60mm) ⇒ ★**不重问**★;
> ★**落位改法 (P-1/P-2/P-3) 与「先验哪只」= 执行细节 ⇒ 项目总工自己裁** ⇒ 不占拍板面;
> ★**框右沿 3 只 (`TP_DSI_D3_P` / `TP_ID` / `TP_PG_VCORE`, 距框边 0.010mm) = ISS-430 Q5 ⇒ main 裁「同批挪」(同趟不加趟; 老板要推翻随时说)** ★
> ★**出处**: `DECISION_ASK_2026-12-09_GEOM_YIELD.md` · `state/ROUND_LOG_main_2026-12-09_0915_arm_w_x_verdict_and_geom_ask.md` ★

| need key | 回函码 | 问什么 | 选项 | ★建议默认值 (非已决定)★ | 不拍的后果 |
|---|---|---|---|---|---|
| ★`boss_iss097_verify_separation_remedy_20261209`★ | ★**CL-1**★ | ISS-097 (关机语义 + 负载开关) 内容 12-01 已拍完 (G1a-8 已绿), 剩下的只是【验证分离】: 台账 `owner=boss` 且 `verify_by=boss` ⇒ 闸判违规 | a = 允许 main 把 owner 改回 main + `verify_by` 改 hw-lead 独立验 · b = 保持现状 (闸留 1 条红, 登记为「只有老板能解」) | ★**a**★ | `issue_check` 永久留 1 条违规 (当前违规 3 条里的 1 条) |
| ★`boss_iss116_totalsheet_signoff_20261209`★ | ★**CL-2**★ | ISS-116 (GitHub 总表 + token 守护) 总表形态过目了没有? 现状 `status=fixed` 等验签, 已逾期 | a = 过目了 ⇒ main 落 `verified` (main 只记账, 不是验收人) · b = 还没 ⇒ due 顺延并写理由 (顺延的是催办时间, 不擦门) | ★**a**★ | 逾期挂着; 机制侧其实早已实测在跑 |
| ★`boss_iss156_three_buy_parts_default_20261209`★ | ★**BUY-1**★ | demo 三件外购件按默认建议走吗? ①camera = 公开现货 IMX415 模组 ②屏 = 公开现货 8HD/10FHD DSI 一体屏 ③视涯 0.49" 只在整机阶段 | 拍 / 不拍 (或逐项改) | ★**拍**★ ⇒ demo 完全不依赖任何定制件 | ISS-156 继续挂 (due 12-15); 选型不定 ⇒ 主板 FPC 座定不了 |

★**回函一行就够**: `CL-1=a CL-2=a BUY-1=拍` (★只回一部分也行, 没回的我不动★)
★**边界**: ★本块只登记待拍项 · 零写板 (板三证未变) · 零落表 · 零代拍 · 零外发★
"""


def main():
    old = open(PAGER, encoding="utf-8").read()
    old_lines = old.splitlines()
    if "boss_iss097_verify_separation_remedy_20261209" in old:
        print("★ 3 条已在页上 ⇒ 零改动 (幂等)")
        return 0
    if DRY:
        print(f"(dry) 将追加 {len(BLOCK.splitlines())} 行到 {os.path.relpath(PAGER, PROJ)} (原 {len(old_lines)} 行)")
        return 0
    bak = PAGER + ".bak_20261209_0935_pre_append_3rows"
    if not os.path.exists(bak):
        shutil.copy2(PAGER, bak)
        print(f"[备份] {os.path.relpath(bak, PROJ)}")
    with open(PAGER, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    new_lines = open(PAGER, encoding="utf-8").read().splitlines()
    ok = True
    # ★追加式自证: 老文件每一行都还在新文件里且顺序不变 (逐行对拍, 不比 md5)
    if len(new_lines) < len(old_lines):
        print("✗ 新文件比老文件短"); ok = False
    else:
        for i, ln in enumerate(old_lines):
            if new_lines[i] != ln:
                print(f"✗ 第 {i+1} 行变了: {ln[:60]!r} → {new_lines[i][:60]!r}")
                ok = False
                break
    for k in ("boss_iss097_verify_separation_remedy_20261209",
              "boss_iss116_totalsheet_signoff_20261209",
              "boss_iss156_three_buy_parts_default_20261209"):
        if k not in "\n".join(new_lines):
            print("✗ 缺 key:", k); ok = False
    print(f"[后] {len(old_lines)} → {len(new_lines)} 行 (+{len(new_lines)-len(old_lines)})")
    print("★追加式自证 (逐行对拍):", "全过" if ok else "有问题")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
