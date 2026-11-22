from pathlib import Path
out=Path(__file__).parent
prior=(out/'entry-fix.dart').read_bytes()
assert prior.count(b'\r\n') == prior.count(b'\n')
source=prior.replace(b'\r\n',b'\n')
old=b'    final archive = TarDecoder().decodeBytes(GZipDecoder().decodeBytes(tgz));'
new="""    final decoder = TarDecoder();
    final archive = decoder.decodeBytes(GZipDecoder().decodeBytes(tgz));
    if (onNpmEntryHash != null) {
      final entries = decoder.files.where((file) {
        final parts = file.filename.split('/');
        return parts.length >= 2 && parts.skip(1).join('/') == 'lib/cli.js';
      });
      if (entries.length > 1) throw FormatException('npm 入口重复');
    }""".encode('utf-8')
assert source.count(old)==1
source=source.replace(old,new)
old="""            if (expectedNpmEntryHash != null) {
              throw FormatException('npm 入口重复');
            }
""".encode('utf-8')
assert source.count(old)==1
source=source.replace(old,b'')
(out/'entry-fix-r2.dart').write_bytes(source.replace(b'\n',b'\r\n'))
print('candidate r2 prepared; duplicate check uses decoder.files')
