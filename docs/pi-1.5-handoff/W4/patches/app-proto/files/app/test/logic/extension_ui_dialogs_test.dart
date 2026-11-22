// W4 纯逻辑测试：扩展对话框宿主生命周期（超时 / 迟到回复 / 并发 / 重启）。
//
// 为什么单测这一层：Flutter 弹层本机起不来（AGENTS §5.3），宿主代码无法在纯 dart
// 下运行；把「是否还该存在 / 是否还该回执」的判定抽成 ExtDialogTracker 后可用
// 确定性时钟离线断言。引擎侧的真实接收行为另见 W4-PROTOCOL P-E（Node RPC 探针）。
//
// 运行：dart run app/test/logic/extension_ui_dialogs_test.dart

import 'dart:io' show exit;

import '../../lib/extension_ui_dialogs.dart';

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
  // ── 无 timeout（editor 帧）：永久等待，不到点 ─────────────────────
  final a = ExtDialogTracker();
  a.open('editor-1');
  check(a.expireAt(999999999).isEmpty, '无 deadline 的对话框不到点');
  check(a.canReply('editor-1'), '无超时对话框可回执一次');
  check(!a.canReply('editor-1'), '回执后不可重复回执');

  // ── 超时：到点前不关，到点关；之后迟到点击不回执 ─────────────────
  final b = ExtDialogTracker();
  b.open('input-1', deadlineMs: 1000);
  check(b.expireAt(999).isEmpty && b.isOpen('input-1'), '未到点保持打开');
  check(b.expireAt(1000).join() == 'input-1', '到点（含边界）返回应关闭 id');
  check(!b.isOpen('input-1'), '超时后从打开表移除（宿主状态）');
  check(!b.canReply('input-1'), '超时后迟到回复不再回执（不写迟到帧）');

  // ── 并发：各自计时，互不覆盖 ─────────────────────────────────────
  final c = ExtDialogTracker();
  c.open('dlg-a', deadlineMs: 100);
  c.open('dlg-b', deadlineMs: 300);
  check(c.expireAt(150).join() == 'dlg-a' && c.isOpen('dlg-b'), '只过期到点的那个');
  check(c.canReply('dlg-b'), '另一个仍可正常回执');
  check(!c.canReply('dlg-a'), '已超时那个不可回执');

  // ── 并发同刻：稳定升序返回，宿主逐个关闭 ─────────────────────────
  final d = ExtDialogTracker();
  d.open('z', deadlineMs: 50);
  d.open('a', deadlineMs: 50);
  check(d.expireAt(60).join(',') == 'a,z', '同刻过期稳定升序');

  // ── 引擎停止/重启：所有旧代弹层失效，之后新代可再打开 ────────────
  final e = ExtDialogTracker();
  e.open('old-1', deadlineMs: 5000);
  e.open('old-2');
  final closed = e.cancelAll();
  check(closed.join(',') == 'old-1,old-2', '重启清理返回全部旧代对话框');
  check(!e.canReply('old-1') && !e.canReply('old-2') && e.openCount == 0,
      '重启后旧代 id 一律不可回执');
  e.open('new-1', deadlineMs: 5000);
  check(e.canReply('new-1'), '新代对话框不受旧代清理影响');

  // ── 正常答完：close 后不可再回执（重复点击丢弃）──────────────────
  final f = ExtDialogTracker();
  f.open('select-1');
  f.close('select-1');
  check(!f.canReply('select-1'), '用户已答/取消后重复点击不再回执');

  if (failures > 0) {
    print('\nextension_ui_dialogs_test: $failures 个失败');
    exit(1);
  }
  print('\nextension_ui_dialogs_test: 全部通过');
}
