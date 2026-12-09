# -*- coding: utf-8 -*-
r"""把 249 组「同族尺寸不一致」分类：
  · 差几像素（噪声，原作者手绘偏差）→ 不管
  · 差 2 倍/4 倍（真问题）→ 记录
"""
import re
import struct
import zipfile
from collections import defaultdict

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"


def png_sz(data):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


def scan(apk):
    z = zipfile.ZipFile(apk)
    by_dir = defaultdict(dict)
    for n in z.namelist():
        if not n.endswith(".png") or not n.startswith("assets/www/img/"):
            continue
        try:
            sz = png_sz(z.read(n))
        except Exception:
            continue
        if sz:
            by_dir[n.rsplit("/", 1)[0]][n.rsplit("/", 1)[-1]] = sz
    return by_dir


SUFS = ("_gray", "-gray", "_acc", "-acc", "_alt", "-alt", "-detail", "_detail",
        "_wet", "-wet", "_torn", "-torn", "_frayed", "-frayed",
        "_tattered", "-tattered", "_used", "-used", "_dirty", "-dirty",
        "_bloody", "-bloody")


def family(fn):
    base = fn[:-4]
    changed = True
    while changed:
        changed = False
        for suf in SUFS:
            if base.endswith(suf):
                base = base[: -len(suf)]
                changed = True
                break
    return base


def groups(by_dir):
    out = []
    for d, files in by_dir.items():
        fam = defaultdict(dict)
        for fn, sz in files.items():
            fam[family(fn)][fn] = sz
        for f, members in fam.items():
            if len(members) < 2:
                continue
            if len(set(members.values())) > 1:
                out.append((d, f, members))
    return out


print("扫描...")
go = scan(OURS)
gb = scan(BASE)
ho = groups(go)
hb = groups(gb)
print("  我们: %d 组 / 原版: %d 组" % (len(ho), len(hb)))

# 分类
noise = []      # 差 <= 8 像素
double = []     # 差 2 倍左右
quad = []       # 差 4 倍左右
other = []      # 其它


def classify(members):
    sizes = sorted(set(members.values()))
    if len(sizes) < 2:
        return "noise"
    mn = min(sizes)
    mx = max(sizes)
    dw = mx[0] - mn[0]
    dh = mx[1] - mn[1]
    if abs(dw) <= 8 and abs(dh) <= 8:
        return "noise"
    ratio_w = mx[0] / mn[0] if mn[0] else 0
    ratio_h = mx[1] / mn[1] if mn[1] else 0
    r = max(ratio_w, ratio_h)
    if 1.8 <= r <= 2.2:
        return "double"
    if 3.6 <= r <= 4.4:
        return "quad"
    return "other"


for d, f, members in ho:
    c = classify(members)
    {"noise": noise, "double": double, "quad": quad, "other": other}[c].append((d, f, members))

print("\n=== 分类 ===")
print("  差 <= 8 像素（噪声）      : %d 组" % len(noise))
print("  差约 2 倍（真问题候选）    : %d 组" % len(double))
print("  差约 4 倍（真问题候选）    : %d 组" % len(quad))
print("  其它倍数                  : %d 组" % len(other))

for name, lst in (("2 倍", double), ("4 倍", quad), ("其它", other)):
    if not lst:
        continue
    print("\n=== %s 的组（前 12） ===" % name)
    for d, f, members in lst[:12]:
        print("\n  【%s】族=%s" % (d.replace("assets/www/", ""), f))
        for fn, sz in sorted(members.items()):
            print("     %-32s %dx%d" % (fn, sz[0], sz[1]))

# 原版是不是也有这些组？
print("\n" + "=" * 70)
print("=== 原版同位置有没有同样的不一致 ===")
base_keys = {(d, f) for d, f, _ in hb}
same_in_base = sum(1 for d, f, _ in ho if (d, f) in base_keys)
print("  我们的 %d 组里，原版也有不一致的: %d 组" % (len(ho), same_in_base))
print("  原版独有（我们已修好的）: %d 组" % len(base_keys - {(d, f) for d, f, _ in ho}))

# 我们独有 = 原版没有的
our_only = [(d, f, m) for d, f, m in ho if (d, f) not in base_keys]
print("  ★ 我们独有（原版一致、我们不一致）: %d 组" % len(our_only))
for d, f, members in our_only[:10]:
    print("\n  【%s】族=%s  ← 需要关注" % (d.replace("assets/www/", ""), f))
    for fn, sz in sorted(members.items()):
        print("     %-32s %dx%d" % (fn, sz[0], sz[1]))
