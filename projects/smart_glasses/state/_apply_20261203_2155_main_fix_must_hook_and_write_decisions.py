#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落盘 C2 · 修 must_hook_missing 的项形 (★上一支脚本按裸串删 ⇒ 没删掉★) + 写 6 条裁决进 pm.yaml

★★**上一支脚本的两个自曝 (★L-34 同型: 判据读的字段与写入方写的不是同一个★)★★:
  ① `must_hook_missing` 的项是【dict】(★gate / cat / severity / named_by / blocks / consequence★) ⇒ 我按裸串删 ⇒ 没删掉
     ⇒ 13 → 14 (★还把新项写成了裸串 ⇒ 项形不一致★) ⇒ ★**本支按 dict 处理·并把新项写成同形 dict** ★
  ② `frag_write --add-answer` 的参数必须整体用【单引号】包住 (★value 里有空格 ⇒ 我用 json.dumps 包双引号 ⇒ 参数被拆散★)
     ⇒ ★**本支按 shell 单引号拼·★value/ref 里的单引号转义★ ★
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
DATE = time.strftime("%Y-%m-%d")
STAMP = time.strftime("%Y%m%d_%H%M%S") + "_%d" % os.getpid()

HOOKLED = ROOT / "HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}
REMOVE = ["HW/check_netlist_contradiction_r3.py", "HW/check_netlist_selfconsistency.py",
          "state/check_pcb_drc.py", "state/check_pcb_nets.py"]
SOM_ENTRY = {
    "gate": "HW/check_som_area_overlap.py",
    "cat": "B_必挂但漏挂",
    "severity": "★布局命门★",
    "named_by": ["HW/PCB/BOARD_ONEPASS_PREFLIGHT.md"],
    "blocks": "SOM_AREA 承载区与器件/铜箔的重叠判据",
    "consequence": ("★SOM_AREA 里多一根铜/一个焊盘 ⇒ 布局级冲突 ⇒ 差分对 P/N 顺序翻转 ⇒ 布不通 ⇒ 板改第二次 "
                    "★★它今天 rc=1 ⇒ 正好是「板那一趟」布局问题的探针 ⇒ 故本单【只登记·不签核】"
                    "(★红的闸不签·★真红不许被签核淹没★)★★"),
}


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=1500):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def shq(s):
    return "'" + s.replace("'", "'\"'\"'") + "'"


st = os.stat(BOARD)
assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"

# ═══════════ ① must_hook_missing 按 dict 项修 ═══════════
hl = json.loads(HOOKLED.read_text(encoding="utf-8"))
pre = md5(HOOKLED)
mm = hl.get("must_hook_missing") or []
bad_shape = [x for x in mm if not isinstance(x, dict)]
kept = []
for x in mm:
    if not isinstance(x, dict):
        continue
    g = str(x.get("gate") or "")
    if g in REMOVE:
        continue
    kept.append(x)
if not any(str(x.get("gate")) == SOM_ENTRY["gate"] for x in kept):
    kept.append(dict(SOM_ENTRY))
hl["must_hook_missing"] = kept
hl["updated"] = DATE
hl["main_decision_note"] = (hl.get("main_decision_note", "") +
                            " ★**2026-12-03 21:5x 修项形**: ★`must_hook_missing` 的项是 dict ⇒ 上一支按裸串删没删掉 (★13→14★) "
                            "⇒ 本支按 dict 处理 ⇒ **%d 条** (★删 4 道「其实被链上闸以进程方式调起」的口径假红 + "
                            "补 1 道「真缺口里台账没登记」的 `HW/check_som_area_overlap.py`·★它今天 rc=1 ⇒ 只登记·不签核·"
                            "★真红不许被签核淹没★) ★" % len(kept))
out = json.dumps(hl, ensure_ascii=False, indent=1) + "\n"
json.loads(out)
if md5(HOOKLED) != pre:
    print("❌ CAS 失败 ⇒ 拒绝写")
    sys.exit(1)
bak = ROOT / ("state/%s.bak_%s_main_fix_must_hook_shape" % (HOOKLED.name, STAMP))
shutil.copy2(HOOKLED, bak)
tmp = HOOKLED.with_name("." + HOOKLED.name + ".tmp_%s" % STAMP)
tmp.write_text(out, encoding="utf-8")
os.replace(tmp, HOOKLED)
print("★must_hook_missing: %d 条 (★全是 dict 项形·★删 4 口径假红 + 补 1 真缺口★)" % len(kept))
if bad_shape:
    print("★（上一支写进去的裸串项已清掉 %d 条）" % len(bad_shape))

# ═══════════ ② 6 条裁决写进 main 自己的 pm.yaml (★frag_write 原子写·★R18 守卫★) ═══════════
pm = ROOT / "state/fragments/pm.yaml"
age = time.time() - pm.stat().st_mtime
if age < 60:
    print("❌ R18 守卫: pm.yaml %.0f 秒内被改过 ⇒ 放弃写" % age)
    sys.exit(1)
