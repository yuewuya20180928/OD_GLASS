import re, hashlib, sys

mem = open("/home/yuewuya/.openclaw/workspace/memory/2026-11-05.md", encoding="utf-8").read()
blocks = re.findall(r"=== 进展播报 11-30 \d\d:\d\d:\d\d ===\n(.*?)\n```", mem, re.S)
if not blocks:
    print("NO_PREV_BLOCK")
    sys.exit(2)
prev = blocks[-1]
cur = open("/tmp/_bcast_facts.txt", encoding="utf-8").read()
cur_body = "\n".join(cur.splitlines()[1:])

pl = prev.splitlines()
cl = cur_body.splitlines()
print("prev_lines=%d cur_lines=%d" % (len(pl), len(cl)))

def tag(a):
    for t in ("[板]", "[布线]", "[留证]", "[在跑]", "[当前在做]", "[待办]", "[守卫]"):
        if a.startswith(t):
            return t
    return "text"

ident = True
for i in range(max(len(pl), len(cl))):
    a = pl[i] if i < len(pl) else "<MISSING>"
    b = cl[i] if i < len(cl) else "<MISSING>"
    same = (a == b)
    if not same:
        ident = False
    ha = hashlib.md5(a.encode()).hexdigest()[:12] if a != "<MISSING>" else "-"
    hb = hashlib.md5(b.encode()).hexdigest()[:12] if b != "<MISSING>" else "-"
    show = a[:70] if tag(a) != "text" else ""
    print("%s %-10s %s %s %s" % ("SAME" if same else "DIFF", tag(a), ha, hb, show))

print("ALL_IDENTICAL:", ident)

# board fingerprint direct read
import os, subprocess
b = "/home/yuewuya/.openclaw/workspace/projects/smart_glasses/"
import glob
cands = glob.glob(b + "**/*.kicad_pcb", recursive=True)
for c in sorted(cands):
    st = os.stat(c)
    md5 = hashlib.md5(open(c, "rb").read()).hexdigest()
    print("BOARD %s size=%d mtime=%s md5=%s" % (os.path.basename(c), st.st_size, st.st_mtime, md5))

# grep for release stamp
txt = open("/tmp/_bcast_facts.txt", encoding="utf-8").read()
print("RELEASE_STAMP_COUNT:", txt.count("已放行"))
