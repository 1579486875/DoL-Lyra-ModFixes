# -*- coding: utf-8 -*-
r"""记录「图片尺寸不能按同目录主流判定」的教训。"""
P = r"E:\TAML\AGENTS.md"
t = open(P, encoding="utf-8-sig").read()

ANCHOR = "- **交付前同时检查 `out\\` 里文件是否真的存在**"

NEW = """- **★★★ 图片尺寸不能用「同目录主流」判定 —— 必须用「同文件族」**（2026-11-29 事故，用户实测报错）：
  第 57 轮我把 407 张图按「同目录多数尺寸」判成"偏大"，缩小了。结果用户报
  **「吊带丝袜跑到隔壁脸部立绘上」** —— 因为 `garterstockings/full.png` 本是 **256×256**
  （BESC 为吊带向上延伸留的画布），被我缩成 256×128，渲染时坐标就错位了。
  - **正确判据是「同前缀」而不是「同目录」**：
    `full.png` 与 `full_gray.png` 是一对，必须同尺寸；
    `frayed/tattered/torn` 是破损状态，可以是小图。
  - **`_gray` / `-gray` / `_acc` / `-acc` 这类配套文件是关键证据**：
    它们原版往往没有（BESC 新增），所以我第 57 轮的脚本跳过了它们，
    **它们保留了正确尺寸，正好暴露了我的错**。
  - **尺寸变化分布（那次改坏的量级）**：
    `1024x256 -> 512x128` 234 张 / `512x256 -> 256x128` 132 张 /
    `256x256 -> 256x128` 23 张 / 其他 18 张 —— **多数缩了 4 倍面积**。
  - **修复方式：整个撤销，回到上一个用户确认正常的版本**。
    用归档包逐字节取回原始 PNG（不是 upscale），校验「与上一版 0 差异」。
- **★ 遇到「用户说之前没问题」时，撤销比修复更安全**（同上事故）：
  我一开始只想恢复「同族有更大文件」的 64 张，但剩下 343 张无法排除同类误判。
  **正确做法是全部撤销**——第 56 轮归档是用户确认正常的状态，直接回到那里。
  撤销后包哈希正好等于第 56 轮的 `01306474`，这就是最好的验证。
- **★★ `INJECT_LOCK.py` 依赖 `work\\_downloads\\SmartPhone.Alpha-v0.3.91.1.mod.zip`**：
  该目录被清理后脚本会 `FileNotFoundError`。
  **但 `lock.png` 其实早已注入到源包里**（`assets/www/img/ui/phone/lock.png`，2063 字节，
  sha1 `6d3cff32eb8df265`），所以**这一步可以跳过**——直接 `uber-apk-signer` 签名即可。
  验证方法：查源包有没有 `lock.png`，三个包 sha1 一致就说明已注入。
"""

if ANCHOR not in t:
    print("❌ 未找到锚点")
    raise SystemExit(1)

t2 = t.replace(ANCHOR, NEW + ANCHOR, 1)
open(P, "w", encoding="utf-8", newline="\n").write(t2)

print("✅ AGENTS.md 已更新")
print("   长度 %d -> %d 字节" % (len(t), len(t2)))
for k in ("图片尺寸不能用「同目录主流」判定", "撤销比修复更安全", "INJECT_LOCK.py"):
    print("   %-34s %s" % (k, "OK" if k in t2 else "MISSING"))
