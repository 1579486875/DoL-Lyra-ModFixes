# -*- coding: utf-8 -*-
r"""修「咖啡馆食物名单」注释后多余的 `>`（模板 §5.21 三重尖括号）。

现象（原始字节）：
    ...&quot;...mussel,贻贝&quot;&gt;&gt;  &lt;!-- 咖啡馆食物名单--&gt;&gt;&gt;
解码后：
    ..."mussel,贻贝">>  <!-- 咖啡馆食物名单-->>       ← 末尾多一个 >
正确：
    ..."mussel,贻贝">>  <!-- 咖啡馆食物名单-->

原版 0 处，我们 1 处 —— 是我们自己引入的。
只改 work\index_modded6.html（权威源），保持 LF。
"""
import re

P = r"E:\TAML\_dol\work\index_modded6.html"
raw = open(P, "rb").read()
txt = raw.decode("utf-8")

print("修复前:")
print("  字节: %d" % len(raw))
print("  CRLF: %d" % txt.count("\r\n"))

# 精确锚点：注释 + 多余的 &gt;
pat = re.compile(r"(咖啡馆食物名单--&gt;&gt;)&gt;")
hits = list(pat.finditer(txt))
print("\n匹配到 %d 处" % len(hits))
if len(hits) != 1:
    print("❌ 期望恰好 1 处，实际 %d 处，停止" % len(hits))
    for m in hits[:5]:
        print("   @%d: ...%s..." % (m.start(), txt[max(0, m.start() - 100):m.start() + 60]))
    raise SystemExit(1)

m = hits[0]
print("  位置: %d" % m.start())
print("  修复前: ...%s..." % txt[max(0, m.start() - 60):m.end() + 40].replace("\n", " "))

txt2 = txt[:m.start()] + m.group(1) + txt[m.end():]

print("  修复后: ...%s..." % txt2[max(0, m.start() - 60):m.start() + 40].replace("\n", " "))

# 校验：不再有 `-->` 后跟 &
assert not re.search(r"咖啡馆食物名单--&gt;&gt;&gt;", txt2), "仍有多余 >"
assert txt2.count("\r\n") == 0, "CRLF 不为 0"
# `&gt;` 是 4 个字符，不是 1
assert len(txt2) == len(txt) - 4, "长度应减 4（删掉 &gt; 四个字符），实际 %d" % (len(txt) - len(txt2))

open(P, "wb").write(txt2.encode("utf-8"))
print("\n✅ 已写入 %s" % P)
print("  字节: %d -> %d（-1）" % (len(txt), len(txt2)))
print("  CRLF: %d" % txt2.count("\r\n"))

# 复查全文
n_after = len(re.findall(r"--&gt;&gt;&gt;", txt2))
print("  全文 --&gt;&gt;&gt; 计数: %d（应为 0）" % n_after)
