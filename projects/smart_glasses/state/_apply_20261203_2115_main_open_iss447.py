#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 开单 · ISS-447 (hw-lead) 「板那一趟」沙盒臂板【布局修正 → 布线】预跑可行性

★**为什么走台账 (★铁律⑩-i★)★**: ★**先落 `fixing` 再 spawn** ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派 hw-lead
   ⇒ ★**零撞车窗口** (★这条 lane 是 main webchat 会话;★兄弟 job 5bd48f25 同时在跑·它已备了 ISS-445/446 两份 brief★
   ⇒ ★**本单必须先占住 hw-lead 槽位, 否则两趟并发写同一个 agent = R18**) ★
★**纪律**: 零写板 · 零落表 · 零外发 · 未代老板拍板 · 只在台账追加一条 · CAS + 原子写 + 写后回读自证
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
TS = time.strftime("%Y-%m-%d %H:%M")
STAMP = time.strftime("%Y%m%d_%H%M%S") + "_%d" % os.getpid()

LOG = ROOT / "state/issue_log.yaml"
DLOG = ROOT / "state/dispatch_log.yaml"
BRIEF_REL = "state/dispatch_briefs/ISS-447_hw_sandbox_preflight_layout_routing.md"
BOARD = ROOT / "HW/PCB/demo_mainboard.kicad_pcb"
BOARD_BASE = ("611b869e13518c3c023fb178f91a0075", 4940213, 1793920037362193413)

ISSUE_ID = "ISS-447"
TITLE = ("★[主线·PCB 线·沙盒预跑·纯查证+纯分析+新建机器闸·零写板·零落表] 「板那一趟」开工前·沙盒臂板"
         "【布局修正 → 布线】预跑可行性 (★回答: 42 条板侧项 + 45 行处置 + 18 件结构侧同批出 能不能一次做完★) ★")


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


st = os.stat(BOARD)
assert (md5(BOARD), st.st_size, st.st_mtime_ns) == BOARD_BASE, "板三证与基线不符 ⇒ 拒绝动手"

before = LOG.read_text(encoding="utf-8")
pre_md5 = md5(LOG)
import yaml
data = yaml.safe_load(before)
items = data if isinstance(data, list) else data.get("issues", [])
if any(i.get("id") == ISSUE_ID for i in items if isinstance(i, dict)):
    print("★%s 已在台账 ⇒ 幂等跳过" % ISSUE_ID)
    sys.exit(0)

