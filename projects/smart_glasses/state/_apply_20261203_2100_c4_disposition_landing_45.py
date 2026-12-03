#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_apply_20261203_2100_c4_disposition_landing_45.py
=================================================================================================
干什么 (★2026-12-03 21:0x · cron 5bd48f25 lane · 主会话交办★):
  把「C4 那 45 行」的 `c4_disposition` (★老板那一栏★) 落表 ⇒ 落成【落地层】(盖章层)

★★**为什么现在能落 (★挂起条件已全解除·逐条有盘上依据★)★★**:
  ① ★**C4 本身**: 老板 2026-12-01 09:19 逐字「A组3选择C4」⇒ SC = C4
     (★`state/fragments/pm.yaml` need key `boss_optionC_board_shape_layer_decision_20261129`★)
     ⇒ C4 = 不归零 · 按三桶分级放行 + 遗留清单显式登记投板
  ② ★**几何版本**: 老板 2026-12-02 09:47 逐字「A组1按甲方案走」⇒ 上位轴 = 甲 (B160x100)
     (★need key `boss_u1_upper_axis_board_trip_physical_product`★) ⇒ 几何 = G1 = 现役板那一版
     (★表上 `geometry_version` 戳已于 2026-12-02 10:3x 盖上·md5 `bd14bb16…`★)
  ③ ★**Q3 启动存储档**: 老板 2026-12-02 09:47 逐字「B组按建议默认值全过」⇒ Q3 = 分档落
     (★默认档① 只 ADB push + 同批开放② 外挂 SPI-NOR≥128MiB·PCB 层零动作·不锁死★)
     (★need key `q3_storage_and_audio` · 在 `state/fragments/hw.yaml`★)
     ⇒ ⇒ `SPI_SCLK_BOOT` / `SPI_MOSI_BOOT` / `SPI_MISO_BOOT` 三行的条件式消解
  ④ ★**CAM 键做不做**: 老板 2026-12-02 09:47 同上一句 ⇒ CAM 键 = 做
     (★need key `iss427_key_cam_gate_removal_conditioned_on_product_decision`★)
     ⇒ ⇒ `KEY_CAM` 一行的条件式消解

