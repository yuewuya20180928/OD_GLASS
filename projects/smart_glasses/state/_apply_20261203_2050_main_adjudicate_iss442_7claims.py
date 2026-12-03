#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 裁定 · ISS-442 移交的 7 条结构侧 pending 板侧动作 (★A 闸·跨域差集闸★)

★★**依据**★★: ★**ISS-442 交卷页/台账 note_addendum 明写「7 条 pending + 18/25 件清单增删 = 交 main 裁」★
   ⇒ ★**本单 = main 依【已拍事实】(甲方案 12-02 / C4 不归零 12-02 / CAM 键做 12-02 / Q3 12-02) 做技术裁定** ★
   ⇒ ★**一件不代老板拍** ★★

★★**本脚本的 3 个硬边界**★★:
  ① 零写板 (板三证 md5/size/mtime_ns 跑前跑后逐字比对)
  ② 只改两个文件: `MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json` (7 条的 status + reason)
     + `MECH/check_onepass_boardside_mech_delta.py` (★只改 --selftest 的 R1 基准断言★)
  ③ 写盘前 CAS (md5 对拍) + 内存里先校验 + 原子写 (tmp + os.replace) + 写后回读自证 + 失败即回滚
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
TS = time.strftime("%Y-%m-%d %H:%M")
STAMP = time.strftime("%Y%m%d_%H%M%S") + "_%d" % os.getpid()

REG = ROOT / "MECH/BOARD_ONEPASS_MECH_BOARDSIDE_CLAIM_REGISTRY.json"
GATE = ROOT / "MECH/check_onepass_boardside_mech_delta.py"
PREFLIGHT = ROOT / "HW/PCB/BOARD_ONEPASS_PREFLIGHT.md"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

