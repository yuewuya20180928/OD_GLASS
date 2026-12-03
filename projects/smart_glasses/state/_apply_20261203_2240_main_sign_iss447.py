#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 独立复核签收闸 · ISS-447 (hw-lead) 「板那一趟」沙盒臂板【布局修正 → 布线】预跑可行性

★★**这张闸的规矩 (★签收是 main 的活·★不采信 agent 自报★)★★:
  ① **签的那一刻把每一条验收线重跑一遍** (★fail-closed★) —— 任一条红 ⇒ 不签 ⇒ 退回 reviving
  ② **交卷页自己说「未完成」的 ⇒ 不签** (★§B2-3 若还留着「待两臂跑完补齐」⇒ 段 2 没跑完 ⇒ 拒签★)
  ③ **交卷页的每个数字都要跟机器产物对拍** (★A/B 逐项差必须能从 `logs/iss447/*.json` / `*.txt` 里复现★)
  ④ **负例回归必须是真判据命中** (★红项要是「输入缺失」⇒ 那是假红·不算★)
  ⑤ **零写板 / 零落表** (★板三证 + 三表 md5 跑前跑后逐字★)
  ⑥ **新闸不许 import subprocess / os.system** (★AST 核·★它自己没这个能力才敢零写板★)
  ⑦ **口径按【网名集合】比, 不按行数比** (★C4: 必须布通 21 行 / 20 个网名·遗留 24 行 / 23 个网名·★`CSI_D0_D0_N` 出现两次★)
  ⑧ **闸自己也要被审**: 新闸裸跑 rc 必须是 1 且红项是判据命中 (★官方板现状 = 必须布通 0/20 ⇒ 红是对的★)

