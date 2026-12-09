# -*- coding: utf-8 -*-
r"""查 janetdress 的 1451x726 异常图：原版有没有？哪一轮引入的？"""
import re
import struct
import zipfile

OURS = r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-2026.11.28.apk"
BASE = r"E:\TAML\_dol\apk\对照-基础版-无美化.apk"
VANILLA = r"E:\TAML\_dol\out\DoL-Lyra-0.5.12.13-CHS-vanilla.apk"
TARGET = "assets/www/img/clothes/lower/janetdress/"


def png_sz(data):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


for label, apk in (("原版对照", BASE), ("vanilla", VANILLA), ("我们", OURS)):
    print("\n" + "=" * 70)
    print("=== %s ===" % label)
    try:
        z = zipfile.ZipFile(apk)
    except Exception as e:
        print("  打不开:", e)
        continue
    hits = [n for n in z.namelist() if n.startswith(TARGET) and n.endswith(".png")]
    if not hits:
        print("  该目录不存在")
        continue
    print("  文件数: %d" % len(hits))
    for n in sorted(hits):
        d = z.read(n)
        sz = png_sz(d)
        print("    %-32s %s  %d 字节" % (n.replace(TARGET, ""), "%dx%d" % sz if sz else "?", len(d)))

# 查所有归档
print("\n" + "=" * 70)
print("=== 各归档里 janetdress 的 acc-tattered.png 尺寸 ===")
import glob
import os
for p in sorted(glob.glob(r"E:\TAML\_dol\archive\*.apk")):
    try:
        z = zipfile.ZipFile(p)
        n = TARGET + "acc-tattered.png"
        if n in z.namelist():
            sz = png_sz(z.read(n))
            print("  %-64s %s" % (os.path.basename(p)[:62], "%dx%d" % sz if sz else "?"))
        else:
            print("  %-64s （无此文件）" % os.path.basename(p)[:62])
    except Exception as e:
        print("  %-64s ERR %s" % (os.path.basename(p)[:62], e))

# 查模组源里有没有
print("\n" + "=" * 70)
print("=== mods 目录里找 janetdress ===")
for root in (r"E:\TAML\_dol\mods", r"E:\TAML\_dol\mods_fixed", r"E:\TAML\_dol\mods2",
             r"E:\TAML\_dol\mods3", r"E:\TAML\_dol\mods4", r"E:\TAML\_dol\mods5"):
    if not os.path.isdir(root):
        continue
    for dp, dn, fn in os.walk(root):
        if "janetdress" in dp.lower():
            for f in fn:
                if "acc-tattered" in f or "acc-torn" in f:
                    full = os.path.join(dp, f)
                    with open(full, "rb") as fh:
                        sz = png_sz(fh.read(64))
                    print("  %-70s %s" % (full.replace(r"E:\TAML\_dol\\", "")[:68], "%dx%d" % sz if sz else "?"))
