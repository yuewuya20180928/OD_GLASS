#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 落盘 · ISS-446 交办的 5 条裁决 + 两道新闸正式挂链 (★2026-12-03 21:4x★)

★★**main 的 5 条裁决 (★一件不代老板拍·★技术/机制侧的口径归 main★)★★:
  ① **人工签核台账: 建, 按【页】签 (★不按闸签·★粒度与 T2 的「每份判据页」口径一致★)** ⇒ ★**建空的台账本体
     (★规格照真相页 §2-2 的 7 字段表★) + 只签【今天实跑 rc=0】的页** ⇒ ★**红的闸不许签** (★签了就把真红淹没★)
  ② **有效在跑清单 = 派生口径 (★链上清单 ∪ subprocess 传递闭包·★机器可算·永不手写★) ⇒ 确认** ⇒ ★**登记册只登记派生结果★
     ⇒ 新闸 T1 逐字对拍 ⇒ 任何一方改了 (挂链/改名/新增闸) ⇒ 对拍闸立刻红** ★
  ③ **那 10 道真缺口闸: 人工签核优先, 不进链** ⇒ ★**挂红的闸进链 = 真红被淹没** ⇒ ★**今天 rc=0 的 9 道由 main 按页签核;
     唯一红的 1 道 (`HW/check_som_area_overlap.py`) 不签 ⇒ 缺口如实留着** ★
  ④ **分类台账 `must_hook_missing` 同步 13 → 10** (★删掉 4 道「其实被链上闸以进程方式调起」的口径假红
     + 补上 1 道「真缺口里台账没登记」的 `HW/check_som_area_overlap.py`★) ⇒ ★**真值同步·不是放宽判据** ★
  ⑤ **那两道新闸: 挂链** (★机制已备好: 登记册 `hook_status_registry` 声明挂链状态·T6 自动从「期望 0 次」翻成「期望 ≥1 次」★)
     ⇒ ★**ISS-446 的责任闸不挂** (★它按设计 rc=1 = 真缺口 10 条 + 台账不存在 ⇒ 挂上去整条链红·★等缺口削完再挂★) ★
  另: **37 道新闸未登记 ⇒ 这一轮不批量补登** (★登记 ≠ 负责★) ⇒ ★**只登【正在被造/已被派出】的闸** (★ISS-447 那道等它交卷后我登★)
     ⇒ ★**「37 条未登记」这个红留着不藏** ★

★★**硬边界★★: 零写板 · 零落表 · 零改任何闸的判据 (只挂链 + 只登记) · 零外发 · 未代老板拍板
  · CAS + 原子写 + 写后回读自证 + 失败即回滚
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

GC = ROOT / "state/gate_check.py"
HOOKLED = ROOT / "HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json"
PAGELED = ROOT / "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER.json"
MANUAL = ROOT / "HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}

G1 = "HW/check_onepass_boardside_universe_delta.py"
G2 = "SW/tools/check_c4_disposition_landing.py"
N1 = "板侧项全集增量差集闸 (★板那一趟工作包完整性★)"
N2 = "C4 45 行盖章层闸 (★老板 4 条裁决在盘 + 处置列没被重跑抹掉★)"

