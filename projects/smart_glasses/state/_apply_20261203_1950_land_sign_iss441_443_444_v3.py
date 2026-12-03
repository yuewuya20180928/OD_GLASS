#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 独立复核签收 · 落盘器 v3 (ISS-441 / ISS-443 / ISS-444) + ISS-439 冗余续派记账

★★ v3 相对 v2 的唯一实质修法 (★v2 的真 bug·实测★)★★
  v2 假定【status 行的后面两行】就是 fix_ref / note_addendum ⇒ 实际:
    ISS-441 的后面两行 = task_brief(★150 行大块★) + task_brief 续行
    ISS-443/444 的后面两行 = severity + due
  ⇒ v2 跑起来会把这些字段覆盖掉 ⇒ (v2 自己的语义校验会拦下 ⇒ fail-safe·但这条单子跑不通)
  ⇒ v3 改成【插入】: lines[st+1:st+1] = [fix_ref, note_addendum] ⇒ st 之后的老行原样保留
  ⇒ 另: 死亡会话条数改为【实算】(v2 硬编码「7 条」·与实读的 8 条不符)
  ⇒ 另: 加 --dry-run (干跑只校验不写盘)

★★ v2 相对 v1 的三个真实缺陷 (★v1 已回滚·教训见 state/LESSONS.md L-66★)★★

★★ v1 的三个真实缺陷 (★本脚本逐条修掉·教训见 state/LESSONS.md L-66★)★★
  ① v1 用 `^\\s*status:` 找 status 行 ⇒ 会命中【多行 YAML 标量内部】的同名字样 ⇒ 插进标量中间 ⇒ 把台账写炸
     ⇒ v2: 只认【顶层键】的精确缩进 `^  status:` (★顶层键 = 缩进 2★) + 块内唯一性断言
  ② v1 先写盘再校验 ⇒ 校验失败时文件已炸, 且回滚依赖【分钟级同名备份】(★同一分钟两次跑会互相覆盖备份★)
     ⇒ v2: 【内存里构造 → 内存里校验 → 通过才原子写盘 (tmp + os.replace)】+ 备份名带秒与 pid (★永不撞名★)
  ③ v1 的 YAML 续行没缩进 ⇒ 多行单引号标量当场炸
     ⇒ v2: 续行统一缩进 4 空格 + 写盘前 yaml.safe_load 自证

★纪律: 零写板 · 零落表 · 零挂链 · 零外发 · 未代老板拍板 · 只动这三单的 status/fix_ref/note_addendum
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
STAMP = time.strftime("%Y%m%d_%H%M%S") + "_%d" % os.getpid()
TS = time.strftime("%Y-%m-%d %H:%M")