# ══════════ main 的 7 条裁定 (★status + 理由·理由里必须给判据载体 file:line★) ══════════
ADJ = {
    "B35_LIGHT_5V_SOURCE": ("claimed",
        "★补一颗真 5V 源器件 (封装数 +1) + D_ESD_LIGHT 选型 ⇒ ★**结构侧几何量要动**: ① 新器件占位要进结构侧落位表 "
        "(★`MECH/BOARD_PORT_OPENING_S6_FRAME_CALIBER.md:234` 就是 D_ESD_LIGHT 那一行★) ② ★D_ESD_LIGHT 不在 S10 90 件集合 "
        "⇒ 结构侧从未算过它 ③ 铜箔外框变 ⇒ led_space 障碍集变 ⇒ S10 LED 规格页三个机器块过期 "
        "(★判据载体 `MECH/BOARD_ONEPASS_S10_FP_SWAP_IMPACT.md` 机器块 set90.refs★) ⇒ ★**结构侧已有判据载体覆盖这条动作 ⇒ 认领** "
        "(★main 依 ISS-442 移交裁定·2026-12-03★) ⇒ 遗留: 结构侧重算落位表 + led_space ⇒ ★**随「板那一趟」同批**·不许单独擦★"),
    "B36_LED_G_ESCAPE": ("claimed",
        "★LED_G 逃逸三选一 ⇒ 改 J_SOM_P4 层分配/过孔 + R_LED_G/D_LED_G/R_LED_B/D_LED_B 落位 + LED_G_D 段长重算 "
        "⇒ ★**结构侧几何量要动**: LED 落位规格 (led_space) 的数变 + `MECH/ONETRIP_D_LED_G_PLACEMENT_CALIBER.md:98` 的 93.492727mm "
        "与 R_LED_G (5.90,62.60) / D_LED_G (95.55,56.80) 坐标过期 (★复算式在该页 :72★) ⇒ ★**结构侧已有判据载体覆盖这条动作 ⇒ 认领** "
        "(★main 依 ISS-442 移交裁定·2026-12-03★) ⇒ ★**逃逸三选一本身归 hw-lead 板侧策略 (随「板那一趟」定)·结构侧只跟结果**★"),
    "B37_TP_CSI_RELOC": ("claimed",
        "★4 只 TP_CSI_* 挪出 SOM_AREA (框外净空 ≥ CRIT 0.60) ⇒ ★**结构侧两份已签收页的判据要重判**: C2 页 §6.1 "
        "「真源框下沿 vs 焊盘带 1.25mm 重叠」 (★`MECH/BOARD_ONEPASS_OPTIONC_C2_INNER_LAYER_COST.md:249★) + C3 页第一断点 "
        "(★`MECH/BOARD_ONEPASS_OPTIONC_C3_SOM_SHIFT_STRUCT_COST.md:25★) + led_space 块数 1992→1981 ⇒ S10 LED 规格页过期 "
        "⇒ ★**判据载体已在盘 (沙盒实测 logs/iss442/iss442_sbx_b37_c2_gate.log / _c3_gate.log) ⇒ 认领** "
        "(★main 依 ISS-442 移交裁定·2026-12-03★) ⇒ 遗留: C2/C3 页重判 + led_space 重算 ⇒ ★**随「板那一趟」同批**★"),
    "B38_SOM_PIN1_SILK": ("exempt",
        "★4 个 SoM 座加 pin-1 极性丝印 (F.SilkS) ⇒ ★**纯丝印层动作: 不动任何结构件几何量** (★开口/座体/保留区/板重全不变★) "
        "⇒ 结构侧零判据过期 ⇒ ★**唯一挂账**: 认领句 C-SEAT-5 / C-SEAT-6 补 pin-1 极性 = ★**已签收页正文 ⇒ 归 main 地界** "
        "(★`MECH/BOARD_ONEPASS_MECH_CLAIMS.md:193` / `:209`★) + 「丝印到位后的人工核验步骤」= 出厂工序·结构件无载体 "
        "⇒ ★**豁免 (结构侧不动任何几何量)** (★main 依 ISS-442 移交裁定·2026-12-03★)★"),
    "B39_LOADSW_UQFN4_LAND": ("claimed",
        "★U_EN_SW / U_PWR_SW land 4.10×5.10 → 0.85×0.75 (UQFN-4 RAA) ⇒ 铜箔外框缩 ⇒ ★**led_space 障碍集变 (沙盒实测 1992→1946)** "
        "⇒ S10 LED 规格页过期 ⇒ 结构侧要重算 ⇒ ★**判据载体**: `MECH/BOARD_ONEPASS_S10_FP_SWAP_IMPACT.md` 机器块 set90.refs "
        "(★两只 ref 都不在集合里 ⇒ 结构侧从未算过它们★) + `MECH/BOARD_ONEPASS_FTS_VS_GENERIC_COURTYARD_DELTA.md` (★ISS-393 前提页★) "
        "⇒ ★**认领** (★main 依 ISS-442 移交裁定·2026-12-03★) ⇒ 遗留: led_space 重算 ⇒ ★**随「板那一趟」同批**★"),
    "B40_FP_5REF_SWAP": ("claimed",
        "★5 个 ref 换真封装 (Q1/Q2 → VSON-8 3.3×3.3 · U_BATPROT → WSON-6 1.5×1.5 (DSE) · U_LDO_S28 → X2SON/DQN 1.0×1.0 · "
        "U_SUPV → SOT-23-6) ⇒ 铜箔外框变 ⇒ ★**led_space 障碍集变 (沙盒实测 1992→1946)** ⇒ S10 LED 规格页过期; 且 ★**ISS-393 判过的"
        "「通用库件 courtyard 当厂件」前提对这 5 个位号再次变化** ⇒ 结构侧要重判 ⇒ ★**判据载体**: "
        "`MECH/BOARD_ONEPASS_FTS_VS_GENERIC_COURTYARD_DELTA.md:1` + `MECH/BOARD_ONEPASS_S10_FP_SWAP_IMPACT.md` 机器块 set90.refs "
        "⇒ ★**认领** (★main 依 ISS-442 移交裁定·2026-12-03★) ⇒ 遗留: led_space 重算 + courtyard 前提重判 ⇒ ★**随「板那一趟」同批**★"),
    "B41_FP_TPS7A20_FAMILY": ("claimed",
        "★同族 6 只 TPS7A20 LDO (U_LDO_IO18/U_LDO_L18/U_LDO_S12/U_LDO_IO33/U_LDO_S18B/U_LDO_L33) 换 X2SON/DQN 1.0×1.0 "
        "⇒ 铜箔外框 4.34×4.90 → 1.00×1.00 ⇒ ★**led_space 障碍集变 (沙盒实测 1992→1946)** ⇒ S10 LED 规格页过期; 且 "
        "★**结构侧 `MECH/cross_review_check.py:555` 已按 `U_LDO*` 前缀读这 7 只** ⇒ 几何一改结构侧读到什么必须重判 "
        "⇒ ★**判据载体**: `MECH/cross_review_check.py:555` + `MECH/BOARD_ONEPASS_S10_FP_SWAP_IMPACT.md` 机器块 set90.refs "
        "⇒ ★**认领** (★main 依 ISS-442 移交裁定·2026-12-03★) ⇒ 遗留: led_space 重算 + cross_review 口径重判 ⇒ ★**随「板那一趟」同批**★"),
}

