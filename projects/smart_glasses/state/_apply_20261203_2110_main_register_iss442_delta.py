#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落板 · ISS-442 补登进增量注册表 (★B 闸·板侧项全集增量差集闸★)

★★**为什么要落这一刀 (★本机实读·零抄报告★)★★:
  ★`HW/check_onepass_boardside_universe_delta.py` 的 T1 (★来源面自洽★) 现在红:
  「★增量差集★ 台账窗口内签收单 **ISS-442** 带出了板侧动作 (命中 ID_DETECT / LED_G / LIGHT_5V / TP_CSI / UQFN-4)
    但【没被注册表登记】⇒ 漏项 ⇒ 判红」
  ⇒ ★**闸的原话**: 「★『板侧项全集』漏了 0 条新板侧动作 ⇒ **板那一趟照 §2+§0.2③ 做会漏做 ⇒ 板 md5 变第二次**★」
  ⇒ ★**这是「板那一趟」开工前的硬条件, 不是可选项** ★

★★**落法 = 与 ISS-431 / ISS-435 完全同款 (★不新发明·照既有范式★)★★:
  ① 增量注册表 `HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md` 的 `delta_actions` 加 5 条【目录化补登】
     (★D5~D13 就是 ISS-431 / ISS-435 的同款补登·★ISS-442 = 结构侧跨域差集单·它把同 5 条动作目录化带出⇒ 同样要补登★)
  ② 覆盖度闸 `HW/check_onepass_preflight_coverage.py` 的 `SOURCES` 加 "ISS-442"
     (★差集闸 T4b 反向: 注册表里 source_iss 必须在 SOURCES 里·★与 ISS-431/ISS-435 加进去的理由逐字同款★)
  ③ 补丁落地闸 `HW/check_onepass_patch_landing_gate.py` 的 `TARGET_SOURCES_COUNT` 16 → 17
     (★真值同步·★不是放宽判据★)

★★**硬边界★★: 零写板 · 零落表 · 零改任何闸的判据 (只同步一处真值常数) · 零改既有页正文 (只改机器块内的注册表)
  · 零挂链 · 零外发 · 未代老板拍板 · 写盘前 CAS + 内存校验 + 原子写 + 写后回读自证 + 失败即回滚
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

DELTA = ROOT / "HW/PCB/BOARD_ONEPASS_BOARDSIDE_UNIVERSE_DELTA.md"
COV = ROOT / "HW/check_onepass_preflight_coverage.py"
PATCHGATE = ROOT / "HW/check_onepass_patch_landing_gate.py"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

# ★ISS-442 带出的 5 条 ⇒ 各自已有的清单 item (★用 covered_by_item 显式指认, 不靠探针碰运气★)
#   (★源条目 = ISS-431/435 的同款补登 D2/D3/D4/D5/D10★)
COPY_FROM = [
    ("D2_LIGHT_5V_SOURCE", "D14_ISS442_CATALOG_D2", "B35_LIGHT_5V_SOURCE", "Δ2 (LIGHT_5V 板面无源)"),
    ("D3_LED_G_ESCAPE", "D15_ISS442_CATALOG_D3", "B36_LED_G_ESCAPE", "Δ3 (LED_G 逃逸策略)"),
    ("D4_TP_CSI_RELOC", "D16_ISS442_CATALOG_D4", "B37_TP_CSI_RELOC", "Δ4 (TP_CSI_* 挪出 SOM_AREA)"),
    ("D5_ISS431_CATALOG_D1", "D17_ISS442_CATALOG_D1", "B34_ID_DETECT_ENC", "Δ1 (ID_DETECT 编码网络重做)"),
    ("D10_ISS435_CATALOG_OLDB2", "D18_ISS442_CATALOG_OLDB2", "B39_LOADSW_UQFN4_LAND", "老账2 (负载开关换 UQFN-4)"),
]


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
assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"

delta_text = DELTA.read_text(encoding="utf-8")
cov_text = COV.read_text(encoding="utf-8")
pg_text = PATCHGATE.read_text(encoding="utf-8")
pre = (md5(DELTA), md5(COV), md5(PATCHGATE))

m = re.search(r"```json\s*(\{.*?\})\s*```", delta_text, re.S)
if not m:
    print("❌ 增量注册表页的机器块读不到 ⇒ 中止")
    sys.exit(1)
block_text = m.group(1)
reg = json.loads(block_text)

# ── 幂等 + 前置核对 ──
if any(a.get("source_iss") == "ISS-442" for a in reg.get("delta_actions", [])):
    print("★增量注册表里已有 source_iss=ISS-442 的条目 ⇒ 幂等跳过 (★不重复加★)")
    sys.exit(0)
