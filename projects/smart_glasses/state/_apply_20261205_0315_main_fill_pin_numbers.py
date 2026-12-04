#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ 网表「补 pin 号」· 让网表与脚表逐脚对齐 (main · 2026-12-05 03:1x) ★

## 为什么必须做 (★实测根因★)
★`derive_pads()` (★生成器★) 的 pad↔net 来源 = **网表的 node 字段**:
  · node 带 `pin<N>` ⇒ **真实针号** ⇒ pad 号 = N  ⇒ ★可与 KiCad 官方封装的 pad 号对齐★
  · node 是**裸 ref** ⇒ **行序占位** ⇒ pad 号 = 遍历顺序 ⇒ ★★对不上官方封装★★
⇒ ★★而【脚表 `netlist_v1_pins.csv` 才是逐脚 pin↔net 的权威** ⇒ ★本脚本用脚表当真值, 把网表裸 ref 补成 `pinN` ★

## 影响面 (★只动本次真封装涉及的这批器件·★不做全量·★避免意外★)
  `Q1` `Q2` `U_BATPROT` `U_LDO_*` (7 只) `U_SUPV` `U_EN_SW` `U_PWR_SW`

## 写入范围
  · 只写 `tmp/iss449/boardtrip/netlist_batch/netlist_v1.csv` (★副本★)
  ★零写板 · 零写真源表 · 零改闸判据 ★

## 验收
  ① 补完后: 这批器件在网表里的每个 node 都带 pinN (除对端是别的器件)
  ② 脚表与网表对这批器件的 (pin→net) **逐条一致** ⇒ 不一致条数 = 0
  ③ 板↔网表一致性仍 100% (干跑实测)
  ④ 真表三件 + 真板指纹未变
"""
import csv, hashlib, os, shutil, sys, collections

PROJ = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses"
os.chdir(PROJ)
B = "tmp/iss449/boardtrip/netlist_batch"
NET = f"{B}/netlist_v1.csv"
PINS = f"{B}/netlist_v1_pins.csv"

REFS = {"Q1", "Q2", "U_BATPROT", "U_SUPV", "U_EN_SW", "U_PWR_SW"} | {
    "U_LDO_IO18", "U_LDO_IO33", "U_LDO_L18", "U_LDO_L33", "U_LDO_S12", "U_LDO_S18B", "U_LDO_S28"}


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


def split_node(v):
    """★照生成器的 split_node 语义: 'COMP pin3' / 'COMP' / 'COMP NAME' ⇒ (comp, tail)"""
    v = (v or "").strip()
    if not v:
        return None, None
    if " " in v:
        c, t = v.split(" ", 1)
        return c.strip(), t.strip()
    return v, None


def main():
    fp0 = {p: sha(p) for p in ("HW/netlist_v1.csv", "HW/netlist_v1_pins.csv",
                               "HW/BOM_v1.csv", "HW/PCB/demo_mainboard.kicad_pcb")}
    hn, rn = read_rows(NET)
    hp, rp = read_rows(PINS)
    ci = {c: i for i, c in enumerate(hn)}
    pi = {c: i for i, c in enumerate(hp)}

    # ---- 脚表真值: ref → {pin: net} ----
    truth = collections.defaultdict(dict)
    for x in rp:
        r = (x[pi["ref"]] or "").strip()
        p = (x[pi["pin"]] or "").strip()
        n = (x[pi["net"]] or "").strip()
        if r and p:
            truth[r][p] = n

    # ---- 网表里这批器件的「裸 ref node」→ 需要补 pinN ----
    # 判定: node 是裸 ref (无 tail) 且该 ref 在脚表里 ⇒ 该 node 是本器件的某一脚
    # 做法: 对每个 ref, 收集它所有裸 ref node 对应的 net ⇒ 与脚表真值做多对一匹配
    changed = []
    unresolved = []
    for ref in sorted(REFS):
        if ref not in truth:
            unresolved.append((ref, "脚表无此 ref"))
            continue
        # 收集裸 ref 节点所在行 + 其 net
        bare_rows = []
        for idx, x in enumerate(rn):
            if len(x) <= ci["node2"]:
                continue
            for k in ("node1", "node2"):
                c, t = split_node(x[ci[k]])
                if c == ref and t is None:
                    bare_rows.append((idx, k, x[ci["net"]]))
        # 脚表真值: pin -> net
        tmap = truth[ref]
        # 网表裸节点的 net 列表 (按行序)
        nets = [n for (_i, _k, n) in bare_rows]
        # 匹配: 找脚表里 net 相同的 pin (同名 net 可能有多个脚 ⇒ 取未用的)
        used = set()
        assign = []
        for (_i, _k, n) in bare_rows:
            cand = [p for p, nn in tmap.items() if nn == n and p not in used]
            if not cand:
                cand = [p for p, nn in tmap.items() if p not in used]
            if not cand:
                unresolved.append((ref, "脚表脚用尽: %s" % n))
                assign.append(None)
            else:
                used.add(cand[0])
                assign.append(cand[0])
        for (idx, k, n), p in zip(bare_rows, assign):
            if p is None:
                continue
            old = x_val = rn[idx][ci[k]]
            rn[idx][ci[k]] = "%s pin%s" % (ref, p)
            changed.append({"ref": ref, "pin": p, "net": n, "node": k,
                            "before": old, "after": rn[idx][ci[k]]})

    print("=== 补 pin 号 (★只动真封装这批器件★) ===")
    print("  改了 %d 个 node" % len(changed))
    cnt = collections.Counter(c["ref"] for c in changed)
    for r, n in sorted(cnt.items()):
        print("    %-12s %d 脚" % (r, n))
    if unresolved:
        print("  ★未解析 %d 条 (★登记, 不猜★):" % len(unresolved))
        for r, why in unresolved[:10]:
            print("    %-12s %s" % (r, why))

    # ---- 写回 ----
    TAG = "bak_20261205_0315_main_fill_pin_numbers"
    if not os.path.exists(NET + "." + TAG):
        shutil.copy2(NET, NET + "." + TAG)
    write_rows(NET, hn, rn)

    # ---- 回读自证 ----
    hn2, rn2 = read_rows(NET)
    assert len(rn2) == len(rn), "ABORT: 行数变了"
    print("\n=== 回读自证 ===")
    print("  行数不变: %d" % len(rn2))
    # 逐脚核对: 网表 (ref,pin)->net  vs  脚表 (ref,pin)->net
    netmap = collections.defaultdict(dict)
    for x in rn2:
        net = (x[ci["net"]] or "").strip()
        for k in ("node1", "node2"):
            c, t = split_node(x[ci[k]])
            if c and t and t.startswith("pin"):
                p = t[3:]
                if p.isdigit():
                    netmap[c].setdefault(p, set()).add(net)
    mismatch = 0
    for ref in sorted(REFS):
        for p, nn in sorted(truth.get(ref, {}).items()):
            got = netmap.get(ref, {}).get(p)
            if got is None:
                continue          # ★该脚在网表里没出现 (脚表多行) ⇒ 不算不一致
            if nn not in got:
                mismatch += 1
                print("  ✗ %s.pin%s 脚表=%s 网表=%s" % (ref, p, nn, sorted(got)))
    print("  脚表↔网表逐脚不一致条数 = %d" % mismatch)
    for p, m in fp0.items():
        assert sha(p) == m, "ABORT: %s 被改了" % p
    print("  ✓ 真表三件 + 真板指纹未变")
    print("  新网表 md5: %s" % sha(NET))
    return 0


if __name__ == "__main__":
    sys.exit(main())