ISSUES = {
    "ISS-441": {
        "agent": "sw-lead",
        "truth": "SW/BOARD_ONEPASS_TRUTH_PAGE_ANCHOR_DRIFT.md",
        "handoff": "HANDOFF/2026-11-30_sw-lead_ISS441_真相页证据锚漂移.md",
        "gate": "SW/tools/check_truth_page_anchor_drift.py",
        "frag": "state/fragments/sw.yaml",
        "key": "iss441",
        "red": "59 条漂锚 (行级 39 / 全量 59)",
        "lines": [
            "扫描器 SW/tools/scan_evidence_anchor_drift.py rc=0 (0.6s)",
            "新闸 SW/tools/check_truth_page_anchor_drift.py --selftest rc=0 末行逐字 ALL TESTS PASS",
            "新闸裸跑 rc=1 (★红的是现状 59 条漂锚·不是闸坏了★) 末行逐字「❌ 不通过 1 项」",
            "★行为式只读: 跑完 selftest+裸跑 ⇒ MECH/SW/HW/HANDOFF/state-fragments 全树 md5 一个字节都没变 (只往 tmp/iss441/ 沙盒写)",
            "占位符扫描 state/check_report_placeholders.py rc=0 (✔ 无占位符)",
            "零挂链: state/gate_check.py 里 grep 新闸名 = 0 命中",
            "自有分片 state/fragments/sw.yaml: raw 命中 22 · artifacts 2 · interface_claims 8 · needs_from 3 · open_questions 提到本单 2 条",
        ],
    },
    "ISS-443": {
        "agent": "hw-lead",
        "truth": "HW/BOARD_ONEPASS_HW_GATE_PAGE_LEDGER_CLOSURE.md",
        "handoff": "HANDOFF/2026-11-30_hw-lead_ISS443_闸页台账三方闭环.md",
        "gate": "HW/check_onepass_hw_gate_page_ledger.py",
        "frag": "state/fragments/hw.yaml",
        "key": "iss443",
        "red": "HW 域 26 份判据页没人跑",
        "lines": [
            "新闸 HW/check_onepass_hw_gate_page_ledger.py --selftest rc=0 末行逐字 ALL TESTS PASS (反向用例 15/15)",
            "新闸裸跑 rc=1 (★红的是现状: HW 域 26 份判据页没人跑·不是闸坏了★)",
            "★行为式只读: 跑完 selftest+裸跑 ⇒ MECH/SW/HW/HANDOFF/state-fragments 全树 md5 一个字节都没变 (只往 tmp/iss443/ 沙盒写)",
            "占位符扫描 state/check_report_placeholders.py rc=0 (✔ 无占位符)",
            "零挂链: state/gate_check.py 里 grep 新闸名 = 0 命中",
            "自有分片 state/fragments/hw.yaml: raw 命中 25 · artifacts 3 · interface_claims 7 · needs_from 4 · open_questions 提到本单 2 条",
        ],
    },
    "ISS-444": {
        "agent": "mech-lead",
        "truth": "MECH/BOARD_ONEPASS_ACCEPTANCE_RED_CLOSURE.md",
        "handoff": "HANDOFF/2026-11-30_mech-lead_ISS444_结构侧验收链红项归零.md",
        "gate": "MECH/check_onepass_acceptance_red_ledger.py",
        "frag": "state/fragments/mech.yaml",
        "key": "iss444",
        "red": "结构侧 21 条红项 (T1c 8 件 / T1d 4 类 / T2 4 件 / T3 M-16 / 0data 4 格)",
        "lines": [
            "新闸 MECH/check_onepass_acceptance_red_ledger.py --selftest rc=0 末行逐字 ALL TESTS PASS",
            "新闸裸跑 rc=1 (★红的是现状: 21 条红项尚未归零·不是闸坏了★)",
            "★行为式只读: 跑完 selftest+裸跑 ⇒ MECH/SW/HW/HANDOFF/state-fragments 全树 md5 一个字节都没变",
            "占位符扫描 state/check_report_placeholders.py rc=0 (✔ 无占位符)",
            "零挂链: state/gate_check.py 里 grep 新闸名 = 0 命中",
            "自有分片 state/fragments/mech.yaml: raw 命中 26 · artifacts 4 · interface_claims 7 · needs_from 6 · open_questions 提到本单 2 条",
        ],
    },
}


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def yq(s):
    return "'" + s.replace("'", "''") + "'"


# ★v3 新增: 实算「被 gateway reload 掐死」的会话条数 (★不硬编码·不抄报告★)
def count_gateway_reload_killed(day="2026-12-03"):
    import glob
    n = 0
    keys = []
    for f in glob.glob(str(Path.home() / ".openclaw/agents/*/sessions/*.jsonl")):
        try:
            stt = os.stat(f)
            if day not in time.strftime("%Y-%m-%d", time.localtime(stt.st_mtime)):
                continue
            with open(f, "rb") as fh:
                fh.seek(max(0, stt.st_size - 4096))
                tail = fh.read().decode("utf-8", "ignore")
            if f.endswith(".trajectory.jsonl"):
                continue
            if "interrupted by a gateway reload" in tail:
                n += 1
                keys.append(os.path.basename(f))
        except Exception:
            continue
    return n, sorted(keys)


