# -*- coding: utf-8 -*-
r"""修 Downgrade Waiting Room 的 Confirm → 确认。

这是「用旧版本运行存档」的警告页，原版就是英文 Confirm。
rarely-seen 但确实是漏翻。
"""
import re

P = r"E:\TAML\_dol\work\index_modded6.html"
raw = open(P, "rb").read().decode("utf-8")

print("index: %d 字符 / CRLF %d" % (len(raw), raw.count("\r\n")))

# 定位 Downgrade Waiting Room
m = re.search(r'<tw-passagedata[^>]*name="Downgrade Waiting Room"[^>]*>(.*?)</tw-passagedata>', raw, re.S)
if not m:
    print("❌ 找不到 passage")
    raise SystemExit(1)

body = m.group(1)
print("\n原内容:")
print(body)

# 替换 Confirm
OLD = "&lt;&lt;link [[Confirm|$passagePrev]]&gt;&gt;&lt;&lt;/link&gt;&gt;"
NEW = "&lt;&lt;link [[确认|$passagePrev]]&gt;&gt;&lt;&lt;/link&gt;&gt;"
if OLD not in body:
    # 试试不转义
    OLD = "<<link [[Confirm|$passagePrev]]>><</link>>"
    NEW = "<<link [[确认|$passagePrev]]>><</link>>"
    if OLD not in body:
        print("\n❌ 找不到锚点")
        print("  试过转义与非转义两种形态")
        raise SystemExit(1)

n = body.count(OLD)
print("\n锚点出现 %d 次" % n)
if n != 1:
    print("❌ 期望 1 次，停止")
    raise SystemExit(1)

body2 = body.replace(OLD, NEW, 1)
raw2 = raw[:m.start(1)] + body2 + raw[m.end(1):]

assert raw2.count("\r\n") == 0, "CRLF 不为 0"
assert len(raw2) == len(raw) - 5, "长度应减 5（Confirm=7 -> 确认=2，差 -5），实际 %d" % (len(raw) - len(raw2))

open(P, "wb").write(raw2.encode("utf-8"))
print("\n✅ 已写入")
print("   %d -> %d 字符（%+d）" % (len(raw), len(raw2), len(raw2) - len(raw)))
print("   CRLF: %d" % raw2.count("\r\n"))

# 复查
m2 = re.search(r'<tw-passagedata[^>]*name="Downgrade Waiting Room"[^>]*>(.*?)</tw-passagedata>', raw2, re.S)
print("\n改后:")
print(m2.group(1))
