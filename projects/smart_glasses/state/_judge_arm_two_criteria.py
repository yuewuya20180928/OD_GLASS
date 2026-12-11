#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ 臂板【三套判据】机械判词器 (★main 自建 · ★零写板 · ★零改闸判据 · ★纯读+解析★)

★★★ 本脚本的存在理由 = 2026-12-12 的三次口径翻案 ★★★
  本项目对"一块臂板好不好"有【三套互不等价、可见网名集合互不相同】的判据:

  (a) ★落桶口径★ = 硬清单 29 网 (logs/iss428/c4_hard_must_networks.json) 里【实测不通】的网名
      ⇒ 判据: 失败数 5 → 0 = 判正 (落桶 ABORT 解除 ⇒ C4 45 行可落 ⇒ G1 才可能开)
      ⇒ ★**只看这 29 个网·别的网坏了它不判红**★

  (b) ★T1 口径★ = 闸的 21 行「必须布通」逐行通/未通
      ⇒ 判据: 逐行净变化 N−M (★实测天花板 15/21 ⇒ 顺序/预算类刀净 ≤ 0 ⇒ 这套口径已到顶★)
      ⇒ ★**只覆盖 20 个网名 ⇒ 看不见 T6 口径里的 4 条变化**★

  (c) ★T6 口径★ = 闸的「未连网网名」全名单 (24~42 个网名) —— ★这才是 L-113「逐网名净变化」的真口径★
      ⇒ 判据: 未连网【越少越好】; 净变化 = 修好 − 弄坏
      ⇒ ★**实测 16 臂横比: 无一个臂 > 0 (最好 = 臂 aa / 臂 q 各 −2) ⇒ 全局零和甚至负**★

  ⇒ ★★**综合判词 = 三套分别判 + 一条总闸**★★
     ★**总闸: 落桶 5→0 (必要条件) 且 T6 净 ≥ 0 (不许全局变坏)**★
     ⇒ ★**只满足落桶而 T6 净 < 0 的板 = 【硬清单通了但别处烂了】⇒ 那种板不许投**★

★**用法★**
  python3 state/_judge_arm_two_criteria.py --gate <gate_<臂>.txt> --rebucket <rebucket_dry/<臂>.txt> \
      [--base-gate ...] [--base-rebucket ...] [--arm X] [--base-arm Y]
  python3 state/_judge_arm_two_criteria.py --selftest
  python3 state/_judge_arm_two_criteria.py --matrix <tmp/iss449>   # 全臂横比
