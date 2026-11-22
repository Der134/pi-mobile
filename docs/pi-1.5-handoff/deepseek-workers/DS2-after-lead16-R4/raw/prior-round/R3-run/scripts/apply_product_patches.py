import hashlib, json, re
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd')
LENS=WS/'work'/'lens-tree'/'package'
SRC=WS/'work'/'source'
EV=WS/'evidence'
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
res={}
# A. normalise patched dist to LF
dist = LENS/'npm'/'node_modules'/'pi-lens'/'dist'/'index.js'
raw = dist.read_bytes()
crlf = raw.count(b'\r\n')
lf = raw.replace(b'\r\n', b'\n')
dist.write_bytes(lf)
res['distNormalise']={'crlfBefore':crlf,'bytesAfter':len(lf),'sha256After':sha(lf)}
# B. rebuild tgz + manifest from LF tree
out = WS/'work'/'lens-assets-r3.tgz'
members=[(p.relative_to(LENS).as_posix(),p) for p in sorted(LENS.rglob('*')) if p.is_file()]
import tarfile
with tarfile.open(out,'w:gz',format=tarfile.GNU_FORMAT) as t:
    for rel,p in members:
        ti=tarfile.TarInfo(rel); ti.size=p.stat().st_size; ti.mtime=0; ti.mode=0o644; ti.uid=ti.gid=0; ti.uname=ti.gname=''
        with open(p,'rb') as fh: t.addfile(ti,fh)
man = json.loads((SRC/'app'/'assets'/'engine'/'lens-assets-manifest.json').read_text(encoding='utf-8'))
man['archiveSha256']=sha_file(out); man['version']=int(man.get('version',2))+1
man['files']['npm/node_modules/pi-lens/dist/index.js']=sha(lf)
manp = WS/'work'/'lens-assets-manifest-r3.json'
manp.write_text(json.dumps(man,separators=(',',':'),ensure_ascii=False),encoding='utf-8')
res['asset']={'tgzSha256':sha_file(out),'tgzBytes':out.stat().st_size,'members':len(members),'manifestSha256':sha_file(manp),'manifestVersion':man['version']}
# C. install candidate into source tree
(SRC/'app'/'assets'/'engine'/'lens-assets.tgz').write_bytes(out.read_bytes())
(SRC/'app'/'assets'/'engine'/'lens-assets-manifest.json').write_bytes(manp.read_bytes())
# D. app/lib/lens_assets.dart: create tools/ast-grep + tools/sg absolute symlinks
la = SRC/'app'/'lib'/'lens_assets.dart'
lat = la.read_text(encoding='utf-8')
anchor = '    return LensRuntime(dest.path, bin.path);'
assert lat.count(anchor)==1
ins = ('    // Android-only narrow fix (DS2-R3): ast-grep 0.51.0 cannot resolve its own\n'
       '    // realpath when argv[0] is a bare name, so pi-lens is handed an ABSOLUTE path\n'
       '    // through the already-exported PIPOCKET_LENS_TOOLS_DIR managed tools dir.\n'
       "    final tools = Directory('\${support.path}/tools');\n"
       '    tools.createSync(recursive: true);\n'
       "    for (final command in const ['ast-grep', 'sg']) {\n"
       "      final toolPath = '\${tools.path}/\$command';\n"
       '      final toolType = FileSystemEntity.typeSync(toolPath, followLinks: false);\n'
       '      if (toolType == FileSystemEntityType.link) {\n'
       '        final link = Link(toolPath);\n'
       '        if (link.targetSync() == native.path) continue;\n'
       '        link.deleteSync();\n'
       '      } else if (toolType != FileSystemEntityType.notFound) {\n'
       '        File(toolPath).deleteSync();\n'
       '      }\n'
       '      Link(toolPath).createSync(native.path);\n'
       '    }\n'
       '    return LensRuntime(dest.path, bin.path);')
lat2 = lat.replace(anchor, ins)
la.write_bytes(lat2.encode())
res['lensAssetsPatch']={'beforeSha256':sha(lat.encode()),'afterSha256':sha(lat2.encode()),'insertedLines':ins.count(chr(10))-1}
# E. engine_service.dart: engine-child-only NODE_OPTIONS from /proc/meminfo
es = SRC/'app'/'lib'/'engine_service.dart'
est = es.read_text(encoding='utf-8')
a2 = "  static const _npmTgzAsset"
helper = ('  /// DS2-R3: engine-child-only heap policy. The default V8 heap (~606 MB) is\n'
          '  /// not enough to load the bundled pi-lens 4.4.8; the policy is derived from\n'
          '  /// real device RAM, applies ONLY to the pi child process (RPC + CLI), never\n'
          '  /// sets a global environment variable and never overrides an explicit user\n'
          '  /// NODE_OPTIONS value already present in engine_args.json.\n'
          '  static String? engineNodeHeapOption() {\n'
          '    final explicit = Platform.environment["PIPOCKET_ENGINE_HEAP_MB"];\n'
          '    int? mb;\n'
          '    if (explicit != null && int.tryParse(explicit) != null) {\n'
          '      mb = int.parse(explicit);\n'
          '    } else {\n'
          '      try {\n'
          "        final info = File('/proc/meminfo').readAsLinesSync();\n"
          "        final total = info.firstWhere((l) => l.startsWith('MemTotal:'));\n"
          "        final kb = int.parse(RegExp(r'(\\d+)').firstMatch(total)!.group(1)!);\n"
          '        final deviceMb = kb ~/ 1024;\n'
          '        mb = (deviceMb * 0.25).round().clamp(512, 1536);\n'
          '      } catch (_) {\n'
          '        return null;\n'
          '      }\n'
          '    }\n'
          "    return '--max-old-space-size=\$mb';\n"
          '  }\n\n')
assert est.count(a2)==1
est2 = est.replace(a2, helper + a2)
# inject into RPC env map (after BASH_ENV line) and CLI env map
rpc_anchor = "'BASH_ENV': bashEnv,"
assert est2.count(rpc_anchor)==1
est2 = est2.replace(rpc_anchor, rpc_anchor + "\n          if (engineNodeHeapOption() != null) 'NODE_OPTIONS': engineNodeHeapOption()!,")
cli_anchor = "'BASH_ENV': '\$supportPath/bash_env.sh',"
if est2.count(cli_anchor)==1:
    est2 = est2.replace(cli_anchor, cli_anchor + "\n        if (engineNodeHeapOption() != null) 'NODE_OPTIONS': engineNodeHeapOption()!,")
    res['cliInjected']=True
else:
    res['cliInjected']=False
es.write_bytes(est2.encode())
res['engineServicePatch']={'beforeSha256':sha(est.encode()),'afterSha256':sha(est2.encode()),'bytes':len(est2.encode())}
(EV/'app-patches-r3.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps(res, indent=1))