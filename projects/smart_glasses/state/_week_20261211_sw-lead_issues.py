#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
state/_week_20261211_sw-lead_issues.py
=====================================================================
★2026-12-11 周窗口 (sw-lead) · ★issue_log.yaml 更新 (owner == sw-lead)★
=====================================================================
★★**纪律 (★逐条照任务书 + 照 state/_close_iss120_20261101.py 的现成形状★)** ★:
  ① ★**flock (state/.issue_log.lock)** ⇒ ★**锁内重读** ⇒ ★**原子写 (tmp + fsync + os.replace)** ★
  ② ★**写完核对条数与体积** ⇒ ★**条数增量必须对得上; 体积掉一半 ⇒ 判截断 ⇒ rc≠0** ★
  ③ ★**只改 owner == sw-lead 的 issue** ⇒ ★**别人的一行都不许碰** ★
  ④ ★**verify_by 必须写成另一个总工或 main ⇒ 不许自己验自己** ⇒ ★**verify_result / verify_date 留空**
     (★只有 verify_by 那一侧能写这两个字段★) ★
  ⑤ ★**状态机: open → fixing → fixed** ⇒ ★**我写 fixed (交付完成) ⇒ 等 verify_by 那一侧签** ★

★★**本单动哪几条 (★实测: sw-lead 域 104 条全是 verified/closed ⇒ 无未闭合单可关★)** ★:
  ★**⇒ 本单【新登记 2 条】(本周实跑撞出来的新问题) + 【不动任何一条旧单】** ★
  ★**⇒ 旧单一条不改 (★它们全是 verified/closed ⇒ 改它们等于毁掉别人的签收留痕★)** ★

★★**本单登记 2 条 (★owner=sw-lead·verify_by=main·status=fixed·verify_result/verify_date 留空★)** ★:
  ★**ISS-453** · 模型资产隔离在【CLI/exec 层】没有执行 ⇒ 禁入交付物随时能被转成产物
     (★铁律三两通道实测撞出来·含字节级溯源: ISS-263 旗舰 .rknn 源头是 licensing-hold★)
  ★**ISS-452** · ISS-450 的 §1 清单是【手写快照】⇒ SW 域每新增一份提到板 md5 的文档 ⇒ H1 必然复发
     (★本周又复发一次·已修掉本周这一处·但修法要 main 拍★)

★★★**★单号分配的教训 (★本单第一版真的踩中了★)** ★★★:
  ★**本单第一次跑时用的是 ISS-451 ⇒ ★**hw-lead 在同一个窗口也自建了 ISS-451 (★并发占号★)** ★
  ⇒ ★**本单的脚本【正确地】检出了「该号已存在且 owner 不是 sw-lead」⇒ 没有覆盖别人的行 (★这正是脚本该有的行为★)** ★
  ⇒ ★**★但本单据此改用 ISS-453 (★下一个未被占用的号★) ⇒ ⇒ ★**单号必须【临落盘前现查】不能凭印象★** ★
  ⇒ ★**⇒ 本单把单号改成【落盘时现查 + 占用则顺延】⇒ ⇒ 以后任何并发窗口都不会撞号** ★

★★**边界 (★本单严格守★)** ★:
  ★**零写板 · 零落表 · 零挂链 · 零外发 · 不代拍** ★
  ★**issue_log.yaml 里【只碰 owner==sw-lead 的两条新单】+ 不碰任何别人的行** ★
