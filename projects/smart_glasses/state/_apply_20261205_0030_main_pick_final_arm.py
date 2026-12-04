#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ ISS-449 终局臂【择优脚本】· 决定哪条臂落真板 (main · 2026-12-05 00:2x) ★

## 用途
板只改一次 ⇒ 真板只能落【一条】臂的板 ⇒ 本脚本用**同一口径**读两条臂, 给出胜者建议。

## 判据 (★顺序固定·全部现读·不手抄★)
① **T1 必须布通** 行数 (★用【当前 C4 基准】那一栏·两条臂同栏 ⇒ 可比★)
② **T5 DRC 违规数** (★0 优先★)
③ **T6 未连网网名数** (★少优先★)
④ **T11 差分死腿数** (★少优先★)
⑤ **T3 差分单边零铜对数** (★少优先★)
⑥ 仍平 ⇒ 取【先出板】的 (★省机时·同分则先出板的更保险★)

## 用法
  python3 state/_apply_20261205_0030_main_pick_final_arm.py \
      --arm-a <TAG_A> --arm-b <TAG_B> [--dry]
"""
import argparse, json, os, re, subprocess, sys, datetime

PROJ = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
os.chdir(PROJ)
GATE = "HW/check_sandbox_preflight_route_feasibility.py"


def sha(p):
    import hashlib
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def arm_paths(tag):
    d = "tmp/iss449/%s" % tag
    board = os.path.join(d, "final_clrfix_%s.kicad_pcb" % tag)
    drc = board + ".drc.json"
    log = "logs/iss449/%s/01_arm_route.log" % tag
    return board, drc, log


def run_gate(tag):
    board, drc, log = arm_paths(tag)
    out = os.path.join("tmp", "iss449", tag, "gate_%s.txt" % tag)
    if not os.path.exists(board):
        return {"tag": tag, "error": "没有 clrfix 终板 (%s)" % board}
    cmd = ["python3", GATE, "--board", board, "--drc", drc, "--route-log", log]
    r = subprocess.run(cmd, capture_output=True, text=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(r.stdout + "\n" + r.stderr)
    res = {"tag": tag, "gate_file": out, "rc": r.returncode}
    # 从闸输出里抽数
    txt = r.stdout
    def g(pat, cast=int, default=None):
        m = re.search(pat, txt)
        return cast(m.group(1)) if m else default
    res["T1"] = g(r"⇒\s*通\s*(\d+)\s*/\s*21")
    res["T2"] = g(r"⇒\s*通\s*(\d+)\s*/\s*12")
    res["T3_one"] = g(r"单边零铜\s*(\d+)\s*对")
    res["T4_zero"] = g(r"零铜网\s*(\d+)\s*个")
    res["T5_drc"] = g(r"违规\s*(\d+)\s*条")
    res["T6_unc"] = g(r"未连网\s*(\d+)\s*个网名")
    res["T6_out"] = g(r"清单外\s*(\d+)\s*个")
    res["T10"] = g(r"退铜\s*(\d+)\s*条")
    res["T11"] = g(r"死腿\s*(\d+)\s*条")
    res["mtime"] = os.path.getmtime(board)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm-a", required=True)
    ap.add_argument("--arm-b", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    BOARD = "HW/PCB/demo_mainboard.kicad_pcb"
    fp0 = sha(BOARD)

    A = run_gate(a.arm_a)
    B = run_gate(a.arm_b)

    print("=== 择优对比 (★同一口径·同一 C4 基准栏★) ===")
    hdr = ["臂", "T1 必须布通", "T2 先试布", "T5 DRC", "T6 未连网", "T6 清单外", "T11 死腿", "T3 单边零铜", "T4 零铜网", "T10 退铜"]
    print(" | ".join(hdr))
    for r in (A, B):
        print(" | ".join([r.get("tag", "?")] + [str(r.get(k)) for k in
              ("T1", "T2", "T5_drc", "T6_unc", "T6_out", "T11", "T3_one", "T4_zero", "T10")]))
        if r.get("error"):
            print("   ⚠️ %s" % r["error"])

    def key(r):
        if r.get("error") or r.get("T1") is None:
            return (1, 0, 0, 0, 0, 0)
        return (0,
                -(r["T1"] or 0),
                (r["T5_drc"] if r["T5_drc"] is not None else 99),
                (r["T6_unc"] if r["T6_unc"] is not None else 999),
                (r["T11"] if r["T11"] is not None else 999),
                (r["T3_one"] if r["T3_one"] is not None else 999))

    ka, kb = key(A), key(B)
    if ka == kb and not A.get("error") and not B.get("error"):
        winner = A["tag"] if A["mtime"] <= B["mtime"] else B["tag"]
        reason = "★全部判据打平 ⇒ 取【先出板】的 (省机时·同分先出板更保险)"
    else:
        winner = A["tag"] if ka < kb else B["tag"]
        reason = "按 ①T1 → ②DRC → ③未连网 → ④死腿 → ⑤单边零铜 顺序"
    print("\n⇒ ★胜者建议: %s  (%s)" % (winner, reason))

    if a.dry:
        print("(--dry ⇒ 不落盘)")
        return 0

    assert sha(BOARD) == fp0, "ABORT: 真板被改了"
    out = "state/ISS449_FINAL_ARM_PICK_2026-12-05.json"
    json.dump({"picked_at": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
               "arm_a": A, "arm_b": B, "winner": winner, "reason": reason,
               "criteria_order": ["T1 必须布通(多)", "T5 DRC(0 优先)", "T6 未连网(少)",
                                  "T11 死腿(少)", "T3 单边零铜(少)", "先出板"],
               "board_md5_unchanged": fp0},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("落盘: %s" % out)
    print("真板 md5 未变: %s" % fp0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
