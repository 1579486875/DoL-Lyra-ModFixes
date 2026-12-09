# -*- coding: utf-8 -*-
r"""修 2 处真漏翻：
  1) Widgets Wardrobe 的 [[Exit|Residential Mansion Naked]] → [[离开|...]]
  2) Fishing Moor Wait 的 <<link "Change bait">> → <<link "更换鱼饵">>
"""
import re

P = r"E:\TAML\_dol\work\index_modded6.html"
raw = open(P, "rb").read().decode("utf-8")
print("index: %d 字符 / CRLF %d" % (len(raw), raw.count("\r\n")))

FIXES = [
    # (说明, 旧串, 新串, 期望出现次数)
    ("Widgets Wardrobe: [[Exit|Residential Mansion Naked]]",
     "&lt;&lt;link [[Exit|Residential Mansion Naked]]&gt;&gt;&lt;&lt;/link&gt;&gt;",
     "&lt;&lt;link [[离开|Residential Mansion Naked]]&gt;&gt;&lt;&lt;/link&gt;&gt;",
     1),
    ("Fishing Moor Wait: <<link \"Change bait\">>",
     '&lt;&lt;link "Change bait"&gt;&gt;&lt;&lt;run openBaitOverlay()&gt;&gt;&lt;&lt;/link&gt;&gt;',
     '&lt;&lt;link "更换鱼饵"&gt;&gt;&lt;&lt;run openBaitOverlay()&gt;&gt;&lt;&lt;/link&gt;&gt;',
     1),
]

cur = raw
for desc, old, new, expect in FIXES:
    n = cur.count(old)
    print("\n--- %s ---" % desc)
    print("  出现 %d 次（期望 %d）" % (n, expect))
    if n != expect:
        print("  ❌ 次数不符，跳过这一处")
        continue
    cur = cur.replace(old, new, expect)
    print("  ✅ 已替换")

assert cur.count("\r\n") == 0, "CRLF 不为 0"
delta = len(raw) - len(cur)
print("\n总变化: %d -> %d 字符（%+d）" % (len(raw), len(cur), len(cur) - len(raw)))
print("CRLF: %d" % cur.count("\r\n"))

open(P, "wb").write(cur.encode("utf-8"))
print("\n✅ 已写入")

# 复查
raw2 = open(P, "rb").read().decode("utf-8")
for desc, old, new, expect in FIXES:
    print("  %s：旧串 %d 次 / 新串 %d 次" % (desc[:30], raw2.count(old), raw2.count(new)))
