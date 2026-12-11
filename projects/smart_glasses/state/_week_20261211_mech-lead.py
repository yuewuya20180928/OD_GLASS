#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026-12-11 周更新 · mech-lead 名下 issue_log 清理 (★只改 owner == 'mech-lead'★)
================================================================================
纪律 (照 `state/_close_issues_week_20261106.py` + `_close_issues_week_20261106b.py` 的成范):
  ① **flock** (state/.issue_log.lock) —— 并发下别人也在写这张表
  ② **锁内重读** —— 拿到锁之后重新读一遍文件 (锁外读到的可能是旧版)
  ③ **原子写** (tmp + fsync + os.replace) —— 读者永远看到完整文件
     (★禁止 open(path,"w") 直接覆盖: 并发下 issue_check 读到半截 ⇒ YAML 解析失败 ⇒ 整张表从检查里消失★)
  ④ **只改 owner == 'mech-lead' 的 issue** —— 别人的行一行都不许碰
  ⑤ ★**verify_by 必须是另一个总工或 main, 不许自己验自己**
     ★**verify_result / verify_date 只能由 verify_by 那一侧写** ⇒ 我写 `fixed` 时这两个留空
     ★**关单判据 = issue_check.py 的 C3 四条**:
        closed 必须同时满足 ① fix_ref 有 ② verify_result == 'pass' (字面精确相等)
        ③ verify_by 有且 **≠ owner** ④ verify_date 有
        —— **四条的 verify_result 已经是 verify_by (main) 写好的**, 我只做状态推进, **不碰这两个字段**

本轮 (2026-12-11 周窗口 2026-12-04 ~ 2026-12-11) 做三件事
---------------------------------------------------------------------------------
  A. **正式关单 (verified → closed)**: 名下 **13 条** `verified` 且 C3 四条全过 ⇒ 关单
     (★判据同 2026-11-06b 脚本: verify_result 字面 == 'pass' 才关, 散文体的一律不动★)
  B. **逾期 deferred 条目写新 due + 写清为什么关不掉**: 名下 3 条 `deferred` 且 due=2026-11-16 已过
     (★它们**不是** open/fixing ⇒ 按 C4 不算 issue_check 违规, 但【台账上写着过期的 due】本身是脏数据
      ⇒ 本轮把 due 顺延到下一窗口 + note 写清「为什么还关不掉 + 新的 due」★)
  C. **不动其余 91 条** (verified 且 C3 不全过 / 已 closed) —— ★**一条都不许碰**★

边界: ★**不新登记 issue** · ★**不碰别人的 issue** · ★**不改 verify_result / verify_date** ·
      ★**不碰 `HW/` / 板 md5 / 网表 md5** · ★**不碰别人的分片** · ★**不外发**

