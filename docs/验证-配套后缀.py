# -*- coding: utf-8 -*-
r"""验证子 agent 的建议：包里到底有没有 _wet / _torn / _frayed 这类配套后缀。

如果有 -> 说明 family() 确实漏了，误缩检测可能漏报，需要扩展后重跑。
如果没有 -> 说明当前 family() 够用，无需改。
"""
import re
import struct
import zipfile
from collections import Counter, defaultdict

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
z = zipfile.ZipFile(OURS)

CANDIDATES = ["_wet", "-wet", "_torn", "-torn", "_frayed", "-frayed",
              "_tattered", "-tattered", "_used", "-used", "_dirty", "-dirty",
              "_bloody", "-bloody", "_alt2", "_v2", "-v2", "_acc2"]

print("=== 1) 各候选后缀在 img/ 下出现次数 ===")
cnt = Counter()
for n in z.namelist():
    if not n.endswith(".png") or not n.startswith("assets/www/img/"):
        continue
    base = n[:-4]
    for suf in CANDIDATES:
        if base.endswith(suf):
            cnt[suf] += 1

if cnt:
    for s, c in cnt.most_common():
        print("  %-14s %d 个文件" % (s, c))
else:
    print("  一个都没有")

print("\n=== 2) 抽样：带这些后缀的文件全路径 ===")
shown = 0
for n in z.namelist():
    if not n.endswith(".png"):
        continue
    base = n[:-4]
    hit = [s for s in CANDIDATES if base.endswith(s)]
    if hit and shown < 15:
        print("  %-70s [%s]" % (n.replace("assets/www/", ""), ",".join(hit)))
        shown += 1
if shown == 0:
    print("  无")

print("\n=== 3) 反查：所有 png 的文件名后缀分布（最后 8 个字符）===")
suf8 = Counter()
for n in z.namelist():
    if n.endswith(".png"):
        fn = n.rsplit("/", 1)[-1][:-4]     # 去 .png
        # 取最后一个 - 或 _ 之后的部分
        m = re.search(r"[_-]([A-Za-z][\w]*)$", fn)
        suf8[m.group(1).lower() if m else "(无)"] += 1
for s, c in suf8.most_common(25):
    print("  %-16s %5d" % (s, c))

print("\n=== 4) 关键：同目录里「同前缀不同后缀」的组，尺寸是否一致 ===")
by_dir = defaultdict(dict)


def png_sz(data):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


for n in z.namelist():
    if not n.endswith(".png") or not n.startswith("assets/www/img/"):
        continue
    try:
        sz = png_sz(z.read(n))
    except Exception:
        continue
    if not sz:
        continue
    d = n.rsplit("/", 1)[0]
    by_dir[d][n.rsplit("/", 1)[-1]] = sz


def family_ext(fn):
    """扩展版 family：剥更多后缀"""
    base = fn[:-4]
    SUFS = ("_gray", "-gray", "_acc", "-acc", "_alt", "-alt", "-detail", "_detail",
            "_wet", "-wet", "_torn", "-torn", "_frayed", "-frayed",
            "_tattered", "-tattered", "_used", "-used", "_dirty", "-dirty",
            "_bloody", "-bloody")
    changed = True
    while changed:
        changed = False
        for suf in SUFS:
            if base.endswith(suf):
                base = base[: -len(suf)]
                changed = True
                break
    return base


# 找「同目录同族但尺寸不一致」的
inconsistent = []
for d, files in by_dir.items():
    fam = defaultdict(dict)
    for fn, sz in files.items():
        fam[family_ext(fn)][fn] = sz
    for f, members in fam.items():
        if len(members) < 2:
            continue
        sizes = set(members.values())
        if len(sizes) > 1:
            inconsistent.append((d, f, members))

print("  同族但尺寸不一致的组: %d" % len(inconsistent))
for d, f, members in inconsistent[:20]:
    print("\n  【%s】族=%s" % (d.replace("assets/www/", ""), f))
    for fn, sz in sorted(members.items()):
        print("     %-30s %dx%d" % (fn, sz[0], sz[1]))
