# -*- coding: utf-8 -*-
r"""撤销第57轮全部 A 类修复：407 张全部恢复第56轮原样。

为什么不只恢复 64 张：
  第57轮我按「同目录主流尺寸」判定 A 类，把 407 张缩小。
  但用户反馈「之前都没有这个问题」→ 说明第56轮（BESC 原样）才是正常的。
  而 64 张已被证实确实是误缩（同族有更大文件）。
  剩下 343 张无法排除同类误判（很多目录里我的「主流」判据本身就基于被 BESC 改造过的状态）。

  最安全的做法：把第57轮改过的 407 张【全部】还原成第56轮的原始字节。
  这样直接回到用户确认正常的版本，且画质无损（取原始 PNG，不是 upscale）。
"""
import os
import struct
import sys
import zipfile

CURRENT = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BEFORE = r"E:\TAML\_dol\archive\欲都孤儿-GNH个人整合版-2026.11.27_第56轮_换行符修复恢复126patch.apk"
OUT = r"E:\TAML\_dol\work\DoL-revert-a-type.apk"


def png_size(data):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


print("加载...")
zc = zipfile.ZipFile(CURRENT)
zb = zipfile.ZipFile(BEFORE)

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

# 第57轮缩小过的全部
shrunken = {}
for n in cur:
    if n not in bef:
        continue
    if cur[n] == bef[n]:
        continue
    if cur[n][0] < bef[n][0] or cur[n][1] < bef[n][1]:
        shrunken[n] = (bef[n], cur[n])

print("=== 第57轮缩小过的: %d 张 ===" % len(shrunken))

# 按「是否同族有更大」分类，便于记录
from collections import defaultdict
cur_by_dir = defaultdict(dict)
for n, sz in cur.items():
    cur_by_dir[n.rsplit("/", 1)[0]][n.rsplit("/", 1)[-1]] = sz


def family(fn):
    base = fn[:-4]
    for suf in ("_gray", "-gray", "_acc", "-acc", "_alt", "-alt", "-detail", "_detail"):
        if base.endswith(suf):
            base = base[: -len(suf)]
    return base


type_a = []   # 同族有更大 = 确定误缩
type_b = []   # 同族无更大 = 存疑，但一并撤销
for n, (was, now) in shrunken.items():
    d = n.rsplit("/", 1)[0]
    fn = n.rsplit("/", 1)[-1]
    fam = family(fn)
    siblings = cur_by_dir.get(d, {})
    bigger = [(s, sz) for s, sz in siblings.items()
              if s != fn and family(s) == fam and (sz[0] > now[0] or sz[1] > now[1])]
    (type_a if bigger else type_b).append(n)

print("  确定误缩（同族有更大）: %d" % len(type_a))
print("  存疑（同族无更大）    : %d" % len(type_b))
print()

# 尺寸变化分布
from collections import Counter
dist = Counter("%dx%d -> %dx%d" % (was[0], was[1], now[0], now[1])
               for was, now in shrunken.values())
print("=== 尺寸变化分布 ===")
for k, v in dist.most_common(15):
    print("  %-24s %d 张" % (k, v))

if not shrunken:
    print("无需恢复")
    sys.exit(0)

# 重建
changed = 0
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as zo:
    for info in zc.infolist():
        fn = info.filename
        data = zc.read(fn)
        if fn in shrunken:
            data = zb.read(fn)
            changed += 1
        zi = zipfile.ZipInfo(fn, date_time=info.date_time)
        zi.compress_type = info.compress_type
        zi.external_attr = info.external_attr
        zo.writestr(zi, data)

print("\n✅ 已还原 %d 张" % changed)
print("输出:", OUT, "%.2f MB" % (os.path.getsize(OUT) / 1024 / 1024))

# 校验：全部与第56轮一致
z2 = zipfile.ZipFile(OUT)
bad = 0
for n, (was, now) in shrunken.items():
    got = png_size(z2.read(n))
    if got != was:
        bad += 1
        if bad <= 5:
            print("  ❌ %s 得到 %s 期望 %s" % (n.replace("assets/www/", ""), got, was))
print("校验: %d/%d 通过" % (len(shrunken) - bad, len(shrunken)))

# 最终复查：与第56轮在 img/ 下的差异
print("\n=== 与第56轮的全量对比（img/ 下）===")
cur3 = {}
for n in z2.namelist():
    if n.startswith("assets/www/img/") and n.endswith(".png"):
        sz = png_size(z2.read(n))
        if sz:
            cur3[n] = sz
diff = [(n, bef[n], cur3[n]) for n in cur3 if n in bef and cur3[n] != bef[n]]
print("  尺寸不同的: %d 张" % len(diff))
for n, a, b in diff[:10]:
    print("    %-56s 第56轮 %dx%d  现在 %dx%d" % (n.replace("assets/www/", ""), a[0], a[1], b[0], b[1]))
