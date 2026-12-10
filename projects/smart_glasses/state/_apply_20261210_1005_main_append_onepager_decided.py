#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261210_1005_main_append_onepager_decided.py
======================================================================
★把老板 2026-12-10 09:50 的拍板 (CL-1 / CL-2 / BUY-1 三条全过) 以【表格行】追加进决策一页纸
★为什么必须追加 (★不是可选项★):
  `state/check_boss_decision_onepager_closure.py` 的 T1 判「advance.py 列出的每条待拍板 key
  必须出现在一页页的【表格行】里」· T2 判「老板答完面上看得见的 ⇒ 清单归零」
  ⇒ 只在 pm.yaml 落 decision 而不落页 ⇒ 闭环闸会红 (★09:15 实测 rc=1 的同款病★)
★纪律: ★追加式★ —— 老文件每一行都必须还在新文件里且顺序不变 (★落盘后逐行对拍自证★)
"""
import os
import shutil
import sys

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGER = os.path.join(PROJ, "DECISION_ONE_PAGER_2026-11-22.md")
ASK = os.path.join(PROJ, "DECISION_ASK_2026-12-09_GEOM_YIELD.md")
DRY = "--dry" in sys.argv

BLOCK = """
---

## ★㉠ 2026-12-10 10:0x 追加 · 老板 09:50 拍板落地 (CL-1 / CL-2 / BUY-1 三条全过)

> ★**老板原话 (★逐字·不加工★)**: 「**需要我拍板的都按建议值过 / 数显卡尺、千分尺这些我会去采购**」 (2026-12-10 09:50 · webchat)
> ★**机器对拍**: `python3 state/board_decision_reply_mapper.py --reply "CL-1=a CL-2=a BUY-1=拍"` ⇒ **3/3 ✅ 全对得上** ⇒ 才落表
> ★**落表位置**: `state/fragments/pm.yaml` 的 `needs_from` 三条各加 `decision` / `decided_at` / `decided_by` ⇒ **「建议默认值 (非已决定)」标记已删** ⇒ **拍板面归零**

| need key | 回函码 | 老板选 | 落表/落地位置 | ★实现说明 (★main 裁·理由写清★) | 现状 |
|---|---|---|---|---|---|
| ★`boss_iss097_verify_separation_remedy_20261209`★ | ★**CL-1**★ | ★**a**★ | `state/issue_log.yaml` ISS-097 · `verify_by` → **hw-lead** | ★**只换独立验方, owner 保留 boss** ⇒ ★**C3 验证分离成立 (verify_by=hw-lead ≠ owner=boss) ⇒ 比「owner 改回 main」更严** ★ ⇒ ★**不动 owner 的理由: 台账唯一写入口 `state/issue_edit.py` 白名单不含 owner (★自测逐字断言「owner 改写必须被拒写」★) ⇒ 不为一条单放松那个守卫** ★ | ★`status=verified` 保留 · `verify_date=2026-12-01` 保留 (★真实内容验收日, 不篡改★) · ★**hw-lead 的独立复核动作**排在它当前那单之后签收 ★ |
| ★`boss_iss116_totalsheet_signoff_20261209`★ | ★**CL-2**★ | ★**a**★ | `state/issue_log.yaml` ISS-116 · `verify_by` → **sw-lead** · `due` → **2026-12-18** | ★**老板的过目 = 验收动作已发生** ⇒ ★**但 C3 禁 `verify_by==owner`(owner=boss) ⇒ verify_by 改 sw-lead (第三方独立复核)** ⇒ ★**status 不提前改 verified (★没真签就不许写 verified★)** ★ | ★`status=fixed` 保留 · ★**sw-lead 复核已派单** (runId `377be487`·`agent:sw-lead:subagent:140de5f0…`) ⇒ 复核落地后由 sw-lead 签 `verified` + `verify_date` ★ |
| ★`boss_iss156_three_buy_parts_default_20261209`★ | ★**BUY-1**★ | ★**拍**★ | `state/issue_log.yaml` ISS-156 (note + fix_ref) | ★**三件外购件按默认建议走**: ①camera=公开现货 IMX415 模组 ②屏=公开现货 8HD/10FHD DSI 一体屏 ③视涯 0.49" 只在整机阶段 ⇒ ★**demo 完全不依赖任何定制件** ★ | ★`status=open` 保留 (★选型已定 ≠ 器件已定/已到手★) ⇒ 下一步 = 查公开在售具体型号 + 拿 FPC 针位表 (相机先选·屏次之·SOM 最后) ★ |
| ★(执行面·非拍板)★ `ISS-041` 测试设备 | ★—★ | ★**老板本人采购**★ | `state/issue_log.yaml` ISS-041 (note) · `due` → **2026-12-18** | ★老板原话「数显卡尺、千分尺这些我会去采购」⇒ ★**① 量具 = 老板本人采购 (执行人已定)** ⇒ ★**② RK3572 板/模组 + 电源表/电流探头**: 原话里的「这些」按字面**可能同批** ⇒ main 已按【同批采购】登记, ★**若不含 ② 请老板一句推翻** ⇒ main 回填 (★未代拍: 登记里明写可推翻★) ★ | ★`status=open` 保留 (★东西没到手 ⇒ G3 那一关仍不可判通过★) ⇒ ★**due 顺延 = 催办时间 (7 天采购窗口), 不是已定时间** ★ |