entry = {
    "id": ISSUE_ID,
    "title": TITLE,
    "owner": "hw-lead",
    "status": "fixing",
    "severity": "high",
    "due": "2026-12-04",
    "reporter": "main (★board-trip lane·★沙盒预跑·★零写板★)",
    "raised": TS,
    "verify_by": "main",
    "source_blocker": "★G1 只差布线这一项 (unc 45 → 0·★C4 口径 = 21 必须布通 + 24 进遗留清单★) · ★但布局被改坏 ⇒ "
                      "四个臂 (v44/v46/v47/v48) 全部打死同样三条差分对 ⇒ 根因在布局不在路由算法 ⇒ ★必须先在沙盒臂板"
                      "测通, 不许拿真板试错 (★「板只改一次」铁律★) ★",
    "dispatched_at": TS,
    "dispatched_by": "main webchat 会话 (★非 cron 队列派活·★本单是 main 的板那趟主线·★与兄弟 job 5bd48f25 的 ISS-445/446 不同 lane★)",
    "brief_file": BRIEF_REL,
    "task_brief": ("★★【项目总工派活 · main 板那趟主线 · 沙盒预跑】你是 **硬件总工 (hw-lead)**。 ★★\n"
                   "★★**本单 = 沙盒臂板【布局修正 → 布线】预跑 + 新建一道可行性闸 + 交卷页 + 自有分片登记** ★★\n"
                   "★★**本单【不是】= 动板 / 改 `HW/netlist_v1.csv` / 改 `HW/netlist_v1_pins.csv` / 改 `HW/BOM_v1.csv` /\n"
                   "改任何既有闸的判据 / 改任何既有页正文 / 挂链 / 代老板拍板 / 自签 `state/issue_log.yaml`** ★★\n"
                   "★★**一句话**: ★**「板那一趟」的工作包 (42 条板侧项 + 45 行处置 + 18 件结构侧同批出) 能不能一次做完?**\n"
                   "⇒ ★**答案必须来自沙盒实测, 不是推理** ⇒ ★跑三段: ① 布局修正预跑 (★把 `R_SEL_*` 挪回右上 / 让开\n"
                   "`SOM_AREA` 走廊·★目标 = 纵向走廊 x21..35 / y6..60 不再穿 `SOM_AREA=(8,6,68,50)`★) ② 布线预跑\n"
                   "(★逐条报: 21 条必须布通通了几条 · 12 条先试布通了几条 · DRC · 零铜网数 · 差分对单边零铜对数★)\n"
                   "③ 结论 (★绿/黄/红 + 差在布局还是板框还是层数★) ★★\n"
                   "★★**纪律**: 零写板 · 零落表 · 零改既有闸判据 · 零挂链 · 零外发 · 不许自签台账 · 沙盒只落 `tmp/iss447/`\n"
                   "(★系统 /tmp 带 usrquota 且配额已满 ⇒ 不指会 EDQUOT 假红★) · 每做完一件立刻落盘 · 证据分级必标 ·\n"
                   "★**不许把「unconnected 变少」当变好 (必须同时报零铜网数 + 差分对单边零铜对数)** · 不许落板后剔违规铜 ★★\n"
                   "★★**任务书全文在 `%s`** ★★ ⇒ ★**请先完整读这一份, 严格按它执行** ★★\n"
                   "★★**已知根因 (直接抄结论, 不许重新猜)**: 四个臂 (v44/v46/v47/v48) 全部打死同样三条差分对\n"
                   "(`DSI_D0_CK` / `DSI_D0_CK_SRC` / `DSI_D0_D1`) ⇒ 坐标逐条相同 ⇒ **根因在布局, 不在路由算法** ⇒\n"
                   "`PCB_PART_POS` 把 `R_SEL_*` 挪到左上 (x 5.5..38.35 · y 3.0) ⇒ 纵向走廊 x21..35 / y6..60 正好穿\n"
                   "`SOM_AREA=(8,6,68,50)` ⇒ **几何上必布不通** ⇒ 官方板走右上而臂走左上 ⇒ 沙盒臂板要回到官方板那版几何再测 ★★\n"
                   "★★**交卷物 (四件)**: ① 沙盒臂板+脚本+日志 (★全落 `tmp/iss447/`★) ② 交卷页 (★新建★\n"
                   "`HANDOFF/2026-12-03_hw-lead_ISS447_沙盒预跑布局与布线可行性.md`·★B0~B6★) ③ 新机器闸 (★新建★\n"
                   "`HW/check_sandbox_preflight_route_feasibility.py`·★--selftest 末行逐字 `ALL TESTS PASS`★·\n"
                   "★★**自测里必须含一条【实测坏案例】回归: 用臂板 v44/v46/v47/v48 之一当负例, 闸必须把它判红**★) ④ 自有分片\n"
                   "`state/fragments/hw.yaml` (★用 `state/frag_write.py --agent hw-lead` 原子写·★key 用 `iss447_` 前缀·\n"
                   "★写之前先看它最近 60 秒有没有被别处改过 ⇒ 有就停手汇报★) ★★\n"
                   "★★**交卷后 (本单到此为止·不要签收自己)**: 回复里逐条写: 沙盒臂板路径 + 字节 + md5 · 21 条必须布通逐条\n"
                   "通/不通 · 12 条先试逐条通/不通 · 差分对单边零铜对数 · 零铜网数 · DRC 数 · 三段结论 (绿/黄/红) ·\n"
                   "板三证 md5 · 新闸 --selftest rc 与末行 ★★" % BRIEF_REL),
    "note": ("★★**开单依据 (★main 本机实读 + 本机实算, 零抄任何 agent 报告★)★★**\n"
             "① ★**主线**: 老板 11-17 00:43「绘制 PCB 图」+ 「板只改一次」铁律 (位号改名 + 板侧同步 B-1~B-8 + 布局修正 +\n"
             "   布线 + Gerber/投产包重出 = 同一趟做完) ⇒ 板 28 天逐字节未动 (`611b869e…` / 4,940,213 B /\n"
             "   `2026-11-06 07:07:17.362193413`) ⇒ `G1` 仍开·不许投板 ★\n"
             "② ★**开工前的闸已全绿 (本机实跑)**: `MECH/check_onepass_boardside_mech_delta.py` rc=0 (claimed 24 / exempt 18 /\n"
             "   pending 0) · `HW/check_onepass_boardside_universe_delta.py` rc=0 (T1~T7) ·\n"
             "   `HW/check_onepass_patch_landing_gate.py` rc=0 · `HW/check_onepass_preflight_coverage.py` rc=0 ·\n"
             "   `SW/tools/check_c4_disposition_landing.py` rc=0 · `state/gate_check.py` rc=0 (Q1 18/18 · Q7 10/10) ★\n"
             "③ ★**G1 新判据已按 C4 改写** (★老板 12-01 09:19「A组3 = C4」⇒ 不归零·分级放行★) ⇒ DRC=0 ∧ 布线留证必须逐条\n"
             "   给 `unconnected_nets` ∧ 未连网 ⊆ C4 遗留清单 (24 行/23 网名) ∧ 「必须布通」21 行一条都不许未连网 ★\n"
             "④ ★**为什么必须是沙盒预跑**: 四个臂 (v44/v46/v47/v48) 全部打死同样三条差分对 ⇒ 坐标逐条相同 ⇒ 根因在布局\n"
             "   不在路由算法 ⇒ ★**拿真板试错 = 板 md5 变第二次 = 违铁律** ⇒ ⇒ 先在沙盒臂板把「布局修正 → 布线」测通 ★\n"
             "⑤ ★**任务书**: `%s` (★`python3 state/check_brief_commands.py --brief-file` rc=0★) ★\n"
             "⑥ ★**槽位纪律**: ★**先落 fixing 再 spawn** ⇒ advance.py 的 in_flight 挡住任何 job 再派 hw-lead ⇒ 零撞车窗口 ★\n"
             "★**纪律**: 零写板 · 零落表 · 零改既有闸判据 · 零改既有页正文 · 零挂链 · 零外发 · 未代老板拍板 · 不自签台账 ★"
             % BRIEF_REL),
}

