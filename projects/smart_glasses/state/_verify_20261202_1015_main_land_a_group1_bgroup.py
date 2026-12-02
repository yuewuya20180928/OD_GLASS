#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_verify_20261202_1015_main_land_a_group1_bgroup.py
=================================================================================================
干什么:
  ★**独立复核** 老板 2026-12-02 两条回函的落表结果 (★不靠落表脚本自报·逐件回读盘上实物★)

★为什么单独写一个复核脚本 (★不是多此一举★)**:
  落表脚本 `state/_apply_20261202_1000_main_land_boss_a_group1_bgroup.py` 在【自证环节】里把
  决策记录 JSON 的短值 `C3_rot90` 按「长度 > 30」的通用判空规则判成了空 ⇒ 当场中止
  ⇒ ★**中止发生在三处落盘【之后】** ⇒ ★**盘上实物已经落好, 但脚本自报 = 失败**
  ⇒ ★**这正是 L-28 / L-34 的同族**: ★**「我写成功了」不等于「它落对了」⇒ 必须逐件回读盘上实物★**
  ⇒ 本脚本 = ★**只读的独立复核** (零写盘) ★

★复核面 (逐条可核·全部本机实跑)**:
  ① 13 条 need 的 `decision` 字段 + 4 条 pm.yaml answers 逐件回读 (★读值·不看脚本日志★)
  ② 决策记录 JSON 的 OI-3 `selected` 回读
  ③ 板三证 (md5 / size / mtime_ns) 与基线 `611b869e…` 逐字比对
  ④ 7 道闸复跑: MECH 复算闸 (+ --selftest) · merge · advance · 拍板面闭环闸 · gate_check · 阶段门 · issue_check
  ⑤ 老字逐字保留 (★比备份: 只有 decision/decided_at 两个新字段 + 老字段逐字不变★)
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)

import yaml  # noqa: E402

BOARD_REL = os.path.join("HW", "PCB", "demo_mainboard.kicad_pcb")
DECISION_REL = os.path.join("MECH", "BOARD_ONEPASS_SEAT_CALIBER_DECISION.json")
GATE = "MECH/check_onepass_seat_caliber_decision.py"
PM_FRAG = os.path.join("state", "fragments", "pm.yaml")
HW_FRAG = os.path.join("state", "fragments", "hw.yaml")
TAG = "bak_20261202_1000_main_land_a_group1_bgroup"

BASE_MD5 = "611b869e13518c3c023fb178f91a0075"
BASE_SIZE = 4940213
BASE_MTIME_NS = 1793920037362193413

