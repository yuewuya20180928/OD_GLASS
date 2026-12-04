#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_0943_main_j2_verdict_ledger.py
=====================================================================
main 2026-12-04 · J-2 判决落盘后的记账:
  ① dispatch_log 追加「J-2 判决 (不达标) + ISS-448 签收 + ISS-449 依赖两件老板裁决」一条
  ② issue_log: ISS-448 status=fixing -> verified (★verify_by/verify_date/verify_result 三件齐·★)
  ③ issue_log: ISS-448 / ISS-449 各追加一条注记 (★追加式·★不改别人写的正文★)
-----------------------------------------------------------------------
纪律: 追加式 / 原子写 / 幂等 / yaml.safe_load 回读自证 / 其余 440 条逐条不变
"""
from __future__ import annotations
import os, shutil, tempfile, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))
DLOG = os.path.join(PROJ, "state", "dispatch_log.yaml")
ILOG = os.path.join(PROJ, "state", "issue_log.yaml")
BAK = ".bak_20261204_0950_main_j2_verdict"
TASK = "main_j2_verdict_20261204_0950"

D_ENTRY = {
    "agent": "main",
    "at": "2026-12-04 09:4x",
    "brief": (
        "★★[板那趟主线 · ★J-2 判决 = 「不达标」·★沙盒臂 REJECT 不晋级★] ★"
        "★**判决行**: J1 (21 行全通) = **不达标** (候选 8/21) · J2 (fresh DRC=0) = **达标** (0 条) · "
        "J3 (清单外零铜不退化) = **不达标** (unc 29→32 · 孤岛变多 5 网 · parity False) · J4 (真板三证) = **达标** ⇒ ★总判决 不达标★ ★ "
        "★**决定性 A/B (同链同工艺·★不是跟官方板比★)**: 基线臂 (ISS-447·只做布局修正·**无** D1/D5) = T1 **10/21** · DRC 16 · unc 29 ; "
        "本臂 (基线 + 老板 08:50 拍的 D1/D5 板面那半) = T1 **8/21** · DRC 0 · unc 32 ⇒ ★**连基线臂也只通 10/21 ⇒ 「必须布通 21 行」在当前布局+布线配方下不成立 ⇒ 那一栏归老板裁 (只许减)★ ★ "
        "★**三层归因**: A 两臂都通 8 个 (LIGHT_5V/I2C_A_SDA/SPI_SCLK_BOOT/ID_DETECT_0/FSIN_OUT/BAT_DET/JTAG_TDI/USB_CC2) · "
        "B 基线通本臂不通 2 个 (LIGHT_3V3 / I2C_B_SDA ⇒ 被 D1/D5 的板面改动连累) · C 两臂都不通 10 个 (PWR_GOOD/ID_DETECT_1/SPI_MOSI_BOOT/SPI_MISO_BOOT/I2C_A_SCL/CAM_RESET_N/I2C_B_SCL/KEY_CAM/UART_RX/DSI_D0_D3_N_SRC) ⇒ "
        "★**C 里 5 个 segs=0 (板上零铜·优先网被挤掉) + 5 个有铜没连上 (逃逸口被占) ⇒ 攻的是布线器策略+布局通道·不是板面内容**★ ★ "
        "★**T10 退铜 3 条 (EN_VIO/SUPV_CT/VBUS_DET) ⇒ DRC 0 是拿 clrfix 缩线宽 0.250→0.225 + 剔铜买来的 ⇒ 不许拿 DRC 0 当板子变好**★ ★ "
        "★**要老板裁两件**: ① 「必须布通」栏裁到哪 (建议: 裁到 8 行保底 + 并行攻布线器/布局·攻成一条回填一条) ② C4 遗留清单扩容 vs 改 T6 判据口径 (★T6 实测清单外 18 个网名·★与「遗留只许变少」冲突·★我不自己动★) ★ "
        "★**真板三证未动** (611b869e…/4,940,213 B/2026-11-06 07:07:17·28 天) ⇒ **G1 仍开·不许投板**★"
    ),
    "brief_file": "tmp/iss448/ISS448_J2_HANDOFF.md",
    "issue": "ISS-448",
    "job": "main webchat 会话 (★非 cron 队列·main 的板那趟主线·★)",
    "redispatch_zombie": False,
    "status_note": (
        "★★**口径**: ★**判决本身 = 不达标** ★ ⇒ 沙盒臂 REJECT · 不晋级 · ★**但本单 (沙盒臂 + J-2 判决) 的交付物已交付并验真 ⇒ status=verified** ★ ★"
        "★**闸**: `HW/check_sandbox_preflight_route_feasibility.py` 两臂裸跑均 `⇒ 裸跑 rc = 1` (★闸自报·红的是现状不是闸坏·★) + `--selftest` rc=0 末行逐字 `ALL TESTS PASS` (★含 v44/v46/v47 坏臂板 3/3 判红·★) + "
        "`state/arm_fresh_readings.sh` 权威读数 rc=0 / 判定 REJECT / 闸 rc=1 ★ ★"
        "★**证据全在项目盘**: tmp/iss448/ISS448_J2_HANDOFF.md (13,813 B) · gate_candidate.txt · gate_baseline.txt · fresh_compare_candidate_vs_base.txt · "
        "final_clrfix_iss448_cond.kicad_pcb (3,402,948 B) · base_iss447/base.kicad_pcb · chain/ 四件 · logs/iss448/01_arm_route.log ★ ★"
        "★**ISS-449 继续开** (★板那一趟本体·★同批一次做完·★) ⇒ 但它多了两件老板裁决的前置 + 一项「布线器/布局攻关」⇒ ★**时间表要重排** ★"
    ),
    "task_name": TASK,
    "child_session_key": "★无 (★main 自己落表·★)",
    "run_id": "★无 (★main 自己落表·★)",
}

V448 = (
    "2026-12-04 09:4x main 独立复核 (★verify_by=main ≠ owner=hw-lead·★): ★**判决 = 「不达标」** ★ "
    "★**J1 (21 行全通) = 不达标**: 候选臂通 8/21 · 同链基线臂通 10/21 ⇒ ★**「必须布通 21 行」在当前布局+布线配方下不成立** ⇒ ★**该栏归老板裁 (只许减)·main 不降标准不代拍** ★ "
    "★**J2 (fresh DRC=0) = 达标**: 0 条 (基线 16 条) · 但 ★**T10 退铜 3 条 (EN_VIO/SUPV_CT/VBUS_DET) ⇒ DRC 0 是拿 clrfix 缩线宽 0.250→0.225 + 剔铜买来的** ★ "
    "★**J3 (清单外零铜不退化) = 不达标**: unc 29→32 · 逐网孤岛变多 5 个 (DSI_D0_D1_P/I2C_B_SCL/I2C_B_SDA/LIGHT_3V3/RAIL_DEMO_5V) · parity False · 差分Δ 1→2 · 名单差集救回 3 / 新断 4 (净 +1) ★ "
    "★**J4 (真板三证) = 达标**: 板 611b869e13518c3c023fb178f91a0075 / 4,940,213 B / 2026-11-06 07:07:17.362193413 + 三张真源表 + 真件生成器 e6e7e0b3… 逐字节未动 ⇒ ★**G1 仍开·不许投板** ★ "
    "★**闸读数**: 两臂裸跑均 `⇒ 裸跑 rc = 1` (★闸自报·红的是现状·★) · `--selftest` rc=0 末行 `ALL TESTS PASS` · fresh 读数 rc=0 / 判定 REJECT / 闸 rc=1 ★ "
    "★**判决页**: tmp/iss448/ISS448_J2_HANDOFF.md (13,813 B·含 21 行逐条 + 三层归因 + 基线逐项对比 + 板面差异核对表 + 敏感度表 + 两件待裁) ★"
)

N448 = (
    "★★**追加式注记 (★main 2026-12-04 09:4x·★判决已出·★)★★** "
    "★**J-2 判决 = 「不达标」** (★J1 不达标 8/21 · J2 达标 DRC 0 · J3 不达标 unc 29→32+孤岛变多 5 · J4 达标·★) ⇒ ★**沙盒臂 REJECT·不晋级** ★ "
    "★**决定性 A/B**: 同链基线臂 (ISS-447·无 D1/D5) T1 10/21 · 本臂 8/21 ⇒ ★**「必须布通 21 行」不成立 (★与 D1/D5 无关·基线臂也只通 10·★)** ⇒ ★**该栏归老板裁 (只许减)·main 不代拍·不降标准** ★ "
    "★**10:20 一次性 cron `e89fb32e` 已改口径 = 【只复核·不许覆盖 main 的判决页】·判决页已由 main 09:4x 落盘 tmp/iss448/ISS448_J2_HANDOFF.md** ★ "
    "★**本单判决范围 = {D1 板面那半, D5 板面那半, 布局修正 21 钉位, 现有网表内容} ⇒ 不等于最终板 (★D2/D6/D7/B07/B08 的板面那半在 ISS-449 那一趟做·★)** ★ "
    "★**待老板裁两件 (见判决页 §5)**: ① 「必须布通」栏裁到哪 ② C4 遗留清单扩容 vs 改 T6 判据口径 (★T6 实测清单外 18 个网名·与「遗留只许变少」冲突·★)★"
)

N449 = (
    "★★**追加式注记 (★main 2026-12-04 09:4x·★)★★** "
    "★**J-2 判决 (不达标) 直接改了本单的范围**: ① ★**本单从「画板」变成「画板 + 攻布线器/布局」** ★ (★实测: 优先网 5 个 segs=0 = 被挤掉 · 5 个有铜没连上 = 逃逸口被占 · 差分 N 侧腿 6 对死腿两臂同存·★) ⇒ "
    "★**⇒ 时间表要重排: 3 小时布线 × N 轮 (每轮只改布线器策略/布局钉位·板面内容一次成型)** ★ "
    "★**② 本单多两件老板前置裁决 (★不在板上·但在闸上·★)**: ★**(a) 「必须布通」栏裁到哪** (★现状可达 8 行·基线臂 10 行·★) · ★**(b) C4 遗留清单扩容 vs 改 T6 判据口径** (★T6 实测清单外 18 个网名·与「遗留只许变少」互相矛盾·★) ⇒ ★**这两件不裁·本单做完 G1 也过不了** ★ "
    "★**③ 本单里 D1/D5 的板面那半已实测有代价**: 基线臂 → 本臂净掉 2 行 (LIGHT_3V3 / I2C_B_SDA) + 3 条退铜 + 5 网碎片 ⇒ ★**布局是全局的·一次改动要连带评估其它 20 行** ★ "
    "★**④ 沙盒判决范围外的东西本单必须做进去**: B07/B08 (ESD 3 脚 + 挪到 J_USB_C ≤3.0mm) · D2 (LIGHT_5V 开关) · D6 (12 只换封装) · D7 (Q1/Q2 8 脚) · D3 丝印 · 其余 35 条 item · P2 其余 ★ "
    "★**⑤ 真板三证跑前跑后必须逐字节不变** (611b869e… / 4,940,213 B / 2026-11-06 07:07:17.362193413) ⇒ ★**G1 仍开·不许投板** ★"
)

def atomic_write_yaml(path, data):
    text = yaml.safe_dump(data, allow_unicode=True, sort_keys=True, width=100)
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".j2verdict_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp): os.unlink(tmp)
        raise

def main() -> int:
    # ---- dispatch_log ----
    dl = yaml.safe_load(open(DLOG, encoding="utf-8"))
    if not isinstance(dl, list): print("FATAL: dispatch_log 结构异常"); return 2
    b0 = len(dl)
    if not any(isinstance(e, dict) and e.get("task_name") == TASK for e in dl):
        shutil.copy2(DLOG, DLOG + BAK)
        dl.append(dict(D_ENTRY)); atomic_write_yaml(DLOG, dl)
    dl2 = yaml.safe_load(open(DLOG, encoding="utf-8"))
    print("OK: dispatch_log %d -> %d 条" % (b0, len(dl2)))

    # ---- issue_log ----
    il = yaml.safe_load(open(ILOG, encoding="utf-8"))
    rows = il if isinstance(il, list) else il.get("issues", il.get("rows", []))
    if not isinstance(rows, list): print("FATAL: issue_log 结构异常"); return 2
    b1 = len(rows)
    before = {r.get("id"): yaml.safe_dump(r, allow_unicode=True, sort_keys=True) for r in rows if isinstance(r, dict)}
    touched = 0
    for r in rows:
        if not isinstance(r, dict): continue
        if r.get("id") == "ISS-448":
            r["status"] = "verified"
            r["verify_by"] = "main"
            r["verify_date"] = "2026-12-04 09:4x"
            r["verify_result"] = V448
            r["note_addendum_2026-12-04_0940_main_j2_verdict"] = N448
            touched += 1
        elif r.get("id") == "ISS-449":
            r["note_addendum_2026-12-04_0940_main_j2_verdict"] = N449
            touched += 1
    if touched != 2: print("FATAL: 目标条目数异常 =", touched); return 2
    shutil.copy2(ILOG, ILOG + BAK)
    atomic_write_yaml(ILOG, il if isinstance(il, list) else il)
    # 回读 + 其余条目不变守卫
    il2 = yaml.safe_load(open(ILOG, encoding="utf-8"))
    rows2 = il2 if isinstance(il2, list) else il2.get("issues", il2.get("rows", []))
    after = {r.get("id"): yaml.safe_dump(r, allow_unicode=True, sort_keys=True) for r in rows2 if isinstance(r, dict)}
    changed = []
    for k, v in before.items():
        if k in ("ISS-448", "ISS-449"): continue
        if after.get(k) != v: changed.append(k)
    print("OK: issue_log %d -> %d 条 · 其余条目变动 = %d %s" % (b1, len(rows2), len(changed), changed[:5]))
    for k in ("ISS-448", "ISS-449"):
        e = next(r for r in rows2 if r.get("id") == k)
        print("   %s status=%s verify_by=%s verify_date=%s" % (k, e.get("status"), e.get("verify_by"), e.get("verify_date")))
    return 0

if __name__ == "__main__":
    sys.exit(main())
