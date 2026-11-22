# v1.2.0 合并单 App + F1 UI 链路验证（2026-10-09）

> 两件事合批：① **PiPoC / PiPoG 合并为一个应用**（用户 2026-10-09 拍板）；② **F1（codemode/tool_search 开关）真机 UI 链路验证**。
> 结论已外迁：`CHANGELOG.md` 三十三期、`TODO.md` §7.1 F1、`DECISIONS.md` D22、`pipocket/releases/VERSIONS-v1.2.0.md`。

## 1. 用户拍板（2026-10-09）

| 项 | 选择 | 后果 |
|---|---|---|
| 包名 | **沿用 `com.pipocket.pipoc`** | 老 PiPoC 用户**覆盖升级、数据保留**；PiPoG 用户需重装 |
| 默认主题 | **固定 21 PiPoC（暖白）** | 22 套仍运行时可切换（22 = PiPoG 深色） |
| 旧数据 | **不迁移** | 凭证需重录；会话/工作区留旧 App（私有目录互不可读，且「界面永不回显 key」⇒ 无合规导出通道） |
| 应用标签 | 由我定：**PiPocket**（产品名；原 PiPoC/PiPoG 标签随 flavor 删除）——**如需保持 `PiPoC`，改一处字符串即可** | 启动器显示名 |

## 2. 代码改动（FACT）

| 文件 | 改动 |
|---|---|
| `android/app/build.gradle.kts` | 删 `flavorDimensions` + `productFlavors{pipoc,pipog}`；`applicationId` 固定 `com.pipocket.pipoc`；4 个 manifestPlaceholder 移入 `defaultConfig`（原按 flavor 分设） |
| `android/app/src/pipoc/`、`src/pipog/` | **删除**（flavor 源集）；`app_name` 与 5 档启动图标并入 `src/main/res/`（保留 pipoc 视觉身份） |
| `android/app/src/main/res/values/strings.xml` | **新增**：`app_name = PiPocket`（原由 flavor 提供 ⇒ 删 flavor 后缺该资源会导致 AAPT 链接失败，已实测踩到） |
| `lib/theme.dart` | 删 `appFlavor` 依赖；`defaultThemeId() => piDefaultThemeId` |
| `lib/ui/theme_specs.dart` | `piDefaultThemeIdForFlavor()` → `const String piDefaultThemeId = 'pipoc'`（原函数成死代码，按 AGENTS §3 清除） |
| `lib/settings_page.dart` | 左导航徽标「内置工具 **8 → 10**」（F1 加了两项，徽标原为硬编码） |
| `pubspec.yaml` / `lib/app_version.dart` | **v1.2.0 / 189**（三处同步） |
| `test/logic/theme_specs_test.dart` | 3 条 flavor 断言 → 2 条「默认固定 21」断言 |
| `test/logic/tool_list_test.dart` | 新增 2 条清单规模断言（10 项，与徽标同步） |

## 3. 闸门（FACT）

- `dart analyze` → **No issues found!**
- 逻辑测试 → **28/28 全部通过**（27 → 28，新增 `tool_list_test` 24 断言）
- 单包构建（**不再带 `--flavor`**）：`√ Built build\app\outputs\flutter-apk\app-release.apk (68.9MB)`
- 产物：`releases/pipocket-v1.2.0-arm64-release.apk` · **72,216,786 B** · sha256 `28502D28E125F50F4FEE108EF8A6CCA4C00AF9738F7D8F8BCF78492E8368A238`
- 覆盖安装（同包名同签名）：`Success`；`versionName=1.2.0` / `versionCode=189`
- `aapt2 dump badging`：`package: com.pipocket.pipoc`、`application-label: PiPocket`

## 4. 真机验证（FACT，平板 02888C1205441540；截图见本目录）

| 截图 | 验什么 | 结果 |
|---|---|---|
| `01_home.png` | 合并后能起、无空白页 | 非白像素比 **0.9995**；rail 显示 **v1.2.0**；**引擎就绪 `deepseek-v4-pro`** ⇒ 凭证/配置**确实保留** |
| `05_settings_fixed.png` | 左导航徽标 | 「内置工具 **10**」✅ |
| `10_codemode_on.png` | F1 开关点击生效 | codemode 开关 ON（ON 像素 2040） |
| `11_after_app_restart.png` | **UI → settings.json 落盘** | 强制停止 + 重启 App 后**仍 ON**（`toolStates()` 只读 settings.json）⇒ 落盘成立 ✅ |
| `12_final_default.png` | 收尾恢复默认 | 5 项 ON（read/bash/powershell/edit/write），codemode/tool_search/grep/find/ls OFF ✅ |

- 开关行坐标（**竖屏** 2136×3200 实测）：y = 1401 / 1531 / 1661 / 1791 / **1921(codemode)**；左列 x≈1330、右列 x≈1930。
  ⚠️ 过程中曾按旧记坐标误触 **write** 开关（ON→OFF），已当场恢复并留 `09_write_restored.png` 佐证 ⇒ 印证 MEMORY「坐标随结构漂移、每次重新定位」。
- 合并 + F1 的**端到端链条**：设置页开关 → `settings.json` 的 `defaultTools` → （重启引擎后）引擎激活。
  其中「引擎激活」一环由 `_scratch/codemode-activation-probe-2026-10-09/` 的 A/B 实测覆盖（tools 8→9，+2,112 B/请求）。

## 5. 未验证 / 残余（不得当结论引用）

- [ ] **端到端脚本执行**（模型发起 codemode 调用 → 脚本内调工具）未跑；需真实模型调用。
- [ ] **手机（PMA110）未接入** ⇒ 手机侧装机与竖屏开关坐标未验。
- [ ] 平板上的 **pipog 应用仍为 v1.1.59**（独立包，未动）——由用户决定是否卸载；卸载不影响 pipoc 数据。
- [ ] 「默认主题固定 21」只在**代码 + 纯函数测试**层验证；设备上因**数据保留**（原本就是 21）未做「全新安装」对照。

## 6. 复现（逐字）

```powershell
# 构建（合并后不带 flavor；镜像已 pub get --offline）
robocopy F:\workspace\pi-mobile\pipocket\app F:\workspace\pipocket-rel-build\app /MIR /XD build .dart_tool .gradle /XF key.properties local.properties
cd F:\workspace\pipocket-rel-build\app
$env:JAVA_HOME='C:\Program Files\Java\jdk-22'; $env:GRADLE_USER_HOME='F:\workspace\.gradle-home-b'
F:\flutter-sdk\bin\flutter.bat build apk --release --target-platform=android-arm64 --no-pub
# 装机 + 验版本
adb -s 02888C1205441540 install -r F:\workspace\pi-mobile\pipocket\releases\pipocket-v1.2.0-arm64-release.apk
adb -s 02888C1205441540 shell dumpsys package com.pipocket.pipoc | grep -E 'versionName|versionCode'
```
