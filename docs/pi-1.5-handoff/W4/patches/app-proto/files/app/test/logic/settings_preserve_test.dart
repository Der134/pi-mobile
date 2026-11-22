// W4 纯逻辑测试：settings.json 读-改-写必须保留未知键
// （powerline 等扩展直接写 settings.json；App 写入不得整体替换，见 W4-PACKAGES §E）。
//
// 运行：dart run app/test/logic/settings_preserve_test.dart

import 'dart:io' show exit;

import '../../lib/settings_merge.dart';

int failures = 0;
void check(bool ok, String label, [String extra = '']) {
  if (ok) {
    print('  PASS  $label');
  } else {
    failures++;
    print('  FAIL  $label $extra');
  }
}

void main() {
  // ① App 只改自己的键：扩展写的 powerline + 用户哨兵键必须原样保留。
  final cur = <String, dynamic>{
    'thinkingLevel': 'off',
    'powerline': {'preset': 'default', 'placement': 'above'},
    'w4Sentinel': {'keep': true},
  };
  final merged = mergeSettingsPatch(cur, {'defaultModel': 'm1', 'thinkingLevel': 'high'});
  check(identical(merged, cur), '合并返回同一 Map（原地，供 SettingsManager 复用）');
  check(merged['powerline'] is Map &&
      (merged['powerline'] as Map)['placement'] == 'above', 'powerline 键保留');
  check(merged['w4Sentinel'] is Map && (merged['w4Sentinel'] as Map)['keep'] == true,
      '未知哨兵键保留');
  check(merged['defaultModel'] == 'm1' && merged['thinkingLevel'] == 'high', '补丁生效');

  // ② 空补丁不改变任何键。
  final before = Map<String, dynamic>.from(merged);
  mergeSettingsPatch(merged, const <String, dynamic>{});
  check(before.length == merged.length && merged['powerline'] != null, '空补丁无副作用');

  // ③ 嵌套键写入不应影响同级其他未知键（applyNested 现有语义回归）。
  final nested = <String, dynamic>{
    'compaction': {'reserveTokens': 1},
    'powerline': {'preset': 'minimal'},
  };
  applyNested(nested, 'compaction', 'keepRecentTokens', 2);
  check((nested['compaction'] as Map)['reserveTokens'] == 1 &&
      (nested['compaction'] as Map)['keepRecentTokens'] == 2, '嵌套合并不丢兄弟键');
  check((nested['powerline'] as Map)['preset'] == 'minimal', '嵌套写入不动 powerline');

  if (failures > 0) {
    print('\nsettings_preserve_test: $failures 个失败');
    exit(1);
  }
  print('\nsettings_preserve_test: 全部通过');
}