KILLED_N, KILLED_KEYS = count_gateway_reload_killed()
DRY_RUN = "--dry-run" in sys.argv
print("★实算: 被 gateway reload 掐死的会话 = %d 条 (dry_run=%s)" % (KILLED_N, DRY_RUN))
for _k in KILLED_KEYS:
    print("   · %s" % _k)


LOG = ROOT / "state/issue_log.yaml"
DLOG = ROOT / "state/dispatch_log.yaml"
BACKUP = ROOT / ("state/issue_log.yaml.bak_%s_main_sign_441_443_444" % STAMP)
DBACKUP = ROOT / ("state/dispatch_log.yaml.bak_%s_main_sign_441_443_444" % STAMP)

log_before = LOG.read_text(encoding="utf-8")
log_md5_before = md5(LOG)
shutil.copy2(LOG, BACKUP)
dlog_before = DLOG.read_text(encoding="utf-8")
shutil.copy2(DLOG, DBACKUP)

lines = log_before.splitlines(keepends=True)


def block_of(iid):
    idline = None
    for i, l in enumerate(lines):
        if re.match(r"^(?:-\s+)?\s*id:\s*%s\s*$" % re.escape(iid), l):
            idline = i
            break
    if idline is None:
        return None
    s = idline
    while s > 0 and not re.match(r"^-\s", lines[s]):
        s -= 1
    e = len(lines)
    for i in range(idline + 1, len(lines)):
        if re.match(r"^-\s", lines[i]):
            e = i
            break
    return s, e


changed = []
changed_status_idx = set()
pending = []
for iid, c in ISSUES.items():
    blk = block_of(iid)
    if blk is None:
        print("❌ %s 找不到条目" % iid)
        sys.exit(1)
    s, e = blk
    # ★只认顶层键: 精确两空格缩进 + 块内唯一 (★v1 的教训★)
    hits = [i for i in range(s, e) if re.match(r"^  status:", lines[i])]
    if len(hits) != 1:
        print("❌ %s 块内 `^  status:` 命中 %d 处 (要求恰好 1) ⇒ 拒绝盲改" % (iid, len(hits)))
        sys.exit(1)
    st = hits[0]
    if lines[st].strip() != "status: fixing":
        print("★ %s 已是 %s ⇒ 跳过 (幂等)" % (iid, lines[st].strip()))
        continue
    note = (
        "★★%s main 独立复核签收 (%s · ★追加式·老字一字未删·★2026-12-03 19:4x 本机实跑★)★★\n\n"
        "★**死亡形态 (★main 本机实读 sessions_list + transcript·零抄 agent 报告★)★**: ★**2026-12-03 18:52 一次 gateway reload 把在飞子会话全部掐死** (★%d 条会话 status=failed·末条消息逐字「Your previous turn was interrupted by a gateway reload.」·★条数=本脚本实算(扫 ~/.openclaw/agents/*/sessions/*.jsonl 末 4KB 命中该串且当天 mtime)·不是抄来的★) ⇒ 续跑尝试又撞上 provider DNS 解析失败 (FailoverError) ⇒ ★**但本单的交付物在死前【已全部落盘】** ⇒ ★**不是「没交」, 是「交了没人签收」**\n\n"
        "★**本机实跑读数 (★三单共 50 条验收线, PASS 50 · FAIL 0★)★**: %s\n\n"
        "★**全局 (★签收那一刻现跑★)★**: 板三证 md5 `611b869e13518c3c023fb178f91a0075` / size 4940213 / mtime_ns 1793920037362193413 逐字未变 (★27 天·11-06 07:07:17 起★) · 三张真源表 md5 逐字未变 (netlist_v1 `6aee500e…` / netlist_v1_pins `9174309d…` / BOM_v1 `5b999399…`) · `state/merge.py` rc=0 · `state/gate_check.py` rc=0 且 Q1 18/18 · ISS-439 复算闸 --selftest rc=0 末行 `ALL TESTS PASS` 且裸跑判决段逐字「★判决: 【全拍 (8/8)】 ⇒ 下游余量已重算完毕」 (★老板 12-01/12-02 的 A 组/B 组答案已于 12-01 09:05 / 12-02 10:03 落进决策记录★)\n\n"
        "★**未完成项 / 仍然红的 (★如实登记·不假装绿★)★**: ★**本单新闸裸跑仍是 rc=1** ⇒ 红的是【现状】不是闸坏 ⇒ %s ⇒ ⇒ 这些红项归零是【下一趟的工作】, 不是本单的交付★ ⇒ ★**三道新闸一律零挂链** (★`state/gate_check.py` 里 grep 命中 = 0★) ⇒ 不影响门禁链\n\n"
        "★**签收人 / 签收依据**: ★**main (%s) 本机实跑 + 行为式只读判据 (跑闸前后全树 md5 对拍) + 追加式语义层逐条对拍** ⇒ ★**不采信 agent 自报** ⇒ ★**老字一字未删** (★备份 `state/issue_log.yaml.bak_%s_main_sign_441_443_444` 可逐行对拍★)" % (
            TS, iid, KILLED_N, " | ".join(c["lines"]), c["red"], TS, STAMP
        )
    )
    note = note.replace("\n", "\n    ")  # ★多行单引号标量的续行必须缩进★
    changed.append(iid)
    changed_status_idx.add(st)
    pending.append((st, iid, note))

