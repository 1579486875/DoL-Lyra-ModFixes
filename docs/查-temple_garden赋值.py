# -*- coding: utf-8 -*-
r"""查 $temple_garden / $temple_quarters 的所有赋值，找「打扫加多少」。"""
import html as H
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"

for label, apk in (("我们", OURS), ("原版", BASE)):
    z = zipfile.ZipFile(apk)
    raw = z.read("assets/www/index.html").decode("utf-8", "replace")
    print("\n" + "=" * 78)
    print("=== %s ===" % label)
    print("=" * 78)

    for var in ("temple_garden", "temple_quarters", "temple_gardenLevel", "temple_quartersLevel"):
        print("\n--- $%s ---" % var)
        cnt = 0
        for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', raw, re.S):
            body = H.unescape(m.group(2))
            for mm in re.finditer(r"<<set\s+\$" + re.escape(var) + r"[^>]*>>", body):
                print("  【%s】%s" % (m.group(1), mm.group(0)))
                cnt += 1
                if cnt >= 25:
                    break
            if cnt >= 25:
                break
        if cnt == 0:
            print("  （无 <<set>> 形式）")
            # 找 JS 里的
            for mm in list(re.finditer(r"temple_garden|temple_quarters", raw))[:3]:
                seg = raw[max(0, mm.start() - 150):mm.start() + 250].replace("\n", " ")
                print("    JS @%d: %s" % (mm.start(), seg[:350]))

    # 也查 skill_difficulty（可能加）
    print("\n--- skill_difficulty 定义 ---")
    for m in re.finditer(r'<tw-passagedata[^>]*name="([^"]*)"[^>]*>(.*?)</tw-passagedata>', raw, re.S):
        body = H.unescape(m.group(2))
        mw = re.search(r'<<widget\s+"skill_difficulty"\s*>>', body)
        if mw:
            start = mw.start()
            nxt = body.find('<<widget "', start + 10)
            end = nxt if nxt > 0 else start + 2500
            print("  定义在 %s" % m.group(1))
            print(body[start:end])
            break
    else:
        # JS 里
        for mm in list(re.finditer(r"skill_difficulty", raw))[:2]:
            seg = raw[max(0, mm.start() - 100):mm.start() + 400].replace("\n", " ")
            print("  JS @%d: %s" % (mm.start(), seg[:500]))
