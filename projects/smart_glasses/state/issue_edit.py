#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
issue_log.yaml 的**唯一合法并发写入口** (★2026-12-04 10:3x 新建★)

★为什么必须有这个脚本 (★实测出来的坑★):
  ① `state/issue_log.yaml` 现在 **6.5MB / 449 条 issue** —— 三个总工各自 read-modify-write
     ⇒ ★**后写的那份把先写的那份整段覆盖掉** (lost update) ⇒ ★**静默丢数据, 合并器还打 ✅**
     ⇒ ★**与 MEMORY 铁律「恒为 0 / 恒为空的指标比没有指标更危险」同源** (★这里是"恒为旧"★)
  ② 手改 6.5MB YAML 极易把 `_schema` / `_owners_legal` 弄坏 ⇒ ★合并器读不动 ⇒ 全盘失明
  ③ ★**铁律**: `fixed` / `verified` / `closed` 的 `verify_by` **不许等于 owner** (自己修的必须别人验)
     ⇒ ★**这条必须在写入口拦**, 不能靠每个 agent 自觉

★设计 (★与 frag_write.py 同款思路: 原子写 + 自证回读★):
  · 子 agent 只写**自己的一小块 patch 文件** (小、快、互不冲突)
  · 本脚本: **flock 独占锁** → ★**在锁内重新读** issue_log.yaml (⇒ 不吃别人的写) → 改 → 备份
    → ★**tempfile + os.replace 原子替换** → 回读自证 (逐条核对目标 id + 全量其余条目逐字未变)
  · 任何一条对不上 ⇒ ★**rc≠0 + 明确报哪条对不上** ⇒ 不许糊过去

用法:
  python3 state/issue_edit.py --patch <patch.yaml> [--dry-run]
  python3 state/issue_edit.py --self-test

patch 文件格式 (YAML):
  agent: hw-lead
  run_id: 2026-12-04_weekly_hw
  updates:
    - id: ISS-446
      set:
        status: fixed
        verify_by: main
        fix_ref: "HANDOFF/2026-12-04_hw-lead_周更新.md#B2"
      append_note: "2026-12-04 hw-lead 周窗口: ..."