by_id = {a.get("id"): a for a in reg.get("delta_actions", [])}
for src, _dst, _item, _d in COPY_FROM:
    if src not in by_id:
        print("❌ 源条目 %s 不在增量注册表里 ⇒ 中止 (★不许凭空造条目★)" % src)
        sys.exit(1)

# ── 构造 5 条补登 ──
new_actions = []
for src, dst, item, dlabel in COPY_FROM:
    a = json.loads(json.dumps(by_id[src]))
    a["id"] = dst
    a["source_iss"] = "ISS-442"
    a["delta"] = "ISS-442 目录化登记 (%s)" % dlabel
    a["origin"] = ("★ISS-442 = 【结构侧跨域差集单】(它把同 5 条板侧动作从台账侧目录化带出·★与 ISS-431 / ISS-435 同型·"
                   "★所以同样要补登进增量注册表·否则差集闸 T1 判红⇒ 板那一趟会漏做⇒ 板 md5 变第二次★)★")
    a["covered_by_item"] = item
    a["boardside_action"] = a.get("boardside_action", "") + " (★ISS-442 侧同款登记·现已落进清单页 %s★)" % item
    new_actions.append(a)
reg["delta_actions"] = list(reg.get("delta_actions", [])) + new_actions

props = list(reg.get("patch_proposals_for_main") or [])
props.append({
    "id": "P6",
    "target": "HW/check_onepass_preflight_coverage.py",
    "line_hint": "SOURCES (16 -> 17)",
    "change": "SOURCES 加 ISS-442 (★ISS-442 = 结构侧跨域差集单·它把 5 条板侧动作目录化带出 ⇒ 差集闸 T1 要求登记 ⇒ "
               "T4b 反向要求 source_iss ∈ SOURCES★)",
    "why": "★不加 ⇒ 差集闸 T1/T4b 判红 ⇒ 板那一趟照 §2+§0.2③ 做会漏做 ⇒ 板 md5 变第二次★",
    "risk_if_not_done": "★板 md5 变第二次★",
})
reg["patch_proposals_for_main"] = props
reg["main_catalog_addition"] = {
    "at": TS,
    "by": "main",
    "what": "★ISS-442 补登 5 条 (D14~D18) + SOURCES 加 ISS-442 (16->17) + 补丁落地闸 TARGET_SOURCES_COUNT 16->17★",
    "why": "★差集闸 T1 判红 (ISS-442 带出板侧动作但没登记) ⇒ 板那一趟开工前硬条件★",
}

block_new = json.dumps(reg, ensure_ascii=False, indent=1)
# ★自证: 重新 dump 出来的块除 delta_actions / patch_proposals / 新键外必须与原块逐字一致★
reg_old_check = json.loads(block_text)
for k in ("delta_actions", "patch_proposals_for_main", "main_catalog_addition"):
    reg_old_check.pop(k, None)
reg_new_check = json.loads(block_new)
for k in ("delta_actions", "patch_proposals_for_main", "main_catalog_addition"):
    reg_new_check.pop(k, None)
if json.dumps(reg_old_check, ensure_ascii=False, sort_keys=True) != json.dumps(reg_new_check, ensure_ascii=False, sort_keys=True):
    print("❌ 除注册表外还有别的字段被改了 ⇒ 中止")
    sys.exit(1)
delta_out = delta_text.replace(block_text, block_new, 1)

# ── 覆盖度闸 SOURCES + 补丁落地闸真值 ──
OLD_SRC = """SOURCES = {"ISS-239", "ISS-241", "ISS-244", "ISS-247", "ISS-266",
           "ISS-269", "ISS-271", "ISS-274", "ISS-276", "ISS-283",
           "ISS-290", "ISS-354", "ISS-427", "ISS-430", "ISS-431",
           "ISS-435"}"""
NEW_SRC = """#   ★ ⑥ ISS-442 = 【结构侧跨域差集单】(★它把同 5 条板侧动作从台账侧目录化带出 ⇒
#   ★      ⇒ `HW/check_onepass_boardside_universe_delta.py` 的 T1 要求把它登记进增量注册表
#   ★      ⇒ 该闸的 T4b 反向要求登记表的 source_iss 必须在 SOURCES 里 ⇒ ★**不加它 T4b 就判红**★)
#   ★★⇒ 真值 = 17 (★2026-12-03 20:5x main: 16 -> 17·★ISS-442 补登·★只加不减·不放宽方向★) ★★
SOURCES = {"ISS-239", "ISS-241", "ISS-244", "ISS-247", "ISS-266",
           "ISS-269", "ISS-271", "ISS-274", "ISS-276", "ISS-283",
           "ISS-290", "ISS-354", "ISS-427", "ISS-430", "ISS-431",
           "ISS-435", "ISS-442"}"""
