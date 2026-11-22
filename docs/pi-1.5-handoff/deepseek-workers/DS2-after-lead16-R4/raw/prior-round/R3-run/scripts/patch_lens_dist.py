import hashlib, json
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd')
LENS=WS/'work'/'lens-tree'/'package'
EV=WS/'evidence'
def sha(b): return hashlib.sha256(b).hexdigest()
dist = LENS/'npm'/'node_modules'/'pi-lens'/'dist'/'index.js'
src = dist.read_text(encoding='utf-8')
anchor = '        const trustedProject = getProjectTrustState() === \"trusted\";\n        const pathCommand = await this.probeCommandCandidates(['
assert src.count(anchor)==1, 'anchor count %d' % src.count(anchor)
patch = ('        const trustedProject = getProjectTrustState() === \"trusted\";\n'
  '        // PiPocket Android only: probe the managed tools dir by ABSOLUTE path first.\n'
  '        // ast-grep 0.51.0 on Android fails \"Unable to get realpath of ast-grep\"\n'
  '        // when argv[0] is a bare name, so the PATH candidates below can never answer.\n'
  '        if (process.platform === \"android\" && process.env.PIPOCKET_LENS_TOOLS_DIR) {\n'
  '          for (const managedName of [\"ast-grep\", \"sg\"]) {\n'
  '            const managedPath = path71.join(process.env.PIPOCKET_LENS_TOOLS_DIR, managedName);\n'
  '            try {\n'
  '              if (fs58.existsSync(managedPath) && await this.probeCommand(managedPath, [])) {\n'
  '                this.sgPath = managedPath;\n'
  '                this.sgArgsPrefix = [];\n'
  '                this.noteAvailable(startedAt, \"ast-grep found in managed tools dir: \" + managedPath);\n'
  '                return true;\n'
  '              }\n'
  '            } catch {\n'
  '            }\n'
  '          }\n'
  '        }\n'
  '        const pathCommand = await this.probeCommandCandidates([')
new = src.replace(anchor, patch)
dist.write_text(new, encoding='utf-8')
res={'patch':{'file':'npm/node_modules/pi-lens/dist/index.js','beforeSha256':sha(src.encode()),'afterSha256':sha(new.encode()),'beforeBytes':len(src.encode()),'afterBytes':len(new.encode()),'insertedLines':patch.count(chr(10))-anchor.count(chr(10))}}
(EV/'lens-dist-patch.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps(res, indent=1))