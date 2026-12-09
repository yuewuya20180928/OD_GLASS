#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261209_0915_main_register_geom_ask_needs.py
======================================================================
★把「几何让位 + 两条只有老板能解的 + 三件外购件」共 7 条 need 登记进 main 自己的分片 pm.yaml
★为什么: ISS-430 交卷页逐字写着「挪不挪 / 挪到哪 = 老板的拍板」, 但 advance.py 的 decisions = 0
  ⇒ 老板的拍板面【看不见】它们 ⇒ 几何让位这个真瓶颈一直卡在看不见的地方 (臂 v/w/x 三连已证)
★纪律:
  · 只写 main 自己的分片 (state/fragments/pm.yaml), 走 frag_write.update_fragment 原子写
  · 幂等: key 已存在则跳过 (不重复追加)
  · 落盘后逐条回读 + 老条目逐条 md5 对拍 (★不许只信脚本自报成功★)
用法: python3 state/_apply_20261209_0915_main_register_geom_ask_needs.py [--dry]
"""
import hashlib
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from frag_write import update_fragment, load_fragment, frag_path  # noqa: E402

DRY = "--dry" in sys.argv
SINCE = "2026-12-09"
DUE = "2026-12-12"
REF = "DECISION_ASK_2026-12-09_GEOM_YIELD.md"

NEEDS = [
    {"key": "boss_geom_yield_tp_csi_move_20261209", "code": "GY-1",
     "item": "★[几何让位·卡板] 4 只 TP_CSI_* (真板 y=55.3, 在 SOM_AREA 框 x[8..76] y[6..56] 内 ⇒ 探针够不到, 距 J_SOM_P2 真铜 0.360mm) 挪不挪出承载区? a=挪(板md5变1次+投产包74件重出·不加趟+3网重布) / b=不挪(记已知偏差·丧失CSI差分现场调试能力)",
     "sugg": "a 挪 (★main 建议·非已决定★)"},
    {"key": "boss_geom_yield_generator_fix_choice_20261209", "code": "GY-2",
     "item": "★[几何让位·卡板] 生成器落位改法选哪个? P-1=只加 _KO_BOX(12候选全灭⇒引线拉长28.5~52.5mm) / P-2=扩候选表 / P-3=PCB_PART_POS 钉位(零改源码·离伙伴1.50mm)",
     "sugg": "P-3 钉位 (★main 建议·非已决定★)"},
    {"key": "boss_geom_yield_right_edge_3tp_same_batch_20261209", "code": "GY-3",
     "item": "★[几何让位] 框右沿 3 只 (TP_DSI_D3_P / TP_ID / TP_PG_VCORE, x=75.7, 焊盘右沿 75.990 ⇒ 距框边 0.010mm) 要不要与 TP_CSI_* 同批挪? a=同批(不加趟) / b=只登记为已知偏差",
     "sugg": "a 同批 (★main 建议·非已决定★)"},
    {"key": "boss_geom_yield_first_verify_tp_csi_d0_n_20261209", "code": "GY-4",
     "item": "★[几何让位] 要不要先用 TP_CSI_D0_N (自身网 CSI_D0_D0_N 零铜且已在 45 断点里 ⇒ 零额外代价) 做沙盒首个验证? a=是 / b=四只一起上",
     "sugg": "a 是 (★main 建议·非已决定★)"},
    {"key": "boss_iss097_verify_separation_remedy_20261209", "code": "CL-1",
     "item": "★[只有老板能解] ISS-097 关机语义内容 12-01 已拍完 (G1a-8 已绿), 剩验证分离违规 (owner=verify_by=boss): a=允许 owner 改回 main + verify_by 改 hw-lead 独立验 / b=保持现状(闸留1条红)",
     "sugg": "a (★main 建议·非已决定★)"},
    {"key": "boss_iss116_totalsheet_signoff_20261209", "code": "CL-2",
     "item": "★[只有老板能解] ISS-116 (GitHub 总表 + token 守护) 总表形态过目了没有? a=过目了⇒main 落 verified(只记账) / b=还没⇒due 顺延并写理由",
     "sugg": "a (★main 建议·非已决定★)"},
    {"key": "boss_iss156_three_buy_parts_default_20261209", "code": "BUY-1",
     "item": "★[demo 供应链] ISS-156 三件外购件按默认建议走吗? ①camera=公开现货 IMX415 模组 ②屏=公开现货 8HD/10FHD DSI 一体屏 ③视涯 0.49\" 只在整机阶段 ⇒ demo 不依赖定制件",
     "sugg": "拍 (★main 建议·非已决定★)"},
]


def entry_md5(e):
    # ★YAML 里的 since/due 会被解析成 datetime.date ⇒ json 需要 default=str 才能序列化
    return hashlib.md5(json.dumps(e, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()


def main():
    p = frag_path("main")
    before = load_fragment("main")
    old_needs = before.get("needs_from") or []
    old_md5 = {i: entry_md5(e) for i, e in enumerate(old_needs)}
    old_keys = {e.get("key") for e in old_needs}
    todo = [n for n in NEEDS if n["key"] not in old_keys]
    print(f"[前] needs_from = {len(old_needs)} 条 · 本次待追加 {len(todo)} 条 · 已存在跳过 {len(NEEDS) - len(todo)} 条")
    if DRY:
        for n in todo:
            print("  (dry) +", n["code"], n["key"])
        return 0
    if not todo:
        print("★ 7 条全部已存在 ⇒ 零改动 (幂等)")
        return 0

    bak = p + ".bak_20261209_0915_pre_geom_ask_needs"
    if not os.path.exists(bak):
        shutil.copy2(p, bak)
        print(f"[备份] {bak}")

    def mutate(d):
        lst = d.setdefault("needs_from", [])
        for n in todo:
            lst.append({
                "key": n["key"],
                "to": "boss",
                "waiting_on": "boss",
                "item": n["item"],
                "since": SINCE,
                "due": DUE,
                "code": n["code"],
                "suggested_default_not_decided": n["sugg"],
                "ref": REF,
            })

    update_fragment("main", mutate)

    # ★落盘后逐条回读 (不许只信脚本自报)
    after = load_fragment("main")
    new_needs = after.get("needs_from") or []
    print(f"[后] needs_from = {len(new_needs)} 条")
    ok = True
    if len(new_needs) != len(old_needs) + len(todo):
        print("✗ 条数不对"); ok = False
    for i, e in enumerate(old_needs):
        if entry_md5(new_needs[i]) != old_md5[i]:
            print(f"✗ 老条目 #{i} 变了: key={e.get('key')}"); ok = False
    got = {e.get("key") for e in new_needs}
    for n in todo:
        if n["key"] not in got:
            print("✗ 没落上:", n["key"]); ok = False
    # 顶层 key 集不许变
    if set(after.keys()) != set(before.keys()):
        print("✗ 顶层 key 集变了:", set(before.keys()) ^ set(after.keys())); ok = False
    print("★回读自证:", "全过" if ok else "有问题")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
