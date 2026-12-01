#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261201_0950_main_land_boss_a_group3_4_records.py
=================================================================================================
干什么:
  老板 2026-12-01 的三条拍板 ⇒ 【决策落地 · 台账/页面侧】
    ① A组③  SC = C4        (方案 C: 不归零 · 分级放行 + 遗留清单显式登记投板)
    ② A组④  W-2 = 补 + W-1c = C1 (TPD2EUSB30DRTR)   ⇒ 网表侧已由 state/land_v_values.py 落 (V-2=1/arch=2/model=...)
    ③ A组④  SD-1 = 关机语义签收 C+A + LS-1 = 负载开关 TPS22991RAA 追认

★**本脚本只落【记录/台账/页面】三处, 零写板, 零改闸判据, 零外发**★:
  ① `state/fragments/pm.yaml` 的 3 条 need.to == boss ⇒ 加 `decision` / `decided_at` 字段
     (★merge.py 的闭合判据: 「需求上带 `decision` 字段 = 老板已拍板 (原话) → 直接判 answered」★)
  ② `state/issue_log.yaml` 的 ISS-097: `fixed` → `verified` (★老板已签收 ⇒ 这不是「台账订正归绿」★)
  ③ `HW/POWER_SHUTDOWN_V3.md` 追加一个签收块 (★追加式·老字一字未删★)

★★**fail-closed**: 任一步校验不过 ⇒ 立刻中止 (不吞错) ★★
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

PM_FRAG = os.path.join("state", "fragments", "pm.yaml")
ISSUE_LOG = os.path.join("state", "issue_log.yaml")
PWR_PAGE = os.path.join("HW", "POWER_SHUTDOWN_V3.md")
BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
TAG = "bak_20261201_0950_main_land_a_group3_4_records"

BOSS_34 = "老板 2026-12-01 09:19 逐字「A组3选择C4」"
BOSS_4 = "老板 2026-12-01 09:19 逐字「A组4按建议的默认值设置」"
STAMP = "2026-12-01T09:19+08:00"

DECISIONS = {
    "boss_optionC_board_shape_layer_decision_20261129": (
        "★**%s** ⇒ ★**SC = C4** ★ (★方案 C 第四档: ★**不归零 · 按「可布 / 不可布 / 不可判」分级放行 + 遗留清单显式登记投板**★)★ "
        "⇒ ★**代价已一并认**: 带未布线投板 ⇒ 必须在 Gerber 评审页显式登记, 不许默默带过 (★`HW/PCB/LAYOUT_FIX_SPEC.md` §方案 C·C4 行★)★ "
        "⇒ ★**45 行 `c4_disposition` 仍留空 = 几何版本未定 (甲/乙 未拍 ⇒ 现在填=整表作废)⇒ 待 A组① 拍完再落**★ ⇒ 项目总工代录"
        % BOSS_34),
    "boss_esd_model_axis_pending_20261117": (
        "★**%s** ⇒ ★**W-2 = 补** (★USB D− 侧补 ESD ⇒ 架构轴 arch=2 = 3脚双通道: pin1=D+ / pin2=D− / pin3=GND★) "
        "★ + ★**W-1c = C1 = `TPD2EUSB30DRTR`** (★D+ 那颗 ESD 的真 OPN·候选 C2 `TPD2E2U06DCKR` / C3 `ESD752DCKR` / C4 `CM1218-02S7`★)★ "
        "⇒ ★**网表侧已落 (V-2=1 / --v2-arch 2 / --v2-model TPD2EUSB30DRTR / evidence [官网] · 单号 ISS-307 · 凭据「2026-12-01 A3 = 1/arch=2/model=TPD2EUSB30DRTR」)★** "
        "⇒ ★**板侧 B-3 (换封装) / B-4 (挪到 J_USB_C 旁 ≤3.0mm) / B-5 (D− 补 ESD) 仍在「板只改一次」那一趟 ⇒ 板一个字节都没碰**★ ⇒ 项目总工代录"
        % BOSS_4),
    "boss_shutdown_semantics_and_loadswitch_20261117": (
        "★**%s** ⇒ ★**SD-1 = 关机语义签收 C + A** ★ (★demo 档 = 口径 C: 不装电池 · 深睡即终点; 整机档 = 口径 A: 真断电★) "
        "★ + ★**LS-1 = 负载开关 `TPS22991RAA` 追认** ★ (★= 「负载开关选型已决」; 无 RCB 那条仍是事实, 只是不再【待追认】★)★ "
        "⇒ ★**签收块已追加进 `HW/POWER_SHUTDOWN_V3.md` (追加式)★** ⇒ ★**ISS-097 由 `fixed` → `verified` (verify_by=boss · 2026-12-01)★** "
        "⇒ ★**网表/BOM 的 value 串已从「⇒ 选型口径待 A5 追认」改成「⇒ 选型口径已追认 (2026-12-01 老板 LS-1: 负载开关选型已决)」(随 V-2 落表同批重生成)★** ⇒ 项目总工代录"
        % BOSS_4),
}

