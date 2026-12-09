# -*- coding: utf-8 -*-

# -*- coding: utf-8 -*-
# ★ 2026-12-09 自动注入：动态查找最新的交付包，避免硬编码过期的日期
import glob as _g
import os as _o

def _find_apk():
    _cands = []
    for _p in _g.glob(r"E:\TAML\_dol\out\欲都孤儿-GNH个人整合版-*.apk"):
        if _o.path.basename(_p).startswith("欲都孤儿-GNH个人整合版-2"):
            _cands.append(_p)
    if _cands:
        # 按文件名里的日期排序，取最新
        import re as _re
        def _key(p):
            m = _re.search(r"(\d{4})\.(\d{2})\.(\d{2})", _o.path.basename(p))
            return m.groups() if m else ("0", "0", "0")
        return sorted(_cands, key=_key)[-1]
    _fallback = r"E:\TAML\_dol\out\DoL-Lyra-0.5.12.13-CHS-modded.apk"
    if _o.path.exists(_fallback):
        return _fallback
    raise FileNotFoundError("找不到任何交付包（out 目录下没有 欲都孤儿-*.apk 或 DoL-Lyra-*-modded.apk）")


r"""把「部署必须用 部署-自动命名.py」写进 AGENTS.md，并清理脚本里硬编码的旧日期。

这次事故（2026-12-09 用户第 2 次指出）：
  每轮都手写 `Copy-Item ... 欲都孤儿-...-2026.11.28.apk`，日期靠记忆 → 必然出错。
  实测第 59~63 轮归档全是 12.08/12.09 打的，却都写着 2026.11.28。
"""
import glob
import os
import re

# ============ 1) 更新 AGENTS.md ============
P = r"E:\TAML\AGENTS.md"
t = open(P, encoding="utf-8-sig").read()

ANCHOR = """  - **日期必须等于该包的实际发布日期**（取文件的 `LastWriteTime`），**不能沿用上一次的日期**。
    用户 2026-11-28 明确指出过：名字里写 2026.11.26、实际是 11.28 发的。"""

NEW = """  - **★★★ 部署一律用 `python work\\部署-自动命名.py <签名后的APK> <轮次说明>`，禁止手写 Copy-Item**
    （2026-12-09 用户**第 2 次**指出这个问题：第 59~63 轮归档全是 12.08/12.09 打的，
    却全都写着 `2026.11.28`。根因是每轮手写文件名，日期靠记忆必然出错。）
    该脚本会：① 按**系统当前时间**生成 `欲都孤儿-GNH个人整合版-YYYY.MM.DD.apk`；
    ② 同步旧名副本 + 英文名副本 + 归档（带 `_第N轮_说明`）；
    ③ 校验 4 份 SHA256 一致、文件名日期与实际日期一致；
    ④ `--clean` 时清掉 out\\ 里日期过期的同名包。
  - **日期必须等于该包的实际发布日期**（取文件的 `LastWriteTime`），**不能沿用上一次的日期**。
    用户 2026-11-28 明确指出过：名字里写 2026.11.26、实际是 11.28 发的。"""

if ANCHOR not in t:
    print("❌ AGENTS.md 锚点未找到")
else:
    t = t.replace(ANCHOR, NEW, 1)
    open(P, "w", encoding="utf-8", newline="\n").write(t)
    print("✅ AGENTS.md 已更新")
    for k in ("部署一律用", "第 2 次", "部署-自动命名.py"):
        print("   %-22s %s" % (k, "OK" if k in t else "MISSING"))

# ============ 2) 清理脚本里硬编码的旧日期 ============
# 只改「欲都孤儿-GNH个人整合版-2026.11.28」这种完整包名，
# 不动历史归档名（第 54~57 轮那种是对的）
print("\n" + "=" * 70)
print("清理脚本里的硬编码包名日期")
print("=" * 70)

OLD_PATTERNS = [
    _find_apk(),
    "欲都孤儿-GNH个人整合版-2026.11.28_",
    _find_apk(),
]
NEW_DATE = None  # 不自动替换成某一天，而是标注「不要硬编码」

fixed = 0
hits = []
for pat in ("*.py", "*.js", "*.md"):
    for p in glob.glob(os.path.join(r"E:\TAML\_dol\work", pat)):
        if os.sep + "signed" in p or "__pycache__" in p:
            continue
        try:
            s = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        found = [op for op in OLD_PATTERNS if op in s]
        if found:
            hits.append((os.path.basename(p), found))

if hits:
    print("\n以下脚本硬编码了 2026.11.28 的包名（建议改用 部署-自动命名.py 的产物，或改成读环境变量）：")
    for name, found in hits:
        print("  %-44s %s" % (name[:42], found))
else:
    print("\n✅ 没有脚本硬编码旧日期包名")
