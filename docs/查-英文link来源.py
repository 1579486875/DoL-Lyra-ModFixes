# -*- coding: utf-8 -*-
r"""查这 13 处英文 link 在原版里是什么（判断是汉化遗漏还是模组新增）。"""
import html as H
import re
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"

TARGETS = {
    "Adult clothing shop widgets": ["Enable automatic clothing rebuy"],
    "Island Sleep": ["Skulk away", "Slink away", "Remain motionless"],
    "Livestock Return 3": ["Beg"],
    "Toilets Watched Masturbation Finish": ["Masturbate in bed"],
    "Watching the Forest Sit": ["Kiss"],
    "Bus Station Livestock": ["Leave"],
    "Downgrade Waiting Room": ["Confirm"],
    "Livestock Barn Corner": ["Next"],
    "Mines Intro": ["Next"],
    "Widgets Kitchen": ["Make"],
    "Widgets Wardrobe": ["Exit"],
}


def get(apk, name):
    z = zipfile.ZipFile(apk)
    raw = z.read("assets/www/index.html").decode("utf-8", "replace")
    m = re.search(r'<tw-passagedata[^>]*name="' + re.escape(name) + r'"[^>]*>(.*?)</tw-passagedata>', raw, re.S)
    return (raw, H.unescape(m.group(1)) if m else None)


for nm, links in TARGETS.items():
    print("\n" + "=" * 76)
    print("【%s】" % nm)
    print("=" * 76)
    ro, body_o = get(OURS, nm)
    rb, body_b = get(BASE, nm)
    print("  我们: %s | 原版: %s" % (
        "%d 字符" % len(body_o) if body_o else "不存在",
        "%d 字符" % len(body_b) if body_b else "不存在"))

    if body_o:
        # 我们包里这个 passage 的所有 link
        all_links = re.findall(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", body_o)
        print("  我们的全部 link: %s" % (all_links[:12] if all_links else "（无）"))
        # 也是空的？
        if not all_links:
            # 可能是 <<link "文本">> 形式
            all_links2 = re.findall(r'<<link\s+"([^"]+)"', body_o)
            print("  我们的 <<link>> 形式: %s" % (all_links2[:12] if all_links2 else "（无）"))

    if body_b:
        all_links_b = re.findall(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", body_b)
        print("  原版的全部 link: %s" % (all_links_b[:12] if all_links_b else "（无）"))
        if not all_links_b:
            all_links_b2 = re.findall(r'<<link\s+"([^"]+)"', body_b)
            print("  原版的 <<link>> 形式: %s" % (all_links_b2[:12] if all_links_b2 else "（无）"))

    # 找目标英文在哪
    if body_o:
        for tgt in links:
            idx = body_o.find(tgt)
            if idx >= 0:
                seg = body_o[max(0, idx - 200):idx + 200].replace("\n", " ")
                print("\n  ★ 「%s」@%d: %s" % (tgt, idx, seg[:340]))
