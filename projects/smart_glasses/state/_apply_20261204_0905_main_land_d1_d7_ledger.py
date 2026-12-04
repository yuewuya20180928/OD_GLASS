#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261204_0905_main_land_d1_d7_ledger.py
=====================================================================
main 2026-12-04 09:05 · D1~D7 落表后的记账:
  ① dispatch_log 追加「D1~D7 落表 + 板那一趟解封」一条
  ② issue_log 开单 ISS-449 = 「板那一趟」本体 (★同一趟做完: 重出 + 补真差异 + 布局 + 布线 + Gerber·★)
  ③ issue_log 的 ISS-448 追加注记 (★它仍是沙盒臂那趟, 由 J-2 收口·★)
-----------------------------------------------------------------------
纪律: 追加式 / 原子写 / 幂等 / yaml.safe_load 回读自证
"""
from __future__ import annotations
import os, shutil, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, ".."))
DLOG = os.path.join(PROJ, "state", "dispatch_log.yaml")
ILOG = os.path.join(PROJ, "state", "issue_log.yaml")
TASK = "main_land_boss_d1_d7_20261204_0850"
NEW_ISSUE = "ISS-449"

D_ENTRY = {
    "agent": "main",
    "at": "2026-12-04 08:5x",
    "brief": (
        "★★[板那趟主线 · ★★老板 2026-12-04 08:50 原话「D1~D7按建议值设置」★★] ★**7 条决策已落表**: "
        "★`state/fragments/pm.yaml` 的 needs_from 段 7 条已带 decision (★逐条 = 决策页的 recommended_default 原文·机器可读抽取·不用手抄★) + decided_at + decided_by (★老板原话 + main 代录·★) ★ "
        "★★守卫: 7 个 block 之外的行逐字节未变 + yaml.safe_load 回读 + `advance.py --json` 实读 decisions 7 → 0 (★待拍清单清空·零代拍★)★★ "
        "★★决策页 `state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md` 的 json 块里 7 条 `decision` 由 null 改为已拍值 (★回读自证 7/7 非空·★)★★ "
        "★★⇒ 「板那一趟」的老板侧阻塞解除 ⇒ 开 ISS-449 = 板那一趟本体 (★重出 + 补真差异 + 布局 + 布线 45→0 + Gerber/投产包·同一趟做完·★)★★"
    ),
    "brief_file": "state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md",
    "issue": NEW_ISSUE,
    "job": "main webchat 会话 (★非 cron 队列·main 的板那趟主线·★)",
    "redispatch_zombie": False,
    "status_note": (
        "★★**落表口径 (★零代拍·★)★**: ★**用的就是「建议默认值」本身, 老板逐字说「按建议值设置」⇒ 不是 main 选的默认值·★** "
        "★**落点**: ★`state/fragments/pm.yaml` needs_from 段 ×7 (★机器可读源 = `state/advance.py --json`·★) + ★决策页 json 块 ×7 (★人读面·★)★ "
        "★★**板那一趟的四件事同批 (★「板只改一次」·★)★**: ★**① 重出板 (★按落完表的网表·★) ② 补真差异 (★B07/B08 ESD 3脚+挪位 等·★) ③ 布局修正 ④ 布线 45→0 + Gerber/投产包**★ ⇒ ★**不许拆批 (★拆 = 板 md5 变第二次·★)★ "
        "★★**板三证跑前跑后必须逐字节不变 (★J4·★) · 真板仍未动 (611b869e…·4,940,213 B·2026-11-06 07:07:17) ⇒ G1 仍开·不许投板**★★"
    ),
    "task_name": TASK,
    "child_session_key": "★无 (★main 自己落表·★)",
    "run_id": "★无 (★main 自己落表·★)",
}

NEW = {
    "id": NEW_ISSUE,
    "title": "「板那一趟」本体 · ★★重出 + 补真差异 + 布局 + 布线 45→0 + Gerber/投产包·同一趟做完★★",
    "desc": (
        "★**老板 2026-12-04 08:50 已拍 D1~D7 按建议值 (★7 条已落 pm.yaml·★) ⇒ 本单 = 把那一趟真的做完** ★ "
        "★**四件事同批 (★「板只改一次」铁律·拆批 = 板 md5 变第二次·★)★**: "
        "① ★**重出板**: 按落完表的网表重出 (★★实测纠正: 5 条板面差异里 3 条 (B02/B11/B32) 是【11-06 那块板没重出】造成的 ⇒ 重出即自动满足·★)★ "
        "② ★**补真差异**: ★B07/B08 (ESD 换 3 脚 + 挪到 J_USB_C ≤3.0mm·等 V-2 落表侧同批)★ + D6 的 12 只换封装 + D7 的 Q1/Q2 8脚 land + 拆 BAT_GATE + D2 的 LIGHT_5V 开关 + D3 丝印 + 其余 35 条 item★ "
        "③ ★**布局修正**: ★`PCB_PART_POS` 钉位 (★R_SEL_* / TP_DSI_* / R_LED_G / TP_CSI_* 等·★) + ★`SOM_AREA` 越界清零 (★`HW/check_som_area_overlap.py` 必须转绿·★)★ "
        "④ ★**布线 45→0 + Gerber/投产包重出** ★ "
        "★**落表侧同批**: ★V-2 (★ESD 改 3 脚双通道 + 型号 `TPD2EUSB30DRTR`·★网表/脚表/BOM) + D6/D7 的脚表与符号 ★ ⇒ ★**不许单独先落 (★网表↔板中间态 = 违「板只改一次」·★)★ ★ "
        "★**验收**: ★G1 只差这 1 项 (★DRC 0 已达标·★) ⇒ 做完 G1 才能过 ⇒ ★**在此之前不许投板** ★"
    ),
    "status": "fixing",
    "owner": "main",
    "verify_by": "main",
    "raised": "2026-12-04",
    "due": "2026-12-05",
    "reporter": "main",
    "source_agent": "main",
    "source_blocker": "ISS-448",
    "severity": "high",
    "external": False,
    "need_keys": [],
    "brief_file": "state/BOARD_TRIP_WORKPACKET_2026-12-03.md",
    "fix_ref": "state/BOARD_TRIP_WORKPACKET_2026-12-03.md + state/BOARD_TRIP_LAST_DECISIONS_2026-12-04.md",
    "note": (
        "★**开单依据 (★main 09:0x 本机实读·★)★**: ★**① 老板 08:50 拍完 D1~D7 (★pm.yaml 7 条已落·`advance.py --json` decisions=0·★) ⇒ 老板侧阻塞清零★** ★ "
        "★**② 前一轮实测的两条纠正**: ★**(a) 5 条板面差异里 3 条是「板没按最新网表重出」⇒ 那一趟的第一件事是【重出】不是【补差异】★ ★**(b) 生成器自带 `PCB_SKIP_ROUTE=1` ⇒ 板面改动可以秒级验证, 不必每次都等 3 小时布线★** ★ "
        "★**③ 沙盒臂 (ISS-448) 的判决 10:20 出 (★一次性 cron `e89fb32e`·★) ⇒ 它覆盖的是 {D1 板面那半, D5 板面那半, 布局, 现有网表内容} ⇒ ★**D2/D6/D7 的板面那半本单要做进去 ⇒ 沙盒判决不等于最终板 (★仍作参考·★)**★ ★ "
        "★**④ 板三证跑前跑后必须逐字节不变** (★板 `611b869e13518c3c023fb178f91a0075` / 4,940,213 B / `2026-11-06 07:07:17.362193413`·★) ⇒ ★**G1 仍开·不许投板** ★"
    ),
}

ISS448_NOTE = (
    "★★**追加式注记 (★main 2026-12-04 09:0x·★)★★** "
    "★**老板 2026-12-04 08:50 已拍 D1~D7 按建议值 ⇒ 7 条已落 pm.yaml (★`advance.py --json` decisions 7→0·★) ⇒ ★**本单 (沙盒臂) 用的暂定值 = 老板拍的值 ⇒ 10:20 的 J-2 判决不再是条件性的**★ ⇒ "
    "★**但本单的判决范围仍是 {D1 板面那半, D5 板面那半, 布局修正 21 钉位, 现有网表内容} ⇒ ★**D2/D6/D7 的板面那半本单没做 (★在 ISS-449 那一趟做·★) ⇒ 判决不等于最终板·★ "
    "★**J-2 = 一次性 cron `e89fb32e-efde-4b81-8063-7f3957ad78f9` @ 2026-12-04 10:20 (CST)·跑完自删·任务书 state/dispatch_briefs/BOARDTRIP_STEP05_CONDITIONAL_SANDBOX_ARM_J2_2026-12-04.md (★09:0x 已改口径·★)★** ★"
)

def atomic_write_yaml(path, data):
    text = yaml.safe_dump(data, allow_unicode=True, sort_keys=True, width=100)
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".iss449_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp): os.unlink(tmp)
        raise

def main() -> int:
    # dispatch_log
    with open(DLOG, encoding="utf-8") as f:
        dl = yaml.safe_load(f)
    if not isinstance(dl, list): print("FATAL: dispatch_log 结构异常"); return 2
    b0 = len(dl)
    if not any(isinstance(e, dict) and e.get("task_name") == TASK for e in dl):
        shutil.copy2(DLOG, DLOG + ".bak_20261204_0905_main_land_d1d7")
        dl.append(dict(D_ENTRY)); atomic_write_yaml(DLOG, dl)
    with open(DLOG, encoding="utf-8") as f:
        dl2 = yaml.safe_load(f)
    print("OK: dispatch_log %d -> %d 条" % (b0, len(dl2)))

    # issue_log
    with open(ILOG, encoding="utf-8") as f:
        il = yaml.safe_load(f)
    rows = il if isinstance(il, list) else il.get("issues", il.get("rows", []))
    if not isinstance(rows, list): print("FATAL: issue_log 结构异常"); return 2
    b1 = len(rows)
    shutil.copy2(ILOG, ILOG + ".bak_20261204_0905_main_land_d1d7")
    if not any(isinstance(r, dict) and r.get("id") == NEW_ISSUE for r in rows):
        rows.append(dict(NEW))
    for r in rows:
        if isinstance(r, dict) and r.get("id") == "ISS-448":
            k = "note_a…main_land_d1d7"
            if k not in r:
                r[k] = ISS448_NOTE
    atomic_write_yaml(ILOG, il)
    with open(ILOG, encoding="utf-8") as f:
        il2 = yaml.safe_load(f)
    rows2 = il2 if isinstance(il2, list) else il2.get("issues", il2.get("rows", []))
    got = [r for r in rows2 if isinstance(r, dict) and r.get("id") == NEW_ISSUE]
    if len(got) != 1 or got[0].get("status") != "fixing":
        print("FATAL: ISS-449 回读失败"); return 2
    n448 = [r for r in rows2 if isinstance(r, dict) and r.get("id") == "ISS-448"]
    print("OK: issue_log %d -> %d 条 · ISS-449 已开 (status=fixing owner=main) · ISS-448 注记已在 (%d 条)"
          % (b1, len(rows2), 1 if n448 and "note_a…main_land_d1d7" in n448[0] else 0))
    return 0

if __name__ == "__main__":
    sys.exit(main())
