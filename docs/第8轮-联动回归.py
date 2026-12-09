# -*- coding: utf-8 -*-
r"""第8轮 B：跑 cdp_suite 并解析联动回归结果。

用法：python 第8轮-联动回归.py
"""
import json
import os
import subprocess
import sys

W = r"E:\TAML\_dol\work"
INDEX = os.path.join(W, "index_modded6.html")
PLAN = os.path.join(W, "测试-最终验证-计划.json")
OUT = os.path.join(W, "测试-最终验证-结果.json")

if not os.path.exists(PLAN):
    print("❌ 缺 %s" % PLAN)
    sys.exit(1)

print("跑 cdp_suite...")
so = os.path.join(W, "_t8_stdout.txt")
se = os.path.join(W, "_t8_stderr.txt")
with open(so, "w", encoding="utf-8", errors="replace") as fo, \
     open(se, "w", encoding="utf-8", errors="replace") as fe:
    r = subprocess.run(
        ["node", os.path.join(W, "cdp_suite.js"), INDEX, PLAN, OUT, "1200"],
        cwd=W, stdout=fo, stderr=fe)

print("exit code:", r.returncode)
if os.path.exists(so):
    tail = open(so, encoding="utf-8", errors="replace").read()[-1500:]
    print(tail)

if r.returncode != 0 or not os.path.exists(OUT):
    print("\n❌ cdp_suite 失败")
    if os.path.exists(se):
        print(open(se, encoding="utf-8", errors="replace").read()[-800:])
    sys.exit(1)

d = json.load(open(OUT, encoding="utf-8"))
steps = d.get("steps", [])
# ★ 2026-12-09：不能取 evals[0] —— plan 里第一个 eval 是「模组加载状态」，
#   要按 name 找「最终验证」那一步。
target = None
for s in steps:
    if s.get("type") == "eval" and s.get("name") == "最终验证":
        target = s
        break
if target is None:
    # 退而求其次：取最后一个带 t 字段的 eval
    for s in reversed([x for x in steps if x.get("type") == "eval"]):
        v0 = s.get("value") or {}
        if isinstance(v0, dict) and v0.get("t"):
            target = s
            break
if target is None:
    print("❌ 找不到「最终验证」步骤，已有 eval:")
    for s in steps:
        if s.get("type") == "eval":
            print("   name=%r  value keys=%s" % (s.get("name"), list((s.get("value") or {}).keys())[:6]))
    sys.exit(1)

v = target.get("value") or {}
print("\n" + "=" * 60)
print("页面就绪:", v.get("pageOk"), "| 联动已加载:", v.get("联动Loaded"))
print("=" * 60)

t = v.get("t") or {}
if not t:
    print("⚠ 没有测试数据")
    sys.exit(1)

print("%-16s %8s %6s %8s" % ("场景", "stress", "fame", "trauma"))
print("-" * 44)
for k in sorted(t.keys()):
    x = t[k] or {}
    print("%-16s %+8d %+6d %+8d" % (k, x.get("stress", 0), x.get("fame", 0), x.get("trauma", 0)))

print("\n共 %d 项" % len(t))

# 判定：期望值（与历史基线一致）
EXPECT = {
    "在家放松": (-80, 0, 0),
    "公共不在意": (700, 2, 0),
    "公共羞耻": (1800, 5, 120),
    "私密": (150, 0, 0),
    "走光": (60, 1, 0),
    "半透": (20, 0, 0),
    "暴露拍照": (100, 5, 0),
    "在家裸体": (150, 0, 0),
    "战斗口渴": (200, 0, 0),
    "战斗尿急": (300, 0, 0),
    "怀孕尿急": (30, 0, 0),
}

bad = []
for k, (es, ef, et) in EXPECT.items():
    if k not in t:
        bad.append((k, "缺失", None))
        continue
    x = t[k]
    got = (x.get("stress", 0), x.get("fame", 0), x.get("trauma", 0))
    if got != (es, ef, et):
        bad.append((k, got, (es, ef, et)))

print("\n" + "=" * 60)
if bad:
    print("⚠ 与基线不一致 %d 项：" % len(bad))
    for k, got, exp in bad:
        print("   %-14s 实际 %s / 期望 %s" % (k, got, exp))
else:
    print("✅ 11 项全部与基线一致")