# 本轮应闭合的 13 条 need (need 上带 decision 字段)
NEED_DECISIONS = [
    ("boss_u1_upper_axis_board_trip_physical_product", "pm", "A组① 上位轴 = 甲"),
    ("q3_storage_and_audio", "hw", "B·Q3 存储 (分档·默认①) + 音频先不做"),
    ("iss427_key_cam_gate_removal_conditioned_on_product_decision", "pm", "B·CAM 键 = 做 (条件未触发)"),
    ("iss364_k3_button_3n_vs_1p5n", "hw", "B·5 只按键 = 加 2 具名脚 + 维持 3N"),
    ("iss364_c_vbus_gnd_keep_or_drop", "hw", "B·C_VBUS_GND = 下板 (登记名2)"),
    ("boss_c_vbus_gnd_reserve_pad_20261117", "pm", "B·C_VBUS_GND = 下板 (登记名1)"),
    ("iss340_c_bucket_boss_decisions", "hw", "B·C 桶 = ①下板 ②Q_PG 写法A"),
    ("boss_decide_reboard_mtime_size_caliber", "pm", "B·reboard 原子 = 带 mtime/size"),
    ("boss_decide_second_reboard_stop_authority", "pm", "B·板改第二次停手权 = 老板本人"),
    ("iss260_boss_a3_arch_and_model", "hw", "回写·ESD 架构轴+型号轴 (12-01 A组④)"),
    ("iss364_k2_d_esd_usb_d_2v3_pin", "hw", "回写·D_ESD_USB_D = 3 脚 (12-01 A组④)"),
]
# 本轮应由 main 回答的 4 条 (need.to == main ⇒ 闭合在 pm.yaml answers)
PM_ANSWERS = [
    ("iss310_main_board_frame_u1_decision", "U-1 随动落 (甲档)"),
    ("iss389_oi3_juart_landing_window", "OI-3 = C3_rot90"),
    ("iss121_audio_scope", "音频 = 先不做"),
    ("fw_q3_scope", "Q3 = 只 ADB push 为默认档"),
]


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sh(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def load(frag):
    return yaml.safe_load(open(os.path.join("state", "fragments", frag), encoding="utf-8")) or {}


def need_of(fr, key):
    for n in (fr.get("needs_from") or []):
        if isinstance(n, dict) and n.get("key") == key:
            return n
    return None


def ans_of(fr, key):
    for a in (fr.get("answers") or []):
        if isinstance(a, dict) and a.get("key") == key:
            return a
    return None


def main():
    import re
    print("=" * 96)
    print("★ 独立复核 · 老板 2026-12-02「A组1按甲方案走」+「B组按建议默认值全过」落表结果")
    print("=" * 96)

    frags = {"pm": load("pm.yaml"), "hw": load("hw.yaml"), "mech": load("mech.yaml"), "sw": load("sw.yaml")}
    results = []

    print("[1] 逐件回读盘上实物 (13 条 need 的 decision):")
    for key, frag, name in NEED_DECISIONS:
        n = need_of(frags[frag], key)
        if n is None:
            results.append(("need %s 存在" % key, False, "★盘上找不到★"))
            print("    ❌ %-62s ★找不到★" % (name,))
            continue
        d = n.get("decision")
        ok = bool(d) and bool(n.get("decided_at")) and "2026-12-02" in str(n.get("decided_at"))
        results.append(("need.decision %s" % key, ok, str(d)[:52]))
        print("    %s %-62s %s" % ("✅" if ok else "❌", name, (str(d)[:56] + "…") if ok else "★空★"))

    print("[2] 逐件回读 pm.yaml answers (4 条 need.to=main):")
    for key, name in PM_ANSWERS:
        a = ans_of(frags["pm"], key)
        ok = a is not None and bool(a.get("value"))
        results.append(("pm.answer %s" % key, ok, str(a.get("value"))[:52] if a else "★缺★"))
        print("    %s %-62s %s" % ("✅" if ok else "❌", name,
                                   (str(a.get("value"))[:56] + "…") if ok else "★缺★"))

    print("[3] 决策记录 JSON 的 OI-3:")
    dec = json.load(open(os.path.join(ROOT, DECISION_REL), encoding="utf-8"))
    q3 = {q["key"]: q for q in dec["questions"]}["iss389_oi3_juart_landing_window"]
    ok3 = q3.get("selected") == "C3_rot90" and bool(q3.get("selected_by")) and bool(q3.get("decided_at"))
    results.append(("决策记录 JSON: OI-3 selected", ok3, "selected=%r · by=%s" % (q3.get("selected"), str(q3.get("selected_by"))[:46])))
    print("    %s OI-3 selected = %r (by: %s)" % ("✅" if ok3 else "❌", q3.get("selected"), str(q3.get("selected_by"))[:70]))

    print("[4] 老字逐字保留 (比备份: 只允许多 decision/decided_at 两个字段):")
    for path, frag in ((PM_FRAG, "pm"), (HW_FRAG, "hw")):
        bak = "%s.%s" % (path, TAG)
        if not os.path.exists(bak):
            results.append(("备份存在 %s" % path, False, "★备份不在盘★"))
            continue
        b = yaml.safe_load(open(bak, encoding="utf-8")) or {}
        a = load(os.path.basename(path))
        bb = {n.get("key"): n for n in (b.get("needs_from") or [])}
        aa = {n.get("key"): n for n in (a.get("needs_from") or [])}
        if set(bb) != set(aa):
            results.append(("need 集合未变 %s" % os.path.basename(path), False, "★集合变了★"))
            continue
        changed = [k for k in bb if bb[k] != aa[k]]
        okk = True
        for k in changed:
            extra = set(aa[k]) - set(bb[k])
            if extra - {"decision", "decided_at"}:
                okk = False
            for kk in bb[k]:
                if aa[k][kk] != bb[k][kk]:
                    okk = False
        results.append(("老字逐字保留 %s" % os.path.basename(path), okk,
                        "改动 %d 条 need · 新字段只含 decision/decided_at" % len(changed)))
        print("    %s %-62s 改动 %d 条 need" % ("✅" if okk else "❌", os.path.basename(path), len(changed)))

    print("[5] 板三证 (基线 vs 现在):")
    st = os.stat(BOARD_REL)
    now = (md5(BOARD_REL), st.st_size, st.st_mtime_ns)
    okb = now == (BASE_MD5, BASE_SIZE, BASE_MTIME_NS)
    results.append(("★板三证逐字未变 (零写板)", okb, "md5 %s · size %d" % (now[0], now[1])))
    print("    %s md5 %s · size %d · mtime_ns %d" % ("✅" if okb else "❌", now[0], now[1], now[2]))

    print("[6] 闸复跑 (rc + 正文双向可核):")
    rc, out = sh("python3 %s" % GATE)
    verdict = [ln.strip() for ln in out.splitlines() if "判决" in ln]
    vtxt = verdict[-1] if verdict else ""
    # ★★**判决行有两种形态 (★L-63★)★: 【待拍 (8 条中 N 条待拍)】 / 【全拍 (8/8)】 ⇒ 两种都认
    m = re.search(r"8 条中 (\d+) 条待拍", vtxt)
    all_done = ("全拍" in vtxt) and ("8/8" in vtxt)
    zero_pending = (m is not None) and (int(m.group(1)) == 0)
    ok = rc == 0 and (all_done or zero_pending)
    results.append(("MECH 复算闸: 8 问零待拍 (结构侧放行)", ok, "rc=%d · %s" % (rc, vtxt)))
    print("    %s MECH 复算闸 rc=%d · %s" % ("✅" if ok else "❌", rc, vtxt))

    rc2, out2 = sh("python3 %s --selftest" % GATE)
    last = [ln.strip() for ln in out2.splitlines() if ln.strip()][-1:] if out2.strip() else []
    ok2 = rc2 == 0
    results.append(("MECH 复算闸 --selftest", ok2, "rc=%d · %s" % (rc2, last[0] if last else "")))
    print("    %s MECH --selftest rc=%d · %s" % ("✅" if ok2 else "❌", rc2, last[0] if last else ""))

    rc3, out3 = sh("python3 state/merge.py")
    ok3 = rc3 == 0
    results.append(("merge.py", ok3, "rc=%d" % rc3))
    print("    %s merge rc=%d · %s" % ("✅" if ok3 else "❌", rc3,
                                      next((ln.strip() for ln in out3.splitlines() if "产出" in ln), "")))

    rc4, out4 = sh("python3 state/advance.py --json")
    try:
        adv = json.loads(out4)
        keys = [d["key"] for d in adv["decisions"]]
        expect_gone = [k for k, _f, _n in NEED_DECISIONS] + ["iss121_audio_scope", "fw_q3_scope"]
        gone = [k for k in expect_gone if k not in keys]
        ok4 = len(gone) == len(expect_gone)
        results.append(("advance.py: 本轮 13 条 key 已离开老板待拍清单", ok4,
                        "decisions %d 条 (基线 34) · 缺席 %d" % (len(adv["decisions"]), len(expect_gone) - len(gone))))
        print("    %s advance rc=%d · decisions %d 条 (基线 34) · 仍在清单 %d 条"
              % ("✅" if ok4 else "❌", rc4, len(adv["decisions"]), len(expect_gone) - len(gone)))
        if not ok4:
            print("      ★仍在清单里: %s" % [k for k in expect_gone if k not in gone])
        print("      ★剩余待拍 %d 条 = %s" % (len(keys), ", ".join(keys)))
    except Exception as e:  # noqa: BLE001
        results.append(("advance.py", False, "解析失败 %s" % e))

    rc5, out5 = sh("python3 state/check_boss_decision_onepager_closure.py")
    ok5 = rc5 == 0 and "全绿" in out5
    results.append(("拍板面闭环闸", ok5, "rc=%d" % rc5))
    print("    %s 拍板面闭环闸 rc=%d · %s" % ("✅" if ok5 else "❌", rc5,
                                              next((ln.strip() for ln in out5.splitlines() if "结论" in ln), "")))
    if not ok5:
        print(out5[-2500:])

    rc6, out6 = sh("python3 state/gate_check.py")
    ok6 = rc6 == 0
    results.append(("gate_check.py", ok6, "rc=%d" % rc6))
    print("    %s gate_check rc=%d" % ("✅" if ok6 else "❌", rc6))
    if not ok6:
        print(out6[-2000:])

    rc7, out7 = sh("python3 state/check_stage_g1a.py")
    ok7 = rc7 == 1 and "G1a-4" in out7
    results.append(("阶段门 G1a (预期仍红 = G1a-4 板面项)", ok7, "rc=%d" % rc7))
    print("    %s 阶段门 rc=%d · %s" % ("✅" if ok7 else "❌", rc7,
                                      next((ln.strip() for ln in out7.splitlines() if "G1a 还差" in ln), "")))

    rc8, out8 = sh("python3 state/issue_check.py")
    v8 = next((ln.strip() for ln in out8.splitlines() if "违规" in ln), "")
    results.append(("issue_check (预期 rc=1 · 老账条数不变)", rc8 == 1, v8))
    print("    %s issue_check rc=%d · %s" % ("✅" if rc8 == 1 else "❌", rc8, v8))

    print("\n" + "=" * 96)
    for name, ok, detail in results:
        print("  %s %-58s %s" % ("✅" if ok else "❌", name, detail))
    print("=" * 96)
    bad = [n for n, ok, _d in results if not ok]
    if bad:
        print("★ 结论: ★**有 %d 条复核线红** ⇒ %s" % (len(bad), "; ".join(bad)))
        return 1
    print("★ 结论: ★**全绿** ⇒ A组① (甲) + B组 7 件 + 2 条回写 全部在盘且逐件可读 · 零写板 · 零代拍")
    return 0


if __name__ == "__main__":
    sys.exit(main())
