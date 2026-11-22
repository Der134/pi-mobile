from pathlib import Path
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'recovery-review/app'
p=root/'lib/engine_asset_transaction.dart'
b=p.read_bytes(); eol=b'\r\n' if b'\r\n' in b else b'\n'; s=b.replace(b'\r\n',b'\n').decode('utf-8')
def replace(old,new):
    global s
    assert s.count(old)==1,(s.count(old),old[:100])
    s=s.replace(old,new)
replace('  bool _installing = false;', '  static bool _installing = false;\n  static bool _resetting = false;\n  static Future<void>? _recovering;\n  static String? _recoveringPath;')
replace("    if (_installing) throw StateError('引擎资产安装正在进行');\n    _installing = true;", "    if (_installing || _resetting || _recovering != null) {\n      throw StateError('引擎资产操作正在进行');\n    }\n    _installing = true;")
replace("""  Future<void> recoverBundle(Directory support) async {
    if (_installing) throw StateError('引擎资产安装正在进行');
    await _recoverBundle(support);
  }""", """  Future<void> recoverBundle(Directory support) {
    if (_installing || _resetting) {
      return Future.error(StateError('引擎资产操作正在进行'));
    }
    final path = support.absolute.path;
    final existing = _recovering;
    if (existing != null) {
      if (_recoveringPath != path) {
        return Future.error(StateError('其他引擎资产恢复正在进行'));
      }
      return existing;
    }
    final work = Future<void>(() => _recoverBundle(support));
    _recovering = work;
    _recoveringPath = path;
    work.then<void>((_) {
      if (identical(_recovering, work)) { _recovering = null; _recoveringPath = null; }
    }, onError: (Object _, StackTrace _) {
      if (identical(_recovering, work)) { _recovering = null; _recoveringPath = null; }
    });
    return work;
  }""")
replace("""    if (_installing) throw StateError('引擎资产安装正在进行');
    final quarantine = Directory(""", """    if (_installing || _resetting || _recovering != null) {
      throw StateError('引擎资产操作正在进行');
    }
    _resetting = true;
    try {
    final quarantine = Directory(""")
replace("""    return quarantine;
  }

  bool _validActiveMarker(""", """    return quarantine;
    } finally {
      _resetting = false;
    }
  }

  bool _validActiveMarker(""")
replace("""    if (version <= 0) throw StateError('引擎资产清单版本无效');
    final dest = Directory('${support.path}/$name');""", """    if (version <= 0) throw StateError('引擎资产清单版本无效');
    if (_installing || _resetting) {
      throw StateError('引擎资产操作正在进行');
    }
    final recovering = _recovering;
    _installing = true;
    try {
    if (recovering != null) await recovering;
    final dest = Directory('${support.path}/$name');""")
replace("""    }
  }

  Future<void> installBundle(""", """    }
    } finally {
      _installing = false;
    }
  }

  Future<void> installBundle(""")
p.write_bytes(s.encode('utf-8').replace(b'\n',eol))
print('isolated same-instance single-flight and mutation exclusion candidate')
