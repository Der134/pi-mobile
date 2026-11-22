import difflib,hashlib,json,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent; task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
src=task/'lens-agent/npm/node_modules/pi-lens/dist/index.js'
original=src.read_text(encoding='utf-8')
a='  const useShell = isWindows3 && /\\.(cmd|bat)$/i.test(execPath);\n  void useShell;'
b='''  // Android app data JS shims are not directly executable; use embedded Node.
  if (process.platform === "android" && [
    path53.join(TOOLS_DIR, "node_modules", ".bin", "typescript-language-server"),
    path53.join(TOOLS_DIR, "node_modules", ".bin", "tsc")
  ].includes(binPath)) {
    execPath = process.execPath;
    verificationArgs = [binPath, ...verificationArgs];
  }
  const useShell = isWindows3 && /\\.(cmd|bat)$/i.test(execPath);
  void useShell;'''
c='''        const proc = await launchLSP(lspPath, ["--stdio"], {
          cwd: root,
          env: {
            ...env,
            TSSERVER_PATH: tsserverPath'''
d='''        const androidManagedLsp = process.platform === "android" && lspPath === path53.join(TOOLS_DIR, "node_modules", ".bin", "typescript-language-server");
        const proc = await launchLSP(androidManagedLsp ? process.execPath : lspPath, androidManagedLsp ? [lspPath, "--stdio"] : ["--stdio"], {
          cwd: root,
          env: {
            ...env,
            TSSERVER_PATH: tsserverPath'''
print('needle counts',original.count(a),original.count(c),flush=True)
if original.count(a)!=1 or original.count(c)!=1:raise SystemExit('unexpected upstream structure')
modified=original.replace(a,b).replace(c,d)
patch=''.join(difflib.unified_diff(original.splitlines(keepends=True),modified.splitlines(keepends=True),fromfile='a/dist/index.js',tofile='b/dist/index.js'))
(out/'lens-android-lsp2.patch').write_text(patch,encoding='utf-8',newline='')
candidate=task/'lens-patch2-check2';(candidate/'dist').mkdir(parents=True)
(candidate/'dist/index.js').write_text(original,encoding='utf-8',newline='')
results=[]
for name,cmd in [('init',['git','init','-q']),('check',['git','-c','core.autocrlf=false','apply','--check',str(out/'lens-android-lsp2.patch')]),('apply',['git','-c','core.autocrlf=false','apply',str(out/'lens-android-lsp2.patch')]),('syntax',[r'D:\Programs\nodejs\node.exe','--check',str(candidate/'dist/index.js')])]:
 p=subprocess.run(cmd,cwd=candidate,capture_output=True);(out/('lens-patch2-'+name+'.stdout')).write_bytes(p.stdout);(out/('lens-patch2-'+name+'.stderr')).write_bytes(p.stderr)
 results.append({'name':name,'argv':cmd,'cwd':str(candidate),'exit':p.returncode});print(name,p.returncode,flush=True)
 if p.returncode:break
candidate_bytes=(candidate/'dist/index.js').read_bytes()
result={'original_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(candidate_bytes).hexdigest(),'expected_match':candidate_bytes==modified.encode('utf-8'),'commands':results}
(out/'lens-patch2-check2.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
if any(x['exit'] for x in results) or not result['expected_match']:raise SystemExit(1)