# ══════════ 闸的 R1 基准断言 (★只改这一段·其余判据一字不动★) ══════════
OLD_R1 = """    # ---- R1 · 基准: 现状判红, 且红的是那几条 pending ----
    fresh()
    red, n, c, e, p = judge(preflight_text, registry, gen_ids)
    if not red:
        print("  ❌ R1 失败: 基准应当有 pending 红项 (现状结构侧未认领)"); return 1
    if n != len(base_board):
        print("  ❌ R1 失败: 板侧条数读到了 %d, 期望 %d" % (n, len(base_board))); return 1
    print("  ✅ R1: 基准判红 (%d 条 pending) 且板侧条数 = %d ✔" % (len(red), n)); ok += 1
"""
NEW_R1 = """    # ---- R1 · 基准: ★★闸的读数必须与登记册现状三方一致 (★2026-12-03 20:5x main·真值同步·不是放宽判据★)★★
    # ★**为什么改 (★写清楚·免得以后当放宽判据★)★**: 闸自己的文档写着「★结构侧把 pending 条裁成 claimed/exempt
    #   ⇒ 本闸自己转绿★」⇒ ★**「转绿」才是本闸的正常终态** ⇒ ⇒ 硬断言「基准必须红」= 断言「必须永远没裁完」
    #   = ★**过期断言** ⇒ ⇒ 改成 ★**三方一致断言** (★红项集合 = 登记册 pending 集合 · 桶数 claimed/exempt/pending 相等
    #   · 板侧条数 = 清单页条数★) ⇒ ★**判据 T1~T6 一个字没动** ★
    fresh()
    red, n, c, e, p = judge(preflight_text, registry, gen_ids)
    reg_cnt = {"claimed": 0, "exempt": 0, "pending": 0}
    for _v in (registry.get("entries") or {}).values():
        if isinstance(_v, dict) and _v.get("status") in reg_cnt:
            reg_cnt[_v["status"]] += 1
    pend_now = sorted(k for k, v in (registry.get("entries") or {}).items()
                       if isinstance(v, dict) and v.get("status") == "pending")
    if sorted(red) != pend_now:
        print("  ❌ R1 失败: 闸点名的红项 %s ≠ 登记册 pending %s" % (sorted(red), pend_now)); return 1
    if (c, e, p) != (reg_cnt["claimed"], reg_cnt["exempt"], reg_cnt["pending"]):
        print("  ❌ R1 失败: 闸的桶数 claimed/exempt/pending = %s ≠ 登记册 %s"
              % ((c, e, p), (reg_cnt["claimed"], reg_cnt["exempt"], reg_cnt["pending"]))); return 1
    if n != len(base_board):
        print("  ❌ R1 失败: 板侧条数读到了 %d, 期望 %d" % (n, len(base_board))); return 1
    print("  ✅ R1: 闸读数与登记册现状一致 (判红 %d 条 = 登记册 pending %d 条 · 桶数 claimed/exempt/pending = %d/%d/%d) 且板侧条数 = %d ✔"
          % (len(red), len(pend_now), c, e, p, n)); ok += 1
"""


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=900):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


