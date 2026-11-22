from pathlib import Path
root = Path(Path(__file__).with_name('ROOT.txt').read_text(encoding='utf-8'))
p = root / 'app/test/runtime/engine_lifecycle_test.dart'
b = p.read_bytes()
anchor = b"  test('marker_failure_does_not_roll_back_running', () async {"
assert b.count(anchor) == 1
test = b"""  test('fgs_success_inside_native_deadline_keeps_automatic_restart_running', () async {
    f.native.startGate = Completer<void>();
    final starting = outcome(f.service.start(userInitiated: false));
    await f.native.startEntered.future;
    await tick(1500);
    f.release(f.native.startGate);
    expect(await starting, isNull);
    expect(f.native.active, isTrue);
    expect(f.service.isRunning, isTrue);
    expect(f.service.foregroundError.value, isNull);
  });

"""
p.write_bytes(b.replace(anchor, test + anchor))
