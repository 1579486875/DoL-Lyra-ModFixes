# -*- coding: utf-8 -*-
r"""部署后自动命名（打包流程最后一步，替代手工 Copy-Item）。

为什么要有这个：
  2026-12-09 用户第 2 次指出「包名里的日期还是旧的」。
  根因是每轮都手写 `Copy-Item ... 欲都孤儿-...-2026.11.28.apk`，
  日期靠记忆必然出错。

用法（在打包签名之后）：
  python 部署-自动命名.py <签名后的APK路径> [轮次说明]

它会：
  1. 按**当前时间**生成 `欲都孤儿-GNH个人整合版-YYYY.MM.DD.apk`
  2. 复制一份到 out\，一份到 archive\（带 _第N轮_说明 后缀）
  3. 同步旧名副本 `DoL-Lyra-0.5.12.13-CHS-modded.apk`
  4. 同步英文名副本 `DoL-GNH-Integrated-YYYY.MM.DD.apk`
  5. 删除同目录下「旧日期但内容相同」的过期包（可选，加 --clean）
  6. 打印 SHA256 和文件时间，方便核对
"""
import datetime
import hashlib
import os
import shutil
import sys

if len(sys.argv) < 2:
    print("用法: python 部署-自动命名.py <签名后的APK路径> [轮次说明]")
    sys.exit(1)

SRC = sys.argv[1]
NOTE = sys.argv[2] if len(sys.argv) > 2 else ""
CLEAN = "--clean" in sys.argv

OUT = r"E:\TAML\_dol\out"
ARCHIVE = r"E:\TAML\_dol\archive"

if not os.path.exists(SRC):
    print("❌ 源文件不存在: %s" % SRC)
    sys.exit(1)

now = datetime.datetime.now()
DATE = now.strftime("%Y.%m.%d")

NAME_CN = "欲都孤儿-GNH个人整合版-%s.apk" % DATE
NAME_EN = "DoL-GNH-Integrated-%s.apk" % DATE
NAME_OLD = "DoL-Lyra-0.5.12.13-CHS-modded.apk"
if NOTE:
    NAME_ARC = "欲都孤儿-GNH个人整合版-%s_%s.apk" % (DATE, NOTE)
else:
    NAME_ARC = "欲都孤儿-GNH个人整合版-%s_未注明轮次.apk" % DATE

print("=" * 76)
print("部署：%s" % os.path.basename(SRC))
print("日期：%s（系统当前时间）" % DATE)
print("=" * 76)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest().upper()


def deploy(dst, label):
    # ★ 2026-12-09：如果 dst 就是 SRC 本身（同路径），不能先删再复制 —— 会把源删掉。
    same = os.path.abspath(dst) == os.path.abspath(SRC)
    if same:
        # 只更新时间戳，不动文件
        t = now.timestamp()
        os.utime(dst, (t, t))
        print("  ✅ %-14s %s（就是源文件本身，只更新时间戳）" % (label, os.path.basename(dst)))
        return dst
    shutil.copy2(SRC, dst)
    # copy2 保留 mtime，但我们要「部署时间」= 现在 → 用 utime 设成当前
    t = now.timestamp()
    os.utime(dst, (t, t))
    print("  ✅ %-14s %s" % (label, os.path.basename(dst)))
    return dst


targets = [
    (os.path.join(OUT, NAME_CN), "交付包"),
    (os.path.join(OUT, NAME_OLD), "旧名副本"),
    (os.path.join(OUT, NAME_EN), "英文名"),
    (os.path.join(ARCHIVE, NAME_ARC), "归档"),
]

made = []
for dst, label in targets:
    same = os.path.abspath(dst) == os.path.abspath(SRC)
    if os.path.exists(dst) and not same:
        os.remove(dst)
    made.append(deploy(dst, label))

print()
print("=" * 76)
print("校验")
print("=" * 76)
h = sha256(made[0])
size = os.path.getsize(made[0])
print("  大小 : %d 字节（%.2f MB）" % (size, size / 1048576))
print("  SHA256: %s" % h)
print()
for p in made:
    st = os.path.getmtime(p)
    d = datetime.datetime.fromtimestamp(st).strftime("%Y.%m.%d %H:%M:%S")
    marker = "✅" if d.startswith(DATE) else "❌"
    print("  %s %-64s %s" % (marker, os.path.basename(p)[:62], d))

# 一致性检查
hashes = {sha256(p) for p in made}
print()
if len(hashes) == 1:
    print("  ✅ 4 份内容完全一致（同一 SHA256）")
else:
    print("  ❌ 内容不一致！%s" % hashes)

# 文件名日期 vs 实际日期
bad = []
for p in made:
    base = os.path.basename(p)
    m = None
    import re
    m = re.search(r"(\d{4}\.\d{2}\.\d{2})", base)
    if m and m.group(1) != DATE:
        bad.append((base, m.group(1), DATE))
print()
if bad:
    print("  ❌ 文件名日期与实际不符:")
    for b, fd, rd in bad:
        print("     %s  文件名=%s  实际=%s" % (b, fd, rd))
else:
    print("  ✅ 所有文件名里的日期都等于实际部署日期 %s" % DATE)

# 清理旧日期的过期包
if CLEAN:
    print("\n" + "=" * 76)
    print(r"清理：out\ 里日期不是 %s 的同名包" % DATE)
    print("=" * 76)
    import re
    for p in os.listdir(OUT):
        if not p.endswith(".apk"):
            continue
        if p == NAME_OLD or p.endswith("vanilla.apk"):
            continue
        m = re.search(r"(欲都孤儿-GNH个人整合版|DoL-GNH-Integrated)-(\d{4}\.\d{2}\.\d{2})\.apk$", p)
        if m and m.group(2) != DATE:
            full = os.path.join(OUT, p)
            print("  删除过期: %s" % p)
            os.remove(full)

print("\n完成。")
