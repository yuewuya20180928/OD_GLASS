#!/usr/bin/env python3
# 本轮 (2026-12-01 13:30) facts 判据比对: 7 类逐类 md5 + 正文 md5 (剔表头取数时刻行)
import hashlib, re, sys

TAGS = ['[板]', '[布线]', '[留证]', '[在跑]', '[当前在做]', '[待办]', '[守卫]']


def load(p):
    t = open(p, encoding='utf-8').read()
    d = {}
    for tag in TAGS:
        pat = re.escape(tag) + r'(.*)$'
        m = re.search(pat, t, re.M)
        d[tag] = hashlib.md5(m.group(1).strip().encode()).hexdigest()[:12] if m else 'MISSING'
    body = '\n'.join(l for l in t.splitlines() if not l.startswith('=== 进展播报'))
    return d, hashlib.md5(body.encode()).hexdigest()


cur, bodyc = load(sys.argv[1])
prev, bodyp = load(sys.argv[2])
allok = True
for k in TAGS:
    ok = cur[k] == prev.get(k)
    allok = allok and ok
    print(f'{k}\tcur={cur[k]}\tprev={prev.get(k)}\t{"OK" if ok else "DIFF"}')
print(f'body_md5\tcur={bodyc}\tprev={bodyp}\t{"OK" if bodyc == bodyp else "DIFF"}')
print('ALL_SAME' if allok and bodyc == bodyp else 'HAS_CHANGE')