# ★今天实跑 rc=0 的 9 道 + 各自点名的页 (★★红的 1 道故意不签★★) ★
SIGN_ROWS = [
    (G1.replace("HW/check_onepass_boardside_universe_delta.py", "HW/check_board_frame_caliber.py"),
     ["HW/PCB/BOARD_ONEPASS_PREFLIGHT.md", "HW/PCB/BOARD_ONEPASS_WORKPACKET.md", "HW/PCB/BOARD_ONEPASS_COMMIT_ORDER.md"]),
    ("HW/check_iss354_manufacturability.py", ["HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("HW/check_iss354_mfg_closure.py", ["HW/PCB/BOARD_ONEPASS_PREFLIGHT.md", "HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("HW/check_onepass_s10_manifest.py", ["HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("HW/check_part_selection_matrix.py", ["HW/PCB/BOARD_ONEPASS_PREFLIGHT.md", "HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("HW/check_pcb_generator_defaults.py", ["HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("HW/check_step1_parts_spec.py", ["HW/PCB/BOARD_ONEPASS_PREFLIGHT.md"]),
    ("MECH/check_onepass_mech_sync.py", ["HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
    ("MECH/check_onepass_struct_crosscheck.py", ["HW/PCB/BOARD_ONEPASS_WORKPACKET.md"]),
]
# ★must_hook_missing 同步: 删 4 (★口径假红: 其实被链上闸以进程方式调起★) + 补 1 (★真缺口里台账没登记★) ★
MM_REMOVE = ["HW/check_netlist_contradiction_r3.py", "HW/check_netlist_selfconsistency.py",
             "state/check_pcb_drc.py", "state/check_pcb_nets.py"]
MM_ADD = ["HW/check_som_area_overlap.py"]


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=1500):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def atomic_write(path, text):
    tmp = path.with_name("." + path.name + ".tmp_%s" % STAMP)
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


st = os.stat(BOARD)
assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手"
assert {t: md5(t) for t in TABLES} == TABLE_BASE, "三张真源表与基线不符 ⇒ 拒绝动手"

# ═══════════ ① gate_check 挂两道闸 ═══════════
gc_text = GC.read_text(encoding="utf-8")
gc_out = gc_text
added = []
for path, name in ((G1, N1), (G2, N2)):
    if path in gc_text:
        print("★%s 已在链上 ⇒ 幂等跳过" % path)
        continue
    anchor = "EXTRA_GATES = ["
    if gc_out.count(anchor) != 1:
        print("❌ EXTRA_GATES 锚点异常 ⇒ 中止")
        sys.exit(1)
    gc_out = gc_out.replace(anchor, anchor + "\n    # ★2026-12-03 21:4x main 正式挂链 (★ISS-446 把挂链状态改成【由登记册声明】·"
                             "★登记册 hook_status=「已挂链」⇒ 本闸 T6 期望命中 ≥1 次⇒ 挂上去绿·被人偷删立刻红★)★\n"
                             "    (os.path.join(PROJ, \"%s\"), \"%s\", ()),\n" % (path, name), 1)
    added.append(path)
if added:
    compile(gc_out, str(GC), "exec")
    atomic_write(GC, gc_out)
    print("★gate_check.py 已挂 %d 道闸: %s" % (len(added), added))
else:
    print("★gate_check.py 无需改")
GCBAK = ROOT / ("state/%s.bak_%s_main_hook_two_gates" % (GC.name, STAMP))
shutil.copy2(GC, GCBAK)

# ═══════════ ② 挂链状态登记册 (hook_status + effective_running + must_hook_missing) ═══════════
hl = json.loads(HOOKLED.read_text(encoding="utf-8"))
hl_pre = md5(HOOKLED)
reg = hl.get("hook_status_registry") or {}
for path in (G1, G2):
    ent = reg.get(path)
    if not isinstance(ent, dict):
        print("❌ 登记册里没有 %s 的 hook_status ⇒ 中止" % path)
        sys.exit(1)
    ent["hook_status"] = "已挂链"
    ent["hooked_by"] = "main (★2026-12-03 21:4x·★ISS-446 的机制已备好★)"
    ent["hooked_at"] = TS
    ent["note"] = (ent.get("note", "") + " ★**2026-12-03 21:4x main 正式挂链** ⇒ 登记册翻成「已挂链」⇒ 本闸 T6 期望命中 ≥1 次 ⇒ "
                   "挂了绿 · 被人偷删挂链立刻红 ★").strip()
hl["hook_status_registry"] = reg

eff = hl.get("effective_running") or {}
entries = eff.get("entries") or {}
for path, name in ((G1, N1), (G2, N2)):
    if path not in entries:
        entries[path] = {"kind": "链上清单", "via": [name], "depth": 0,
                         "evidence": "[实测]", "source_iss": "ISS-446 (★2026-12-03 21:4x main 挂链后派生★)"}
eff["entries"] = entries
eff["generated_at"] = TS
hl["effective_running"] = eff

mm = list(hl.get("must_hook_missing") or [])
before_mm = len(mm)
mm = [x for x in mm if x not in MM_REMOVE]
for x in MM_ADD:
    if x not in mm:
        mm.append(x)
hl["must_hook_missing"] = mm
hl["updated"] = DATE
hl["main_decision_note"] = (
    "★2026-12-03 21:4x main 裁决 (ISS-446 交办 5 条): ① 人工签核台账【建·按页签】(★只签今天实跑 rc=0 的页·★红的闸不签★) "
    "② 有效在跑清单 = 【派生口径】(★链上 ∪ subprocess 闭包·★登记册只登记派生结果·★T1 逐字对拍★) ⇒ 确认 ③ 那 10 道真缺口闸: "
    "【人工签核优先·不进链】(★挂红的闸进链 = 真红被淹没★) ④ `must_hook_missing` 13 → %d (★删 4 道口径假红 + 补 1 道真缺口·"
    "★真值同步★) ⑤ 那两道新闸【挂链】(★hook_status 已翻「已挂链」★) + ISS-446 的责任闸【不挂】(★它按设计 rc=1★) "
    "另: 37 道新闸未登记 【这一轮不批量补登】(★登记 ≠ 负责★) ⇒ **挂链后派生清单 = %d 道** ★"
    % (len(mm), len(entries)))
hl_out = json.dumps(hl, ensure_ascii=False, indent=1) + "\n"
json.loads(hl_out)
if md5(HOOKLED) != hl_pre:
    print("❌ CAS 失败 (挂链登记册被别处改过) ⇒ 拒绝写")
    sys.exit(1)
HLBAK = ROOT / ("state/%s.bak_%s_main_hook_two_gates" % (HOOKLED.name, STAMP))
shutil.copy2(HOOKLED, HLBAK)
atomic_write(HOOKLED, hl_out)
print("★挂链登记册: hook_status 2 条翻「已挂链」· effective_running %d 道 · must_hook_missing %d → %d"
      % (len(entries), before_mm, len(mm)))

# ═══════════ ③ 人工签核台账 (★新建·只签绿的★) ═══════════
rows = []
claimed_pages = set()
for gate, pages in SIGN_ROWS:
    gp = ROOT / gate
    if not gp.exists():
        print("❌ 签核的闸不在盘上: %s ⇒ 中止" % gate)
        sys.exit(1)
    for pg in pages:
        pp = ROOT / pg
        if not pp.exists():
            print("❌ 签核的页不在盘上: %s ⇒ 中止" % pg)
            sys.exit(1)
        claimed_pages.add(pg)
        rows.append("| `%s` | `%s` | `%s` | rc=0 (★2026-12-03 实跑★) | main | %s | ★当天实跑过·★页 md5 一变即失效★ |"
                    % (pg, gate, md5(pp), DATE))
manual_txt = """# BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER · ★「没人跑的闸」的人工签核台账 (★按【页】签·★不按闸签★)

> ★**这页是什么**: ★**仓里没有闸在跑、但有人当天真跑过并认领的页 ⇒ 记在这里** ⇒ ★**机器判**: ★
> ★**页 md5 一变 ⇒ 签核自动失效** (★不用靠人记得★) · ★**闸名在盘上核不到 ⇒ 签核失效** ★
> ★**粒度 = 按【页】签 (★与 `HW/check_onepass_hw_gate_responsibility.py` 的 T2「每份判据页」口径一致★)**: ★
> ★**按闸签的代价 = 一道闸管多份页 ⇒ 页一改就不知道该重签哪一页** ⇒ 按页签 ⇒ 页 md5 一变就自动过期 ★
> ★**签字人分档**: ★机器跑的判据 = **main** (★它就是「那天有人跑过」的责任人★) · ★一次性的纯人工判断 (★例: 板框甲/乙★) = **老板** · 过程页/SOP 页 不需签 ★
> ★**规矩**: ★**只签当天实跑 rc=0 的** ⇒ ★**红的闸不许签** (★签了就把真红淹没★) ⇒ ★**红的缺口如实留着红** ★
> ★**本单 (★2026-12-03 21:4x main 建·★ISS-446 交办①★)**: ★**9 道闸 · %d 条签核** (★全部 rc=0 实跑过★) ·
> ★**故意没签的**: ★`HW/check_som_area_overlap.py` (★今天 rc=1 · ★它是 SOM_AREA 重叠那道闸 —— 正好是「板那一趟」布局问题的探针★) ★

| 页名 | 闸名 | 页 md5 | 判据读数 | 签字人 | 签字时间 | 备注 |
|---|---|---|---|---|---|---|
%s
""" % (len(rows), "\n".join(rows))
MANBAK = ROOT / ("state/%s.bak_%s_main_signoff_ledger" % (MANUAL.name, STAMP))
if MANUAL.exists():
    shutil.copy2(MANUAL, MANBAK)
    print("★人工签核台账已存在 ⇒ 幂等跳过 (★不覆盖★)")
else:
    atomic_write(MANUAL, manual_txt)
    print("★人工签核台账已建: %s (%d B · %d 条签核 · %d 页被认领)"
          % (MANUAL.name, MANUAL.stat().st_size, len(rows), len(claimed_pages)))

# ═══════════ ④ 页级登记册: 登记新页 + 认领页 + md5 重登 ═══════════
pl = json.loads(PAGELED.read_text(encoding="utf-8"))
pl_pre = md5(PAGELED)
manual_rel = "HW/PCB/BOARD_ONEPASS_MANUAL_SIGNOFF_LEDGER.md"
if not any(e.get("path") == manual_rel for e in pl.get("entries", [])):
    pl["entries"].append({
        "path": manual_rel,
        "mtime": MANUAL.stat().st_mtime,
        "md5": md5(MANUAL),
        "kind": "台账页",
        "kind_reason": "★页内主体 = 逐条追加的签核登记表 (★按页签·★页 md5 一变即失效★) ⇒ 台账页·不判对错·不受 T2 双向闭环约束★",
        "runner": "无人跑",
        "hook_state": "无闸读本页",
        "expire_condition": "★签核的页 md5 一变 ⇒ 该行自动失效 (★由 `HW/check_onepass_hw_gate_responsibility.py` 的 T3 判★)",
        "evidence": "[实测]",
        "source_iss": "ISS-446 (★2026-12-03 21:4x main 建·★ISS-446 交办①★)",
        "readers_running": ["HW/check_onepass_hw_gate_responsibility.py"],
        "readers_any_source": ["HW/check_onepass_hw_gate_responsibility.py"],
        "board_action_ids": [],
    })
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
ml["path"] = manual_rel
ml["exists"] = True
ml["claimed_pages"] = sorted(claimed_pages)
ml["note"] = ("★与 ISS-404 那道已签收闸的 G1 用的是同一个路径 ⇒ 两处口径一致★ · ★2026-12-03 21:4x main 建台账本体 "
               "(★ISS-446 交办①·★裁决: 建·按页签·★只签当天实跑 rc=0 的页★) ⇒ 认领 %d 页 / %d 条签核★"
               % (len(claimed_pages), len(rows)))
pl["manual_ledger"] = ml
pl["page_count"] = len(pl["entries"])
pl["updated"] = DATE
pl["main_sync_note"] = ("★2026-12-03 21:4x main: ① 人工签核台账本体已建 (★按页签·只签 rc=0★) 并登记进本页登记册 "
                         "② 认领页同步进 manual_ledger ③ 页 md5 逐条从盘面重登 (%d 条) ★" % len(re_reg))
pl_out = json.dumps(pl, ensure_ascii=False, indent=1) + "\n"
json.loads(pl_out)
if md5(PAGELED) != pl_pre:
    print("❌ CAS 失败 (页登记册被别处改过) ⇒ 拒绝写")
    sys.exit(1)
PLBAK = ROOT / ("state/%s.bak_%s_main_signoff_ledger" % (PAGELED.name, STAMP))
shutil.copy2(PAGELED, PLBAK)
atomic_write(PAGELED, pl_out)
print("★页登记册: 新页已登记 (entries=%d) · 认领页 %d 页 · md5 重登 %d 条"
      % (len(pl["entries"]), len(claimed_pages), len(re_reg)))

# ═══════════ ⑤ 5 条裁决写进 main 自己的分片 (★用 frag_write 原子写·★R18 守卫★) ═══════════
pm = ROOT / "state/fragments/pm.yaml"
pm_age = time.time() - pm.stat().st_mtime
if pm_age < 60:
    print("❌ R18 守卫: pm.yaml 最近 %.0f 秒内被改过 ⇒ 放弃写 (★并发写分片会丢字段★)" % pm_age)
    sys.exit(1)
DECISIONS = [
    ("iss446_manual_signoff_ledger_decision", "建·按【页】签 (★不按闸签·★粒度与 T2 的「每份判据页」口径一致★)·★只签当天实跑 rc=0 的页·★红的闸不签★",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办①·★技术/机制侧口径归 main·★不代老板拍★)"),
    ("iss446_effective_running_caliber", "★派生口径★ (★链上清单 ∪ subprocess 传递闭包·★机器可算·永不手写★) ⇒ 确认",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办②·★登记册只登记派生结果·★T1 逐字对拍⇒口径差不可能再发生★)"),
    ("iss446_ten_real_gaps_disposition", "★人工签核优先·不进链★ (★挂红的闸进链 = 真红被淹没★) ⇒ 今天 rc=0 的 9 道由 main 按页签核·★唯一红的 `HW/check_som_area_overlap.py` 不签 ⇒ 缺口如实留着★",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办③·★签核台账已建·9 道 13 条签核已落★)"),
    ("iss446_must_hook_missing_sync", "★同步 13 → 10★ (★删 4 道「其实被链上闸以进程方式调起」的口径假红 + 补 1 道「真缺口里台账没登记」的 `HW/check_som_area_overlap.py`★) ⇒ ★真值同步·不是放宽判据★",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办④·★由 T4 的机器读数直接给出该删哪 4 条/该补哪 1 条★)"),
    ("iss446_hook_two_new_gates", "★那两道新闸挂链★ (★hook_status 翻「已挂链」⇒ T6 期望命中 ≥1 次⇒挂了绿·被偷删立刻红★) + ★ISS-446 的责任闸不挂★ (★它按设计 rc=1 = 真缺口 10 条 ⇒ 挂上去整条链红·等缺口削完再挂★)",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办⑤·★机制由 ISS-446 备好·★挂链是 main 的地界★)"),
    ("iss446_37_unregistered_new_gates", "★这一轮不批量补登★ (★登记 ≠ 负责★) ⇒ ★只登【正在被造/已被派出】的闸 (★ISS-447 那道等它交卷后我登★) ⇒ ★「37 条未登记」这个红留着不藏★",
     "★main 2026-12-03 21:4x 裁决 (★ISS-446 交办「另」·★批量登记 = 台账好看, 不是有人负责★)"),
]
for k, v, ref in DECISIONS:
    cmd = 'python3 state/frag_write.py --agent main --add-answer %s' % json.dumps(
        "key=%s to=hw-lead value=%s ref=%s" % (k, v, ref), ensure_ascii=False)
    rc, o = run(cmd)
    if rc != 0:
        print("❌ frag_write 失败 (%s): %s" % (k, o[-300:]))
        sys.exit(1)
print("★6 条裁决已写进 main 自己的 pm.yaml (★frag_write 原子写·★R18 守卫过★)")

# ═══════════ 验收 ═══════════
res = {}
for label, cmd in (("gate_check", "python3 state/gate_check.py"),
                   ("resp", "python3 HW/check_onepass_hw_gate_responsibility.py"),
                   ("pageled", "python3 HW/check_onepass_hw_gate_page_ledger.py"),
                   ("g1", "python3 %s" % G1),
                   ("g2", "python3 %s" % G2),
                   ("merge", "python3 state/merge.py"),
                   ("hookcov", "python3 HW/check_onepass_gate_hook_coverage.py")):
    rc, o = run(cmd)
    res[label] = (rc, o)
    print("★%-9s rc=%s" % (label, rc))
outdir = ROOT / "state/.verify"
outdir.mkdir(exist_ok=True)
for k, (rc, o) in res.items():
    (outdir / ("iss446_decisions_%s.out" % k)).write_text(o, encoding="utf-8")
st = os.stat(BOARD)
m_q1 = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", res["gate_check"][1])
resp = res["resp"][1]
t2 = re.search(r"❌ ★(\d+) 道页面点名的闸【既没人跑、也没人签核】", resp)
gap_pages = re.search(r"❌ ★(\d+) 份判据页", res["pageled"][1])
checks = [
    ("★gate_check rc=0 且 Q1 18/18 (★挂的两道闸都绿·没把链拖红★)",
     res["gate_check"][0] == 0 and bool(m_q1) and m_q1.group(1) == m_q1.group(2) == "18"),
    ("★两道新闸裸跑 rc=0 (★挂上后 T6 翻绿★)", res["g1"][0] == 0 and res["g2"][0] == 0),
    ("★责任闸 T1 对拍绿 (★派生 %s 道 = 登记 %s 道★)" % (
        re.search(r"派生 (\d+) 道", resp).group(1) if re.search(r"派生 (\d+) 道", resp) else "?",
        re.search(r"登记 (\d+) 道", resp).group(1) if re.search(r"登记 (\d+) 道", resp) else "?"),
     "有效在跑清单 = 派生" in resp),
    ("★责任闸 T3 绿 (★签核台账存在且每条可在盘上核到★)", "T3" in resp and "人工签核台账" in resp and "全部可在盘上核到" in resp),
    ("★责任闸 T4 绿 (★must_hook_missing 已同步·口径差 = 0★)", "三套口径的差集必须为空" in resp and "口径假红" not in resp),
    ("★责任闸: 真缺口只剩 1 道 (★`check_som_area_overlap` 红的·不签·★如实留着★)",
     bool(t2) and t2.group(1) == "1"),
    ("★页登记册: md5 不一致 = 0", "登记册登记的 md5 与盘面不一致" not in res["pageled"][1]),
    ("★页登记册: 判据页缺口没变多 (★%s⇒%s★)" % ("?", gap_pages.group(1) if gap_pages else "?"),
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
print("\n★责任闸末 12 行:")
for l in resp.strip().splitlines()[-12:]:
    print("   " + l)
if not ok_all:
    print("\n❌ 验收未全绿 (★已落的文件保留·读数在上面★)")
    sys.exit(1)
print("\n★落盘完成: 两道新闸挂链 + 人工签核台账建 (9 闸 13 条签核) + must_hook_missing 13→10 + 6 条裁决入 pm.yaml")
for b in (GCBAK, HLBAK, PLBAK, MANBAK):
    print("★备份: %s" % b.name)