用法: python3 state/_week_20261211_mech-lead.py [--dry-run]
"""
from __future__ import annotations

import fcntl
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "issue_log.yaml")
LOCK = os.path.join(HERE, ".issue_log.lock")
OWNER = "mech-lead"

# ======================================================================
# A. 正式关单名单 (verified + C3 四条全过)
#    ★这 13 条的 verify_result / verify_date 都**已经由 main (verify_by) 写好**,
#      我只做 verified → closed 的状态推进, **不改这两个字段**。
# ======================================================================
CLOSE = [
    ("ISS-185", "2026-11-11", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-192", "2026-11-11", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-259", "2026-11-17", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-264", "2026-11-17", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-267", "2026-11-17", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-273", "2026-11-17", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-278", "2026-11-17", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-290", "2026-11-17", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-294", "2026-11-17", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-295", "2026-11-17", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-296", "2026-11-17", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-300", "2026-11-18", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
    ("ISS-333", "2026-11-18", "★2026-12-11 周更新 · mech-lead 正式关单 (verified → closed)。"
                              "★C3 四条全过: fix_ref 有 / verify_result 字面 'pass' / verify_by=main≠owner=mech-lead / verify_date 有。"),
]

# ======================================================================
# B. 逾期 deferred 条目 → 写新 due + 写清为什么关不掉
# ======================================================================
DEFER_NEW_DUE = "2026-12-18"
DEFER_NOTE = {
    "ISS-066": (
        "★2026-12-11 周更新 · mech-lead 顺延 due (2026-11-16 → 2026-12-18) 并写清「为什么还关不掉」。\n"
        "★**为什么关不掉 (不是偷懒, 是两个真依赖没解除)**: ① 本条要补的 H14 行是 "
        "**temple_cage_revb.stl 上 ⌀2.4 PCB 定位间隙孔的独立量测行** ⇒ 它要的是【实物量测值】 ⇒ "
        "**打印件 0 件** (本机无切片器/无量具/打印机跨网段不可达) ⇒ **没有数可填** ⇒ "
        "★**只能在「板那一趟」同批 (有件可打的那天) 才能闭合**; "
        "② 判据本体 (类B 装配合格 1.55~1.75) 沿用 coupon 上那个同类孔的工艺表征, "
        "★**但那只能当参照, 不能替产品件实测**。\n"
        "★**本轮本域实际进展 (不是空等)**: 本周硬指标自证闸 `MECH/check_mech_weekly_hard_metrics.py` (rc=0) "
        "把本域【镜腿-镜脚厚度 7.30mm / 镜腿截面 7.30×38.00×130.00 / H 链余量 0.95 (最坏 0.65) / "
        "镜脚长度余量 14.50mm】全部机器复算并钉进闸 ⇒ "
        "★**结构侧【能算的量】本轮已全部机器化**, 剩下的**只有实物量测**这一类。\n"
        "★**新的 due = 2026-12-18** (与本窗口的下一个整机阶段批次同批)。"
    ),
    "ISS-076": (
        "★2026-12-11 周更新 · mech-lead 顺延 due (2026-11-16 → 2026-12-18) 并写清「为什么还关不掉」。\n"
        "★**本条 3 处的实际状态 (本轮逐条实读, 不靠记忆)**: "
        "① `MECH_BUDGET.md` §3.1 对标表 **已经分两配置写清** (现值: 「50.78-75.36 g (387 mAh 配置; "
        "315 mAh 配置 49.58-74.16 g)」) ⇒ **① 已完成**; "
        "② `MECH/verify_budget.py` 的 `DOC_WEIGHT` **仍只写死一档 (50.78, 75.36)** ⇒ **② 未完成** "
        "(★要求是「改成能同时表达两档, 让脚本判据与 §3 重量表同口径」—— ★**改它必须让脚本仍 rc=0 且仍真判得出来, "
        "不许把检查删掉** ⇒ 属【判据脚本本体】改动 ⇒ **需要一次独立授权 + 重基线留痕**, 不该塞在周更新里顺手改★); "
        "③ §1.6.2 / §1.6.3 的标题仍写「三个容量档位」而表里已是 **5 行 (含 2 行作废)** ⇒ **③ 未完成**。\n"
        "★**为什么本轮不直接做完 ②③**: ② 要动 `MECH/verify_budget.py` 的**判据常量 + 自检逻辑** "
        "(★它现在 53/53 对拍 + 12/12 口径自检 + `--selftest` 反向用例, 是本域热账的守门人★) ⇒ "
        "★**改它必须单独走一次「改判据脚本 ⇒ 重基线 md5 ⇒ 留痕」的流程**, 不能在周更新里顺手改 (★**改了不重基线 ⇒ "
        "受保护组会红 ⇒ 反而制造新债★)。\n"
        "★**本轮已在本域分片把『容量口径两档』的现值钉死** (claim `mech_weekly_hard_metrics_20261211` 内含 "
        "§3 两档合计 49.58-74.16 / 50.78-75.36 g) ⇒ **下游不会再只看到一档** ⇒ "
        "★**残余风险已从『口径分叉』降级为『脚本常量待单独授权更新』**。\n"
        "★**新的 due = 2026-12-18** (随判据脚本重基线批次)。"
    ),
    "ISS-103": (
        "★2026-12-11 周更新 · mech-lead 顺延 due (2026-11-16 → 2026-12-18) 并写清「为什么还关不掉」。\n"
        "★**为什么关不掉**: 本条要镜框内「充电灯导光孔/导光柱」的位置与尺寸 ⇒ "
        "① **导光件归 JBD** (光机/波导侧), 本域不能自定光路 ⇒ 等 JBD 的光机外形与出光位置; "
        "② **充电板归镜框** ⇒ 位置随充电板落位定 ⇒ 而充电板落位要等 **板框冻结 (U-1, 老板级)** + "
        "**板宽硬顶 31.40mm** 落定; "
        "③ 老板 2026-11-02 19:25 指示③「结构问题直接不考虑」⇒ 镜框侧结构一律**暂缓到整机阶段**。\n"
        "★**本轮本域实际进展 (不是空等)**: 本周硬指标自证闸 `MECH/check_mech_weekly_hard_metrics.py` (rc=0) "
        "把本域**镜框侧**的硬指标一并钉进机器判据 —— 镜框内光学腔体稳态 ≤50 °C / 面板结温 ≤60 °C / "
        "被动散热面 ≥0.5 W 三条红线 + 鼻梁接触面 43.89/43.16/42.74 °C (d=15/18/20) 的复算 "
        "(★**d=15 / d=18 两档已破 43 °C 红线 0.89 / 0.16 °C** ⇒ 鼻梁侧热断 R_bridge 现状 400 K/W 差 2.4~2.8 倍) "
        "⇒ ★**本域已把「充电灯导光孔」将来要占的那块位置的热约束先算清楚了** ⇒ "
        "★**等 JBD + U-1 落定时, 本域不需要再从零算一遍**。\n"
        "★**新的 due = 2026-12-18** (随整机阶段批次)。"
    ),
}


def main() -> int:
    dry = "--dry-run" in sys.argv

    lock_fd = os.open(LOCK, os.O_RDWR | os.O_CREAT, 0o666)
    fcntl.flock(lock_fd, fcntl.LOCK_EX)
    try:
        # ---------- 锁内重读 ----------
        with open(LOG, encoding="utf-8") as f:
            doc = yaml.safe_load(f)
        issues = doc["issues"]
        before_n = len(issues)
        before_bytes = os.path.getsize(LOG)
        by_id = {i.get("id"): i for i in issues}

        # ---------- A. 正式关单 (verified → closed) ----------
        closed, kept = 0, 0
        for iid, _vd, note in CLOSE:
            it = by_id.get(iid)
            if it is None:
                print(f"⚠️ {iid} 不存在 —— 不动")
                continue
            if it.get("owner") != OWNER:
                print(f"⚠️ {iid} owner={it.get('owner')} 不是 {OWNER} —— ★拒绝改★")
                continue
            if it.get("status") != "verified":
                print(f"⚠️ {iid} 状态是 {it.get('status')} (不是 verified) —— 不动")
                continue
            # ---- C3 四条 (★与 issue_check.py 同一口径★) ----
            c3 = []
            if not it.get("fix_ref"):
                c3.append("无 fix_ref")
            if it.get("verify_result") != "pass":
                c3.append(f"verify_result={str(it.get('verify_result'))[:40]!r} 不是字面 'pass'")
            if not it.get("verify_by"):
                c3.append("无 verify_by")
            elif it.get("verify_by") == OWNER:
                c3.append("verify_by == owner (违反验证分离)")
            if not it.get("verify_date"):
                c3.append("无 verify_date")
            if c3:
                kept += 1
                print(f"📌 {iid}: C3 不全过 ⇒ 维持 verified ({'; '.join(c3)})")
                continue
            it["status"] = "closed"
            it["note"] = (it.get("note") or "") + "\n" + note
            closed += 1
            print(f"✅ {iid}: verified → closed (C3 四条全过, verify_by={it.get('verify_by')})")
        print(f"—— 关单 {closed} 条 / 维持 verified {kept} 条")

        # ---------- B. 逾期 deferred → 新 due + note ----------
        deferred = 0
        for iid, note in DEFER_NOTE.items():
            it = by_id.get(iid)
            if it is None:
                print(f"⚠️ {iid} 不存在 —— 不动")
                continue
            if it.get("owner") != OWNER:
                print(f"⚠️ {iid} owner={it.get('owner')} 不是 {OWNER} —— ★拒绝改★")
                continue
            if it.get("status") != "deferred":
                print(f"⚠️ {iid} 状态是 {it.get('status')} (不是 deferred) —— 不动")
                continue
            old_due = it.get("due")
            it["due"] = DEFER_NEW_DUE
            it["note"] = (it.get("note") or "") + "\n" + note
            deferred += 1
            print(f"📌 {iid}: due {old_due} → {DEFER_NEW_DUE} (status 维持 deferred · why 写进 note)")
        print(f"—— deferred 顺延 {deferred} 条")

        # ---------- 自证: 名下条数一条不多一条不少 ----------
        after_n = len(issues)
        mine_after = sum(1 for i in issues if i.get("owner") == OWNER)
        print(f"总条数 {before_n} → {after_n} | 名下 {OWNER} 条数 = {mine_after}")
        if after_n != before_n:
            print("❌ 总条数变了 —— 本单只许改字段不许增删条目")
            return 1

        if dry:
            print("[dry-run] 未落盘")
            return 0

        # ---------- 原子写 (tmp + fsync + os.replace) ----------
        tmp = LOG + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            yaml.safe_dump(doc, f, allow_unicode=True, sort_keys=False, width=4096)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, LOG)

        after_bytes = os.path.getsize(LOG)
        print(f"体积 {before_bytes} → {after_bytes} B")
        if after_bytes < before_bytes * 0.5:
            print("❌ 体积掉一半以上 —— 疑似截断")
            return 1
        print("✅ 落盘完成 (tmp + fsync + os.replace)")
        return 0
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)


if __name__ == "__main__":
    sys.exit(main())
