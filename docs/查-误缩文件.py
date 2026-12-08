# -*- coding: utf-8 -*-
r"""找出第57轮 A 类修复中被「误缩」的文件。

误判根因：
  我用「同目录主流尺寸」当正确值，但实际规则是「同一文件族（同前缀）应该同尺寸」。
  例：garterstockings 目录
     full.png       256x256  ← BESC 正确尺寸
     full_gray.png  256x256  ← 配套，原版没有所以没被我改
     frayed/tattered/torn  256x128  ← 破损状态，本来就小
  我按「3:2 多数」把 full.png 缩成 256x128，破坏了 full 系列的一致性。

正确判据（本脚本）：
  对第57轮改过的每个文件 F：
    1) 取它的「文件族前缀」（去掉 _gray / -gray / _acc / -acc / -alt 等后缀）
    2) 在**当前包**里找同族的其它文件
    3) 若同族里有比 F「现在尺寸」更大的文件 → F 缩错了，需要恢复
"""
import struct
import sys
import zipfile
from collections import defaultdict

CURRENT = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BEFORE = r"E:\TAML\_dol\archive\欲都孤儿-GNH个人整合版-2026.11.27_第56轮_换行符修复恢复126patch.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"


def png_size(data):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


def load(apk):
    z = zipfile.ZipFile(apk)
    d = {}
    for n in z.namelist():
        if n.endswith(".png"):
            sz = png_size(z.read(n))
            if sz:
                d[n] = sz
    return d


print("加载三个包...")
cur = load(CURRENT)
bef = load(BEFORE)
bs = load(BASE)
print("  当前 %d / 第56轮 %d / 原版 %d" % (len(cur), len(bef), len(bs)))

# 找出「第56轮 -> 当前」尺寸变小、且原版存在的文件（= 我第57轮改过的）
changed = []
for n in cur:
    if n not in bef:
        continue
    if cur[n] == bef[n]:
        continue
    if cur[n][0] < bef[n][0] or cur[n][1] < bef[n][1]:
        changed.append((n, bef[n], cur[n]))

print("\n第57轮缩小过的文件: %d 张" % len(changed))

# 按目录分组，检查「同族是否还有更大的」
by_dir = defaultdict(list)
for n, was, now in changed:
    by_dir[n.rsplit("/", 1)[0]].append((n.rsplit("/", 1)[-1], was, now))

# 当前包里同目录所有文件
cur_by_dir = defaultdict(dict)
for n, sz in cur.items():
    cur_by_dir[n.rsplit("/", 1)[0]][n.rsplit("/", 1)[-1]] = sz


def family(fn):
    """取文件族：去掉常见的颜色/配件后缀。"""
    base = fn[:-4]
    for suf in ("_gray", "-gray", "_acc", "-acc", "_alt", "-alt", "-detail", "_detail"):
        if base.endswith(suf):
            base = base[: -len(suf)]
    return base


suspect = []
for d, items in by_dir.items():
    siblings = cur_by_dir.get(d, {})
    for fn, was, now in items:
        fam = family(fn)
        # 同目录里同族、且比 now 更大的
        bigger = [(s, sz) for s, sz in siblings.items()
                  if family(s) == fam and (sz[0] > now[0] or sz[1] > now[1])]
        if bigger:
            suspect.append((d, fn, was, now, bigger))

print("\n=== 疑似误缩（同族里还有更大的）: %d 张 ===" % len(suspect))
if suspect:
    by_d = defaultdict(list)
    for d, fn, was, now, bigger in suspect:
        by_d[d].append((fn, was, now, bigger))
    for d in sorted(by_d):
        print("\n【%s】" % d.replace("assets/www/", ""))
        for fn, was, now, bigger in sorted(by_d[d]):
            bstr = ", ".join("%s %dx%d" % (s, v[0], v[1]) for s, v in bigger[:3])
            print("   %-32s 第56轮 %dx%d -> 现在 %dx%d   同族更大: %s"
                  % (fn, was[0], was[1], now[0], now[1], bstr))

# 也统计：同目录里「原版没有、尺寸更大」的配套文件（像 full_gray）
print("\n\n=== 另一类证据：同族里有「原版没有」的大尺寸文件 ===")
extra_evidence = []
for d, items in by_dir.items():
    siblings = cur_by_dir.get(d, {})
    for fn, was, now in items:
        fam = family(fn)
        newcomers = [(s, sz) for s, sz in siblings.items()
                     if family(s) == fam and s not in bs and (sz[0] > now[0] or sz[1] > now[1])]
        if newcomers:
            extra_evidence.append((d, fn, now, newcomers))

seen = set()
for d, fn, now, nw in extra_evidence:
    k = (d, fn)
    if k in seen:
        continue
    seen.add(k)
    print("   %-58s 现在 %dx%d  同族新增: %s"
          % (fn, now[0], now[1], ", ".join("%s %dx%d" % (s, v[0], v[1]) for s, v in nw[:2])))

print("\n\n=== 汇总 ===")
print("  第57轮缩小: %d 张" % len(changed))
print("  疑似误缩  : %d 张（同族有更大）" % len(suspect))
print("  额外证据  : %d 张（同族有原版没有的大图）" % len(seen))