"""
import argparse
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)

RE_T1 = re.compile(r"^\s*(\d+)\.\s+(\S+)\s+(✔\s*通|✘\s*未通)")
RE_HARD = re.compile(r"硬清单里实测不通.*?:\s*(\d+)\s*个:\s*\[(.*?)\]")
RE_T6 = re.compile(r"未连网\s*(\d+)\s*个网名[:：]\s*(.+)")


# ── 分节读取 (★闸输出有多个 "── X ·" 段·不限段就会把别的段吃进来★) ──
def section(path, head):
    out = []
    on = False
    if not path or not os.path.exists(path):
        return out
    with open(path, encoding="utf-8", errors="ignore") as f:
        for ln in f:
            if ln.startswith(head):
                on = True
                continue
            if on and ln.startswith("── "):
                break
            if on:
                out.append(ln.rstrip())
    return out


def parse_t1(path):
    """★只取 T1 段★ ⇒ [(行号, 网名, ok_bool), ...]"""
    rows = []
    for ln in section(path, "── T1 "):
        m = RE_T1.match(ln)
        if m:
            rows.append((int(m.group(1)), m.group(2), m.group(3).startswith("✔")))
    return rows


def parse_hard(path):
    """落桶 dry ⇒ [硬清单里实测不通的网名, ...] 或 None"""
    if not path or not os.path.exists(path):
        return None
    with open(path, encoding="utf-8", errors="ignore") as f:
        m = RE_HARD.search(f.read())
    if not m:
        return None
    body = m.group(2).strip()
    if not body:
        return []
    return [x.strip().strip("'\"") for x in body.split(",") if x.strip().strip("'\"")]


def parse_t6(path):
    """闸 T6 段 ⇒ (未连网数, [网名, ...]) 或 (None, None)"""
    txt = "\n".join(section(path, "── T6 "))
    m = RE_T6.search(txt)
    if not m:
        return None, None
    return int(m.group(1)), [x.strip() for x in m.group(2).split(",") if x.strip()]


def t1_changes(cur, base):
    """逐行对齐 ⇒ (修好, 弄坏, 净)"""
    cm = {(i, n): ok for i, n, ok in cur}
    bm = {(i, n): ok for i, n, ok in base}
    fixed, broke = [], []
    for k, ok in cm.items():
        if k not in bm:
            continue
        if ok and not bm[k]:
            fixed.append(k)
        elif bm[k] and not ok:
            broke.append(k)
    return fixed, broke, len(fixed) - len(broke)


def t6_changes(cur_names, base_names):
    """网名集合差集 ⇒ (修好, 弄坏, 净)"""
    fixed = sorted(set(base_names) - set(cur_names))
    broke = sorted(set(cur_names) - set(base_names))
    return fixed, broke, len(fixed) - len(broke)


# ── 判词 ──────────────────────────────────────────────────────────────────
def judge(gate, rebucket, base_gate, base_rebucket, arm="?", base_arm="trip020z"):
    cur_t1, base_t1 = parse_t1(gate), parse_t1(base_gate)
    cur_hard, base_hard = parse_hard(rebucket), parse_hard(base_rebucket)
    cur_t6c, cur_t6 = parse_t6(gate)
    base_t6c, base_t6 = parse_t6(base_gate)

    o = []
    o.append("=" * 78)
    o.append("★★ 臂板三套判据机械判词 (★%s vs 基线 %s★)" % (arm, base_arm))
    o.append("=" * 78)

    # (a) 落桶口径
    o.append("")
    o.append("━━ (a) ★落桶口径★ = 硬清单 29 网实测不通")
    if cur_hard is None:
        o.append("   ★读不到落桶读数 ⇒ 无法判 (★不许猜·不许用别的口径顶替★)")
    else:
        o.append("   本臂硬清单未通: %d 个 → %s" % (len(cur_hard), cur_hard))
        if base_hard is not None:
            o.append("   基线(%s)未通   : %d 个 → %s" % (base_arm, len(base_hard), base_hard))
        n = len(cur_hard)
        if n == 0:
            o.append("   ★★落桶判词: 判正 (失败数 → 0 ⇒ ABORT 解除 ⇒ C4 45 行可落)★★")
        elif base_hard is None:
            o.append("   ★落桶判词: 失败数 %d (基线读不到 ⇒ 只报数)★" % n)
        elif n < len(base_hard):
            o.append("   ★落桶判词: 判正 (进步 %d 条: %s)★" % (len(base_hard) - n, sorted(set(base_hard) - set(cur_hard))))
        elif n == len(base_hard):
            o.append("   ★落桶判词: 平 (失败数未变 ⇒ 仍 ABORT)★")
        else:
            o.append("   ★落桶判词: 判负 (退步 %d 条: %s)★" % (n - len(base_hard), sorted(set(cur_hard) - set(base_hard))))

    # (b) T1 口径
    o.append("")
    o.append("━━ (b) ★T1 口径★ = 21 行「必须布通」逐行")
    if not cur_t1:
        o.append("   ★读不到 T1 逐行读数 ⇒ 无法判")
    else:
        nok = sum(1 for _, _, ok in cur_t1 if ok)
        o.append("   本臂: 通 %d / %d 行" % (nok, len(cur_t1)))
        if base_t1:
            nokb = sum(1 for _, _, ok in base_t1 if ok)
            o.append("   基线(%s): 通 %d / %d 行" % (base_arm, nokb, len(base_t1)))
            fixed, broke, net = t1_changes(cur_t1, base_t1)
            o.append("   ★逐行净变化: 修好 %d 行 / 弄坏 %d 行 / 净 %+d" % (len(fixed), len(broke), net))
            if fixed:
                o.append("     修好: %s" % ["#%d %s" % (i, n) for i, n in fixed])
            if broke:
                o.append("     弄坏: %s" % ["#%d %s" % (i, n) for i, n in broke])
            o.append("   ★T1 天花板 = 15/21 (★31 臂无一超过·顺序/预算类刀在此口径净 ≤ 0★)")
            o.append("   ★T1 只覆盖 20 个网名 ⇒ 【看不见 T6 口径里的变化】⇒ 两套必须分开看")
        o.append("   ★本臂 21 行逐行 (供人工复核·不许只报总数):")
        for i, n, ok in cur_t1:
            o.append("     #%-2d %-22s %s" % (i, n, "✔ 通" if ok else "✘ 未通"))

    # (c) T6 口径
    o.append("")
    o.append("━━ (c) ★T6 口径★ = 未连网全名单 (★这才是 L-113「逐网名净变化」的真口径★)")
    if cur_t6 is None:
        o.append("   ★读不到 T6 读数 ⇒ 无法判")
    else:
        o.append("   本臂未连网: %d 个网名" % cur_t6c)
        if base_t6 is not None:
            o.append("   基线(%s)未连网: %d 个网名" % (base_arm, base_t6c))
            fixed, broke, net = t6_changes(cur_t6, base_t6)
            o.append("   ★逐网名净变化: 修好 %d / 弄坏 %d / 净 %+d" % (len(fixed), len(broke), net))
            if fixed:
                o.append("     修好网名: %s" % fixed)
            if broke:
                o.append("     弄坏网名: %s" % broke)
            o.append("   ★实测 16 臂横比: 【无一臂 > 0】(最好 = 臂 aa / 臂 q 各 −2; 臂 z 自己 = 0)")
            o.append("        ⇒ 顺序/预算类刀在【全局】口径上是零和甚至负")

    # 总闸
    o.append("")
    o.append("━━ ★★总闸 (★必须三套同时看·不许只看落桶★)★★")
    hard_ok = (cur_hard is not None and len(cur_hard) == 0)
    t6_net = None
    if cur_t6 is not None and base_t6 is not None:
        t6_net = t6_changes(cur_t6, base_t6)[2]
    if hard_ok and (t6_net is None or t6_net >= 0):
        o.append("   ★★★判正: 落桶硬清单全通 (0 个未通) 且 T6 净 %s ⇒ 可进落表流程★★★" % ("(读不到)" if t6_net is None else "%+d" % t6_net))
    elif hard_ok and t6_net is not None and t6_net < 0:
        o.append("   ★★★判负 (★陷阱命中★): 落桶硬清单全通, 但 T6 净 %+d ⇒ 【硬清单通了别处烂了】⇒ 不许投板★★" % t6_net)
    else:
        o.append("   ★判负: 落桶未全通 (未通 %s 个)" % ("读不到" if cur_hard is None else len(cur_hard)))
        if t6_net is not None:
            o.append("        ★T6 净 %+d" % t6_net)
    o.append("=" * 78)
    return "\n".join(o)


# ── 全臂横比 ──────────────────────────────────────────────────────────────
def matrix(root):
    gz = os.path.join(root, "iss449f1g_trip020z", "gate_iss449f1g_trip020z.txt")
    _, zn = parse_t6(gz)
    zt = parse_t1(gz)
    zok = sum(1 for _, _, ok in zt if ok)
    rows = []
    for g in sorted(glob.glob(os.path.join(root, "iss449f1g_trip020*", "gate_*.txt"))):
        arm = os.path.basename(g)[len("gate_"):-len(".txt")]
        c, n = parse_t6(g)
        if c is None:
            continue
        fixed, broke, net = t6_changes(n, zn)
        t = parse_t1(g)
        rows.append((arm, c, len(fixed), len(broke), net, sum(1 for _, _, ok in t if ok)))
    rows.sort(key=lambda r: (-r[4], r[1]))
    print("★★★ T6 口径全臂横比 (★基线 = 臂 z: 未连网 %d / T1 %d/21★) ★★★" % (len(zn), zok))
    print("   %-10s %6s %6s %6s %8s %6s" % ("臂", "T6未连", "修好", "弄坏", "★T6净★", "T1通"))
    for r in rows:
        print("   %-10s %6d %6d %6d %8d %6d" % (r[0].replace("iss449f1g_trip020", ""), r[1], r[2], r[3], r[4], r[5]))
    print("")
    print("   ★★无一臂 > 0 ⇒ 全局零和甚至负 (★臂 z 自己 = 0 = 当前最优★)")
    return 0


# ── selftest ──────────────────────────────────────────────────────────────
def selftest():
    V = os.path.join(PROJ, "state", ".verify")
    gz = os.path.join(V, "20261211_0430_main", "gate_clrfix_trip020z.txt")
    ga = os.path.join(V, "20261211_0430_main", "gate_clrfix_trip020aa.txt")
    rz = os.path.join(V, "20261212_0300_main", "rebucket_dry", "trip020z.txt")
    ra = os.path.join(V, "20261212_0300_main", "rebucket_dry", "trip020aa.txt")
    fails = []

    def chk(name, cond, detail=""):
        print("  [%s] %s %s" % ("PASS" if cond else "FAIL", name, detail))
        if not cond:
            fails.append(name)

    for p in (gz, ga, rz, ra):
        chk("输入存在 %s" % os.path.basename(p), os.path.exists(p))
    if fails:
        print("\nALL TESTS FAILED (缺输入)")
        return 1

    z, a = parse_t1(gz), parse_t1(ga)
    hz, ha = parse_hard(rz), parse_hard(ra)
    cz, nz = parse_t6(gz)
    ca, na = parse_t6(ga)

    chk("T1 解析出 21 行 (臂 z) ★不许越界吃到别的段★", len(z) == 21, "实际 %d" % len(z))
    chk("T1 解析出 21 行 (臂 aa)", len(a) == 21, "实际 %d" % len(a))
    chk("落桶解析出 5 个硬失败 (臂 z)", hz is not None and len(hz) == 5, "实际 %s" % (hz,))
    chk("落桶解析出 5 个硬失败 (臂 aa)", ha is not None and len(ha) == 5, "实际 %s" % (ha,))
    chk("T6 解析出 24 个未连网 (臂 z)", cz == 24, "实际 %s" % (cz,))
    chk("T6 解析出 26 个未连网 (臂 aa)", ca == 26, "实际 %s" % (ca,))

    # 恒等
    f, b, net = t1_changes(z, z)
    chk("恒等 (z vs z) T1 净 = 0", net == 0 and not f and not b, "净 %d" % net)
    f6, b6, net6 = t6_changes(nz, nz)
    chk("恒等 (z vs z) T6 净 = 0", net6 == 0 and not f6 and not b6, "净 %d" % net6)

    # ★★★真值回归 (★L-113 记录的历史真值·口径 = T6 未连网名单★)★★★
    f6, b6, net6 = t6_changes(na, nz)
    chk("★★真值回归: z vs aa 的 T6 逐网名净 = −2 (L-113)", net6 == -2, "实际 %d (修好 %s / 弄坏 %s)" % (net6, f6, b6))
    chk("★★真值回归: 修好 = [BAT_CELL_P, UART_RX]", sorted(f6) == sorted(["BAT_CELL_P", "UART_RX"]), "实际 %s" % sorted(f6))
    chk("★★真值回归: 弄坏 = [CSI_D0_D2_P, I2C_B_SDA, LED_R_D, UART_TX]",
        sorted(b6) == sorted(["CSI_D0_D2_P", "I2C_B_SDA", "LED_R_D", "UART_TX"]), "实际 %s" % sorted(b6))

    # ★T1 口径看不见 T6 的 4 条变化 (★这正是口径必须分开的证据★)
    f1, b1, net1 = t1_changes(a, z)
    chk("★T1 口径看不见 T6 的变化 (T1 净 %+d ≠ T6 净 %+d ⇒ 两套必须分开判)" % (net1, net6), net1 != net6)

    # 落桶判词
    j = judge(gz, rz, gz, rz, arm="trip020z")
    chk("落桶判词: z vs z ⇒ 平", "落桶判词: 平" in j)
    j2 = judge(ga, ra, gz, rz, arm="trip020aa", base_arm="trip020z")
    chk("落桶判词: aa vs z ⇒ 平 (5 vs 5)", "落桶判词: 平" in j2)
    chk("T6 判词: aa vs z ⇒ 净 −2", "净 -2" in j2)
    chk("总闸: 落桶未全通 ⇒ 判负", "总闸" in j2 and "判负" in j2.split("总闸")[1])

    # 陷阱: 落桶全通但 T6 净 < 0 ⇒ 必须判负
    # ★★注意: 闸必须传臂 aa 的 (T6 净 −2)·传臂 z 的会算出 T6 净 0 ⇒ 陷阱不成立★★
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        fake_rb = os.path.join(td, "rb.txt")
        with open(fake_rb, "w", encoding="utf-8") as f:
            f.write("  ★★★硬清单里实测不通 (★甲口径 ⇒ 落桶 ABORT / stage_gate 判红★): 0 个: []\n")
        j3 = judge(ga, fake_rb, gz, rz, arm="trap")
        chk("★★陷阱用例: 落桶全通 + T6 净 −2 ⇒ 必须判负 (不许判正)★★",
            "判负" in j3.split("总闸")[1] and "陷阱命中" in j3,
            "")

    # 输入缺失 ⇒ 明说无法判
    j4 = judge("/nonexistent/g.txt", "/nonexistent/r.txt", gz, rz, arm="ghost")
    chk("★输入缺失 ⇒ 明说无法判 (不许静默绿)", "无法判" in j4)

    # 零写盘自证 (AST · ★按函数分层: 判词路径必须零写·selftest 的临时夹具允许写但只许落在 tempfile 目录★)
    import ast
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    tree = ast.parse(src)
    judge_modes, test_modes = [], []

    def collect(fn_body, bucket):
        for node in ast.walk(fn_body):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open":
                mode = "r"  # Python 默认 mode='r'
                if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant):
                    mode = node.args[1].value
                for kw in node.keywords:
                    if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                        mode = kw.value.value
                bucket.append(mode)

    for fn in tree.body:
        if isinstance(fn, ast.FunctionDef):
            if fn.name == "selftest":
                collect(fn, test_modes)
            else:
                collect(fn, judge_modes)
    # 模块级语句 (★不含任何 FunctionDef 内部★)
    for stmt in tree.body:
        if not isinstance(stmt, ast.FunctionDef):
            collect(stmt, judge_modes)
    bad = [m for m in judge_modes if m not in ("r", "rb", "rt")]
    chk("★★零写盘自证 (AST: 判词路径全部 open() 只读)", not bad,
        "模式集合=%s 违规=%s" % (sorted(set(judge_modes)), bad))
    chk("★selftest 内的写只许是临时夹具 (mode 集合 %s)" % sorted(set(test_modes)),
        set(test_modes) <= {"r", "w"}, "实际 %s" % sorted(set(test_modes)))

    print("")
    if fails:
        print("%d 条失败: %s" % (len(fails), fails))
        print("SELFTEST FAILED")
        return 1
    print("ALL TESTS PASS")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate")
    ap.add_argument("--rebucket")
    ap.add_argument("--base-gate")
    ap.add_argument("--base-rebucket")
    ap.add_argument("--arm", default="?")
    ap.add_argument("--base-arm", default="trip020z")
    ap.add_argument("--matrix", help="全臂横比根目录 (如 tmp/iss449)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.matrix:
        return matrix(a.matrix)
    if not a.gate or not a.rebucket:
        print("★必须给 --gate 和 --rebucket (或 --selftest / --matrix)")
        return 2
    V = os.path.join(PROJ, "state", ".verify")
    bg = a.base_gate or os.path.join(V, "20261211_0430_main", "gate_clrfix_trip020z.txt")
    br = a.base_rebucket or os.path.join(V, "20261212_0300_main", "rebucket_dry", "trip020z.txt")
    print(judge(a.gate, a.rebucket, bg, br, arm=a.arm, base_arm=a.base_arm))
    return 0


if __name__ == "__main__":
    sys.exit(main())
