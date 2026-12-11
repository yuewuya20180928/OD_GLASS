#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
★ 2026-12-12 04:3x main: 生成【配方合并臂】脚本副本 ★
  臂 ad = 臂 ac 配方 + CONN_LIGHT:2.0:DOWN + PAIR_RING_MIN=4 + GND_SHARE_ROW=1 + 【集合A 提到最前】
  臂 ae = 臂 ac 配方 + CONN_LIGHT:2.0:DOWN + PAIR_RING_MIN=4 + GND_SHARE_ROW=1 + PCB_BUDGET_ESCALATE=1 (★保持臂 z 的名单次序★)
  ⇒ ad vs ae = 恰好两个变量差 (名单次序 / 预算刀) ⇒ 两臂互相仍可 A/B
  ★底本 = run_arm_trip020ac.sh (零改源码·GEN 副本 md5 与臂 z 逐字节相同)★
  ★本脚本只写 tmp/iss449/ 下的两个新副本·不碰任何真源表/闸/板★
"""
import os

BASE = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses/tmp/iss449"
src = open(os.path.join(BASE, "run_arm_trip020ac.sh"), encoding="utf-8").read()

AC_CASE = ('  trip020ac) TAG=iss449f1g_trip020ac ; '
           'SNAP=logs/iss449/iss449d2_swlast_ripup_multi/03_arm_env_snapshot.txt ;;\n')

NEW_BLOCK = """
# ★★★2026-12-12 04:3x main · 配方合并臂 (臂 ad / 臂 ae)★★
#   ★依据 (★全部本机实测·零抄报告★):
#     ① 31 臂横比 (state/_judge_arm_two_criteria.py --matrix) = T6 净【无一臂 > 0】⇒ 单变量归因这条路已到顶
#     ② 但【零和】不等于【无解】⇒ 把【历史上各自修好过判红网】的旋钮【合并到一个臂】里试一次
#     ③ GND_SHARE_ROW=1 (臂 q) = 实测把 I2C_B_SCL + UART_RX 拉通
#     ④ CONN_LIGHT:2.0:DOWN (臂 r) + GND_ESC_FIX=1 (臂 z) + PAIR_RING_MIN=4 (臂 p·DRC 10 最优)
#     ⑤ 集合A 提到最前 (臂 ac) = 实测修好 CSI_D0_D3_P/LED_B/CARRIER_BOARD_EN/PG_AND/KEY_CAM (★但净 −5 ⇒ 只给 ad★)
if [ "$V" = "trip020ad" ] || [ "$V" = "trip020ae" ]; then
  export PCB_GND_SHARE_ROW=1
  export PCB_CONN_GND_ESCAPE="CONN_CAM:4.0;CONN_LIGHT:2.0:DOWN"
  export PCB_PAIR_RING_MIN=4
  echo "★$V 配方合并臂: GND_SHARE_ROW=1 + CONN_LIGHT:2.0:DOWN + PAIR_RING_MIN=4"
fi
if [ "$V" = "trip020ad" ]; then
  export PCB_BUDGET_ESCALATE=1
  echo "★trip020ad 额外: PCB_BUDGET_ESCALATE=1 (★臂 o 单独试无效·★此处只作组合臂一枚·★)"
fi
"""


def mk(v, tag, order_arm):
    t = src
    # ① case 行
    assert AC_CASE in t, "ac case anchor missing"
    t = t.replace(AC_CASE, AC_CASE + '  %s) TAG=iss449f1g_%s ; '
                  'SNAP=logs/iss449/iss449d2_swlast_ripup_multi/03_arm_env_snapshot.txt ;;\n' % (v, tag), 1)
    # ② 所有 `|| [ "$V" = "trip020ac" ]` 链 (acdown 底 / PAIR_BEFORE_PWR / PRIO_SPAN_SORT / GND_ESC_FIX)
    t = t.replace('|| [ "$V" = "trip020ac" ]', '|| [ "$V" = "trip020ac" ] || [ "$V" = "%s" ]' % v)
    # ③ CONN_LIGHT 逃逸块
    old = 'if [ "$V" = "trip020r" ] || [ "$V" = "trip020z" ]; then\n  export PCB_CONN_GND_ESCAPE="CONN_CAM:4.0;CONN_LIGHT:2.0:DOWN"'
    assert old in t, "conn_light anchor missing"
    t = t.replace(old, 'if [ "$V" = "trip020r" ] || [ "$V" = "trip020z" ] || [ "$V" = "%s" ]; then\n'
                  '  export PCB_CONN_GND_ESCAPE="CONN_CAM:4.0;CONN_LIGHT:2.0:DOWN"' % v, 1)
    # ④ PAIR_RING_MIN 块
    old = 'if [ "$V" = "trip020p" ]; then\n  export PCB_PAIR_RING_MIN=4'
    assert old in t, "ring anchor missing"
    t = t.replace(old, 'if [ "$V" = "trip020p" ] || [ "$V" = "%s" ]; then\n  export PCB_PAIR_RING_MIN=4' % v, 1)
    # ⑤ 集合A 名单次序块 (只有 ad 要)
    old = 'if [ "$V" = "trip020ac" ]; then\n  export PCB_PRIORITY_NETS="CSI_D0_D3_P;LED_B;CARRIER_BOARD_EN;I2C_B_SCL;LED_G;'
    assert old in t, "order anchor missing"
    if order_arm:
        t = t.replace(old, 'if [ "$V" = "trip020ac" ] || [ "$V" = "%s" ]; then\n'
                      '  export PCB_PRIORITY_NETS="CSI_D0_D3_P;LED_B;CARRIER_BOARD_EN;I2C_B_SCL;LED_G;' % v, 1)
    # ⑥ 新旋钮块插在 RESERVE 块之前
    anchor = '# ★★★ ① 补 PCB_ROUTE_RESERVE (★整串·单行·现读★) ★★★'
    assert anchor in t, "reserve anchor missing"
    t = t.replace(anchor, NEW_BLOCK.lstrip("\n") + "\n" + anchor, 1)
    # ⑦ usage 行
    t = t.replace("trip020ac [--bg|--dry]", "trip020ac|trip020ad|trip020ae [--bg|--dry]")
    out = os.path.join(BASE, "run_arm_%s.sh" % v)
    open(out, "w", encoding="utf-8").write(t)
    os.chmod(out, 0o755)
    return out


for v, tag, order_arm in (("trip020ad", "iss449f1g_trip020ad", True),
                           ("trip020ae", "iss449f1g_trip020ae", False)):
    p = mk(v, tag, order_arm)
    print("写出:", p, os.path.getsize(p), "B")

print("★自证: 两副本里 V=trip020ad/ae 会命中的 if 条件逐条列出 ★")
for v in ("trip020ad", "trip020ae"):
    t = open(os.path.join(BASE, "run_arm_%s.sh" % v), encoding="utf-8").read()
    hits = [ln.strip() for ln in t.splitlines()
            if ('"$V" = "%s"' % v) in ln or ('"$V" = "trip020ac"' in ln and "if [" in ln)]
    print("---", v, "---")
    for h in hits:
        print("   ", h[:150])
