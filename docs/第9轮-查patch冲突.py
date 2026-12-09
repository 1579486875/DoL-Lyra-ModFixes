# -*- coding: utf-8 -*-
r"""第9轮补充：检查「同 passage 多模组 patch」是否真的冲突。

真正的冲突是：两个模组对**同一段文字**做 replace（后者找不到锚点 = 白改）。
判据：模组 A 的 replace 结果里包含了模组 B 的 findString，且 A 在 B 之前加载
      → B 的 findString 被 A 改掉了 → B 可能失配。
简化判据：A 的 replace 文本 与 B 的 findString 有 >= 20 字符的重叠。
"""
import base64
import io
import json
import re
import zipfile
from collections import defaultdict

APK = r"E:\TAML\_dol\work\signed_r63\build_fixed_unsigned-aligned-signed.apk"
z = zipfile.ZipFile(APK)
raw = z.read("assets/www/index.html").decode("utf-8", "replace")
mz = re.search(r"window\.modDataValueZipList\s*=\s*\[(.*?)\];", raw, re.S)

mods = []
for s in re.findall(r'"([A-Za-z0-9+/=\s]{200,})"', mz.group(1)):
    try:
        d = base64.b64decode(re.sub(r"\s+", "", s))
    except Exception:
        continue
    if d[:2] != b"PK":
        continue
    try:
        zz = zipfile.ZipFile(io.BytesIO(d))
        bj = json.loads(zz.read("boot.json").decode("utf-8-sig"))
    except Exception:
        continue
    mods.append((bj.get("name") or "?", bj))

# 收集所有 patch，按 passage 分组，保留加载顺序
patches = defaultdict(list)   # passage -> [(mod_idx, mod_name, findString, replace)]
for idx, (nm, bj) in enumerate(mods):
    for p in (bj.get("addonPlugin") or []):
        if not isinstance(p, dict) or "TweeReplacer" not in (p.get("modName") or ""):
            continue
        params = p.get("params")
        items = params if isinstance(params, list) else (
            [x for v in params.values() if isinstance(v, list) for x in v] if isinstance(params, dict) else [])
        for par in items:
            if not isinstance(par, dict):
                continue
            pn = par.get("passage") or par.get("passageName") or ""
            fs = par.get("findString") or par.get("find") or ""
            rp = par.get("replace") or par.get("replaceString") or ""
            if pn:
                patches[pn].append((idx, nm, fs, rp))

print("=" * 80)
print("检查同 passage 多模组 patch 的真实冲突")
print("=" * 80)
print("判据：前序模组的 replace 文本里，包含了后序模组的 findString（>=20 字符重叠）")
print("      → 后序模组的锚点被改掉，可能失配\n")

conflicts = []
for pn, lst in patches.items():
    names = set(x[1] for x in lst)
    if len(names) < 2:
        continue
    # 按加载顺序
    lst2 = sorted(lst, key=lambda x: x[0])
    for i, (idx_a, nm_a, fs_a, rp_a) in enumerate(lst2):
        if not rp_a:
            continue
        for idx_b, nm_b, fs_b, rp_b in lst2[i + 1:]:
            if nm_a == nm_b or not fs_b:
                continue
            # 找 fs_b 在 rp_a 里的最长公共子串（简化：看 fs_b 的前 30 字符是否在 rp_a 里）
            probe = fs_b[:30] if len(fs_b) >= 20 else fs_b
            if len(probe) >= 20 and probe in rp_a:
                conflicts.append((pn, nm_a, nm_b, probe[:50]))
                break

if conflicts:
    print("⚠ 发现 %d 处潜在冲突：" % len(conflicts))
    for pn, a, b, probe in conflicts:
        print("\n  【%s】" % pn)
        print("    %s 的 replace 含 %s 的 findString: %r" % (a, b, probe))
else:
    print("✅ 没发现「前序 replace 吃掉后序 findString」的冲突")

# 另一类冲突：同一 passage 同一 findString 被两个模组各改一次
print("\n" + "=" * 80)
print("另一类：同一 passage 同一 findString 被两个模组都改")
print("=" * 80)
dup = []
for pn, lst in patches.items():
    if len(set(x[1] for x in lst)) < 2:
        continue
    seen = defaultdict(list)
    for idx, nm, fs, rp in lst:
        if fs:
            seen[fs].append(nm)
    for fs, names in seen.items():
        if len(set(names)) > 1:
            dup.append((pn, fs[:60], sorted(set(names))))

if dup:
    print("⚠ %d 处同一锚点被多模组改：" % len(dup))
    for pn, fs, names in dup[:10]:
        print("    【%s】%r ← %s" % (pn, fs, names))
else:
    print("✅ 没有同一锚点被多模组改的情况")

# 第三类：同 passage 里一个模组删掉了另一个模组要找的 widget
print("\n" + "=" * 80)
print("第三类：patch 数最多的 5 个 passage（看是不是过度 patch）")
print("=" * 80)
top = sorted(patches.items(), key=lambda x: -len(x[1]))[:5]
for pn, lst in top:
    names = sorted(set(x[1] for x in lst))
    print("  %-38s %d 条 patch / %d 个模组" % (pn[:36], len(lst), len(names)))
    print("      %s" % ", ".join(names)[:120])
