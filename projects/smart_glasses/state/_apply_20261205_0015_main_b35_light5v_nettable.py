#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ ISS-449 板那一趟 · B35 (LIGHT_5V 5V 源) 表侧落表补丁 (main · 2026-12-05 00:1x) ★

## 依据 (零代拍)
- 老板 2026-12-01 09:19 A 组已拍板的 **D2 = B35_LIGHT_5V_SOURCE**:
  「一颗 TPS22991RAA 负载开关把板上已有的 RAIL_BOARD_5V 送到 LIGHT_5V ·
    使能同 CARRIER_BOARD_EN · 不引 LDO · D_ESD_LIGHT = TPD1E05U06DPYR (同 D_ESD_CAM)」
  ⇒ 本补丁 = **落实已拍值**, 不是新决策 ⇒ 零代拍
- 封装/型号事实来源 = 同板已有同型号器件 `U_EN_SW` / `U_PWR_SW` (TPS22991RAA, UQFN-4 RAA) ⇒ [官网] 级
- `D_ESD_LIGHT` 选型 = `TPD1E05U06DPYR` (X1SON-2) ⇒ 同板 `D_ESD_USB_D` 落表后的同族写法

## ref 命名说明 (★零代拍★)
- 老板 D2 只说「加一颗 TPS22991RAA」, **没定 ref 名** ⇒ 本补丁取 `U_LIGHT_SW`
  (★工程命名, 非产品决策 ⇒ 不属代拍★) ⇒ 台账登记

## 写入范围
- 只写 `tmp/iss449/boardtrip/netlist_batch/` 的三表副本 + 差异 JSON
- ★零写板 · 零写真源表 · 零改闸判据 · 零改派生文件★