★★**硬边界 (逐条机器自证·fail-closed)★★**:
  ① 零写板 (板三证 md5/size/mtime_ns 跑前跑后逐字比对)
  ② ★**零代拍**: 处置词汇表逐条抄 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` §4-1 的
     per-bucket 处置列 (「必须布通」/「接受不布通」/「不许默默带过」) ⇒ 零自创词
  ③ ★**桶值来源 = ISS-428 的落桶真源** (45 行表现算层) ⇒ 41 行一个字节不改
     ⇒ 只有 4 条条件行按 ③/④ 的裁决回改 (且回改依据逐条记在落地文件里)
  ④ ★**落地文件引用的老板裁决原文必须在盘上核得到** (读 `state/fragments/*.yaml` 逐字找)
     ⇒ 核不到 ⇒ 当场退出 (无据不盖章)
  ⑤ 零改已签收真相页正文 (ISS-424 页 / ISS-427 页只读引用)
  ⑥ 零改闸判据方向 · 零外发 · 零 spawn · 零写别人的分片 · 零改台账
  ⑦ 本脚本只写 3 个新文件 (落地 JSON + 遗留清单 JSON + 遗留清单 MD) ⇒ 表本体由生成器盖

用法:
    python3 state/_apply_20261203_2100_c4_disposition_landing_45.py
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "SW", "tools"))

import build_c4_bucket_table as G          # noqa: E402  ★同仓生成器·只读调用★
import yaml                                  # noqa: E402

LANDING_REL = "logs/iss428/c4_disposition_landing_45.json"
LEGACY_JSON_REL = "logs/iss428/c4_legacy_list_45.json"
LEGACY_MD_REL = "logs/iss428/c4_legacy_list_45.md"
TABLE_REL = "logs/iss428/c4_bucket_table_45.json"
BOARD_REL = "HW/PCB/demo_mainboard.kicad_pcb"
TAG = "bak_20261203_2100_c4_disposition_landing_45"
# ★**ISS-433 真相页 (★已签收★) · 它的逐行表里有【臂里已连通】那一列 ★**
PREMISE_REL = "SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md"


def arm_routable_set():
    """★**从 ISS-433 真相页的逐行表里读出「臂里已连通 = 是」的网名** (★机器读·零手抄★)

    ★**为什么要读它**: ★**那 24 条「不可布」里有 12 条, 官方锚点臂实测是连上的** ⇒
    ★**⇒「不可布」这个推论被推翻** ⇒ ★**板那一趟布的时候先试这 12 条 · 布通则从遗留清单划掉** ★
    ★**但桶值重算是老板那一栏 (ISS-433 §7) ⇒ 本趟【不代拍重算】⇒ 只把冲突逐条带进清单** ★
    """
    import re as _re
    out = {}
    with open(os.path.join(ROOT, PREMISE_REL), encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            m = _re.match(r"^\|\s*(\d+)\s*\|\s*`([A-Za-z0-9_]+)`\s*\|\s*\*\*(\S+?)\*\*\s*\|", line)
            if not m:
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) > 5 and cells[5].strip("* ") == "是":
                out[m.group(2)] = dict(line=i, idx=int(m.group(1)))
    return out


def board_fp():
    fp = os.path.join(ROOT, BOARD_REL)
    st = os.stat(fp)
    with open(fp, "rb") as fh:
        return dict(md5=hashlib.md5(fh.read()).hexdigest(), size=st.st_size, mtime_ns=st.st_mtime_ns)


def frag_blob(rel, key):
    """★从分片台账里把某条 need/answer 的原文抓出来 (★只读★)"""
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        d = yaml.safe_load(fh) or {}
    for bucket in ("needs_from", "answers"):
        for rec in d.get(bucket) or []:
            if (rec.get("key") or "") == key:
                return " ".join(str(v) for v in rec.values() if isinstance(v, str)), rec
    return "", None


def need_decision(key):
    """★全分片找这条裁决的原文 (★need 键在哪个分片就在哪个分片★)"""
    fdir = os.path.join(ROOT, "state", "fragments")
    for fn in sorted(os.listdir(fdir)):
        if not fn.endswith(".yaml"):
            continue
        blob, rec = frag_blob(os.path.join("state", "fragments", fn), key)
        if rec is not None:
            return fn, blob, rec
    return None, "", None


def atomic_write(rel, text):
    fp = os.path.join(ROOT, rel)
    if os.path.exists(fp):
        shutil.copy2(fp, "%s.%s" % (fp, TAG))
    tmp = fp + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, fp)
    return fp


# ═══════════════════════════════════════════════════════════════════════════
# 1) 老板裁决 (★逐条在盘上核原文·核不到就退出★)
# ═══════════════════════════════════════════════════════════════════════════
DECISIONS = [
    dict(key="boss_optionC_board_shape_layer_decision_20261129",
         must_contain="SC = C4",
         decided_at="2026-12-01T09:19+08:00",
         meaning="★**C4 = 不归零 · 按「可布 / 不可布 / 不可判」分级放行 + 遗留清单显式登记投板** ★"),
    dict(key="boss_u1_upper_axis_board_trip_physical_product",
         must_contain="A组1按甲方案走",
         decided_at="2026-12-02T09:47+08:00",
         meaning="★**上位轴 = 甲 (B160x100 / 8 层 / 1.60) ⇒ 几何版本 = G1 = 现役板那一版** ★"),
    dict(key="q3_storage_and_audio",
         must_contain="只 ADB push",
         decided_at="2026-12-02T09:47+08:00",
         meaning="★**Q3 启动存储档 = 分档落 (默认档① 只 ADB push + 同批开放② 外挂 SPI-NOR≥128MiB·PCB 层零动作·不锁死)** ★"),
    dict(key="iss427_key_cam_gate_removal_conditioned_on_product_decision",
         must_contain="CAM 键 = 做",
         decided_at="2026-12-02T09:47+08:00",
         meaning="★**CAM 键 = 做 ⇒ 条件未触发 ⇒ SW 侧那道闸一行不动** ★"),
]

# ═══════════════════════════════════════════════════════════════════════════
# 2) 4 条条件行的回改 (★每条都指名它的裁决键 + 字串 + 后果★)
# ═══════════════════════════════════════════════════════════════════════════
OVERRIDES = {
    "SPI_SCLK_BOOT": dict(
        decision_key="q3_storage_and_audio", must_contain="只 ADB push",
        bucket_c4="可布", fw_verdict="不用",
        death_cause_after=("★**已由老板 2026-12-02 09:47 拍定** (Q3 = 分档落 · 默认档① 只 ADB push + 同批开放② 外挂 SPI-NOR) "
                           "⇒ 原死因「q3_storage_and_audio 待老板拍」已消 ★"),
        death_cause_owner_after="布线器侧 (算法自解)",
        fw_impact=("★**默认档① (只 ADB push) ⇒ J_BOOT1 整件 DNP ⇒ 本档下该腿无功能后果** ★ "
                   "★**若切档② (外挂 SPI-NOR) ⇒ 该腿断 = 砖** ⇒ 但老板拍的是「同批开放②·PCB 层零动作·不锁死」 "
                   "⇒ ★**板只改一次 ⇒ 本板按「必须布通」落 ⇒ 将来切档不用改板** ★"),
        note=("★**本行按老板的【默认档①】落 (fw=不用)**, 但桶按【可布】⇒ 处置 = 必须布通 ⇒ "
              "★**档② 启用时该腿已布通 ⇒ 不锁死·不用改板** ★")),
    "SPI_MOSI_BOOT": dict(
        decision_key="q3_storage_and_audio", must_contain="只 ADB push",
        bucket_c4="可布", fw_verdict="不用",
        death_cause_after=("★**已由老板 2026-12-02 09:47 拍定** (Q3 = 分档落 · 默认档① 只 ADB push + 同批开放② 外挂 SPI-NOR) "
                           "⇒ 原死因「q3_storage_and_audio 待老板拍」已消 ★"),
        death_cause_owner_after="布线器侧 (算法自解)",
        fw_impact=("★**同 SPI_SCLK_BOOT** (默认档① 无功能后果 · 档② 断了=砖 · 本板必须布通 ⇒ 切档不用改板) ★"),
        note="★**同 SPI_SCLK_BOOT** ★"),
    "SPI_MISO_BOOT": dict(
        decision_key="q3_storage_and_audio", must_contain="只 ADB push",
        bucket_c4="可布", fw_verdict="不用",
        death_cause_after=("★**已由老板 2026-12-02 09:47 拍定** (Q3 = 分档落 · 默认档① 只 ADB push + 同批开放② 外挂 SPI-NOR) "
                           "⇒ 原死因「q3_storage_and_audio 待老板拍」已消 ★"),
        death_cause_owner_after="布线器侧 (算法自解)",
        fw_impact=("★**同 SPI_SCLK_BOOT** (默认档① 无功能后果 · 档② 断了=砖 · 本板必须布通 ⇒ 切档不用改板) ★"),
        note="★**同 SPI_SCLK_BOOT** ★"),
    "KEY_CAM": dict(
        decision_key="iss427_key_cam_gate_removal_conditioned_on_product_decision", must_contain="CAM 键 = 做",
        bucket_c4="可布", fw_verdict="用",
        death_cause_after=("★**已由老板 2026-12-02 09:47 拍定** (CAM 键 = 做) ⇒ 原死因「产品做不做 CAM 键」已消 "
                           "⇒ ★**剩余 = `SW_KEY_CAM` 型号仍待定 (★落表侧的事·随「板那一趟」同批★)** ★"),
        death_cause_owner_after="布线器侧 (算法自解)",
        fw_impact=("★**CAM 键 = 做 ⇒ SW 侧须读 `SW_KEY_CAM` (GPIO 边沿 + RC 消抖 + 长按)** ⇒ "
                   "★**该腿断 = CAM 键失灵** ⇒ ★**老板拍『做』⇒ 条件未触发 ⇒ SW 侧那道闸一行不动 (`KEY_CAM` 仍在必检网表里·这是正确状态)** ★"),
        note=("★**按老板拍「做」落 (fw=用 · FW 判据 = GPIO 边沿 + RC 消抖 + 长按)** ★ "
              "★**探针实测: `C_KEY_CAM` / `SW_KEY_CAM` 现在仍标 DNP ⇒ 落表侧要改 (★随「板那一趟」同批·本表不代改★)** ★")),
}

# ═══════════════════════════════════════════════════════════════════════════
# 3) 处置词汇表 (★逐条抄 §4-1 的 per-bucket 处置列·零自创★)
# ═══════════════════════════════════════════════════════════════════════════
DISP = {
    "可布": ("必须布通", False,
             "§4-1 可布行: 「有 [实测] 布线可行性读数说它能布通 ⇒ ★**C4 放行的前提是它必须布通** ★」"
             " ⇒ 处置 = 必须布通 ⇒ 不进遗留清单 (若最终没布通 ⇒ 那是缺陷 ⇒ 要走 C1/C2/C3 而不是 C4)"),
    "不可布": ("接受不布通·进遗留清单", True,
               "§4-1 不可布行: 「有 [实测] 读数说它布不通 ⇒ ★**C4 放行时接受它不布通** ★」"
               " ⇒ 处置 = 接受不布通 ⇒ 进遗留清单 ⇒ 必须显式登记 + 必须附固件侧后果"),
    "不可判": ("不许默默带过·须先拍板", False,
               "§4-1 不可判行: 「两侧任一没有结论 ⇒ ★**既不许当可布, 也不许进遗留清单** ★」"
               " ⇒ 处置 = 不许默默带过 ⇒ 必须先拍板 / 先补数据, 再定"),
}


def main():
    fp_before = board_fp()

    # ---- 3.1 裁决原文逐条在盘上核 (★核不到 ⇒ 退出·无据不盖章★) ----
    gov = []
    for d in DECISIONS:
        fn, blob, rec = need_decision(d["key"])
        if rec is None:
            print("★[退出] 裁决 %s 在 state/fragments/ 里找不到 ⇒ 无据不盖章" % d["key"])
            return 1
        if d["must_contain"] not in blob:
            print("★[退出] 裁决 %s 的盘上原文不含 %r ⇒ 无据不盖章" % (d["key"], d["must_contain"]))
            return 1
        g = dict(d)
        g["fragment"] = "state/fragments/%s" % fn
        g["verified_phrase"] = d["must_contain"]
        gov.append(g)
        print("  [裁决] %-58s %s · %s" % (d["key"], d["decided_at"], d["must_contain"]))

    # ---- 3.2 现算层 (★ISS-428 的落桶真源·不带落地层★) ----
    src = G.load_sources()
    table, probs, _ = G.build_table(src, None)
    if probs:
        print("★[退出] 现算层自检不过 %d 条: %s" % (len(probs), probs[:3]))
        return 1
    if len(table) != 45:
        print("★[退出] 现算层 %d 行 ≠ 45" % len(table))
        return 1
    impact = {r["net"]: r for r in src["block424"]["rows"]}
    arm = arm_routable_set()

    # ---- 3.3 逐行落处置 ----
    rows = []
    for r in table:
        idx, net = r["idx"], r["net"]
        ov = OVERRIDES.get(net)
        bucket = ov["bucket_c4"] if ov else r["bucket_c4"]
        fw = ov["fw_verdict"] if ov else r["fw_verdict"]
        disp, legacy, rule = DISP[bucket]
        imp = ov["fw_impact"] if ov else (impact.get(net, {}).get("fw_impact") or "")
        if legacy and not imp.strip():
            print("★[退出] #%s %s 落遗留清单但没有固件侧后果 (★R2: 不可布必须写后果★)" % (idx, net))
            return 1
        arm_flag = bool(bucket == "不可布" and net in arm)
        arm_ref = ("%s:%d · 机器闸 `SW/tools/check_c4_geometry_premise.py` T3"
                   % (PREMISE_REL, arm[net]["line"])) if arm_flag else ""
        rows.append(dict(
            idx=idx, net=net,
            arm_routable_conflict=arm_flag,
            arm_conflict_ref=arm_ref,
            arm_conflict_note=("★**官方锚点臂实测已连通 ⇒ 「不可布」这个推论被推翻** ⇒ "
                               "★**板那一趟先试布 · 布通则从遗留清单划掉** ★ "
                               "★**桶值重算是老板那一栏 (ISS-433 §7) ⇒ 本趟按 ISS-428 落桶真源落 · 不代拍重算** ★"
                               if arm_flag else ""),
            bucket_c4_computed=r["bucket_c4"], fw_verdict_computed=r["fw_verdict"],
            bucket_c4=bucket, fw_verdict=fw,
            c4_disposition=disp, legacy=legacy, basis=rule,
            fw_impact=imp,
            fw_impact_source=("★老板裁决 + ISS-424 条件式原文★" if ov else "ISS-424 页 45 行表 (已签收真相页·逐字)"),
            death_cause=r.get("death_cause") or "",
            death_cause_after=(ov["death_cause_after"] if ov else None),
            death_cause_owner=r.get("death_cause_owner") or "",
            death_cause_owner_after=(ov["death_cause_owner_after"] if ov else None),
            confidence=r.get("confidence") or "",
            endpoints=r.get("endpoints") or "",
            domain=(impact.get(net, {}).get("domain") or ""),
            highspeed=bool(impact.get(net, {}).get("highspeed")),
            conditional=(r.get("conditional") or ""),
            note=(ov["note"] if ov else ""),
            override=(None if not ov else dict(
                decision_key=ov["decision_key"], must_contain=ov["must_contain"],
                bucket_c4_from=r["bucket_c4"], bucket_c4_to=bucket,
                fw_verdict_from=r["fw_verdict"], fw_verdict_to=fw)),
        ))

    # ---- 3.4 遗留清单 (★不可布 24 条·必须附后果·必须显式登记投板★) ----
    legacy_rows = [r for r in rows if r["legacy"]]
    buckets = {}
    for r in rows:
        buckets[r["bucket_c4"]] = buckets.get(r["bucket_c4"], 0) + 1
    if buckets.get("不可判"):
        print("★[退出] 落完还有 %d 条「不可判」⇒ 必须先拍板 (★不许默默带过★)" % buckets["不可判"])
        return 1

    landing = dict(
        schema="c4-disposition-landing/v1",
        landing_id="c4-disposition-45-2026-12-03",
        landed_at=time.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
        landed_by="moli · cron 5bd48f25 lane (★主会话 2026-12-03 交办 · 代 main 落表·只落这一栏★)",
        table=TABLE_REL,
        legacy_list=LEGACY_JSON_REL,
        what_this_is=("★**这 45 行的 `c4_disposition` = 老板那一栏** (★真相页 §4-3 列定义: "
                      "「`c4_disposition` = 放行处置 (★老板拍★)」★) ⇒ ★**本文件是那 45 行的落地层 "
                      "(盖章层·记录老板裁决的逐条出处)** ★"),
        governing_decisions=gov,
        disposition_vocabulary={k: dict(bucket=b, legacy=lg, rule=rl) for b, (k, lg, rl) in DISP.items()},
        rules=[
            "★**处置逐条出自 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` §4-1 的 per-bucket 处置列** ⇒ 零自创词 ★",
            "★**桶值 = ISS-428 的落桶真源 (45 行表现算层)** ⇒ 41 行一个字节不改 ★",
            "★**4 条条件行按老板裁决回改**: `SPI_SCLK_BOOT`/`SPI_MOSI_BOOT`/`SPI_MISO_BOOT` (Q3) + `KEY_CAM` (CAM 键) ★",
            "★**「不可布 ⇒ 进遗留清单 + 必须附固件侧后果」** (★R2: 不可布必须写后果★) ⇒ 24 条后果逐条来自 ISS-424 页 ★",
            "★**「不可判 ⇒ 既不许当可布, 也不许进遗留清单」** ⇒ 本次落完后「不可判」= 0 条 ★",
        ],
        overrides={k: dict(decision_key=v["decision_key"], must_contain=v["must_contain"],
                            bucket_c4=v["bucket_c4"], fw_verdict=v["fw_verdict"],
                            death_cause_after=v["death_cause_after"],
                            death_cause_owner_after=v["death_cause_owner_after"],
                            fw_impact=v["fw_impact"], note=v["note"])
                   for k, v in OVERRIDES.items()},
        rows=rows,
        counts=dict(rows=len(rows), buckets=buckets, legacy=len(legacy_rows),
                    dispositions={d: sum(1 for r in rows if r["c4_disposition"] == d)
                                  for d in sorted(set(r["c4_disposition"] for r in rows))}),
    )

    # ---- 3.5 写盘 (★原子写 + 备份·零 /tmp★) ----
    atomic_write(LANDING_REL, json.dumps(landing, ensure_ascii=False, indent=1) + "\n")

    legacy_doc = dict(
        schema="c4-legacy-list/v1",
        legacy_id="c4-legacy-list-45-2026-12-03",
        generated_at=landing["landed_at"],
        generated_from=LANDING_REL,
        boss_decision=("★**老板 2026-12-01 09:19「A组3选择C4」⇒ SC = C4** ⇒ ★**不归零 · 带遗留清单投板** ★ "
                       "⇒ ★**代价已认: 必须在 Gerber 评审页显式登记, 不许默默带过** "
                       "(`HW/PCB/LAYOUT_FIX_SPEC.md` §方案 C·C4 行) ★"),
        rule="★**C4 放行时接受它不布通 ⇒ 进遗留清单 ⇒ 必须显式登记 + 必须附固件侧后果** ★",
        count=len(legacy_rows),
        rows=[dict(idx=r["idx"], net=r["net"], endpoints=r["endpoints"], domain=r["domain"],
                   highspeed=r["highspeed"], death_cause=r["death_cause"],
                   owner=r["death_cause_owner"], fw_impact=r["fw_impact"],
                   c4_disposition=r["c4_disposition"], confidence=r["confidence"],
                   conditional=r["conditional"],
                   arm_routable_conflict=r["arm_routable_conflict"],
                   arm_conflict_ref=r["arm_conflict_ref"],
                   arm_conflict_note=r["arm_conflict_note"])
              for r in legacy_rows],
        arm_routable_conflict_count=sum(1 for r in legacy_rows if r["arm_routable_conflict"]),
        arm_routable_conflict_note=("★**这 %d 条在「官方锚点臂」实测里是连上的** ⇒ 「不可布」这个推论被推翻 "
                                     "(★ISS-433 真相页逐行表的「臂里已连通」列·机器读★) ⇒ "
                                     "★**板那一趟布的时候先试它们 · 布通则从本清单划掉** ★ "
                                     "★**但桶值重算是老板那一栏 (ISS-433 §7) ⇒ 本清单按 ISS-428 落桶真源落 · 不代拍重算** ★"
                                     % sum(1 for r in legacy_rows if r["arm_routable_conflict"])),
    )
    atomic_write(LEGACY_JSON_REL, json.dumps(legacy_doc, ensure_ascii=False, indent=1) + "\n")

    L = []
    L.append("# C4 遗留清单 · 投板显式登记 (★45 行里的「不可布」%d 条★)" % len(legacy_rows))
    L.append("")
    L.append("> ★**这是老板 C4 决定要求的「遗留清单显式登记投板」的清单本体** ★")
    L.append("> ★**老板裁决**: 2026-12-01 09:19 逐字「A组3选择C4」⇒ ★**SC = C4 = 不归零 · "
             "带遗留清单投板** ★ (★`state/fragments/pm.yaml` need key "
             "`boss_optionC_board_shape_layer_decision_20261129`★)")
    L.append("> ★**代价 (老板一并认了)**: ★**带未布线投板 ⇒ 必须在 Gerber 评审页显式登记, 不许默默带过** ★ "
             "(`HW/PCB/LAYOUT_FIX_SPEC.md` §方案 C·C4 行)")
    L.append("> ★**口径**: 处置 = 「%s」 (★真相页 `SW/BOARD_ONEPASS_UNC45_FW_USAGE_AND_C4_GRADING.md` §4-1 的 per-bucket 处置列★)"
             % legacy_rows[0]["c4_disposition"])
    L.append("> ★**落地层**: `%s` · 机器可读: `%s`" % (LANDING_REL, LEGACY_JSON_REL))
    L.append("")
    L.append("## 逐条清单 (★%d 条·每条都带固件侧后果★)" % len(legacy_rows))
    L.append("")
    L.append("| # | 网名 | 端点 | 域 | 高速 | 死因 (不可布) | 固件侧后果 (不布通缺什么) | 归属 | 置信度 | 处置 | 臂里已连通 (ISS-433) |")
    L.append("|---:|---|---|---|:--:|---|---|---|---|---|---|")
    for r in legacy_rows:
        L.append("| %s | `%s` | `%s` | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["idx"], r["net"], (r["endpoints"] or "").replace("|", "\\|"),
            (r["domain"] or "").replace("|", "\\|"), "是" if r["highspeed"] else "",
            (r["death_cause"] or "").replace("|", "\\|"),
            (r["fw_impact"] or "").replace("|", "\\|"),
            (r["death_cause_owner"] or "").replace("|", "\\|"),
            r["confidence"] or "", r["c4_disposition"],
            ("★**是** ⇒ 先试布" if r["arm_routable_conflict"] else "否")))
    L.append("")
    L.append("## ★★一条必须一起带过去的既有发现 (★ISS-433·逐条机器读·零手抄★)★★")
    L.append("")
    L.append("★**这 %d 条在「官方锚点臂」实测里是连上的** ⇒ ★**「不可布」这个推论被推翻** ⇒ "
             "★**板那一趟布的时候先试它们 · 布通则从本清单划掉** ★" % sum(1 for r in legacy_rows if r["arm_routable_conflict"]))
    L.append("")
    L.append("- ★**出处**: `SW/BOARD_ONEPASS_C4_GEOMETRY_PREMISE.md` 逐行表的「臂里已连通」列 "
             "(★机器闸 `SW/tools/check_c4_geometry_premise.py` T3 同口径·今天仍红·12 行·宽口径★)")
    L.append("- ★**本清单的桶值按 ISS-428 落桶真源落** ⇒ ★**桶值重算是老板那一栏 (ISS-433 §7) ⇒ 本趟不代拍重算** ★")
    L.append("")
    L.append("## 遗留清单之外的 %d 条 (★桶 = 可布 ⇒ 处置 = 必须布通 ⇒ 不进本清单★)"
             % (len(rows) - len(legacy_rows)))
    L.append("")
    L.append("★**那 %d 条在「板那一趟」里是【必须布通】的硬要求** ⇒ 若最终没布通 ⇒ ★**那是缺陷 ⇒ 要走 C1/C2/C3 而不是 C4** ★"
             % (len(rows) - len(legacy_rows)))
    L.append("")
    L.append("## 本清单的边界 (★自证★)")
    L.append("")
    L.append("- ★**零写板**: 板三证跑前跑后逐字未动 (`%s` / %s B / mtime_ns %s) ★"
             % (fp_before["md5"], fp_before["size"], fp_before["mtime_ns"]))
    L.append("- ★**零代拍**: 处置词汇逐条抄 §4-1 · 桶值 = ISS-428 落桶真源 · 4 条条件行的回改依据逐条记在落地文件里 ★")
    L.append("- ★**零改已签收真相页正文** · ★**零改闸判据方向** · ★**零外发** · ★**零 spawn** · ★**零写别人的分片** ★")
    L.append("- ★**本清单必须挂到 Gerber 评审页才算「显式登记」** ⇒ ★**Gerber 评审页还不存在 ⇒ "
             "挂载位置 = main 的地界 (ISS-424 Q-H / ISS-427 Q-9 原文: 「挂不挂/怎么排版由 main 定」)** ★")
    atomic_write(LEGACY_MD_REL, "\n".join(L) + "\n")

    # ---- 3.6 自证 ----
    fp_after = board_fp()
    if fp_after != fp_before:
        print("★[退出] 板指纹变了 ⇒ 违反零写板")
        return 1
    chk = json.load(open(os.path.join(ROOT, LANDING_REL), encoding="utf-8"))
    if len(chk["rows"]) != 45 or len([r for r in chk["rows"] if r["legacy"]]) != len(legacy_rows):
        print("★[退出] 回读落地文件不自洽")
        return 1
    print("  [落地] %s (%d 行 · 桶 %s · 处置 %s)" % (
        LANDING_REL, len(chk["rows"]), chk["counts"]["buckets"], chk["counts"]["dispositions"]))
    print("  [遗留] %s · %s (%d 条)" % (LEGACY_JSON_REL, LEGACY_MD_REL, len(legacy_rows)))
    print("  [板] md5 %s / %s B / mtime_ns %s (跑前跑后逐字未动)" % (
        fp_after["md5"], fp_after["size"], fp_after["mtime_ns"]))
    print("OK 落地层 + 遗留清单落盘完毕 (★表本体由生成器盖·下一步: 重跑生成器★)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