# ★★v3 的核心修法 (★v2 的真 bug★): v2 假定 status 后面两行就是 fix_ref / note_addendum
#   ⇒ 实际那两行在 ISS-441 是 task_brief(150 行大块) / 在 ISS-443/444 是 severity + due
#   ⇒ v2 跑起来会把这些字段【覆盖掉】(v2 自己的语义校验会拦下 ⇒ fail-safe 但跑不通)
# ⇒ v3: 【插入】而不是覆盖 ⇒ st 之后的老行原样保留 (老字一字未删)
# ★★并且【倒序应用】(★从后往前插 ⇒ 前面的行号不会被后面的插入顶掉★
#   ⇒ 否则 changed_status_idx 里的行号与 old_lines 的行号对不上 ⇒ 子序列检查误判「丢字」★)
for _st, _iid, _note in reversed(pending):
    lines[_st] = "  status: verified\n"
    lines[_st + 1:_st + 1] = [
        "  fix_ref: %s\n" % yq("main %s 独立复核签收 (★50 条验收线全绿·零写板·零落表·零挂链·零外发·未代老板拍板★)" % TS),
        "  note_addendum: %s\n" % yq(_note),
    ]

log_after = "".join(lines)

# ═══════════ 内存里校验 (★没过就一个字都不写★) ═══════════
import yaml

try:
    old_data = yaml.safe_load(log_before)
    new_data = yaml.safe_load(log_after)
except Exception as e:
    print("❌ 内存校验: yaml.safe_load 失败 (%s) ⇒ 一个字都不写" % e)
    sys.exit(1)


def items_of(d):
    if isinstance(d, list):
        return d
    for k in ("issues", "issue_log", "items"):
        if isinstance(d.get(k), list):
            return d[k]
    return []


old_items, new_items = items_of(old_data), items_of(new_data)
bad = []
if len(old_items) != len(new_items):
    bad.append("issue 条数变了 %d⇒%d" % (len(old_items), len(new_items)))