# ── 板三证 (跑前基线) ──
st = os.stat(BOARD)
board_pre = (md5(BOARD), st.st_size, st.st_mtime_ns)
assert board_pre == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手: %s" % (board_pre,)
tables_pre = {t: md5(t) for t in TABLES}
assert tables_pre == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"

reg_text = REG.read_text(encoding="utf-8")
gate_text = GATE.read_text(encoding="utf-8")
reg_md5_pre = md5(REG)
gate_md5_pre = md5(GATE)

reg = json.loads(reg_text)
entries = reg["entries"]

# ── 板侧真源 + bound_sha1 核对 ──
pt = PREFLIGHT.read_text(encoding="utf-8")
items = json.loads(re.search(r"```json\s*(\{.*?\})\s*```", pt, re.S).group(1))["items"]
board = {it["id"]: it for it in items if isinstance(it, dict) and it.get("id")}

bad = []
for bid, (st_new, reason) in ADJ.items():
    e = entries.get(bid)
    if not isinstance(e, dict):
        bad.append("%s 登记里没有" % bid)
        continue
    if e.get("status") != "pending":
        bad.append("%s 现状 status=%r (期望 pending·幂等/已被裁过)" % (bid, e.get("status")))
    want = hashlib.sha1(("%s|%s|%s" % (bid, board[bid].get("source_iss") or "",
                                        board[bid].get("title") or "")).encode("utf-8")).hexdigest()
    if e.get("bound_sha1") != want:
        bad.append("%s bound_sha1 已过期 (登记 %s ≠ 板侧现算 %s) ⇒ 板侧这条改了 ⇒ 先复审"
                   % (bid, e.get("bound_sha1"), want))
    if not (e.get("evidence") or []):
        bad.append("%s 没有证据指针" % bid)
print("★裁定前置核对: %d 条 · 违例 %d 处" % (len(ADJ), len(bad)))
for b in bad:
    print("   ✗ %s" % b)
if bad:
    print("❌ 前置核对未过 ⇒ 一个字都不写")
    sys.exit(1)

# ── 内存里构造 (★先构造+校验, 过了才写盘★) ──
new_entries = json.loads(json.dumps(entries))
for bid, (st_new, reason) in ADJ.items():
    e = new_entries[bid]
    keep = (e.get("source_iss"), e.get("evidence"), e.get("bound_sha1"))
    e["status"] = st_new
    e["reason"] = reason
    if (e.get("source_iss"), e.get("evidence"), e.get("bound_sha1")) != keep:
        print("❌ %s 的 source_iss/evidence/bound_sha1 被动了 ⇒ 中止" % bid)
        sys.exit(1)
# 其余 35 条必须逐字不变
for bid, e in entries.items():
    if bid in ADJ:
        continue
    if json.dumps(e, ensure_ascii=False, sort_keys=True) != json.dumps(new_entries[bid], ensure_ascii=False, sort_keys=True):
        print("❌ %s (非裁定条目) 被动了 ⇒ 中止" % bid)
        sys.exit(1)
reg_new = json.loads(json.dumps(reg))
reg_new["entries"] = new_entries
reg_new["updated"] = "2026-12-03"
reg_new["adjudicated_by"] = "main (★依 ISS-442 移交的 7 条 pending 裁定·不代老板拍板★)"
reg_new["adjudicated_at"] = TS
reg_out = json.dumps(reg_new, ensure_ascii=False, indent=1) + "\n"
json.loads(reg_out)  # ★内存里先能解析★