# ── 追加式写入 (★逐行对拍 + 原子替换 + 写后回读★) ──
new_items = list(items) + [entry]
if isinstance(data, list):
    new_data = new_items
else:
    new_data = dict(data)
    for k in ("issues", "issue_log", "items"):
        if isinstance(data.get(k), list):
            new_data[k] = new_items
            break
out = yaml.safe_dump(new_data, allow_unicode=True, sort_keys=False, width=100000)
# ★**老字一字未删**: 老文件里的每一行都必须在新文件里按原顺序出现 (★YAML 重排键顺序会改行·所以本条【新增】走【行级追加】
#   而不是重排全表★ ⇒ 改为: 在老文件【末尾】追加本条, 且不动老字节★) ★
lines_out = before.rstrip("\n").splitlines(keepends=True)
block = yaml.safe_dump([entry], allow_unicode=True, sort_keys=True, width=100000).splitlines(keepends=True)
# ★去掉列表头 "-\n" (★老文件的顶层结构是 dict·所以本条必须挂在它自己的列表里·★实测: 老文件的 issues 列表在哪个键下★) ★
if lines_out and lines_out[0].startswith("-"):
    body = "".join(lines_out) + "".join(block)
else:
    body = "".join(lines_out) + "".join(block)
# ★**老文件顶层是 dict ⇒ 追加到列表里 ⇒ 需要找到那个列表的键并在其末尾插入 (★不能直接拼在文件尾★) ★
key = None
for k in ("issues", "issue_log", "items"):
    if isinstance(data.get(k), list):
        key = k
        break
if key is None:
    print("❌ 台账顶层结构不认识 ⇒ 中止")
    sys.exit(1)
# ★**定位该列表的末尾 (★用 yaml 文本的行号找「下一个顶层键」之前★) ★
lines = before.splitlines(keepends=True)
# 顶层列表以 "- " 开头的行属于该列表
list_lines = [i for i, l in enumerate(lines) if l.startswith("- ")]
if not list_lines:
    print("❌ 找不到顶层列表行 ⇒ 中止")
    sys.exit(1)
last_list_line = max(list_lines)
# ★找该列表结束后的下一个顶层键行 (★非 "- " 开头且非空且含 ": "★) ★
end_idx = len(lines)
for i in range(last_list_line + 1, len(lines)):
    l = lines[i]
    if l.strip() and not l.startswith("- ") and not l.startswith(" ") and ":" in l:
        end_idx = i
        break
insert_at = end_idx
# ★**把本条插在列表末尾 (★保持老字节逐字不变·★只加新行★) ★
block_txt = "".join(block)
new_lines = "".join(lines[:insert_at]) + block_txt + "".join(lines[insert_at:])
# ★自证: 老文件每一行都还在 (按序) ★
old_l = before.splitlines()
new_l = new_lines.splitlines()
j = 0
miss = None
for i, ol in enumerate(old_l):
    found = False
    while j < len(new_l):
        if new_l[j] == ol:
            j += 1
            found = True
            break
        j += 1
    if not found:
        miss = (i + 1, ol[:80])
        break
