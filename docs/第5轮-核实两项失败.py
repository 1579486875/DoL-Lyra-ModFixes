# -*- coding: utf-8 -*-
r"""第5轮修正：核实「三重尖括号」与「英文 link」两项失败是否真问题。

1) 三重尖括号：真正的 bug 是 `&gt;&gt;&gt;`（HTML 转义形态），
   裸 `>>>` 绝大多数是 JS 位运算（CRC32 / pako / UTF-8 编码）。
2) 英文 link：逐个查 16 处的来源 passage，判断该不该翻译。
"""
import html as H
import re
import zipfile
from collections import defaultdict

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"

z = zipfile.ZipFile(OURS)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")
zb = zipfile.ZipFile(BASE)
rb = zb.read("assets/www/index.html").decode("utf-8", "replace")

print("=" * 78)
print("【1】三重尖括号 —— 分开统计")
print("=" * 78)
forms = {
    "&gt;&gt;&gt;（真 bug 形态）": len(re.findall(r"&gt;&gt;&gt;", raw)),
    "裸 >>> 总数": len(re.findall(r">>>", raw)),
    "裸 >>> 在 JS 位运算里（前有字母/数字/右括号）": len(re.findall(r"[A-Za-z0-9_$\]\)]\s*>>>", raw)),
    "裸 >>> 后面跟数字/变量（位运算右操作数）": len(re.findall(r">>>\s*[A-Za-z0-9_$(]", raw)),
}
for k, v in forms.items():
    print("  %-48s %d" % (k, v))

# 真正的 bug：转义形态
n_esc = len(re.findall(r"&gt;&gt;&gt;", raw))
print("\n  结论：真 bug 形态（&gt;&gt;&gt;）= %d 处 → %s" % (n_esc, "✅ 无问题" if n_esc == 0 else "❌ 需修"))

# 剩下不属于位运算的裸 >>> 抽样
print("\n  不属于位运算的裸 >>> 抽样（最多 5 个）:")
cnt = 0
for m in re.finditer(r">>>", raw):
    before = raw[max(0, m.start() - 2):m.start()]
    after = raw[m.end():m.end() + 2]
    if re.search(r"[A-Za-z0-9_$\)\]]", before) or re.search(r"\s*[A-Za-z0-9_$(\[]", after):
        continue
    seg = raw[max(0, m.start() - 100):m.start() + 100].replace("\n", " ")
    print("    @%d: ...%s..." % (m.start(), seg))
    cnt += 1
    if cnt >= 5:
        break
if cnt == 0:
    print("    （无）")

print("\n" + "=" * 78)
print("【2】英文 link 的 16 处 —— 逐个看来源")
print("=" * 78)

# 提取所有 passage 及位置
passages = []
for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>', raw):
    passages.append((m.start(), m.group(1)))

def passage_at(pos):
    lo, hi = 0, len(passages) - 1
    name = "(脚本区)"
    for start, nm in passages:
        if start <= pos:
            name = nm
        else:
            break
    return name

eng_links = []
for m in re.finditer(r"\[\[([A-Za-z][A-Za-z '\-]{2,30})\|", raw):
    eng_links.append((m.start(), m.group(1)))

print("  共 %d 处纯英文 link 标签" % len(eng_links))
by_p = defaultdict(list)
for pos, txt in eng_links:
    by_p[passage_at(pos)].append(txt)

for p in sorted(by_p):
    print("\n  【%s】" % p)
    for t in by_p[p]:
        # 看这个 passage 在原版里对应的英文 link 是否存在（说明是原版自带）
        print("     %r" % t)

# 检查这些 passage 里是否有对应的中文版本（说明只是部分没换）
print("\n" + "=" * 78)
print("【2b】这些 passage 里的中文 link（说明该 passage 是翻译过的）")
print("=" * 78)
for p in sorted(by_p):
    m = re.search(r'<tw-passagedata[^>]*name="' + re.escape(p) + r'"[^>]*>(.*?)</tw-passagedata>', raw, re.S)
    if not m:
        continue
    body = H.unescape(m.group(1))
    cn_links = re.findall(r"\[\[([\u4e00-\u9fff][^\]]{0,20})\|", body)
    print("\n  【%s】中文 link %d 个 / 英文 link %d 个" % (p[:40], len(cn_links), len(by_p[p])))
    if cn_links:
        print("     中文示例: %s" % ", ".join(cn_links[:5]))
