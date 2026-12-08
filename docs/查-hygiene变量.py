# -*- coding: utf-8 -*-
r"""查 $hygiene 的定义、取值范围、减少逻辑。"""
import re
import zipfile

APK = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"


def raw_of(p):
    z = zipfile.ZipFile(p)
    return z.read("assets/www/index.html").decode("utf-8", "replace")


ro = raw_of(APK)
rb = raw_of(BASE)

print("=== 1) hygiene 出现总数 ===")
print("  我们: %d" % len(re.findall(r"hygiene", ro)))
print("  原版: %d" % len(re.findall(r"hygiene", rb)))

print("\n=== 2) 我们包里 hygiene 的赋值/修改（前 20）===")
cnt = 0
for mm in re.finditer(r"hygiene", ro):
    seg = ro[max(0, mm.start() - 120):mm.start() + 180]
    s = seg.replace("\n", " ")
    if re.search(r"(hygiene\s*[-+*/]?=|hygiene\s*[-+]=)", s):
        print("  @%d: %s" % (mm.start(), s[:300]))
        cnt += 1
        if cnt >= 20:
            break
if cnt == 0:
    print("  无直接赋值")

print("\n=== 3) 原版 hygiene 的赋值/修改（前 20）===")
cnt = 0
for mm in re.finditer(r"hygiene", rb):
    seg = rb[max(0, mm.start() - 120):mm.start() + 180]
    s = seg.replace("\n", " ")
    if re.search(r"(hygiene\s*[-+*/]?=|hygiene\s*[-+]=)", s):
        print("  @%d: %s" % (mm.start(), s[:300]))
        cnt += 1
        if cnt >= 20:
            break
if cnt == 0:
    print("  无直接赋值")

print("\n=== 4) hygiene 在 setup/默认值里 ===")
for kw in (r"hygiene\s*:\s*0", r"hygiene\s*:", r"\$hygiene\s*to", r"hygiene\s*=\s*0"):
    hits = list(re.finditer(kw, ro))
    print("  %-24s %d 处" % (kw, len(hits)))
    for mm in hits[:3]:
        print("     @%d: %s" % (mm.start(), ro[max(0, mm.start() - 150):mm.start() + 200].replace("\n", " ")[:300]))

print("\n=== 5) 搜 hygiene 相关的宏/widget ===")
for mm in list(re.finditer(r'<<widget\s+"(\w*hygiene\w*)"\s*>>', ro, re.I))[:5]:
    print("  widget %s @%d" % (mm.group(1), mm.start()))
for mm in list(re.finditer(r"DefineMacro\(\s*[\"'](\w*hygiene\w*)[\"']", ro, re.I))[:5]:
    print("  macro %s @%d" % (mm.group(1), mm.start()))

print("\n=== 6) 搜 hygiene 的减法（hygienecalc 之类）===")
for kw in ("hygienecalc", "hygieneCalc", "hygiene_calc", "washHygiene"):
    hits = list(re.finditer(kw, ro))
    print("  %-18s %d 处" % (kw, len(hits)))
    for mm in hits[:2]:
        print("     @%d: %s" % (mm.start(), ro[max(0, mm.start() - 200):mm.start() + 500].replace("\n", " ")[:650]))
