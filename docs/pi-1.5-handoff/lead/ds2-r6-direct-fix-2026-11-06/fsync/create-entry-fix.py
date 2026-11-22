from pathlib import Path
out = Path(__file__).parent
task = Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
original = (task/'app/lib/engine_asset_transaction.dart').read_bytes()
eol = b'\r\n'
assert original.count(eol) == original.count(b'\n')
source = original.replace(eol,b'\n')
def replace(old,new):
    global source
    if source.count(old) != 1:
        where = source.find(b'npmCliHash')
        raise AssertionError((source.count(old), repr(old), repr(source[where-30:where+160])))
    source = source.replace(old,new)
old = b"          marker['npmCliHash'] ==\n              _hash(File('${npm.path}/bin/npm-cli.js').readAsBytesSync());"
new = b"          marker['npmCliHash'] ==\n              _hash(File('${npm.path}/bin/npm-cli.js').readAsBytesSync()) &&\n          marker['npmEntryHash'] ==\n              _hash(File('${npm.path}/lib/cli.js').readAsBytesSync());"
assert source.count(old) == 2
source = source.replace(old, new, 1)  # recovery still recognizes legacy markers
replace(b'    void Function(int)? onProgress,\n  }) async {\n    await dest.create(recursive: true);',b'    void Function(int)? onProgress,\n    void Function(String)? onNpmEntryHash,\n  }) async {\n    await dest.create(recursive: true);')
replace(b"      final file = File('${dest.path}/${parts.skip(1).join('/')}');",b"      final relative = parts.skip(1).join('/');\n      if (relative == 'lib/cli.js' && onNpmEntryHash != null) {\n        onNpmEntryHash(_hash(entry.content as List<int>));\n      }\n      final file = File('${dest.path}/$relative');")
replace(b"        await _extract(\n          Directory('${stage.path}/npm'),\n          npmTgz,\n          assetVersion,\n          npmRequired,\n        );","        String? expectedNpmEntryHash;\n        await _extract(\n          Directory('${stage.path}/npm'),\n          npmTgz,\n          assetVersion,\n          npmRequired,\n          onNpmEntryHash: (hash) {\n            if (expectedNpmEntryHash != null) {\n              throw FormatException('npm 入口重复');\n            }\n            expectedNpmEntryHash = hash;\n          },\n        );".encode())
replace(b"        final newMarker = File('${stage.path}/active.json');","        if (expectedNpmEntryHash == null ||\n            _hash(File('${stagedNpm.path}/lib/cli.js').readAsBytesSync()) !=\n                expectedNpmEntryHash) {\n          throw FormatException('npm 入口写入校验失败');\n        }\n        final newMarker = File('${stage.path}/active.json');".encode())
replace(b"            'npmArchiveHash': _hash(npmTgz),",b"            'npmArchiveHash': _hash(npmTgz),\n            'npmEntryHash': expectedNpmEntryHash,")
(out/'entry-fix.dart').write_bytes(source.replace(b'\n',eol))
print('isolated one-entry validation candidate prepared')