★**边界**: ★本块只登记已拍项与落地读数 · 零写板 (板三证 `611b869e…` / 4,940,213 B / `2026-11-06 07:07:17` 逐字节未动) · 零改生成器 · 零改既有闸 · 零外发 · ★**未代老板拍板 (逐字留痕)** ★
"""

ASK_BLOCK = """
---

## ★★已决 (★2026-12-10 10:0x main 登记★)★★

★**本页这 3 条 (CL-1 / CL-2 / BUY-1) 老板 2026-12-10 09:50 已拍: 「需要我拍板的都按建议值过」⇒ 全部按建议默认值过。**
★**逐字凭据**: 「需要我拍板的都按建议值过 / 数显卡尺、千分尺这些我会去采购」
★**机器对拍**: `board_decision_reply_mapper.py --reply "CL-1=a CL-2=a BUY-1=拍"` ⇒ 3/3 ✅
★**落地读数**: `DECISION_ONE_PAGER_2026-11-22.md` §㉠ · `state/fragments/pm.yaml` (3 条 need 各加 decision) · `state/issue_log.yaml` (ISS-097 / ISS-116 / ISS-156 / ISS-041)
★**本页正文一字未删** (★追加式·老行逐行对拍过★)
"""


def append_with_backup(path, block, marker, bak_tag):
    old = open(path, encoding="utf-8").read()
    old_lines = old.splitlines()
    if marker in old:
        print(f"★ 已存在 ⇒ 零改动 (幂等): {os.path.relpath(path, PROJ)}")
        return True
    if DRY:
        print(f"(dry) 将追加 {len(block.splitlines())} 行到 {os.path.relpath(path, PROJ)} (原 {len(old_lines)} 行)")
        return True
    bak = path + bak_tag
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
        print(f"[备份] {os.path.basename(bak)}")
    with open(path, "a", encoding="utf-8") as f:
        f.write(block)
    new_lines = open(path, encoding="utf-8").read().splitlines()
    if len(new_lines) < len(old_lines):
        print("✗ 新文件比老文件短")
        return False
    for i, ln in enumerate(old_lines):
        if new_lines[i] != ln:
            print(f"✗ 第 {i+1} 行变了: {ln[:60]!r} → {new_lines[i][:60]!r}")
            return False
    print(f"✔ 追加式自证通过: {os.path.relpath(path, PROJ)} · 老 {len(old_lines)} 行逐行未变 → 新 {len(new_lines)} 行")
    return True


def main():
    ok = True
    ok &= append_with_backup(PAGER, BLOCK, "## ★㉠ 2026-12-10 10:0x 追加",
                             ".bak_20261210_1005_pre_append_decided")
    ok &= append_with_backup(ASK, ASK_BLOCK, "## ★★已决 (★2026-12-10 10:0x main 登记★)★★",
                              ".bak_20261210_1005_pre_decided_banner")
    for k in ("boss_iss097_verify_separation_remedy_20261209",
              "boss_iss116_totalsheet_signoff_20261209",
              "boss_iss156_three_buy_parts_default_20261209"):
        txt = open(PAGER, encoding="utf-8").read()
        if k not in txt:
            print(f"✗ 一页纸里缺 key: {k}")
            ok = False
    print("★ 三条 key 在一页纸的表格行里都在" if ok else "★ 有问题")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
