# -*- coding: utf-8 -*-
r"""完整对比 wash widget 定义（我们 vs 原版），找 hygiene 处理差异。"""
import html as H
import re
import zipfile


def get_widget(apk, name):
    z = zipfile.ZipFile(apk)
    raw = z.read("assets/www/index.html").decode("utf-8", "replace")
    ps = {}
    for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', raw, re.S):
        ps[m.group(1)] = H.unescape(m.group(2))
    # 在 Widgets passage 里找
    for pn, body in ps.items():
        m = re.search(r'<<widget\s+"' + re.escape(name) + r'"\s*>>', body)
        if m:
            start = m.start()
            nxt = body.find('<<widget "', start + 10)
            end = nxt if nxt > 0 else start + 4000
            return pn, body[start:end]
    return None, None


OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"

for w in ("wash", "water"):
    print("\n" + "=" * 72)
    print('=== widget "%s" ===' % w)
    print("=" * 72)
    for label, apk in (("原版", BASE), ("我们", OURS)):
        pn, body = get_widget(apk, w)
        print("\n--- %s（定义在 passage 【%s】）---" % (label, pn))
        if body:
            print(body)
        else:
            print("  ❌ 未找到")

# 也查 Temple Cloister Shower Take 原版是否有额外的 hygiene 处理
print("\n\n" + "=" * 72)
print("=== Temple Cloister Shower Take 附近的 passage 里有没有 hygiene ===")
print("=" * 72)
z = zipfile.ZipFile(BASE)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")
for nm in ("Temple Cloister Showers", "Temple Cloister Shower Take", "Temple Cloister"):
    m = re.search(r'<tw-passagedata[^>]*name="' + re.escape(nm) + r'"[^>]*>(.*?)</tw-passagedata>', raw, re.S)
    if m:
        body = H.unescape(m.group(1))
        print("\n【%s】hygiene 出现 %d 次" % (nm, body.count("hygiene")))
        if "hygiene" in body:
            for mm in re.finditer(r"hygiene", body):
                print("   " + body[max(0, mm.start() - 150):mm.start() + 150].replace("\n", " "))