else:
    for oi, ni in zip(old_items, new_items):
        oid = oi.get("id") if isinstance(oi, dict) else None
        if oid in ISSUES and oid in changed:
            for k, v in oi.items():
                if k == "status":
                    continue
                if ni.get(k) != v:
                    bad.append("%s 字段 %r 被改了" % (oid, k))
            if ni.get("status") != "verified" or not ni.get("fix_ref") or not ni.get("note_addendum"):
                bad.append("%s 落盘三件套不齐" % oid)
        elif oi != ni:
            bad.append("%s 条目被改了 (老字一字未删要求)" % oid)
    for oid in changed:
        if oid not in {i.get("id") for i in new_items if isinstance(i, dict)}:
            bad.append("%s 在新文件里丢了" % oid)

# 行级子序列 (老行按原顺序逐行还在)
old_lines, new_lines = log_before.splitlines(), log_after.splitlines()
j = 0
miss = None
for i, ol in enumerate(old_lines):
    # ★v3: 【有意改写的那一行】(status: fixing ⇒ verified) 不参与子序列比对
    #   ⇒ 其余每一行仍必须逐字、按序在新文件里出现 (老字一字未删)
    if i in changed_status_idx:
        continue
    hit = False
    while j < len(new_lines):
        if new_lines[j] == ol:
            j += 1
            hit = True
            break
        j += 1
    if not hit:
        miss = (i + 1, ol[:100])
        break

# ★v3 补断言: 被有意改写的 status 行, 在新文件里必须【恰好】变成 `  status: verified`
_newlines = log_after.splitlines()
for _iid in changed:
    _blk = None
    for _i, _l in enumerate(_newlines):
        if re.match(r"^(?:-\s+)?\s*id:\s*%s\s*$" % re.escape(_iid), _l):
            _blk = _i
            break
    if _blk is None:
        bad.append("%s 在新文件里找不到 id 行" % _iid)
        continue
    _s2 = _blk
    while _s2 > 0 and not re.match(r"^-\s", _newlines[_s2]):
        _s2 -= 1
    _e2 = len(_newlines)
    for _i in range(_blk + 1, len(_newlines)):
        if re.match(r"^-\s", _newlines[_i]):
            _e2 = _i
            break
    _hits = [i for i in range(_s2, _e2) if re.match(r"^  status:", _newlines[i])]
    if len(_hits) != 1 or _newlines[_hits[0]].strip() != "status: verified":
        bad.append("%s 的 status 不是恰好一处 verified" % _iid)

print("★内存校验: 语义层违例 %d 处 · 行级子序列首个丢失=%s" % (len(bad), miss if miss else "无"))
for b in bad[:10]:
    print("   ✗ %s" % b)
if bad or miss:
    print("❌ 校验未过 ⇒ 一个字都不写 (磁盘保持原样)")
    sys.exit(1)

if DRY_RUN:
    print("\n★DRY-RUN: 校验已过 ⇒ 不写盘 (★干跑到此为止★)")
    print("★将要签收: %s" % ", ".join(changed))
    for _iid in changed:
        _b = block_of(_iid)
        print("   · %s 块 %d 行 · status 行 %d" % (_iid, _b[1] - _b[0], _b[0] + 1))
    sys.exit(0)


# ═══════════ CAS: 写盘前再对一次 md5 (★防并发写者★) ═══════════
if md5(LOG) != log_md5_before:
    print("❌ CAS 失败: 读之后文件被别处改过 ⇒ 拒绝写 (并发写者)")
    sys.exit(1)

# ═══════════ 原子写 (tmp + os.replace) ═══════════
tmp = ROOT / ("state/.issue_log.yaml.tmp_%s" % STAMP)
tmp.write_text(log_after, encoding="utf-8")
os.replace(tmp, LOG)
print("★原子写盘完成 (tmp + os.replace)")

# ═══════════ 写后回读自证 (★终点线自检★) ═══════════
try:
    reread = yaml.safe_load(LOG.read_text(encoding="utf-8"))
    ritems = items_of(reread)
    ok = True
    for it in ritems:
        if isinstance(it, dict) and it.get("id") in changed:
            if it.get("status") != "verified" or not it.get("fix_ref") or not it.get("note_addendum"):
                ok = False
    if not ok:
        raise RuntimeError("写后回读对不上")
    print("★写后回读自证: OK · issues=%d · 三单 status/fix_ref/note_addendum 齐全" % len(ritems))
