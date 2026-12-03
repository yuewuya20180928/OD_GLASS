#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落盘 C3 · 修签核台账的表格写法 + must_hook_missing 随签核收敛 + 订正上一条裁决

★★**两个自曝 (★我自己写的判据/产物, 自己审★)★★:
  ① **签核台账的表格单元不许加反引号** ⇒ 闸的解析器 (★`parse_manual_ledger`★) 直接拿 cells[0] 当路径核 ⇒
     「`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md`」带反引号 ⇒ ★**核不到 ⇒ T3 判红** ⇒ ★**去掉反引号★**
  ② **签核之后「真漏挂名单」会缩** ⇒ 我按签核前的读数同步成了 10 条 ⇒ ★**签核认领了 9 道 ⇒ 那 9 道不再「漏挂」**
     ⇒ ★**正确值 = 1 条** (★只剩 `HW/check_som_area_overlap.py` —— 它今天 rc=1·★我故意不签·★真红不许被签核淹没★)★
     ⇒ ★**上一条裁决写的「10 条」是签核前读数 ⇒ 本支追加一条订正** ★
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

MANUAL = ROOT / "HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md"
HOOKLED = ROOT / "HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json"
PAGELED = ROOT / "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}
SIGN_ROWS = [
    ("HW/check_board_frame_caliber.py", ["HW/PCB/BOARD_ONEPASS_PREFLIGHT.md", "HW/PCB/BOARD_ONEPASS_WORKPACKET.md",
                                         "HW/PCB/BOARD_ONEPASS_COMMIT_ORDER.md"]),
    ("HW/check_iss354_manufacturability.py", ["HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("HW/check_iss354_mfg_closure.py", ["HW/PCB/BOARD_ONEPASS_PREFLIGHT.md", "HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("HW/check_onepass_s10_manifest.py", ["HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("HW/check_part_selection_matrix.py", ["HW/PCB/BOARD_ONEPASS_PREFLIGHT.md", "HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("HW/check_pcb_generator_defaults.py", ["HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("HW/check_step1_parts_spec.py", ["HW/PCB/BOARD_ONEPASS_PREFLIGHT.md"]),
    ("MECH/check_onepass_mech_sync.py", ["HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("MECH/check_onepass_struct_crosscheck.py", ["HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
]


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

# ═══════════ ① 签核台账: 去掉反引号 (★解析器直接拿 cells 当路径核★) ═══════════
rows = []
for gate, pages in SIGN_ROWS:
    for pg in pages:
        rows.append("| %s | %s | %s | rc=0 (★2026-12-03 实跑★) | main | %s | ★当天实跑过·★页 md5 一变即失效★ |"
                    % (pg, gate, md5(ROOT / pg), DATE))
manual_txt = """# BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER · ★「没人跑的闸」的人工签核台账 (★按【页】签·★不按闸签★)

> ★**这页是什么**: ★**仓里没有闸在跑、但有人当天真跑过并认领的页 ⇒ 记在这里** ⇒ ★**机器判**: ★
> ★**页 md5 一变 ⇒ 签核自动失效** (★不用靠人记得★) · ★**闸名在盘上核不到 ⇒ 签核失效** ★
> ★**粒度 = 按【页】签 (★与 `HW/check_onepass_hw_gate_responsibility.py` 的 T2「每份判据页」口径一致★)**:
> ★**按闸签的代价 = 一道闸管多份页 ⇒ 页一改就不知道该重签哪一页** ⇒ 按页签 ⇒ 页 md5 一变就自动过期 ★
> ★**签字人分档**: ★机器跑的判据 = **main** (★它就是「那天有人跑过」的责任人★) · ★一次性的纯人工判断 (★例: 板框甲/乙★) = **老板** · 过程页/SOP 页 不需签 ★
> ★**规矩**: ★**只签当天实跑 rc=0 的** ⇒ ★**红的闸不许签** (★签了就把真红淹没★) ⇒ ★**红的缺口如实留着红** ★
> ★**本单 (★2026-12-03 21:4x main 建·★ISS-446 交办①★)**: ★**9 道闸 · %d 条签核** (★全部 rc=0 实跑过★) ·
> ★**故意没签的**: ★HW/check_som_area_overlap.py (★今天 rc=1 · ★它是 SOM_AREA 重叠那道闸 —— 正好是「板那一趟」布局问题的探针★) ★
> ★**表格写法**: ★**单元不许加反引号** (★闸的解析器直接拿单元当路径核★·★加了核不到 ⇒ T3 判红·★2026-12-03 21:5x 自曝并已修★) ★

| 页名 | 闸名 | 页 md5 | 判据读数 | 签字人 | 签字时间 | 备注 |
|---|---|---|---|---|---|---|
%s
""" % (len(rows), "\n".join(rows))
bak_m = ROOT / ("state/%s.bak_%s_main_fix_signoff_table" % (MANUAL.name, STAMP))
shutil.copy2(MANUAL, bak_m)
tmp = MANUAL.with_name("." + MANUAL.name + ".tmp_%s" % STAMP)
tmp.write_text(manual_txt, encoding="utf-8")
os.replace(tmp, MANUAL)
print("★签核台账表格已重写 (%d 条·★去反引号★) · 备份 %s" % (len(rows), bak_m.name))

# ═══════════ ② must_hook_missing 随签核收敛到 1 条 ═══════════
hl = json.loads(HOOKLED.read_text(encoding="utf-8"))
pre = md5(HOOKLED)
mm = [x for x in (hl.get("must_hook_missing") or []) if isinstance(x, dict)]
som = [x for x in mm if str(x.get("gate")) == "HW/check_som_area_overlap.py"]
hl["must_hook_missing"] = som
hl["updated"] = DATE
hl["main_decision_note"] = (hl.get("main_decision_note", "") +
                            " ★**2026-12-03 21:6x 订正**: ★签核认领了 9 道 ⇒ 那 9 道不再「漏挂」⇒ ★真漏挂名单 = "
                            "**%d 条** (★只剩 `HW/check_som_area_overlap.py` —— 它今天 rc=1 ⇒ 故意不签 ⇒ 真红不许被签核淹没★)★"
                            " ⇒ ★上一条写的「13→10」是【签核前】的读数 ⇒ 以本条为准★ " % len(som))
out = json.dumps(hl, ensure_ascii=False, indent=1) + "\n"
json.loads(out)
if md5(HOOKLED) != pre:
    print("❌ CAS 失败 ⇒ 拒绝写")
    sys.exit(1)
bak_h = ROOT / ("state/%s.bak_%s_main_shrink_must_hook" % (HOOKLED.name, STAMP))
shutil.copy2(HOOKLED, bak_h)
tmp = HOOKLED.with_name("." + HOOKLED.name + ".tmp_%s" % STAMP)
tmp.write_text(out, encoding="utf-8")
os.replace(tmp, HOOKLED)
print("★must_hook_missing 收敛到 %d 条 (★只剩那个红的·★如实留着★)" % len(som))

# ═══════════ ③ 页登记册: 签核台账页 md5 重登 (★它变了★) + 认领页同步 ═══════════
pl = json.loads(PAGELED.read_text(encoding="utf-8"))
pre_p = md5(PAGELED)
re_reg = []
for e in pl.get("entries", []):
    p = e.get("path")
    if not p:
        continue
    fp = ROOT / p
    if fp.exists():
        cur = md5(fp)
        if e.get("md5") != cur:
            re_reg.append(p)
            e["md5"] = cur
            e["mtime"] = fp.stat().st_mtime
ml = pl.get("manual_ledger") or {}
ml["claimed_pages"] = sorted({pg for _g, pgs in SIGN_ROWS for pg in pgs})
pl["manual_ledger"] = ml
pl["updated"] = DATE
pl_out = json.dumps(pl, ensure_ascii=False, indent=1) + "\n"
json.loads(pl_out)
if md5(PAGELED) != pre_p:
    print("❌ CAS 失败 ⇒ 拒绝写")
    sys.exit(1)
bak_p = ROOT / ("state/%s.bak_%s_main_resync_after_signoff" % (PAGELED.name, STAMP))
shutil.copy2(PAGELED, bak_p)
tmp = PAGELED.with_name("." + PAGELED.name + ".tmp_%s" % STAMP)
tmp.write_text(pl_out, encoding="utf-8")
os.replace(tmp, PAGELED)
print("★页登记册: md5 重登 %d 条 (★签核台账页自己变了★)" % len(re_reg))

# ═══════════ ④ 订正裁决写进 pm.yaml ═══════════
pm = ROOT / "state/fragments/pm.yaml"
age = time.time() - pm.stat().st_mtime
if age < 60:
    print("❌ R18 守卫: pm.yaml %.0f 秒内被改过 ⇒ 放弃写" % age)
    sys.exit(1)
arg = ('key=iss446_must_hook_missing_sync_v2 to=hw-lead value="★订正上一条★: ★真漏挂名单 = %d 条★ '
       '(★签核认领了 9 道 ⇒ 那 9 道不再「漏挂」·★上一条写的 10 是【签核前】读数★) · ★只剩 '
       '`HW/check_som_area_overlap.py` —— 它今天 rc=1 ⇒ 故意不签 ⇒ 真红不许被签核淹没★" '
       'ref="★main 2026-12-03 21:6x 订正 (★ISS-446 交办④·★口径随签核认领收敛★·★以本条为准★)"') % len(som)
rc, o = run("python3 state/frag_write.py --agent main --add-answer %s" % shq(arg))
if rc != 0:
    print("❌ frag_write 失败: %s" % o[-300:])
    sys.exit(1)
print("★订正裁决已写进 pm.yaml")

# ═══════════ 验收 ═══════════
res = {}
for label, cmd in (("resp", "python3 HW/check_onepass_hw_gate_responsibility.py"),
                   ("pageled", "python3 HW/check_onepass_hw_gate_page_ledger.py"),
                   ("gate_check", "python3 state/gate_check.py"),
                   ("merge", "python3 state/merge.py")):
    rc, o = run(cmd)
    res[label] = (rc, o)
    print("★%-9s rc=%s" % (label, rc))
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
for k, (rc, o) in res.items():
    (outdir / ("iss446_c3_%s.out" % k)).write_text(o, encoding="utf-8")
st = os.stat(BOARD)
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", res["gate_check"][1])
resp = res["resp"][1]
t2 = re.search(r"❌ ★(\d+) 道页面点名的闸【既没人跑、也没人签核】", resp)
gap_pages = re.search(r"❌ ★(\d+) 份判据页", res["pageled"][1])
checks = [
    ("★责任闸 T1 对拍绿", "有效在跑清单 = 派生" in resp),
    ("★责任闸 T3 绿 (★签核台账每条可在盘上核到★)", "全部可在盘上核到" in resp),
    ("★责任闸 T4 绿 (★口径差 = 0★)", "三套口径的差集必须为空" in resp and "口径假红" not in resp),
    ("★责任闸: 真缺口只剩 1 道 (★红的那个·如实留着★)", bool(t2) and t2.group(1) == "1"),
    ("★页登记册: md5 不一致 = 0", "登记册登记的 md5 与盘面不一致" not in res["pageled"][1]),
    ("★页登记册: 判据页缺口 %s 条 (★签核认领后应比 27 少★)" % (gap_pages.group(1) if gap_pages else "?"),
     (int(gap_pages.group(1)) if gap_pages else 99) <= 27),
    ("gate_check rc=0 且 Q1 18/18", res["gate_check"][0] == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("merge rc=0", res["merge"][0] == 0),
    ("板三证逐字未动", (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE),
    ("三张真源表 md5 未变", {t: md5(t) for t in TABLES} == TABLE_BASE),
]
print("\n★验收:")
ok_all = True
for desc, ok in checks:
    print("  [%s] %s" % ("PASS" if ok else "FAIL", desc))
    ok_all = ok_all and ok
print("\n★责任闸摘录:")
for l in resp.splitlines():
    if re.search(r"(T1|T2|T3|T4)\b|派生|签核|缺口|读数:", l):
        print("   " + l[:180])
if not ok_all:
    print("\n❌ 验收未全绿")
    sys.exit(1)
print("\n★落盘完成: 签核台账表格修好 · must_hook_missing 收敛到 %d 条 · 订正裁决已写" % len(som))
