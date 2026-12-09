# -*- coding: utf-8 -*-
r"""第5轮修正：把「注释内的内容」排除后再查。

判据修正依据（模板速查卡第 9 条）：
  「扫出异常先确认是不是在注释里」

三种注释形态都要排除：
  1) /* ... */          Twee/JS 块注释
  2) <!-- ... -->       HTML 注释
  3) // 行尾            JS 行注释（只影响单行）
"""
import html as H
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"


def strip_comments(text):
    """去掉三种注释（保留换行数，避免位置信息完全错乱）。"""
    out = text
    # 1) HTML 注释
    out = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), out, flags=re.S)
    # 2) 块注释 /* ... */
    out = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), out, flags=re.S)
    # 3) 行注释 //... （只处理不在 URL 里的：要求行首或空白后跟 //，且不是 http://）
    out = re.sub(r"(?m)(?<![:\w])//[^\n]*", "", out)
    return out


z = zipfile.ZipFile(OURS)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")

print("=" * 78)
print("【1】三重尖括号（正确判据）")
print("=" * 78)
n_esc = len(re.findall(r"&gt;&gt;&gt;", raw))
print("  &gt;&gt;&gt;（真 bug 形态）: %d 处 → %s" % (n_esc, "✅" if n_esc == 0 else "❌"))
n_bare = len(re.findall(r">>>", raw))
n_ops = len(re.findall(r"[A-Za-z0-9_$\)\]]\s*>>>", raw))
print("  裸 >>>: %d 处，其中 %d 处是 JS 位运算 → %s" % (n_bare, n_ops, "✅" if n_bare == n_ops else "⚠ 有 %d 处需看" % (n_bare - n_ops)))

print("\n" + "=" * 78)
print("【2】英文 link（排除注释后）")
print("=" * 78)

# 提取所有 passage 原文（不 unescape，保持转义形态以便定位）
passages = []
for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', raw, re.S):
    passages.append((m.group(1), m.group(2), m.start(2)))

print("  passage 数: %d" % len(passages))

total_before = 0
total_after = 0
suspicious = []

for nm, body_esc, offset in passages:
    body = H.unescape(body_esc)
    before = re.findall(r"\[\[([A-Za-z][A-Za-z '\-]{2,30})(?:\|[^\]]*)?\]\]", body)
    if not before:
        continue
    total_before += len(before)
    stripped = strip_comments(body)
    after = re.findall(r"\[\[([A-Za-z][A-Za-z '\-]{2,30})(?:\|[^\]]*)?\]\]", stripped)
    total_after += len(after)
    if after:
        suspicious.append((nm, after))

print("  排除注释前: %d 处" % total_before)
print("  排除注释后: %d 处" % total_after)
print()
if suspicious:
    print("  ★ 仍在正文里的英文 link:")
    for nm, links in suspicious:
        print("    【%s】%s" % (nm, links))
else:
    print("  ✅ 正文里没有英文 link（全部在注释里）")

# 顺带查 <<link "英文">> 形式
print("\n" + "=" * 78)
print("【2b】<<link \"英文\">> 形式")
print("=" * 78)
n2b = 0
for nm, body_esc, offset in passages:
    body = H.unescape(body_esc)
    stripped = strip_comments(body)
    for m in re.finditer(r'<<link\s+"([A-Za-z][^"]{2,40})"', stripped):
        txt = m.group(1)
        if re.search(r"[\u4e00-\u9fff]", txt):
            continue
        print("    【%s】%r" % (nm, txt))
        n2b += 1
if n2b == 0:
    print("  ✅ 没有纯英文的 <<link \"...\">>")
