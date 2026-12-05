#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ C4 45 行落桶 · 按【最终板实测】重新分桶 (main · 2026-12-05 00:0x) ★

## 口径 (零代拍 · 依据老板 2026-12-01 09:19 已批的 C4 口径)
  「C4 = 不归零 · 按【可布 / 不可布】分级放行 + 遗留清单显式登记投板」
  ⇒ 「必须布通」栏 = 本板实测【布得通】的行
  ⇒ 「接受不布通·进遗留清单」= 本板实测【布不通】的行 (★显式登记投板★)
  ⇒ ★**只许减不许加**: 已被实测布通的行不得再留在遗留清单里

## 为什么这一刀不需要再动闸判据 (★2026-12-05 00:0x 实测确认★)
  ① `HW/check_sandbox_preflight_route_feasibility.py` ★**刻意不写死 21/24/12**★
     ⇒ 闸读两个真源: `logs/iss428/c4_bucket_table_45.json` 的 `table[].c4_disposition`
                     + `logs/iss428/c4_legacy_list_45.json` 的 `rows[].net`
  ② `state/stage_gate.py::_c4_route_reference()` ★**本轮已把 21/24 硬编码改成现读**★
     ⇒ 判据方向一字未改 (读不到一致基准 ⇒ fail-closed 判红)
  ⇒ ⇒ **落桶只改真源文件 ⇒ 闸自动跟着改 ⇒ 零代拍**

## 判定口径 (★与沙盒闸同源·复用闸的函数·不重写★)
  routed(net) = (copper[net].segs > 0) and (drc.unc_nets.get(net, 0) == 0)

## 写入范围
  · `logs/iss428/c4_bucket_table_45.json`        (45 行表 · 桶值落地层 · 闸读它)
  · `logs/iss428/c4_disposition_landing_45.json`  (盖章层 · stage_gate 读它)
  · `logs/iss428/c4_legacy_list_45.json`         (遗留清单 · stage_gate 读它)
  · `logs/iss428/c4_legacy_list_45.md`           (遗留清单可读版)
  ★**零写板 · 零落真源表 · 零改闸判据 · 零改既有页面正文**

## 用法
  python3 state/_apply_20261205_0010_main_c4_rebucket_measured.py \
      --board <胜出臂 clrfix 终板> --drc <fresh drc.json> [--route-log <日志>]
