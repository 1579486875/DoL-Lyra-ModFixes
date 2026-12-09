# -*- coding: utf-8 -*-
r"""核实 BigInt 匹配到底是什么（762 vs 155，差 607）。"""
import re
import zipfile
from collections import Counter

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"

zo = zipfile.ZipFile(OURS)
ro = zo.read("assets/www/index.html").decode("utf-8", "replace")
zb = zipfile.ZipFile(BASE)
rb = zb.read("assets/www/index.html").decode("utf-8", "replace")

PAT = r"(?<![\w.])(\d+)(n)(?![\w])"

print("=== 我们：匹配到的实际文本（前 25 个，含上下文）===")
seen = Counter()
shown = 0
for m in re.finditer(PAT, ro):
    seg = ro[max(0, m.start() - 45):m.end() + 45].replace("\n", " ")
    key = m.group(0)
    seen[key] += 1
    if shown < 25:
        print("\n  [%s] @%d" % (key, m.start()))
        print("    ...%s..." % seg)
        shown += 1

print("\n=== 我们：匹配值的分布（前 20）===")
for k, v in seen.most_common(20):
    print("  %-10s x%d" % (k, v))

print("\n=== 原版：匹配值的分布（前 10）===")
seenb = Counter()
for m in re.finditer(PAT, rb):
    seenb[m.group(0)] += 1
for k, v in seenb.most_common(10):
    print("  %-10s x%d" % (k, v))

print("\n=== 差异集中在哪里 ===")
# 找出只在「我们」出现的匹配，看它们在哪个区域
ours_all = [(m.start(), m.group(0)) for m in re.finditer(PAT, ro)]
ours_cnt = Counter(g for _, g in ours_all)
base_cnt = Counter(m.group(0) for m in re.finditer(PAT, rb))
extra = {k: ours_cnt[k] - base_cnt.get(k, 0) for k in ours_cnt}
extra = {k: v for k, v in extra.items() if v > 0}
print("  多出来的匹配值:")
for k, v in sorted(extra.items(), key=lambda x: -x[1])[:20]:
    print("    %-10s 多 %d" % (k, v))

# 抽几个「多出来的」看上下文
print("\n=== 多出来的样本上下文 ===")
n = 0
for pos, g in ours_all:
    if g in extra and n < 8:
        seg = ro[max(0, pos - 90):pos + 90].replace("\n", " ")
        print("\n  [%s] @%d: ...%s..." % (g, pos, seg))
        n += 1
