#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""main 本机独立几何指纹计算器 (★零复用任何 agent 的解析器★)

用途: 验证「三块同几何的臂板, 板 md5 三各不相同, 但几何指纹相同」这条命题,
      并给 sw-lead 的 ISS-434 提供【可复现的指纹口径定义】。

几何指纹 = sha256( 板框(Edge.Cuts 图形) || 器件位号/位置/旋转 || 网名集合 )
★刻意【不含】走线/铜/丝印/属性文本 ⇒ 同一版几何在不同布线尝试下指纹必须相同★
"""
import hashlib
import re
import sys

TOKEN_RE = re.compile(r'"((?:[^"\\]|\\.)*)"|(\()|(\))|([^\s()]+)')


class Q(str):
    """带引号的字符串字面量 (与裸 token 区分开)"""
    __slots__ = ()


def tokenize(text):
    out = []
    for m in TOKEN_RE.finditer(text):
        q, lp, rp, bare = m.groups()
        if q is not None:
            out.append(Q(q.replace('\\"', '"')))
        elif lp:
            out.append('(')
        elif rp:
            out.append(')')
        else:
            out.append(bare)
    return out


def parse(tokens):
    pos = 0

    def node():
        nonlocal pos
        tok = tokens[pos]
        if tok == '(':
            pos += 1
            out = []
            while tokens[pos] != ')':
                out.append(node())
            pos += 1
            return out
        pos += 1
        return tok

    return node()


def find_all(node, name, out=None):
    if out is None:
        out = []
    if isinstance(node, list):
        if node and node[0] == name:
            out.append(node)
        for ch in node:
            find_all(ch, name, out)
    return out


def geo_fp(path):
    tree = parse(tokenize(open(path, encoding='utf-8', errors='ignore').read()))

    edge = set()
    for kind in ('gr_line', 'gr_rect', 'gr_arc', 'gr_circle'):
        for blk in find_all(tree, kind):
            layer = None
            for ch in blk[1:]:
                if isinstance(ch, list) and ch[0] == 'layer':
                    layer = ch[1]
                    break
            if layer != 'Edge.Cuts':
                continue
            for ch in blk[1:]:
                if isinstance(ch, list) and ch[0] in ('start', 'end', 'center', 'mid'):
                    edge.add((kind, ch[0], ch[1], ch[2]))

    fps = []
    for blk in find_all(tree, 'footprint'):
        ref = None
        for ch in blk[1:]:
            if isinstance(ch, list) and ch[0] == 'property' and len(ch) > 1 and ch[1] == 'Reference':
                ref = ch[2]
                break
        at = None
        for ch in blk[1:]:
            if isinstance(ch, list) and ch[0] == 'at':
                at = ch
                break
        if ref and at:
            fps.append((str(ref), str(at[1]), str(at[2]), str(at[3]) if len(at) > 3 else '0'))

    nets = sorted(set(str(n[1]) for n in find_all(tree, 'net') if isinstance(n[1], Q)))

    h = hashlib.sha256()
    for e in sorted(edge):
        h.update(repr(e).encode())
    h.update(b'|FP|')
    for f in sorted(fps):
        h.update('|'.join(f).encode())
    h.update(b'|NETS|')
    for n in nets:
        h.update(n.encode())
    return h.hexdigest(), len(edge), len(fps), len(nets)


if __name__ == '__main__':
    for p in sys.argv[1:]:
        fpv, ne, nf, nn = geo_fp(p)
        md5 = hashlib.md5(open(p, 'rb').read()).hexdigest()
        print('%-44s 板md5=%s 几何指纹=%s  edge=%d fp=%d nets=%d'
              % (p.split('/')[-1], md5[:12], fpv[:16], ne, nf, nn))
