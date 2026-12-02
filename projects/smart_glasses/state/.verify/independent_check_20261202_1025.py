#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
independent_check_20261202_1025.py —— ★★独立复核 (★不信任何脚本自报·逐条回读盘上实物★)★★
  用法: python3 state/.verify/independent_check_20261202_1025.py
  ★只读·零写盘(除本文件自身)·零写板★
"""
from __future__ import annotations
import hashlib, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

print("=" * 100)
print("★[1] 板三证 + 三张真源表 (★零写板判据★)")
BOARD = "HW/PCB/demo_mainboard.kicad_pcb"
st = os.stat(BOARD)
print("   板 md5   = %s" % md5(BOARD))
print("   板 size  = %d" % st.st_size)
print("   板 mtime = %s" % st.st_mtime)
BASE = {"HW/netlist_v1.csv": None, "HW/footprint_table_v1.csv": None, "HW/BOM_v1.csv": None}
for p in BASE:
    if os.path.exists(p):
        print("   %-28s md5=%s mtime=%s" % (p, md5(p), os.stat(p).st_mtime))
    else:
        cand = [x for x in os.listdir("HW") if x.lower().startswith(os.path.basename(p).split("_")[0].lower())]
        print("   %-28s ★不在盘★ (候选: %s)" % (p, cand))

import yaml
FRAGS = {}
for fn in ("pm.yaml", "hw.yaml", "sw.yaml", "mech.yaml"):
    p = os.path.join("state", "fragments", fn)
    FRAGS[fn] = yaml.safe_load(open(p, encoding="utf-8")) or {}

print()
print("=" * 100)
print("★[2] 本轮应落的关键 (need key) ⇒ 逐条回读盘上实物")
EXPECT = [
    # (need key, 期望落在哪, 期望内容要点)
    ("boss_u1_upper_axis_board_trip_physical_product", "pm.yaml needs_from", "上位轴 = 甲 / B160x100"),
    ("iss310_main_board_frame_u1_decision", "pm.yaml answers", "U-1 随之落 ① B160x100"),
    ("iss389_oi3_juart_landing_window", "pm.yaml answers", "OI-3 = C3_rot90"),
    ("q3_storage_and_audio", "hw.yaml needs_from", "Q3 分档 / 默认档 ① / 音频先不做"),
    ("iss121_audio_scope", "hw.yaml needs_from", "音频先不做"),
    ("fw_q3_scope", "sw.yaml needs_from", "★Q3 的 SW 侧同题登记★"),
    ("iss427_key_cam_gate_removal_conditioned_on_product_decision", "pm.yaml needs_from", "CAM 键 = 做"),
    ("iss364_k3_button_3n_vs_1p5n", "hw.yaml needs_from", "按键 ①加具名脚 + 力度 3N"),
    ("iss364_c_vbus_gnd_keep_or_drop", "hw.yaml needs_from", "C_VBUS_GND = 下板"),
    ("boss_c_vbus_gnd_reserve_pad_20261117", "pm.yaml needs_from", "C_VBUS_GND = 下板"),
    ("iss340_c_bucket_boss_decisions", "hw.yaml needs_from", "①下板 ②Q_PG 写法 A"),
    ("boss_decide_reboard_mtime_size_caliber", "pm.yaml needs_from", "mtime/size 进 reboard 原子"),
    ("boss_decide_second_reboard_stop_authority", "pm.yaml needs_from", "老板本人当场停手"),
    ("boss_state_value_acceptance_drift_20261117", "pm.yaml needs_from", "DNP 口径 = 认 40 (11-25 已闭)"),
    ("iss260_boss_a3_arch_and_model", "hw.yaml needs_from", "ESD 架构/型号 (12-01 A组④ 已拍)"),
    ("iss364_k2_d_esd_usb_d_2v3_pin", "hw.yaml needs_from", "D_ESD_USB_D = 3 脚 (12-01 A组④ 已拍)"),
]
rows = []
for key, where, expect in EXPECT:
    frag, sec = where.split(" ")
    found = None
    for s in ("needs_from", "answers"):
        for n in (FRAGS[frag].get(s) or []):
            if isinstance(n, dict) and n.get("key") == key:
                found = (s, n)
    if not found:
        rows.append(("❌ 未找到", key, where, expect, ""))
        continue
    s, n = found
    dec = n.get("decision")
    val = n.get("value")
    body = dec if dec else (val if val else "")
    mark = "✅" if body else "⚠ 无正文"
    rows.append((mark, key, f"{frag}[{s}]", expect, (body or "")[:260]))

for mark, key, where, expect, body in rows:
    print(f"\n{mark} {key}\n     位置: {where}  期望: {expect}")
    if body:
        print("     正文: " + body.replace("\n", " ⏎ ")[:400])

print()
print("=" * 100)
print("★[3] 决策记录 JSON (OI 八问)")
j = json.load(open("MECH/BOARD_ONEPASS_SEAT_CALIBER_DECISION.json"))
for q in j["questions"]:
    print("   %-5s selected=%-32r by=%s" % (q["oid"], q.get("selected"), str(q.get("selected_by"))[:52]))

print()
print("=" * 100)
print("★[4] advance.py 待拍板面 (★真读数★)")
p = subprocess.run(["python3", "state/advance.py", "--json"], capture_output=True, text=True, cwd=ROOT)
try:
    d = json.loads(p.stdout)
    dec = d.get("decisions") or []
    print("   decisions = %d 条 · approvals %d · internal %d · waiting %d" %
          (len(dec), len(d.get("approvals") or []), len(d.get("internal") or []), len(d.get("waiting") or [])))
    for x in dec:
        print("     · %-52s [%s] %s" % (x.get("key"), x.get("_from"), str(x.get("item"))[:60]))
except Exception as e:
    print("   ★解析失败: %s ⇒ 打印原文前 2000" % e)
    print(p.stdout[:2000])
