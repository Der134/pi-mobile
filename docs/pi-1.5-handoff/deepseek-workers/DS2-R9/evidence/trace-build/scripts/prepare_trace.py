import hashlib, shutil
from pathlib import Path

root=Path(r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b")
src=root/"build-run/app"
dst=root/"trace-build/app"
if dst.exists(): raise RuntimeError("trace build already exists")
dst.mkdir(parents=True)
for name in ["lib","assets","android"]:
    shutil.copytree(src/name,dst/name,symlinks=True,
                    ignore=shutil.ignore_patterns("build",".gradle",".kotlin"))
for name in ["pubspec.yaml","pubspec.lock","analysis_options.yaml",".metadata"]:
    shutil.copy2(src/name,dst/name)
source=dst/"lib/engine_service.dart"
raw=source.read_bytes()
if hashlib.sha256(raw).hexdigest()!="317c5bdbac3b09acdf6e4af37de182104978108c6561a47aa06963178cdca381":
    raise RuntimeError("unexpected baseline")
def before(anchor, marker):
    global raw
    a=anchor.encode()
    if raw.count(a)!=1: raise RuntimeError(f"{marker}: anchor count {raw.count(a)}")
    prefix=("debugPrint('LEADTRACE "+marker+" ${scheduler.now().microsecondsSinceEpoch}');\r\n      ").encode()
    raw=raw.replace(a,prefix+a,1)
def after(anchor, marker):
    global raw
    a=anchor.encode()
    if raw.count(a)!=1: raise RuntimeError(f"{marker}: anchor count {raw.count(a)}")
    suffix=("\r\n      debugPrint('LEADTRACE "+marker+" ${scheduler.now().microsecondsSinceEpoch}');").encode()
    raw=raw.replace(a,a+suffix,1)
after("  Future<void> _cleanupProcess(EngineGeneration g, DateTime deadline, {required bool force}) async {","cleanup_begin")
before("g.ownedBefore = await processTree.snapshot();","snapshot_before")
after("g.ownedBefore = await processTree.snapshot();","snapshot_after")
after("scheduler.delay(const Duration(milliseconds: 300))]), _remaining(deadline));","abort_wait_after")
before("if (!g.exitSeen) g.process.kill(force ? ProcessSignal.sigkill : ProcessSignal.sigterm);","signal_before")
after("await _bounded(g.exited.future, _remaining(deadline));","exit_confirmed")
before("await _reapOwnedDescendants(g, observationError: observationError);","reap_before")
after("await _reapOwnedDescendants(g, observationError: observationError);","reap_after")
before("await _bounded(g.stdinCloseFuture ??= _closeInput(g), _remaining(deadline));","stdin_before")
after("await _bounded(g.stdinCloseFuture ??= _closeInput(g), _remaining(deadline));","stdin_after")
before("await _bounded(_effect(() => marker.set(markerPath, false), markerOnly: true), _minBudget(deadline));","marker_before")
after("await _bounded(_effect(() => marker.set(markerPath, false), markerOnly: true), _minBudget(deadline));","marker_after")
before("await _bounded(_effect(() => platform.stopForeground()), _minBudget(deadline));","fg_stop_before")
after("await _bounded(_effect(() => platform.stopForeground()), _minBudget(deadline));","fg_stop_after")
after("  Future<void> stop() {","stop_clicked")
source.write_bytes(raw)
print("trace baseline",hashlib.sha256((src/"lib/engine_service.dart").read_bytes()).hexdigest())
print("trace source",hashlib.sha256(raw).hexdigest())
print("trace source files prepared",dst)

