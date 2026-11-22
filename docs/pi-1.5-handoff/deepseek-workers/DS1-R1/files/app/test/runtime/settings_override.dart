// DS1-R1 测试边界：runtime/lifecycle 用例使用受控替身（文本 cli.js / libnode.so 假资产），
// 没有真实 pi 资产里的 proper-lockfile，共同锁事务在里面无法创建。
// 这些用例不验证配置锁合同（由 test/host/settings_lock_host.dart 与
// test/host/ds1_r1_contract_host.dart 用真实 helper 覆盖），因此只跳过启动期配置写入。
import 'dart:io';

import 'package:pipocket/config_store.dart';

Future<void> skipSettingsTransaction(
    File file, String? Function(String? text) change) async {}

/// 单例入口（SettingsManager.instance）在假资产/无 Flutter 平台通道的用例里使用的进程内替身：
/// 只跑 ConfigStore 的进程内队列 + 原子写，覆盖这些用例原本要验证的“配置写入安全”语义；
/// 跨进程共同锁合同由 host/contract 用例用真实 helper 覆盖。
Future<void> passthroughSettingsTransaction(
    File file, String? Function(String? text) change) async {
  // 这里已经在 ConfigStore.update 的进程内队列内被调用（SettingsManager 把它当作 transaction 传入），
  // 因此直接读改写即可；再调 ConfigStore.update 会重入同一文件队列而死锁。
  final text = await ConfigStore.readText(file);
  final next = change(text);
  if (next != null && next != text) {
    await ConfigStore.atomicWrite(file, next);
  }
}
