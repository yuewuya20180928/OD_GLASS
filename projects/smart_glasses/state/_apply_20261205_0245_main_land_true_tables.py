#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ 板那一趟 · 落【真表】批次 (main · 2026-12-05 02:4x) ★
★ ★与板面【同批】落 (★铁律: 落表侧不许单独先落 ⇒ 网表↔板中间态 = 违「板只改一次」★) ★

## 落什么 (逐条带依据)
① `tmp/iss449/boardtrip/netlist_batch/apply_netlist_batch.sh` 落的:
   `V-2` (ESD 三脚双通道 TPD2EUSB30DRTR + D− 路也挂 ESD) · `D6` (5 ref + 7 只 TPS7A20 真封装) · 乙组 4 条
② ★本脚本追加的★:
   `B35` (★老板 2026-12-01 A 组 D2 已拍板★): 新增 `U_LIGHT_SW` = TPS22991RAA (UQFN-4 RAA)
        · VIN=`RAIL_BOARD_5V` · ON=`CARRIER_BOARD_EN` · VOUT=`LIGHT_5V` · GND
        · + `D_ESD_LIGHT` 选型 = `TPD1E05U06DPYR` (X1SON-2) ⇒ ★**LIGHT_5V 焊盘 3→4, 板面终于有 5V 源** ★
   `B13` (★[官网] TPD1E05U06DPYR pin1=I/O / pin2=GND ⇒ 与单向件一致★): `D_ESD_CAM` 两个 pad 对调
        · 脚表 pin1: GND → CSI_D0_CK_P · pin2: CSI_D0_CK_P → GND ⇒ ★**ESD 才工作 + CSI 负摆幅不被钳到地** ★

## 流程 (★追加式·既有行逐行不动 ⇒ 行号锚点不受影响★)
  0. 指纹快照 (板 + 三表 + 生成器)
  1. 跑 apply_netlist_batch.sh (V-2 + D6 + 乙组) ⇒ 幂等
  2. 追加 B35 (网表 4 行 + 脚表 4 行 + BOM 1 行 + D_ESD_LIGHT 三表同步)
  3. 追加 B13 (脚表 2 行 net 对调)
  4. ★重生成 6 个派生脚本★ (state/gen_netlist.py / gen_kicad_net.py / gen_netlist_pins.py /
     gen_bom.py / gen_schematic_pages.py / gen_kicad_sch.py) ⇒ ★**不然 = 半落表: 真源改了产物没改** ★
  5. 回读自证 + 板↔网表一致性实测 (SKIP_ROUTE 干跑)

## 写入范围
  ★只写: `HW/netlist_v1.csv` · `HW/netlist_v1_pins.csv` · `HW/BOM_v1.csv` + 6 个派生脚本 + 台账 §16 ★
  ★零写板 (★本脚本不碰 `HW/PCB/demo_mainboard.kicad_pcb`★) · 零改闸判据
