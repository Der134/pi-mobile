import 'dart:convert';
import 'dart:io';
import 'package:archive/archive.dart';

void main(List<String> args) {
  final bytes=File(args.single).readAsBytesSync();
  final decoder=TarDecoder();
  final archive=decoder.decodeBytes(GZipDecoder().decodeBytes(bytes));
  final raw=decoder.files.where((f)=>f.filename=='npm/lib/cli.js').toList();
  final collapsed=archive.files.where((f)=>f.name=='npm/lib/cli.js').toList();
  if(raw.length!=2 || collapsed.length!=1) throw StateError('decoder count mismatch');
  print(jsonEncode({'raw':raw.length,'archiveFiles':collapsed.length,
    'lastByte':(collapsed.single.content as List<int>).last,
    'observation':'duplicate callback inside _extract sees collapsed archive only'}));
}