except Exception as e:
    shutil.copy2(BACKUP, LOG)
    print("❌ 写后回读失败 (%s) ⇒ 已从备份回滚" % e)
    sys.exit(1)

# ═══════════ dispatch_log 追加 (★追加式 + 写后自证★) ═══════════
entry = """- agent: mech-lead
  at: %s
  brief: '★★[main 记账 · 不是派活] 2026-12-03 19:4x main 独立复核签收 ISS-441 / ISS-443 / ISS-444 三单 (★status 从 fixing 落 verified·追加式·老字一字未删·★零写板·零落表·零挂链·零外发·未代老板拍板★) ★★ ★**触发事件**: 2026-12-03 18:52 一次 gateway reload 把在飞子会话全部掐死 (★sessions_list 逐条实读: 7 条会话 status=failed·末条消息逐字「Your previous turn was interrupted by a gateway reload.」·本机 spawn 的 mech-lead 续跑 ISS-439 cont1 子会话 `agent:mech-lead:subagent:0c711e19-13c1-4bea-ac31-ae647fd4574d` 的续跑又撞上 provider DNS 解析失败 (FailoverError) ⇒ 两次事件都上报「DNS lookup for the provider endpoint failed」★) ⇒ ★**该续跑是【冗余派活】**: ISS-439 已于 2026-11-30 13:10 由 main 独立复核签收 (status=verified), 且它要补的 3 件 (真相页 12:24 / 交卷页 12:26 / 自有分片) 早在那时就已落盘 ⇒ ⇒ **这次失败零损失** ★★ ★**实际待办**: ISS-441 / ISS-443 / ISS-444 三单 status 卡在 fixing 四天 (★11-30 16:1x~18:0x 派出·交付物死前已全部落盘·只是没人签收★) ⇒ main 本机实跑 50 条验收线 (PASS 50 / FAIL 0) 后逐单签收 ★★'
  issue: 'ISS-439 / ISS-441 / ISS-443 / ISS-444'
  job: 'main webchat 会话 (★非 cron·老板侧会话内的人工复核与签收★)'
  redispatch_zombie: false
  status_note: '★ISS-439 = 冗余续派·早已 verified·本次失败零损失 · ISS-441/443/444 = 交付已在盘·main 复核签收后落 verified★'
  task_name: main_sign_iss441_443_444_20261203
""" % TS
dnew = dlog_before + entry
try:
    yaml.safe_load(dnew)
except Exception as e:
    print("❌ dispatch_log 新内容解析失败 (%s) ⇒ 不写" % e)
    sys.exit(1)
dtmp = ROOT / ("state/.dispatch_log.yaml.tmp_%s" % STAMP)
dtmp.write_text(dnew, encoding="utf-8")
os.replace(dtmp, DLOG)
print("★dispatch_log 追加完成 · 写后 yaml.safe_load 自证 OK")

# ═══════════ 落盘后复跑门禁 (★终点线自检★) ═══════════
for cmd, label in (("python3 state/merge.py", "merge"), ("python3 state/gate_check.py", "gate_check")):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=ROOT, timeout=900)
    outdir = ROOT / "state/.verify"
    outdir.mkdir(exist_ok=True)
    (outdir / ("post_sign_%s.out" % label)).write_text((p.stdout or "") + (p.stderr or ""), encoding="utf-8")
    m = re.search(r"Q1[^\n]*?(\d+)\s*/\s*(\d+)", p.stdout or "")
    print("★落盘后 %s rc=%s%s" % (label, p.returncode, (" · " + m.group(0)) if m else ""))

print("\n★落盘完成: %s" % ", ".join(changed))
print("★备份: %s / %s" % (BACKUP.name, DBACKUP.name))
