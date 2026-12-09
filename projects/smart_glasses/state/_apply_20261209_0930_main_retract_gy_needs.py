#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261209_0930_main_retract_gy_needs.py
======================================================================
★撤回 09:15 误登记的 4 条「几何让位」need (GY-1~GY-4)
★为什么撤回 (★本机实读 pm.yaml 查实·不是推测★):
  `boss_boardtrip_tp_csi_reloc_method_20261204` (D4) 在 pm.yaml 里【已经有 decision】:
    decided_at = 2026-12-04 08:50 · decided_by = boss
    decision   = 「D4 = 建议默认值 · ② 挪板 = 四只 TP 挪出 SOM_AREA (框外净空 ≥ 0.60mm) · ①③ 排除」
    凭据       = 老板 2026-12-04 08:50 原话「D1~D7按建议值设置」
  ⇒ ★**「挪不挪」老板 12-04 就拍完了** ⇒ 我 09:15 那条 GY-1 是在【重问已拍项】⇒ 必须撤回
  ⇒ GY-2 (P-1/P-2/P-3 改法) / GY-4 (先验哪只) = 执行细节 ⇒ 项目总工自己裁, 不该占老板拍板面
  ⇒ GY-3 (框右沿 3 只) = ISS-430 Q5 登记「main / boss 待裁」⇒ 由 main 裁 (理由写进 round log)
★保留: CL-1 (ISS-097 验证分离·只有老板能解) · CL-2 (ISS-116 验签) · BUY-1 (ISS-156 三件外购件·花钱选型)
★纪律: 只写 main 自己的分片 · 走 frag_write.update_fragment 原子写 · 落盘后逐条回读自证
"""
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from frag_write import update_fragment, load_fragment, frag_path  # noqa: E402

DRY = "--dry" in sys.argv
RETRACT = [
    "boss_geom_yield_tp_csi_move_20261209",
    "boss_geom_yield_generator_fix_choice_20261209",
    "boss_geom_yield_right_edge_3tp_same_batch_20261209",
    "boss_geom_yield_first_verify_tp_csi_d0_n_20261209",
]
KEEP = [
    "boss_iss097_verify_separation_remedy_20261209",
    "boss_iss116_totalsheet_signoff_20261209",
    "boss_iss156_three_buy_parts_default_20261209",
]


def entry_md5(e):
    return hashlib.md5(json.dumps(e, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()


def main():
    p = frag_path("main")
    before = load_fragment("main")
    old = before.get("needs_from") or []
    old_md5 = [entry_md5(e) for e in old]
    present = [k for k in RETRACT if any(e.get("key") == k for e in old)]
    print(f"[前] needs_from = {len(old)} 条 · 待撤回 {len(present)} 条 (盘上实有) · 声明撤回 {len(RETRACT)} 条")
    if DRY:
        for k in present:
            print("  (dry) -", k)
        return 0
    if not present:
        print("★ 4 条都不在盘上 ⇒ 零改动 (幂等)")
        return 0

    bak = p + ".bak_20261209_0930_pre_retract_gy"
    if not os.path.exists(bak):
        shutil.copy2(p, bak)
        print(f"[备份] {bak}")

    def mutate(d):
        lst = d.get("needs_from") or []
        d["needs_from"] = [e for e in lst if e.get("key") not in RETRACT]

    update_fragment("main", mutate)

    after = load_fragment("main")
    new = after.get("needs_from") or []
    ok = True
    print(f"[后] needs_from = {len(new)} 条")
    if len(new) != len(old) - len(present):
        print("✗ 条数不对"); ok = False
    keys_now = {e.get("key") for e in new}
    for k in RETRACT:
        if k in keys_now:
            print("✗ 撤回失败:", k); ok = False
    for k in KEEP:
        if k not in keys_now:
            print("✗ 该保留的没了:", k); ok = False
    # ★未被撤回的条目必须逐条逐字未变 (按 key 对拍)
    new_by_key = {}
    for e in new:
        new_by_key.setdefault(e.get("key"), []).append(entry_md5(e))
    for e, m in zip(old, old_md5):
        k = e.get("key")
        if k in RETRACT:
            continue
        if m not in new_by_key.get(k, []):
            print("✗ 未撤回的条目变了:", k); ok = False
    if set(after.keys()) != set(before.keys()):
        print("✗ 顶层 key 集变了"); ok = False
    print("★回读自证:", "全过" if ok else "有问题")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
