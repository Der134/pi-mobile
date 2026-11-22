from pathlib import Path
import difflib,hashlib,json
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text())['root'])
p=WORK/'repo/app/test/host/settings_lock_host.dart'
before=p.read_bytes();eol='\r\n' if b'\r\n' in before else '\n'
old="  @override\n  Future<File> piCli() async => throw const EngineAssetsNotInstalledException();".replace('\n',eol).encode()
new="""  bool settingsRuntimePrepared = false;
  @override
  Future<void> prepareSettingsRuntime() async { settingsRuntimePrepared = true; }
  @override
  Future<File> piCli() async {
    if (!settingsRuntimePrepared) throw const EngineAssetsNotInstalledException();
    return super.piCli();
  }""".replace('\n',eol).encode()
assert before.count(old)==1
after=before.replace(old,new)
p.write_bytes(after)
relative='app/test/host/settings_lock_host.dart'
(OUT/'first-save-fixture-adaptation.patch').write_bytes(''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/'+relative,tofile='b/'+relative)).encode())
(OUT/'FIRST-SAVE-FIXTURE-ADAPTATION.json').write_text(json.dumps({'path':relative,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'change':'Fake MissingAssetsStartup now models its platform preparation boundary before returning passed-in actual engine CLI. It executes actual Node/proper-lockfile helper after preparation. Production and all expected assertions unchanged.','actualInitialError':'MissingPluginException path_provider getApplicationSupportDirectory; synthetic Startup lacked prepareSettingsRuntime override'},indent=2),encoding='utf8')
print('first-save platform fixture adapted')