if gate_text.count(OLD_R1) != 1:
    print("❌ 闸的 R1 段匹配到 %d 处 (要求恰好 1) ⇒ 中止 (★不许盲改★)" % gate_text.count(OLD_R1))
    sys.exit(1)
gate_out = gate_text.replace(OLD_R1, NEW_R1)

# ── CAS: 写盘前再对一次 md5 (★防并发写者★) ──
if md5(REG) != reg_md5_pre or md5(GATE) != gate_md5_pre:
    print("❌ CAS 失败: 读之后文件被别处改过 ⇒ 拒绝写")
    sys.exit(1)

reg_bak = ROOT / ("state/%s.bak_%s_main_adjudicate_7claims" % (REG.name, STAMP))
gate_bak = ROOT / ("state/%s.bak_%s_main_adjudicate_7claims" % (GATE.name, STAMP))
shutil.copy2(REG, reg_bak)
shutil.copy2(GATE, gate_bak)


def atomic_write(path, text):
    tmp = path.with_name("." + path.name + ".tmp_%s" % STAMP)
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


try:
    atomic_write(REG, reg_out)
    atomic_write(GATE, gate_out)
    # 写后回读自证
    r2 = json.loads(REG.read_text(encoding="utf-8"))
    assert r2["entries"] == new_entries, "写后登记册回读对不上"
    assert GATE.read_text(encoding="utf-8") == gate_out, "写后闸回读对不上"
    print("★原子写盘完成 + 回读自证 OK")
except Exception as e:
    shutil.copy2(reg_bak, REG)
    shutil.copy2(gate_bak, GATE)
    print("❌ 写盘/回读失败 (%s) ⇒ 已回滚" % e)
    sys.exit(1)

# ── 验收: 闸裸跑 + 闸 selftest + 板三证 + 全局门禁 ──
rc1, out1 = run("python3 MECH/check_onepass_boardside_mech_delta.py")
rc2, out2 = run("python3 MECH/check_onepass_boardside_mech_delta.py --selftest")
rc3, out3 = run("python3 state/merge.py")
rc4, out4 = run("python3 state/gate_check.py")
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
(outdir / "adjudicate_7claims_gate_bare.out").write_text(out1, encoding="utf-8")
(outdir / "adjudicate_7claims_gate_selftest.out").write_text(out2, encoding="utf-8")
st = os.stat(BOARD)
board_post = (md5(BOARD), st.st_size, st.st_mtime_ns)
tables_post = {t: md5(t) for t in TABLES}
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", out4)

checks = [
    ("闸裸跑 rc=0 (★pending 全裁完 ⇒ 闸自己转绿★)", rc1 == 0),
    ("闸 --selftest rc=0 且末行 ALL TESTS PASS", rc2 == 0 and out2.strip().splitlines()[-1].strip() == "ALL TESTS PASS"),
    ("闸 selftest 用例数没减少 (★9/9 或更多★)", "9/9" in out2 or "10/10" in out2),
    ("板三证逐字未动", board_post == BOARD_BASE),
    ("三张真源表 md5 未变", tables_post == TABLE_BASE),
    ("state/merge.py rc=0", rc3 == 0),
    ("state/gate_check.py rc=0 且 Q1 18/18", rc4 == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
print("\n★闸裸跑末 6 行:")
for l in out1.strip().splitlines()[-6:]:
    print("   " + l)
print("★闸 selftest 末 3 行:")
for l in out2.strip().splitlines()[-3:]:
    print("   " + l)

if not ok_all:
    shutil.copy2(reg_bak, REG)
    shutil.copy2(gate_bak, GATE)
    print("\n❌ 验收未全绿 ⇒ 已回滚 (登记册 + 闸 都恢复)")
    sys.exit(1)

print("\n★落盘完成: 7 条裁定 (claimed 6 / exempt 1) + 闸 R1 基准断言真值同步")
print("★备份: %s / %s" % (reg_bak.name, gate_bak.name))
