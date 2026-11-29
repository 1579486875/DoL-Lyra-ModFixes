# 欲都孤儿 · GNH 个人整合版

**Degrees of Lewdity 0.5.12.13 简体中文 · 模组整合 + 逐项修复**

- 版本：`0.5.12.13`（对应 DoL 原版 0.5.12.13）
- 发布日：2026-11-28
- 体积：206.64 MB
- SHA256：`4179B972308F668ABA07F56BE19FCA351977383E178F0629ABBD46915912EC61`
- 安装包名：`com.vrelnir.dol.lyra`
- 最低系统：Android 5.1（API 22）

---

## 📦 这个包是什么

在 DoL 0.5.12.13 简体中文版基础上，整合了 **66 个模组**，并针对**中文本地化、图像渲染、模组兼容性**做了逐项修复。

**目标**：让整合包在手机上「能正常跑、不报错、文本是中文、立绘不错位」。

---

## 🔧 本次修复内容

### 一、文本与本地化

| 问题 | 修复 |
|---|---|
| 河边选项后出现英文 `Escape Attempt` | 改为「逃脱尝试」 |
| 作弊菜单显示「面部风格：undefined」 | 显示「传统」 |
| 作弊菜单「举止」显示英文 `Makeup` | 显示「妆容」 |
| 战斗描述出现 `ruggedman` / `slightman` | 显示「粗犷男人」「纤细男人」 |
| 角色特征「你是 a 猫 女孩」 | 显示「你是一个猫女孩」 |
| 中文后面残留英文所有格（`狗男's`） | 显示「狗男的」 |
| NPC 英文称谓残留 | 统一中文化 |
| 社交面板关系值英文（Affection/Lust…） | 统一中文化 |

### 二、图像渲染

| 问题 | 修复 |
|---|---|
| 变身图层错位（猫耳/狼尾/牛角/天使光环/恶魔尾翼只显示左上角） | 67 张图恢复到正确尺寸 |
| 服装立绘错位（护士服/体操服/大腿袜/束腰长裙/牛娘装备等只显示左上角） | 407 张图恢复到正确尺寸 |
| 手持物（纸扇/纸伞）图案只显示一块 | 75 张图统一尺寸 |
| 手持物 idle 状态缺图导致 404 | 补 104 张 idle 图层 |
| 部分脸型图层缺失 | 补 68 张脸型图层 |
| `props/undefined/` 图片 404 | 修正 3 组 prop 目录映射 |

### 三、功能与逻辑

| 问题 | 修复 |
|---|---|
| 跨地点洗澡后回到孤儿院 | 改为返回原地点 |
| 家中裸体旁白串进公园等无关场景 | 修正位置判定逻辑 |
| 公共场所判定不全（医院/教堂/车站等误判为私密） | 补全公共场所列表 + 排除房间类 |
| 浮层按钮拖不到屏幕边缘 | 修正 zoom 缩放下坐标计算 |
| 浮层按钮拖动后弹回原位 | 修正 CSS zoom 坐标系混用 |
| 126 条模组补丁静默失效（换行符不匹配） | 修复后 DoLSims/猫咖/DomRobin 等功能恢复 |

### 四、整合的模组（66 个）

<details>
<summary>点击展开完整列表</summary>

包含但不限于：
- **功能扩展**：DoLSims、FertilityExpansion、DomRobin、HonestMarkets、PCBakery、猫咖出租屋、露出拓展、GuideToMe、CombatSkills、CombatActionsExt、LocationsExt、BasicNeeds、SmartPhone Alpha
- **界面与本地化**：ModLoaderGui、MapleBirchCE、ModI18N、Cheat-Lyra、NPC Avatars Mod、Npc Name CN、Stat Name CN
- **美化**：BESC 美化包、SmartPhone PhotoPack、Clothes、Face Variant Fill、Handheld Idle Fix、美化修正
- **底层库**：ModLoader、TweeReplacer、ImageLoaderHook、ConflictChecker、CheckGameVersion、Diff3WayMerge 等

完整清单见仓库 `docs/` 目录。

</details>

---

## 📲 安装说明


> **关于文件名**：GitHub Release 对中文文件名的支持不稳定（会被过滤成 `-GNH.-2026.11.28.apk`），
> 因此附件使用英文名 `DoL-GNH-Integrated-2026.11.28.apk`，内容与本整合包完全一致。
1. 下载 `DoL-GNH-Integrated-2026.11.28.apk`
2. 手机上允许「安装未知来源应用」
3. 点击安装
4. **华为/荣耀用户注意**：会弹「风险提示」，需要手动点「继续安装」

**升级安装**：同包名直接覆盖，**存档保留**。

**首次启动较慢**（约 1-2 分钟，要解析 139 MB 的游戏数据），属正常。

---

## ⚠️ 已知无害现象

| 现象 | 说明 |
|---|---|
| 加载时显示大量日志滚动 | ModLoader 的正常加载过程，不是错误 |
| 衣柜里某个图标显示空白 | 某件模组服装的图标路径拼接边界情况，不影响游玩 |
| 部分模组的补丁提示 anchor missing | TweeReplacer 的正常警告，对应改动本来就不适用于当前版本 |

---

## 📜 版权与授权（重要）

### 本整合包包含三方内容

| 内容 | 作者 | 许可 |
|---|---|---|
| **Degrees of Lewdity 本体** | **Vrelnir** | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) |
| **简体中文汉化** | **Eltirosto / 汉化组** | CC BY-NC-SA 4.0 |
| **各模组** | 各模组原作者 | 见各模组内 LICENSE |
| **整合与修复** | GNH（1579486875） | CC BY-NC-SA 4.0 |

### 使用限制

- ✅ **允许**：免费下载、个人游玩、非商业转载（需署名 + 相同方式共享）
- ❌ **禁止**：任何形式的商业盈利、付费下载、二次售卖
- ❌ **禁止**：移除或修改版权声明

### 免责声明

- **本整合包是个人爱好作品，不代表 Vrelnir、汉化组或任何模组原作者的立场。**
- **不为任何第三方整合包背书。**
- 本作品为**虚构创作，仅面向成年受众**。内容包含可能引起部分玩家不适的性相关主题，**不适合未成年人**。
- 所有涉及性行为的角色均为虚构的成年人。
- 请勿在需要实名验证机制的平台上传播本作品。
- **建议下载后 24 小时内体验，支持原作请前往 [Vrelnir 官方渠道](https://www.vrelnir.com/)。**

### 致谢

- **Vrelnir** —— 创作了 Degrees of Lewdity
- **Eltirosto 与汉化组** —— 简体中文翻译
- **各模组原作者** —— 丰富的游戏内容
- **BESC 美化包作者** —— 高质量美术资源

---

## 🐛 问题反馈

如遇问题，请在 [Issues](https://github.com/1579486875/DoL-Lyra-ModFixes/issues) 反馈，附上：
- 手机型号与 Android 版本
- 问题截图
- 复现场景（在哪个页面/做了什麼操作）

---

## 📋 校验信息

```
文件大小：216,675,613 字节（206.64 MB）
SHA256：4179B972308F668ABA07F56BE19FCA351977383E178F0629ABBD46915912EC61
```

下载后可用 `certutil -hashfile <文件> SHA256`（Windows）或 `sha256sum <文件>`（Linux/Mac）核对。
