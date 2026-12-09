# -*- coding: utf-8 -*-
r"""抽样查 >>> 的上下文，判断是误报还是真问题。"""
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
z = zipfile.ZipFile(OURS)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")

print("=== 1) 统计各种 >>> 形态 ===")
forms = {
    "&gt;&gt;&gt;": len(re.findall(r"&gt;&gt;&gt;", raw)),
    "裸 >>>": len(re.findall(r"(?<![&>\w])>>>(?!>)", raw)),
    ">>> 后面跟 0（JS 无符号右移）": len(re.findall(r">>>\s*0", raw)),
    ">>> 前面是 ) 或数字（JS 运算符）": len(re.findall(r"[)\d\w]\s*>>>\s*[\d\w]", raw)),
}
for k, v in forms.items():
    print("  %-36s %d" % (k, v))

print("\n=== 2) 抽样 10 处裸 >>> 的上下文 ===")
n = 0
for m in re.finditer(r">>>", raw):
    # 排除 &gt;&gt;&gt;
    if m.start() >= 4 and raw[m.start() - 4:m.start()] == "&gt;":
        continue
    seg = raw[max(0, m.start() - 120):m.start() + 120].replace("\n", " ")
    print("\n  @%d: ...%s..." % (m.start(), seg))
    n += 1
    if n >= 10:
        break

print("\n=== 3) 抽样 5 处 &gt;&gt;&gt; ===")
for m in list(re.finditer(r"&gt;&gt;&gt;", raw))[:5]:
    seg = raw[max(0, m.start() - 150):m.start() + 150].replace("\n", " ")
    print("\n  @%d: ...%s..." % (m.start(), seg))

print("\n=== 4) 模板说的「三重尖括号」是什么形态 ===")
print("  模板 §5.21：正文里莫名多一个 >，来源是三重尖括号 >>>")
print("  正确形态应该是 <<if>> ... <</if>>，即 &lt;&lt;if&gt;&gt; ... &lt;&lt;/if&gt;&gt;")
print("  如果出现 &gt;&gt;&gt; 说明某个宏闭合多了 >")