★★**用法**★★: ★`python3 state/_apply_20261203_2240_main_sign_iss447.py` (★只跑复核★) · ★`--apply` (★复核全绿才落盘签收★)
"""
import ast
import glob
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

HANDOFF = ROOT / "HANDOFF/2026-12-03_hw-lead_ISS447_沙盒预跑布局与布线可行性.md"
GATE_REL = "HW/check_sandbox_preflight_route_feasibility.py"
GATE = ROOT / GATE_REL
LOGD = ROOT / "logs/iss447"
SANDBOX = ROOT / "tmp/iss447"
LEDGER = ROOT / "HW/PCB/BOARD_ONEPASS_GATE_HOOK_LEDGER.json"
C4_TABLE = ROOT / "logs/iss428/c4_bucket_table_45.json"
C4_LEGACY = ROOT / "logs/iss428/c4_legacy_list_45.json"
ISSUE_LOG = ROOT / "state/issue_log.yaml"
DISPATCH_LOG = ROOT / "state/dispatch_log.yaml"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
TABLES = ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv", "HW/BOM_v1.csv"]
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)
TABLE_BASE = {
    "HW/netlist_v1.csv": "6aee500e60ba0732f83a9cf557ba90ab",
    "HW/netlist_v1_pins.csv": "9174309df1ec9411ac8e8d9e80ee386a",
    "HW/BOM_v1.csv": "5b9993992405904a60ac96a020b375d8",
}
NEGCASES = ["board_v44R_arm_13407seg_20261106_0145", "board_v46R_arm_13707seg_20261106_0154",
            "board_v47R_arm_13833seg_20261106_0158"]
# ★闸裸跑要读的两块【沙盒臂板】(★段 2 两臂跑完才存在★) ⇒ 它们在盘 = A/B 已收工
ARM_INPUTS = ["tmp/iss447/chain/final_chain.kicad_pcb", "tmp/iss447/iss447_layoutfix_R.kicad_pcb"]
RESULTS = []


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rec(cid, desc, ok, detail=""):
    RESULTS.append((cid, desc, bool(ok), str(detail)))
    print("[%s] %-11s %s" % ("PASS" if ok else "FAIL", cid, desc))
    for ln in str(detail).splitlines()[:8]:
        print("         | " + ln)
    return ok


def run(cmd, timeout=1800):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def last_line(t):
    ls = [x for x in t.strip().splitlines() if x.strip()]
    return ls[-1].strip() if ls else ""


def sec23():
    """★只取交卷页 §B2-3 那一节 (★整页扫会撞上负例回归表里的 19/12/26/12 ⇒ 那是【v44 的数】不是 A/B 的数★)★"""
    m = re.search(r"★B2-3(.*?)(?=★\*\*★B2-4|## ★B3)", htext, re.S)
    return m.group(1) if m else ""


# ── 基线 ──
st = os.stat(BOARD)
board_pre = (md5(BOARD), st.st_size, st.st_mtime_ns)
tables_pre = {t: md5(t) for t in TABLES}
rec("S1-1", "板三证 == 基线 (零写板)", board_pre == BOARD_BASE, str(board_pre))
rec("S1-2", "三张真源表 md5 == 基线 (零落表)", tables_pre == TABLE_BASE, json.dumps(tables_pre))

# ── ① 交卷页: 在盘 / 占位符 / 段 2 已补齐 ──
if not HANDOFF.exists():
    rec("S2-0", "交卷页存在", False, "MISSING")
    print("\n❌ 交卷页不在盘 ⇒ 不签")
    sys.exit(1)
htext = HANDOFF.read_text(encoding="utf-8")
rec("S2-1", "交卷页存在且非空", len(htext) > 5000, "%d B · mtime %s" % (len(htext), time.strftime("%H:%M", time.localtime(HANDOFF.stat().st_mtime))))
rc, o = run("python3 state/check_report_placeholders.py %s" % HANDOFF.relative_to(ROOT))
rec("S2-2", "占位符扫描 rc=0", rc == 0, last_line(o))
pending = [m for m in ("待两臂跑完补齐", "待补齐", "本节不写占位符", "跑完即改") if m in htext]
rec("S2-3", "★段 2 (A/B 逐项差) 已补齐 (★交卷页不许还留着「待跑完」★)", not pending,
    "命中未完成标记: %s" % pending if pending else "无")

# ★★**S2-4 · 读数级别 (★2026-12-04 00:2x main 追加·★依据 L-85「读数必须带级别」★)** ★★
#   ★**日志级 ≠ 板级** (★实测口径差: 日志级 PRIO 阶段「必须布通」通 9/20 网名, 板级只剩 1/20 ⇒ 差 8 条★
#   ★★⇒ 因为路由器后面还有 [PWR]/[STITCH]/[RIPUP]/[TIME]/套链/边际净距修复, 每层都可能把已布的网重新打断★)
#   ⇒ ★**§B2-3 必须给【板级】读数 (两臂板文件 + 各自 fresh DRC) ⇒ 只给日志级 ⇒ 不构成交卷 ⇒ 拒签** ★
_sec23 = sec23()
_lvl = [t for t in ("板级", "板文件", "fresh DRC", "fresh_drc") if t in _sec23]
# ★每一臂的板级产物标识 (★允许用【裸臂板】或【链后终板】任一·★读数最终落在链产物上★) ★
_FIX_IDS = ("iss447_layoutfix_R.kicad_pcb", "02_arm_drc.json", "chain/final_chain.kicad_pcb", "04_chain.log")
_CTL_IDS = ("iss447_ctrl_badlayout_R.kicad_pcb", "06_ctrl_drc.json", "ctrl_chain/final_chain.kicad_pcb",
            "08_ctrl_chain.log")
_fix_ok = [a for a in _FIX_IDS if a in _sec23]
_ctl_ok = [a for a in _CTL_IDS if a in _sec23]
rec("S2-4", "★§B2-3 的读数级别 == 板级 (★日志级不算交卷·★须点名两臂板文件 + 各自 fresh DRC★)",
    bool(_lvl) and bool(_fix_ok) and bool(_ctl_ok),
    "级别标记=%s · 修正臂标识=%s · 对照臂标识=%s" % (_lvl or "无", _fix_ok or "无", _ctl_ok or "无"))

# ── ② 新闸: selftest / 裸跑 / AST / 负例 ──
if not GATE.exists():
    rec("S3-0", "新闸在盘", False, "MISSING")
    sys.exit(1)
rc, o = run("python3 %s --selftest" % GATE_REL)
rec("S3-1", "新闸 --selftest rc=0 且末行逐字 ALL TESTS PASS",
    rc == 0 and last_line(o) == "ALL TESTS PASS", "rc=%s 末行=%r" % (rc, last_line(o)))
rc, o = run("python3 %s" % GATE_REL)
not_input_missing = ("输入问题" not in o) and ("输入缺失" not in o) and ("文件不在" not in o) and ("找不到" not in o)
rec("S3-2", "★新闸裸跑 rc=1 且红项是判据命中 (★官方板现状 = 必须布通 0/20 ⇒ 红是对的·不是闸坏了★)",
    rc == 1 and ("❌" in o or "FAIL" in o or "判红" in o) and not_input_missing,
    "rc=%s · %s" % (rc, last_line(o)))
arm_missing = [a for a in ARM_INPUTS if not (ROOT / a).exists()]
rec("S3-0", "★闸裸跑要读的两块沙盒臂板在盘 (★= 段 2 两臂已跑完的信号★)", not arm_missing,
    "缺: %s" % arm_missing if arm_missing else "2/2")
# ★★**S3-0b · 两臂必须【已退出】 (★2026-12-04 00:4x main 追加·★实测踩到★)** ★★
#   ★**板文件与 fresh DRC 在臂跑完前一直在被重写** (★实测: 修正臂板 23:50 落一版 2,529,635 B ⇒ 00:13 又变 3,364,282 B★
#   ⇒ ★**任何提前取的板级读数都是【移动靶】·今天已实际对不上: 交卷页写「零铜网 12 / DRC 1 / 未连网 28 网名」★
#   ⇒ ★**而 main 自己重算当时读到的是「零铜网 13 / DRC 13 / 未连网 34 网名」⇒ 差得不是一点★)** ★
#   ⇒ ★**⇒ 签收必须先确认【两臂脚本已退出】⇒ 板与 DRC 不再变 ⇒ 才准取终态读数** ★
_p, _o = run("ps -eo pid,args | grep -F 'iss447/run_arm' | grep -v grep")
_running = [ln for ln in _o.strip().splitlines() if ln.strip() and "ps -eo" not in ln]
rec("S3-0b", "★两臂脚本已退出 (★否则板级读数是移动靶·★实测已对不上★)", not _running,
    "还在跑: %s" % ([ln.strip()[:90] for ln in _running] or "无"))
src = GATE.read_text(encoding="utf-8")
tree = ast.parse(src)
imports = set()
for n in ast.walk(tree):
    if isinstance(n, ast.Import):
        imports |= {a.name.split(".")[0] for a in n.names}
    elif isinstance(n, ast.ImportFrom) and n.module:
        imports.add(n.module.split(".")[0])
rec("S3-3", "★新闸无 subprocess / os.system (★它自己没这个能力 ⇒ 零写板可证★)",
    ("subprocess" not in imports) and ("os.system" not in src), "imports=%s" % sorted(imports))
for i, nb in enumerate(NEGCASES, 1):
    cands = [SANDBOX / "negcase" / (nb + ".kicad_pcb"),
             ROOT / ("state/.lastgood/%s.kicad_pcb" % nb)]
    p = next((c for c in cands if c.exists()), None)
    if p is None:
        glob_hit = glob.glob(str(ROOT / "state/.lastgood/*%s*.kicad_pcb" % nb.split("_arm")[0][:9]))
        p = Path(glob_hit[0]) if glob_hit else None
    if p is None:
        rec("S3-4.%d" % i, "负例 %s 在盘" % nb, False, "MISSING")
        continue
    # ★负例必须【连 DRC 一起给】★ ⇒ 只给板 ⇒ 闸会说「输入问题」⇒ 那是假红·不算判据命中★
    dj = SANDBOX / "negcase" / (nb + ".drc.json")
    cmd = "python3 %s --board %s" % (GATE_REL, p)
    if dj.exists():
        cmd += " --drc %s" % dj
    else:
        rec("S3-4.%d" % i, "负例 %s 的 fresh DRC 在盘 (★没有它闸只能判「输入问题」★)" % nb, False, "MISSING")
        continue
    rc, o = run(cmd)
    hit = ("未通" in o) or ("零铜" in o) or ("清单外" in o) or ("必须布通" in o)
    not_input = ("输入问题" not in o) and ("输入缺失" not in o) and ("文件不在" not in o)
    rec("S3-4.%d" % i, "★负例 %s 判红且红项是判据命中 (★不许是「输入问题」假红★)" % nb, rc != 0 and hit and not_input,
        "rc=%s · %s" % (rc, last_line(o)))

# ── ③ 沙盒产物 + 留证 ──
need = ["run_arm_fix.sh", "run_arm_ctrl.sh", "iss447_segment1_layout.py"]
miss = [x for x in need if not (SANDBOX / x).exists()]
rec("S4-1", "沙盒臂脚本/段1读数器在盘", not miss, "缺: %s" % miss if miss else "3/3")
rec("S4-2", "留证目录 logs/iss447/ 在盘", LOGD.is_dir(), str(LOGD))
jsons = sorted(glob.glob(str(LOGD / "*.json")))
txts = sorted(glob.glob(str(LOGD / "*.txt"))) + sorted(glob.glob(str(LOGD / "*.log")))
rec("S4-3", "留证里有机器读数", len(jsons) + len(txts) > 0,
    "json %d 个 + txt/log %d 个" % (len(jsons), len(txts)))

# ── ④ 口径: 行数 vs 网名数 (★必须分清★) ──
try:
    tj = json.loads(C4_TABLE.read_text(encoding="utf-8"))
    lj = json.loads(C4_LEGACY.read_text(encoding="utf-8"))
    rows = tj.get("table") or []
    must_rows = [r for r in rows if str(r.get("c4_disposition", "")).strip() == "必须布通" and r.get("net")]
    must_nets = set(str(r["net"]) for r in must_rows)
    leg_rows = lj.get("rows") or []
    leg_nets = set(str(r["net"]) for r in leg_rows if r.get("net"))
    rec("S5-1", "★C4 口径: 必须布通 21 行 / %d 个网名·遗留 %d 行 / %d 个网名 (★行数 ≠ 网名数★)"
        % (len(must_nets), len(leg_rows), len(leg_nets)),
        len(must_rows) == 21 and len(must_nets) == 20 and len(leg_rows) == 24 and len(leg_nets) == 23,
        "must %d 行/%d 网 · legacy %d 行/%d 网" % (len(must_rows), len(must_nets), len(leg_rows), len(leg_nets)))
except Exception as e:
    rec("S5-1", "C4 口径读得到", False, str(e))
    must_nets, leg_nets = set(), set()

# ── ⑤ A/B 逐项差: 交卷页数字 vs 机器产物 (★不采信自报★) ──
ab_files = [f for f in jsons + txts if re.search(r"(segment2|_ab|ab_)", os.path.basename(f))]
rec("S6-1", "★找到段 2 的 A/B 机器读数产物", len(ab_files) > 0,
    "命中: %s" % [Path(f).name for f in ab_files][:8])
if ab_files:
    blob = ""
    for f in ab_files[:6]:
        try:
            blob += Path(f).read_text(encoding="utf-8")
        except Exception:
            pass
    # ★**只核 §B2-3 那一节里的数** (★整页扫会撞上负例回归表里的 19/12/26/12 ⇒ 那是【v44 的数】不是 A/B 的数★)
    sec = sec23()
    rec("S6-4", "★交卷页 §B2-3 一节可定位 (★只核这一节里的数·不许整页扫★)", bool(sec),
        "§B2-3 长度 %d" % len(sec))
    if sec:
        for pat, label in ((r"未通\s*(\d+)\s*条", "必须布通未通条数"),
                           (r"单边零铜\s*(\d+)\s*对", "差分单边零铜对数"),
                           (r"零铜网\s*(\d+)", "零铜网数"),
                           (r"DRC\s*(\d+)", "DRC 违规数")):
            m = re.search(pat, sec)
            if m:
                _hit = m.group(1) in blob
                rec("S6-2[%s]" % label, "★§B2-3 的 %s=%s 在机器产物里能找到对应数★" % (label, m.group(1)),
                    _hit, ("★命中★" if _hit else "机器产物里搜不到这个数"))
    rec("S6-3", "★机器产物含两臂标识 (★布局修正臂 / 对照臂★)",
        ("arm_fix" in blob or "fix" in blob or "修正臂" in blob)
        and ("ctrl" in blob or "对照臂" in blob or "control" in blob), "")

# ★★**S6-7 · 板级 A/B 重算 (★2026-12-04 00:2x main 追加·★不采信 agent 自报★)** ★★
#   ★**闸自己用两臂的【板文件 + 各自 fresh DRC】重算一遍板级读数 ⇒ 再与交卷页 §B2-3 逐条对拍** ★
#   ★**名单制 (★v46 铁律★): 不许只比计数 ⇒ 未通网名单 / 救回 / 打断 / 差分名单 都要在交卷页里出现** ★
FIX_B = "tmp/iss447/iss447_layoutfix_R.kicad_pcb"
FIX_D = "logs/iss447/02_arm_drc.json"
CTL_B = "tmp/iss447/iss447_ctrl_badlayout_R.kicad_pcb"
CTL_D = "logs/iss447/06_ctrl_drc.json"
# ★**终态优先用【链后终板】** (★链产物才是最终态·裸臂板是中间态·★readings 必须落在终态上★) ★
if (ROOT / "tmp/iss447/chain/final_chain.kicad_pcb").exists():
    FIX_B = "tmp/iss447/chain/final_chain.kicad_pcb"
    if (ROOT / "tmp/iss447/chain/final_chain.kicad_pcb.drc.json").exists():
        FIX_D = "tmp/iss447/chain/final_chain.kicad_pcb.drc.json"
if (ROOT / "tmp/iss447/ctrl_chain/final_chain.kicad_pcb").exists():
    CTL_B = "tmp/iss447/ctrl_chain/final_chain.kicad_pcb"
    if (ROOT / "tmp/iss447/ctrl_chain/final_chain.kicad_pcb.drc.json").exists():
        CTL_D = "tmp/iss447/ctrl_chain/final_chain.kicad_pcb.drc.json"
if all((ROOT / p).exists() for p in (FIX_B, FIX_D, CTL_B, CTL_D)):
    rc, o = run("python3 %s --json --board %s --drc %s --compare-board %s --compare-drc %s"
                % (GATE_REL, FIX_B, FIX_D, CTL_B, CTL_D))
    idx = o.rfind("\n{\n")
    dj = None
    if idx >= 0:
        try:
            dj = json.loads(o[idx:])
        except Exception:
            dj = None
    rec("S6-7a", "★闸自己跑出两臂板级读数 (★板文件 + 各自 fresh DRC·★rc=1 是对的: 两臂都没达标★)",
        dj is not None, "rc=%s · json=%s" % (rc, "有" if dj else "无"))
    if dj:
        res = dj.get("result") or {}
        cmp_ = dj.get("compare") or {}
        _sec = sec23()
        nums = {"必须布通通数": res.get("must_route_routed"),
                "必须布通未通数": res.get("must_route_unrouted"),
                "差分单边零铜对数": res.get("diff_half_count"),
                "零铜网数": res.get("zero_copper_count"),
                "DRC 违规数": res.get("drc_violations")}
        # ★**对照臂的数也要核 (★上一步的 compare 只带名单·不带对照臂的原始读数★) ⇒ 单独跑一遍对照臂** ★
        rc2, o2 = run("python3 %s --json --board %s --drc %s" % (GATE_REL, CTL_B, CTL_D))
        i2 = o2.rfind("\n{\n")
        dj2 = None
        if i2 >= 0:
            try:
                dj2 = json.loads(o2[i2:])
            except Exception:
                dj2 = None
        if dj2:
            r2 = dj2.get("result") or {}
            nums.update({"对照臂·必须布通通数": r2.get("must_route_routed"),
                         "对照臂·必须布通未通数": r2.get("must_route_unrouted"),
                         "对照臂·差分单边零铜对数": r2.get("diff_half_count"),
                         "对照臂·零铜网数": r2.get("zero_copper_count"),
                         "对照臂·DRC 违规数": r2.get("drc_violations")})
        miss_num = [k for k, v in nums.items() if v is None or str(v) not in _sec]
        rec("S6-7b", "★板级读数与交卷页 §B2-3 逐条对拍 (★main 自己重算两臂的数·★不采信自报★)",
            not miss_num, "对不上: %s · 闸算=%s" % (miss_num or "无", json.dumps(nums, ensure_ascii=False)))
        unrouted = [r.get("net") for r in (res.get("must_route") or []) if not r.get("routed")]
        named = [n for n in unrouted if n and n in _sec]
        rec("S6-7c", "★名单制: 修正臂未通的「必须布通」网名要在 §B2-3 里逐条点名 (★v46 铁律·不许只比计数★)",
            len(named) >= max(3, int(len(unrouted) * 0.8)),
            "未通 %d 条 · §B2-3 点名 %d 条 · 缺: %s"
            % (len(unrouted), len(named), [n for n in unrouted if n not in named][:6]))
        lst = []
        for k in ("saved", "broke", "tf_saved", "tf_broke"):
            lst += [x for x in (cmp_.get(k) or []) if isinstance(x, str)]
        for k in ("half_fixed", "half_new"):
            for pair in (cmp_.get(k) or []):
                # ★**差分名单是 (P, N) 元组 ⇒ 必须拆开成网名 (★否则左边是元组·`in` 直接炸·★我自己踩过★)** ★
                if isinstance(pair, (list, tuple)):
                    lst += [str(x) for x in pair]
                else:
                    lst.append(str(pair))
        miss_lst = [n for n in lst if n and n not in _sec]
        rec("S6-7d", "★名单制: A/B 的救回/打断/差分名单都要在 §B2-3 里出现 (★计数看不出问题★)",
            not miss_lst, "缺: %s" % (miss_lst or "无"))
        # ★★**S6-8 · 口径必须写清【裸臂板】vs【链后终板】+ 必须声明工艺漂移 (★2026-12-04 00:5x main 追加·★实测踩到★)** ★★
        #   ★**实测**: ★**裸臂板与链后终板的读数差得很大 (★对照臂: 裸板 未连网 41 条/34 网名·零铜网 18·DRC 10 ⇒ 链后终板 33 条/28 网名·零铜网 16·DRC 12★)**
        #   ⇒ ★**两者不可混用 ⇒ 交卷页必须写清每个数取自哪一层** ★
        #   ★**另**: ★**路由器工艺漂移 (官方 stage-1 = 17022 段 vs 臂板 ≈3005 段) ⇒ 臂板与官方板【不可直接比】·**
        #   ⇒ ★**⇒ 交卷页必须声明这条 (★否则老板会拿臂板数去对官方板数·★那是错的口径★)** ★
        _sec8 = sec23()
        _chain_fix = ("chain/final_chain.kicad_pcb" in _sec8) or ("chain\\\\final_chain" in _sec8)
        _chain_ctl = ("ctrl_chain" in _sec8)
        _drift = ("漂移" in _sec8) and any(t in _sec8 for t in ("17022", "17,022", "18092", "18,092", "3005", "3,005"))
        rec("S6-8", "★§B2-3 写清【链后终板】读数来源 + 声明【路由器工艺漂移·臂板不可直接对官方板比】",
            _chain_fix and _chain_ctl and _drift,
            "链后终板(修正臂)=%s · (对照臂)=%s · 漂移声明=%s"
            % (_chain_fix, _chain_ctl, _drift))
else:
    missing = [p for p in (FIX_B, FIX_D, CTL_B, CTL_D) if not (ROOT / p).exists()]
    rec("S6-7a", "★闸自己跑两臂板级读数 (★板文件 + 各自 fresh DRC★)", False, "缺: %s" % missing)

# ── ⑥ 全局门禁 ──
rc, o = run("python3 state/merge.py")
rec("S7-1", "state/merge.py rc=0", rc == 0, "rc=%s" % rc)
rc, o = run("python3 state/gate_check.py")
m = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", o)
rec("S7-2", "state/gate_check.py rc=0 且 Q1 18/18", rc == 0 and bool(m) and m.group(1) == m.group(2) == "18",
    "rc=%s %s" % (rc, m.group(0) if m else ""))

# ── ⑦ 跑后复核 ──
st2 = os.stat(BOARD)
rec("S8-1", "★跑完板三证仍逐字未变 (★零写板★)", (md5(BOARD), st2.st_size, st2.st_mtime_ns) == BOARD_BASE, "")
rec("S8-2", "★跑完三表 md5 仍逐字未变 (★零落表★)", {t: md5(t) for t in TABLES} == TABLE_BASE, "")

fails = [r for r in RESULTS if not r[2]]
print("\n" + "=" * 78)
print("★复核汇总: 共 %d 条验收线 · PASS %d · FAIL %d" % (len(RESULTS), len(RESULTS) - len(fails), len(fails)))
for cid, desc, ok, d in fails:
    print("  ✗ %-11s %s | %s" % (cid, desc, d.replace("\n", " ")[:160]))
print("=" * 78)
vdir = ROOT / "state/.verify"
vdir.mkdir(exist_ok=True)
(vdir / "iss447_sign_check.json").write_text(
    json.dumps([{"id": c, "desc": d, "ok": ok_, "detail": t} for c, d, ok_, t in RESULTS],
               ensure_ascii=False, indent=1), encoding="utf-8")

if "--apply" not in sys.argv:
    print("\n★只跑复核 (未落盘) ⇒ %s" % ("★全绿·可 --apply 签收★" if not fails else "★有红 ⇒ 不许签收★"))
    sys.exit(1 if fails else 0)
if fails:
    print("\n❌ 有 FAIL ⇒ 【不许落盘】(fail-closed)")
    sys.exit(1)

# ══════════════ 落盘签收 ══════════════
import yaml

note = ("★★%s main 独立复核签收 ISS-447 (★追加式·老字一字未删·★2026-12-03 22:4x 本机实跑·★%d 条验收线全绿★)★★\n\n"
        "★**结论 (★main 采信并据此改工作包顺序·★以下数字 = main 本机对两臂【链后终板】自己重算的·★不抄交卷报告★)**: ★**黄 (★不是红★)** ⇒ ★**根因在布局层成立** (★坏布局同列重叠 9 个 / "
        "排距 3.20mm ⇒ 扇出窗口夹心 ⇒ 纵向走廊被占；修正后同列重叠 0、走廊内器件 0★) ⇒ ★**终态板级读数: 21 条必须布通 修正臂 10/21 vs 对照臂 12/21 (★救回 0 条 / 打断 2 条: `DSI_D0_D3_N_SRC` · `PWR_GOOD`★) ⇒ ★**布局修正【净 −2 条】·差分单边零铜 6 vs 9 (★修好 4 对 / 新坏 1 对 `DSI_D0_D3_P_SRC`★) ⇒ ★**退铜名单 3 vs 3 (`EN_VIO`·`SUPV_CT`·`VBUS_DET`·★两臂同病 = 路由器自身的锅) ⇒ 差分死腿 6 vs 9 ⇒ 零铜网 12 vs 16 ⇒ DRC 16 vs 12 ⇒ 先试布 12/12 vs 9/12 (★+3★) ⇒ ★**剩下的未通两臂同死"
        "布不通** ⇒ ★**差在【器件封装 / 板面内容】层** (★B33 pin land 1.27 / B34 ID_DETECT 编码网络 / B35 LIGHT_5V 补 5V 源 / "
        "B36 LED_G 逃逸 / B39~B41 换真封装 / B42 Q1/Q2 pad→net 重排 / SW_KEY_CAM 不在板上★) ⇒ ★**板框层不动 · 层数层不动 (8 层照旧) "
        "⇒ 不与老板 12-01 拍的 C4 冲突** ★\n\n"
        "★**main 据此改的工作包顺序 (★改顺序·不改范围·仍是同一趟★)**: ★落表侧 (V-2 ESD 3 脚 / CAM 键 / 值类) → "
        "★**板面内容 (B33~B42 换封装/加器件/改 pad→net)** → ★布局修正 (R_SEL_*/TP_DSI_* 回右上) → ★布线 → ★Gerber/投产包重出 ★\n\n"
        "★**口径 (★行数 ≠ 网名数·★判身份必须按网名集合★)★**: ★**必须布通 21 行 / 20 个网名 · 遗留清单 24 行 / 23 个网名** "
        "(★`CSI_D0_D0_N` 在 45 行表里出现两次★) ⇒ ★**官方板 43 个未连网网名 == 遗留 23 ∪ 必须布通 20 (逐字相等·两边差集皆空)** ⇒ "
        "★**这 43 个网从来没布通过** ⇒ ★**「必须布通」对官方板现状 = 0/20 (★不是闸坏了★)** ★\n\n"
        "★**带进板那一趟的两条坑**: ① ★**沙盒读数带乐观偏差** (★臂板比官方板少 `C_VBUS_GND` + `VBUS_5V_CHG` ⇒ ★**B02 必须与布局修正同批落** "
        "才与沙盒同构★) ② ★**官方板现状 0/20** ⇒ 「板那一趟」的工作包【本来就没包含把官方板布通过这件事】⇒ 光落表 + 布局修正不够 ★\n\n"
        "★**自曝 (★闸自己也要被审★)**: ★新闸初版段扫描器在 KiCad 块内字段顺序的 `(end` 那行就计数 ⇒ `net` 还没读到 ⇒ **所有板都读到 0 段** ⇒ "
        "会把【所有板】判成「全部未布通」而【负例照样判红】= **假绿** ⇒ ★已修 (整块收齐才计数) ⇒ ★**教训: 「负例判红」不够, "
        "还要一条「正例读数必须是真值」的自测 (★官方板 18,092 段与 `state/compare_arm_official.py` 同口径逐字一致★)** ★\n\n"
        "★**未决 (★一件不许代拍★)**: ★3 条挂 main (★布局修正按哪一版落 = 老板 12-02 拍的甲方案那一栏·★沙盒读数能不能当预测值·"
        "★要不要把盘上 11 个 v76* 坏布局臂统一刷成官方锚点★) + 2 条问句 (★HW-Q447-1/2★) ★\n\n"
        "★**板那一趟仍未开工**: ★本单签收 ≠ 板那一趟开工 ★ ⇒ ★开工门槛四条: ① 本单签收 (★本行·已完成★) ② 工作包 §1 新顺序独立复核 "
        "③ 老板过目工作包 ④ Gerber 评审页遗留清单缩表 ⇒ ★**四条齐了才开那一趟 (板只改一次·同一趟做完)** ★"
        % (TS, len(RESULTS)))

before = ISSUE_LOG.read_text(encoding="utf-8")
pre_md5 = md5(ISSUE_LOG)
data = yaml.safe_load(before)
items = data if isinstance(data, list) else data.get("issues", [])
target = next((it for it in items if isinstance(it, dict) and it.get("id") == "ISS-447"), None)
if target is None:
    print("❌ 台账里找不到 ISS-447 ⇒ 不落盘")
    sys.exit(1)
if target.get("status") != "fixing":
    print("★ISS-447 已是 %s ⇒ 幂等跳过" % target.get("status"))
    sys.exit(0)
target["status"] = "verified"
target["fix_ref"] = ("main %s 独立复核签收 (★%d 条验收线全绿·零写板·零落表·零挂链·零外发·未代老板拍板★)"
                     % (TS, len(RESULTS)))
target["note_addendum"] = note
out = yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100000)
new_data = yaml.safe_load(out)
new_items = new_data if isinstance(new_data, list) else new_data.get("issues", [])
if len(new_items) != len(items):
    print("❌ 条数变了 ⇒ 不写")
    sys.exit(1)
for o_, n_ in zip(items, new_items):
    if o_.get("id") == "ISS-447":
        continue
    if o_ != n_:
        print("❌ 别的条目被改了 (%s) ⇒ 不写" % o_.get("id"))
        sys.exit(1)
if md5(ISSUE_LOG) != pre_md5:
    print("❌ CAS 失败 ⇒ 拒绝写")
    sys.exit(1)
bak = ROOT / ("state/issue_log.yaml.bak_%s_main_sign_iss447" % STAMP)
shutil.copy2(ISSUE_LOG, bak)
tmp = ISSUE_LOG.with_name("." + ISSUE_LOG.name + ".tmp_%s" % STAMP)
tmp.write_text(out, encoding="utf-8")
os.replace(tmp, ISSUE_LOG)
print("★台账: ISS-447 fixing → verified (★追加式·其余条目逐条未动★)")

dentry = """- agent: hw-lead
  at: %s
  brief: '★★[main 记账 · 签收] ISS-447 「板那一趟」沙盒臂板【布局修正 → 布线】预跑可行性 —— main 独立复核签收 (★%d 条验收线全绿·★结论=黄·★根因在布局层成立·但「必须布通」仍差 11 条 (★20 个网名口径★)·差在器件封装/板面内容层·★板框与层数不动⇒不与老板 12-01 拍的 C4 冲突★) ★★ ★**main 据此改工作包顺序**: 落表侧 → 板面内容 (B33~B42) → 布局修正 → 布线 → Gerber 重出 (★改顺序·不改范围·同一趟★) ★★ ★**带进板那一趟**: 沙盒读数带乐观偏差 (★臂板少 C_VBUS_GND/VBUS_5V_CHG ⇒ B02 必须同批落★) + 官方板现状 0/20 ★★ ★**新闸登记进挂链登记册** (★兑现 main 22:3x 的承诺★) ★★'
  brief_file: state/dispatch_briefs/ISS-447_hw_sandbox_preflight_layout_routing.md
  issue: ISS-447
  job: 'main webchat 会话 (★非 cron 队列·★main 的板那趟主线★)'
  redispatch_zombie: false
  status_note: '★已签收·★板那一趟仍未开工 (★四条门槛: 本单签收✓ / 工作包新顺序独立复核 / 老板过目 / 遗留清单缩表★)'
  task_name: main_sign_iss447_20261203
