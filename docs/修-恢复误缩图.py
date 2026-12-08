# -*- coding: utf-8 -*-
r"""恢复第57轮被误缩的 64 张图（从第56轮归档取原始文件）。

判据：同「文件族」里还有更大的（如 full_gray.png 比 full.png 大），
      说明该族需要大画布，我把 full.png 缩成 256x128 是错的。

取源：第56轮归档（A 类修复前的状态，那时尺寸是 BESC 原样）。
      直接复制原始 PNG 字节，不做 upscale，画质无损。
"""
import io
import os
import struct
import sys
import zipfile
from collections import defaultdict

CURRENT = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BEFORE = r"E:\TAML\_dol\archive\欲都孤儿-GNH个人整合版-2026.11.27_第56轮_换行符修复恢复126patch.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"
OUT = r"E:\TAML\_dol\work\DoL-unshrink.apk"


def png_size(data):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


print("加载...")
zc = zipfile.ZipFile(CURRENT)
zb = zipfile.ZipFile(BEFORE)
zg = zipfile.ZipFile(BASE)

cur = {}
for n in zc.namelist():
    if n.endswith(".png"):
        sz = png_size(zc.read(n))
        if sz:
            cur[n] = sz
bef = {}
for n in zb.namelist():
    if n.endswith(".png"):
        sz = png_size(zb.read(n))
        if sz:
            bef[n] = sz
bs = set()
for n in zg.namelist():
    if n.endswith(".png"):
        bs.add(n)

# ============ 找出误缩的 ============
cur_by_dir = defaultdict(dict)
for n, sz in cur.items():
    cur_by_dir[n.rsplit("/", 1)[0]][n.rsplit("/", 1)[-1]] = sz


def family(fn):
    base = fn[:-4]
    for suf in ("_gray", "-gray", "_acc", "-acc", "_alt", "-alt", "-detail", "_detail"):
        if base.endswith(suf):
            base = base[: -len(suf)]
    return base


suspect = {}
for n in cur:
    if n not in bef or cur[n] == bef[n]:
        continue
    if not (cur[n][0] < bef[n][0] or cur[n][1] < bef[n][1]):
        continue
    d = n.rsplit("/", 1)[0]
    fn = n.rsplit("/", 1)[-1]
    fam = family(fn)
    siblings = cur_by_dir.get(d, {})
    bigger = [(s, sz) for s, sz in siblings.items()
              if s != fn and family(s) == fam and (sz[0] > cur[n][0] or sz[1] > cur[n][1])]
    if bigger:
        suspect[n] = (bef[n], cur[n], bigger)

print("=== 需恢复: %d 张 ===\n" % len(suspect))
byd = defaultdict(list)
for n, (was, now, bigger) in suspect.items():
    byd[n.rsplit("/", 1)[0]].append((n.rsplit("/", 1)[-1], was, now, bigger))

for d in sorted(byd):
    print("【%s】" % d.replace("assets/www/", ""))
    for fn, was, now, bigger in sorted(byd[d]):
        print("   %-28s %dx%d -> 恢复 %dx%d" % (fn, now[0], now[1], was[0], was[1]))
    print()

if not suspect:
    print("无需恢复")
    sys.exit(0)

# ============ 重建 APK ============
changed = 0
missing = []
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as zo:
    for info in zc.infolist():
        fn = info.filename
        data = zc.read(fn)
        if fn in suspect:
            try:
                data = zb.read(fn)          # 直接取第56轮原始字节
                changed += 1
            except Exception as e:
                missing.append((fn, str(e)))
        zi = zipfile.ZipInfo(fn, date_time=info.date_time)
        zi.compress_type = info.compress_type
        zi.external_attr = info.external_attr
        zo.writestr(zi, data)

print("✅ 已恢复 %d 张" % changed)
if missing:
    print("⚠ 失败 %d:" % len(missing))
    for f, e in missing[:5]:
        print("   ", f, e)
print("输出:", OUT, "%.2f MB" % (os.path.getsize(OUT) / 1024 / 1024))

# ============ 校验 ============
z2 = zipfile.ZipFile(OUT)
bad = 0
for n, (was, now, bigger) in suspect.items():
    got = png_size(z2.read(n))
    if got != was:
        bad += 1
        if bad <= 5:
            print("  ❌ %s 得到 %s 期望 %s" % (n.replace("assets/www/", ""), got, was))
print("校验: %d/%d 通过" % (len(suspect) - bad, len(suspect)))

# 复查：同族是否一致了
print("\n=== 复查同族一致性 ===")
z3 = zipfile.ZipFile(OUT)
cur2 = {}
for n in z3.namelist():
    if n.endswith(".png"):
        sz = png_size(z3.read(n))
        if sz:
            cur2[n] = sz
still = 0
for n in suspect:
    d = n.rsplit("/", 1)[0]
    fn = n.rsplit("/", 1)[-1]
    fam = family(fn)
    siblings = {k.rsplit("/", 1)[-1]: v for k, v in cur2.items() if k.rsplit("/", 1)[0] == d}
    bigger = [(s, sz) for s, sz in siblings.items()
              if s != fn and family(s) == fam and (sz[0] > cur2[n][0] or sz[1] > cur2[n][1])]
    if bigger:
        still += 1
        print("  ⚠ 仍不一致: %s %dx%d  同族更大: %s" % (fn, cur2[n][0], cur2[n][1], bigger[:2]))
print("  仍不一致: %d / %d" % (still, len(suspect)))