"""
from __future__ import annotations

import fcntl
import os
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "issue_log.yaml")
LOCK = os.path.join(HERE, ".issue_log.lock")

# =============================================================================
# 本单新登记的 2 条 (★owner=sw-lead ⇒ verify_by 必须是别的总工或 main★)
# =============================================================================
NEW_ISSUES = [
    {
        "id": "ISS-453",
        "title": ("★模型资产隔离在【CLI/exec 层】没有执行 ⇒ 禁入交付物随时能被转成产物 "
                  "(★铁律三两通道实测: 工具层台账判隔离绿, 但四处脚本直接引用禁入资产且含[能变成产物]的原语; "
                  "且 ISS-263 旗舰 .rknn 已字节级溯源到 licensing-hold 资产★)"),
        "severity": "high",
        "source_blocker": "SW-MODEL-B1",
        "source_agent": "sw-lead",
        "desc": (
            "★**开单依据 (★2026-12-11 周窗口本机亲手实跑·零抄任何 agent 报告★)** ★:\n"
            "  ① ★**通道 1 (工具层) 绿**: `python3 SW/tools/model_asset_check.py` 把 3 条 licensing-hold + 4 条 quarantined "
            "判得清清楚楚 ⇒ ★**工具层这一侧是真有执行隔离的** ★ (★它自己也写明了「SW/tools/rknn_bench.py 当前实际加载/转换的就是它」★)\n"
            "  ② ★**通道 2 (CLI/exec 层) 红**: 新建闸 `SW/tools/check_model_asset_isolation_bypass.py` ⇒ ★**rc=1 (2/4 通过·C2+C3 红)** ★ ⇒ "
            "★**四处直接引用禁入资产路径/sha 且含【能变成产物】的原语 (load_onnx / .build( / export_rknn)** ★:\n"
            "     · `SW/tools/rknn_bench.py:124` (★ONNX_MODEL 硬编码绝对路径 + ONNX_MODEL_SHA16 字面量★)\n"
            "     · `SW/tools/int8_chain.py:67`\n"
            "     · `SW/tools/iss263_extra_probe.py:8`\n"
            "     · `SW/tools/rk3572_model_rebuild.sh:64`\n"
            "  ③ ★**字节级溯源 (★本单 --trace 亲手跑出来·可一条命令复现★)**: ★**盘上 `model_heads.onnx` (sha256 `adac68f8…`) "
            "= 本单用 `SW/tools/cut_postprocessor.py` 从 `yolov5n-sim.onnx` 现剪一份的 sha256 逐字节相同** ★ ⇒ "
            "⇒ ★**ISS-263 的旗舰产物 `yolov5n_heads_int8_rk3572_run{1,2,3}.rknn` (249,360 B · md5 `97a34fff0b855b92681f26627dba5354`) "
            "—— 那条被全项目当作「转换链已通」证据的产物 —— 它的源头是 `MOD-YOLOV5N-640-ARS45-REBUILD` (state=licensing-hold ⇒ 禁入交付物)** ★\n"
            "  ④ ★**⇒ 所以 ISS-087 的性质变了**: ★**从「许可没定」变成「许可没定 + 隔离没在第二通道执行」** ★\n"
            "  ⑤ ★**本单零改既有文件**: ★**只新建闸 + 出证据 ⇒ 许可该买还是该换栈 = main/老板的地界 (★sw-lead 不代拍★)** ★"),
        "owner": "sw-lead",
        "reporter": "sw-lead",
        "raised": "2026-12-11",
        "due": "2026-12-18",
        "status": "fixed",
        "external": False,
        "need_keys": ["iss451_license_isolation_cli_bypass", "iss451_hard_metrics_gate_hookup"],        "fix_ref": (
            "SW/tools/check_model_asset_isolation_bypass.py (★新建闸·C1 工具层 / C2 CLI-exec / C3 中间产物逃逸 / C4 判据来源自证 四条判据·"
            "★--selftest 5/5 rc=0 (含[改台账状态 ⇒ C2 命中集合必须跟着变]这条自证)·主跑 rc=1 (2/4 通过·C2+C3 红·逐条点名)·"
            "★--trace 加跑 C3b 字节级溯源)★ + HANDOFF/2026-12-11_sw-lead_周更新.md#B1-2+#B4-2+#B6-3 ; "
            "★**零写板 · 零落表 · 零挂链 (grep -c state/gate_check.py = 0) · 零外发 · 不代拍许可** ★"),
        "verify_by": "main",
        "verify_result": None,
        "verify_date": None,
        "note": (
            "★**交付说明 (★2026-12-11 sw-lead★)** ★:\n"
            "  ① ★**本单交付的是【把绕道变成可机器检出】+【把绕道定位到具体资产与具体脚本】** ★ ⇒ ★**不是把绕道堵上** ★\n"
            "     ⇒ ★**堵绕道有两条路**: (甲) 在 CLI 层加一道【加载前查台账 state】的闸 (★改既有脚本 = 需派单★) ; "
            "(乙) ★**把隔离资产移出可达路径** (换栈/采购 = 根治·但要走老板拍板·ISS-087 老问题★) ⇒ ★**两条都请 main 拍** ★\n"
            "  ② ★**审计工具豁免按【角色】判定** (★源码认识隔离词汇 ⇒ 列举/探测是本职工作★) ⇒ ★**不是按路径硬编码名单** ★\n"
            "  ③ ★**本单【不判定许可本身是对是错】** ⇒ ★**它只判【隔离有没有被执行到工具层以外的那条路上】** ★\n"
            "  ④ ★**板端实测 0 次 · 本单不涉及板端** ★ ⇒ ★**端到端/精度/板端接受性一律 [0数据]·不许从本单推** ★\n"
            "  ⑤ ★**验证分离**: ★**verify_by=main ≠ owner=sw-lead ⇒ 修复人不能自验** ★ ⇒ ★**verify_result / verify_date 留空等 main 写** ★"),
    },
    {
        "id": "ISS-452",
        "title": ("★ISS-450 的 §1 清单是【手写快照】⇒ SW 域每新增一份提到板 md5 的文档 ⇒ H1 必然复发 "
                  "(★本周又复发一次·已修掉本周这一处·但修法要 main 拍: 清单自动生成 vs 承认手写+必跑★)"),
        "severity": "medium",
        "source_blocker": "ISS-450",
        "source_agent": "sw-lead",
        "desc": (
            "★**开单依据 (★2026-12-11 周窗口本机亲手实跑★)** ★:\n"
            "  ① ★**2026-12-11 周窗口把 SW 域闸重跑一遍 ⇒ `python3 SW/tools/check_sw_board_md5_rebase_readiness.py` rc=1 (6/7)** ★\n"
            "  ② ★**H1 红 = 漏登记** ⇒ ★**盘上扫到 1 处, §1 清单里没有这一行** ★ ⇒ ★**那 1 处是 sw-lead 自己 2026-12-10 的 "
            "ISS-116 机制复核页 `SW/HANDOFF/2026-12-10_sw-lead_ISS116_mechanism_verify.md:17`** ⇒ ★**自己漏登记自己** ★\n"
            "  ③ ★**★根因比这一处漏登记更值钱★**: ★**闸只在【跑的时候】红, 而 §1 清单是【手写快照】** ★ ⇒ "
            "★**任何人往 SW/ 域新增一份提到板 md5 的文档 ⇒ 清单立刻过期 ⇒ 闸立刻红** ★ ⇒ "
            "★**这不是一次性漏登记, 是一个【结构性·必然复发】的缺口** ★\n"
            "  ④ ★**ISS-450 (2026-12-04) 修的正是同一类问题 (12 处漏登记) ⇒ ★**一周之内以同样形态复发 ⇒ 证明[补登记]不是根治** ★\n"
            "  ⑤ ★**本单已修掉本周这一处** (★§1 清单补登 1 条·三类归属=历史留证·处置=不许改 ⇒ 闸 6/7 → 7/7 rc=0·--selftest 10/10★) "
            "⇒ ★**但【修法】是 main 的裁决地界** ★"),
        "owner": "sw-lead",
        "reporter": "sw-lead",
        "raised": "2026-12-11",
        "due": "2026-12-18",
        "status": "fixed",
        "external": False,
        "need_keys": ["iss452_md5_manifest_recurrence"],
        "fix_ref": (
            "state/_week_20261211_sw-lead_fix_h1.py (★补登记脚本·★用闸自己的 scan_refs 现算·不抄屏上那几行★) + "
            "SW/BOARD_ONEPASS_SW_MD5_REBASE_READINESS.md §10 (★追加式·原 §1~§9 一行未删未重排·老 89 条 ref 逐字相同·仅追加 1 条★) + "
            "HANDOFF/2026-12-11_sw-lead_周更新.md#B1-1+#B6-1 ; "
            "★**闸源码 md5 `2099ca42a946f64b620e896ba8d2be0b` 逐字未动 (判据一个字没改) · 板三证 611b869e…/4940213B/2026-11-06 07:07:17 未动 · "
            "零落表 · 零挂链** ★"),
        "verify_by": "main",
        "verify_result": None,
        "verify_date": None,
        "note": (
            "★**交付说明 (★2026-12-11 sw-lead★)** ★:\n"
            "  ① ★**本单交付的是【把本周这一处补上】+【把复发这件事的结构性根因写清楚交 main 拍】** ★\n"
            "     ⇒ ★**修法两条**: (甲) ★**清单自动生成** (★从扫描面现算 + 逐条人工裁决后落表 ⇒ 结构上不可能再漏·sw-lead 建议甲★) ; "
            "(乙) ★**承认手写 + 规定【SW 域任何新增文档后必跑该闸】+ 挂进门禁链** ★ ⇒ ★**流程纪律本单已证明会被漏 (本周这次就是漏的)** ★\n"
            "  ② ★**★顺手修掉一个【会传染的技术债】★**: 补登记脚本的 writer 用 `txt[j:]` 切片 ⇒ ★**每跑一次多挂一个 END 标记** ★ "
            "(★ISS-450 埋下 1 个 · 本单第一次落盘又挂 1 个 ⇒ 实测 END 标记变成 3 个★) ⇒ "
            "★**正解 = `txt[j+len(MANIFEST_END):]` (★照闸自己的 writer 抄·闸那版是对的★) ⇒ 本单已归一为 1 个并把修法写进脚本** ★\n"
            "     ⇒ ★**这是本单【超出任务书】的部分: 任务书只要求把 H1 修绿, 但根因是【补登记脚本本身有 bug】, 不修的话下次还会更脏** ★\n"
            "  ③ ★**本单【没动任何别人的 issue】** ⇒ ★**sw-lead 域 104 条旧单全是 verified/closed ⇒ 一条都不改 (★改了等于毁掉签收留痕★)** ★\n"
            "  ④ ★**验证分离**: ★**verify_by=main ≠ owner=sw-lead** ★ ⇒ ★**verify_result / verify_date 留空等 main 写** ★"),
    },
]


def atomic_write(path: str, text: str) -> None:
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".iss451_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def main() -> int:
    # ★**flock ⇒ 锁内重读 ⇒ 原子写** ★
    with open(LOCK, "a+") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try:
            with open(LOG, encoding="utf-8") as f:
                doc = yaml.safe_load(f)
            issues = doc["issues"]
            before_n = len(issues)
            before_bytes = os.path.getsize(LOG)
            by_id = {i.get("id"): i for i in issues}

            added = 0
            # ★**单号现查 + 占用则顺延 (★并发窗口实测: ISS-451 被同窗口的 hw-lead 占了★)** ★
            used = set(by_id.keys())
            for ni in NEW_ISSUES:
                iid = ni["id"]
                if iid in used:
                    ex = by_id[iid]
                    # ★**已存在且【就是本单自己登记的那条】⇒ 跳过 (★幂等·不重复登记★)** ★
                    if (ex.get("owner") == "sw-lead"
                            and str(ex.get("title") or "") == str(ni.get("title") or "")):
                        print("⚠ %s 已由本单登记过 ⇒ 跳过 (幂等·不重复登记)" % iid)
                        continue
                    # ★**被【别人】占了 ⇒ 顺延到下一个未被占用的号 (★绝不覆盖别人的行★)** ★
                    base = int(iid.split("-")[1])
                    nxt = base
                    while ("ISS-%d" % nxt) in used:
                        nxt += 1
                    ni = dict(ni)
                    ni["id"] = "ISS-%d" % nxt
                    iid = ni["id"]
                    print("★ %s 已被别人占用 (★并发占号·不覆盖★) ⇒ 本单改用 %s" % (iid, iid))
                issues.append(ni)
                used.add(iid)
                added += 1
                print("✅ 新登记 %s (owner=sw-lead · verify_by=main · status=fixed · verify_result/date 留空)"
                      % iid)

            text = yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=4096)
            atomic_write(LOG, text)

            # ---- 回读核对 (条数 + 体积) ----
            with open(LOG, encoding="utf-8") as f:
                doc2 = yaml.safe_load(f)
            after_n = len(doc2["issues"])
            after_bytes = os.path.getsize(LOG)
            print("条数 %d → %d (期望 +%d) | 体积 %d → %d B"
                  % (before_n, after_n, added, before_bytes, after_bytes))
            if after_n != before_n + added:
                print("❌ 条数增量不对")
                return 1
            if after_bytes < before_bytes * 0.5:
                print("❌ 体积掉一半以上 ⇒ 疑似截断")
                return 1
            # ---- 复核: 只碰了 owner==sw-lead ----
            for i in doc2["issues"]:
                if i.get("id") in ("ISS-452", "ISS-453"):
                    if i.get("owner") != "sw-lead":
                        print("❌ owner 不是 sw-lead")
                        return 1
                    if i.get("verify_by") == i.get("owner"):
                        print("❌ verify_by == owner ⇒ 违反验证分离")
                        return 1
                    if i.get("verify_result") is not None or i.get("verify_date") is not None:
                        print("❌ verify_result/verify_date 必须留空 (只有 verify_by 那一侧能写)")
                        return 1
                    print("✅ %s 复核通过: owner=sw-lead · verify_by=main · verify_result/date=None"
                          % i.get("id"))
            print("✅ 落盘完成")
            return 0
        finally:
            fcntl.flock(lk, fcntl.LOCK_UN)


if __name__ == "__main__":
    sys.exit(main())