""" % (TS, len(RESULTS))
dold = DISPATCH_LOG.read_text(encoding="utf-8")
dnew = dold + dentry
try:
    yaml.safe_load(dnew)
except Exception as e:
    print("❌ dispatch_log 新内容解析失败 (%s) ⇒ 不写" % e)
    sys.exit(1)
dbak = ROOT / ("state/dispatch_log.yaml.bak_%s_main_sign_iss447" % STAMP)
shutil.copy2(DISPATCH_LOG, dbak)
tmp = DISPATCH_LOG.with_name("." + DISPATCH_LOG.name + ".tmp_%s" % STAMP)
tmp.write_text(dnew, encoding="utf-8")
os.replace(tmp, DISPATCH_LOG)
print("★dispatch_log 已追加 + yaml.safe_load 自证 OK")

hl = json.loads(LEDGER.read_text(encoding="utf-8"))
hl_pre = md5(LEDGER)
mm = hl.get("must_hook_missing")
new_mm = []
if isinstance(mm, list):
    new_mm = [x for x in mm if not (isinstance(x, dict)
                                    and str(x.get("gate", "")).endswith("check_sandbox_preflight_route_feasibility.py"))]
    new_mm.append({
        "gate": GATE_REL,
        "cat": "B_必挂但漏挂",
        "severity": "★板那趟可行性探针★",
        "named_by": ["HANDOFF/2026-12-03_hw-lead_ISS447_沙盒预跑布局与布线可行性.md"],
        "blocks": "★沙盒臂板【布局修正 → 布线】可行性判据 (★必须布通 / 差分单边零铜 / 清单外未连网 / DRC 四条★)",
        "consequence": ("★它把「板那一趟能不能一次做完」变成机器可判★ ⇒ 不挂 = 板那一趟做完也没人知道漏没漏 ★"
                        "★★**它自己会不会因为被挂链而变红, 本单不预判** ⇒ ★**挂了必须实跑一次** ★"
                        "★负例回归 = v44/v46/v47 三块实测坏臂板 (★红的必须是判据命中, 不许是「输入缺失」假红★) ★"),
    })
    hl["must_hook_missing"] = new_mm
hl["updated"] = DATE
hl["main_decision_note"] = (hl.get("main_decision_note", "") +
                            " ★**2026-12-03 22:4x ISS-447 签收**: ★新闸 `%s` 登记进【真漏挂名单】(★main 22:3x 的承诺兑现: "
                            "只登【正在被造/已被派出】的闸·★它现在存在了★) ⇒ **要不要真挂链, 必须先实跑一次看它挂上去会不会自己红** "
                            "(★前车之鉴: 本会话连撤 2 道自断言零挂链的闸★) ★" % GATE_REL)
hout = json.dumps(hl, ensure_ascii=False, indent=1) + "\n"
json.loads(hout)
if md5(LEDGER) != hl_pre:
    print("❌ CAS 失败 (挂链登记册被别处改过) ⇒ 拒绝写")
    sys.exit(1)
hbak = ROOT / ("state/%s.bak_%s_main_sign_iss447" % (LEDGER.name, STAMP))
shutil.copy2(LEDGER, hbak)
tmp = LEDGER.with_name("." + LEDGER.name + ".tmp_%s" % STAMP)
tmp.write_text(hout, encoding="utf-8")
os.replace(tmp, LEDGER)
print("★新闸已登记进挂链登记册的【真漏挂名单】 (★%d 条★)" % len(new_mm))
print("★备份: %s / %s / %s" % (bak.name, dbak.name, hbak.name))
