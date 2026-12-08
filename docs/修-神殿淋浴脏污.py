# -*- coding: utf-8 -*-
r"""修「神殿淋浴不减脏污度」：给 Temple Cloister Showers 的沐浴链接补 <<set $hygiene to 0>>。

根因（对照 Bathroom 写法确认）：
  孤儿院浴室：<<link [[洗澡 (0:30)|Bath]]>><<strip>><<pass 30>><<stress -6>><<set $hygiene to 0>><</link>>
  神殿淋浴  ：<<link [[沐浴 (0:20)|Temple Cloister Shower Take]]>><<strip>><<pass 20>><</link>>
  神殿 passage 里只有 <<wash>>（只清体液/涂鸦/妆容），所以脏污度不减。

改法：只改 work\index_modded6.html（权威源），加 <<set $hygiene to 0>>。
不动其他 290 个洗澡场景（大部分是「河里游泳」之类，不该清零）。
"""
import io
import re

P = r"E:\TAML\_dol\work\index_modded6.html"
h = open(P, encoding="utf-8", errors="replace").read()

# 目标：Temple Cloister Showers 里指向 Temple Cloister Shower Take 的链接
# 原文（HTML 转义形式）里是 &lt;&lt;link [[沐浴 (0:20)|Temple Cloister Shower Take]]&gt;&gt;&lt;&lt;strip&gt;&gt;&lt;&lt;pass 20&gt;&gt;&lt;&lt;/link&gt;&gt;
# 为了稳，用「pass 20 紧跟 /link」这个特征定位，且确认在 Temple Cloister Showers passage 内

# 先提取 Temple Cloister Showers passage
m = re.search(r'<tw-passagedata[^>]*name="Temple Cloister Showers"[^>]*>(.*?)</tw-passagedata>', h, re.S)
if not m:
    print("❌ 找不到 Temple Cloister Showers passage")
    raise SystemExit(1)

body = m.group(1)
print("=== Temple Cloister Showers 原文（%d 字符）===" % len(body))
print(body[:1500])

# 找沐浴链接
pat = re.compile(
    r'(&lt;&lt;link \[\[沐浴 \(0:20\)\|Temple Cloister Shower Take\]\]&gt;&gt;'
    r'&lt;&lt;strip&gt;&gt;'
    r'&lt;&lt;pass 20&gt;&gt;)'
    r'(&lt;&lt;/link&gt;&gt;)'
)
mm = pat.search(body)
if not mm:
    print("\n❌ 未匹配到沐浴链接，列出 body 里所有 link：")
    for x in re.finditer(r'&lt;&lt;link[^&]*&gt;&gt;', body):
        print("   ", x.group(0)[:120])
    raise SystemExit(1)

print("\n✅ 匹配到:")
print("   " + mm.group(1) + mm.group(2))

NEW = mm.group(1) + '&lt;&lt;set $hygiene to 0&gt;&gt;' + mm.group(2)
body2 = body[:mm.start()] + NEW + body[mm.end():]

print("\n=== 改后 ===")
print("   " + NEW)

# 写回
h2 = h[:m.start(1)] + body2 + h[m.end(1):]
assert h2 != h, "未发生变化"

# 用二进制写，保持 LF
open(P, "wb").write(h2.encode("utf-8"))

print("\n✅ 已写入 %s" % P)
print("   index: %d -> %d 字符" % (len(h), len(h2)))
print("   CRLF: %d（应为 0）" % h2.count("\r\n"))

# 校验
m2 = re.search(r'<tw-passagedata[^>]*name="Temple Cloister Showers"[^>]*>(.*?)</tw-passagedata>', h2, re.S)
b2 = m2.group(1)
print("\n=== 校验改后的沐浴链接 ===")
for x in re.finditer(r'&lt;&lt;link \[\[沐浴[^\n]{0,200}?&lt;&lt;/link&gt;&gt;', b2):
    print("   " + x.group(0))
print("\n   含 hygiene to 0: %s" % ("✅" if "hygiene to 0" in b2 else "❌"))
