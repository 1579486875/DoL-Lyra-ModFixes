# -*- coding: utf-8 -*-
r"""给 AGENTS.md 补「日期必须等于实际发布日」和「欲≠育」两条规则。"""
P = r"E:\TAML\AGENTS.md"
t = open(P, encoding="utf-8-sig").read()

OLD = """- **交付包命名（2026-11-27 用户指定）**：`欲都孤儿-GNH个人整合版-YYYY.MM.DD.apk`，日期按发布当天改。
  同时保留旧名 `DoL-Lyra-0.5.12.13-CHS-modded.apk` 的一份副本（765 处脚本引用旧名，别一次性全改）。"""

NEW = """- **交付包命名（2026-11-27 用户指定）**：`欲都孤儿-GNH个人整合版-YYYY.MM.DD.apk`。
  - **日期必须等于该包的实际发布日期**（取文件的 `LastWriteTime`），**不能沿用上一次的日期**。
    用户 2026-11-28 明确指出过：名字里写 2026.11.26、实际是 11.28 发的。
  - **每次部署后立刻核对**：`(Get-Item $apk).LastWriteTime.ToString('yyyy.MM.dd')` 必须与文件名里的日期一致。
  - **归档同理**：`欲都孤儿-GNH个人整合版-YYYY.MM.DD_第N轮_说明.apk`，日期用该轮的实际发布日。
  - **是「欲」不是「育」**：Degrees of Lewdity 的中文译名取 `lewdity = 淫欲` 的「欲」，谐音「雾都孤儿」。
    （2026-11-28 用户纠正过一次拼写）
  - 同时保留旧名 `DoL-Lyra-0.5.12.13-CHS-modded.apk` 的一份副本（765 处脚本引用旧名，别一次性全改）。"""

if OLD not in t:
    print("❌ 未找到锚点，当前内容：")
    i = t.find("交付包命名")
    print(repr(t[max(0, i - 60):i + 400]))
    raise SystemExit(1)

t2 = t.replace(OLD, NEW, 1)
open(P, "w", encoding="utf-8", newline="\n").write(t2)

print("✅ AGENTS.md 已更新")
print("   长度 %d -> %d 字节" % (len(t), len(t2)))
for k in ("日期必须等于该包的实际发布日期", "是「欲」不是「育」", "LastWriteTime", "2026-11-28 用户纠正过一次拼写"):
    print("   %-32s %s" % (k, "OK" if k in t2 else "MISSING"))
