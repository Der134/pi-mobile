// W4 纯逻辑测试：pi-subagents 0.84 run 目录状态判定
// （夹具 = w4-pack 真实后台 run 产物副本，见 test/logic/fixtures/subagents084/ 与
//  W4-PACKAGES §D；失败 run 的 process-terminal.json 仍写 exitCode=0）。
//
// 运行：dart run app/test/logic/async_runs_084_test.dart

import 'dart:io' show File, Platform, exit;

import '../../lib/async_runs.dart';

int failures = 0;
void check(bool ok, String label, [String extra = '']) {
  if (ok) {
    print('  PASS  $label');
  } else {
    failures++;
    print('  FAIL  $label $extra');
  }
}

/// 夹具路径相对**本测试脚本**解析（tools/run-logic-tests.ps1 的 cwd 可能是仓库根，
/// 不能依赖进程 cwd；W4 真实错误：套件跑时 7 个夹具断言曾因此失败）。
String? read(String name) {
  final uri = Platform.script.resolve('fixtures/subagents084/$name');
  final f = File.fromUri(uri);
  return f.existsSync() ? f.readAsStringSync() : null;
}

void main() {
  final statusText = read('status.json');
  final terminalText = read('process-terminal.json');
  final logText = read('subagent-log-c8b83287-8c3e-4068-9299-6a0c0c394e30.md');
  final outputText = read('output-0.log');
  check(statusText != null && terminalText != null && logText != null,
      '真实 0.84 run 夹具齐全');

  // ① 复现旧判据缺陷：只用日志/exitCode（0）⇒ 误判「已完成」。
  final legacy = parseAsyncRun(
    runId: 'c8b83287-8c3e-4068-9299-6a0c0c394e30',
    logText: logText,
    terminalText: terminalText,
    outputText: outputText,
    ageSeconds: 10,
  );
  check(legacy?.state == '已完成', '对照：不看 status.json 时失败 run 被误判为已完成');

  // ② 修复：status.json 的 state=failed 优先 ⇒ 异常。
  final fixed = parseAsyncRun(
    runId: 'c8b83287-8c3e-4068-9299-6a0c0c394e30',
    logText: logText,
    terminalText: terminalText,
    statusText: statusText,
    outputText: outputText,
    ageSeconds: 10,
  );
  check(fixed?.state == '异常', 'status.json=failed ⇒ 异常（不再显示已完成）');
  check(fixed?.running == false && fixed?.live == false, '失败 run 不显示为运行中');

  final completeStatus = read('complete-status.json');
  check(completeStatus != null, '真实后台完成样本存在');
  final terminalOnly = parseAsyncRun(runId: 'cdd1dbbe-226d-42d5-bcf9-92eb57797176', statusText: completeStatus);
  check(terminalOnly?.state == '已完成' && terminalOnly?.live == false,
      '真实 complete 状态不依赖摘要或进程日志');

  final stoppedStatus = read('stopped-status.json');
  check(stoppedStatus != null, '真实后台停止样本存在');
  final stoppedOnly = parseAsyncRun(runId: '97bb16fd-0abd-4d9b-88bc-5819f4923bdb', statusText: stoppedStatus);
  check(stoppedOnly?.state == '已停止' && stoppedOnly?.live == false,
      '真实 stopped 状态不误判运行中');
  check(parseAsyncRun(runId: '97bb16fd-0abd-4d9b-88bc-5819f4923bdb',
      statusText: stoppedStatus, logText: logText)?.state == '已停止',
      '停止状态优先于含 Ended 的日志');

  // ③ 其他权威状态（内联最小 JSON，不依赖外部夹具）。
  String st(String s) => '{"lifecycleArtifactVersion":3,"state":"$s"}';
  AsyncRun? p(String? status) => parseAsyncRun(runId: 'x', statusText: status, ageSeconds: 5);
  check(p(st('queued'))?.state == '启动中', 'status=queued ⇒ 启动中');
  check(p(st('running'))?.state == '运行中', 'status=running ⇒ 运行中');
  final completed = parseAsyncRun(runId: 'x', statusText: st('completed'), logText: logText, ageSeconds: 5);
  check(completed?.state == '已完成', 'status=completed + 日志 Ended ⇒ 已完成');
  check(p('not-json')?.state == '状态未知', 'status 损坏但无其他文件 ⇒ 状态未知（不抛异常，同 terminal 半写入口径）');
  check(parseAsyncRun(runId: 'x', statusText: 'not-json', logText: logText, terminalText: terminalText)?.state == '状态未知',
      '损坏状态与真实失败 run 的日志和 terminal 并存时不误报成功');
  check(parseAsyncRun(runId: 'x', statusText: '', logText: logText, terminalText: terminalText)?.state == '状态未知',
      '空状态文件与真实失败 run 的日志和 terminal 并存时不误报成功');

  // 合成状态只验证 App 对源码契约的处理，不表示这些终态已由上游运行产生。
  for (final entry in {
    'paused': '已暂停',
    'partial': '部分完成',
    'rejected': '已拒绝',
    'future_unknown': '状态未知',
  }.entries) {
    final result = parseAsyncRun(runId: 'x', statusText: st(entry.key));
    check(result?.state == entry.value && result?.state != '已完成',
        '合成状态 ${entry.key} 无日志/terminal ⇒ ${entry.value}');
  }
  // ④ 兼容旧 run：没有 status.json 时行为不变。
  final old = parseAsyncRun(runId: 'old', logText: logText, terminalText: terminalText);
  check(old?.state == '已完成', '无 status.json 的旧 run 保持旧行为');

  if (failures > 0) {
    print('\nasync_runs_084_test: $failures 个失败');
    exit(1);
  }
  print('\nasync_runs_084_test: 全部通过');
}