if cov_text.count(OLD_SRC) != 1:
    print("❌ 覆盖度闸 SOURCES 段匹配到 %d 处 (要求 1) ⇒ 中止" % cov_text.count(OLD_SRC))
    sys.exit(1)
cov_out = cov_text.replace(OLD_SRC, NEW_SRC, 1)

OLD_CNT = "TARGET_SOURCES_COUNT = 16"
NEW_CNT = "TARGET_SOURCES_COUNT = 17  # ★2026-12-03 20:5x main: 16 -> 17 (★ISS-442 补登·真值同步·不是放宽判据·★同款先例: ISS-437 同步到真值 11 -> 16★)"
if pg_text.count(OLD_CNT) != 1:
    print("❌ 补丁落地闸 TARGET_SOURCES_COUNT 匹配到 %d 处 ⇒ 中止" % pg_text.count(OLD_CNT))
    sys.exit(1)
pg_out = pg_text.replace(OLD_CNT, NEW_CNT, 1)

# ── CAS ──
if (md5(DELTA), md5(COV), md5(PATCHGATE)) != pre:
    print("❌ CAS 失败: 读之后文件被别处改过 ⇒ 拒绝写")
    sys.exit(1)

baks = []
for path in (DELTA, COV, PATCHGATE):
    b = ROOT / ("state/%s.bak_%s_main_register_iss442" % (path.name, STAMP))
    shutil.copy2(path, b)
    baks.append((path, b))


def atomic_write(path, text):
    tmp = path.with_name("." + path.name + ".tmp_%s" % STAMP)
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


try:
    atomic_write(DELTA, delta_out)
    atomic_write(COV, cov_out)
    atomic_write(PATCHGATE, pg_out)
    assert json.loads(re.search(r"```json\s*(\{.*?\})\s*```", DELTA.read_text(encoding="utf-8"), re.S).group(1))
    assert '"ISS-442"' in COV.read_text(encoding="utf-8")
    assert "TARGET_SOURCES_COUNT = 17" in PATCHGATE.read_text(encoding="utf-8")
    print("★原子写盘完成 + 回读自证 OK")
except Exception as e:
    for path, b in baks:
        shutil.copy2(b, path)
    print("❌ 写盘/回读失败 (%s) ⇒ 已回滚" % e)
    sys.exit(1)

# ── 验收 ──
rc_u, out_u = run("python3 HW/check_onepass_boardside_universe_delta.py")
rc_p, out_p = run("python3 HW/check_onepass_patch_landing_gate.py")
rc_c, out_c = run("python3 HW/check_onepass_preflight_coverage.py")
rc_m, out_m = run("python3 MECH/check_onepass_boardside_mech_delta.py")
rc_s, out_s = run("python3 MECH/check_onepass_boardside_mech_delta.py --selftest")
rc_g, out_g = run("python3 state/merge.py")
rc_q, out_q = run("python3 state/gate_check.py")
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
for name, txt in (("universe_after", out_u), ("patchgate_after", out_p), ("coverage_after", out_c)):
    (outdir / ("iss442_%s.out" % name)).write_text(txt, encoding="utf-8")
st = os.stat(BOARD)
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", out_q)
checks = [
    ("★差集闸 (B 闸) rc=0", rc_u == 0),
    ("补丁落地闸 rc=0 (★P1~P5+P6 全绿·没被改红★)", rc_p == 0),
    ("覆盖度闸 rc=0 (★没被改红★)", rc_c == 0),
    ("结构侧差集闸 rc=0 (★A 闸没被碰坏★)", rc_m == 0),
    ("结构侧差集闸 --selftest ALL TESTS PASS", rc_s == 0 and out_s.strip().splitlines()[-1].strip() == "ALL TESTS PASS"),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
    ("merge rc=0", rc_g == 0),
    ("gate_check rc=0 且 Q1 18/18", rc_q == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
print("\n★差集闸末 8 行:")
for l in out_u.strip().splitlines()[-8:]:
    print("   " + l)
if not ok_all:
    for path, b in baks:
        shutil.copy2(b, path)
    print("\n❌ 验收未全绿 ⇒ 已回滚 (3 个文件都恢复)")
    sys.exit(1)
print("\n★落盘完成: ISS-442 补登 5 条 (D14~D18) + SOURCES 16->17 + TARGET_SOURCES_COUNT 16->17")
for path, b in baks:
    print("★备份: %s" % b.name)
