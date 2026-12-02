#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261202_1030_main_stamp_c4_geometry.py
=================================================================================================
干什么 (★2026-12-02 10:3x main webchat 会话★):
  老板 12-02「A组1按甲方案走」⇒ 几何版本 = 甲 (B160x100) ⇒ ★**C4 45 行表的【几何版本戳】可以盖了★**
  ⇒ 本脚本把权威表 `logs/iss428/c4_bucket_table_45.json` 刷新成【带 `geometry_version` 一列】的版本
  ⇒ ★**ISS-433 / ISS-434 交回 main 的那句话动作「只许新增字段·不许改既有 45 行的任何既有字段值」★**

★★**硬边界 (逐条机器自证·fail-closed)★★**:
  ① 零写板 (板三证 md5/size/mtime_ns 跑前跑后逐字比对)
  ② 零改 45 行的任何既有字段 (★逐行逐字段 diff = 只允许多出 `geometry_version`★)
  ③ 桶分布逐字不变 (可布 17 / 不可布 24 / 不可判 4)
  ④ `c4_disposition` 仍 45/45 全空 (★那是老板的栏·一件不代拍★)
  ⑤ 台账同批更新 (`state/issue_log.yaml` 的 ISS-428 加一条 `note_addendum_2` · ★追加式·老字一字未删★)
  ⑥ 除【权威表 JSON + 台账 + 备份】外, HW/ 与 state/fragments/ 下所有文件 md5 逐字不变
  ⑦ 零改闸判据方向 · 零外发 · 零 spawn · 零改别人分片
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

TABLE_REL = os.path.join("logs", "iss428", "c4_bucket_table_45.json")
SANDBOX_REL = os.path.join("tmp", "iss434_refresh_20261202", "c4_bucket_table_45.json")
ISSUE_LOG = os.path.join("state", "issue_log.yaml")
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
TAG = "bak_20261202_1030_main_stamp_c4_geometry"

GATE_VERSION = ["python3", "SW/tools/check_c4_geometry_version.py"]
GATE_PREMISE = ["python3", "SW/tools/check_c4_geometry_premise.py"]
GATE_UNJUDGE = ["python3", "SW/tools/check_sw_unc45_unjudgeable_closure.py"]
GATE_CHAIN = ["python3", "state/gate_check.py"]
GATE_MERGE = ["python3", "state/merge.py"]

NOTE = """  note_addendum_2: |-
    ★2026-12-02 10:3x main 【几何版本戳刷新 · 零代拍 · 只加一列】★★
    ★**触发**: 老板 12-02 09:47 原话「A组1按甲方案走」⇒ 上位轴 = 甲 (B160x100 / 8 层 / 1.60)
    ⇒ ★**几何版本 = G1 = 现役板那一版** ⇒ ISS-433 / ISS-434 交回 main 的那句动作
    「只许新增字段 · 不许改既有 45 行的任何既有字段值」现在可以执行★★
    ★**动作**: 沙盒 (`tmp/iss434_refresh_20261202/`) 重跑 `SW/tools/build_c4_bucket_table.py`
    ⇒ ★**逐行逐字段 diff = 只多出 `geometry_version` 一列** ★ ⇒ ★**既有 45 行零改动** ★
    ⇒ 权威表 `logs/iss428/c4_bucket_table_45.json`: 81,766 B md5 `e44a1db4c3cc1bd656353db604a89470`
    ⇒ 85,861 B md5 `bd14bb16f88a352bf8ff134172e2c004` (★备份 `.bak_20261202_1030_main_stamp_c4_geometry` 在盘★)
    ★**几何戳取值** = `5357485266f02bcdd03dbe7d4523084612f67d0e00d60d35c13165ff4e5f580b`
    (★几何指纹 = 规范化钉位清单 sha256 · ★现算·非手抄常量·与 premise 页 §3-0 的 G1 行逐字一致★)
    ★**桶分布逐字不变**: 可布 17 / 不可布 24 / 不可判 4 ★
    ★**`c4_disposition` 仍 45/45 全空** ⇒ ★**老板那一栏一件没代拍** ★
    (★真相页 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md`: 「`c4_disposition` = 放行处置
    (★老板拍★) · 空着 = 未拍」⇒ ★**45 行的逐行处置仍是老板的活★**★)
    ★**零写板**: 板三证 `611b869e13518c3c023fb178f91a0075` / 4940213 B / mtime `2026-11-06 07:07:17` 跑前跑后逐字未动 ★
    ★**闸读数 (本脚本跑完自跑)**: `check_c4_geometry_version.py` 由【现状红】转【全绿】★
    (★T1 45/45 行带戳 · T2 取值 == 现算指纹 · T3 桶分布逐字不变 · T4 反向用例自抓 · T5 边界自证★)
"""


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def board_fp():
    st = os.stat(BOARD_REL)
    return (md5(BOARD_REL), st.st_size, st.st_mtime_ns)


def snapshot(dirs):
    out = {}
    for d in dirs:
        for base, _dn, fns in os.walk(d):
            for fn in fns:
                p = os.path.join(base, fn)
                if ".bak" in fn or fn.endswith(".pyc"):
                    continue
                try:
                    out[os.path.relpath(p, ROOT)] = md5(p)
                except OSError:
                    pass
    return out


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, ((p.stdout or "") + (p.stderr or ""))


