from pathlib import Path
root = Path(Path(__file__).with_name('ROOT.txt').read_text(encoding='utf-8'))
p = root / 'app/lib/engine_service.dart'
b = p.read_bytes()
before = b'await Future.any<void>([_bounded(work, const Duration(seconds: 1)),'
after = b'await Future.any<void>([_bounded(work, Duration(seconds: markerOnly ? 1 : 3)),'
assert b.count(before) == 1
p.write_bytes(b.replace(before, after))
