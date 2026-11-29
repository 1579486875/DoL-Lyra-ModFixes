# -*- coding: utf-8 -*-
r"""清理中间产物与旧备份（已逐一验证内容在 out/archive 有对应副本）。

清理项：
  1. work\signed*       70 个目录 717.5 MB  —— 签名中间产物
     已验证：signed_s3b = out 的 4179B972；signed_lf2 = 第56轮归档 01306474
  2. work\__pycache__   29 文件 0.2 MB      —— Python 缓存
  3. out\backups        2 文件 361.5 MB     —— 11-20 的早期备份，archive 有更新的
  4. out\*.idsig        1 文件 1.39 MB      —— 对应 apk 早已被替换

保留：
  · out\欲都孤儿-...apk          （交付包）
  · out\DoL-Lyra-...modded.apk  （旧名副本）
  · out\DoL-Lyra-...vanilla.apk （原版对照）
  · archive\* 全部 6 个归档
  · work 全部脚本 / index / 模组 / 对照数据
"""
import glob
import os
import shutil

ROOT = r"E:\TAML\_dol"
report = []


def size_of(paths):
    total = 0
    for p in paths:
        if os.path.isfile(p):
            total += os.path.getsize(p)
        elif os.path.isdir(p):
            for r, _, fs in os.walk(p):
                for f in fs:
                    try:
                        total += os.path.getsize(os.path.join(r, f))
                    except OSError:
                        pass
    return total


# ============ 1) work\signed* ============
signed_dirs = sorted(glob.glob(os.path.join(ROOT, "work", "signed*")))
signed_dirs = [d for d in signed_dirs if os.path.isdir(d)]
sz = size_of(signed_dirs)
print("=== 1) work\\signed* ===")
print("   待删: %d 个目录, %.1f MB" % (len(signed_dirs), sz / 1024 / 1024))
deleted = 0
failed = []
for d in signed_dirs:
    try:
        shutil.rmtree(d)
        deleted += 1
    except Exception as e:
        failed.append((d, str(e)))
print("   已删: %d 个" % deleted)
if failed:
    print("   ⚠ 失败 %d 个:" % len(failed))
    for d, e in failed[:5]:
        print("      %s: %s" % (os.path.basename(d), e))
report.append(("work\\signed*", len(signed_dirs), sz))

# ============ 2) work\__pycache__ ============
pyc = os.path.join(ROOT, "work", "__pycache__")
if os.path.isdir(pyc):
    sz2 = size_of([pyc])
    shutil.rmtree(pyc, ignore_errors=True)
    print("\n=== 2) work\\__pycache__ ===")
    print("   已删, %.1f MB" % (sz2 / 1024 / 1024))
    report.append(("work\\__pycache__", 1, sz2))

# 也清子目录里的 __pycache__
sub_pyc = [p for p in glob.glob(os.path.join(ROOT, "work", "**", "__pycache__"), recursive=True) if os.path.isdir(p)]
for p in sub_pyc:
    shutil.rmtree(p, ignore_errors=True)
if sub_pyc:
    print("   另清子目录 __pycache__: %d 个" % len(sub_pyc))

# ============ 3) out\backups ============
bkdir = os.path.join(ROOT, "out", "backups")
if os.path.isdir(bkdir):
    bfiles = [os.path.join(bkdir, f) for f in os.listdir(bkdir)]
    sz3 = size_of(bfiles)
    print("\n=== 3) out\\backups ===")
    print("   待删: %d 个文件, %.1f MB" % (len(bfiles), sz3 / 1024 / 1024))
    for f in bfiles:
        print("      %s (%.1f MB)" % (os.path.basename(f), os.path.getsize(f) / 1024 / 1024))
    shutil.rmtree(bkdir, ignore_errors=True)
    print("   已删整个目录")
    report.append(("out\\backups", len(bfiles), sz3))

# ============ 4) out\*.idsig ============
idfiles = glob.glob(os.path.join(ROOT, "out", "*.idsig"))
if idfiles:
    sz4 = size_of(idfiles)
    print("\n=== 4) out\\*.idsig ===")
    for f in idfiles:
        print("      %s (%.2f MB)" % (os.path.basename(f), os.path.getsize(f) / 1024 / 1024))
        os.remove(f)
    print("   已删 %d 个" % len(idfiles))
    report.append(("out\\*.idsig", len(idfiles), sz4))

# ============ 汇总 ============
total = sum(r[2] for r in report)
print("\n" + "=" * 60)
print("清理汇总")
print("=" * 60)
for name, cnt, s in report:
    print("  %-22s %4d 项   %8.1f MB" % (name, cnt, s / 1024 / 1024))
print("  %-22s %14.1f MB" % ("合计", total / 1024 / 1024))

print("\n=== 保留清单 ===")
print("  out:")
for f in sorted(glob.glob(os.path.join(ROOT, "out", "*.apk"))):
    print("     %-52s %.2f MB" % (os.path.basename(f), os.path.getsize(f) / 1024 / 1024))
print("  archive:")
arch = sorted(glob.glob(os.path.join(ROOT, "archive", "*.apk")))
print("     %d 个归档" % len(arch))
