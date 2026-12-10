#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261210_1000_main_land_cl1_cl2_buy1.py
======================================================================
★落老板 2026-12-10 09:50 的拍板 (CL-1 / CL-2 / BUY-1 三条全过) + ISS-041 采购执行登记
★凭据 (★逐字留痕·★不加工★):
  老板 2026-12-10 09:50 原话: 「需要我拍板的都按建议值过 / 数显卡尺、千分尺这些我会去采购」
  ⇒ 对拍: `python3 state/board_decision_reply_mapper.py --reply "CL-1=a CL-2=a BUY-1=拍"` → 3/3 ✅ 全对得上
★纪律:
  · 只写 main 自己的分片 pm.yaml (走 frag_write.update_fragment 原子写)
  · 台账只经 state/issue_edit.py (唯一合法写入口) · ★**不碰 owner 字段** (★它在白名单外·
    自测专门断言「owner 改写必须被拒写」⇒ 不许为一条单放松那个守卫★)
  · 零写板 · 零改生成器 · 零改既有闸 · 零外发 · 零代老板拍板
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from frag_write import update_fragment, load_fragment, frag_path  # noqa: E402

DRY = "--dry" in sys.argv
BOSS_QUOTE = ("需要我拍板的都按建议值过 / 数显卡尺、千分尺这些我会去采购")

DECISIONS = {
    "boss_iss097_verify_separation_remedy_20261209": (
        "a (★老板 2026-12-10 09:50 原话「需要我拍板的都按建议值过」· CL-1=a★)",
        "a = 允许 main 把 owner 改回 main + verify_by 改 hw-lead 独立验",
        "★**实现选择 (★main 裁·★理由写清★)**: 台账唯一写入口 `state/issue_edit.py` 的白名单**不含 owner**"
        " (自测逐字断言「白名单外字段 owner ⇒ 拒写」) ⇒ ★**不为了落一条单去放松那个守卫** ⇒ "
        "★**改走实质路径**: 只把 `verify_by` 由 boss 改 **hw-lead** (★owner 保留 boss★) ⇒ "
        "★C3 验证分离照样成立 (verify_by=hw-lead ≠ owner=boss) ⇒ 且比「owner 改回 main」更严** ⇒ "
        "★hw-lead 的【独立复核动作】排在它当前那单 (CONN_CAM 取证) 之后签收★",
    ),
    "boss_iss116_totalsheet_signoff_20261209": (
        "a (★老板 2026-12-10 09:50 原话「需要我拍板的都按建议值过」· CL-2=a = 总表形态过目了★)",
        "a = 过目了 ⇒ main 落 verified (只记账)",
        "★**实现选择**: 老板的过目 = 验收动作; 但 C3 禁止 `verify_by == owner` (owner=boss) ⇒ "
        "★**verify_by 改 sw-lead (第三方独立复核)** ⇒ 已派单给 sw-lead 做机制侧实测复核 ⇒ "
        "★复核落地后由 sw-lead 签 `verified` + verify_date; 在那之前本条保持 `fixed` (★逾期计数不增加★)",
    ),
    "boss_iss156_three_buy_parts_default_20261209": (
        "拍 (★老板 2026-12-10 09:50 原话「需要我拍板的都按建议值过」· BUY-1=拍★)",
        "拍 / 不拍 (或逐项改)",
        "★**三件外购件按默认建议走**: ①camera = 公开现货 IMX415 模组 ②屏 = 公开现货 8HD/10FHD DSI 一体屏 "
        "③视涯 0.49\" **只在整机阶段** ⇒ ★**demo 完全不依赖任何定制件** ★",
    ),
}


def entry_md5(e):
    return hashlib.md5(json.dumps(e, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()


def main():
    before = load_fragment("main")
    old_nf = list(before.get("needs_from") or [])
    print(f"[前] needs_from = {len(old_nf)} 条")
    old_md5 = {e.get("key"): entry_md5(e) for e in old_nf if isinstance(e, dict)}

    targets = set(DECISIONS)
    present = {e.get("key") for e in old_nf if isinstance(e, dict)}
    missing = targets - present
    if missing:
        print(f"✗ pm.yaml 里缺这些 need: {sorted(missing)}")
        return 1

    if DRY:
        for k, (dec, opt, impl) in DECISIONS.items():
            print(f"(dry) {k} ⇒ decision={dec}")
        return 0

    # ---- 备份 ----
    bak = frag_path("main") + ".bak_20261210_1000_pre_land_cl1_cl2_buy1"
    if not os.path.exists(bak):
        shutil.copy2(frag_path("main"), bak)
        print(f"[备份] {os.path.basename(bak)}")

    def mutate(d):
        lst = d.get("needs_from") or []
        for e in lst:
            if not isinstance(e, dict):
                continue
            k = e.get("key")
            if k not in DECISIONS:
                continue
            dec, opt, impl = DECISIONS[k]
            e["decision"] = (f"{dec} ⇒ 选项: {opt}。★实现: {impl}"
                             f" ★凭据: 老板 2026-12-10 09:50 原话「{BOSS_QUOTE}」")
            e["decided_at"] = "2026-12-10 09:50"
            e["decided_by"] = "boss (项目总工代录)"
            e.pop("suggested_default_not_decided", None)  # ★已决定 ⇒ 建议默认值标记必须去掉 (不许留「非已决定」字样)
        d["needs_from"] = lst
    update_fragment("main", mutate)

    after = load_fragment("main")
    new_nf = list(after.get("needs_from") or [])
    ok = True
    if len(new_nf) != len(old_nf):
        print(f"✗ needs_from 条数变了: {len(old_nf)} → {len(new_nf)}")
        ok = False
    changed = []
    for e in new_nf:
        if not isinstance(e, dict):
            continue
        k = e.get("key")
        if k in targets:
            changed.append(k)
            if not e.get("decision") or not e.get("decided_at"):
                print(f"✗ {k} 落表字段缺失")
                ok = False
            if "非已决定" in str(e.get("decision", "")):
                print(f"✗ {k} 的 decision 里还留着「非已决定」")
                ok = False
        elif old_md5.get(k) != entry_md5(e):
            print(f"✗ 非目标 need 被改了: {k}")
            ok = False
    if set(changed) != targets:
        print(f"✗ 落表目标不齐: {sorted(set(changed) ^ targets)}")
        ok = False
    print(f"[后] needs_from = {len(new_nf)} 条 · 目标 {len(changed)} 条已落 decision/decided_at/decided_by")
    print("★ 其余 need 条目逐条 md5 未变" if ok else "★ 有问题 ⇒ 见上")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