SIGNOFF = """

---

## ★★签收块 · ★★2026-12-01 老板 · SD-1 (关机语义) + LS-1 (负载开关选型)★★ (★追加式 · ★上面每一行老字一字未删★)★★

★**★签收人**: 老板 (boss) · ★**签收时刻**: ★**2026-12-01 09:19** ★ · ★**项目总工 (main) 代录** ★
★**★老板逐字回函**: ★**「A组3选择C4」** + ★**「A组4按建议的默认值设置」** ★

| 码 | 签收内容 | 落点 |
|---|---|---|
| ★**SD-1** ★ | ★**关机语义签收 C + A** ★ —— ★**demo 档 = 口径 C**: 不装电池 · 深睡即终点; ★**整机档 = 口径 A**: 真断电 (硬件断电) | 决策页 §A-补8④ 旧表「A4」行 ⇒ ★**已改名 `SD-1`** (★老码 A4 在落表器里 = V-5 `Q_PG` 写法 ⇒ 回老码会白回★) |
| ★**LS-1** ★ | ★**负载开关 `U_PWR_SW` / `U_EN_SW` 选型追认** ★ —— `TPS22991RAA` (TI UQFN-4 RAA · ≥2A · R_on 25mΩ@5V) ★**选型已决** ★ (★「无 RCB」仍是事实, 不再【待追认】★) | 同上旧表「A5」行 ⇒ ★**已改名 `LS-1`** (★老码 A5 在落表器里 = V-6 LED 亮度档★) |

★**★本签收的机器化凭据 (★逐条可核·不是散文★)**★:
1. ★**决策记录**: `state/fragments/pm.yaml` 的 need `boss_shutdown_semantics_and_loadswitch_20261117` 上带 `decision` + `decided_at` (★merge.py 的闭合判据: 需求带 `decision` ⇒ 判 answered★)
2. ★**ESD 两轴**: `HW/SCHEMATIC_LANDING_V1_LANDED.md` §16 (★落表单号 **ISS-307** · 凭据「2026-12-01 A3 = 1/arch=2/model=TPD2EUSB30DRTR」★) + `HW/netlist_v1.csv` 的 `D_ESD_USB_D` 三行 (D+ / D− / GND)
3. ★**网表/BOM 的追认串**: `HW/netlist_v1.csv` L50 / `HW/BOM_v1.csv` L216 的 value = `TPS22991RAA (… 无 RCB ⇒ 选型口径已追认 (2026-12-01 老板 LS-1: 负载开关选型已决))`
4. ★**ISS-097**: `state/issue_log.yaml` ⇒ `status: verified` · `verify_by: boss` · `verify_date: 2026-12-01` ⇒ ★**G1a-8 的两条 (关机语义 + 负载开关已决) 齐了★**
5. ★**未随本签收改变的**: ★**板一个字节都没动** (md5 `611b869e13518c3c023fb178f91a0075`) ★ · ★**关机拓扑本身不变** (真断电 / 负载开关) ★ · ★**「关机(断电) <0.05W」仍成立** (0.21 mW) ★
"""


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def board_fp():
    st = os.stat(BOARD_REL)
    return (md5(BOARD_REL), st.st_size, st.st_mtime_ns)


