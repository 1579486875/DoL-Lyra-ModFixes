# -*- coding: utf-8 -*-
r"""按实际修改时间重命名 out/ 与 archive/ 里的包。

规则（AGENTS.md）：
  交付包：`欲都孤儿-GNH个人整合版-YYYY.MM.DD.apk`，日期 = 文件 LastWriteTime
  归档  ：`欲都孤儿-GNH个人整合版-YYYY.MM.DD_第N轮_说明.apk`，日期 = 该轮实际发布日
  旧名副本 `DoL-Lyra-0.5.12.13-CHS-modded.apk` 保持不动（765 处脚本引用）
  vanilla 不动
  英文名副本 `DoL-GNH-Integrated-YYYY.MM.DD.apk` 也要按实际日期

用法：
  python 整理-按实际日期改名.py            # 只显示计划
  python 整理-按实际日期改名.py --write    # 实际改名
"""
import datetime
import glob
import os
import re
import sys

DO_WRITE = "--write" in sys.argv

OUT = r"E:\TAML\_dol\out"
ARCHIVE = r"E:\TAML\_dol\archive"

# 不动的文件
SKIP = {
    "DoL-Lyra-0.5.12.13-CHS-modded.apk",       # 旧名副本（765 处脚本引用）
    "DoL-Lyra-0.5.12.13-CHS-vanilla.apk",      # 原版对照
}

# 匹配带日期的命名
DATE_RE = re.compile(r"(\d{4}\.\d{2}\.\d{2})")


def real_date(path):
    """取文件的 LastWriteTime → yyyy.MM.dd"""
    ts = os.path.getmtime(path)
    return datetime.datetime.fromtimestamp(ts).strftime("%Y.%m.%d")


def plan_for(path):
    """算新文件名，返回 (old, new) 或 None"""
    base = os.path.basename(path)
    if base in SKIP:
        return None
    d = real_date(path)

    # 1) 包含 _第N轮 的归档
    m = re.search(r"^(欲都孤儿-GNH个人整合版)-(\d{4}\.\d{2}\.\d{2})(_.*)$", base)
    if m:
        new = "%s-%s%s" % (m.group(1), d, m.group(3))
        return (path, new) if new != base else None

    # 2) 纯交付包名
    m = re.search(r"^(欲都孤儿-GNH个人整合版)-(\d{4}\.\d{2}\.\d{2})(\.apk)$", base)
    if m:
        new = "%s-%s%s" % (m.group(1), d, m.group(3))
        return (path, new) if new != base else None

    # 3) 英文名副本
    m = re.search(r"^(DoL-GNH-Integrated)-(\d{4}\.\d{2}\.\d{2})(\.apk)$", base)
    if m:
        new = "%s-%s%s" % (m.group(1), d, m.group(3))
        return (path, new) if new != base else None

    # 4) 其它历史命名（DoL-Lyra-..._20261128_第53轮_xxx.apk）—— 只报告，不自动改
    return ("KEEP", base)


print("=" * 80)
print("按实际修改时间改名（%s）" % ("写入模式" if DO_WRITE else "预览模式"))
print("=" * 80)

todo = []
for folder in (OUT, ARCHIVE):
    print("\n--- %s ---" % folder)
    for p in sorted(glob.glob(os.path.join(folder, "*.apk"))):
        base = os.path.basename(p)
        r = plan_for(p)
        if r is None:
            print("  --   %-62s （无需改 / 跳过）" % base[:60])
            continue
        if r[0] == "KEEP":
            print("  ??   %-62s （历史命名，未自动改）" % base[:60])
            continue
        old_path, new_name = r
        print("  改   %s" % base)
        print("    →  %s   [LastWriteTime=%s]" % (new_name, real_date(p)))
        todo.append((old_path, os.path.join(folder, new_name)))

print("\n" + "=" * 80)
print("共 %d 个文件需要改名" % len(todo))
print("=" * 80)

if not todo:
    print("无需操作")
    sys.exit(0)

if not DO_WRITE:
    print("\n预览模式，未实际改名。用 --write 执行。")
    sys.exit(0)

print()
for old_path, new_path in todo:
    if os.path.exists(new_path):
        print("  ⚠ 目标已存在，删除旧的: %s" % os.path.basename(new_path))
        os.remove(new_path)
    os.rename(old_path, new_path)
    print("  ✅ %s" % os.path.basename(new_path))

print("\n完成。")
