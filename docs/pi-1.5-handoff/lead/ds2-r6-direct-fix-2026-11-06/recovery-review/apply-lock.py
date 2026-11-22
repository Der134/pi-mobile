from pathlib import Path
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'recovery-lock-review/app'
p=root/'lib/engine_asset_transaction.dart'
b=p.read_bytes(); eol=b'\r\n' if b'\r\n' in b else b'\n'; s=b.replace(b'\r\n',b'\n').decode('utf-8')
def replace(old,new):
    global s
    assert s.count(old)==1,(s.count(old),old[:100])
    s=s.replace(old,new)
replace("import 'package:archive/archive.dart';", "import 'package:archive/archive.dart';\n\nimport 'asset_transaction_lock.dart';")
replace("""    if (version <= 0) throw StateError('引擎资产清单版本无效');
    if (_installing || _resetting) {""", """    if (version <= 0) throw StateError('引擎资产清单版本无效');
    if (name == AssetTransactionLock.fileName) throw StateError('资产名称与锁冲突');
    if (_installing || _resetting) {""")
replace("""    if (recovering != null) await recovering;
    final dest = Directory('${support.path}/$name');""", """    if (recovering != null) await recovering;
    await AssetTransactionLock.run(support, () async {
    final dest = Directory('${support.path}/$name');""")
replace("""    }
    } finally {
      _installing = false;
    }
  }

  Future<void> installBundle(""", """    }
    });
    } finally {
      _installing = false;
    }
  }

  Future<void> installBundle(""")
replace("""    _installing = true;
    try {
      await _recoverBundle(support);""", """    _installing = true;
    try {
      await AssetTransactionLock.run(support, () async {
      await _recoverBundle(support);""")
replace("""      }
    } finally {
      _installing = false;
    }
  }

  Future<void> recoverBundle(""", """      }
      });
    } finally {
      _installing = false;
    }
  }

  Future<void> recoverBundle(""")
replace("    final work = Future<void>(() => _recoverBundle(support));", "    final work = Future<void>(() => AssetTransactionLock.run(support, () => _recoverBundle(support))); ")
replace("""  }) async {
    if (_installing || _resetting || _recovering != null) {
      throw StateError('引擎资产操作正在进行');
    }
    _resetting = true;
    try {
    final quarantine = Directory(""", """  }) async {
    if (names.contains(AssetTransactionLock.fileName) ||
        prefixes.any((prefix) => AssetTransactionLock.fileName.startsWith(prefix))) {
      throw StateError('重置范围包含资产锁');
    }
    if (_installing || _resetting || _recovering != null) {
      throw StateError('引擎资产操作正在进行');
    }
    _resetting = true;
    try {
    return await AssetTransactionLock.run(support, () async {
    final quarantine = Directory(""")
replace("""    return quarantine;
    } finally {
      _resetting = false;
    }
  }""", """    return quarantine;
    });
    } finally {
      _resetting = false;
    }
  }""")
p.write_bytes(s.encode('utf-8').replace(b'\n',eol))
print('isolated cross-isolate mutation lock candidate prepared')