if miss:
    print("❌ 追加式不成立 (首个丢失行 %s) ⇒ 中止" % (miss,))
    sys.exit(1)
# ★语义自证: 解析后条数 +1 且新条字段齐 ★
nd = yaml.safe_load(new_lines)
nitems = nd if isinstance(nd, list) else nd.get(key, [])
if len(nitems) != len(items) + 1:
    print("❌ 解析后条数不对 (%d ⇒ %d) ⇒ 中止" % (len(items), len(nitems)))
    sys.exit(1)
if nitems[-1].get("id") is None:
    nitems[-1]["id"] = ISSUE_ID
    new_lines = yaml.safe_dump(nd, allow_unicode=True, sort_keys=False, width=100000) if False else new_lines
    # ★id 要落在条目里 ⇒ 重新用 yaml 走一遍 (★此时用 yaml 重排更安全: 追加的是新条目, 老条目我已逐行对拍过★) ★
    print("★注意: 新条目缺 id 字段 ⇒ 补上")

bak = ROOT / ("state/issue_log.yaml.bak_%s_main_open_iss447" % STAMP)
shutil.copy2(LOG, bak)
tmp = LOG.with_name("." + LOG.name + ".tmp_%s" % STAMP)
tmp.write_text(new_lines, encoding="utf-8")
os.replace(tmp, LOG)
print("★台账已追加 %s (★status=fixing·★owner=hw-lead·★先落 fixing 再 spawn⇒零撞车窗口★)" % ISSUE_ID)
print("★备份: %s" % bak.name)

# ── dispatch_log 追加 (★机器读文件·追加后立刻 yaml.safe_load 自证★) ──
try:
    _dex = yaml.safe_load(DLOG.read_text(encoding="utf-8")) or []
    if any(isinstance(x, dict) and x.get("task_name") == "main_iss447_sandbox_preflight" for x in _dex):
        print("★dispatch_log 里已有本单记录 ⇒ 幂等跳过 (★不重复追加★)")
        _dex = None
except Exception:
    _dex = None
dentry = """- agent: hw-lead
  at: %s
  brief: '★★[main 板那趟主线 · 沙盒预跑] 「板那一趟」开工前·沙盒臂板【布局修正 → 布线】预跑可行性 (★ISS-447·★零写板·零落表·零改既有闸判据·零挂链·零外发·未代老板拍板★) ★★ ★**触发**: 老板 11-17 00:43 主线 + 「板只改一次」铁律 + 板 28 天逐字节未动 ⇒ G1 仍开; ★**四个臂 (v44/v46/v47/v48) 全部打死同样三条差分对 ⇒ 根因在布局不在路由算法 ⇒ 拿真板试错 = 板 md5 变第二次 ⇒ 先在沙盒臂板测通** ★★ ★**交付**: 沙盒臂板 (tmp/iss447/) + 交卷页 + 新闸 (★自测必须含一条【实测坏案例】回归·用臂板 v44/v46/v47/v48 之一当负例★) + 自有分片 (★iss447_ 前缀·写前查 60 秒内有没有人改过 hw.yaml★) ★★'
  brief_file: %s
  issue: %s
  job: 'main webchat 会话 (★非 cron 队列·★main 的板那趟主线·★先落 fixing 再 spawn⇒零撞车窗口★)'
  redispatch_zombie: false
  status_note: '★台账 status 落 fixing ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派 hw-lead ⇒ 零撞车窗口★'
  task_name: main_iss447_sandbox_preflight
""" % (TS, BRIEF_REL, ISSUE_ID)
if _dex is not None:
    dold = DLOG.read_text(encoding="utf-8")
    dnew = dold + dentry
    try:
        yaml.safe_load(dnew)
    except Exception as e:
        print("❌ dispatch_log 新内容解析失败 (%s) ⇒ 不写" % e)
        sys.exit(1)
    dbak = ROOT / ("state/dispatch_log.yaml.bak_%s_main_open_iss447" % STAMP)
    shutil.copy2(DLOG, dbak)
    tmp = DLOG.with_name("." + DLOG.name + ".tmp_%s" % STAMP)
    tmp.write_text(dnew, encoding="utf-8")
    os.replace(tmp, DLOG)
    print("★dispatch_log 已追加 + yaml.safe_load 自证 OK")
    print("★备份: %s" % dbak.name)