退出码: 0=写入并自证通过 / 1=参数或内容错 / 2=自证失败(已回滚到备份) / 3=被锁阻塞
"""
from __future__ import annotations

import argparse
import fcntl
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
ILOG = os.path.join(HERE, "issue_log.yaml")
LOCK = os.path.join(HERE, ".issue_log.lock")

# ★允许改的字段 (★白名单 ⇒ 不许顺手改 id / owner / raised / severity / _schema★)
ALLOWED_FIELDS = {
    "status", "verify_by", "verify_date", "verify_result", "fix_ref",
    "due", "note", "need_keys", "external", "email_draft",
    # ★2026-12-08 20:0x main 加: ★**source_blocker 也要能修** (★实测: ISS-447 的该字段被写成一段散文
    #   ⇒ `issue_check.py` C5 判「幻觉引用」⇒ 违规 +1·★而该字段不在白名单 ⇒ 谁都修不了 (死锁)★)
    #   ★**不放松任何判据**: `issue_check.py` 仍然校验该值必须真实存在于 STATE 阻塞或台账 issue id
    "source_blocker",
}
# ★"修完了"的三种状态 ⇒ ★必须指定**别人**验 (★不许自己验自己★)
NEEDS_OTHER_VERIFIER = {"fixed", "verified", "closed"}


def atomic_write_yaml(path: str, data) -> None:
    """★原子写: 先写临时文件 → fsync → os.replace ⇒ ★任何时刻读到都是完整文件★"""
    text = yaml.safe_dump(data, allow_unicode=True, sort_keys=True, width=100)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".issue_log.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def load_ilog() -> dict:
    with open(ILOG, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict) or not isinstance(data.get("issues"), list):
        raise SystemExit("✗ issue_log.yaml 结构不对 (顶层不是 dict / 没有 issues 列表) ⇒ 拒写")
    return data


def issue_rows(doc: dict) -> dict:
    """⇒ {id: row} (★只认有 id 的 dict 行★)"""
    out = {}
    for r in doc.get("issues") or []:
        if isinstance(r, dict) and r.get("id"):
            out[r["id"]] = r
    return out


def validate(patch: dict) -> list[dict]:
    """★校验 patch (★铁律在这一层拦: verify_by ≠ owner★)"""
    ups = patch.get("updates") or []
    if not isinstance(ups, list) or not ups:
        raise SystemExit("✗ patch 里没有 updates (或不是列表) ⇒ 拒写")
    seen = set()
    for u in ups:
        if not isinstance(u, dict):
            raise SystemExit("✗ updates 里有一条不是 dict ⇒ 拒写")
        iid = u.get("id")
        if not iid:
            raise SystemExit("✗ 有一条 update 没有 id ⇒ 拒写")
        if iid in seen:
            raise SystemExit(f"✗ 同一条 issue 出现两次 ({iid}) ⇒ 拒写")
        seen.add(iid)
        s = u.get("set") or {}
        if not isinstance(s, dict):
            raise SystemExit(f"✗ {iid}: set 必须是 dict ⇒ 拒写")
        bad = set(s) - ALLOWED_FIELDS
        if bad:
            raise SystemExit(f"✗ {iid}: 字段不在白名单 {sorted(bad)} ⇒ 拒写 (白名单: {sorted(ALLOWED_FIELDS)})")
        if u.get("append_note") is not None and not isinstance(u["append_note"], str):
            raise SystemExit(f"✗ {iid}: append_note 必须是字符串 ⇒ 拒写")
    return ups


def check_verify_separation(rows: dict, ups: list[dict]) -> None:
    """★★铁律: 标成"修好了"的 issue, verify_by 必须是**另一个** agent (不许自己验自己)★★"""
    for u in ups:
        iid = u["id"]
        row = rows.get(iid)
        if row is None:
            raise SystemExit(f"✗ {iid} 不在 issue_log.yaml 里 ⇒ 拒写 (不许造新 issue 走这个入口)")
        new = dict(row)
        new.update(u.get("set") or {})
        st = new.get("status")
        if st in NEEDS_OTHER_VERIFIER:
            vb = new.get("verify_by")
            owner = new.get("owner")
            if not vb:
                raise SystemExit(f"✗ {iid}: status={st} 必须有 verify_by ⇒ 拒写 (自己修的必须别人验)")
            if vb == owner:
                raise SystemExit(
                    f"✗ {iid}: status={st} 的 verify_by={vb} **等于 owner** ⇒ 拒写 "
                    f"(★自己修的必须别人验·换另一个总工或 main★)")


def apply_patch(patch: dict, dry_run: bool = False) -> int:
    agent = patch.get("agent") or "unknown"
    run_id = patch.get("run_id") or "no_run_id"
    ups = validate(patch)

    with open(LOCK, "a+") as lk:
        try:
            fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"✗ 另一个写会话正在改 issue_log.yaml ⇒ 本次不写 (agent={agent}, run_id={run_id})", flush=True)
            return 3

        # ★★在锁内重新读 ⇒ 绝不吃别人的写★★
        doc = load_ilog()
        rows = issue_rows(doc)
        check_verify_separation(rows, ups)

        before_all = {i: yaml.safe_dump(r, allow_unicode=True, sort_keys=True) for i, r in rows.items()}
        before_n = len(rows)

        applied = []
        for u in ups:
            iid = u["id"]
            row = rows[iid]
            for k, v in (u.get("set") or {}).items():
                row[k] = v
            note = u.get("append_note")
            if note:
                old = row.get("note") or ""
                row["note"] = (old + "\n\n" + note).strip() if old else note
            applied.append(iid)

        if dry_run:
            print(f"[dry-run] agent={agent} run_id={run_id} 将会改: {applied}")
            return 0

        # 备份 → 原子写
        bak = f"{ILOG}.bak_{run_id}_{agent}"
        shutil.copy2(ILOG, bak)
        atomic_write_yaml(ILOG, doc)

        # ★回读自证: ① 目标 id 的新值对得上 ② 其余条目逐字未变 ③ 条数不变
        doc2 = load_ilog()
        rows2 = issue_rows(doc2)
        errs = []
        if len(rows2) != before_n:
            errs.append(f"条目数变了: {before_n} → {len(rows2)}")
        for iid, dump in before_all.items():
            if iid in applied:
                continue
            d2 = yaml.safe_dump(rows2.get(iid), allow_unicode=True, sort_keys=True) if iid in rows2 else None
            if d2 != dump:
                errs.append(f"★非目标条目被改了: {iid}")
        for u in ups:
            iid = u["id"]
            row = rows2.get(iid)
            if row is None:
                errs.append(f"{iid}: 写完不见了")
                continue
            for k, v in (u.get("set") or {}).items():
                if row.get(k) != v:
                    errs.append(f"{iid}.{k}: 期望 {v!r} 实际 {row.get(k)!r}")
            if u.get("append_note") and u["append_note"] not in (row.get("note") or ""):
                errs.append(f"{iid}.note: append_note 没落上")
        if errs:
            shutil.copy2(bak, ILOG)
            print("✗ 自证失败 ⇒ 已从备份回滚:", flush=True)
            for e in errs[:10]:
                print(f"   · {e}", flush=True)
            return 2

    print(f"✅ issue_log 更新落地并自证通过 (agent={agent}, run_id={run_id})", flush=True)
    print(f"   · 改了 {len(applied)} 条: {applied}", flush=True)
    print(f"   · 备份: {os.path.basename(bak)}", flush=True)
    print(f"   · 其余 {before_n - len(applied)} 条逐字未变 / 总条数 {before_n} 不变", flush=True)
    return 0


def self_test() -> int:
    """★自测: 在**临时副本**上跑, 不碰真 issue_log.yaml"""
    global ILOG, LOCK
    real_ilog, real_lock = ILOG, LOCK
    tmpd = tempfile.mkdtemp(prefix="issue_edit_selftest_")
    try:
        ILOG = os.path.join(tmpd, "issue_log.yaml")
        LOCK = os.path.join(tmpd, ".lock")
        doc = {
            "_schema": "issue_log v1",
            "issues": [
                {"id": "ISS-001", "owner": "hw-lead", "status": "open", "note": "n0"},
                {"id": "ISS-002", "owner": "sw-lead", "status": "open"},
                {"id": "ISS-003", "owner": "mech-lead", "status": "fixing"},
            ],
        }
        atomic_write_yaml(ILOG, doc)

        # ① 正常改一条
        p1 = {"agent": "hw-lead", "run_id": "t1", "updates": [
            {"id": "ISS-001", "set": {"status": "fixed", "verify_by": "main", "fix_ref": "X.md"},
             "append_note": "本周修好"}]}
        assert apply_patch(p1) == 0, "① 正常改一条失败了"
        d = load_ilog()
        r = issue_rows(d)["ISS-001"]
        assert r["status"] == "fixed" and r["verify_by"] == "main" and "本周修好" in r["note"], "① 内容不对"
        assert issue_rows(d)["ISS-002"]["status"] == "open", "① 别的条目被改了"
        print("✔ ① 正常改一条 + 其余条目未动")

        # ② ★铁律: verify_by == owner ⇒ 必须拒写
        p2 = {"agent": "hw-lead", "run_id": "t2", "updates": [
            {"id": "ISS-003", "set": {"status": "fixed", "verify_by": "mech-lead"}}]}
        try:
            apply_patch(p2)
            raise AssertionError("★★verify_by==owner 没被拒 (自己验自己必须拦住)")
        except SystemExit as e:
            assert "verify_by" in str(e), "② 拒写理由不对: %s" % e
        assert issue_rows(load_ilog())["ISS-003"]["status"] == "fixing", "② 被拒后文件被改了"
        print("✔ ② verify_by==owner ⇒ 拒写且文件未动")

        # ③ status=fixed 但没 verify_by ⇒ 拒写
        p3 = {"agent": "sw-lead", "run_id": "t3", "updates": [
            {"id": "ISS-002", "set": {"status": "fixed"}}]}
        try:
            apply_patch(p3)
            raise AssertionError("★没 verify_by 没被拒")
        except SystemExit:
            pass
        print("✔ ③ status=fixed 无 verify_by ⇒ 拒写")

        # ④ 白名单外字段 ⇒ 拒写
        p4 = {"agent": "sw-lead", "run_id": "t4", "updates": [
            {"id": "ISS-002", "set": {"owner": "main"}}]}
        try:
            apply_patch(p4)
            raise AssertionError("★白名单外字段没被拒")
        except SystemExit:
            pass
        print("✔ ④ 白名单外字段 (owner) ⇒ 拒写")

        # ⑤ 不存在的 id ⇒ 拒写 (不许造新 issue)
        p5 = {"agent": "sw-lead", "run_id": "t5", "updates": [
            {"id": "ISS-999", "set": {"status": "fixed", "verify_by": "main"}}]}
        try:
            apply_patch(p5)
            raise AssertionError("★不存在的 id 没被拒")
        except SystemExit:
            pass
        print("✔ ⑤ 不存在的 id ⇒ 拒写")

        # ⑥ dry-run 不落盘
        before = os.path.getmtime(ILOG)
        p6 = {"agent": "sw-lead", "run_id": "t6", "updates": [
            {"id": "ISS-002", "set": {"status": "fixing", "verify_by": "main"}}]}
        assert apply_patch(p6, dry_run=True) == 0, "⑥ dry-run 失败"
        assert os.path.getmtime(ILOG) == before, "★dry-run 竟然改了文件"
        print("✔ ⑥ dry-run 不落盘")
        print("═══ ALL TESTS PASS ═══")
        return 0
    finally:
        ILOG, LOCK = real_ilog, real_lock
        shutil.rmtree(tmpd, ignore_errors=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--patch")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        sys.exit(self_test())
    if not a.patch:
        print(__doc__)
        sys.exit(1)
    with open(a.patch, encoding="utf-8") as f:
        patch = yaml.safe_load(f)
    sys.exit(apply_patch(patch, dry_run=a.dry_run))