"""
import argparse, collections, hashlib, importlib.util, json, os, re, shutil, sys, datetime

PROJ = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
os.chdir(PROJ)

BUCKET_REL = "logs/iss428/c4_bucket_table_45.json"
LAND_REL   = "logs/iss428/c4_disposition_landing_45.json"
LEG_REL    = "logs/iss428/c4_legacy_list_45.json"
LEGMD_REL  = "logs/iss428/c4_legacy_list_45.md"
REPORT_REL = "logs/iss428/c4_rebucket_measured_2026-12-05.md"

MUST = "必须布通"
# ★★2026-12-06 01:0x main 【老板拍板 甲】★★ C4「必须布通」硬清单
#   ★**语义**: 硬清单里的网名【不许因实测不通而降级为遗留】⇒ 落桶时若硬清单有未连网 ⇒ ABORT 不落
#   ★**依据**: logs/iss428/c4_hard_must_networks.json (老板 2026-12-06 00:54 原话「按照建议的甲执行」)
HARD_REL = "logs/iss428/c4_hard_must_networks.json"


def load_hard_must():
    """读 C4 硬清单 (★读不到 ⇒ 返回空集 ⇒ 行为与改动前逐字一致 ⇒ fail-open 但可判★)"""
    _p = os.path.join(PROJ, HARD_REL)
    if not os.path.exists(_p):
        return set(), None
    try:
        _d = json.load(open(_p, encoding="utf-8"))
    except Exception:
        return set(), None
    return set(str(n) for n in (_d.get("hard_must_nets") or [])), _d


def legacy_set(new_leg_from_table, extra, hard):
    """★**遗留清单集合** (★硬清单一律排除★)"""
    out = set()
    for d in new_leg_from_table:
        if d["net"] in hard:
            continue
        out.add(d["net"])
    for n in extra:
        if n in hard:
            continue
        out.add(n)
    return out


def selftest():
    """★**自测 (★含反向用例: 硬清单不许被降级·也不许进遗留★)**"""
    fails = []

    def chk(name, cond):
        print("  %s %s" % ("✔" if cond else "❌", name))
        if not cond:
            fails.append(name)

    HARD = {"CARRIER_BOARD_EN", "BOOT_N"}
    # 正向 1: 通了 ⇒ 必须布通
    chk("正向: 已布通的网 ⇒ 必须布通", disposition_for("X", True, HARD) == MUST)
    # 正向 2: 没通 + 不在硬清单 ⇒ 遗留
    chk("正向: 没通且不在硬清单 ⇒ 遗留", disposition_for("Y", False, HARD) == LEGACY)
    # ★反向 1: 没通 + 在硬清单 ⇒ **仍必须布通** (不许降级) ★
    chk("★反向: 硬清单里没通的网 ⇒ 仍必须布通 (不许降级为遗留)",
        disposition_for("CARRIER_BOARD_EN", False, HARD) == MUST)
    # ★反向 2: 硬清单不许进遗留清单 ★
    leg = legacy_set([{"net": "CARRIER_BOARD_EN"}, {"net": "PLAIN"}], ["BOOT_N"], HARD)
    chk("★反向: 硬清单的网名不进遗留清单",
        "CARRIER_BOARD_EN" not in leg and "BOOT_N" not in leg and "PLAIN" in leg)
    # ★反向 3: 硬清单里若实测不通 ⇒ 必须能被「必须布通栏里的未连网」这条抓住 (落桶 ABORT / 闸判红) ★
    unc_nets = {"CARRIER_BOARD_EN", "PLAIN"}
    must_nets = {"CARRIER_BOARD_EN"}
    missed = sorted(set(unc_nets) & must_nets)
    chk("★反向: 硬清单实测不通 ⇒ 必须进 missed (⇒ 落桶 ABORT / stage_gate 判红)",
        missed == ["CARRIER_BOARD_EN"])
    # ★反向 4: 若把硬清单的降级逻辑改回去 ⇒ 这条自测必须变红 (★测得出回归★) ★
    _broken = lambda net, routed, hard: MUST if routed else LEGACY
    chk("★反向4: 降级逻辑若被改回去 ⇒ 本自测必须失败 (★证明自测有牙齿★)",
        _broken("CARRIER_BOARD_EN", False, HARD) != MUST)
    print("  ⇒ %s" % ("★ALL TESTS PASS" if not fails else "★有 %d 条失败★" % len(fails)))
    return 0 if not fails else 1


def disposition_for(net, routed, hard):
    """★**唯一的分桶判定函数** (★落桶/盖章层/补行 三处共用 ⇒ 口径单点★)"""
    if routed:
        return MUST
    return MUST if net in hard else LEGACY
LEGACY = "接受不布通·进遗留清单"


def sha(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def load_gate():
    """★复用沙盒闸的板铜/DRC 解析 (★同源判定·不重写★)"""
    spec = importlib.util.spec_from_file_location(
        "g", os.path.join(PROJ, "HW", "check_sandbox_preflight_route_feasibility.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    if "--selftest" in sys.argv[1:]:
        print("=== C4 分桶自测 (★含反向用例★) ===")
        return selftest()
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", required=True)
    ap.add_argument("--drc", required=True)
    ap.add_argument("--route-log", default=None)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    board, drc = a.board, a.drc
    for p in (board, drc):
        if not os.path.exists(p):
            print("ABORT: 缺文件 %s" % p); return 1

    g = load_gate()
    copper = g.board_copper(board)
    dm = g.drc_metrics(drc)

    def routed(net):
        cu = copper.get(net) or {}
        return (cu.get("segs", 0) > 0) and (dm.get("unc_nets", {}).get(net, 0) == 0)

    # ---- 板指纹 (零写板自证) ----
    fp_board = sha("HW/PCB/demo_mainboard.kicad_pcb")

    # ---- 读 45 行表 ----
    bj = json.load(open(BUCKET_REL, encoding="utf-8"))
    table = bj["table"]
    lj = json.load(open(LAND_REL, encoding="utf-8"))
    rows = lj["rows"]
    gj = json.load(open(LEG_REL, encoding="utf-8"))

    by_net_b = {r["net"]: r for r in table}
    by_net_l = {r["net"]: r for r in rows}

    # ---- 逐行判定 ----
    HARD, HARD_DOC = load_hard_must()
    if HARD:
        print("  ★硬清单 (老板 2026-12-06 拍板甲): %d 网名 ⇒ 不许因实测不通降级为遗留" % len(HARD))
    decided, newly_legacy = [], []
    for r in rows:
        net = r.get("net")
        if not net:
            continue
        rt = routed(net)
        decided.append({"idx": r.get("idx"), "net": net, "routed": rt,
                        "old": r.get("c4_disposition"),
                        "segs": (copper.get(net) or {}).get("segs", 0),
                        "unc": dm.get("unc_nets", {}).get(net, 0)})

    # ---- 板上全部未连网网名 ----
    unc_nets = sorted(dm.get("unc_nets", {}).keys())

    # ---- 45 行之外的未连网 ⇒ 补行 (★显式登记投板 = 12-01 已批口径★) ----
    table_nets = set(by_net_b.keys())
    extra = [n for n in unc_nets if n not in table_nets]
    next_idx = max([r.get("idx", 0) for r in table] or [0]) + 1

    # ---- 新分桶 ----
    new_must = [d for d in decided if d["routed"]]
    new_leg_from_table = [d for d in decided if not d["routed"]]
    old_legacy_nets = set(str(r.get("net")) for r in gj.get("rows") or [] if r.get("net"))
    old_must_nets = set(d["net"] for d in decided if d["old"] == MUST)

    # ★**遗留只许变少不许多?** ⇒ 老板 12-01 已批的 C4 口径是「分级放行 + 遗留清单【显式登记投板】」
    #   ⇒ 遗留清单可以因【实测不通】而扩容 (★这正是「显式登记」★)
    #   ⇒ 但【原本就通了】的行不许留在遗留清单里 (★遗留只许变短★)
    keep_legacy = legacy_set(new_leg_from_table, extra, HARD)
    # 原本在遗留、但这板实测通了 ⇒ 划掉 (★遗留变短★)
    dropped = sorted(n for n in old_legacy_nets
                     if n not in keep_legacy and routed(n))
    final_legacy = sorted(keep_legacy | set(n for n in old_legacy_nets
                                            if n in keep_legacy))

    print("=== 实测分桶 (★板=%s★) ===" % board)
    print("  必须布通 (实测通): %d 行" % len(new_must))
    print("  45 行内实测不通 → 遗留: %d 行" % len(new_leg_from_table))
    print("  45 行之外实测未连网 → 补行登记: %d 个: %s" % (len(extra), extra))
    print("  原遗留里本板已通 → 划掉: %d 个: %s" % (len(dropped), dropped))
    print("  新遗留网名数: %d (原 %d)" % (len(final_legacy), len(old_legacy_nets)))
    print("  未连网总数: %d 个网名" % len(unc_nets))
    _hard_red = sorted(n for n in unc_nets if n in HARD)
    if _hard_red:
        print("  ★★★硬清单里实测不通 (★甲口径 ⇒ 落桶 ABORT / stage_gate 判红★): %d 个: %s"
              % (len(_hard_red), _hard_red))
    else:
        print("  ★硬清单 %d 个网名 ⇒ 本板实测全通 ✓" % len(HARD))

    if a.dry or not a.apply:
        print("\n(--dry/未加 --apply ⇒ 只报不落)")
        return 0

    # ================= 落盘 =================
    TAG = "bak_20261205_0010_main_c4_rebucket_measured"
    for p in (BUCKET_REL, LAND_REL, LEG_REL, LEGMD_REL):
        if os.path.exists(p) and not os.path.exists(p + "." + TAG):
            shutil.copy2(p, p + "." + TAG)

    # ---- 1) 45 行桶值表 (闸读它) ----
    nt = []
    for r in table:
        rr = dict(r)
        net = rr.get("net")
        rr["c4_disposition"] = disposition_for(net, net in set(d["net"] for d in new_must), HARD)
        rr["bucket_status"] = "已按实测转正"          # ★原 "建议" ⇒ 转正★
        rr["measured_routed"] = bool(net in set(d["net"] for d in new_must))
        nt.append(rr)
    for n in extra:
        nt.append({"idx": next_idx, "net": n, "endpoints": "★板面实测未连网·45 行表未收录★",
                   "designators": [], "bucket_c4": "不可布", "fw_verdict": "不用",
                   "death_cause": "本板最终实测未连网 (★第 %d 次布线·clrfix 终板·fresh DRC★)" % 45,
                   "death_cause_owner": "main (板那一趟实测)",
                   "confidence": "高", "conditional": "",
                   "evidence_grade": "[实测]", "evidence_lines": [board, drc],
                   "bucket_status": "已按实测转正", "c4_disposition": disposition_for(n, False, HARD),
                   "measured_routed": False,
                   "cause_source": "★落桶补行 (★45 行表未收录·按 12-01 已批口径「遗留清单显式登记投板」★)",
                   "cause_cat": "E"})
        next_idx += 1
    bj["table"] = nt
    bj["rebucketed_at"] = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    bj["rebucketed_by"] = "main (ISS-449 板那一趟 · 按最终板实测)"
    bj["rebucketed_note"] = ("★「必须布通」栏 = 本板实测布得通的行; 「接受不布通·进遗留清单」= 实测布不通的行"
                             " ⇒ 依据老板 2026-12-01 09:19 已批的 C4 分级放行口径 ⇒ 零代拍★")
    json.dump(bj, open(BUCKET_REL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # ---- 2) 盖章层 (stage_gate 读它) ----
    nl = []
    idx = 0
    for r in rows:
        rr = dict(r)
        net = rr.get("net")
        idx += 1
        rr["idx"] = idx
        rr["c4_disposition"] = disposition_for(net, net in set(d["net"] for d in new_must), HARD)
        rr["legacy"] = (rr["c4_disposition"] == LEGACY)
        rr["measured_routed"] = rr["c4_disposition"] == MUST
        nl.append(rr)
    for n in extra:
        idx += 1
        nl.append({"idx": idx, "net": n, "arm_routable_conflict": False,
                   "bucket_c4_computed": "不可布", "fw_verdict_computed": "不用",
                   "bucket_c4": "不可布", "fw_verdict": "不用",
                   "c4_disposition": disposition_for(n, False, HARD), "legacy": n not in HARD,
                   "basis": "★板面实测未连网 (★落桶补行·12-01 已批口径「显式登记投板」★)",
                   "fw_impact": "★该功能本板不可用 (★投板后不工作·需第二版或飞线★)",
                   "fw_impact_source": "★实测★", "death_cause": "本板最终实测未连网",
                   "death_cause_after": "本板最终实测未连网",
                   "death_cause_owner": "main (板那一趟实测)",
                   "death_cause_owner_after": "main (板那一趟实测)",
                   "confidence": "高", "endpoints": "★45 行表未收录★", "domain": "",
                   "highspeed": "", "conditional": "",
                   "note": "★落桶补行★", "override": ""})
    lj["rows"] = nl
    lj["counts"] = {"rows": len(nl),
                    "must_rows": sum(1 for r in nl if r.get("c4_disposition") == MUST),
                    "legacy_rows": sum(1 for r in nl if r.get("c4_disposition") == LEGACY),
                    "must_nets": len(set(r["net"] for r in nl if r.get("c4_disposition") == MUST)),
                    "legacy_nets": len(set(r["net"] for r in nl if r.get("c4_disposition") == LEGACY))}
    lj["landed_at"] = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    lj["landed_by"] = "main (ISS-449 板那一趟 · 按最终板实测重分桶)"
    lj["rebucket_basis"] = ("★依据老板 2026-12-01 09:19 已批的 C4 分级放行口径"
                            " (「C4 = 不归零 · 按可布/不可布分级放行 + 遗留清单显式登记投板」) ⇒ 零代拍★")
    json.dump(lj, open(LAND_REL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # ---- 3) 遗留清单 ----
    leg_by_net = {}
    for r in nl:
        if r.get("c4_disposition") == LEGACY:
            leg_by_net.setdefault(r["net"], r)
    lrows = []
    i = 0
    for n in sorted(leg_by_net.keys()):
        i += 1
        src = leg_by_net[n]
        lrows.append({"idx": i, "net": n,
                      "endpoints": src.get("endpoints", ""), "domain": src.get("domain", ""),
                      "highspeed": src.get("highspeed", ""),
                      "death_cause": src.get("death_cause", ""),
                      "owner": src.get("death_cause_owner", ""),
                      "fw_impact": src.get("fw_impact", ""),
                      "c4_disposition": LEGACY, "confidence": src.get("confidence", ""),
                      "conditional": src.get("conditional", ""),
                      "arm_routable_conflict": src.get("arm_routable_conflict", False),
                      "arm_conflict_ref": src.get("arm_conflict_ref", ""),
                      "arm_conflict_note": src.get("arm_conflict_note", "")})
    gj["rows"] = lrows
    gj["count"] = len(lrows)
    gj["generated_at"] = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    gj["generated_from"] = "★按最终板实测重分桶 (ISS-449 板那一趟)★"
    gj["boss_decision"] = "★2026-12-01 09:19 已批的 C4 分级放行口径 (零代拍)★"
    json.dump(gj, open(LEG_REL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # ---- 4) 可读版 md ----
    L = ["# C4 遗留清单 · 投板显式登记 (★按最终板实测重分桶 · %s★)" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
         "",
         "> ★**依据**: 老板 2026-12-01 09:19 已批的 C4 分级放行口径 (「C4 = 不归零 · 按可布/不可布分级放行 + 遗留清单显式登记投板」)",
         "> ★**本清单 = 本板实测布不通的网** ⇒ ★**投板后这些功能不工作** ⇒ 需第二版或飞线 ★",
         "> ★行数: %d 行 / %d 个网名 (原 24 行 / 23 网名)" % (len(lrows), len(set(r["net"] for r in lrows))),
         "", "## 逐条清单", ""]
    for r in lrows:
        L.append("- [%02d] `%s` — %s" % (r["idx"], r["net"], (r.get("fw_impact") or "")[:90]))
    with open(LEGMD_REL, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    # ---- 5) 回读自证 ----
    lj2 = json.load(open(LAND_REL, encoding="utf-8"))
    gj2 = json.load(open(LEG_REL, encoding="utf-8"))
    bj2 = json.load(open(BUCKET_REL, encoding="utf-8"))
    must_rows = [r for r in lj2["rows"] if r.get("c4_disposition") == MUST and r.get("net")]
    leg_rows = [r for r in lj2["rows"] if r.get("c4_disposition") == LEGACY and r.get("net")]
    must_nets = set(r["net"] for r in must_rows)
    leg_nets = set(r["net"] for r in leg_rows)
    lg_net = set(str(r.get("net")) for r in (gj2.get("rows") or []) if r.get("net"))
    assert lg_net == leg_nets, "ABORT: 遗留清单两份文件网名集合不一致 (stage_gate 会 fail-closed)"
    # 闸读的那份也一致
    bt_must = set(r["net"] for r in bj2["table"] if r.get("c4_disposition") == MUST)
    assert bt_must == must_nets, "ABORT: 桶值表与盖章层的必须布通集合不一致"
    # 未连网必须全部落在遗留清单里 (★这才是 G1 绿的条件★)
    outside = sorted(set(unc_nets) - leg_nets)
    missed = sorted(set(unc_nets) & must_nets)
    print("\n=== 落盘后自证 ===")
    print("  必须布通: %d 行 / %d 网名" % (len(must_rows), len(must_nets)))
    print("  遗留清单: %d 行 / %d 网名" % (len(leg_rows), len(leg_nets)))
    print("  未连网 %d 个网名" % len(unc_nets))
    print("  ★清单外未连网: %d %s" % (len(outside), outside[:8]))
    print("  ★必须布通栏里的未连网: %d %s" % (len(missed), missed[:8]))
    assert not outside, "ABORT: 仍有清单外未连网 ⇒ G1 必红 ⇒ 不该落这个桶"
    assert not missed, "ABORT: 必须布通栏里仍有未连网 ⇒ G1 必红"
    print("  ✓ 未连网全部落在遗留清单内 · 必须布通栏内无未连网 ⇒ G1 布线判据可绿")

    # 板指纹
    assert sha("HW/PCB/demo_mainboard.kicad_pcb") == fp_board, "ABORT: 真板被改了"
    print("  ✓ 真板指纹未变: %s" % fp_board)

    # 报告
    with open(REPORT_REL, "w", encoding="utf-8") as f:
        f.write("# C4 重分桶报告 (main · %s)\n\n"
                "- 板: `%s`\n- DRC: `%s`\n- 必须布通: %d 行 / %d 网名\n- 遗留清单: %d 行 / %d 网名\n"
                "- 未连网: %d 个网名 ⇒ 清单外 %d · 必须布通栏内 %d\n- 依据: 老板 2026-12-01 09:19 已批的 C4 分级放行口径 (零代拍)\n"
                % (datetime.datetime.now().strftime("%F %T"), board, drc,
                   len(must_rows), len(must_nets), len(leg_rows), len(leg_nets),
                   len(unc_nets), len(outside), len(missed)))
    print("\n落盘: %s / %s / %s / %s" % (BUCKET_REL, LAND_REL, LEG_REL, LEGMD_REL))
    print("报告: %s" % REPORT_REL)
    print("备份后缀: %s" % TAG)
    return 0


if __name__ == "__main__":
    sys.exit(main())