DECISIONS = [
    ("iss446_manual_signoff_ledger_decision",
     "建·按【页】签 (★不按闸签·★粒度与 T2 的「每份判据页」口径一致★)·★只签当天实跑 rc=0 的页·★红的闸不签★",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办①·★技术/机制侧口径归 main·★不代老板拍★)"),
    ("iss446_effective_running_caliber",
     "★派生口径★ (★链上清单 ∪ subprocess 传递闭包·★机器可算·永不手写★) ⇒ 确认",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办②·★登记册只登记派生结果·★T1 逐字对拍⇒口径差不可能再发生★)"),
    ("iss446_ten_real_gaps_disposition",
     "★人工签核优先·不进链★ (★挂红的闸进链 = 真红被淹没★) ⇒ 今天 rc=0 的 9 道由 main 按页签核·★唯一红的 `HW/check_som_area_overlap.py` 不签 ⇒ 缺口如实留着★",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办③·★签核台账已建·9 闸 13 条签核已落★)"),
    ("iss446_must_hook_missing_sync",
     "★同步到 %d 条★ (★删 4 道「其实被链上闸以进程方式调起」的口径假红 + 补 1 道「真缺口里台账没登记」的 `HW/check_som_area_overlap.py`★) ⇒ ★真值同步·不是放宽判据★"
     % len(kept),
     "★main 2026-12-03 21:5x 裁决 (★ISS-446 交办④·★由 T4 的机器读数直接给出该删哪 4 条/该补哪 1 条·★项形是 dict 不许按裸串处理★)"),
    ("iss446_hook_two_new_gates",
     "★那两道新闸挂链★ (★hook_status 翻「已挂链」⇒ T6 期望命中 ≥1 次⇒挂了绿·被偷删立刻红★) + ★ISS-446 的责任闸不挂★ (★它按设计 rc=1 = 真缺口 ⇒ 挂上去整条链红·等缺口削完再挂★)",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办⑤·★机制由 ISS-446 备好·★挂链是 main 的地界★)"),
    ("iss446_37_unregistered_new_gates",
     "★这一轮不批量补登★ (★登记 ≠ 负责★) ⇒ ★只登【正在被造/已被派出】的闸 (★ISS-447 那道等它交卷后我登★) ⇒ ★「37 条未登记」这个红留着不藏★",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办「另」·★批量登记 = 台账好看, 不是有人负责★)"),
]
for k, v, ref in DECISIONS:
    arg = 'key=%s to=hw-lead value="%s" ref="%s"' % (k, v, ref)
    cmd = "python3 state/frag_write.py --agent main --add-answer %s" % shq(arg)
    rc, o = run(cmd)
    if rc != 0:
        print("❌ frag_write 失败 (%s): %s" % (k, o[-400:]))
        sys.exit(1)
print("★6 条裁决已写进 main 自己的 pm.yaml (★frag_write 原子写·★R18 守卫过★)")

# ═══════════ 验收 ═══════════
res = {}
for label, cmd in (("gate_check", "python3 state/gate_check.py"),
                   ("resp", "python3 HW/check_onepass_hw_gate_responsibility.py"),
                   ("pageled", "python3 HW/check_onepass_hw_gate_page_ledger.py"),
                   ("g1", "python3 HW/check_onepass_boardside_universe_delta.py"),
                   ("g2", "python3 SW/tools/check_c4_disposition_landing.py"),
                   ("merge", "python3 state/merge.py")):
    rc, o = run(cmd)
    res[label] = (rc, o)
    print("★%-9s rc=%s" % (label, rc))
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
for k, (rc, o) in res.items():
    (outdir / ("iss446_c2_%s.out" % k)).write_text(o, encoding="utf-8")
st = os.stat(BOARD)
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", res["gate_check"][1])
resp = res["resp"][1]
t2 = re.search(r"❌ ★(\d+) 道页面点名的闸【既没人跑、也没人签核】", resp)
gap_pages = re.search(r"❌ ★(\d+) 份判据页", res["pageled"][1])
checks = [
    ("★gate_check rc=0 且 Q1 18/18", res["gate_check"][0] == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("★两道新闸裸跑 rc=0 (★挂上后 T6 翻绿★)", res["g1"][0] == 0 and res["g2"][0] == 0),
    ("★责任闸 T1 对拍绿 (★派生 = 登记★)", "有效在跑清单 = 派生" in resp),
    ("★责任闸 T3 绿 (★签核台账每条可在盘上核到★)", "全部可在盘上核到" in resp),
    ("★责任闸 T4 绿 (★口径差 = 0★)", "三套口径的差集必须为空" in resp and "口径假红" not in resp),
    ("★责任闸: 真缺口只剩 1 道 (★`check_som_area_overlap` 红的·不签·★如实留着★)",
     bool(t2) and t2.group(1) == "1"),
    ("★页登记册: md5 不一致 = 0", "登记册登记的 md5 与盘面不一致" not in res["pageled"][1]),
    ("★页登记册: 判据页缺口没变多 (★%s 条·★签核认领后应减少★)" % (gap_pages.group(1) if gap_pages else "?"),
     (int(gap_pages.group(1)) if gap_pages else 99) <= 27),
    ("merge rc=0", res["merge"][0] == 0),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
print("\n★责任闸 T1~T4 摘录:")
for l in resp.splitlines():
    if re.search(r"(T1|T2|T3|T4)\b|派生|签核|口径", l):
        print("   " + l[:190])
if not ok_all:
    print("\n❌ 验收未全绿")
    sys.exit(1)
print("\n★落盘完成: must_hook_missing 修项形 + %d 条 · 6 条裁决入 pm.yaml" % len(kept))
print("★备份: %s" % bak.name)
