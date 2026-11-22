// W4 v2 纯逻辑测试：本地命令的 Android 降级判定 + get_commands 路径契约
// （复核 MAJOR-1：必须用 pi 1.5.0 真实 get_commands 形状 sourceInfo.path，无顶层 path；
//  MAJOR-2：/curator 是配置读写、不是浏览器降级项，必须返回 null）。
//
// 真实条目样本取自 W4/packages/evidence/logs/p0-load-raw.json（target pi 1.5.0 实测）。
//
// 运行：dart run app/test/logic/local_commands_test.dart

import 'dart:io' show exit;

import '../../lib/local_commands.dart';

int failures = 0;
void check(bool ok, String label, [String extra = '']) {
  if (ok) {
    print('  PASS  $label');
  } else {
    failures++;
    print('  FAIL  $label $extra');
  }
}

/// 与 p0-load-raw.json 同形状的真实 get_commands 扩展条目（sourceInfo.path，无顶层 path）。
Map<String, dynamic> realEntry(String name, String path) => <String, dynamic>{
      'name': name,
      'description': 'probe description',
      'source': 'extension',
      'sourceInfo': <String, dynamic>{
        'path': path,
        'source': 'npm:pi-web-access',
        'scope': 'user',
        'origin': 'package',
        'baseDir': path.substring(0, path.lastIndexOf(r'\')),
        'changelogPath': path.substring(0, path.lastIndexOf(r'\')) + r'\CHANGELOG.md',
      },
    };

void main() {
  const webAccessDist =
      r'C:\Users\12648\AppData\Local\Temp\w4-pack-224340-4939\agent\npm\node_modules\pi-web-access\dist\index.js';
  final webEntry = realEntry('websearch', webAccessDist);

  // ① 契约：真实条目无顶层 path，路径必须从 sourceInfo.path 读到。
  check(!webEntry.containsKey('path'), '真实条目没有顶层 path（防夹具恒真）');
  check(commandPathOf(webEntry) == webAccessDist, 'commandPathOf 读 sourceInfo.path');
  check(commandPathOf(const <String, dynamic>{}) == null, '空条目路径为 null');
  check(commandPathOf({'path': webAccessDist}) == webAccessDist, '顶层 path 兼容兜底');

  // ② MAJOR-1 修复后：真实 /websearch 条目必须触发提示。
  check(
      webAccessAndroidHint(
              isAndroid: true,
              commandPath: commandPathOf(webEntry),
              commandName: 'websearch') !=
          null,
      '真实 /websearch 条目在 Android 触发降级提示');
  final hint = webAccessAndroidHint(
      isAndroid: true, commandPath: commandPathOf(webEntry), commandName: 'websearch')!;
  check(hint.contains('Android') && hint.contains('web_search'),
      '提示包含降级原因与替代主功能入口');
  check(hint.contains('curator 浏览器页面') && hint.contains('App 尚未提供自动打开入口'),
      '提示说明本地浏览器页面与 App 自动打开入口边界');
  check(hint.contains('命令仍会转发给引擎，可能触发模型回复'),
      '提示明确转发行为与可能触发模型回复');

  // ③ MAJOR-2：/curator 只做 workflow 配置读写，无浏览器依赖 ⇒ 不降级。
  check(
      webAccessAndroidHint(
              isAndroid: true,
              commandPath: commandPathOf(realEntry('curator', webAccessDist)),
              commandName: 'curator') ==
          null,
      '/curator 不显示浏览器降级提示（与 web_search curator 视图不是同一路径）');
  check(
      webAccessAndroidHint(
              isAndroid: true,
              commandPath: commandPathOf(realEntry('google-account', webAccessDist)),
              commandName: 'google-account') ==
          null,
      '/google-account 不在本提示范围（P2 未实现本地拦截，故不提示）');

  // ④ 非 web-access 包 / 桌面 / 无路径 不误报。
  const lensPath = r'C:\agent\npm\node_modules\pi-lens\dist\index.js';
  check(
      webAccessAndroidHint(
              isAndroid: true, commandPath: commandPathOf(realEntry('websearch', lensPath)), commandName: 'websearch') ==
          null,
      '非 web-access 包不按命令名误判');
  check(
      webAccessAndroidHint(
              isAndroid: false,
              commandPath: commandPathOf(webEntry),
              commandName: 'websearch') ==
          null,
      '桌面不显示 Android 降级提示');
  check(
      webAccessAndroidHint(isAndroid: true, commandPath: null, commandName: 'websearch') == null,
      '无路径信息时不猜');

  if (failures > 0) {
    print('\nlocal_commands_test: $failures 个失败');
    exit(1);
  }
  print('\nlocal_commands_test: 全部通过');
}