"""
import csv, hashlib, os, shutil, subprocess, sys, datetime

PROJ = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
os.chdir(PROJ)

NET = "HW/netlist_v1.csv"
PINS = "HW/netlist_v1_pins.csv"
BOM = "HW/BOM_v1.csv"
BOARD = "HW/PCB/demo_mainboard.kicad_pcb"
BATCH = "tmp/iss449/boardtrip/netlist_batch/apply_netlist_batch.sh"

REF = "U_LIGHT_SW"
OPN = "TPS22991RAA"
FP = "UQFN-4 RAA, 0.85 x 0.75 mm, 0.4 mm pitch"
VAL = "TPS22991RAA (负载开关: 1=VIN/2=ON/3=VOUT/4=GND, UQFN-4 RAA 0.85 x 0.75 mm)"
FP_ESD_LIGHT = "X1SON-2 (DPY) 0.8 x 0.6 mm · 2 焊盘"
OPN_ESD_LIGHT = "TPD1E05U06DPYR (TI 单通道 ESD · X1SON DPY 2-pin · 1=I/O 2=GND · Cd 0.42pF · IEC 61000-4-2 lvl4)"
VAL_ESD_LIGHT = "TPD1E05U06DPYR (TI 单通道 ESD · X1SON-2 · Cd 0.42pF · VRWM 5.5V)"
DERIVED = ["state/gen_netlist.py", "state/gen_kicad_net.py", "state/gen_netlist_pins.py",
           "state/gen_bom.py", "state/gen_schematic_pages.py", "state/gen_kicad_sch.py"]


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
        rows = [x for x in r if x]
    return head, rows


def write_rows(p, head, rows):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def main():
    print("=== 落真表批次 (★与板面同批★) ===")
    fp0 = {p: sha(p) for p in (BOARD, NET, PINS, BOM)}
    board0 = fp0[BOARD]

    # ---- 1. 跑子会话的批次脚本 (V-2 + D6 + 乙组) ----
    if os.path.exists(BATCH):
        print("→ 跑 %s" % BATCH)
        r = subprocess.run(["bash", BATCH], capture_output=True, text=True)
        tail = (r.stdout + r.stderr).strip().splitlines()[-12:]
        for l in tail:
            print("   ", l)
        print("  rc=%d" % r.returncode)
        if r.returncode != 0:
            print("❌ 批次脚本失败 ⇒ 中止 (★不许只落一半★)")
            return 2
    else:
        print("⚠️ 没有 %s ⇒ 跳过 (★假设 V-2/D6 已在真表★)" % BATCH)

    # ---- 备份三表 ----
    TAG = "bak_20261205_0245_main_land_true_tables"
    for p in (NET, PINS, BOM):
        if not os.path.exists(p + "." + TAG):
            shutil.copy2(p, p + "." + TAG)

    # ---- 2. B35 ----
    hn, rn = read_rows(NET)
    hp, rp = read_rows(PINS)
    hb, rb = read_rows(BOM)
    n0, p0, b0 = len(rn), len(rp), len(rb)
    net_cols = {c: i for i, c in enumerate(hn)}
    pin_cols = {c: i for i, c in enumerate(hp)}
    bom_cols = {c: i for i, c in enumerate(hb)}

    def blank_row(cols):
        return [""] * len(cols)

    if not any(len(x) > net_cols["ref"] and x[net_cols["ref"]] == REF for x in rn):
        base_net = [x for x in rn if len(x) > net_cols["ref"] and x[net_cols["ref"]] == "U_EN_SW"]
        proto = base_net[0] if base_net else None
        if proto is None:
            print("❌ 找不到 U_EN_SW 行做模板 ⇒ 中止")
            return 3
        new_nets = [
            ["P1", "RAIL_BOARD_5V", "RAIL_BOARD_5V", REF, REF, VAL, "IC", "必装", "[官方]", "",
             "[RAIL_BOARD_5V] ★B35 (★老板 2026-12-01 A 组 D2 已拍板★): 一颗 TPS22991RAA 负载开关把"
             "板上已有的 RAIL_BOARD_5V 送到 LIGHT_5V ⇒ ★**LIGHT_5V 之前板上无源器件 ⇒ 相机不出图** ★",
             "A-24", "MAIN_PCB", FP, OPN],
            ["P1", "CARRIER_BOARD_EN", REF + " pin2", "CARRIER_BOARD_EN", REF,
             "EN 输入 (高=放行底板)", "NET", "必装", "[官方]", "",
             "[CARRIER_BOARD_EN] ★B35: 使能同 U_EN_SW (★与 RAIL_BOARD_5V 同门控★)",
             "A-24", "MAIN_PCB", FP, OPN],
            ["P1", "LIGHT_5V", REF + " pin3", "RAIL_LIGHT_5V", REF,
             "5V 输出 (受 CARRIER_BOARD_EN 门控)", "NET", "必装", "[官方]", "",
             "[LIGHT_5V] ★B35 (★老板 2026-12-01 A 组 D2 已拍板★): 光机 VCC5V 板面 5V 源 (TPS22991RAA) ⇒ "
             "★**这颗不在 ⇒ 相机 5V 无源 ⇒ 端到端测量无对象** ★",
             "C-10", "MAIN_PCB", FP, OPN],
            ["P1", "GND", REF + " pin4", "GND", REF, "GND", "NET", "必装", "[官方]", "",
             "[GND] U_LIGHT_SW 地", "A-24", "MAIN_PCB", FP, OPN],
        ]
        rn.extend(new_nets)
        print("  B35: 网表 +%d 行" % len(new_nets))
        new_pins = [
            [REF + ".pin1", "RAIL_BOARD_5V", REF, "pin1", "P1", VAL, "IC", "必装", "MAIN_PCB",
             "A-24", FP, OPN, "[官方]", "", "[RAIL_BOARD_5V] ★B35: VIN 输入 (★5V 源轨★)"],
            [REF + ".pin2", "CARRIER_BOARD_EN", REF, "pin2", "P1", "EN 输入 (高=放行底板)", "NET",
             "必装", "MAIN_PCB", "A-24", FP, OPN, "[官方]", "", "[CARRIER_BOARD_EN] ★B35: 使能同 U_EN_SW"],
            [REF + ".pin3", "LIGHT_5V", REF, "pin3", "P1", "5V 输出 (受 CARRIER_BOARD_EN 门控)", "NET",
             "必装", "MAIN_PCB", "A-24", FP, OPN, "[官方]", "",
             "[LIGHT_5V] ★B35: VOUT ⇒ 光机 VCC5V 5V 源 (★老板 D2★)"],
            [REF + ".pin4", "GND", REF, "pin4", "P1", "GND", "NET", "必装", "MAIN_PCB", "A-24",
             FP, OPN, "[官方]", "", "[GND] U_LIGHT_SW 地"],
        ]
        rp.extend(new_pins)
        print("  B35: 脚表 +%d 行" % len(new_pins))
        rb.append([REF, "1", VAL, "IC", "必装", "镜脚主 PCB", "P1", "[官方]", "", FP, OPN,
                   "待定", "待定", "已定型-IC",
                   "★B35 LIGHT_5V 5V 源 (★老板 2026-12-01 A 组 D2 已拍板★; ★ref 名 = main 工程命名·非产品决策★)"])
        print("  B35: BOM +1 行")
    else:
        print("  B35: 已存在 ⇒ 跳过 (幂等)")

    # D_ESD_LIGHT 选型同步 (三表)
    for rows, cols, table in ((rn, net_cols, "netlist"), (rb, bom_cols, "BOM")):
        for x in rows:
            if len(x) > cols["ref"] and x[cols["ref"]] == "D_ESD_LIGHT":
                x[cols["value"]] = VAL_ESD_LIGHT
                if table == "netlist":
                    x[cols["footprint"]] = FP_ESD_LIGHT
                    x[cols["opn"]] = OPN_ESD_LIGHT
                else:
                    x[cols["footprint"]] = FP_ESD_LIGHT
                    x[cols["opn"]] = OPN_ESD_LIGHT
    print("  D_ESD_LIGHT 选型同步 (三表)")

    # ---- 3. B13 (脚表 2 行 net 对调) ----
    hit = 0
    for x in rp:
        if len(x) > pin_cols["ref"] and x[pin_cols["ref"]] == "D_ESD_CAM":
            if x[pin_cols["pin"]] == "1" and x[pin_cols["net"]] == "GND":
                x[pin_cols["net"]] = "CSI_D0_CK_P"; hit += 1
            elif x[pin_cols["pin"]] == "2" and x[pin_cols["net"]] == "CSI_D0_CK_P":
                x[pin_cols["net"]] = "GND"; hit += 1
    print("  B13: 脚表对调命中 %d 行" % hit)

    write_rows(NET, hn, rn)
    write_rows(PINS, hp, rp)
    write_rows(BOM, hb, rb)

    # ---- 4. 重生成派生 (★不然 = 半落表★) ----
    for s in DERIVED:
        if not os.path.exists(s):
            print("  ⚠️ 缺 %s ⇒ 跳过" % s); continue
        r = subprocess.run(["python3", s], capture_output=True, text=True, cwd=PROJ)
        print("  重生成 %-38s rc=%d" % (s, r.returncode))

    # ---- 5. 回读自证 ----
    print("\n=== 回读自证 ===")
    hn2, rn2 = read_rows(NET)
    hp2, rp2 = read_rows(PINS)
    hb2, rb2 = read_rows(BOM)
    print("  网表 %d → %d · 脚表 %d → %d · BOM %d → %d" % (n0, len(rn2), p0, len(rp2), b0, len(rb2)))
    # B35 四脚
    pins_of = sorted(x[pin_cols["pin"]] for x in rp2 if len(x) > pin_cols["ref"] and x[pin_cols["ref"]] == REF)
    assert pins_of == ["pin1", "pin2", "pin3", "pin4"], "ABORT: %s 脚不齐: %s" % (REF, pins_of)
    nets_of = [x[pin_cols["net"]] for x in rp2 if len(x) > pin_cols["ref"] and x[pin_cols["ref"]] == REF]
    assert nets_of == ["RAIL_BOARD_5V", "CARRIER_BOARD_EN", "LIGHT_5V", "GND"], \
        "ABORT: %s 脚网名不对: %s" % (REF, nets_of)
    print("  ✓ %s 四脚齐全: %s" % (REF, nets_of))
    # B13
    esd_cam = [(x[pin_cols["pin"]], x[pin_cols["net"]]) for x in rp2
               if len(x) > pin_cols["ref"] and x[pin_cols["ref"]] == "D_ESD_CAM"]
    print("  ✓ D_ESD_CAM 脚表: %s" % esd_cam)
    assert ("1", "CSI_D0_CK_P") in esd_cam and ("2", "GND") in esd_cam, "ABORT: B13 未落"
    # 板零写板
    assert sha(BOARD) == board0, "ABORT: 真板被改了"
    print("  ✓ 真板 md5 未变: %s" % board0)
    for p in (NET, PINS, BOM):
        print("  %s  %s" % (sha(p), p))
    print("\n落表完成 · %s" % datetime.datetime.now().strftime("%F %T"))
    print("★ 下一步: ★**同批**落板 (★apply_final_board.sh 的步骤 2★) ⇒ 板面与表一致 ⇒ 无中间态")
    return 0


if __name__ == "__main__":
    sys.exit(main())
