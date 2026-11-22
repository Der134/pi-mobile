// MEASUREMENT PROBE ONLY — attribution of the real install cost. Not product code.
// Mirrors EngineAssetTransaction._extract exactly (same archive decode, same write call)
// but lets the per-file flush flag and the file count be varied, so the wall time of the
// real first-save can be attributed between decode and per-file flush.
import 'dart:convert';
import 'dart:io';

import 'package:archive/archive.dart';

Future<void> main(List<String> args) async {
  final app = Directory(args[0]);
  final work = Directory(args[1]);
  final sampleCount = int.parse(args[2]);
  final pi = File('${app.path}/assets/engine/pi.tgz').readAsBytesSync();
  final npm = File('${app.path}/assets/engine/npm.tgz').readAsBytesSync();
  final res = <String, Object?>{'app': app.path, 'work': work.path,
      'piBytes': pi.length, 'npmBytes': npm.length, 'sampleCount': sampleCount};

  ({int files, int bytes, int ms}) decode(List<int> tgz, String label) {
    final sw = Stopwatch()..start();
    final archive = TarDecoder().decodeBytes(GZipDecoder().decodeBytes(tgz));
    var files = 0, bytes = 0;
    for (final e in archive.files) {
      if (!e.isFile) continue;
      files++;
      bytes += e.size;
    }
    sw.stop();
    res['decode_' + label] = {'files': files, 'contentBytes': bytes, 'ms': sw.elapsedMilliseconds};
    return (files: files, bytes: bytes, ms: sw.elapsedMilliseconds);
  }

  final piArch = TarDecoder().decodeBytes(GZipDecoder().decodeBytes(pi));
  final piDec = decode(pi, 'pi');
  final npmDec = decode(npm, 'npm');

  Future<int> writeDir(Archive archive, Directory dest, bool flush, int limit) async {
    if (dest.existsSync()) dest.deleteSync(recursive: true);
    dest.createSync(recursive: true);
    final sw = Stopwatch()..start();
    var n = 0;
    for (final entry in archive.files) {
      if (entry.isSymbolicLink) throw FormatException('symlink in asset');
      if (!entry.isFile) continue;
      final parts = entry.name.split('/');
      if (parts.length < 2) continue;
      final file = File('${dest.path}/${parts.skip(1).join('/')}');
      await file.parent.create(recursive: true);
      await file.writeAsBytes(entry.content as List<int>, flush: flush);
      n++;
      if (n >= limit) break;
    }
    sw.stop();
    return sw.elapsedMilliseconds;
  }

  final npmArch = TarDecoder().decodeBytes(GZipDecoder().decodeBytes(npm));
  // pi only once (full, flush on) to measure the real cost of the smaller archive.
  final piFullFlushMs = await writeDir(piArch, Directory('${work.path}/pi-full-flush'), true, 1 << 30);
  res['piFullFlushWriteMs'] = piFullFlushMs;
  res['piFullFiles'] = piDec.files;
  // npm: sample with flush on / off for the same first N files.
  final npmSampleFlush = await writeDir(npmArch, Directory('${work.path}/npm-sample-flush'), true, sampleCount);
  final npmSampleNoFlush = await writeDir(npmArch, Directory('${work.path}/npm-sample-noflush'), false, sampleCount);
  res['npmSampleFlushMs'] = npmSampleFlush;
  res['npmSampleNoFlushMs'] = npmSampleNoFlush;
  res['npmSamplePerFileFlushMs'] = (npmSampleFlush / sampleCount);
  res['npmSamplePerFileNoFlushMs'] = (npmSampleNoFlush / sampleCount);
  res['extrapolatedNpmFlushMs'] = npmSampleFlush / sampleCount * npmDec.files;
  res['extrapolatedNpmNoFlushMs'] = npmSampleNoFlush / sampleCount * npmDec.files;
  print(jsonEncode(res));
}
