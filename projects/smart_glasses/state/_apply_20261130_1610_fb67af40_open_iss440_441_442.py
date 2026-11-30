#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""开 ISS-440/441/442 (★status 直接落 fixing ⇒ 零撞车窗口★) · CAS 双层守卫
★**FIX 2026-11-30 16:2x: 第一版把顶层 dict 写成了 list ⇒ advance.py `log.get("issues")` 崩
   ⇒ 本版从备份恢复, 【保留顶层 dict 结构】(keys: _owners_legal / _schema / issues), 只往 issues 里 append★"""
import hashlib, os, shutil, sys, yaml

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(PROJ, "state", "issue_log.yaml")
BAK = LOG + ".bak_20261130_1610_fb67af40_open_iss440_441_442"

def md5_file(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

def item_md5(it):
    return hashlib.md5(yaml.safe_dump(it, allow_unicode=True, sort_keys=True).encode()).hexdigest()

# ---- 1. 从备份恢复 (第一版把顶层 dict 写成了 list ⇒ 先回滚到原结构) ----
if not os.path.isfile(BAK):
    print("ABORT: no backup"); sys.exit(9)
shutil.copy2(BAK, LOG)
BEFORE = md5_file(LOG)
print("restored from backup, md5 =", BEFORE)

with open(LOG, encoding="utf-8") as f:
    doc = yaml.safe_load(f)
if not isinstance(doc, dict):
    print("ABORT: backup is not a dict"); sys.exit(8)
print("top-level keys =", list(doc.keys()))
items = doc.get("issues") or []
old_ids = {str(i.get("id")) for i in items}
old_md5 = {str(i.get("id")): item_md5(i) for i in items}
print("existing items =", len(items))

BRIEFS = {
    "ISS-440": ("hw-lead", "state/dispatch_briefs/ISS-440_hw_s8_baseline_aware_target_list.md",
        "★★[★新主线·PCB 线·HW 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表·零改既有闸判据★] "
        "「板那一趟」S8 目标名单的【基线感知】改造 —— "
        "★**本 job 实测: `HW/check_s8_target_list.py` 的自检常量 `EXPECT_REQUIRED=23/EXPECT_FLOAT=1/EXPECT_TBD=0` "
        "(L63-65) 是【官方板那一次的读数】⇒ 换板必红 ⇒ 本 job 实跑臂板 `tmp/iss420/chain/final_chain.kicad_pcb` "
        "得「必需 11 (期望 23) · 可悬空 0 (期望 1) · 待定 1 (期望 0) ⇒ 不一致 ⇒ 交 main 裁」"
        "(官方板同脚本 = 一致 ✔) ⇒ 且那唯一一条【待定】= `CSI_MCLK_SRC` = 这条臂【唯一退铜网】"
        "(官方板有铜 25.5mm ⇒ 臂板零铜) ⇒ 【名单重读器认不出自己刚跑出来那块板最关键的一条网】"
        "⇒ 且本 job 实算 official unc 43 网名/45 条 vs arm unc 28 网名/29 条 ⇒ 【臂新坏 7 条 + 臂修好 22 条 + 两边都 unc 21 条】 "
        "⇒ 「45→29」这个读数【掩盖了 7 条倒退】(MEMORY 铁律「unconnected 变少 ≠ 板子更好」的又一种形状) "
        "⇒ 且本 job 实跑 `HW/check_board_comparable_gate.py` 对臂板 = rc=2 不可比 (归一化段数 3929 ∉ [2300,3200] / "
        "铜长 7046.8 ∉ [4600,5900] / 过孔 659 ∉ [380,520])、对官方板 = rc=0 ⇒ 【判据顺序是可比性→名单→计数, "
        "但名单重读器没有这道前置】⇒ 且【两支闸各自都绿, 串起来在臂板上没一支拦得住】"
        "⇒ 本单 = ① 判【哪个自检口径才是换板仍成立的不变量】(三个候选逐个算读数) ② 7 条新坏网逐条死因归类 "
        "③ 对 42 条板侧动作清单的差集 (板那一趟意味着什么) "
        "⇒ 交件: 真相页 `HW/BOARD_ONEPASS_S8_BASELINE_AWARE_TARGET_LIST.md` + 新闸 "
        "`HW/check_s8_baseline_aware_gate.py` (T1 逐网集合差/T2 不变量+反向用例/T3 fail-closed/T4 零写板/T5 零挂链) "
        "+ 自有分片 + 交卷页 + logs/iss440/ ⇒ ★**零写板·零落表·零改既有闸判据·零挂链·未代拍★**"),
    "ISS-441": ("sw-lead", "state/dispatch_briefs/ISS-441_sw_evidence_anchor_drift.md",
        "★★[★新主线·PCB 线·SW 侧·纯查证+纯分析+新建真相页+新建扫描器+新建机器闸·零写板·零落表·零改既有闸判据★] "
        "「板那一趟」真相页【证据行锚】的漂移面清账 + 一道通用漂移闸 —— "
        "★**本 job 全仓实算: SW 真相页机器块里 292 条证据行锚, 39 条已经指错位置 (13.4%)** ★ "
        "⇒ 现有两道闸 (`check_sw_unc45_fw_usage.py` / `check_sw_unc45_unjudgeable_closure.py`) 只查它们自己那一张表 ⇒ "
        "其余真相页的证据行【零机器覆盖】⇒ 39 条按漂因分三类: "
        "A 类 15 条 = 源文件被合法改动致行号后移 (ISS-438 授权改 `check_sw_ref_reachability.py` ⇒ 该文件 +139 行 ⇒ 全漂) "
        "B 类 21 条 = 被引行压根不含目标串 (`FET3572C_PIN_TABLE.csv:39` 现在是 SARADC_VIN5 行 ⇒ 该文件 BAT_DET 0 次) "
        "C 类 3 条 = 引分片 yaml (`state/fragments/hw.yaml:7860` 现在是 `ref: ''` ⇒ PWR_GOOD 现在在 L429/L1428 ⇒ "
        "frag_write 原子写整份重排 ⇒ 行号锚结构上不可能稳) ⇒ "
        "★**其中一条已经真的把闸打红: `check_sw_unc45_fw_usage.py` 现在 rc=1 (T2 红: #37 LED_G_D 证据行不含网名/位号 "
        "`SW/tools/check_sw_ref_reachability.py:178` ⇒ 那行现在是 `\"C_BULK_LIGHT_3V3\",`; 而 LED_G_D 在该文件全文件 0 次, "
        "只剩 L222 `D_LED_G` / L263 `R_LED_G`) ⇒ 本 job 实核它今天 07:44 还是全绿 "
        "(`ROUND_LOG_cron775d_2026-11-30_0744.md` L73 逐字「T1~T6 全 ✅」) ⇒ 唯一被授权改过的就是那个源闸 "
        "(mtime 13:17:37) ⇒ 因果链闭合: ISS-438 授权改动 ⇒ 行号漂移 ⇒ 真相页锚失效 ⇒ 闸变红** ★ "
        "⇒ 根因一句话: 【真相页把会变的文件的行号当成了永久证据】⇒ "
        "⇒ 本单 = ① 复现并坐实 39 条 (落盘扫描器) ② 逐条给改法建议 (A/B/C 三类机制不同) "
        "③ 造一道【全仓通用】漂移闸 `SW/tools/check_truth_page_anchor_drift.py` (现有两道只查一张表 ⇒ 这是本质区别) "
        "④ 给 main 三张表 (39 条台账 / 三类机制修法 / 板那一趟当天会不会再漂) "
        "⇒ ★**零改已签收真相页/闸判据·零挂链·未代拍★**"),
    "ISS-442": ("mech-lead", "state/dispatch_briefs/ISS-442_mech_boardside_delta.md",
        "★★[★新主线·PCB 线·MECH 侧·纯查证+纯分析+新建真相页+新建机器闸·零写板·零落表·零改既有脚本★] "
        "「板那一趟」板侧 42 条动作清单 ⇄ 结构侧判据的【跨域差集】审计 —— "
        "★**本 job 实测: 板侧清单今天 11:42 变了 (`HW/PCB/BOARD_ONEPASS_PREFLIGHT.md` mtime 2026-11-30 11:42:52, "
        "比板侧动作规格页 09:57 晚 1h45m) ⇒ 那 9 条新动作 (`B34_ID_DETECT_ENC` / `B35_LIGHT_5V_SOURCE` / "
        "`B36_LED_G_ESCAPE` / `B37_TP_CSI_RELOC` / `B38_SOM_PIN1_SILK` / `B39_LOADSW_UQFN4_LAND` / "
        "`B40_FP_5REF_SWAP` / `B41_FP_TPS7A20_FAMILY` / `B42_Q1Q2_PADNET`) 的 id 在整个 MECH/ 目录里命中数 = 0/0/0/0/0/0/0/0/0 "
        "⇒ 结构侧一条都不知道 ⇒ 且其中至少 4 条明确动结构侧的量: "
        "B37 (TP 挪出 SOM_AREA 净空≥CRIT 0.60 ⇒ 4 份 MECH 文件提到 TP_CSI) / "
        "B39 (land bbox 4.10×5.10 → UQFN-4 0.85×0.75 ⇒ 几何变了) / "
        "B40+B41 (换真封装 ⇒ ISS-393 已判『通用库件 courtyard 当厂件』这个前提再变; "
        "且 `MECH/cross_review_check.py` L555 已在按 `U_LDO*` 读封装) "
        "⇒ 且结构侧三份判据页的 mtime 证明它们算不出那 9 条: 25 件补牙齿页 08:01 (早 3h41m) / "
        "座体八连问包 12:24 (晚 42 分钟但那 9 条一条没提) / 18 件同批出清单 11-23 (早 7 天) "
        "⇒ 且那 9 条在 SW 侧也是 0 命中 ⇒ 板那一趟当天这 9 条【没有任何一侧的判据覆盖它们】⇒ "
        "⇒ 本单 = ① 九条逐条映射到结构侧判据面 (现读 + file:line) ② 判结构侧 18/25 件要不要增减 "
        "③ 审三份判据页有没有本单之前就已过期 (含 `check_onepass_acceptance_teeth_fix.py` 现在 rc=1 的 T1c/T1d/T3 三条红 "
        "的根因是不是【板侧动作变了】) ④ 造一道【跨域差集闸】`MECH/check_onepass_boardside_mech_delta.py` "
        "(登记制豁免 + 反向用例 + fail-closed) "
        "⇒ ★**零改既有脚本/既有页正文·零挂链·未代拍板框三选一★**"),
}

new_items = []
for iid, (owner, brief_file, title) in BRIEFS.items():
    if iid in old_ids:
        print("ABORT: %s already exists" % iid); sys.exit(2)
    with open(os.path.join(PROJ, brief_file), encoding="utf-8") as bf:
        brief = bf.read()
    new_items.append({
        "id": iid, "title": title, "status": "fixing", "owner": owner,
        "severity": "high", "due": "2026-12-02",
        "reporter": "main", "raised": "2026-11-30", "verify_by": "main",
        "dispatched_at": "2026-11-30 16:1x", "dispatched_by": "cron fb67af40 (ARS45 队列自动派活)",
        "source_blocker": "ISS-437",
        "task_brief": brief,
        "brief_file": brief_file,
        "note": ("★★2026-11-30 16:1x cron fb67af40 (ARS45 队列自动派活) 新开并直接派出 (★铁律⑩-i: "
                 "status 直接落 fixing ⇒ 未过 open 窗口 ⇒ advance.py 的 in_flight 规则继续挡住任何 job 再派该 agent "
                 "⇒ 零撞车窗口★) ★★**开单依据 (★本 job 本机实读 + 本机实算, 零抄任何 agent 报告★)** ★★: "
                 "① `state/advance.py --json` ⇒ internal **0** / approvals **0** / decisions **40** / waiting **0** "
                 "(★rc=1 = 「无可派内部活」的正常信号★) ⇒ 根因 = 【队列真空】: 台账 16 条 `open` 的 owner = boss 5 + main 11 "
                 "⇒ 全在 `AGENT_ROLE` 可派域之外; 且 `fixing` 全量 = 0 条 ⇒ 三个槽位全空 "
                 "⇒ 按 L-36 第一档「真空」处置 = 【开新单】(★L-37/L-46 地界: 开单 = 本 job 的地界★) ★★ "
                 "② `subagents list` ⇒ `active 0` · `recent 120 分钟 0 条` ⇒ 三个 agent 各最多 1 条 (★三重前置①·槽位空★) ★★ "
                 "③ 台账 434 条 · 最大号 ISS-439 ⇒ ISS-440/441/442 三号均未用 (★三重前置②·单号不撞·L-30★) ★★ "
                 "④ 三份 brief 全部先落盘到 `state/dispatch_briefs/`, 且逐份跑过 "
                 "`python3 state/check_brief_commands.py --brief-file` ⇒ 全 rc=0 (★三重前置·brief 命令存在性守卫★) ★★ "
                 "⑤ 题面全部由本 job 本机实算得出 (★零抄任何 agent 报告★) ⇒ 每条单子里给的都是【已验证过的事实】不是转述 ★★ "
                 "⑥ ★**主线口径核对 (★老板 2026-11-17 00:43: 当前主线 = 绘制 PCB 图 ⇒ PCB 布线/布局类 ISS 现在【可派】★)** "
                 "⇒ 本单属【纯查证/纯分析/新建真相页/新建机器闸】类 ⇒ ★**零写板·零落表·零挂链·未代拍** ⇒ "
                 "合「板只改一次」纪律 ① (★真动板那一趟必须一次做完: 位号改名 + 板侧同步 B-1~B8 + 布局修正 + "
                 "布线 45→0 + Gerber/投产包重出 同一趟做完★) ★★ "
                 "⑦ ★**零外发** (★老板 2026-11-11 19:31 + 2026-11-12 02:02: 不再发信, 全靠自己查资料★) ⇒ "
                 "本 job 自己也没调用任何发信/询价工具 ★★ "
                 "⑧ 本 job 不调用 message 工具 (★微信通道 10:17 已删除★) ★★"),
    })

# CAS 层 1: 写盘前文件级 md5 对拍
NOW = md5_file(LOG)
if NOW != BEFORE:
    print("ABORT: file changed under us", BEFORE, "->", NOW); sys.exit(3)

doc["issues"] = items + new_items
with open(LOG, "w", encoding="utf-8") as f:
    yaml.safe_dump(doc, f, allow_unicode=True, sort_keys=True)
print("wrote (dict structure preserved)")

# CAS 层 2: 写回后逐条条目 md5 对拍 + 顶层结构自检
with open(LOG, encoding="utf-8") as f:
    doc2 = yaml.safe_load(f)
if not isinstance(doc2, dict):
    print("ABORT: top-level not a dict!"); sys.exit(6)
if sorted(doc2.keys()) != sorted(doc.keys()):
    print("ABORT: top-level keys changed", list(doc2.keys())); sys.exit(6)
items2 = doc2.get("issues") or []
new_map = {str(i.get("id")): i for i in items2}
changed = []
for iid, h in old_md5.items():
    if iid not in new_map:
        print("ABORT: %s vanished" % iid); sys.exit(4)
    if item_md5(new_map[iid]) != h:
        changed.append(iid)
if changed:
    print("ABORT: existing items changed:", changed); sys.exit(5)
print("CAS ok: %d existing items byte-identical" % len(old_md5))
print("total items =", len(items2))
for iid in BRIEFS:
    it = new_map[iid]
    print("  ", iid, it["status"], it["owner"], "brief_len=", len(it.get("task_brief") or ""))
