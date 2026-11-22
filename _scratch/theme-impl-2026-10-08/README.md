# theme-impl-2026-10-08 — 22 套主题实装证据索引

> 用途：PiPocket「UI-Design-Gemini 22 套主题运行时切换」实装的真机取证。
> 设备：Xiaomi Pad 7S Pro / serial `02888C1205441540`（2136×3200 @400dpi，平板横屏四栏）。
> 构建：`F:\workspace\pipocket-rel-build\app`（JDK22 + 镜像目录）——
> `app-pipoc-release.apk` 73,784,054 B sha256 `844474f1…939727`；
> `app-pipog-release.apk` 73,772,182 B sha256 `04675389…2b7b5f`。
> 纪律：本目录只增不删；结论已外迁至根 `CHANGELOG.md` / `pipocket/docs/progress.md` / 根 `TODO.md` A11。

## 截图账本（复核 = 本次会话用 read_image 逐张看过）

| 文件 | 内容 | 复核 |
|---|---|---|
| 01_launch.png | pipoc 启动：默认 21 PiPoC；聊天两行标头 + 引擎栏主题签名板 | ✅ |
| 02_after_tap_settings.png | 设置页（模型组，旧入口位置） | ✅ |
| 03_appearance.png | 外观组：「App 主题（当前：PiPoC 暖白典雅）」+ 选择主题 | ✅ |
| 04_picker.png | 选择器首屏：01–12 卡片 + 亮度说明 | ✅ |
| 05_appearance_again.png | 由左栏「外观」跳转后的外观组 | ❌ 未复核 |
| 06_picker_again.png | 选择器重开（03 Glass 勾选态） | ✅ |
| 07_picker_scrolled.png | 选择器滚动：11–22 卡片（含官方 21/22 分组） | ✅ |
| 08_final_pipoc21.png | 最终回到 21 PiPoC（LIGHT） | ✅ |
| 09_pipog_launch.png | pipog flavor 启动（浅变体） | ❌ 未复核 |
| 10_pipog_dark.png | pipog + 深色：22 PiPoG **DARK**（官方双亮度） | ✅ |
| t01_bento.png | 01 Bento Box Grid（钴蓝品牌块/便当盒色板） | ✅ |
| t03_glass.png | 03 Glassmorphism（渐变画布 + 半透面板） | ❌ 未复核（首轮误标 t09 时曾目视到该状态） |
| t04_neubrutalism.png | 04 Neubrutalism | ❌ 未复核 |
| t09_oled.png | 09 Dark Mode OLED（真黑 + 荧光绿 + 扫描线） | ✅ |
| t10_hero.png | 10 Hero-Centric（渐变 Hero 板） | ❌ 未复核 |
| t17_vaporwave.png | 17 Vaporwave（紫黑渐变 + 透视网格 + 霓虹边） | ✅ |
| t18_aurora.png | 18 Aurora UI（极光网格渐变 + 半透发光卡） | ✅ |
| t20_skeuo.png | 20 Skeuomorphism（皮革/黄铜内阴影） | ❌ 未复核 |
| t22_pipog.png | 22 PiPoG（系统浅色 → 浅变体） | ✅ |

## uiautomator dump

- `ui_dump.xml` / `ui_final_pipoc.xml`：聊天页（含两行标头、指标、主题签名板文本）——可文本检索。
- `ui_settings.xml` / `ui_settings2.xml`：设置页——本轮 dump **无可读 text 节点**（Flutter 语义未暴露），
  设置页坐标靠截图估算（过程中一次误点「关于」，已在流程中修正）。
- `ui_picker.xml`：选择器打开态——同样无 text 节点；卡片坐标由 `06_picker_again.png` / `07_picker_scrolled.png` 标定。

## 残余（未验证，已登记 TODO A11）

- 02/05/06/07/08/11–16/19 未逐套真机截图；04/10/20 已拍未复核；手机侧（OPPO PMA110）未复验。
- 令牌级由 `app/test/logic/theme_specs_test.dart`（26 断言）全量覆盖；**像素级还原不承诺**（令牌级 + 签名特效验收）。
