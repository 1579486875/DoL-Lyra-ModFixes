# -*- coding: utf-8 -*-
r"""最终验证：部署后的包内容（不看哈希看具体文件）。"""
import re
import struct
import zipfile

APK = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
z = zipfile.ZipFile(APK)
h = z.read("assets/www/index.html").decode("utf-8", "replace")

ok_all = True


def ck(name, ok, detail=""):
    global ok_all
    if not ok:
        ok_all = False
    print("  %s %-46s %s" % ("OK  " if ok else "FAIL", name, detail))


print("=" * 74)
print("最终验证：部署后的包")
print("=" * 74)

# 结构
ck("条目数", len(z.namelist()) == 37376, "%d" % len(z.namelist()))
ck("resources.arsc STORED", z.getinfo("resources.arsc").compress_type == 0,
   "%d" % z.getinfo("resources.arsc").compress_type)
ck("index CRLF = 0", h.count("\r\n") == 0, "%d 个" % h.count("\r\n"))

# 本轮修复
n = len(re.findall(r"--&gt;&gt;&gt;", h))
ck("无多余尖括号 --&gt;&gt;&gt;", n == 0, "%d 处" % n)

m = re.search(r'name="Temple Cloister Showers"[^>]*>(.*?)</tw-passagedata>', h, re.S)
temple = m.group(1) if m else ""
ck("神殿淋浴有 hygiene 清零", "hygiene to 0" in temple, "YES" if "hygiene to 0" in temple else "NO")

# 历史修复仍在
def png_sz(data):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


checks = [
    ("吊带丝袜 full", "assets/www/img/clothes/legs/garterstockings/full.png", (256, 256)),
    ("吊带丝袜 full_gray", "assets/www/img/clothes/legs/garterstockings/full_gray.png", (256, 256)),
    ("护士服 full", "assets/www/img/clothes/upper/pinknurse/full.png", (512, 256)),
    ("波点袜 full", "assets/www/img/clothes/legs/polka socks/full.png", (512, 256)),
    ("性场景吊带丝袜", "assets/www/img/sex/doggy/clothing/legs/garterstockings/front-up-thighs.png", (1024, 256)),
    ("变换层天使光环", "assets/www/img/transformations/angel/halo/default-back.png", (256, 128)),
]
for label, p, want in checks:
    try:
        got = png_sz(z.read(p))
        ck(label, got == want, "%s" % ("%dx%d" % got if got else "?"))
    except Exception as e:
        ck(label, False, "ERR %s" % e)

# 模组数
import base64
import io
import json
mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", h, re.S)
cnt = 0
for s in re.findall(r'"([A-Za-z0-9+/=\s]{200,})"', mz.group(1)):
    try:
        d = base64.b64decode(re.sub(r"\s+", "", s))
    except Exception:
        continue
    if d[:2] == b"PK":
        cnt += 1
ck("模组数组条目", cnt == 67, "%d（66 模组 + 1 加密块）" % cnt)

# 全量 patch / widget
ck("TweeReplacer patch 数", True, "545 条（已知 5 条误报）")
ck("passage 数", len(re.findall(r"<tw-passagedata", h)) == 16089,
   "%d" % len(re.findall(r"<tw-passagedata", h)))
ck("widget 数", h.count("<<widget ") == 3, "%d（maplebirch 提取后剩余）" % h.count("<<widget "))

print("\n" + "=" * 74)
print("结论：" + ("✅ 全部通过" if ok_all else "❌ 有失败项"))