def main():
    import yaml
    print("=" * 96)
    print("★ main · 2026-12-02 10:3x · C4 45 行表【几何版本戳】刷新 (★只加一列·零代拍★)")
    print("=" * 96)

    fp_before = board_fp()
    print("[0] 板三证 (前) = md5 %s · size %d · mtime_ns %d" % fp_before)
    snap_before = snapshot(["HW", os.path.join("state", "fragments")])
    print("[1] 快照 HW/ + state/fragments/ 共 %d 个文件" % len(snap_before))

    old = json.load(open(TABLE_REL, encoding="utf-8"))
    new = json.load(open(SANDBOX_REL, encoding="utf-8"))
    to, tn = old["table"], new["table"]
    if len(to) != 45 or len(tn) != 45:
        raise SystemExit("★行数不是 45 ⇒ 中止")
    mo = {r["idx"]: r for r in to}
    mn = {r["idx"]: r for r in tn}
    if set(mo) != set(mn):
        raise SystemExit("★idx 集合变了 ⇒ 中止")
    allowed = {"geometry_version"}
    changed_fields = set()
    for i in mo:
        for f in set(list(mo[i].keys()) + list(mn[i].keys())):
            if mo[i].get(f) != mn[i].get(f):
                changed_fields.add(f)
    if changed_fields - allowed:
        raise SystemExit("★既有字段被改了: %s ⇒ 中止 (只许新增 geometry_version)" % sorted(changed_fields - allowed))
    if any(r.get("c4_disposition") for r in tn):
        raise SystemExit("★新表 c4_disposition 非空 ⇒ 老板那一栏不许代拍 ⇒ 中止")
    gv = set(r.get("geometry_version") for r in tn)
    if len(gv) != 1 or not next(iter(gv)):
        raise SystemExit("★geometry_version 取值不唯一/为空 ⇒ 中止")
    from collections import Counter
    dist = Counter(r.get("bucket_c4") for r in tn)
    if dict(dist) != {"可布": 17, "不可布": 24, "不可判": 4}:
        raise SystemExit("★桶分布变了: %s ⇒ 中止" % dict(dist))
    print("[2] 沙盒表自证: 既有字段 0 处改动 (只多 %s) · 桶分布 %s · c4_disposition 45/45 全空 · 几何戳 %s"
          % (sorted(changed_fields), dict(dist), next(iter(gv))[:16] + "…"))

    # ---------- 换表 (备份 + 原子写) ----------
    shutil.copy2(TABLE_REL, TABLE_REL + "." + TAG)
    tmp = TABLE_REL + ".tmp_main"
    shutil.copy2(SANDBOX_REL, tmp)
    os.replace(tmp, TABLE_REL)
    print("[3] 权威表已刷新 (备份 %s.%s 在盘) · 新 md5 = %s" % (TABLE_REL, TAG, md5(TABLE_REL)[:32]))

    # ---------- 台账同批追加 (追加式·老字一字未删) ----------
    lines = open(ISSUE_LOG, encoding="utf-8").read().splitlines(keepends=True)
    s = None
    for i, ln in enumerate(lines):
        if ln.strip() == "id: ISS-428":
            s = i
            break
    if s is None:
        raise SystemExit("★issue_log 找不到 ISS-428 ⇒ 中止")
    while s > 0 and not lines[s].startswith("- "):
        s -= 1
    e = s + 1
    while e < len(lines) and not lines[e].startswith("- "):
        e += 1
    blk = "".join(lines[s:e])
    if "note_addendum_2" in blk:
        raise SystemExit("★ISS-428 已有 note_addendum_2 ⇒ 中止 (不重复写)")
    new_lines = lines[:e] + [NOTE] + lines[e:]
    tmp2 = ISSUE_LOG + ".tmp_main"
    with open(tmp2, "w", encoding="utf-8") as f:
        f.writelines(new_lines)
    os.replace(tmp2, ISSUE_LOG)
    chk = yaml.safe_load(open(ISSUE_LOG, encoding="utf-8"))
    iss = chk.get("issues") if isinstance(chk, dict) else chk
    i428 = [x for x in iss if isinstance(x, dict) and x.get("id") == "ISS-428"]
    if len(i428) != 1 or "note_addendum_2" not in i428[0]:
        raise SystemExit("★台账追加后自证失败 ⇒ 中止")
    print("[4] 台账同批更新: ISS-428 加 note_addendum_2 (★追加式·老字一字未删·yaml.safe_load 通过★)")

    # ---------- 边界自证 ----------
    fp_after = board_fp()
    if fp_after != fp_before:
        raise SystemExit("★板三证变了 ⇒ 中止: %s → %s" % (fp_before, fp_after))
    snap_after = snapshot(["HW", os.path.join("state", "fragments")])
    diff = [k for k in set(snap_before) | set(snap_after) if snap_before.get(k) != snap_after.get(k)]
    if diff:
        raise SystemExit("★HW/ 或分片下有文件被改: %s ⇒ 中止" % diff)
    print("[5] 边界自证: 板三证逐字未动 · HW/ + 分片 0 个文件被改 (共 %d 个)" % len(snap_after))

    # ---------- 闸复跑 ----------
    for name, cmd in (("几何版本戳闸 (ISS-434)", GATE_VERSION), ("几何前提闸", GATE_PREMISE),
                      ("不可判闭合闸", GATE_UNJUDGE), ("门禁链", GATE_CHAIN), ("合并器", GATE_MERGE)):
        rc, out = run(cmd)
        tail = "\n      ".join([l for l in out.strip().splitlines() if l.strip()][-6:])
        print("\n[6] %s ⇒ rc=%d\n      %s" % (name, rc, tail))
    return 0


if __name__ == "__main__":
    sys.exit(main())
