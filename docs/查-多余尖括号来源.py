# -*- coding: utf-8 -*-
r"""查「咖啡馆食物名单」注释后面那个多余 > 的来源。"""
import html as H
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"

for label, apk in (("原版", BASE), ("我们", OURS)):
    z = zipfile.ZipFile(apk)
    raw = z.read("assets/www/index.html").decode("utf-8", "replace")
    print("\n" + "=" * 70)
    print("=== %s ===" % label)
    # 找 CAFE_FOOD_CN 附近的注释
    for m in re.finditer(r"CAFE_FOOD_CN", raw):
        seg = raw[m.start():m.start() + 3000]
        # 找注释
        cm = re.search(r"(<!--[^>]*?-->)(>*)", seg)
        if cm:
            print("  注释: %r" % cm.group(1))
            print("  注释后的 > 数量: %d" % len(cm.group(2)))
            print("  上下文: ...%s..." % seg[max(0, cm.start() - 80):cm.end() + 80].replace("\n", " "))
            break

# 统计全文的「注释后多余 >」
print("\n" + "=" * 70)
print("=== 全库统计：注释 `-->` 后面紧跟 `>` 的地方 ===")
z = zipfile.ZipFile(OURS)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")
# 转义形态：--&gt;&gt; 后面再 &gt;  或  --> 后面跟 >
pat = re.compile(r"(--&gt;&gt;|-->)\s*(&gt;|>)")
hits = list(pat.finditer(raw))
print("  共 %d 处" % len(hits))
for m in hits[:15]:
    seg = raw[max(0, m.start() - 120):m.end() + 60].replace("\n", " ")
    print("\n    @%d: ...%s..." % (m.start(), seg))

# 对照原版
z2 = zipfile.ZipFile(BASE)
raw2 = z2.read("assets/www/index.html").decode("utf-8", "replace")
hits2 = list(pat.finditer(raw2))
print("\n  原版同位置: %d 处" % len(hits2))
for m in hits2[:10]:
    seg = raw2[max(0, m.start() - 120):m.end() + 60].replace("\n", " ")
    print("\n    @%d: ...%s..." % (m.start(), seg))