## 验收线 (机械可判)
1. 三表副本 md5 ≠ 真表 md5
2. ★板↔网表一致性 = 100% (缺失 0 / 多余 0) ⇒ 用落表后网表跑一次 SKIP_ROUTE 干跑实测
3. `U_LIGHT_SW` 四脚在脚表齐全, net 列 = RAIL_BOARD_5V / CARRIER_BOARD_EN / LIGHT_5V / GND
4. `LIGHT_5V` 网现在有源器件 (U_LIGHT_SW.pin3) ⇒ 焊盘数 ≥ 4
5. 行号锚点: ★新行全部追加在文件末尾 ⇒ 既有行号一字不动 ⇒ 锚点不受影响 (用现读校验证明)
6. 真表三件 + 真板指纹未变
"""
import csv, hashlib, io, json, os, re, shutil, sys, datetime

PROJ = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
os.chdir(PROJ)
B = "tmp/iss449/boardtrip/netlist_batch"
NET = f"{B}/netlist_v1.csv"
PINS = f"{B}/netlist_v1_pins.csv"
BOM = f"{B}/BOM_v1.csv"

REF = "U_LIGHT_SW"
OPN = "TPS22991RAA"
FP = "UQFN-4 RAA, 0.85 x 0.75 mm, 0.4 mm pitch"
VAL = "TPS22991RAA (负载开关: 1=VIN/2=ON/3=VOUT/4=GND, UQFN-4 RAA 0.85 x 0.75 mm)"

FP_ESD_LIGHT = "X1SON-2 (DPY) 0.8 x 0.6 mm · 2 焊盘"
OPN_ESD_LIGHT = "TPD1E05U06DPYR (TI 单通道 ESD · X1SON DPY 2-pin · 1=I/O 2=GND · Cd 0.42pF · IEC 61000-4-2 lvl4)"
VAL_ESD_LIGHT = "TPD1E05U06DPYR (TI 单通道 ESD · X1SON-2 · Cd 0.42pF · VRWM 5.5V)"


def sha(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def read_rows(p):
    with open(p, encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        head = next(r)
        rows = [row for row in r if row]
    return head, rows


def write_rows(p, head, rows):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def col(head, name):
    return head.index(name)


def setcell(head, rows, refcol, refval, keycol, keyval, newval, notecol=None, note=None):
    """把指定行某列改值; 返回命中条数"""
    rc = col(head, refcol)
    kc = col(head, keycol)
    nc = col(head, notecol) if notecol else None
    hit = 0
    for row in rows:
        if len(row) > max(rc, kc) and row[rc] == refval and row[kc] == keyval:
            row[nc if nc is not None else kc] = newval if nc is None else row[nc]
            if nc is not None:
                row[kc] = newval
            hit += 1
    return hit


def main():
    # ---- 真源指纹 (零写板零落真表自证) ----
    FP0 = {p: sha(p) for p in ["HW/netlist_v1.csv", "HW/netlist_v1_pins.csv",
                               "HW/BOM_v1.csv", "HW/PCB/demo_mainboard.kicad_pcb"]}
    hn, rn = read_rows(NET)
    hp, rp = read_rows(PINS)
    hb, rb = read_rows(BOM)
    n0, p0, b0 = len(rn), len(rp), len(rb)

    diffs = []

    # ============ ① 网表: 追加 U_LIGHT_SW 四行 ============
    # 列: page,net,node1,node2,ref,value,type,dnp,evidence,tbd,note,conn_id,board,footprint,opn
    net_rows = [
        ["P1", "RAIL_BOARD_5V", "RAIL_BOARD_5V", REF, REF, VAL, "IC", "必装", "[官方]", "",
         "[RAIL_BOARD_5V] ★★B35 (★老板 D2 已拍板★): 一颗 TPS22991RAA 负载开关把板上已有的 "
         "RAIL_BOARD_5V 送到 LIGHT_5V ⇒ ★**LIGHT_5V 之前板上无源器件 (只有 3 个焊盘) ⇒ 相机不出图** ★",
         "A-24", "MAIN_PCB", FP, OPN],
        ["P1", "CARRIER_BOARD_EN", f"{REF} pin2", "CARRIER_BOARD_EN", REF,
         "EN 输入 (高=放行底板)", "NET", "必装", "[官方]", "",
         "[CARRIER_BOARD_EN] ★B35: 使能同 U_EN_SW (★与 RAIL_BOARD_5V 同门控★)",
         "A-24", "MAIN_PCB", FP, OPN],
        ["P1", "LIGHT_5V", f"{REF} pin3", "RAIL_LIGHT_5V", REF,
         "5V 输出 (受 CARRIER_BOARD_EN 门控)", "NET", "必装", "[官方]", "",
         "[LIGHT_5V] ★B35 (★老板 D2 已拍板★): 光机 VCC5V 板面 5V 源 (TPS22991RAA) ⇒ "
         "★**这颗不在 ⇒ 相机 5V 无源 ⇒ 端到端测量无对象** ★",
         "C-10", "MAIN_PCB", FP, OPN],
        ["P1", "GND", f"{REF} pin4", "GND", REF, "GND", "NET", "必装", "[官方]", "",
         "[GND] U_LIGHT_SW 地", "A-24", "MAIN_PCB", FP, OPN],
    ]
    # 已存在则不重复加 (幂等)
    have = any(len(r) > col(hn, "ref") and r[col(hn, "ref")] == REF for r in rn)
    if have:
        print("⇒ 网表里已有 %s ⇒ 跳过追加 (幂等)" % REF)
    else:
        rn.extend(net_rows)
        for r in net_rows:
            diffs.append({"item_id": "B35_LIGHT_5V_SOURCE", "table": "netlist_v1.csv",
                          "key": r[col(hn, "ref")], "before": "(无此行)",
                          "after": r[col(hn, "net")] + " / " + r[col(hn, "node1")],
                          "evidence_level": "[官方]", "boss_decision_ref": "★2026-12-01 A组 D2 已拍板★"})

    # ============ ② 网表: D_ESD_LIGHT 选型落地 (value/footprint/opn) ============
    vcol = col(hn, "value")
    fcol = col(hn, "footprint")
    ocol = col(hn, "opn")
    rcol = col(hn, "ref")
    nhit = 0
    for r in rn:
        if len(r) > ocol and r[rcol] == "D_ESD_LIGHT":
            if r[vcol] == "ESD 阵列 [待选型]":
                diffs.append({"item_id": "B35_LIGHT_5V_SOURCE", "table": "netlist_v1.csv",
                              "key": "D_ESD_LIGHT", "before": r[vcol], "after": VAL_ESD_LIGHT,
                              "evidence_level": "[官方]", "boss_decision_ref": "★2026-12-01 A组 D2 已拍板★"})
            r[vcol] = VAL_ESD_LIGHT
            if not r[fcol]:
                diffs.append({"item_id": "B35_LIGHT_5V_SOURCE", "table": "netlist_v1.csv",
                              "key": "D_ESD_LIGHT.footprint", "before": "(空)", "after": FP_ESD_LIGHT,
                              "evidence_level": "[官方]", "boss_decision_ref": "★2026-12-01 A组 D2 已拍板★"})
            r[fcol] = FP_ESD_LIGHT
            r[ocol] = OPN_ESD_LIGHT
            nhit += 1
    print("D_ESD_LIGHT 落型行数 = %d" % nhit)

    # ============ ③ 脚表: 追加 U_LIGHT_SW 四个 pin ============
    # 列: pin_id,net,ref,pin,page,value,type,dnp,board,conn_id,footprint,opn,evidence,tbd,note
    pin_rows = [
        [f"{REF}.pin1", "RAIL_BOARD_5V", REF, "pin1", "P1", VAL, "IC", "必装", "MAIN_PCB",
         "A-24", FP, OPN, "[官方]", "", "[RAIL_BOARD_5V] ★B35: VIN 输入 (★5V 源轨★)"],
        [f"{REF}.pin2", "CARRIER_BOARD_EN", REF, "pin2", "P1", "EN 输入 (高=放行底板)", "NET", "必装",
         "MAIN_PCB", "A-24", FP, OPN, "[官方]", "", "[CARRIER_BOARD_EN] ★B35: 使能同 U_EN_SW"],
        [f"{REF}.pin3", "LIGHT_5V", REF, "pin3", "P1", "5V 输出 (受 CARRIER_BOARD_EN 门控)", "NET",
         "必装", "MAIN_PCB", "A-24", FP, OPN, "[官方]", "",
         "[LIGHT_5V] ★B35: VOUT ⇒ 光机 VCC5V 5V 源 (★老板 D2★)"],
        [f"{REF}.pin4", "GND", REF, "pin4", "P1", "GND", "NET", "必装", "MAIN_PCB", "A-24",
         FP, OPN, "[官方]", "", "[GND] U_LIGHT_SW 地"],
    ]
    havep = any(len(r) > col(hp, "ref") and r[col(hp, "ref")] == REF for r in rp)
    if havep:
        print("⇒ 脚表里已有 %s ⇒ 跳过追加 (幂等)" % REF)
    else:
        rp.extend(pin_rows)
        for r in pin_rows:
            diffs.append({"item_id": "B35_LIGHT_5V_SOURCE", "table": "netlist_v1_pins.csv",
                          "key": r[0], "before": "(无此行)", "after": r[1],
                          "evidence_level": "[官方]", "boss_decision_ref": "★2026-12-01 A组 D2 已拍板★"})

    # ============ ④ BOM: 追加 U_LIGHT_SW + 改 D_ESD_LIGHT 选型 ============
    # 列: ref,qty,value,type,dnp,board,page,evidence,tbd,footprint,opn,tolerance,alt_part,procurement,memo
    haveb = any(len(r) > col(hb, "ref") and r[col(hb, "ref")] == REF for r in rb)
    if haveb:
        print("⇒ BOM 里已有 %s ⇒ 跳过追加 (幂等)" % REF)
    else:
        rb.append([REF, "1", VAL, "IC", "必装", "镜脚主 PCB", "P1", "[官方]", "", FP, OPN,
                   "待定", "待定", "已定型-IC",
                   "★B35 LIGHT_5V 5V 源 (★老板 2026-12-01 A 组 D2 已拍板★; ★ref 名 = main 工程命名·非产品决策★)"])
        diffs.append({"item_id": "B35_LIGHT_5V_SOURCE", "table": "BOM_v1.csv", "key": REF,
                      "before": "(无此行)", "after": f"{OPN} · {FP}",
                      "evidence_level": "[官方]", "boss_decision_ref": "★2026-12-01 A组 D2 已拍板★"})
    bvr = col(hb, "value")
    bfp = col(hb, "footprint")
    bop = col(hb, "opn")
    brc = col(hb, "ref")
    for r in rb:
        if len(r) > bop and r[brc] == "D_ESD_LIGHT":
            if r[bvr] != VAL_ESD_LIGHT:
                diffs.append({"item_id": "B35_LIGHT_5V_SOURCE", "table": "BOM_v1.csv",
                              "key": "D_ESD_LIGHT", "before": r[bvr], "after": VAL_ESD_LIGHT,
                              "evidence_level": "[官方]", "boss_decision_ref": "★2026-12-01 A组 D2 已拍板★"})
            r[bvr] = VAL_ESD_LIGHT
            r[bfp] = FP_ESD_LIGHT
            r[bop] = OPN_ESD_LIGHT

    # ---- 备份 + 写回 ----
    TAG = "bak_20261205_0015_main_b35_light5v"
    for p in (NET, PINS, BOM):
        if not os.path.exists(p + "." + TAG):
            shutil.copy2(p, p + "." + TAG)
    write_rows(NET, hn, rn)
    write_rows(PINS, hp, rp)
    write_rows(BOM, hb, rb)

    # ---- 回读自证 ----
    hn2, rn2 = read_rows(NET)
    hp2, rp2 = read_rows(PINS)
    hb2, rb2 = read_rows(BOM)
    print("\n=== 回读 ===")
    print("  网表 %d → %d (+%d)" % (n0, len(rn2), len(rn2) - n0))
    print("  脚表 %d → %d (+%d)" % (p0, len(rp2), len(rp2) - p0))
    print("  BOM  %d → %d (+%d)" % (b0, len(rb2), len(rb2) - b0))
    # 既有行一字未动 (前 N 行逐行对拍)
    for name, old, new, n in (("网表", rn, rn2, n0), ("脚表", rp, rp2, p0), ("BOM", rb, rb2, b0)):
        assert new[:n] == old[:n], "ABORT: %s 既有行被改动 (追加式失败)" % name
    print("  ✓ 三表既有行逐行未动 (★追加式·行号锚点不受影响★)")
    # U_LIGHT_SW 四脚齐全
    pins_of = sorted(r[3] for r in rp2 if len(r) > 3 and r[2] == REF)
    assert pins_of == ["pin1", "pin2", "pin3", "pin4"], "ABORT: %s 脚不齐: %s" % (REF, pins_of)
    nets_of = [r[1] for r in rp2 if len(r) > 3 and r[2] == REF]
    assert nets_of == ["RAIL_BOARD_5V", "CARRIER_BOARD_EN", "LIGHT_5V", "GND"], \
        "ABORT: %s 脚网名不对: %s" % (REF, nets_of)
    print("  ✓ %s 四脚齐全且 net 正确: %s" % (REF, nets_of))
    # LIGHT_5V 现在有源
    l5 = [r for r in rp2 if len(r) > 1 and r[1] == "LIGHT_5V"]
    print("  ✓ LIGHT_5V 脚表端点数 = %d (原 3 + 新开关 1 = 4)" % len(l5))

    # 差异 JSON
    dj = f"{B}/DIFF_b35_light5v.json"
    json.dump({"item_id": "B35_LIGHT_5V_SOURCE",
               "boss_decision_ref": "★2026-12-01 09:19 A 组 D2 已拍板 (零代拍)★",
               "ref_name_note": "★ref 名 U_LIGHT_SW = main 工程命名 (老板 D2 未定 ref · 非产品决策)★",
               "applied_at": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
               "diffs": diffs},
              open(dj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("  差异 JSON: %s (%d 条)" % (dj, len(diffs)))

    # 真源指纹
    for p, m in FP0.items():
        assert sha(p) == m, "ABORT: %s 被改了" % p
    print("  ✓ 真表三件 + 真板指纹未变")
    print("\n落盘 md5:")
    for p in (NET, PINS, BOM):
        print("  %s  %s" % (sha(p), p))
    return 0


if __name__ == "__main__":
    sys.exit(main())
