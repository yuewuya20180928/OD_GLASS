#!/usr/bin/env python3
"""ESD 区实验: 只改 /tmp 副本的原始 s-expr 文本 (确定性, 可 diff 可核)

变体:
  V0  基线 (不动)
  V1  删 4 条「落点桩段」: T1(T+ 24fb3dfb) T4(T+ cb681ca6) U2(N- 14a7c707) U6(N- b8c2889c)
  V2  = V1 + 两个落点各纵向外偏 δ (T2 端点 y+=δ ; U7 端点 y-=δ)
  V3  = V2 但 δ 可传 (默认 0.07)
"""
import hashlib
import re
import sys

SRC = "tmp/iss449/iss449f1g_trip020z/clrfix_final/final_clrfix_iss449f1g_trip020z.kicad_pcb"

# uuid -> 备注
DEL4 = [
    ("24fb3dfb-6510-4f5f-b46c-9284e9b73f50", "T1 D+ 横向落点桩 (139.45,7.45)->(139.55,7.45)"),
    ("cb681ca6-4990-4f27-bb15-3a4d5aed8691", "T4 D+ 自上方落点桩 (139.575,7.575)->(139.55,7.45)"),
    ("14a7c707-0c4d-4777-8a1a-648c7fc25acb", "U2 D- 横向落点桩 (139.45,7.075)->(139.55,7.1)"),
    ("b8c2889c-fee2-4368-b38a-fe5bc43d1bdd", "U6 D- 自右下落点桩 (139.7,6.95)->(139.55,7.1)"),
]
# 落点: uuid -> (端点关键字, y 方向)
NUDGE = {
    "32dcfaa6-d0b3-49e0-800d-563dfbef17e5": ("end", +1),    # T2 D+ 端点 y += δ
    "f75f1575-131f-4c5a-9be1-f9442d6438c2": ("end", -1),    # U7 D- 端点 y -= δ
}


def block_span(txt, uuid):
    """返回 (start,end) 该 uuid 所属顶层 (segment ...) / (via ...) 块的字符区间"""
    i = txt.find('(uuid "%s")' % uuid)
    if i < 0:
        return None
    # 往回找最近的 "(segment" / "(via" / "(arc" 起始
    j = max(txt.rfind("(segment", 0, i), txt.rfind("(via", 0, i), txt.rfind("(arc", 0, i))
    # 往回找块首行
    ls = txt.rfind("\n", 0, j) + 1
    # 往前往后找该块的结束 "\t)" —— 以块首缩进层的 "\n\t)" 为界
    k = txt.find("\n\t)", i)
    if k < 0:
        return None
    return ls, k + 3


def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "V0"
    out = sys.argv[2] if len(sys.argv) > 2 else "/tmp/esd_%s.kicad_pcb" % variant
    delta = float(sys.argv[3]) if len(sys.argv) > 3 else 0.07

    txt = open(SRC, encoding="utf-8").read()
    orig_md5 = hashlib.md5(txt.encode()).hexdigest()
    log = []

    if variant in ("V1", "V2", "V3"):
        for uuid, note in DEL4:
            sp = block_span(txt, uuid)
            if sp is None:
                print("★未找到块:", uuid, note)
                sys.exit(2)
            s, e = sp
            blk = txt[s:e]
            txt = txt[:s] + txt[e:]
            log.append("删 %s | %s" % (uuid[:8], note))

    if variant in ("V2", "V3"):
        for uuid, (key, sign) in NUDGE.items():
            sp = block_span(txt, uuid)
            if sp is None:
                print("★未找到块:", uuid)
                sys.exit(2)
            s, e = sp
            blk = txt[s:e]
            m = re.search(r"\((start|end) ([-\d.]+) ([-\d.]+)\)", blk)
            # 取 (end ...) 那一行
            m2 = re.search(r"\(end ([-\d.]+) ([-\d.]+)\)", blk)
            if not m2:
                print("★块内无 end:", uuid)
                sys.exit(2)
            x, y = float(m2.group(1)), float(m2.group(2))
            ny = round(y + sign * delta, 4)
            newblk = blk.replace("(end %s %s)" % (m2.group(1), m2.group(2)),
                                 "(end %s %s)" % (m2.group(1), ny), 1)
            assert newblk != blk
            txt = txt[:s] + newblk + txt[e:]
            log.append("偏 %s | end (%s,%s) -> (%s,%s)" % (uuid[:8], x, y, x, ny))

    open(out, "w", encoding="utf-8").write(txt)
    new_md5 = hashlib.md5(txt.encode()).hexdigest()
    print("变体=%s δ=%s" % (variant, delta))
    for l in log:
        print("   ", l)
    print("源 md5=%s (%d B)" % (orig_md5, len(txt)))
    print("出 md5=%s -> %s (%d B)" % (new_md5, out, len(txt)))
    # 自证: 源文件未被改动
    back = hashlib.md5(open(SRC, "rb").read()).hexdigest()
    print("★源文件自检 md5 =", back, "未变" if back == orig_md5 else "★★源被改了★★")


if __name__ == "__main__":
    main()
