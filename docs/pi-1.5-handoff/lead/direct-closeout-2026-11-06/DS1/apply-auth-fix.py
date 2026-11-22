from pathlib import Path
import json
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
APP=WORK/'repo/app'
for name in ['settings_manager.dart','settings_file_lock.dart']:
    target=OUT/'auth-preimages/app/lib'/name
    target.parent.mkdir(parents=True,exist_ok=True)
    assert not target.exists()
    target.write_bytes((APP/'lib'/name).read_bytes())
def edit(path,old,new):
    b=path.read_bytes();eol='\r\n' if b'\r\n' in b else '\n'
    a=old.replace('\n',eol).encode();c=new.replace('\n',eol).encode()
    assert b.count(a)==1,str(path)
    path.write_bytes(b.replace(a,c))
manager=APP/'lib/settings_manager.dart'
edit(manager,"""      existing[provider] = {'type': 'api_key', 'key': key, if (env.isNotEmpty) 'env': env};
      return jsonEncode(existing);
    });""", """      existing[provider] = {'type': 'api_key', 'key': key, if (env.isNotEmpty) 'env': env};
      return jsonEncode(existing);
    }, transaction: _svc.settingsTransaction);""")
edit(manager,"""      final existing = ConfigStore.decode(f, text)..remove(provider);
      return jsonEncode(existing);
    });""", """      final existing = ConfigStore.decode(f, text)..remove(provider);
      return jsonEncode(existing);
    }, transaction: _svc.settingsTransaction);""")
lock=APP/'lib/settings_file_lock.dart'
edit(lock,"const LOCK_BUDGET_MS = 5000;", "const LOCK_BUDGET_MS = 5000;\n// pi FileAuthStorageBackend 的异步锁 stale=30s（默认心跳间隔15s）；不能用 settings 的10s误回收。\nconst LOCK_STALE_MS = path.basename(file) === 'auth.json' ? 30000 : 10000;")
edit(lock,"return await lockfile.lock(target, { realpath: false, stale: 10000, retries: 0 });", "return await lockfile.lock(target, { realpath: false, stale: LOCK_STALE_MS, retries: 0 });")
print(json.dumps({'authAppWritesUseCommonLock':True,'authStaleMs':30000,'settingsStaleMs':10000,'lockBudgetMs':5000}))