def sh(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def insert_decision(text, key, decision, decided_at):
    lines = text.splitlines(keepends=True)
    target = "- key: %s\n" % key
    idx = None
    for i, ln in enumerate(lines):
        if ln == target:
            idx = i
            break
    if idx is None:
        raise SystemExit("★分片里找不到 need `- key: %s` ⇒ 中止" % key)
    j = idx + 1
    while j < len(lines) and not lines[j].startswith("- key: "):
        j += 1
    if any(ln.startswith("  decision:") for ln in lines[idx:j]):
        raise SystemExit("★%s 已有 decision ⇒ 不重复写 ⇒ 中止" % key)
    ins = "  decision: %s\n  decided_at: %s\n" % (
        json.dumps(decision, ensure_ascii=False), json.dumps(decided_at, ensure_ascii=False))
    return "".join(lines[:j]) + ins + "".join(lines[j:])


def main():
    import yaml
    print("=" * 92)
    print("★ main 代录 · 老板 2026-12-01 09:19「A组3=C4」+「A组4 按建议」⇒ 台账/页面侧落地")
    print("=" * 92)

    fp_before = board_fp()
    print("[0] 板三证 (前) = md5 %s · size %d" % (fp_before[0], fp_before[1]))

    for p in (PM_FRAG, ISSUE_LOG, PWR_PAGE):
        shutil.copy2(p, "%s.%s" % (p, TAG))
    print("[1] 备份 3 件 (pm.yaml / issue_log.yaml / POWER_SHUTDOWN_V3.md)")

    # ---------- ① pm.yaml: 3 条 need 加 decision ----------
    txt = open(PM_FRAG, encoding="utf-8").read()
    before = yaml.safe_load(txt)
    for key, dec in DECISIONS.items():
        txt = insert_decision(txt, key, dec, STAMP)
    tmp = PM_FRAG + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(txt)
    os.replace(tmp, PM_FRAG)
    after = yaml.safe_load(open(PM_FRAG, encoding="utf-8"))
    mb = {n.get("key"): n for n in (before.get("needs_from") or [])}
    ma = {n.get("key"): n for n in (after.get("needs_from") or [])}
    if set(mb) != set(ma):
        raise SystemExit("★pm.yaml 的 need 集合变了 ⇒ 中止")
    diff = [k for k in mb if mb[k] != ma[k]]
    if set(diff) != set(DECISIONS):
        raise SystemExit("★pm.yaml 改动的 need %s ≠ 预期 ⇒ 中止" % sorted(diff))
    for k in diff:
        if set(ma[k]) - set(mb[k]) != {"decision", "decided_at"}:
            raise SystemExit("★%s 多了不该有的字段 ⇒ 中止" % k)
    print("[2] pm.yaml: 3 条 need.to=boss 的 need 各加 decision / decided_at (SC / W-2+W-1c / SD-1+LS-1)")

    # ---------- ② issue_log.yaml: ISS-097 fixed → verified ----------
    lines = open(ISSUE_LOG, encoding="utf-8").read().splitlines(keepends=True)
    s = None
    for i, ln in enumerate(lines):
        if ln.strip() == "id: ISS-097":
            s = i
            break
    if s is None:
        raise SystemExit("★issue_log.yaml 找不到 ISS-097 ⇒ 中止")
    while s > 0 and not lines[s].startswith("- "):
        s -= 1
    e = s + 1
    while e < len(lines) and not lines[e].startswith("- "):
        e += 1
    blk = lines[s:e]
    out = []
    changed = []
    for ln in blk:
        t = ln.rstrip("\n")
        if t.strip() == "status: fixed":
            out.append("  status: verified\n")
            changed.append("status")
        elif t.strip() == "verify_date: null":
            out.append("  verify_date: '2026-12-01'\n")
            changed.append("verify_date")
        elif t.strip() == "verify_result: null":
            vr = ("  verify_result: '★2026-12-01 09:19 老板逐字「A组4按建议的默认值设置」⇒ SD-1 (关机语义签收 C+A) + LS-1 "
                  "(负载开关 TPS22991RAA 追认) ⇒ 签收块已追加进 HW/POWER_SHUTDOWN_V3.md (追加式) ⇒ 项目总工代录 (verify_by=boss)·"
                  "证据: pm.yaml need boss_shutdown_semantics_and_loadswitch_20261117 的 decision 字段'\n")
            out.append(vr)
            changed.append("verify_result")
        else:
            out.append(ln)
    if set(changed) != {"status", "verify_date", "verify_result"}:
        raise SystemExit("★ISS-097 块里没找齐要改的 3 个字段 (改了 %s) ⇒ 中止" % changed)
    new_lines = lines[:s] + out + lines[e:]
    tmp = ISSUE_LOG + ".tmp_main"
    with open(tmp, "w", encoding="utf-8") as f:
        f.writelines(new_lines)
    os.replace(tmp, ISSUE_LOG)
    chk = yaml.safe_load(open(ISSUE_LOG, encoding="utf-8"))
    iss = chk.get("issues") if isinstance(chk, dict) else chk
    rec = [x for x in iss or [] if x.get("id") == "ISS-097"]
    if not rec or rec[0].get("status") != "verified":
        raise SystemExit("★ISS-097 落盘后回读不到 verified ⇒ 中止")
    print("[3] issue_log.yaml: ISS-097 fixed → verified (verify_by=boss · verify_date=2026-12-01)")

    # ---------- ③ POWER_SHUTDOWN_V3.md 追加签收块 ----------
    old_page = open(PWR_PAGE, encoding="utf-8").read()
    if "## ★★签收块 · ★★2026-12-01 老板" in old_page:
        print("    (签收块已在盘 ⇒ 不重复追加)")
    else:
        with open(PWR_PAGE, "w", encoding="utf-8") as f:
            f.write(old_page.rstrip("\n") + "\n" + SIGNOFF)
    new_page = open(PWR_PAGE, encoding="utf-8").read()
    if "SD-1" not in new_page or "LS-1" not in new_page:
        raise SystemExit("★签收块没落进去 ⇒ 中止")
    if not new_page.startswith(old_page.rstrip("\n")):
        raise SystemExit("★签收块不是追加式 (老字被改了) ⇒ 中止")
    print("[4] POWER_SHUTDOWN_V3.md: 签收块已追加 (追加式·老字一字未删·校验过)")

    # ---------- 4. 验收线 ----------
    results = []
    fp_after = board_fp()
    results.append(("★板三证逐字未变 (零写板)", fp_after == fp_before,
                    "md5 %s · size %d" % (fp_after[0], fp_after[1])))

    rc, out = sh("python3 state/merge.py")
    results.append(("merge.py (rc=0 + 无冲突)", rc == 0, "rc=%d" % rc))
    if rc != 0:
        print(out[-1500:])

    rc, out = sh("python3 state/advance.py --json")
    try:
        adv = json.loads(out)
        keys = [d["key"] for d in adv["decisions"]]
        gone = [k for k in DECISIONS if k not in keys]
        results.append(("advance.py: 3 条 boss key 已离开老板清单", len(gone) == 3,
                        "decisions %d 条 · 已闭合 %s" % (len(adv["decisions"]), gone)))
    except Exception as e:  # noqa: BLE001
        results.append(("advance.py: 3 条 boss key 已离开老板清单", False, "解析失败 %s" % e))

    rc, out = sh("python3 state/check_stage_g1a.py")
    g1a8 = [ln for ln in out.splitlines() if "G1a-8" in ln or "G1a-4" in ln]
    ok8 = "❌ G1a-8" not in out
    results.append(("G1a-8 (关机语义 + 负载开关已决) 绿", ok8, " | ".join(g1a8)[:160]))

    rc, out = sh("python3 state/check_boss_decision_onepager_closure.py")
    ok = rc == 0 and "★ 全绿" in out
    results.append(("拍板面闭环闸 (三口径同源)", ok, "rc=%d" % rc))
    if not ok:
        print(out[-2500:])

    rc, out = sh("python3 state/gate_check.py")
    results.append(("gate_check.py (Q1 18/18 + 钉板闸链)", rc == 0, "rc=%d" % rc))

    print("\n" + "=" * 92)
    for n, ok, d in results:
        print("  %s %-58s %s" % ("✅" if ok else "❌", n, d))
    print("=" * 92)
    bad = [n for n, ok, _d in results if not ok]
    if bad:
        print("★ 结论: ★**有 %d 条验收线红** ⇒ %s" % (len(bad), "; ".join(bad)))
        return 1
    print("★ 结论: ★**全绿** ⇒ A组③/④ 的台账与页面已落地 · 零写板")
    return 0


if __name__ == "__main__":
    sys.exit(main())
